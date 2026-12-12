# Darvas-Radar

Aktienscreener für rund 250 große Aktien aus USA, Europa, Japan, Kanada und Australien.
Zeigt Ausbrüche aus der Darvas-Box nach oben (mit soliden Fundamentaldaten) und nach unten (mit schwachen).

- `index.html`: die Webseite. Sie rechnet alles im Browser aus `data.json`.
- `scripts/sheet_prices.py`: holt die aktuellen Kurse aus dem Google-Kursblatt und schreibt sie in `data.json`.
- `scripts/make_sheet.py`: erzeugt `kursblatt.xlsx` zum Import in Google Sheets.
- `.github/workflows/update.yml`: läuft werktags einmal am Tag nach US-Börsenschluss, holt die Schlusskurse und veröffentlicht die Seite auf GitHub Pages.
- `scripts/browser_fetch.js` + `scripts/assemble.py`: vollständiger Neuabruf von Kursen und Bilanzkennzahlen über Yahoo Finance im Browser der Claude Desktop-App (Yahoo blockt GitHub-Server).
- `scripts/update.py`: derselbe Yahoo-Abruf als Python-Skript für den eigenen Rechner.

## Kurse: automatisch über ein Google-Kursblatt

Yahoo Finance und Stooq lassen sich von GitHub-Servern aus nicht mehr abrufen, kostenlose APIs mit
Schlüssel (Financial Modeling Prep, Twelve Data, Alpha Vantage) decken außerhalb der USA zu wenig ab.
Google Sheets mit `GOOGLEFINANCE` kennt dagegen alle hier verwendeten Börsen.

Einmalig einrichten:

1. `kursblatt.xlsx` in Google Drive hochladen und mit Google Sheets öffnen (Datei → Als Google Tabellen speichern).
2. Datei → Freigeben → Im Web veröffentlichen → Blatt „Kurse“, Format „Kommagetrennte Werte (.csv)“ → Veröffentlichen. Den Link kopieren.
3. Im Repository unter Settings → Secrets and variables → Actions ein Secret `SHEET_CSV_URL` mit diesem Link anlegen.
4. Unter Actions den Workflow einmal von Hand starten (Run workflow).

Danach holt der Workflow werktags um 22:17 UTC (23:17 Uhr deutscher Winterzeit), wenn alle Börsen geschlossen haben,
die Schlusskurse, hängt den neuen Handelstag an und speichert `data.json` im Repository. Ein Reservelauf um 23:47 UTC
greift, falls GitHub den ersten auslässt. Zeilen mit `#N/A` im Blatt haben ein falsches Google-Kürzel (Spalte B), das man direkt im Blatt korrigieren kann.
Kurse, die mehr als 25 % vom letzten Schluss abweichen (falsches Kürzel oder Aktiensplit), werden übersprungen und im Workflow-Log gemeldet.

## Bilanzkennzahlen

Die ändern sich nur quartalsweise und kommen weiterhin aus Yahoo. Zum Auffrischen im Claude-Projekt
„Aktienscreener“ „Bilanzdaten aktualisieren“ schreiben (vollständiger Neuabruf über die Desktop-App, siehe oben).

Keine Anlageberatung.
