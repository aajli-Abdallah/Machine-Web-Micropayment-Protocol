# Architecture

The MVP is a modular monolith: a standard-library HTTP API over SQLite. It avoids premature distributed services while preserving clear boundaries for future identity and settlement providers.

```mermaid
flowchart LR
 A[Agent SDK/client] -->|GET resource| G[MWMP HTTP gateway]
 G -->|402 price quote| A
 A -->|signed POST payment| G
 G --> L[Payment engine + immutable ledger]
 L --> D[(SQLite)]
 A -->|receipt + signed GET| G
 G --> P[Publisher resource]
 L -. batched future settlement .-> S[External rail adapter]
```

`BEGIN IMMEDIATE` serializes SQLite writers. A payment, its ledger postings, and its receipt are committed atomically; an exception rolls all of them back. This is appropriate for an MVP/low-volume deployment. Growth should move the ledger to PostgreSQL, use an outbox, read replicas, and partitioned append-only entries before considering separate services.

```mermaid
sequenceDiagram
 Agent->>Gateway: GET /v1/resources/{id}
 Gateway-->>Agent: 402 + machine-readable quote
 Agent->>Gateway: Signed POST /v1/payments (idempotency key)
 Gateway->>Ledger: atomic debit / publisher credit / fee credit
 Gateway-->>Agent: receipt
 Agent->>Gateway: Signed GET + receipt
 Gateway-->>Agent: 200 content
```

Failure recovery: retrying the same key returns the original payment; reusing it for different content is rejected. A crash before commit has no financial effect; after commit it is safely retrievable by retry. External settlement is intentionally absent rather than faked.
