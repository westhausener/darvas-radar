"""Setzt die exportierten Browser-Teile (Ausgaben von scripts/browser_fetch.js) zu data.json zusammen.

Aufruf: python scripts/assemble.py data.json teil1.txt teil2.txt ...
Jede Datei ist eine Tool-Ausgabe: JSON-Liste [{type, text}] oder roher Text mit dem JSON-String.
"""
import json
import sys


def parts(path):
    raw = open(path).read()
    try:
        raw = json.loads(raw)[0]["text"]
    except Exception:  # noqa: BLE001
        pass
    if "truncated" in raw[-300:]:
        sys.exit(f"{path} ist abgeschnitten")
    cut = raw.rfind("\n\n(captured")
    if cut > 0:
        raw = raw[:cut]
    val = json.loads(raw)
    return json.loads(val) if isinstance(val, str) else val


def main(out, files):
    D = {"P": {}}
    for f in files:
        p = parts(f)
        if p.get("part") == "head":
            D.update({k: p[k] for k in ("meta", "reg", "F", "asof")})
            D["fasof"] = p["asof"]  # Bilanzkennzahlen frisch abgerufen
        else:
            D["P"].update(p["P"])
    missing = set(D["reg"]) - set(D["P"])
    if missing or len(D["P"]) < 200:
        sys.exit(f"Unvollständig: {len(D['P'])} Kursreihen, fehlend {sorted(missing)[:10]}")
    with open(out, "w") as fh:
        json.dump(D, fh, separators=(",", ":"))
    print(f"{out}: {len(D['P'])} Aktien, Stand {D['asof']}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
