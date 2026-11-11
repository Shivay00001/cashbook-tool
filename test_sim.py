#!/usr/bin/env python3
"""Sim tests for cashbook-tool (no server). Run: python3 test_sim.py"""
import sys

import cashbook_engine

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def main():
    entries = [
        {"date": "2026-11-01", "type": "receipt", "amount": 2000, "particulars": "Sale"},
        {"date": "2026-11-02", "type": "payment", "amount": 1500, "particulars": "Rent"},
        {"date": "2026-11-02", "type": "receipt", "amount": 500, "particulars": "Sale 2"},
    ]
    r = cashbook_engine.build(cashbook_engine.parse_inputs(
        {"opening_balance": 5000, "entries": entries}))
    check("closing 6000", r["closing_balance"] == 6000, str(r["closing_balance"]))
    check("receipts 2500", r["total_receipts"] == 2500)
    check("payments 1500", r["total_payments"] == 1500)
    check("running balances", [e["balance"] for e in r["entries"]] == [7000, 5500, 6000],
          str([e["balance"] for e in r["entries"]]))
    # out-of-order input is sorted by date, stable within a day
    r2 = cashbook_engine.build(cashbook_engine.parse_inputs(
        {"opening_balance": 0, "entries": list(reversed(entries))}))
    check("sorted by date", [e["date"] for e in r2["entries"]] == ["2026-11-01", "2026-11-02", "2026-11-02"])
    check("same-day order kept (stable)", r2["entries"][1]["particulars"] == "Sale 2")
    # negative balance flagged
    r3 = cashbook_engine.build(cashbook_engine.parse_inputs(
        {"opening_balance": 100, "entries": [{"date": "2026-11-01", "type": "payment", "amount": 500, "particulars": "x"}]}))
    check("negative closing", r3["closing_balance"] == -400)
    check("negative date flagged", r3["negative_balance_dates"] == ["2026-11-01"])
    # empty entries: closing == opening
    r4 = cashbook_engine.build(cashbook_engine.parse_inputs({"opening_balance": 250, "entries": []}))
    check("empty ledger", r4["closing_balance"] == 250 and r4["entries"] == [])
    # validation
    for bad, why in [
        ({"opening_balance": 0, "entries": [{"date": "2026-11-01", "type": "sale", "amount": 1}]}, "bad type"),
        ({"opening_balance": 0, "entries": [{"date": "01/11/2026", "type": "receipt", "amount": 1}]}, "bad date"),
        ({"opening_balance": 0, "entries": [{"date": "2026-11-01", "type": "receipt", "amount": -5}]}, "negative amount"),
        ({"opening_balance": 0, "entries": "nope"}, "entries not a list"),
        ("not a dict", "non-dict payload"),
    ]:
        try:
            cashbook_engine.parse_inputs(bad)
            check("reject: " + why, False, "no ValueError")
        except ValueError:
            check("reject: " + why, True)
    md = cashbook_engine.export_text(r, "md")
    check("export md has closing", "6,000.00" in md)
    check("export txt has receipt", "2,000.00" in cashbook_engine.export_text(r, "txt"))
    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
