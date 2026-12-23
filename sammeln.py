"""Sammelt kommende Spiele ausschließlich aus Wikidata (CC0) und schreibt daten_klar.json.

Nur Python-Standardbibliothek. Keine anderen Quellen, keine Bilder, keine übernommenen Texte.
Die Ausgabe enthält absichtlich nur Anzahlen (das Protokoll ist öffentlich).
"""
import datetime as dt
import http.client
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

KENNUNG = {"User-Agent": "GamingReleasesViewer/1.0 (non-commercial bot, one run per day)"}
SPARQL = "https://query.wikidata.org/sparql"
API = "https://www.wikidata.org/w/api.php"
AUSGABE = "daten_klar.json"
ALT = "alt_klar.json"      # entschlüsselter Stand des letzten Laufs (nur für "neu eingetragen")
RUECKBLICK = 30            # Tage
VORAUS = 3                 # Jahre; filtert Unsinnsdaten wie "Jahr 6969"
GEDULD = {"maxlag": int(os.environ.get("WARTEN_MINUTEN") or 40)}    # so viele Minuten insgesamt auf überlastete Server warten
MINDESTENS = 100           # weniger = Störung, dann bleibt die alte Seite online
TYPEN = {
    "Q7889": "",              # Computerspiel
    "Q4393107": "neufassung",  # Remake
    "Q65963104": "neufassung", # Remaster
    "Q16070115": "",          # Spielesammlung
    "Q209163": "erweiterung",  # Erweiterung
    "Q1066707": "erweiterung", # DLC
}
EARLY_ACCESS = "Q17042291"
MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
          "September", "Oktober", "November", "Dezember"]


def hole(url, versuche=8):
    nr = 0
    while True:
        nr += 1
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=KENNUNG), timeout=90) as r:
                d = json.load(r)
            if d.get("error", {}).get("code") != "maxlag":
                return d
            # Server überlastet: Wikidata bittet Programme, dann einfach zu warten (Manual:Maxlag_parameter)
            nr -= 1
            GEDULD["maxlag"] -= 1
            if GEDULD["maxlag"] < 0:
                break
            warten = 60
            art = d["error"]
            print("Rückstand:", art.get("lag"), "s · Art:", art.get("type"), "·", art.get("host"), flush=True)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504):
                raise
            try:
                warten = int(e.headers.get("Retry-After") or 0)
            except ValueError:
                warten = 0
            warten = max(warten, 75)       # Begrenzung respektieren, nie schneller nachfragen
        except (OSError, http.client.HTTPException, json.JSONDecodeError):
            warten = 75
        if nr == versuche or warten > 600:
            break
        print(f"Wikidata ausgelastet, warte {warten} s", flush=True)
        time.sleep(warten)
    raise RuntimeError("Wikidata nicht erreichbar")


def entities(ids, props):
    fertig = {}
    ids = list(ids)
    for i in range(0, len(ids), 50):
        d = hole(API + "?" + urllib.parse.urlencode({
            "action": "wbgetentities", "format": "json", "maxlag": "5",
            "ids": "|".join(ids[i:i + 50]), "props": props}))
        if "entities" not in d:
            raise RuntimeError("Unerwartete Antwort von Wikidata")
        fertig.update(d["entities"])
        time.sleep(1)
    return fertig


def finde_ids(heute):
    von = heute - dt.timedelta(days=RUECKBLICK)
    q = f"""SELECT DISTINCT ?s WHERE {{
  VALUES ?t {{ {' '.join('wd:' + t for t in TYPEN)} }}
  ?s wdt:P31 ?t; p:P577/psv:P577 [wikibase:timeValue ?d; wikibase:timePrecision ?g].
  FILTER(?d >= "{min(von, heute.replace(month=1, day=1))}T00:00:00Z"^^xsd:dateTime && ?d < "{heute.year + VORAUS}-01-01T00:00:00Z"^^xsd:dateTime)
  FILTER((?g = 11 && ?d >= "{von}T00:00:00Z"^^xsd:dateTime)
      || (?g = 10 && ?d >= "{heute.replace(day=1)}T00:00:00Z"^^xsd:dateTime) || ?g = 9)
}}"""
    d = hole(SPARQL + "?" + urllib.parse.urlencode({"format": "json", "query": q}))
    return sorted({b["s"]["value"].rsplit("/", 1)[1] for b in d["results"]["bindings"]})


def wert(schnipsel):
    return (schnipsel.get("datavalue") or {}).get("value")


def aussagen(e, p):
    """Gültige Aussagen; gibt es bevorzugte, nur diese."""
    l = [s for s in e.get("claims", {}).get(p, []) if s["rank"] != "deprecated" and wert(s["mainsnak"])]
    return [s for s in l if s["rank"] == "preferred"] or l


def verweise(e, p):
    return list(dict.fromkeys(wert(s["mainsnak"])["id"] for s in aussagen(e, p)))


def zusatz(s, p):
    return [wert(q)["id"] for q in s.get("qualifiers", {}).get(p, []) if wert(q)]


def name(e):
    l = e.get("labels", {})
    for sprache in ("de", "mul", "en"):
        if sprache in l:
            return l[sprache]["value"]
    return next((x["value"] for x in l.values()), "")


def termine(e):
    """Alle nicht verworfenen Termine: (erster Tag, letzter Tag, Genauigkeit, Aussage)."""
    fertig = []
    for s in e.get("claims", {}).get("P577", []):
        v = wert(s["mainsnak"])
        if s["rank"] == "deprecated" or not v or v["precision"] not in (9, 10, 11) or v["time"][0] != "+":
            continue
        try:
            j, m, t = (int(x) for x in v["time"][1:].split("T")[0].split("-"))
            if v["precision"] == 11:
                a = b = dt.date(j, m, t)
            elif v["precision"] == 10:
                a = dt.date(j, m, 1)
                b = dt.date(j + m // 12, m % 12 + 1, 1) - dt.timedelta(days=1)
            else:
                a, b = dt.date(j, 1, 1), dt.date(j, 12, 31)
        except ValueError:
            continue
        fertig.append((a, b, v["precision"], s))
    return fertig


def waehle(alle, heute):
    """Nächster kommender Termin, sonst letzter der vergangenen Tage. Genaue Termine gehen vor."""
    grenze = dt.date(heute.year + VORAUS, 1, 1)
    genau_raus = any(g == 11 and a < heute for a, b, g, s in alle)
    kommend = [x for x in alle if x[1] >= heute and x[0] < grenze]
    # "2026" im Dezember 2026 sagt nichts mehr aus; und wer schon erschienen ist, dessen
    # ungenaue Angabe für das laufende Jahr/den laufenden Monat meint meist genau diese Veröffentlichung
    kommend = [x for x in kommend if x[2] == 11 or x[0] > heute or
               (not genau_raus and (x[2] == 10 or heute.month < 10))]
    if kommend:
        return min(kommend, key=lambda x: (-(x[2] == 11), x[0]))
    vorbei = [x for x in alle if x[2] == 11 and heute - dt.timedelta(days=RUECKBLICK) <= x[0] < heute]
    return max(vorbei, key=lambda x: x[0]) if vorbei else None


def main():
    heute = dt.datetime.now(dt.timezone.utc).date()
    try:
        with open(ALT, encoding="utf-8") as f:
            alt = {e["id"]: e.get("gefunden", "") for e in json.load(f)["eintraege"]}
    except (OSError, ValueError, KeyError):
        alt = None
    ids = finde_ids(heute)
    print("Treffer bei Wikidata:", len(ids), flush=True)
    if len(ids) < MINDESTENS:
        raise RuntimeError("Zu wenige Treffer, vermutlich Störung")
    spiele = entities(ids, "labels|claims|sitelinks")

    roh = []
    for q, e in spiele.items():
        alle = termine(e)
        gewaehlt = waehle(alle, heute)
        if not gewaehlt or not name(e):
            continue
        a, _, genau, _ = gewaehlt
        # gleicher Tag kann mehrfach vorkommen (je Plattform eine Aussage)
        gleich = [s for x, _, g, s in alle if (x, g) == (a, genau)]
        frueher = any(b < a for _, b, _, _ in alle)
        art = next((TYPEN[t] for t in verweise(e, "P31") if TYPEN.get(t)), "")
        if any(EARLY_ACCESS in zusatz(s, "P3831") + zusatz(s, "P518") for s in gleich):
            art = "earlyaccess"
        elif not art:
            art = "neuauflage" if frueher else "release"
        pl = [zusatz(s, "P400") for s in gleich]
        plattform = list(dict.fromkeys(p for l in pl for p in l)) if all(pl) else verweise(e, "P400")
        roh.append((q, e, a, genau, art, plattform))

    gesucht = sorted({x for q, e, a, g, art, pl in roh
                      for x in pl + verweise(e, "P136") + verweise(e, "P178") + verweise(e, "P123")})
    namen = {q: name(e) for q, e in entities(gesucht, "labels").items()}
    liste = lambda l: [namen[x] for x in l if namen.get(x)]

    eintraege = []
    for q, e, a, genau, art, pl in roh:
        steam = next((wert(s["mainsnak"]) for s in aussagen(e, "P1733")), "")
        seite = next((wert(s["mainsnak"]) for s in aussagen(e, "P856")), "")
        eintraege.append({
            "id": q, "name": name(e), "art": art,
            "datum": a.isoformat() if genau == 11 else "",
            "ab": a.isoformat(),
            "datum_text": "" if genau == 11 else f"{MONATE[a.month - 1]} {a.year}" if genau == 10 else str(a.year),
            "genres": liste(verweise(e, "P136")), "plattformen": liste(pl),
            "entwickler": liste(verweise(e, "P178")), "publisher": liste(verweise(e, "P123")),
            "steam": steam if str(steam).isdigit() else "",
            "webseite": seite if str(seite).startswith(("https://", "http://")) else "",
            "bekannt": len(e.get("sitelinks", {})),
            "gefunden": "" if alt is None else alt.get(q, heute.isoformat()),
        })
    if len(eintraege) < MINDESTENS:
        raise RuntimeError("Zu wenige Einträge, vermutlich Störung")
    eintraege.sort(key=lambda e: (e["ab"], e["name"]))
    with open(AUSGABE, "w", encoding="utf-8") as f:
        json.dump({"aktualisiert": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                   "eintraege": eintraege}, f, ensure_ascii=False)
    kommend = [e for e in eintraege if not e["datum"] or e["datum"] >= heute.isoformat()]
    print(f"Einträge: {len(eintraege)} · kommend: {len(kommend)} · davon taggenau: "
          f"{sum(1 for e in kommend if e['datum'])} · Verlauf: {'ja' if alt is not None else 'nein'}")


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    try:
        main()
    except RuntimeError as fehler:
        print("ABBRUCH:", fehler)
        sys.exit(1)
