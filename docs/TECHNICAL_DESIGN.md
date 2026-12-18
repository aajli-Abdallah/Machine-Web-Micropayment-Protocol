# Technical design

## Protocol endpoints

| Endpoint | Purpose |
|---|---|
| `POST /v1/accounts` | Local demo account creation; agent creation returns a secret once. |
| `POST /v1/resources` | Register a publisher-owned priced resource. |
| `GET /v1/resources/{id}` | Returns `402` and a quote without a receipt; returns content with a valid receipt. |
| `POST /v1/payments` | Executes an authenticated, idempotent simulated-credit payment. |

For authenticated calls, sign UTF-8 bytes `METHOD + "\\n" + PATH + "\\n" + NONCE + "\\n" + BODY` using HMAC-SHA-256. Send `X-Agent-Id`, `X-Nonce`, and hex `X-Signature`; payment also needs `Idempotency-Key`. A nonce is single use and expires after five minutes.

## State model

The implemented MVP only persists `COMPLETED` payments because execution is synchronous and atomic. The design reserves `REFUNDED`; `INITIATED`, `PENDING`, `AUTHORIZED`, `FAILED`, `CANCELLED`, and `REVERSED` belong in the future asynchronous rail adapter. Do not expose or transition to those states until their compensating ledger behavior exists.

## Cost and performance

One payment performs one resource read, balance aggregation, payment insert, and two/three append-only postings. At larger scales, retain the ledger as source of truth but maintain transactional balance projections, batch settlement/netting, and use an outbox for notifications. Never batch away individual authorization or ledger auditability.
