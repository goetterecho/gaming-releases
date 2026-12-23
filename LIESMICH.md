# 🎮 Gaming-Releases – Übersicht

Private Web-App für kommende Spiele, geschützt mit einem Passwort. Filter nach Art, Genre, Zeitraum und Plattform.

## Benutzen
1. Seite im Browser öffnen (PC oder Handy).
2. Passwort eintippen: sechs Wörter. Groß/klein, Leerzeichen oder Bindestriche sind egal.
3. „Auf diesem Gerät merken“ anlassen, dann fragt die Seite dort normalerweise nicht mehr. Manche Browser vergessen das nach längerer Pause. „Abmelden“ löscht es wieder.

## Dateien
| Datei | Was |
|---|---|
| `seite.html` | die eigentliche Seite (noch ohne Daten) |
| `huelle.html` | das Eingabefeld für das Passwort |
| `sammeln.py` | holt die Daten von Wikidata |
| `verschluesseln.mjs` | verschlüsselt Seite + Daten zu einer Datei |
| `start.html` | verschlüsseltes Startpaket, nur für die allererste Veröffentlichung |
| `salz.txt` | Zusatzwert für die Verschlüsselung, kein Geheimnis |
| `QUELLEN_RECHTE.md` | welche Quellen erlaubt sind, mit Belegen |
| `.github/workflows/aktualisieren.yml` | täglicher Lauf um 05:00 Uhr (Berlin) |

Das Passwort und die unverschlüsselten Daten liegen nie in diesem Projekt. Der tägliche Lauf bekommt das Passwort aus dem GitHub-Secret `SEITEN_PASSWORT`.

## Passwort ändern
Neues Passwort (mindestens sechs Wörter ohne Umlaute) in die lokale Passwort-Datei und ins Secret eintragen, in `salz.txt` einen neuen Zufallswert setzen, dann den Lauf einmal starten. Alte, schon heruntergeladene Fassungen bleiben mit dem alten Passwort lesbar.

## Bekannte Grenzen
- Einzige Quelle ist Wikidata, von Freiwilligen gepflegt. Am 23.12.2026: 688 Einträge, davon 541 kommende Spiele, 190 mit festem Tag.
- Alphas, Betas, Playtests und Demos gibt es dort praktisch nicht. Auch News fehlen bewusst.
- „Neue Version / Plattform“ heißt: Das Spiel hatte vorher schon einen anderen Termin, z. B. auf einer anderen Konsole.
- Je Spiel wird nur ein Termin gezeigt, der nächste kommende. Ist es gerade erschienen und kommt später noch für eine andere Plattform, steht nur der spätere Termin da.
- Der Lauf startet bei GitHub oft etwas später als 05:00 Uhr.
- „Neu eingetragen“ füllt sich erst ab dem zweiten täglichen Lauf.
- Hängen die Wikidata-Server hinterher, wartet der Lauf bis zu 40 Minuten und gibt dann auf. Online bleibt der letzte Stand; das kann auch mehrere Tage hintereinander passieren.
