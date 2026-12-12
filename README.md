# Darvas-Radar

Aktienscreener für rund 250 große Aktien aus USA, Europa, Japan, Kanada und Australien.
Zeigt Ausbrüche aus der Darvas-Box nach oben (mit soliden Fundamentaldaten) und nach unten (mit schwachen).

- `index.html`: die Webseite. Sie rechnet alles im Browser aus `data.json`.
- `scripts/browser_fetch.js`: holt Kurse und Bilanzkennzahlen von Yahoo Finance. Läuft im Browser der Claude Desktop-App auf `query1.finance.yahoo.com`, weil Yahoo Anfragen von GitHub-Servern blockt.
- `scripts/assemble.py`: setzt die exportierten Teile zu `data.json` zusammen.
- `scripts/update.py`: dieselbe Abfrage als Python-Skript für den eigenen Rechner (funktioniert nicht auf GitHub-Servern).
- `.github/workflows/update.yml`: veröffentlicht die Seite auf GitHub Pages, sobald neue Daten hochgeladen werden.

## Aktualisieren

Der Button „Aktualisieren“ auf der Seite lädt den zuletzt veröffentlichten Datenstand ohne Seiten-Neuladen. Neue Kurse holt er nicht selbst, weil Yahoo keine direkten Abrufe von fremden Webseiten erlaubt.

Für neue Kurse im Claude-Projekt „Aktienscreener“ „aktualisieren“ schreiben. Claude holt die Daten über die Desktop-App, lädt `data.json` hoch, und GitHub veröffentlicht die Seite in ca. 1 Minute neu.

Alternativ auf dem eigenen Rechner: `python scripts/update.py data.json`, dann `data.json` committen und pushen.

Keine Anlageberatung.
