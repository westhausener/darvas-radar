# Darvas-Radar

Aktienscreener für rund 250 große Aktien aus USA, Europa, Japan, Kanada und Australien.
Zeigt Ausbrüche aus der Darvas-Box nach oben (mit soliden Fundamentaldaten) und nach unten (mit schwachen).

- `index.html`: die Webseite. Sie rechnet alles im Browser aus `data.json`.
- `scripts/update.py`: holt Kurse und Bilanzkennzahlen von Yahoo Finance (öffentlich, nur Python-Standardbibliothek).
- `.github/workflows/update.yml`: läuft werktags alle 2 Stunden und auf Knopfdruck, holt frische Daten und veröffentlicht die Seite auf GitHub Pages.

## Einrichten (einmalig)

1. Repository auf GitHub anlegen (öffentlich, damit GitHub Pages und Actions kostenlos sind) und diese Dateien hochladen.
2. Settings → Pages → Build and deployment → Source: **GitHub Actions**.
3. Actions → „Daten aktualisieren und veröffentlichen“ → **Run workflow**.
4. Nach ca. 3 Minuten ist die Seite unter `https://<dein-name>.github.io/<repo-name>/` erreichbar.

## Sofort aktualisieren

Auf der Seite auf „Jetzt aktualisieren“ klicken. Das öffnet den Workflow auf GitHub, dort „Run workflow“ wählen und die Seite nach ein paar Minuten neu laden.

Keine Anlageberatung.
