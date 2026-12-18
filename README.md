<div align="center">

# Machine Web Micropayment Protocol

<p align="center">
  <strong>An HTTP 402 economic layer for autonomous agents to discover, pay for, and access machine-readable web resources</strong>
</p>

<p align="center">
  <a href="https://github.com/aajli-Abdallah/Machine-Web-Micropayment-Protocol/releases">
    <img src="https://img.shields.io/badge/Release-v0.1.0-blue.svg" alt="Release v0.1.0" />
  </a>
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB.svg?logo=python&logoColor=white" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/Protocol-HTTP%20402%20%7C%20SQLite-0F766E.svg" alt="HTTP 402 | SQLite" />
  <img src="https://img.shields.io/badge/Dependencies-Zero%20(Stdlib)-16A34A.svg" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/Mode-Local%20MVP%20%7C%20Zero%20Telemetry-475569.svg" alt="Local MVP | Zero Telemetry" />
  <img src="https://img.shields.io/badge/Copyright-%C2%A9%202026%20AAJLI%20Abdallah-1E293B.svg" alt="Copyright © 2026 AAJLI Abdallah" />
</p>

</div>

---

> **Status:** Local, simulated-credit MVP (`v0.1.0`). It is **not** a real-money payment processor, does not store card data, and does not claim regulatory compliance.

The internet was built around **human visitors** monetized through advertising and subscriptions. Autonomous AI agents break that model: a single agent can query hundreds or thousands of pages per task while generating little or no advertising value for publishers.

**Machine Web Micropayment Protocol (MWMP)** explores a direct, payment-rail-agnostic alternative built on HTTP's standard `402 Payment Required` status code:

```text
Human access:   FREE (ads / subscription)
Machine access: Priced per request in integer micro-USD (1 USD = 1,000,000 units)
```

This repository ships a working, dependency-free technical prototype where a publisher registers a priced resource, an agent discovers its price via HTTP `402`, submits an authenticated simulated-credit payment, and retrieves the resource using a verified payment receipt.

---

## 📖 Table of Contents

- [💡 Highlights & Principles](#-highlights--principles)
- [🎯 Key Features](#-key-features)
- [🎨 Design & User Experience](#-design--user-experience)
- [🔒 Privacy & Offline First](#-privacy--offline-first)
- [🏗️ Technical Architecture](#-technical-architecture)
- [📚 Documentation & Blueprint](#-documentation--blueprint)
- [📦 Changelog & Releases](#-changelog--releases)
- [🗺️ Roadmap](#-roadmap)
- [👤 Author](#-author)

---

## 💡 Highlights & Principles

- **Payment-Rail Agnostic** — The valuable layer is the economic protocol (discovery → authorization → receipt → access), not a new cryptocurrency. Future settlement could use Lightning, stablecoins, fiat rails, or prepaid credits.
- **Integer Double-Entry Rigor** — Every monetary value is an exact integer in `micro-usd` (`1_000_000` = \$1.00). No floating-point arithmetic is used anywhere in the ledger.
- **Zero External Dependencies** — Built strictly on Python 3.11+ standard library modules (`http.server`, `sqlite3`, `hmac`, `hashlib`, `secrets`, `threading`).
- **Atomic & Concurrency-Safe** — All balance-changing operations run inside serialized `BEGIN IMMEDIATE` SQLite transactions guarded by a process-wide reentrant lock (`threading.RLock`), preventing double-spending and overdrafts.
- **Honest Scope** — Simulated credits only. Real-money settlement, KYC/AML, and regulatory claims are deliberately deferred until economic viability and jurisdiction decisions are validated.

---

## 🎯 Key Features

### 🔄 HTTP 402 Protocol Flow
- **Price Discovery:** `GET /v1/resources/{id}` without a receipt returns `402 Payment Required`, header `Payment-Required: true`, `Cache-Control: no-store`, and a JSON quote with `publisher_id`, `price`, `access_kind`, `currency`, `unit`, and `fee_bps`.
- **Receipt-Gated Access:** Repeating `GET /v1/resources/{id}` with valid signed headers and `X-Payment-Receipt` returns `200 OK` with the resource body. Receipts are scoped strictly to the paying agent and resource.

### 💰 Double-Entry Ledger Engine (`src/mwmp/ledger.py`)
- **Balanced Postings:** Every funding credit and payment transfer writes append-only `DEBIT` (negative) and `CREDIT` (positive) rows to `ledger_entries` whose sum is strictly asserted to be `0`.
- **Configurable Platform Fee:** Default `fee_bps = 100` (1.00%), routed automatically to `system:fees`.
- **Idempotency Protection:** `POST /v1/payments` requires an `Idempotency-Key` (max 128 chars). Replaying the same key and payload returns the original payment; reusing a key for a different resource fails with `409 idempotency_conflict`.
- **Overdraft Prevention:** Concurrent spend attempts are serialized; insufficient balance returns `402 insufficient_funds` without leaving negative balances.

### 🔐 Machine Authentication & Anti-Replay
- **HMAC-SHA256 Signing:** Authenticated endpoints verify `X-Agent-Id`, `X-Nonce`, and `X-Signature` against the canonical message `"{METHOD}\n{PATH}\n{NONCE}\n" + body` using constant-time comparison (`hmac.compare_digest`).
- **Single-Use Nonces:** Used nonces are stored per agent with a 300-second expiry (`nonces` table); expired entries are pruned automatically, and replays fail with `409 replay_detected`.

### 🚀 Quickstart (Run Locally)

Python 3.11+ is the only requirement.

```powershell
# Start the local HTTP 402 server (binds to 127.0.0.1:8080 by default)
$env:PYTHONPATH = 'src'
python -m mwmp.server --database mwmp.db --port 8080
```

```powershell
# Run the full unit and API integration test suite
$env:PYTHONPATH = 'src'
python -m unittest discover -s tests -v
```

Current test suite covers 5 automated checks in [tests/test_ledger.py](tests/test_ledger.py):
- Balanced, idempotent payments and fee accounting
- Idempotency key conflict detection and insufficient funds handling
- Receipt validation and nonce replay protection
- Concurrent spend race protection (no overdraft)
- End-to-end HTTP `402` → signed payment → `200` receipt-gated access

### 🌐 Broader Protocol Vision

Beyond the MVP's single `READ` resource flow, the protocol concept explores:
- **Micropayment Economics:** Small per-request fees scaling across massive agent traffic (e.g., 1B requests at \$0.00001 = \$10,000 publisher revenue).
- **Machine Access & Licensing Kinds:** Distinguishing `READ`, `SEARCH`, `API`, `DOWNLOAD`, `CACHE`, `TRAIN`, and `REDISTRIBUTE` pricing tiers.
- **Caching & Subscriptions:** Combining per-request access fees with usage-based licensing or monthly budget pools ("Spotify economics for machine information").
- **Gateway Bootstrap:** A transitional proxy allowing agents to transact with publishers before native protocol adoption.
- **Economic Simulation First:** Testing 1M–1T requests/day scenarios across cache rates, prices, and settlement costs before committing to any external payment rail.

---

## 🎨 Design & User Experience

- **Machine-First Ergonomics:** Clean JSON request/response envelopes, predictable HTTP status codes (`200`, `201`, `400`, `401`, `402`, `403`, `404`, `409`), and explicit error codes (`payment_required`, `insufficient_funds`, `idempotency_conflict`, `replay_detected`).
- **Simple Signing Contract:** Agents sign a minimal newline-delimited canonical string with zero third-party crypto dependencies.
- **Zero-Friction Local Dev:** Single command to launch an in-memory or file-backed SQLite server and a single command to verify all invariants.
- **Clear Documentation Architecture:** Architecture, data model (Mermaid ER diagram), security controls, threat model, and deployment guidance are separated cleanly under `docs/`.

---

## 🔒 Privacy & Offline First

- **100% Local Persistence:** All accounts, resources, payments, ledger entries, and nonces live in a local SQLite database file (`mwmp.db`) or `:memory:`.
- **Loopback-Only by Default:** The HTTP server binds strictly to `127.0.0.1` so it is not exposed to external networks unintentionally.
- **Zero Telemetry & Zero External Calls:** No analytics, no tracking beacons, no third-party SDKs, and no outbound internet connections.
- **No Real Funds or Card Data:** All balances are simulated integer test credits funded from `system:funding`. Account and resource creation endpoints are for local demo use only and must not be exposed publicly without admin authorization.

---

## 🏗️ Technical Architecture

MWMP `v0.1.0` is structured as a **modular monolith** with strict separation between the accounting engine and HTTP transport:

| Component | Path | Responsibility |
| :--- | :--- | :--- |
| **Package Export** | [src/mwmp/\_\_init\_\_.py](src/mwmp/__init__.py) | Exports `Ledger` and `PaymentError` |
| **Ledger Engine** | [src/mwmp/ledger.py](src/mwmp/ledger.py) | SQLite schema, double-entry postings, quotes, idempotent payment execution, receipts, HMAC auth, nonce replay guard |
| **HTTP API Server** | [src/mwmp/server.py](src/mwmp/server.py) | Standard-library `ThreadingHTTPServer` implementing the HTTP `402` flow and JSON API |
| **Test Suite** | [tests/test_ledger.py](tests/test_ledger.py) | Unit and HTTP integration tests for financial integrity, concurrency, and auth |

### API Endpoints

| Method | Path | Auth | Purpose |
| :--- | :--- | :--- | :--- |
| `POST` | `/v1/accounts` | Demo-only | Create an `agent` (returns HMAC `secret`) or `publisher` account with optional `opening_balance` |
| `POST` | `/v1/resources` | Demo-only | Register a priced resource (`id`, `publisher_id`, `price`, `body`) |
| `GET` | `/v1/resources/{id}` | None (quote) / HMAC + Receipt (content) | Returns `402` price quote, or `200` content when paid receipt is provided |
| `POST` | `/v1/payments` | HMAC + `Idempotency-Key` | Executes atomic payment and returns `201` with `receipt`, `amount`, and `fee` |

### Core Data Tables

- `accounts` — `agent`, `publisher`, and system accounts (`system:funding`, `system:fees`)
- `resources` — Publisher-owned content priced in positive integer `micro-usd` (`access_kind` defaults to `'READ'`)
- `payments` — Immutable payment records with unique `(payer_id, idempotency_key)`, `request_hash`, and `receipt`
- `ledger_entries` — Append-only signed `DEBIT`/`CREDIT` postings constrained by SQL `CHECK` clauses
- `nonces` — Per-agent single-use nonce registry with expiry timestamps

### Stack & Runtime Constraints

- **Language:** Python `>=3.11`
- **Storage:** SQLite 3 (ACID via `BEGIN IMMEDIATE` + `threading.RLock`)
- **HTTP:** `http.server.ThreadingHTTPServer`
- **Dependencies:** None (100% Python standard library)
- **Production Note:** Multi-process deployments should migrate from single-file SQLite to a server database (e.g., PostgreSQL) with row-level locking, TLS termination, and asymmetric machine credentials.

---

## 📚 Documentation & Blueprint

All design, security, and operational specifications live in [docs/](docs/):

- [docs/API_REFERENCE.md](docs/API_REFERENCE.md) — Endpoint contracts, `micro-usd` payloads, receipt access, and error semantics.
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — Modular monolith design and future boundary separation for identity and settlement.
- [docs/DATA_MODEL.md](docs/DATA_MODEL.md) — Entity-relationship schema and ledger accounting model.
- [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) — Local execution guidance and production migration considerations.
- [docs/DEVELOPMENT_STATUS.md](docs/DEVELOPMENT_STATUS.md) — Checklist of implemented, tested, unstarted, and blocked capabilities.
- [docs/PROJECT_ANALYSIS.md](docs/PROJECT_ANALYSIS.md) — Analysis of the original concept, assumptions, and material unknowns.
- [docs/ROADMAP.md](docs/ROADMAP.md) — Sequenced plan from economic simulation to real settlement partnerships.
- [docs/SECURITY_ARCHITECTURE.md](docs/SECURITY_ARCHITECTURE.md) — Authentication, anti-replay, SQL safety, and loopback-binding controls.
- [docs/TECHNICAL_DESIGN.md](docs/TECHNICAL_DESIGN.md) — Protocol endpoints, signing format, and transaction design.
- [docs/TESTING.md](docs/TESTING.md) — Running the dependency-free test suite and verification scope.
- [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md) — Threat-to-control matrix and remaining production risks.

---

## 📦 Changelog & Releases

- Full release history and unreleased changes are tracked in [CHANGELOG.md](CHANGELOG.md).
- Browse tagged builds and release notes on [GitHub Releases](https://github.com/aajli-Abdallah/Machine-Web-Micropayment-Protocol/releases).

---

## 🗺️ Roadmap

Matches [docs/DEVELOPMENT_STATUS.md](docs/DEVELOPMENT_STATUS.md) and [docs/ROADMAP.md](docs/ROADMAP.md):

- [x] Analyze original protocol concept and material unknowns
- [x] Document architecture, data model, security architecture, and threat model
- [x] Implement HTTP `402` price discovery and receipt-gated access
- [x] Implement simulated-credit, atomic double-entry SQLite ledger
- [x] Implement HMAC machine authentication, nonce replay protection, and idempotency
- [x] Add automated unit and HTTP integration tests for financial integrity
- [ ] Build economic simulator (1M to 1T requests/day) with cache-rate, price, and settlement-cost sensitivity analysis
- [ ] Ship publisher/agent SDKs, public protocol spec, asymmetric machine credentials, and key rotation
- [ ] Add PostgreSQL ledger projections, audited refund/reversal states, outbox, reconciliation, and operational dashboards
- [ ] Select an initial vertical and real settlement partner after regulatory/jurisdiction analysis
- [ ] Define caching, training, redistribution, and subscription rights before implementing licensing or reputation

---

## 👤 Author

**AAJLI Abdallah**  
- 📧 Email: [ingenieur.aajli@gmail.com](mailto:ingenieur.aajli@gmail.com)  
- 🐙 GitHub: [@aajli-Abdallah](https://github.com/aajli-Abdallah)  
- 🌐 Website: [aajli.com](https://aajli.com)  

© 2026 AAJLI Abdallah. All rights reserved.
