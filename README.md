# Cashbook Tool

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

Daily cash receipts/payments ledger with a running balance. Enter the opening balance and your entries (date, receipt/payment, amount, particulars) — the tool sorts by date and shows receipts, payments and the closing balance.

## Run

```bash
python3 app.py            # http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Stdlib only. No keys, no sign-in, nothing uploaded. Local JSON storage under `data/`.

## Tests

```bash
python3 test_sim.py    # engine tests, no server
python3 test_live.py   # live-server HTTP tests
```

## Rules

- Closing balance = opening balance + total receipts - total payments; the running balance is recomputed entry by entry in date order (same-day entries keep your order).
- A negative running balance is flagged by date, not hidden.
- No rule is invented: every figure comes from your own opening balance and entries.