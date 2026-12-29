#!/usr/bin/env python3
"""Ergänzt orte.json um Koordinaten für alle Orte aus events.json (für die Karte).

Läuft beim Netlify-Deploy (siehe netlify.toml) und ändert nur die veröffentlichte
Kopie von orte.json, nichts im Repository.
- Schlüssel ist die Adresse eines Termins (oder, wenn leer, der Ortsname).
- Vorhandene Einträge werden nie überschrieben: Hand-Korrekturen bleiben erhalten.
- Quelle: Nominatim (OpenStreetMap), höchstens 1 Anfrage pro Sekunde, höchstens
  MAX neue Orte pro Lauf. Fehler brechen den Deploy nie ab.
"""
import json, re, sys, time, urllib.parse, urllib.request

UA = "rostock-wasgeht.de Ortsdaten (https://rostock-wasgeht.de)"
VIEWBOX = "11.95,54.25,12.35,54.04"  # Rostock inkl. Warnemünde
MAX = 150

def key_of(e):
    return (e.get("adresse") or "").strip() or (e.get("ort") or "").strip()

def queries(e):
    a = (e.get("adresse") or "").strip()
    o = (e.get("ort") or "").strip()
    out = []
    if a:
        c = re.sub(r"\(.*?\)", "", a)
        c = re.sub(r"(\d+)\s*[–\-/]\s*\d+", r"\1", c)
        c = c.replace("Str.", "Straße").replace("str.", "straße").replace("Vögenteich", "Vögtenteich")
        c = re.sub(r"(\d+)\s+([A-Za-z])\b", r"\1\2", c)
        out.append(c.strip(" ,"))
    if o:
        o2 = re.sub(r"^mobil\s*–\s*Treffpunkt\s*", "", o)
        o2 = re.sub(r"\(.*?\)", "", o2)
        for part in re.split(r"[;–]", o2):
            part = part.strip()
            if part:
                out.append(part + ", Rostock")
    if a:
        street = out[0].split(",")[0]
        out.append(re.sub(r"\s+\d.*$", "", street).strip() + ", Rostock")
    seen, res = set(), []
    for q in out:
        if q and q not in seen:
            seen.add(q); res.append(q)
    return res

def nominatim(q):
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"q": q, "format": "jsonv2", "limit": 1, "countrycodes": "de", "viewbox": VIEWBOX, "bounded": 1})
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "de"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.load(r)
    finally:
        time.sleep(1.1)
    return data[0] if data else None

def main(events_path="events.json", orte_path="orte.json"):
    events = json.load(open(events_path, encoding="utf-8"))["events"]
    try:
        orte = json.load(open(orte_path, encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        orte = {}
    neu = fehl = 0
    for e in events:
        if e.get("status") == "rot" or neu + fehl >= MAX:
            continue
        k = key_of(e)
        if not k or k in orte:
            continue
        qs, hit = queries(e), None
        for i, q in enumerate(qs):
            try:
                hit = nominatim(q)
            except Exception as ex:
                print("Fehler bei", q, ex, file=sys.stderr)
                hit = None
            if hit:
                genau = i == 0 and (bool(e.get("adresse")) or "Straße" not in q)
                orte[k] = {"lat": round(float(hit["lat"]), 6), "lon": round(float(hit["lon"]), 6),
                           "genau": genau, "suche": q, "gefunden": (hit.get("display_name") or "")[:160]}
                neu += 1
                print("OK ", k, "->", q)
                break
        if not hit:
            fehl += 1
            print("-- nicht gefunden:", k)
    with open(orte_path, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(orte.items())), f, ensure_ascii=False, indent=1)
    print(neu, "neue Orte,", fehl, "nicht gefunden")

if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except Exception as ex:  # der Deploy darf nie daran scheitern
        print("Ortssuche übersprungen:", ex, file=sys.stderr)
