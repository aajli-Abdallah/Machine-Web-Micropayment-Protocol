# Data model

```mermaid
erDiagram
 ACCOUNTS ||--o{ RESOURCES : owns
 ACCOUNTS ||--o{ PAYMENTS : payer_or_payee
 RESOURCES ||--o{ PAYMENTS : purchased
 PAYMENTS ||--o{ LEDGER_ENTRIES : posts
 ACCOUNTS ||--o{ LEDGER_ENTRIES : receives
 ACCOUNTS { string id PK
 string kind
 string secret "agent only, demo"
 }
 PAYMENTS { string id PK
 string idempotency_key
 int amount "micro-USD"
 int fee "micro-USD"
 string status
 string receipt
 }
 LEDGER_ENTRIES { string id PK
 string payment_id FK
 int amount "signed integer"
 string entry_type
 }
```

Every successful payment debits the agent for price plus fee, credits the publisher for price, and credits the platform fee account when rounding produces a non-zero fee. The posting sum is always zero. There is no mutable balance column; balance is the sum of append-only entries. Amounts are integers: `1 USD = 1,000,000 micro-USD`.
