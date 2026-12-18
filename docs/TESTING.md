# Testing

Run the dependency-free test suite:

```powershell
$env:PYTHONPATH = 'src'
python -m unittest discover -s tests -v
```

The suite verifies balanced double-entry posting, exact integer fee arithmetic, idempotent retry, idempotency conflict, insufficient funds, receipt-gated access, and replay rejection. It does not constitute load, penetration, payment-provider, or regulatory certification.
