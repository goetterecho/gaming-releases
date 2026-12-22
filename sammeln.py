"""Sammelt kommende Spiele, Playtests, Demos, Betas und Ankündigungen.

Quellen (alle ohne Konto und ohne API-Schlüssel):
  - Steam-Store (kommende Spiele, Demos, Playtests, Genres)
  - RSS-Feeds von Gaming-Seiten (Alpha/Beta/Playtest/Ankündigungen)
  - YouTube-Kanal-Feeds von Trailer-Kanälen (direkte Trailer-Links)

Aufruf:  python sammeln.py          (dauert ca. 1-2 Minuten)
Ergebnis: data.js + data.json neben index.html
Nur Python-Standardbibliothek, nichts installieren.
"""
import datetime as dt
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from itertools import zip_longest
from pathlib import Path

ORDNER = Path(__file__).resolve().parent
UA = {"User-Agent": "GamingReleasesViewer/0.1 (private Uebersicht)"}
PAUSE_STEAM = 1.2          # Sekunden zwischen Steam-Anfragen (höflich bleiben)
STEAM_SUCHE_SEITEN = 28    # je 100 kommende Spiele nach Datum; ab 30 schnellen Abrufen bremst Steam
STEAM_MERKEN_TAGE = 14     # Spiele ohne Termin so lange behalten, auch wenn Steam sie gerade nicht listet
STEAM_MERKEN_MAX = 3000    # höchstens so viele davon (beliebte zuerst), damit die Seite am Handy flott bleibt
NEWS_TAGE = 30             # wie lange News-Einträge aufgehoben werden
RELEASE_NACHLAUF_TAGE = 30 # erschienene Spiele noch so lange zeigen
try:
    from zoneinfo import ZoneInfo
    BERLIN = ZoneInfo("Europe/Berlin")       # auf dem Server vorhanden
except Exception:  # noqa: BLE001            (Windows ohne Zeitzonen-Daten)
    BERLIN = dt.timezone(dt.timedelta(hours=1))
JETZT = dt.datetime.now(dt.timezone.utc)

# --------------------------------------------------------------------------- Hilfen

def hole(url, timeout=30, versuche=2):
    letzter = None
    for i in range(versuche):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            letzter = e
            time.sleep(2 + i * 3)
    raise letzter


def steam_api(dienst, eingabe):
    url = (f"https://api.steampowered.com/{dienst}/v1/?input_json="
           + urllib.parse.quote(json.dumps(eingabe, separators=(",", ":"))))
    daten = json.loads(hole(url, timeout=60))
    time.sleep(PAUSE_STEAM)
    return daten.get("response", {})


def text_kurz(s, n=220):
    s = re.sub(r"<[^>]+>", " ", s or "")
    s = html.unescape(re.sub(r"\s+", " ", s)).strip()
    return s if len(s) <= n else s[: n - 1].rsplit(" ", 1)[0] + " …"


def yt_suche(name):
    return "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(f"{name} trailer")


def norm(s):
    return re.sub(r"[^a-z0-9äöüß]+", " ", (s or "").lower()).strip()


def log(*a):
    print(*a, flush=True)


# --------------------------------------------------------------------------- Steam

# Englische Steam-Tag-Namen, die als Genre gelten (Rest wie „Singleplayer“ wird ignoriert)
GENRE_TAGS = {
    "Action", "Adventure", "RPG", "Action RPG", "JRPG", "Strategy", "Simulation", "Casual", "Indie",
    "Sports", "Racing", "Massively Multiplayer", "MMORPG", "Puzzle", "Shooter", "FPS", "Third-Person Shooter",
    "Horror", "Survival Horror", "Survival", "Platformer", "Open World", "Roguelike", "Roguelite",
    "Action Roguelike", "Fighting", "Sandbox", "Card Game", "Deckbuilding", "Visual Novel", "Tower Defense",
    "City Builder", "Colony Sim", "Building", "Base Building", "Crafting", "Soulslike", "Metroidvania",
    "Hack and Slash", "Stealth", "Battle Royale", "MOBA", "Turn-Based Strategy", "Real Time Tactics",
    "Turn-Based Tactics", "Grand Strategy", "4X", "RTS", "Farming Sim", "Life Sim", "Dating Sim",
    "Rhythm", "Music", "Party Game", "Point & Click", "Walking Simulator", "Mystery", "Detective",
    "Sci-fi", "Fantasy", "Dark Fantasy", "Post-apocalyptic", "Space", "Automation", "Management",
    "Tycoon", "Economy", "Bullet Hell", "Shoot 'Em Up", "Beat 'em up", "Arcade", "Educational",
    "Hidden Object", "Interactive Fiction", "Choose Your Own Adventure", "Extraction Shooter",
    "Hero Shooter", "Looter Shooter", "Tactical", "Military", "Mech", "Zombies", "Cozy",
    "Party-Based RPG", "CRPG", "Dungeon Crawler", "Board Game", "Trading Card Game", "Auto Battler",
    "Driving", "Flight", "Naval", "Fishing", "Hunting", "Pixel Graphics", "Anime", "VR",
    "Multiplayer", "Co-op", "Online Co-Op", "PvP", "Free to Play", "Early Access",
}


def steam_tag_namen():
    en = steam_api("IStoreService/GetTagList", {"language": "english"}).get("tags", [])
    de = steam_api("IStoreService/GetTagList", {"language": "german"}).get("tags", [])
    de_name = {t["tagid"]: t["name"] for t in de}
    erlaubt = {}
    for t in en:
        if t["name"] in GENRE_TAGS:
            erlaubt[t["tagid"]] = de_name.get(t["tagid"], t["name"])
    return erlaubt


KONTEXT = {"language": "german", "country_code": "DE"}


def steam_kommende_ids():
    """Beliebte kommende Spiele. Nur Sortierung 12 (meist mit Termin) und 20 (meist ohne Termin) liefern
    bei jedem Abruf dieselbe Liste; 10, 11 und 13 würfeln fast alles durch (gemessen 22.12.2026)."""
    listen = []
    for sortierung in (12, 20):
        r = steam_api("IStoreQueryService/Query", {
            "query": {"start": 0, "count": 1000, "sort": sortierung,
                      "filters": {"coming_soon_only": True, "type_filters": {"include_games": True}}},
            "context": KONTEXT})
        listen.append([i["appid"] for i in r.get("ids", [])])
        log(f"  Steam beliebt (Sortierung {sortierung}): {len(listen[-1])}")
    gemischt = [a for paar in zip_longest(*listen) for a in paar if a]
    return list(dict.fromkeys(gemischt))


def steam_suche_ids():
    """Steam-Suche „Demnächst“: nach Erscheinungsdatum sortiert, nächste Termine zuerst."""
    ids = []
    for seite in range(STEAM_SUCHE_SEITEN):
        url = ("https://store.steampowered.com/search/results/?filter=comingsoon&infinite=1&count=100"
               f"&start={seite * 100}&cc=de&l=german&category1=998")
        try:
            d = json.loads(hole(url, timeout=60))
        except Exception as ex:  # noqa: BLE001
            log(f"  Steam-Suche Seite {seite + 1}: FEHLER {type(ex).__name__}")
            break
        neu = re.findall(r'data-ds-appid="(\d+)"', d.get("results_html", ""))
        ids += [int(x) for x in neu]
        time.sleep(PAUSE_STEAM)
        if len(neu) < 100:
            break
    ids = list(dict.fromkeys(ids))
    log(f"  Steam-Suche nach Datum: {len(ids)} verschiedene")
    return ids


def steam_details(appids):
    alle = []
    for i in range(0, len(appids), 100):
        teil = appids[i:i + 100]
        r = steam_api("IStoreBrowseService/GetItems", {
            "ids": [{"appid": a} for a in teil], "context": KONTEXT,
            "data_request": {"include_release": True, "include_basic_info": True, "include_tag_count": 20,
                             "include_assets": True, "include_trailers": True, "include_platforms": True}})
        alle += [x for x in r.get("store_items", []) if x.get("success") == 1 and x.get("visible", True)]
        if (i // 100) % 5 == 4:
            log(f"  Steam Details: {len(alle)} von {len(appids)}")
    return alle


MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September",
          "Oktober", "November", "Dezember"]


def steam_datum(item):
    rel = item.get("release") or {}
    ts = rel.get("steam_release_date") or rel.get("original_release_date")
    art = rel.get("coming_soon_display", "date_full")
    if not ts:
        return None, (rel.get("custom_release_date_message") or "Termin offen")
    d = dt.datetime.fromtimestamp(ts, BERLIN).date()
    if art == "date_full":
        return d.isoformat(), None
    if art == "date_month":
        return None, f"{MONATE[d.month - 1]} {d.year}"
    if art == "date_quarter":
        return None, f"Q{(d.month - 1) // 3 + 1} {d.year}"
    if art == "date_year":
        return None, str(d.year)
    return None, (rel.get("custom_release_date_message") or "Demnächst")


def steam_bild(item):
    a = item.get("assets") or {}
    fmt, datei = a.get("asset_url_format"), a.get("header") or a.get("main_capsule")
    if not fmt or not datei:
        return ""
    return "https://shared.akamai.steamstatic.com/store_item_assets/" + fmt.replace("${FILENAME}", datei)


def steam_plattformen(item):
    p = item.get("platforms") or {}
    aus = ["PC"]
    if p.get("mac"):
        aus.append("Mac")
    if p.get("steamos_linux"):
        aus.append("Linux")
    return aus


def steam_eintrag(item, tags, art, eltern=None):
    b = item.get("basic_info") or {}
    quelle = eltern or item
    datum, datum_text = steam_datum(item) if art == "release" else (None, None)
    genres = [tags[t] for t in (quelle.get("tagids") or []) if t in tags][:6]
    if item.get("is_early_access") and art == "release":
        genres = ["Early Access"] + [g for g in genres if g != "Early Access"]
    name = (eltern or item).get("name", "").strip()
    seite = f"https://store.steampowered.com/app/{(eltern or item)['appid']}/"
    if art == "playtest":
        datum_text = "Anmeldung auf Steam"
        text = "Steam-Playtest: Auf der Steam-Seite „Zugriff anfordern“ drücken. " + text_kurz(
            ((eltern or {}).get("basic_info") or {}).get("short_description") or b.get("short_description"), 160)
    elif art == "demo":
        datum_text = "Demo spielbar"
        text = "Kostenlose Demo auf Steam. " + text_kurz(
            ((eltern or {}).get("basic_info") or {}).get("short_description") or b.get("short_description"), 160)
    else:
        text = text_kurz(b.get("short_description"), 170)
    hb = (eltern or {}).get("basic_info") or b
    return {
        "id": f"steam-{art}-{item['appid']}",
        "name": name,
        "art": art,
        "datum": datum,
        "datum_text": datum_text,
        "genres": genres,
        "plattformen": steam_plattformen(eltern or item),
        "entwickler": [d["name"] for d in hb.get("developers", []) if d.get("name")],
        "publisher": [d["name"] for d in hb.get("publishers", []) if d.get("name")],
        "bild": steam_bild(eltern or item) or steam_bild(item),
        "steam_url": seite,
        "trailer_url": "",
        "quelle_name": "Steam",
        "beschreibung": text,
        "gefunden": None,
    }


def steam_sammeln():
    log("Steam …")
    tags = steam_tag_namen()
    beliebt = steam_kommende_ids()  # Reihenfolge = Beliebtheit auf Steam
    rang = {a: i + 1 for i, a in enumerate(beliebt)}
    # Steams Listen wechseln von Abruf zu Abruf. Bekannte Spiele deshalb immer mitprüfen,
    # damit keins von einem Tag zum anderen verschwindet.
    tag = JETZT.astimezone(BERLIN).date()
    heute = tag.isoformat()
    grenze = (tag - dt.timedelta(days=STEAM_MERKEN_TAGE)).isoformat()
    bekannt, ohne_termin, gesehen = [], [], {}
    for e in alte_daten():
        if not e["id"].startswith("steam-release-"):
            continue
        appid = int(e["id"].rsplit("-", 1)[1])
        zuletzt = e.get("gesehen") or heute
        if (e["datum"] >= heute) if e.get("datum") else (zuletzt >= grenze):
            (bekannt if e.get("datum") else ohne_termin).append(appid)
            gesehen[appid] = zuletzt
            if e.get("rang"):
                rang.setdefault(appid, e["rang"])
    gelistet = list(dict.fromkeys(steam_suche_ids() + beliebt))
    gesehen.update((a, heute) for a in gelistet)
    schon = set(gelistet)
    ohne_termin = sorted((a for a in ohne_termin if a not in schon), key=lambda a: rang.get(a, 10**9))
    ids = list(dict.fromkeys(gelistet + bekannt + ohne_termin[:STEAM_MERKEN_MAX]))
    log(f"  Steam: {len(gelistet)} gelistet, {len(ids) - len(gelistet)} weitere schon bekannt")
    items = steam_details(ids)
    zu_alt = (tag - dt.timedelta(days=RELEASE_NACHLAUF_TAGE)).isoformat()
    items = [x for x in items if (steam_datum(x)[0] or heute) >= zu_alt]  # längst erschienen: raus
    nach_id = {x["appid"]: x for x in items}
    eintraege = [dict(steam_eintrag(x, tags, "release"), rang=rang.get(x["appid"]),
                      gesehen=gesehen.get(x["appid"])) for x in items
                 if x.get("type", 0) == 0 and (x.get("name") or "").strip()]
    # Playtests + Demos der kommenden Spiele
    extra, eltern_von = [], {}
    for x in items:
        rel = x.get("related_items") or {}
        for p in rel.get("playtests", []) or []:
            extra.append(p["appid"]); eltern_von[p["appid"]] = (x["appid"], "playtest")
        for d in rel.get("demos", []) or []:
            extra.append(d["appid"]); eltern_von[d["appid"]] = (x["appid"], "demo")
    log(f"  Steam Playtests/Demos prüfen: {len(extra)}")
    for x in steam_details(list(dict.fromkeys(extra))):
        eltern_id, art = eltern_von.get(x["appid"], (None, None))
        if eltern_id is None or (x.get("release") or {}).get("is_coming_soon"):
            continue  # noch nicht spielbar
        eltern = nach_id.get(eltern_id)
        if eltern and (eltern.get("name") or "").strip():
            eintraege.append(dict(steam_eintrag(x, tags, art, eltern), rang=rang.get(eltern_id)))
    log(f"  Steam fertig: {len(eintraege)} Einträge")
    return eintraege


# --------------------------------------------------------------------------- RSS-Feeds

FEEDS = [  # (Name, URL, Plattform-Hinweis, nur_passende)
    ("Alpha Beta Gamer", "https://www.alphabetagamer.com/feed/", [], False),
    ("MassivelyOP Beta", "https://massivelyop.com/tag/beta/feed/", ["PC"], True),
    ("MassivelyOP", "https://massivelyop.com/feed/", ["PC"], True),
    ("MMORPG.com", "https://www.mmorpg.com/rss", ["PC"], True),
    ("Gematsu", "https://www.gematsu.com/feed", [], True),
    ("Siliconera", "https://www.siliconera.com/feed/", [], True),
    ("PC Gamer", "https://www.pcgamer.com/rss/", ["PC"], True),
    ("Rock Paper Shotgun", "https://www.rockpapershotgun.com/feed", ["PC"], True),
    ("Eurogamer", "https://www.eurogamer.net/feed", [], True),
    ("IGN", "https://feeds.feedburner.com/ign/all", [], True),
    ("GameSpot", "https://www.gamespot.com/feeds/game-news/", [], True),
    ("GamesRadar", "https://www.gamesradar.com/feeds.xml", [], True),
    ("PlayStation Blog", "https://blog.playstation.com/feed/", ["PlayStation"], True),
    ("Xbox Wire", "https://news.xbox.com/en-us/feed/", ["Xbox"], True),
    ("Nintendo Life", "https://www.nintendolife.com/feeds/latest", ["Switch"], True),
    ("Push Square", "https://www.pushsquare.com/feeds/latest", ["PlayStation"], True),
    ("Pure Xbox", "https://www.purexbox.com/feeds/latest", ["Xbox"], True),
    ("IndieGamesPlus", "https://indiegamesplus.com/feed/", [], True),
    ("Rogueliker", "https://rogueliker.com/feed/", [], True),
    ("itch.io Featured", "https://itch.io/feed/featured.xml", ["PC"], False),
    # GameStar + GamePro: sperren automatische Abrufe von GitHub (403), daher nicht dabei
    ("PC Games", "https://www.pcgames.de/feed.cfm?menu_alias=home/", [], True),
    ("Mein-MMO", "https://mein-mmo.de/feed/", [], True),
]

# Reihenfolge = Vorrang (erstes Treffer-Wort gewinnt)
ARTEN_WOERTER = [
    ("playtest", r"play ?tests?|playtesting|spieletest|testwochenende|test weekend|insider program"),
    ("alpha", r"pre-alpha|closed alpha|alpha ?tests?|alpha|technical test|tech test|technischer test"),
    ("beta", r"closed beta|open beta|beta ?tests?|beta|stress ?test|server slam|network test|"
             r"geschlossene beta|offene beta|cbt|obt"),
    ("demo", r"demos?|next fest|free weekend|gratis-wochenende|probeversion|anspielbar|prologue"),
    ("release", r"release date|releasetermin|erscheinungstermin|erscheint|launches|launching|out now|"
                r"available now|ab sofort|jetzt erhältlich|full release|leaves early access|verschoben|delayed|"
                r"release"),
    ("ankuendigung", r"announced|announces|announce|reveal(?:ed|s)?|world premiere|first look|teaser|"
                     r"angekündigt|kündigt|enthüllt|vorgestellt|in development|in entwicklung|trailer"),
]
ARTEN_RE = [(a, re.compile(r"\b(?:" + w + r")\b", re.I)) for a, w in ARTEN_WOERTER]
AUSSCHLUSS = re.compile(
    r"\b(review|reviews|im test|test:|tested|guide|how to|walkthrough|tipps|tips|deals?|sale|rabatt|angebot|"
    r"angebote|cheapest|best .* of 20\d\d|ranked|codes|wordle|quiz|patch notes|tier list|lösung|komplettlösung|"
    r"black friday|preis|price drop|special:|staffel|folge|episode|kapitel|manga|anime series|movie|film|"
    r"tv series|tv show|uniqlo|merch|lego|worst|layoffs?|entlassungen|leak|gerücht|rumou?r)\b", re.I)
# Begriffe, die für sich allein kein Spiel-Ereignis sind
NUR_WENN_SPIEL = {"ankuendigung", "release"}

NS = {"media": "http://search.yahoo.com/mrss/", "content": "http://purl.org/rss/1.0/modules/content/",
      "atom": "http://www.w3.org/2005/Atom"}


def art_erkennen(titel, text, nur_passende):
    if AUSSCHLUSS.search(titel):
        return None
    for art, rx in ARTEN_RE:
        if rx.search(titel):
            return art
    if not nur_passende:  # spezialisierte Feeds: auch Text ansehen, sonst Ankündigung
        for art, rx in ARTEN_RE[:4]:
            if rx.search(text or ""):
                return art
        return "ankuendigung"
    return None


def datum_rss(s):
    if not s:
        return None
    s = s.strip()
    for f in ("%a, %d %b %Y %H:%M:%S %z", "%a, %d %b %Y %H:%M:%S %Z", "%Y-%m-%dT%H:%M:%S%z",
              "%Y-%m-%dT%H:%M:%S.%f%z", "%a, %d %b %Y %H:%M %z"):
        try:
            d = dt.datetime.strptime(s.replace("Z", "+0000") if "T" in s else s, f)
            if d.tzinfo is None:
                d = d.replace(tzinfo=dt.timezone.utc)
            return d.astimezone(dt.timezone.utc)
        except ValueError:
            continue
    return None


def bild_aus(el, text_html):
    for pfad in ("media:content", "media:thumbnail", "enclosure"):
        for k in el.findall(pfad, NS):
            u = k.get("url") or ""
            typ = k.get("type") or ""
            if u.startswith("http") and (not typ or typ.startswith("image")):
                return u
    m = re.search(r'<img[^>]+src="(https?://[^"]+)"', text_html or "")
    return m.group(1) if m else ""


def feed_lesen(name, url, plattformen, nur_passende):
    roh = hole(url, timeout=30).strip()
    wurzel = ET.fromstring(roh)
    eintraege = []
    items = wurzel.findall("./channel/item") or wurzel.findall("atom:entry", NS)
    for it in items:
        if it.tag.endswith("entry"):
            titel = (it.findtext("atom:title", "", NS) or "").strip()
            link_el = it.find("atom:link[@rel='alternate']", NS) or it.find("atom:link", NS)
            link = link_el.get("href") if link_el is not None else ""
            text_html = it.findtext("atom:summary", "", NS) or it.findtext("atom:content", "", NS)
            datum = datum_rss(it.findtext("atom:published", "", NS) or it.findtext("atom:updated", "", NS))
        else:
            titel = (it.findtext("title") or "").strip()
            link = (it.findtext("link") or "").strip()
            text_html = it.findtext("description") or it.findtext("content:encoded", "", NS) or ""
            datum = datum_rss(it.findtext("pubDate"))
        titel = html.unescape(titel)
        if not titel or not link.startswith("http"):
            continue
        genres_feed = []
        if "itch.io" in url:  # „Name [Preis] [Genre] [Windows] …“
            klammern = re.findall(r"\[([^\]]+)\]", titel)
            titel = re.sub(r"\s*\[[^\]]+\]", "", titel).strip()
            sys_namen = {"Windows", "macOS", "Linux", "Android", "HTML5", "iOS"}
            genres_feed = [k for k in klammern if not re.search(r"\d|Free|Off", k) and k not in sys_namen][:2]
        if datum and (JETZT - datum).days > NEWS_TAGE:
            continue
        text = text_kurz(text_html)
        art = "release" if "itch.io" in url else art_erkennen(titel, text, nur_passende)
        if not art:
            continue
        eintraege.append({
            "id": "rss-" + re.sub(r"[^a-z0-9]+", "-", link.lower())[-90:],
            "name": titel,
            "art": art,
            "datum": None,
            "datum_text": (("neu auf itch.io " if "itch.io" in url else "gemeldet ")
                           + datum.astimezone(BERLIN).strftime("%d.%m.%Y")) if datum else "gemeldet",
            "genres": genres_feed,
            "plattformen": list(plattformen),
            "entwickler": [],
            "publisher": [],
            "bild": bild_aus(it, text_html),
            "steam_url": "",
            "trailer_url": "",
            "trailer_suche_url": "",
            "quelle_name": name,
            "quelle_url": link,
            "beschreibung": text,
            "gefunden": (datum or JETZT).isoformat(),
        })
    return eintraege


def feeds_sammeln():
    log("News-Feeds …")
    alle, fehler = [], []
    for name, url, pf, nur in FEEDS:
        try:
            e = feed_lesen(name, url, pf, nur)
            alle += e
            log(f"  {name}: {len(e)} passende")
        except Exception as ex:  # noqa: BLE001
            fehler.append(f"{name}: {type(ex).__name__}")
            log(f"  {name}: FEHLER {type(ex).__name__}: {ex}")
        time.sleep(0.5)
    return alle, fehler


# --------------------------------------------------------------------------- YouTube-Trailer

# Offizielle Trailer-Kanäle (YouTube-Kanal-Feed, ohne Schlüssel; je ca. 15 neueste Videos)
#   IDs am 21.12.2026 einzeln geprüft (nie über @-Namen raten: viele gehören Fremden).
YT_KANAELE = [
    ("IGN", "UCKy1dAqELo0zrOtPkf0eTMw"),
    ("GameTrailers", "UCJx5KP-pCUmL9eZUv-mIcNw"),
    ("PlayStation", "UC-2Y8dQb0S6DtpxNgAKoJKA"),
    ("Xbox", "UCjBp_7RuDBUYbd1LegWEJ8g"),
    ("Nintendo of America", "UCGIY_O-8vW4rfX98KlMkvRg"),
    ("Nintendo DE", "UCic48jpZWaG_kQ0sj9pTS1w"),
    ("Ubisoft", "UC0KU8F9jJqSLS11LRXvFWmg"),
    ("Bandai Namco America", "UC_ntXHv-XdKCD7CPynVvnQw"),
    ("Bandai Namco", "UCqly9F4Fr_jf2Y1Cy5hacRg"),
    ("Devolver Digital", "UCSc6s-ZJXKlSQr51dsox34g"),
    ("The Game Awards", "UCqDS7KWjAPKv-7ZSlro9OiQ"),
    ("GameSpot", "UCbu2SsF-Or3Rsn3NxqODImw"),
    ("Steam", "UChmZ6QbxgHlmX3ISIHxIpQQ"),
    ("Epic Games", "UC5Qk8mWBwtMyEj7iQQYRk1A"),
    ("Square Enix", "UC6SmH9mR82nj28_NNg_rZvA"),
    ("Capcom USA", "UCW7h-1mymnJ96akzjrmiIgA"),
    ("SEGA", "UCVkqs_Q88BDmyaWwjYJ8_Ig"),
    ("Wholesome Games", "UCKMkV9T20tUOBqwsi5xh7HA"),
    ("Annapurna Interactive", "UCoztP3NSW03Kd69KjQEIxeg"),
    ("Future Games Show", "UCYyyaFiIqyIkye9JwYGJYGA"),
    ("PC Gamer", "UCgaPRP68bbyHnfkPhWWBrNw"),
    ("GameStar", "UC6C1dyHHOMVIBAze8dWfqCw"),
]


def youtube_sammeln():
    log("YouTube-Trailer …")
    videos = []
    for name, cid in YT_KANAELE:
        try:
            roh = hole(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}", timeout=25)
            w = ET.fromstring(roh)
            for e in w.findall("atom:entry", NS):
                titel = e.findtext("atom:title", "", NS)
                link = e.find("atom:link", NS)
                if link is not None and re.search(r"trailer|teaser|reveal|gameplay", titel, re.I):
                    videos.append((norm(titel), link.get("href"), name))
            time.sleep(0.5)
        except Exception as ex:  # noqa: BLE001
            log(f"  {name}: FEHLER {type(ex).__name__}")
    log(f"  {len(videos)} Trailer-Videos")
    return videos


# --------------------------------------------------------------------------- Zusammenführen

def spiel_index(steam):
    """Name -> Steam-Eintrag, nur ausreichend eindeutige Namen."""
    idx = {}
    for e in steam:
        if e["art"] != "release":
            continue
        n = norm(e["name"])
        if len(n) >= 4 and n not in idx:
            idx[n] = e
    return idx


def finde_spiel(titel_norm, idx):
    """Mehrwort-Namen (ab 8 Zeichen) irgendwo im Titel; Ein-Wort-Namen nur ganz am Titelanfang
    (sonst passen Allerweltswörter wie „Paradise“ oder „Spirit“ zu falschen Spielen)."""
    best = None
    for n, e in idx.items():
        if len(n) > len(titel_norm):
            continue
        if " " in n and len(n) >= 10:
            muster = r"(?:^| )" + re.escape(n) + r"(?: |$)"
        elif " " not in n and len(n) >= 7:
            muster = r"^" + re.escape(n) + r"(?: (?!s )|$)"  # nicht „Sprout's Meadow“ -> „Sprout“
        else:
            continue
        if re.search(muster, titel_norm):
            if best is None or len(n) > len(best[0]):
                best = (n, e)
    return best[1] if best else None


def zusammenfuehren(steam, news, videos):
    idx = spiel_index(steam)
    # Trailer zu Spielen
    for titel_norm, url, _ in videos:
        e = finde_spiel(titel_norm, idx)
        if e and not e["trailer_url"]:
            e["trailer_url"] = url
    # News mit Spielen verknüpfen (Genre, Steam-Link, Trailer)
    for n in news:
        e = finde_spiel(norm(n["name"]), idx)
        if e:
            n["genres"] = list(e["genres"])
            n["steam_url"] = e["steam_url"]
            n["trailer_url"] = e["trailer_url"]
            n["spiel"] = e["name"]
            if not n["plattformen"]:
                n["plattformen"] = list(e["plattformen"])
            if not n["bild"]:
                n["bild"] = e["bild"]
    return steam + news


def alte_daten():
    p = ORDNER / "data.json"
    if not p.exists():
        return []
    try:
        return json.loads(p.read_text(encoding="utf-8")).get("eintraege", [])
    except Exception:  # noqa: BLE001
        return []


def main():
    start = time.time()
    fehler = []
    try:
        steam = steam_sammeln()
    except Exception as ex:  # noqa: BLE001
        log(f"Steam FEHLER: {ex}")
        steam, fehler = [], [f"Steam: {type(ex).__name__}"]
    news, f2 = feeds_sammeln()
    fehler += f2
    videos = youtube_sammeln() if YT_KANAELE else []
    eintraege = list({e["id"]: e for e in zusammenfuehren(steam, news, videos)}.values())

    # Gefunden-Zeit merken + ältere Einträge aufheben (kürzlich erschienen, ältere News)
    alt = {e["id"]: e for e in alte_daten()}
    jetzt_iso = JETZT.isoformat()
    neu_ids = set()
    for e in eintraege:
        e["gefunden"] = e.get("gefunden") or alt.get(e["id"], {}).get("gefunden") or jetzt_iso
        neu_ids.add(e["id"])
    heute = JETZT.astimezone(BERLIN).date()
    # Steam ausgefallen oder nur halb geliefert -> bisherige Steam-Einträge behalten, Seite nie leer
    alt_steam = [e for e in alt.values() if e["id"].startswith("steam-")]
    steam_luecke = len(steam) < len(alt_steam) * 0.6
    if steam_luecke:
        log(f"  Steam lieferte nur {len(steam)} (vorher {len(alt_steam)}) - alte Einträge bleiben stehen")
        if not any(f.startswith("Steam") for f in fehler):
            fehler.append("Steam: unvollständig")
    for e in alt.values():
        if e["id"] in neu_ids:
            continue
        if steam_luecke and e["id"].startswith("steam-") and (
                not e.get("datum") or e["datum"] >= heute.isoformat()):
            eintraege.append(e)
            continue
        if e.get("datum"):
            try:
                d = dt.date.fromisoformat(e["datum"])
                if 0 <= (heute - d).days <= RELEASE_NACHLAUF_TAGE:
                    eintraege.append(e)
                    continue
            except ValueError:
                pass
        if e["id"].startswith("rss-") and e.get("gefunden"):
            try:
                if (JETZT - dt.datetime.fromisoformat(e["gefunden"])).days <= NEWS_TAGE:
                    eintraege.append(e)
            except ValueError:
                pass

    if not steam and not news:
        log("Keine Daten bekommen – alte Daten bleiben unverändert.")
        sys.exit(1)

    daten = {"aktualisiert": jetzt_iso, "anzahl": len(eintraege), "fehler": fehler,
             "quellen": ["Steam"] + [f[0] for f in FEEDS], "eintraege": eintraege}
    (ORDNER / "data.json").write_text(json.dumps(daten, ensure_ascii=False, separators=(",", ":")),
                                      encoding="utf-8")
    # Für die Seite: leere Felder weglassen (kleinere Datei fürs Handy)
    schlank = dict(daten, eintraege=[{k: v for k, v in e.items() if k != "gesehen" and v not in (None, "", [], False)}
                                     for e in eintraege])
    text = json.dumps(schlank, ensure_ascii=False, separators=(",", ":"))
    (ORDNER / "data.js").write_text("window.GAMING_DATEN=" + text + ";\n", encoding="utf-8")
    zahl = {}
    for e in eintraege:
        zahl[e["art"]] = zahl.get(e["art"], 0) + 1
    log(f"Fertig in {time.time() - start:.0f} s: {len(eintraege)} Einträge {zahl}; Fehler: {fehler or 'keine'}")


if __name__ == "__main__":
    main()
