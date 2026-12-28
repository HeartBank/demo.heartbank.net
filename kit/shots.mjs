#!/usr/bin/env node
// The covers: a small picture of each drawing the front page shows, taken from the drawing itself; then og.png, the front page's own first panel.
//   node kit/shots.mjs [--all] [--og]     only covers whose drawing changed; --all retakes every one; --og retakes the preview picture alone
import { createRequire } from "node:module"; import { execFile, execFileSync } from "node:child_process"; import { promisify } from "node:util"; import fs from "node:fs"; import http from "node:http"; import os from "node:os"; import path from "node:path"; import { fileURLToPath } from "node:url";
const KIT = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.dirname(KIT), LH = path.join(os.homedir(), ".local/lib/node_modules/lighthouse");
const puppeteer = createRequire(path.join(LH, "package.json"))("puppeteer-core"), args = process.argv.slice(2);
const want = JSON.parse(execFileSync("python3", [path.join(KIT, "build.py"), "--covers"], { encoding: "utf8", maxBuffer: 1e8 }));
const OUT = path.join(ROOT, "covers"), REC = path.join(OUT, "covers.json"); fs.mkdirSync(OUT, { recursive: true });
const have = fs.existsSync(REC) ? JSON.parse(fs.readFileSync(REC, "utf8")) : {};
const todo = args.includes("--og") ? [] : want.filter((m) => args.includes("--all") || have[m.cover] !== m.deps || !fs.existsSync(path.join(ROOT, m.cover)));
const TYPES = { ".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp", ".json": "application/json", ".webmanifest": "application/json" };
const srv = http.createServer((q, r) => { let f = path.join(ROOT, decodeURIComponent(new URL(q.url, "http://x").pathname)); if (!f.startsWith(ROOT)) { r.writeHead(403); return r.end(); } if (f.endsWith("/")) f += "index.html"; fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { "content-type": TYPES[path.extname(f)] || "application/octet-stream" }); r.end(e ? "" : b); }); });
await new Promise((ok) => srv.listen(0, "127.0.0.1", ok)); const at = `http://127.0.0.1:${srv.address().port}/`;
const br = await puppeteer.launch({ executablePath: process.env.CHROME_PATH || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", headless: true, args: ["--no-first-run", "--hide-scrollbars"] });
const failed = [];
// Every picture made here says in its own file what it is (/media), under the register row demo.json names. No row, or no stamper: it says so.
const SITE = JSON.parse(fs.readFileSync(path.join(ROOT, "demo.json"), "utf8")), STAMP = process.env.MA_STAMP || path.join(os.homedir(), "Desktop/MA/.claude/skills/media/scripts/stamp.py");
const run = promisify(execFile), canStamp = SITE.media && fs.existsSync(STAMP); let unstamped = 0;
async function stamp(f, source, note) {
  if (!canStamp) { unstamped++; return; }
  await run("python3", [STAMP, path.join(ROOT, f), "--source", source, "--rights", "reserved", "--credit", SITE.media.credit, "--depicts", "no identifiable person", "--consent", "n/a", "--disclosure", source === "composite" ? "in this file's own label" : `https://${SITE.host}/`, "--register", SITE.media.register, "--note", note]);
}
async function take(pg, m) {
  const full = Math.round(800 * m.w / 390), short = m.w >= 1000 && m.h < full * .8; // a computer-wide drawing is shot whole and shrunk; one too short to fill the picture gives its left part instead
  const h = short ? Math.max(800, m.h) : full, cw = short ? Math.round(h * 390 / 800) : m.w;
  await pg.setViewport({ width: m.w, height: h, deviceScaleFactor: 390 / cw });
  const r = await pg.goto(at + m.href, { waitUntil: "load", timeout: 20000 }); if (!r.ok()) throw new Error("HTTP " + r.status());
  await pg.evaluate(() => Promise.race([document.fonts.ready, new Promise((ok) => setTimeout(ok, 4000))])); await new Promise((ok) => setTimeout(ok, 150));
  await pg.screenshot({ path: path.join(ROOT, m.cover), type: "webp", quality: 80, clip: { x: 0, y: 0, width: cw, height: h } }); await stamp(m.cover, "screen", "A picture of one of this site's own drawings."); have[m.cover] = m.deps;
}
try {
  const q = [...todo];
  await Promise.all(Array.from({ length: Math.min(4, q.length) }, async () => { const pg = await br.newPage(); await pg.emulateMediaFeatures([{ name: "prefers-color-scheme", value: "light" }, { name: "prefers-reduced-motion", value: "reduce" }]); for (let m; (m = q.shift());) try { await take(pg, m); } catch (e) { failed.push(`${m.href}: ${e.message}`); } await pg.close(); }));
  const keep = new Set(want.map((m) => m.cover)); for (const k of Object.keys(have)) if (!keep.has(k)) { delete have[k]; fs.rmSync(path.join(ROOT, k), { force: true }); }
  fs.writeFileSync(REC, JSON.stringify(Object.fromEntries(Object.entries(have).sort()), null, 1) + "\n");
  if (failed.length) throw new Error("covers not taken:\n" + failed.join("\n"));
  execFileSync("python3", [path.join(KIT, "build.py")], { stdio: "inherit" });
  if (todo.length || args.includes("--og") || !fs.existsSync(path.join(ROOT, "og.png"))) {
    const pg = await br.newPage(); await pg.emulateMediaFeatures([{ name: "prefers-color-scheme", value: "light" }]); await pg.setViewport({ width: 1200, height: 630 });
    await pg.setRequestInterception(true); pg.on("request", (r) => (/analytics\.js/.test(r.url()) ? r.abort() : r.continue()));
    await pg.goto(at + "index.html", { waitUntil: "networkidle0", timeout: 30000 }); await pg.evaluate(async () => { document.documentElement.setAttribute("data-og", ""); await document.fonts.ready; }); await new Promise((ok) => setTimeout(ok, 300));
    await pg.screenshot({ path: path.join(ROOT, "og.png") }); await stamp("og.png", "composite", "Drawn by code that AI wrote."); execFileSync("python3", [path.join(KIT, "build.py")], { stdio: "inherit" });
  }
  console.log(`covers: ${todo.length} taken, ${want.length} in all${unstamped ? ` · ⚠️ ${unstamped} NOT stamped (demo.json media, or ${STAMP})` : ""}`);
} finally { await br.close(); srv.close(); }
