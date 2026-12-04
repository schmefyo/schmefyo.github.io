#!/usr/bin/env node
/* Makes the recorded Chilean voices: one mp3 per line the app can speak, in audio/, plus audio/index.json.
   Voices: Cami (speaker 0) = es-CL-CatalinaNeural, Seba (speaker 1) = es-CL-LorenzoNeural.
   Usage:  AZURE_REGION=chilecentral node tools/make-audio.js [--dry] [--slow-check]
   The key is read from AZURE_KEY (never put it in index.html). Existing mp3s are kept, so re-running only records new lines.
   --dry counts lines and characters without calling Azure. Needs Playwright (it reads the lines from the page itself). */
const fs = require("fs"), path = require("path");
const { chromium } = require("playwright");
const root = path.resolve(__dirname, ".."), out = path.join(root, "audio");
const DRY = process.argv.includes("--dry"), REGION = process.env.AZURE_REGION, KEY = process.env.AZURE_KEY || "placeholder";
const VOICES = ["es-CL-CatalinaNeural", "es-CL-LorenzoNeural"];
const xml = s => s.replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&apos;" }[c]));
(async () => {
  const b = await chromium.launch(), p = await b.newPage();
  await p.goto("file://" + path.join(root, "index.html")); await p.waitForTimeout(1500);
  const lines = await p.evaluate(() => window.__audioLines().map(l => ({ ...l, id: window.SpeechEngine.audioId(l.text, l.speaker) })));
  await b.close();
  const uniq = [...new Map(lines.map(l => [l.id, l])).values()];
  fs.mkdirSync(out, { recursive: true });
  const todo = uniq.filter(l => !fs.existsSync(path.join(out, l.id + ".mp3")));
  console.log(`${uniq.length} lines, ${todo.length} to record, ${todo.reduce((n, l) => n + l.text.length, 0)} characters`);
  if (DRY) return;
  if (!REGION) { console.error("Set AZURE_REGION (for example chilecentral or eastus)."); process.exit(1); }
  for (const l of todo) {
    const ssml = `<speak version="1.0" xml:lang="es-CL"><voice name="${VOICES[l.speaker]}">${xml(l.text)}</voice></speak>`;
    const r = await fetch(`https://${REGION}.tts.speech.microsoft.com/cognitiveservices/v1`, { method: "POST", headers: { "Ocp-Apim-Subscription-Key": KEY, "Content-Type": "application/ssml+xml", "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3", "User-Agent": "finde-audio" }, body: ssml });
    if (!r.ok) { console.error("FAILED", r.status, l.text, (await r.text()).slice(0, 200)); process.exit(1); }
    fs.writeFileSync(path.join(out, l.id + ".mp3"), Buffer.from(await r.arrayBuffer())); console.log("recorded", l.id, l.text);
  }
  const index = {}; for (const l of uniq) if (fs.existsSync(path.join(out, l.id + ".mp3"))) index[l.id] = { text: l.text, voice: VOICES[l.speaker] };
  fs.writeFileSync(path.join(out, "index.json"), JSON.stringify(index, null, 1)); console.log("wrote audio/index.json with", Object.keys(index).length, "lines");
})();
