#!/usr/bin/env python3
"""Cashbook Tool — free-ai-apps #23.

Daily cash receipts/payments ledger with a running balance.
No rule is invented: every figure comes from the user's own opening
balance and entries. Dates are ISO (YYYY-MM-DD); entries are applied
in date order (stable for same-day entries).
"""
import datetime
import math

MAX_ENTRIES = 500


def _num(value, field, minimum=None):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % field)
    if n != n or n in (float("inf"), float("-inf")):
        raise ValueError("%s must be a finite number" % field)
    if minimum is not None and n < minimum:
        raise ValueError("%s must be >= %s" % (field, minimum))
    return n


def _parse_date(value, field):
    if not isinstance(value, str):
        raise ValueError("%s must be a YYYY-MM-DD date string" % field)
    try:
        return datetime.date.fromisoformat(value.strip())
    except ValueError:
        raise ValueError("%s must be a valid YYYY-MM-DD date" % field)


def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    opening = _num(payload.get("opening_balance"), "opening_balance")
    entries = payload.get("entries")
    if not isinstance(entries, list):
        raise ValueError("entries must be a list of {date, type, amount, particulars}")
    if len(entries) > MAX_ENTRIES:
        raise ValueError("entries limited to %d per cashbook" % MAX_ENTRIES)
    parsed = []
    for i, e in enumerate(entries):
        if not isinstance(e, dict):
            raise ValueError("entries[%d] must be an object" % i)
        etype = str(e.get("type", "")).strip().lower()
        if etype not in ("receipt", "payment"):
            raise ValueError("entries[%d].type must be 'receipt' or 'payment'" % i)
        parsed.append({
            "date": _parse_date(e.get("date"), "entries[%d].date" % i),
            "type": etype,
            "amount": _num(e.get("amount"), "entries[%d].amount" % i, minimum=0),
            "particulars": str(e.get("particulars", "") or "").strip()[:200],
            "_order": i,
        })
    parsed.sort(key=lambda x: (x["date"], x["_order"]))
    return {"opening_balance": opening, "entries": parsed}


def build(inp):
    opening = inp["opening_balance"]
    balance = opening
    total_receipts = 0.0
    total_payments = 0.0
    rows = []
    negative_days = []
    for e in inp["entries"]:
        if e["type"] == "receipt":
            balance += e["amount"]
            total_receipts += e["amount"]
        else:
            balance -= e["amount"]
            total_payments += e["amount"]
        balance = round(balance, 2)
        if balance < 0 and e["date"].isoformat() not in negative_days:
            negative_days.append(e["date"].isoformat())
        rows.append({
            "date": e["date"].isoformat(),
            "particulars": e["particulars"],
            "type": e["type"],
            "receipt": round(e["amount"], 2) if e["type"] == "receipt" else None,
            "payment": round(e["amount"], 2) if e["type"] == "payment" else None,
            "balance": balance,
        })
    closing = round(balance, 2)
    return {
        "title": "Cashbook — opening Rs %s, closing Rs %s (%d entries)"
                 % (_inr(opening), _inr(closing), len(rows)),
        "inputs": {"opening_balance": opening, "entry_count": len(rows)},
        "opening_balance": round(opening, 2),
        "total_receipts": round(total_receipts, 2),
        "total_payments": round(total_payments, 2),
        "closing_balance": closing,
        "entries": rows,
        "negative_balance_dates": negative_days,
        "breakdown": [
            "Opening balance: Rs %s" % _inr(opening),
            "Total receipts (%d): Rs %s"
            % (sum(1 for r in rows if r["type"] == "receipt"), _inr(total_receipts)),
            "Total payments (%d): Rs %s"
            % (sum(1 for r in rows if r["type"] == "payment"), _inr(total_payments)),
            "Closing balance = opening + receipts - payments: Rs %s" % _inr(closing),
        ],
        "footnotes": [
            "Entries are applied in date order; same-day entries keep the order you entered them.",
            "A negative running balance is flagged, not hidden — check the dates listed above.",
            "Cash only: bank transactions belong in the Bankbook Tool.",
        ],
    }


def _inr(n):
    return "{:,.2f}".format(n)


def export_text(result, fmt):
    lines = []
    head = "# " + result["title"] if fmt == "md" else result["title"]
    lines.append(head)
    lines.append("")
    for b in result["breakdown"]:
        lines.append(("- " if fmt == "md" else "") + b)
    lines.append("")
    lines.append("Date | Particulars | Receipt | Payment | Balance"
                 if fmt == "md" else "Date | Particulars | Receipt | Payment | Balance")
    for r in result["entries"]:
        lines.append("%s | %s | %s | %s | %s" % (
            r["date"], r["particulars"] or "-",
            _inr(r["receipt"]) if r["receipt"] is not None else "-",
            _inr(r["payment"]) if r["payment"] is not None else "-",
            _inr(r["balance"])))
    lines.append("")
    for f in result["footnotes"]:
        lines.append(("- " if fmt == "md" else "") + f)
    return "\n".join(lines) + "\n"
