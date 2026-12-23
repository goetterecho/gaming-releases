# Quellen und Rechte

Stand der Prüfung: **23.12.2026**. Eigene Recherche in den Originalregeln, **keine Rechtsberatung**.

**Grundsatz:** Automatisch abgerufen und gezeigt wird nur, was die Quelle erkennbar erlaubt. Unklar heißt nein. Sperren und Limits werden nicht umgangen.

## Was wir nutzen

| Quelle | Erlaubt? | Beleg | Was wir nutzen |
|---|---|---|---|
| 🟢 Wikidata | ja: alle strukturierten Daten stehen unter CC0 (frei, auch ohne Namensnennung) | [Wikidata:Licensing](https://www.wikidata.org/wiki/Wikidata:Licensing), gelesen 23.12.2026 | Name, Termin, Genre, Plattform, Studio, Publisher, offizielle Webseite, Steam-Nummer. Wir nennen Wikidata trotzdem in der Fußzeile. |
| 🟢 Links zu Steam, YouTube-Suche, offiziellen Webseiten | kein Verbot für bloße Links gefunden | [YouTube-Bedingungen](https://www.youtube.com/t/terms), [Steam-Vertrag](https://store.steampowered.com/subscriber_agreement/), gelesen 23.12.2026 | Nur Links zum Antippen. Unser Programm ruft diese Seiten **nie** selbst ab. |

**Abruf-Regeln bei Wikidata:** ein geplanter Lauf am Tag (Handstart nur bei Bedarf), eine Pause zwischen den Anfragen, bei „zu viele Anfragen“ wird gewartet ([Handbuch](https://www.mediawiki.org/wiki/Wikidata_Query_Service/User_Manual)).
**Offener Punkt:** Die [Regel zur Programm-Kennung](https://foundation.wikimedia.org/wiki/Policy:Wikimedia_Foundation_User-Agent_Policy) wünscht eine Kontaktangabe (Webseite reicht), sonst kann Wikimedia den Abruf sperren. Zurzeit senden wir eine beschreibende Kennung ohne Kontakt.

**Bilder:** keine fremden. Zu sehen sind nur eigene Farbflächen mit Symbolen je Genre. **Texte:** keine übernommenen Beschreibungen oder Artikel. **News:** keine.

## Geprüft und nicht genutzt

| Quelle | Erlaubt? | Beleg (23.12.2026) |
|---|---|---|
| 🔴 Steam-Shop automatisch auslesen | nein, Skripte und Bots verboten (Abschnitt 4 C) | [Steam-Vertrag](https://store.steampowered.com/subscriber_agreement/) |
| 🟡 Steam Web API | nur mit Schlüssel und Zustimmung; Termine in den gelesenen Seiten nicht gefunden | [API-Regeln](https://steamcommunity.com/dev/apiterms) |
| 🟡 IGDB | nur mit Konto; Weiterverteilung verboten, Speichern begrenzt | [Doku](https://api-docs.igdb.com/), [Twitch-Vertrag](https://legal.twitch.com/en/legal/developer-agreement/) |
| 🟡 RAWG | nur mit Schlüssel; Regeln widersprüchlich | [API-Regeln](https://rawg.io/tos_api) |
| 🟡 FreeToGame, MMOBomb | laut API-Seite ja, aber bei FreeToGame keine kommenden Spiele, bei MMOBomb nicht getestet | [FreeToGame](https://www.freetogame.com/api-doc), [MMOBomb](https://www.mmobomb.com/api) |
| 🟢 Wikipedia-Liste der Spiele 2027 | ja, mit Quellenhinweis (CC BY-SA); mögliche Ergänzung, bisher nicht eingebaut | [Weiternutzung](https://en.wikipedia.org/wiki/Wikipedia:Reusing_Wikipedia_content) |
| 🔴 OpenCritic | nein | [Regeln](https://opencritic.com/terms) |
| 🔴 YouTube-Kanal-Feeds | nein, per robots.txt gesperrt | [Regeln](https://www.youtube.com/t/terms), [robots.txt](https://www.youtube.com/robots.txt) |

### Die früheren News-Feeds (alle entfernt)

| Quelle | Erlaubt? | Beleg / Grund (23.12.2026) |
|---|---|---|
| PC Gamer, GamesRadar | nein | keine automatischen Mittel, [Future-Regeln](https://www.futureplc.com/terms-and-conditions-uk/) |
| Siliconera | nein | keine automatischen Mittel, [Gamurs-Regeln](https://gamurs.group/terms) |
| MMORPG.com | nein | nur mit schriftlicher Erlaubnis, [Hinweise](https://www.mmorpg.com/disclaimers) |
| GameSpot | nein | [Fandom-Regeln](https://www.fandom.com/terms-of-service-pp1), nur über die Suche lesbar |
| PC Games | nein | [AGB 8.1/8.2](https://www.pcgames.de/AGB/) |
| Mein-MMO | nein | [Impressum](https://mein-mmo.de/impressum/), robots.txt |
| PlayStation Blog | nein | [Regeln, Abschnitte 3 und 10](https://www.playstation.com/en-us/legal/website-terms-of-use/) |
| Xbox Wire | nein | nur persönlich, kein Veröffentlichen, [Microsoft-Regeln](https://www.microsoft.com/en-us/legal/terms-of-use) |
| Rogueliker | nein | [About](https://rogueliker.com/about/) |
| MassivelyOP | unklar → nein | [Regeln](https://massivelyop.com/tos/), nur über die Suche lesbar |
| Gematsu | unklar → nein | [About](https://www.gematsu.com/about) |
| Nintendo Life, Push Square, Pure Xbox | unklar → nein | Feed zum Verlinken empfohlen, Speichern auf anderen Seiten verboten |
| Alpha Beta Gamer, IndieGamesPlus | unklar → nein | keine Nutzungsregeln gefunden |
| itch.io | unklar → nein | [Doku](https://itch.io/docs/api/overview) bietet Feeds an, Weiterverwendung nicht klar geregelt |
| IGN, Eurogamer, Rock Paper Shotgun | nicht prüfbar → nein | Regeln waren für uns nicht abrufbar |

GameStar und GamePro wurden schon am 22.12.2026 entfernt, weil sie den automatischen Abruf sperren.

## Zugang, Impressum und Datenschutz

- **Zugang:** Die Seite ist nur für zwei Privatpersonen gedacht. Inhalt und Daten sind verschlüsselt (AES-256-GCM, Schlüssel per PBKDF2-SHA-256 mit 1.000.000 Runden). Ohne Passwort sieht man nur ein Eingabefeld.
- **Impressum:** bewusst keins. [§ 18 Abs. 1 MStV](https://www.gesetze-bayern.de/Content/Document/MStV-18) nimmt Angebote aus, die „ausschließlich persönlichen oder familiären Zwecken“ dienen. Die [Medienanstalt NRW](https://www.medienanstalt-nrw.de/fileadmin/user_upload/lfm-nrw/Regulierung/Beschwerde/Infos_kompakt/Infos_kompakt-Impressumspflicht.pdf) nennt passwortgeschützte Seiten für Freunde und Familie als Beispiel (älteres Merkblatt). [§ 5 DDG](https://www.gesetze-im-internet.de/ddg/__5.html) betrifft geschäftsmäßige Dienste.
- **Datenschutzerklärung:** bewusst keine. Die DSGVO gilt nicht für ausschließlich persönliche oder familiäre Tätigkeiten ([Art. 2 Abs. 2 c](https://dsgvo-gesetz.de/art-2-dsgvo/)); der [Datenschutzbeauftragte Niedersachsen](https://www.lfd.niedersachsen.de/faq/website_betreiber/faq-webseiten-datenschutzkonform-betreiben-166238.html) nennt den Passwort-Schutz als Beispiel für einen begrenzten privaten Kreis.
- **Restunsicherheit:** Ein Urteil zu genau so einem Fall haben wir nicht gefunden. Das Eingabefeld selbst ist öffentlich erreichbar, die Internetadresse enthält den Namen eines Kanals (das schwächt „rein privat“), und GitHub speichert beim Aufruf [IP-Adressen](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages).
- **Damit die Begründung trägt:** Passwort nicht öffentlich teilen, keine Werbung, keine Einnahmen, nicht mit Kanälen verlinken.
