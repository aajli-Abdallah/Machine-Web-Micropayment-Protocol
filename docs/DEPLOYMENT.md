# Deployment

## Local run

```powershell
$env:PYTHONPATH = 'src'
python -m mwmp.server --database mwmp.db --port 8080
```

The listener is intentionally `127.0.0.1`; no production deployment artifact is provided because this is a simulated-credit prototype.

## Production path

Use a supported Python runtime behind TLS, a reverse proxy, managed PostgreSQL with backups/PITR, non-root process identity, secret manager, centralized redacted logs and metrics. Conduct a threat-model, legal/compliance review, penetration test, reconciliation design, disaster-recovery test, and external rail certification before exposing money movement. Settlement must be a separately authorized workstream.

Stage 1 (MVP): modular monolith + PostgreSQL, daily backups, modest single-region availability. Stage 2: HA database, outbox workers, settlement/reconciliation, dashboards and rate limiting. Stage 3: partitioned ledger/read models, multi-region recovery, independent security operations, and tested RPO/RTO. Cost drivers are database writes/storage, signing/identity, fraud review, observability, and settlement—not merely HTTP throughput.
