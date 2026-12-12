"""Schreibt die aktuellen Kurse aus dem Google-Kursblatt in data.json.

Das Kursblatt (Google Sheets mit GOOGLEFINANCE, "Im Web veröffentlicht" als CSV) liefert je Aktie
den letzten Kurs und den Handelstag. Für jede Aktie gilt:
- Handelstag neuer als der letzte gespeicherte Tag: Kurs wird angehängt.
- Gleicher Tag: der gespeicherte Kurs wird ersetzt (Tagesverlauf bis zum Schlusskurs).
- Kurs weicht mehr als 25 % vom letzten Schluss ab: wird übersprungen und gemeldet
  (meist falsches Kürzel im Blatt oder ein Aktiensplit).

Nur Standardbibliothek. Aufruf: SHEET_CSV_URL=... python scripts/sheet_prices.py data.json
"""
import csv
import io
import json
import os
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone

KEEP = 270          # Handelstage je Kursreihe (gut ein Jahr)
MAX_JUMP = 0.25     # größere Sprünge gegenüber dem letzten Schluss werden nicht übernommen
SHEETS_EPOCH = date(1899, 12, 30)
DAY = 86400


def num(s):
    """Zahl aus dem Blatt lesen, egal ob deutsches oder englisches Zahlenformat."""
    s = (s or "").strip().replace(" ", "").replace(" ", "")
    if not s or s.startswith("#"):
        return None
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def utc_day(ts):
    # +3 h: Yahoo datiert ASX-Tage auf 23:00 UTC des Vortags; alle anderen Börsen liegen früh genug am Tag.
    return datetime.fromtimestamp(ts + 3 * 3600, timezone.utc).date()


def ts_of(d):
    return int(datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp())


def ensure_gaps(p):
    """Ältere data.json ohne Tagesabstände "d": aus Werktagen rückwärts ab t1 schätzen (wie die Seite)."""
    n = len(p["c"])
    if isinstance(p.get("d"), list) and len(p["d"]) == n:
        return
    days, u = [], utc_day(p["t1"])
    for _ in range(n):
        days.append(u)
        u -= timedelta(days=1)
        while u.weekday() >= 5:
            u -= timedelta(days=1)
    days.reverse()
    p["t0"] = ts_of(days[0])
    p["d"] = [0] + [(b - a).days for a, b in zip(days, days[1:])]


def read_sheet(url):
    req = urllib.request.Request(url, headers={"User-Agent": "darvas-radar-update"})
    with urllib.request.urlopen(req, timeout=60) as r:
        text = r.read().decode("utf-8-sig")
    rows = {}
    for row in csv.reader(io.StringIO(text)):
        if len(row) < 4 or not row[0] or row[0].lower() == "yahoo":
            continue
        price, serial = num(row[2]), num(row[3])
        if price and price > 0 and serial and serial > 40000:
            rows[row[0].strip()] = (price, SHEETS_EPOCH + timedelta(days=int(serial)))
    return rows


def apply(D, rows, today):
    added = replaced = 0
    missing, jumps = [], []
    for sym, p in D["P"].items():
        ensure_gaps(p)
        if sym not in rows:
            missing.append(sym)
            continue
        price, day = rows[sym]
        if day > today + timedelta(days=1):
            continue
        price = float(f"{price:.5g}")
        last_day = utc_day(p["t1"])
        if day < last_day:
            continue
        ref = p["c"][-2] if day == last_day and len(p["c"]) > 1 else p["c"][-1]
        if ref and abs(price / ref - 1) > MAX_JUMP:
            jumps.append(f"{sym} {ref}→{price}")
            continue
        if day == last_day:
            if p["c"][-1] != price:
                p["c"][-1] = price
                replaced += 1
        else:
            p["c"].append(price)
            p["d"].append((day - last_day).days)
            p["t1"] = ts_of(day)
            added += 1
        while len(p["c"]) > KEEP:
            p["c"].pop(0)
            p["d"].pop(0)
            p["t0"] += p["d"][0] * DAY
            p["d"][0] = 0
        if sym in D.get("meta", {}):
            D["meta"][sym]["time"] = p["t1"]
    return added, replaced, missing, jumps


def main(path):
    url = os.environ.get("SHEET_CSV_URL", "").strip()
    if not url:
        print("::notice::SHEET_CSV_URL ist nicht gesetzt, data.json bleibt unverändert.")
        return
    D = json.load(open(path))
    rows = read_sheet(url)
    if len(rows) < len(D["P"]) * 0.5:
        sys.exit(f"Kursblatt liefert nur {len(rows)} brauchbare Zeilen, data.json bleibt unverändert.")
    D.setdefault("fasof", D.get("asof"))  # Stand der Bilanzkennzahlen, ändert sich hier nicht
    now = datetime.now(timezone.utc)
    added, replaced, missing, jumps = apply(D, rows, now.date())
    print(f"Kursblatt: {len(rows)} Zeilen · neue Handelstage {added} · aktualisiert {replaced}")
    if missing:
        print(f"::warning::Ohne Kurs im Blatt ({len(missing)}): {' '.join(sorted(missing))}")
    if jumps:
        print(f"::warning::Übersprungen wegen Sprung > {MAX_JUMP:.0%} ({len(jumps)}): {', '.join(jumps)}")
    if added or replaced or "fasof" not in json.load(open(path)):
        D["asof"] = now.strftime("%Y-%m-%dT%H:%M:%SZ")
        with open(path, "w") as fh:
            json.dump(D, fh, separators=(",", ":"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data.json")
