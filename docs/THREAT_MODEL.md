# Threat model

| Threat | MVP control | Remaining risk / production action |
|---|---|---|
| Replay or duplicate payment | nonce + idempotency key + unique DB constraint | Use asymmetric signatures and distributed replay cache. |
| Double spend/race | `BEGIN IMMEDIATE`, transactional balance check | Move to row-level locking/projection in PostgreSQL. |
| Ledger tampering | append-only postings, balanced invariant | DB access controls, encryption, tamper-evident audit export. |
| Credential theft | secret is returned once | Hardware/key-store-backed asymmetric keys, rotation/revocation. |
| API abuse | local-only bind | rate limits, quotas, WAF, DDoS controls. |
| Publisher/agent collusion | none | anomaly detection, settlement holds, KYC and fraud review. |
| Content/licensing misuse | receipt gates retrieval | rights policy, watermarking/contractual enforcement. |

Privacy risk is significant: purchases reveal research intent. Minimize retention, separate identifiers from analytics, disclose processing, and obtain specialist review before operating.
