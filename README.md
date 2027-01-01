# Rostock.wasgeht

Veranstaltungskalender für Rostock: Was geht heute, diese Woche und im ganzen Jahr – von der KTV über die Südstadt bis Warnemünde.

## Inhalt

- `index.html` – die Homepage als einzelne Datei (HTML, CSS und JavaScript, ohne Build-Schritt)
  - **Diese Woche**: Tagesauswahl, Suche, Filter nach Kategorie und Stadtteil, Terminliste mit Haltestelle
  - **Jahreskalender** (`index.html#jahr`): Monatsansicht mit Terminbalken oder Listenansicht, gleiche Filter
  - **Karte** (`index.html#karte`): Veranstaltungsorte als Nadeln in den Kategoriefarben (Leaflet + OpenStreetMap), Zeitraum- und Kategoriefilter, freiwillig „Was ist in meiner Nähe?“ (Standort bleibt im Browser)
  - **Termin eintragen**: Formular (noch nicht angebunden)
- `fonts/` – lokal eingebundene Schriften (Big Shoulders Display, Instrument Sans, JetBrains Mono) als WOFF2 mit `fonts.css`; Lizenz: SIL Open Font License 1.1 (`OFL-*.txt`). Es werden keine Schriften von Google-Servern geladen.

## Ansehen

`index.html` im Browser öffnen. Für GitHub Pages: Settings → Pages → Branch `main`, Ordner `/`.

## Termine

- `events.json` – alle Termine, gepflegt vom Prüfgremium (Sammler, Prüfer, Redaktion)
- Auf der Seite erscheinen nur Termine mit `"status": "gruen"`
- Testmodus: `?test=1` an die Adresse hängen, dann werden auch gelbe Termine (wartet auf Freigabe) angezeigt
- Optionale Felder: `datum_bis`, `wochentage` (0 = So … 6 = Sa), `nur_gerade_tage`, `zusatzdaten`, `abgesagt`, `highlight`, `anzeige`
- **Highlights** (Karte oben auf der Startseite): 5 Termine der nächsten 7 Tage, automatisch gemischt nach Tag, Ort und Kategorie. `"highlight": true` setzt einen Termin fest nach vorn, `"anzeige": true` ist für bezahlte Plätze: steht immer zuerst und trägt sichtbar „Anzeige“. Beides wirkt nur, solange der Termin in den nächsten 7 Tagen liegt.

Lokal ansehen: Wegen `fetch` die Seite über einen kleinen Server öffnen (z. B. `python3 -m http.server`), nicht per Doppelklick.

## Veröffentlichen

Jeder Merge nach `main` löst bei Netlify eine Veröffentlichung aus und verbraucht Guthaben (Credits). Änderungen deshalb möglichst bündeln. Ist das Guthaben leer, überspringt Netlify die Veröffentlichung („Deploy skipped“) und holt sie nicht von selbst nach: Dann geht alles mit der nächsten Veröffentlichung live. Nach jedem Merge auf rostock-wasgeht.de nachsehen.

## Karte und Orte

- `orte.json` – Koordinaten je Adresse (Schlüssel: Feld `adresse`, sonst `ort`). Fehlende Orte sucht `tools/geocode.py` beim Netlify-Deploy automatisch bei OpenStreetMap (Nominatim); vorhandene Einträge werden nie überschrieben, Korrekturen also einfach dort eintragen.
- Termine ohne Koordinaten erscheinen in der Liste unter der Karte unter „noch nicht auf der Karte“.
- `vendor/leaflet/` – Leaflet 1.9.4 (BSD-2-Lizenz), lokal eingebunden; wird erst beim Öffnen der Karte geladen.
