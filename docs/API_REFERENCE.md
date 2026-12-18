# API reference

All amounts are integer `micro-usd`; `1_000_000` represents USD 1.00. Responses are JSON.

## Discovery and access

`GET /v1/resources/{id}` returns `402` with `Payment-Required: true` and:

```json
{"error":"payment_required","payment":{"id":"guide","publisher_id":"publisher-a","price":10,"currency":"USD","unit":"micro-usd","fee_bps":100}}
```

After payment, send the signed headers and `X-Payment-Receipt` to the same URL. A receipt authorizes only its payer and resource.

## Execute payment

`POST /v1/payments`, with `Idempotency-Key` and signed authentication:

```json
{"resource_id":"guide"}
```

Success returns `201` with a payment ID, `COMPLETED` status, receipt, amount and fee. Retrying identical request/key returns the same payment. `402 insufficient_funds` means the simulated balance is insufficient; it never indicates real payment processing.

Account/resource routes exist for local demo setup only and must not be publicly exposed without administration authorization.
