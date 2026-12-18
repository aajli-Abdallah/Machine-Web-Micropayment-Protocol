# Security architecture

The local MVP requires HMAC request authentication, nonce replay protection, idempotency keys, parameterized SQL, integer money, constrained payment states, and atomic transactions. HTTP server binding is loopback-only by default.

Before any network deployment: terminate TLS, replace shared HMAC secrets with registered asymmetric agent keys, hash/encrypt credentials, protect account/resource administration with authenticated RBAC, add per-identity/IP rate limits, structured redacted audit logs, monitoring, backups, secret management, and database least privilege. Validate webhook signatures in any future rail adapter. Never accept card data in this service.

This code is not a compliant payment product. PCI DSS scope, money-transmitter licensing, AML/KYC, sanctions screening, GDPR/privacy obligations, PSD2/SCA, retention, and incident procedures depend on jurisdictions and product design and require legal/compliance review.
