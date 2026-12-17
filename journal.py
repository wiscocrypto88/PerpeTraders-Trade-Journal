#!/usr/bin/env python3
"""Trade journal helper — Claude uses this to write entries; you never need to run it.

All trades live in trades.js as `window.TRADES = [...];` so index.html can load them
straight from disk (double-click, no server). This script keeps that file valid.

  python journal.py add            < entry.json     new trade, prints its id
  python journal.py update <id>    < fields.json    merge fields ('last' = newest open trade)
  python journal.py list [--open] [--date YYYY-MM-DD] [--last N]
  python journal.py show <id>
  python journal.py delete <id>
  python journal.py summary [--month YYYY-MM]
"""
import argparse
import datetime as dt
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "trades.js")
BACKUP = os.path.join(HERE, "trades.backup.js")
HEADER = ("// Trading journal data. Written by journal.py — edit by hand only if you keep it valid JSON.\n"
          "// index.html reads this file; every trade is one object in the list.\n")
PREFIX = "window.TRADES = "

# Dollars per 1.00 point per contract.
POINT_VALUE = {
    "MNQ": 2, "NQ": 20, "MES": 5, "ES": 50, "M2K": 5, "RTY": 50,
    "MYM": 0.5, "YM": 5, "MGC": 10, "GC": 100, "MCL": 100, "CL": 1000,
}


def load():
    if not os.path.exists(DATA):
        return []
    txt = open(DATA, encoding="utf-8").read()
    start, end = txt.find("["), txt.rfind("]")
    if start < 0 or end < 0:
        return []
    return json.loads(txt[start:end + 1])


def save(trades):
    trades.sort(key=lambda t: (t.get("date") or "", t.get("entryTime") or "", t.get("id")))
    if os.path.exists(DATA):
        shutil.copyfile(DATA, BACKUP)
    tmp = DATA + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(HEADER + PREFIX + json.dumps(trades, indent=2, ensure_ascii=False) + ";\n")
    os.replace(tmp, DATA)


def num(v):
    try:
        return float(v) if v not in (None, "") else None
    except (TypeError, ValueError):
        return None


def derive(t):
    """Fill the computed fields (points, gross P&L, R, outcome, status) from what was given."""
    for k in ("points", "grossPnl", "rMultiple", "plannedRisk"):
        t.pop(k, None)
    inst = (t.get("instrument") or "").upper().strip()
    t["instrument"] = inst or t.get("instrument")
    d = (t.get("direction") or "").lower()
    if d in ("buy", "b", "l"):
        d = "long"
    if d in ("sell", "s", "sh"):
        d = "short"
    if d:
        t["direction"] = d
    sign = 1 if d == "long" else -1 if d == "short" else None
    entry, exit_, stop = num(t.get("entryPrice")), num(t.get("exitPrice")), num(t.get("stop"))
    qty = num(t.get("contracts"))

    if sign and entry is not None and exit_ is not None:
        pts = (exit_ - entry) * sign
        t["points"] = round(pts, 2)
        pv = POINT_VALUE.get(inst)
        if pv and qty:
            t["grossPnl"] = round(pts * pv * qty, 2)
        if stop is not None and abs(entry - stop) > 0:
            t["rMultiple"] = round(pts / abs(entry - stop), 2)
    if sign and entry is not None and stop is not None:
        pv = POINT_VALUE.get(inst)
        if pv and qty:
            t["plannedRisk"] = round(abs(entry - stop) * pv * qty, 2)

    # Net P&L the user gave wins; otherwise estimate from price (minus fees if known).
    if num(t.get("pnl")) is None and t.get("grossPnl") is not None:
        t["pnl"] = round(t["grossPnl"] - (num(t.get("fees")) or 0), 2)
        t["pnlEstimated"] = True
    elif num(t.get("pnl")) is not None:
        t["pnl"] = num(t.get("pnl"))

    pnl = num(t.get("pnl"))
    if pnl is not None:
        t["status"] = "closed"
        t["outcome"] = "win" if pnl > 0 else "loss" if pnl < 0 else "breakeven"
    else:
        t["status"] = "open"
        t.pop("outcome", None)
    return t


def new_id(trades, date, time):
    base = date.replace("-", "") + "-" + (time or "0000").replace(":", "")[:4]
    ids = {t["id"] for t in trades}
    n = 1
    while f"{base}-{n}" in ids:
        n += 1
    return f"{base}-{n}"


def read_stdin_json():
    raw = sys.stdin.buffer.read().decode("utf-8-sig").strip()   # Windows would assume cp1252
    if not raw:
        sys.exit("expected a JSON object on stdin")
    obj = json.loads(raw)
    if not isinstance(obj, dict):
        sys.exit("expected a JSON object")
    return obj


def find(trades, ident):
    if ident == "last":
        open_ = [t for t in trades if t.get("status") == "open"]
        pool = open_ or trades
        if not pool:
            sys.exit("journal is empty")
        return max(pool, key=lambda t: t.get("createdAt", ""))
    for t in trades:
        if t["id"] == ident:
            return t
    sys.exit(f"no trade with id {ident}")


def line(t):
    pnl = t.get("pnl")
    money = "OPEN" if pnl is None else f"{'+' if pnl >= 0 else '-'}${abs(pnl):,.2f}" + (" (est)" if t.get("pnlEstimated") else "")
    return (f"{t['id']}  {t.get('date')} {t.get('entryTime') or '':5}  {t.get('instrument') or '?':4} "
            f"{(t.get('direction') or '?'):5} x{t.get('contracts') or '?'}  @{t.get('entryPrice') or '?'}  "
            f"{t.get('setup') or '':24.24}  {money}")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("add")
    u = sub.add_parser("update"); u.add_argument("id")
    s = sub.add_parser("show"); s.add_argument("id")
    d = sub.add_parser("delete"); d.add_argument("id")
    ls = sub.add_parser("list")
    ls.add_argument("--open", action="store_true")
    ls.add_argument("--date")
    ls.add_argument("--last", type=int)
    sm = sub.add_parser("summary"); sm.add_argument("--month")
    a = ap.parse_args()

    trades = load()
    now = dt.datetime.now()
    stamp = now.isoformat(timespec="seconds")

    if a.cmd == "add":
        t = read_stdin_json()
        t.setdefault("date", now.strftime("%Y-%m-%d"))
        t.setdefault("entryTime", now.strftime("%H:%M"))
        t["id"] = new_id(trades, t["date"], t["entryTime"])
        t["createdAt"] = t["updatedAt"] = stamp
        derive(t)
        trades.append(t)
        save(trades)
        print("added", line(t))
    elif a.cmd == "update":
        t = find(trades, a.id)
        patch = read_stdin_json()
        patch.pop("id", None)
        if "pnl" in patch:
            t.pop("pnlEstimated", None)       # user-supplied P&L replaces any estimate
        elif t.get("pnlEstimated"):
            t.pop("pnl", None)                # re-estimate from the (possibly new) prices
            t.pop("pnlEstimated", None)
        for k, v in patch.items():
            if v is None:
                t.pop(k, None)
            else:
                t[k] = v
        closing = patch.get("exitPrice") is not None or patch.get("pnl") is not None
        if closing and t.get("date") == now.strftime("%Y-%m-%d"):
            t.setdefault("exitTime", now.strftime("%H:%M"))
        t["updatedAt"] = stamp
        derive(t)
        save(trades)
        print("updated", line(t))
    elif a.cmd == "show":
        print(json.dumps(find(trades, a.id), indent=2, ensure_ascii=False))
    elif a.cmd == "delete":
        t = find(trades, a.id)
        trades.remove(t)
        save(trades)
        print("deleted", line(t), "(previous file kept as trades.backup.js)")
    elif a.cmd == "list":
        rows = trades
        if a.open:
            rows = [t for t in rows if t.get("status") == "open"]
        if a.date:
            rows = [t for t in rows if t.get("date") == a.date]
        if a.last:
            rows = rows[-a.last:]
        print("\n".join(line(t) for t in rows) if rows else "(no trades)")
    elif a.cmd == "summary":
        month = a.month or now.strftime("%Y-%m")
        rows = [t for t in trades if (t.get("date") or "").startswith(month) and t.get("status") == "closed"]
        pnls = [t["pnl"] for t in rows]
        wins = [p for p in pnls if p > 0]
        losses = [p for p in pnls if p < 0]
        print(f"{month}: {len(rows)} closed trades, net ${sum(pnls):,.2f}")
        if rows:
            print(f"  win rate {len(wins) / len(rows):.0%}  avg win ${sum(wins) / max(len(wins), 1):,.2f}"
                  f"  avg loss ${sum(losses) / max(len(losses), 1):,.2f}")
            if losses:
                print(f"  profit factor {sum(wins) / abs(sum(losses)):.2f}")
            early = [t for t in rows if t.get("exitedEarly")]
            if early:
                print(f"  exited early on {len(early)} trades (net ${sum(t['pnl'] for t in early):,.2f})")
        open_ = [t for t in trades if t.get("status") == "open"]
        if open_:
            print(f"  open: {len(open_)}")


if __name__ == "__main__":
    main()
