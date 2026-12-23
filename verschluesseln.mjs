// Verschlüsselt Seite + Daten zu einer einzigen Datei (_site/index.html). Nur Node-Bordmittel.
//   node verschluesseln.mjs bauen                 seite.html + daten_klar.json -> _site/index.html
//   node verschluesseln.mjs verlauf <alte.html>   alte veröffentlichte Seite   -> alt_klar.json
// Passwort: Umgebungsvariable SEITEN_PASSWORT oder Textdatei in PASSWORT_DATEI. Wird nie ausgegeben.
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
const RUNDEN = 1000000;
const { subtle } = globalThis.crypto;
const lies = (p) => readFileSync(new URL(p, import.meta.url), "utf8");
const b64 = (b) => Buffer.from(b).toString("base64");

function passwort() {
  let p = process.env.SEITEN_PASSWORT || "";
  if (!p && process.env.PASSWORT_DATEI) p = readFileSync(process.env.PASSWORT_DATEI, "utf8");
  // gleiche Vereinheitlichung wie in huelle.html
  p = p.toLowerCase().replace(/[^a-z]+/g, " ").trim();
  if (p.split(" ").length < 6) throw new Error("Passwort fehlt oder ist zu kurz");
  return p;
}
async function schluessel(p, salz, runden) {
  const roh = await subtle.importKey("raw", new TextEncoder().encode(p), "PBKDF2", false, ["deriveKey"]);
  return subtle.deriveKey({ name: "PBKDF2", hash: "SHA-256", salt: salz, iterations: runden },
    roh, { name: "AES-GCM", length: 256 }, false, ["encrypt", "decrypt"]);
}

const [befehl, datei] = process.argv.slice(2);
if (befehl === "bauen") {
  const daten = JSON.parse(lies("daten_klar.json"));
  const seite = lies("seite.html").replace("/*DATEN*/null",
    () => JSON.stringify(daten).replace(/</g, "\\u003c").replace(/\u2028|\u2029/g, " "));
  // Das Salz ist kein Geheimnis. Es bleibt gleich, damit gemerkte Geräte nicht täglich neu fragen.
  const salz = Buffer.from(lies("salz.txt").trim(), "base64");
  if (salz.length < 16) throw new Error("Salz fehlt");
  const iv = globalThis.crypto.getRandomValues(new Uint8Array(12)); // bei jedem Bau neu
  const inhalt = await subtle.encrypt({ name: "AES-GCM", iv }, await schluessel(passwort(), salz, RUNDEN),
    new TextEncoder().encode(seite));
  const paket = JSON.stringify({ runden: RUNDEN, salz: b64(salz), iv: b64(iv), inhalt: b64(inhalt) });
  const fertig = lies("huelle.html").replace("/*PAKET*/null", () => paket);
  if (!fertig.includes(paket)) throw new Error("Platzhalter in huelle.html fehlt");
  mkdirSync(new URL("_site/", import.meta.url), { recursive: true });
  writeFileSync(new URL("_site/index.html", import.meta.url), fertig);
  console.log("Verschlüsselte Seite gebaut:", Math.round(fertig.length / 1024), "KB");
} else if (befehl === "verlauf") {
  const treffer = readFileSync(datei, "utf8").match(/var PAKET = (\{.*?\});/);
  if (!treffer) { console.log("Kein verschlüsselter Verlauf gefunden"); process.exit(0); }
  const p = JSON.parse(treffer[1]), von = (s) => Buffer.from(s, "base64");
  try {
    const klar = new TextDecoder().decode(await subtle.decrypt({ name: "AES-GCM", iv: von(p.iv) },
      await schluessel(passwort(), von(p.salz), p.runden), von(p.inhalt)));
    writeFileSync(new URL("alt_klar.json", import.meta.url),
      JSON.stringify(JSON.parse(klar.match(/window\.GAMING_DATEN = (\{.*\});/)[1])));
    console.log("Verlauf gelesen");
  } catch { console.log("Verlauf nicht lesbar (Passwort geändert?), weiter ohne"); }
} else { console.error("bauen | verlauf <datei>"); process.exit(1); }
