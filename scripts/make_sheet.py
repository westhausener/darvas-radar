"""Erzeugt kursblatt.xlsx zum Import in Google Sheets (Spalten: Yahoo-Kürzel, Google-Kürzel, Kurs, Handelstag).

Aufruf: pip install openpyxl && python scripts/make_sheet.py kursblatt.xlsx
Kurs und Handelstag stehen als reine Zahlen im Blatt (Handelstag als Tageszahl), damit das
veröffentlichte CSV unabhängig von der Spracheinstellung des Blatts lesbar bleibt.
"""
import sys

from openpyxl import Workbook

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from update import UNIVERSE  # noqa: E402

EXCHANGE = {
    "AS": "AMS", "DE": "ETR", "CO": "CPH", "PA": "EPA", "SW": "SWX", "L": "LON", "MC": "BME",
    "MI": "BIT", "HE": "HEL", "ST": "STO", "OL": "OSL", "T": "TYO", "TO": "TSE", "AX": "ASX",
}
SPECIAL = {"BRK-B": "NYSE:BRK.B"}


def google(sym):
    if sym in SPECIAL:
        return SPECIAL[sym]
    if "." not in sym:
        return sym
    base, suf = sym.rsplit(".", 1)
    return f"{EXCHANGE[suf]}:{base}"


def main(out):
    wb = Workbook()
    ws = wb.active
    ws.title = "Kurse"
    ws.append(["yahoo", "google", "kurs", "tag"])
    r = 2
    for syms in UNIVERSE.values():
        for s in syms.split():
            ws.append([s, google(s),
                       f'=IFERROR(TO_PURE_NUMBER(GOOGLEFINANCE(B{r},"price")),"")',
                       f'=IFERROR(INT(TO_PURE_NUMBER(GOOGLEFINANCE(B{r},"tradetime"))),"")'])
            r += 1
    wb.save(out)
    print(out, r - 2, "Aktien")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "kursblatt.xlsx")
