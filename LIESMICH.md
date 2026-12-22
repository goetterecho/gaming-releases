# 🎮 Gaming-Releases – Übersicht

Web-App: kommende Spiele, Demos, Playtests, Betas, Alphas und Ankündigungen, Filter nach Art, Genre, Zeitraum, Plattform.

## Benutzen (lokal, auf dem eigenen PC)
- **Ansehen:** `index.html` doppelklicken (läuft im Browser, auch ohne Server).
- **Neue Daten holen:** `Daten aktualisieren.bat` doppelklicken (ca. 3–4 Min.), danach Seite neu laden.

## Dateien
| Datei | Was |
|---|---|
| `index.html` | die Seite (alles in einer Datei, keine fremden Bibliotheken) |
| `sammeln.py` | holt die Daten (nur Python-Standardbibliothek, nichts installieren) |
| `data.js` / `data.json` | die gesammelten Daten (data.json = Verlauf für den nächsten Lauf) |
| `.github/workflows/aktualisieren.yml` | täglicher Lauf auf GitHub um 05:00 Uhr (Berlin): Daten holen + Seite veröffentlichen |

## Datenquellen (alle ohne Konto/Schlüssel)
- **Steam:** Suche „Demnächst“ (nach Datum, ca. 4–5 Wochen voraus, rund 3.000 Spiele) + ca. 2.000 beliebteste kommende Spiele; Details, Genres (Steam-Tags, deutsch), Demos und Playtests (Steam-Verknüpfung „related_items“). Inoffizielle Store-Schnittstellen, können sich ändern.
- **22 News-Feeds (RSS):** Alpha Beta Gamer, MassivelyOP, MMORPG.com, Gematsu, Siliconera, PC Gamer, Rock Paper Shotgun, Eurogamer, IGN, GameSpot, GamesRadar, PlayStation Blog, Xbox Wire, Nintendo Life, Push Square, Pure Xbox, IndieGamesPlus, Rogueliker, itch.io Featured, PC Games, Mein-MMO. Nur Artikel, deren Überschrift nach Alpha/Beta/Playtest/Demo/Release/Ankündigung klingt (Tests, Guides, Deals, Filme raus).
- **YouTube:** Feeds von 22 offiziellen Kanälen (IGN, PlayStation, Xbox, Nintendo, Ubisoft, Devolver, Game Awards …) → direkter Trailer-Link, wenn der Spielname im Videotitel steht. Sonst Knopf „Trailer suchen“ (YouTube-Suche).

## Bekannte Grenzen
- Steam-Spiele mit festem Datum: weitgehend vollständig nur ca. 4–5 Wochen voraus (Steam tauscht beim Blättern Plätze, einzelne können fehlen); weiter weg nur die beliebten.
- „Letzte 14 Tage (neu)“ wird erst nach einigen Tagen mit täglichen Läufen aussagekräftig (am ersten Tag ist alles „neu“).
- News ohne erkanntes Spiel haben kein Genre → fallen beim Genre-Filter raus.
- Nintendo/Epic haben keinen offenen News-Feed; Konsolen-News kommen über Nintendo Life, Push Square, Pure Xbox.
