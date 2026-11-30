#!/usr/bin/env node
// Measure every board in real headless Chrome at its own design width: its height (for canvas.json), and the checks a
// drawing must pass before anyone looks at it (/build phase 2). Prints JSON {file: height} on stdout; findings on stderr;
// exits 1 when a board fails a check. Screenshots go to shots/ (not committed) for the founder's and the cold reader's eyes.
//
//   node measure.mjs HomeEnPhone.html:390 HomeEnDesktop.html:1280 …
//   node measure.mjs --selftest      the checks seen to FIRE on a broken board and stay quiet on a fixed one
//
// Checks, each a count: sideways scroll · a scroll container other than the page strip (overflow hidden/auto/scroll on
// either axis creates one, /build phase 2 §sticky) · a font size off the estate scale (12 14 16 20 28 40; the ® and ℠
// marks are exempt) · an image that failed · an unfilled placeholder (@X@) · a Khmer board whose html lang is not km.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import http from "node:http";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const LH = path.join(os.homedir(), ".local/lib/node_modules/lighthouse");
const puppeteer = createRequire(path.join(LH, "package.json"))("puppeteer-core");
const CHROME = process.env.CHROME_PATH || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const SCALE = [12, 14, 16, 20, 28, 40];
const TYPES = { ".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript", ".png": "image/png", ".svg": "image/svg+xml", ".json": "application/json" };

function serve(root) {
    return new Promise((res) => {
        const srv = http.createServer((q, r) => {
            const p = path.join(root, decodeURIComponent(new URL(q.url, "http://x").pathname));
            if (!p.startsWith(root) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); }
            r.writeHead(200, { "content-type": TYPES[path.extname(p)] || "application/octet-stream" });
            fs.createReadStream(p).pipe(r);
        });
        srv.listen(0, "127.0.0.1", () => res(srv));
    });
}

function CHECKS(scale) {
    const out = { height: Math.ceil(document.documentElement.scrollHeight), sideways: 0, scrollers: [], offScale: [], badImg: 0, placeholders: 0, lang: document.documentElement.lang };
    out.sideways = document.documentElement.scrollWidth > document.documentElement.clientWidth + 1 ? document.documentElement.scrollWidth - document.documentElement.clientWidth : 0;
    for (const el of document.querySelectorAll("body *")) {
        const cs = getComputedStyle(el);
        const scrolls = !/^(visible|clip)$/.test(cs.overflowY) || !/^(visible|clip)$/.test(cs.overflowX);
        // exempt: the page strip (it swipes by design) · an svg (a replaced element: its UA overflow:hidden makes no scroll
        // container) and everything inside one · .sr (read aloud, never drawn: a 1px clipped box by design)
        if (scrolls && !el.matches(".nav, svg, svg *, .sr") && el.getClientRects().length) out.scrollers.push(el.tagName.toLowerCase() + (el.className && typeof el.className === "string" ? "." + el.className.split(" ").join(".") : ""));
        const own = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
        if (own && el.getClientRects().length) {
            const fs = parseFloat(cs.fontSize);
            const mark = el.matches("sup, .sm") || /^[®℠™\s]+$/.test(el.textContent.trim());
            if (!mark && !scale.includes(Math.round(fs * 100) / 100)) out.offScale.push(`${el.tagName.toLowerCase()} ${fs}px "${el.textContent.trim().slice(0, 30)}"`);
        }
    }
    out.badImg = [...document.images].filter((i) => !i.complete || !i.naturalWidth).length;
    out.placeholders = (document.body.innerHTML.match(/@[A-Z_]+@/g) || []).length;
    return out;
}

async function run(boards, { shots = true, quiet = false } = {}) {
    const srv = await serve(HERE);
    const base = `http://127.0.0.1:${srv.address().port}`;
    const browser = await puppeteer.launch({ executablePath: CHROME, headless: true, args: ["--hide-scrollbars"] });
    const heights = {}, fails = [];
    try {
        if (shots) fs.mkdirSync(path.join(HERE, "shots"), { recursive: true });
        for (const spec of boards) {
            const [file, w] = spec.split(":");
            const width = Number(w), phone = width < 600;
            const page = await browser.newPage();
            await page.setViewport({ width, height: phone ? 844 : 900, deviceScaleFactor: phone ? 2 : 1, isMobile: phone, hasTouch: phone });
            await page.goto(`${base}/${file}`, { waitUntil: "networkidle0" });
            await page.evaluate(() => document.fonts.ready);
            const m = await page.evaluate(CHECKS, SCALE);
            heights[file] = m.height;
            const f = [];
            if (m.sideways) f.push(`sideways scroll ${m.sideways}px`);
            if (m.scrollers.length) f.push(`scroll containers: ${[...new Set(m.scrollers)].join(", ")}`);
            if (m.offScale.length) f.push(`off-scale sizes (${m.offScale.length}): ${[...new Set(m.offScale)].slice(0, 4).join(" · ")}`);
            if (m.badImg) f.push(`${m.badImg} image(s) failed`);
            if (m.placeholders) f.push(`${m.placeholders} unfilled placeholder(s)`);
            if (/Km/.test(file) && m.lang !== "km") f.push(`html lang is ${m.lang}, not km`);
            if (f.length) fails.push(`${file}: ${f.join(" | ")}`);
            if (!quiet) process.stderr.write(`${f.length ? "FAIL" : "ok  "} ${file} @${width} → ${m.height}px${f.length ? "  " + f.join(" | ") : ""}\n`);
            if (shots) await page.screenshot({ path: path.join(HERE, "shots", file.replace(/\.html$/, ".png")), fullPage: true });
            await page.close();
        }
    } finally {
        await browser.close();
        srv.close();
    }
    return { heights, fails };
}

if (process.argv[2] === "--selftest") {
    // A known-broken board must FAIL every check it breaks, and a fixed one must pass: a checker never seen to fire is untested.
    const bad = "_selftest_bad.html", good = "_selftest_good.html";
    fs.writeFileSync(path.join(HERE, bad), `<!doctype html><html lang="en"><meta name="viewport" content="width=390"><body style="margin:0;font-size:15px"><div style="width:600px;overflow:hidden">@L_BG@ wide</div><img src="nope.png"></body></html>`);
    fs.writeFileSync(path.join(HERE, good), `<!doctype html><html lang="en"><meta name="viewport" content="width=390"><body style="margin:0;font-size:16px"><div style="overflow:clip">fine</div></body></html>`);
    const r = await run([`${bad}:390`, `${good}:390`], { shots: false, quiet: true });
    fs.unlinkSync(path.join(HERE, bad)); fs.unlinkSync(path.join(HERE, good));
    const b = r.fails.find((x) => x.startsWith(bad)) || "", g = r.fails.find((x) => x.startsWith(good));
    const want = ["sideways scroll", "scroll containers", "off-scale sizes", "image(s) failed", "unfilled placeholder"];
    const missed = want.filter((w) => !b.includes(w));
    console.log(missed.length || g ? `selftest FAILED: missed ${missed.join(", ") || "-"}; good board ${g ? "flagged: " + g : "clean"}` : "selftest: every check fired on the broken board; the fixed one is clean");
    process.exit(missed.length || g ? 1 : 0);
}

const { heights, fails } = await run(process.argv.slice(2));
process.stdout.write(JSON.stringify(heights));
if (fails.length) { process.stderr.write(`\n${fails.length} board(s) failed a check\n`); process.exit(1); }
