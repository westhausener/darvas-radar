"""Holt Kurse (1 Jahr, täglich) und Bilanzkennzahlen von Yahoo Finance und schreibt data.json (nur auf dem eigenen Rechner, Yahoo blockt GitHub-Server).

Nur Standardbibliothek. Aufruf: python scripts/update.py [ausgabe.json]
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

UNIVERSE = {
    "US": "AAPL MSFT NVDA AMZN GOOGL META AVGO TSLA BRK-B LLY JPM V UNH XOM MA JNJ PG HD COST ABBV MRK ORCL CVX WMT BAC KO PEP NFLX ADBE CRM AMD TMO LIN MCD CSCO ACN ABT WFC DHR DIS INTU TXN QCOM CAT VZ AMGN IBM PM NEE GE UNP SPGI LOW HON AMAT ISRG RTX GS BKNG PFE NOW T COP ELV BLK SYK PLD MDT TJX LMT MS DE ADP VRTX CB MMC GILD REGN ADI LRCX MU SCHW C BMY PANW SBUX MO SO KLAC DUK UPS NKE INTC CVS CI ZTS BA PYPL MDLZ ICE CME SHW ANET CMG FDX GD TGT EOG PGR MCK APD EMR ORLY UBER ABNB PLTR CRWD",
    "EU": "ASML.AS SAP.DE NOVO-B.CO MC.PA NESN.SW ROG.SW NOVN.SW AZN.L SHEL.L OR.PA TTE.PA SIE.DE HSBA.L RMS.PA ULVR.L SAN.PA ALV.DE AIR.PA SU.PA DTE.DE BP.L GSK.L RIO.L UBSG.SW ZURN.SW ABBN.SW CFR.SW SAN.MC IBE.MC ITX.MC BBVA.MC ENEL.MI ISP.MI UCG.MI RACE.MI ENI.MI BNP.PA CS.PA AI.PA EL.PA KER.PA DG.PA SAF.PA BN.PA MBG.DE BMW.DE VOW3.DE BAS.DE BAYN.DE MUV2.DE DB1.DE IFX.DE ADS.DE RWE.DE EOAN.DE DHL.DE MRK.DE HEN3.DE DBK.DE INGA.AS PRX.AS AD.AS HEIA.AS PHIA.AS ADYEN.AS NOKIA.HE NDA-FI.HE ERIC-B.ST VOLV-B.ST ATCO-A.ST INVE-B.ST EQNR.OL DSV.CO VOD.L LSEG.L BATS.L DGE.L REL.L BARC.L LLOY.L GLEN.L NG.L RR.L CPG.L PRU.L",
    "JP": "7203.T 6758.T 8306.T 6861.T 9984.T 9983.T 8035.T 6501.T 9432.T 8316.T 4063.T 6098.T 7974.T 8058.T 8001.T 6367.T 4502.T 7267.T 6902.T 6954.T 8766.T 4568.T 6273.T 7741.T 6981.T 8031.T 9433.T 4519.T 6702.T 7011.T 8411.T 2914.T 6594.T 4661.T",
    "CA_AU": "RY.TO TD.TO SHOP.TO ENB.TO CNR.TO CP.TO BMO.TO BNS.TO CNQ.TO TRI.TO ATD.TO BHP.AX CBA.AX CSL.AX NAB.AX WBC.AX ANZ.AX WES.AX MQG.AX RIO.AX",
}

BASE = "https://query1.finance.yahoo.com"
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
TYPES = ",".join([
    "trailingTotalRevenue", "trailingNetIncome", "trailingFreeCashFlow", "trailingOperatingIncome",
    "annualTotalRevenue", "annualTotalDebt", "annualStockholdersEquity",
])


def get_json(url, tries=3):
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            if attempt == tries - 1:
                print("FEHLER", url, e, file=sys.stderr)
                return None
            time.sleep(2 + attempt * 3)


def r3(x):
    return None if x is None else round(x, 3)


def fundamentals(sym):
    j = get_json(f"{BASE}/ws/fundamentals-timeseries/v1/finance/timeseries/{urllib.parse.quote(sym)}"
                 f"?type={TYPES}&period1=1577836800&period2={int(time.time()) + 86400 * 400}")
    if not j:
        return None
    o = {}
    for x in (j.get("timeseries") or {}).get("result") or []:
        t = x["meta"]["type"][0]
        arr = [v for v in (x.get(t) or []) if v and v.get("reportedValue")]
        arr.sort(key=lambda v: v["asOfDate"])
        o[t] = [(v["asOfDate"], v["reportedValue"]["raw"]) for v in arr]

    def last(k):
        a = o.get(k) or []
        return a[-1] if a else None

    rev, ni, fcf, opi = (last(k) for k in ("trailingTotalRevenue", "trailingNetIncome", "trailingFreeCashFlow", "trailingOperatingIncome"))
    eq, debt = last("annualStockholdersEquity"), last("annualTotalDebt")
    ar = o.get("annualTotalRevenue") or []
    R = rev[1] if rev else None
    if eq and eq[1] > 0:
        roe = r3(ni[1] / eq[1]) if ni else None
        de = r3((debt[1] if debt else 0) / eq[1])
    elif eq:
        roe, de = -9, 99  # negatives Eigenkapital
    else:
        roe = de = None
    return {
        "nm": r3(ni[1] / R) if R and ni else None,
        "om": r3(opi[1] / R) if R and opi else None,
        "fm": r3(fcf[1] / R) if R and fcf else None,
        "roe": roe,
        "de": de,
        "g": r3(ar[-1][1] / ar[-2][1] - 1) if len(ar) >= 2 and ar[-2][1] > 0 else None,
        "d": rev[0] if rev else (eq[0] if eq else None),
    }


def main(out):
    syms, reg = [], {}
    for k, v in UNIVERSE.items():
        for s in v.split():
            syms.append(s)
            reg[s] = k

    meta, prices = {}, {}
    for b in range(0, len(syms), 20):
        batch = syms[b:b + 20]
        j = get_json(f"{BASE}/v7/finance/spark?symbols={urllib.parse.quote(','.join(batch))}&range=1y&interval=1d")
        for x in ((j or {}).get("spark") or {}).get("result") or []:
            R = (x.get("response") or [None])[0]
            if not R or not R.get("timestamp"):
                continue
            cl, ts = R["indicators"]["quote"][0]["close"], R["timestamp"]
            pairs = [(t, float(f"{c:.5g}")) for t, c in zip(ts, cl) if c is not None]
            if len(pairs) < 150:
                continue
            m = R.get("meta") or {}
            meta[x["symbol"]] = {"n": m.get("shortName") or m.get("longName") or x["symbol"], "cur": m.get("currency"), "time": m.get("regularMarketTime")}
            prices[x["symbol"]] = {
                "c": [p[1] for p in pairs], "t0": pairs[0][0], "t1": pairs[-1][0],
                "d": [0] + [round((b[0] - a[0]) / 86400) for a, b in zip(pairs, pairs[1:])],
            }
        time.sleep(0.5)

    F = {}
    for s in prices:
        f = fundamentals(s)
        if f:
            F[s] = f
        time.sleep(0.2)

    print(f"Kurse: {len(prices)}/{len(syms)}  Bilanzdaten: {len(F)}")
    if len(prices) < len(syms) * 0.8:
        sys.exit("Zu wenige Kurse geladen, data.json bleibt unverändert.")
    data = {"meta": meta, "reg": {s: reg[s] for s in prices}, "F": F, "P": prices,
            "asof": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    with open(out, "w") as fh:
        json.dump(data, fh, separators=(",", ":"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data.json")
