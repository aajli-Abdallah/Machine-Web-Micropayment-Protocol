"""Transactional ledger and HTTP-402 payment primitives.

All monetary values are integer micro-USD (1 USD = 1_000_000 units).  This
module deliberately has no real-money rail; its balances are test credits.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import secrets
import sqlite3
import time
import uuid
import threading
from contextlib import contextmanager
from dataclasses import dataclass


MICRO_USD = 1_000_000
SYSTEM_FUNDING = "system:funding"
SYSTEM_FEES = "system:fees"


class PaymentError(ValueError):
    def __init__(self, code: str, message: str, status: int = 400):
        super().__init__(message)
        self.code, self.status = code, status


@dataclass(frozen=True)
class Payment:
    id: str
    status: str
    receipt: str
    amount: int
    fee: int


class Ledger:
    """SQLite ledger. Each successful transfer creates balanced debit/credit entries."""
    def __init__(self, database: str = ":memory:", fee_bps: int = 100):
        self.db = sqlite3.connect(database, isolation_level=None, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self._lock = threading.RLock()
        self.fee_bps = fee_bps
        self._schema()

    def _schema(self) -> None:
        self.db.executescript("""
        PRAGMA foreign_keys = ON;
        CREATE TABLE IF NOT EXISTS accounts (
          id TEXT PRIMARY KEY, kind TEXT NOT NULL CHECK(kind IN ('agent','publisher','system')),
          secret TEXT, created_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS resources (
          id TEXT PRIMARY KEY, publisher_id TEXT NOT NULL REFERENCES accounts(id),
          price INTEGER NOT NULL CHECK(price > 0), body TEXT NOT NULL, access_kind TEXT NOT NULL DEFAULT 'READ'
        );
        CREATE TABLE IF NOT EXISTS payments (
          id TEXT PRIMARY KEY, payer_id TEXT NOT NULL REFERENCES accounts(id),
          publisher_id TEXT NOT NULL REFERENCES accounts(id), resource_id TEXT NOT NULL REFERENCES resources(id),
          amount INTEGER NOT NULL, fee INTEGER NOT NULL, status TEXT NOT NULL CHECK(status IN ('COMPLETED','REFUNDED')),
          idempotency_key TEXT NOT NULL, request_hash TEXT NOT NULL, receipt TEXT UNIQUE NOT NULL, created_at INTEGER NOT NULL,
          UNIQUE(payer_id, idempotency_key)
        );
        CREATE TABLE IF NOT EXISTS ledger_entries (
          id TEXT PRIMARY KEY, payment_id TEXT REFERENCES payments(id), account_id TEXT NOT NULL REFERENCES accounts(id),
          amount INTEGER NOT NULL, entry_type TEXT NOT NULL CHECK(entry_type IN ('DEBIT','CREDIT')), created_at INTEGER NOT NULL,
          CHECK((entry_type = 'DEBIT' AND amount < 0) OR (entry_type = 'CREDIT' AND amount > 0))
        );
        CREATE INDEX IF NOT EXISTS idx_entries_account ON ledger_entries(account_id);
        CREATE TABLE IF NOT EXISTS nonces (agent_id TEXT NOT NULL, nonce TEXT NOT NULL, expires_at INTEGER NOT NULL, PRIMARY KEY(agent_id, nonce));
        """)
        for account in ((SYSTEM_FUNDING, "system"), (SYSTEM_FEES, "system")):
            self.db.execute("INSERT OR IGNORE INTO accounts(id,kind,created_at) VALUES(?,?,?)", (*account, int(time.time())))

    @contextmanager
    def _tx(self):
        # One process-wide connection needs a process-wide writer lock. SQLite then
        # provides the durable ACID boundary; a multi-process deployment should use
        # a server database with equivalent row-level locking.
        with self._lock:
            self.db.execute("BEGIN IMMEDIATE")  # serializes writers and prevents double spending
            try:
                yield
            except Exception:
                self.db.execute("ROLLBACK")
                raise
            else:
                self.db.execute("COMMIT")

    def create_account(self, account_id: str, kind: str, opening_balance: int = 0) -> str | None:
        if kind not in ("agent", "publisher") or not account_id or opening_balance < 0:
            raise PaymentError("invalid_account", "Invalid account request")
        secret = secrets.token_urlsafe(32) if kind == "agent" else None
        with self._tx():
            try:
                self.db.execute("INSERT INTO accounts VALUES(?,?,?,?)", (account_id, kind, secret, int(time.time())))
            except sqlite3.IntegrityError as exc:
                raise PaymentError("account_exists", "Account already exists", 409) from exc
            if opening_balance:
                self._entries(None, [(SYSTEM_FUNDING, -opening_balance), (account_id, opening_balance)])
        return secret

    def create_resource(self, resource_id: str, publisher_id: str, price: int, body: str) -> None:
        if price <= 0 or not body:
            raise PaymentError("invalid_resource", "Price and body are required")
        owner = self.db.execute("SELECT kind FROM accounts WHERE id=?", (publisher_id,)).fetchone()
        if not owner or owner["kind"] != "publisher":
            raise PaymentError("invalid_publisher", "Publisher account not found", 404)
        try:
            self.db.execute("INSERT INTO resources(id,publisher_id,price,body) VALUES(?,?,?,?)", (resource_id, publisher_id, price, body))
        except sqlite3.IntegrityError as exc:
            raise PaymentError("resource_exists", "Resource already exists", 409) from exc

    def quote(self, resource_id: str) -> dict:
        r = self.db.execute("SELECT id,publisher_id,price,access_kind FROM resources WHERE id=?", (resource_id,)).fetchone()
        if not r: raise PaymentError("not_found", "Resource not found", 404)
        return dict(r) | {"currency": "USD", "unit": "micro-usd", "fee_bps": self.fee_bps}

    def execute(self, payer_id: str, resource_id: str, idempotency_key: str) -> Payment:
        if not idempotency_key or len(idempotency_key) > 128:
            raise PaymentError("invalid_idempotency_key", "A valid Idempotency-Key is required")
        payload_hash = hashlib.sha256(resource_id.encode()).hexdigest()
        with self._tx():
            old = self.db.execute("SELECT * FROM payments WHERE payer_id=? AND idempotency_key=?", (payer_id, idempotency_key)).fetchone()
            if old:
                if old["request_hash"] != payload_hash: raise PaymentError("idempotency_conflict", "Key reused for a different request", 409)
                return Payment(old["id"], old["status"], old["receipt"], old["amount"], old["fee"])
            resource = self.db.execute("SELECT * FROM resources WHERE id=?", (resource_id,)).fetchone()
            agent = self.db.execute("SELECT kind FROM accounts WHERE id=?", (payer_id,)).fetchone()
            if not resource: raise PaymentError("not_found", "Resource not found", 404)
            if not agent or agent["kind"] != "agent": raise PaymentError("invalid_payer", "Agent account not found", 403)
            amount, fee = resource["price"], resource["price"] * self.fee_bps // 10_000
            needed = amount + fee
            balance = self.balance(payer_id)
            if balance < needed: raise PaymentError("insufficient_funds", "Insufficient simulated credit", 402)
            pid, receipt = str(uuid.uuid4()), secrets.token_urlsafe(24)
            self.db.execute("INSERT INTO payments VALUES(?,?,?,?,?,?,?,?,?,?,?)", (pid, payer_id, resource["publisher_id"], resource_id, amount, fee, "COMPLETED", idempotency_key, payload_hash, receipt, int(time.time())))
            entries = [(payer_id, -needed), (resource["publisher_id"], amount)]
            if fee: entries.append((SYSTEM_FEES, fee))
            self._entries(pid, entries)
            return Payment(pid, "COMPLETED", receipt, amount, fee)

    def _entries(self, payment_id: str | None, postings: list[tuple[str, int]]) -> None:
        if sum(value for _, value in postings) != 0: raise RuntimeError("Unbalanced ledger postings")
        now = int(time.time())
        self.db.executemany("INSERT INTO ledger_entries VALUES(?,?,?,?,?,?)", [(str(uuid.uuid4()), payment_id, a, n, "CREDIT" if n > 0 else "DEBIT", now) for a,n in postings])

    def balance(self, account_id: str) -> int:
        return self.db.execute("SELECT COALESCE(SUM(amount),0) AS total FROM ledger_entries WHERE account_id=?", (account_id,)).fetchone()["total"]

    def content(self, resource_id: str, payer_id: str, receipt: str) -> str:
        row = self.db.execute("SELECT r.body FROM payments p JOIN resources r ON r.id=p.resource_id WHERE p.resource_id=? AND p.payer_id=? AND p.receipt=? AND p.status='COMPLETED'", (resource_id,payer_id,receipt)).fetchone()
        if not row: raise PaymentError("payment_required", "A valid payment receipt is required", 402)
        return row["body"]

    def verify_request(self, agent_id: str, nonce: str, signature: str, method: str, path: str, body: bytes) -> None:
        if not agent_id or not nonce or not signature: raise PaymentError("unauthorized", "Machine authentication required", 401)
        row = self.db.execute("SELECT secret FROM accounts WHERE id=? AND kind='agent'", (agent_id,)).fetchone()
        if not row: raise PaymentError("unauthorized", "Unknown agent", 401)
        expected = hmac.new(row["secret"].encode(), f"{method}\n{path}\n{nonce}\n".encode()+body, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, signature): raise PaymentError("unauthorized", "Invalid request signature", 401)
        with self._tx():
            self.db.execute("DELETE FROM nonces WHERE expires_at<?", (int(time.time()),))
            try: self.db.execute("INSERT INTO nonces VALUES(?,?,?)", (agent_id, nonce, int(time.time())+300))
            except sqlite3.IntegrityError as exc: raise PaymentError("replay_detected", "Nonce was already used", 409) from exc
