#!/usr/bin/env node
// Read every word the drawings show FROM THE LIVE SITE'S SOURCE, never retyped (/build Default 18: copy the live words,
// don't paraphrase them, and note where they came from). Writes words.json, which build-boards.py reads.
//
//   node words.mjs            (expects the site repo beside this one: ../heartbank.net, and the corpus at ../../publications)
//
// Sources, each named on the value it produced (`src`): i18n.ts `translations` · publications.ts · genres-km.ts ·
// zenodo-dois.ts · src/content/*.md and src/content/km/*.md (front matter; bodies through the site's own md-to-html.mjs) ·
// roadmap-layers.json and .km.json · the `pick({ en, km })` pairs in the page modules · the corpus markdown of the one
// document drawn. heartbank.org's footer words (the founder line, the visit line, the theme switch, the share label) come
// from heartbank.org's live index.html, because heartbank.net does not carry them yet (/build Defaults 2, 6, 8, 9).
import { readFileSync, writeFileSync, mkdtempSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { tmpdir } from "node:os";

const HERE = dirname(fileURLToPath(import.meta.url));
const SITE = join(HERE, "..", "heartbank.net");
const ORG = join(HERE, "..", "..", "heartbank.org", "heartbank.org");
const CORPUS = join(HERE, "..", "..", "publications");
const read = (p) => readFileSync(p, "utf8");

// --- TypeScript data modules, types stripped by the site's own esbuild ----------------------------------------------
const { transformSync } = await import(pathToFileURL(join(SITE, "node_modules", "esbuild", "lib", "main.js")).href).then(
    (m) => m.default ?? m
);
const tmp = mkdtempSync(join(tmpdir(), "hbnet-words-"));
async function importTs(rel, rewrite = (s) => s) {
    const out = transformSync(rewrite(read(join(SITE, rel))), { loader: "ts", format: "esm" }).code;
    const f = join(tmp, rel.replace(/[\/]/g, "_").replace(/\.ts$/, ".mjs"));
    writeFileSync(f, out);
    return import(pathToFileURL(f).href);
}
const pubs = await importTs("src/pages/publications.ts");
const gkm = await importTs("src/pages/genres-km.ts");
const dois = await importTs("src/zenodo-dois.ts");
const md = await import(pathToFileURL(join(SITE, "src", "md-to-html.mjs")).href);

// --- i18n.ts: the `translations` object literal, evaluated as data ---------------------------------------------------
const i18n = read(join(SITE, "src", "i18n.ts"));
const t0 = i18n.indexOf("const translations");
const t1 = i18n.indexOf("\n};", t0);
const objText = i18n.slice(i18n.indexOf("{", t0), t1 + 2);
const translations = new Function("return " + objText)();
const draftMarkKm = /draftMarkKm\s*=\s*\n?\s*"([^"]+)"/.exec(i18n)[1];

// --- pick({ en, km }) pairs in a page module ---------------------------------------------------------------------------
// A value is a "string" or an html`template`. In a template, ${…} expressions are dropped (event handlers, nested picks)
// and so are Lit-only attributes (@click, class) — the WORDS and their inline markup (<a href>, <strong>, <em>) are kept.
function readBalanced(s, i, open, close) {
    let depth = 0;
    for (let j = i; j < s.length; j++) {
        if (s[j] === "`") j = skipTemplate(s, j);
        else if (s[j] === '"' || s[j] === "'") j = skipString(s, j);
        else if (s[j] === open) depth++;
        else if (s[j] === close && --depth === 0) return j;
    }
    throw new Error("unbalanced at " + i);
}
function skipString(s, i) {
    const q = s[i];
    for (let j = i + 1; j < s.length; j++) {
        if (s[j] === "\\") j++;
        else if (s[j] === q) return j;
    }
    throw new Error("unterminated string at " + i);
}
function skipTemplate(s, i) {
    for (let j = i + 1; j < s.length; j++) {
        if (s[j] === "\\") j++;
        else if (s[j] === "`") return j;
        else if (s[j] === "$" && s[j + 1] === "{") j = readBalanced(s, j + 1, "{", "}");
    }
    throw new Error("unterminated template at " + i);
}
function templateText(raw) {
    let out = "";
    for (let j = 0; j < raw.length; j++) {
        if (raw[j] === "$" && raw[j + 1] === "{") {
            j = readBalanced(raw, j + 1, "{", "}");
            continue;
        }
        out += raw[j];
    }
    return out
        .replace(/\s@[a-z]+=(?:"[^"]*"|\S*)/g, "")
        .replace(/\s(class|target|rel)="[^"]*"/g, "")
        .replace(/\s+/g, " ")
        .replace(/\s+([.,;:。។])/g, "$1")
        .replace(/>\s+</g, "><")
        .trim();
}
function valueAt(s, i) {
    while (/\s/.test(s[i])) i++;
    if (s[i] === '"' || s[i] === "'") {
        const e = skipString(s, i);
        return { v: JSON.parse('"' + s.slice(i + 1, e).replace(/\\'/g, "'").replace(/"/g, '\\"') + '"'), end: e };
    }
    if (s.startsWith("html`", i)) {
        const e = skipTemplate(s, i + 4);
        return { v: templateText(s.slice(i + 5, e)), end: e };
    }
    return null; // an expression (meta?.name ?? …): not a fixed word, skipped
}
function picks(rel) {
    const s = read(join(SITE, rel));
    const out = [];
    let i = 0;
    while ((i = s.indexOf("pick({", i)) !== -1) {
        const close = readBalanced(s, i + 5, "{", "}");
        const body = s.slice(i + 5, close + 1);
        const en = /\ben:\s*/.exec(body), km = /\bkm:\s*/.exec(body);
        const ev = en && valueAt(body, en.index + en[0].length);
        const kv = km && valueAt(body, km.index + km[0].length);
        if (ev && kv) out.push({ en: ev.v, km: kv.v, src: rel });
        i = close;
    }
    return out;
}

// --- markdown pages ------------------------------------------------------------------------------------------------------
function page(name) {
    const en = read(join(SITE, "src", "content", name + ".md"));
    const km = read(join(SITE, "src", "content", "km", name + ".md"));
    const fe = md.frontmatter(en), fk = md.frontmatter(km);
    return {
        src: "src/content/" + name + ".md · src/content/km/" + name + ".md",
        title: { en: fe.title, km: fk.title },
        eyebrow: { en: fe.eyebrow, km: fk.eyebrow },
        lede: { en: fe.lede, km: fk.lede },
        body: { en: md.mdToHtml(md.stripFrontmatter(en)), km: md.mdToHtml(md.stripFrontmatter(km)) }
    };
}

// --- heartbank.org's footer, header tools and toast (live index.html, EN and /km/) ---------------------------------------
function orgFooter(file) {
    const s = read(join(ORG, file));
    const foot = s.slice(s.indexOf("<footer>"), s.indexOf("</footer>"));
    const who = [...foot.matchAll(/<p class="who[^"]*">(.*?)<\/p>/g)].map((m) => m[1]);
    const seg = [...foot.matchAll(/data-theme-choice="(\w+)">([^<]+)</g)].map((m) => [m[1], m[2]]);
    const segLabel = /role="group" aria-label="([^"]+)"/.exec(foot)[1];
    const notes = [...foot.matchAll(/<p class="note[^"]*">([^<]+)<\/p>/g)].map((m) => m[1]);
    const toast = /id="toast"[^>]*>([^<]+)</.exec(s)[1];
    const share = /<span class="lbl[^"]*">([^<]+)<\/span>/.exec(s);
    const shareAria = /id="share" aria-label="([^"]+)"/.exec(s);
    const langNav = /<nav class="seg" aria-label="([^"]+)">(.*?)<\/nav>/.exec(s);
    const langs = [...langNav[2].matchAll(/data-lang="(\w+)"[^>]*>([^<]+)</g)].map((m) => [m[1], m[2]]);
    return { who, seg, segLabel, visits: notes[0], toast, share: share[1], shareAria: shareAria[1], langLabel: langNav[1], langs };
}
const orgEn = orgFooter("index.html"), orgKm = orgFooter(join("km", "index.html"));

// --- the one document drawn (it carries the site's only DOI) ----------------------------------------------------------
const DOC = "the-object-is-the-friction";
const docPub = pubs.publications.find((p) => p.slug === DOC);
const docMd = read(join(CORPUS, docPub.genre, DOC + ".md"));

const T = (k) => ({ en: translations[k].en, km: translations[k].km, src: "src/i18n.ts " + k });
const words = {
    $comment:
        "GENERATED by words.mjs from the live heartbank.net source (and heartbank.org's live footer). Never edit: change the site, then rerun.",
    menu: Object.fromEntries(
        ["mission", "roadmap", "treeOfHumanity", "publications", "mcp"].map((k) => [k, T("menu." + k)])
    ),
    footer: {
        slogan: T("footer.slogan"),
        terms: T("footer.terms"),
        privacy: T("footer.privacy"),
        nobank: T("footer.nobank"),
        draftMarkKm: { km: draftMarkKm, src: "src/i18n.ts draftMarkKm" }
    },
    header: { english: T("header.english"), khmer: T("header.khmer") },
    org: { en: orgEn, km: orgKm, src: "H3/heartbank.org/heartbank.org index.html · km/index.html" },
    genres: pubs.genres.map((g) => ({
        ...g,
        km: gkm.genresKm[g.slug],
        src: "src/pages/publications.ts genres · src/pages/genres-km.ts"
    })),
    typeKm: gkm.typeKm,
    statusKm: gkm.statusKm,
    publications: pubs.publications.map((p) => ({ ...p, dateKm: p.date ? gkm.dateKm(p.date) : undefined, doi: dois.ZENODO_DOIS[p.slug] })),
    pages: Object.fromEntries(["about", "mission", "tree-of-humanity", "mcp"].map((n) => [n, page(n)])),
    roadmap: {
        layers: { en: JSON.parse(read(join(SITE, "src/content/roadmap-layers.json"))), km: JSON.parse(read(join(SITE, "src/content/roadmap-layers.km.json"))) },
        statusMeta: /const STATUS_META[\s\S]*?\n};/.exec(read(join(SITE, "src/pages/roadmap.ts")))[0]
            .split(/\n\s{4}(?=\w+: \{)/).slice(1).map((b) => ({
                key: /^(\w+)/.exec(b)[1],
                en: /label: "([^"]+)"/.exec(b)[1],
                km: /labelKm: "([^"]+)"/.exec(b)[1]
            })),
        picks: picks("src/pages/roadmap.ts")
    },
    picks: {
        genre: picks("src/pages/publications-genre.ts"),
        index: picks("src/pages/publications-index.ts"),
        publication: picks("src/pages/publication.ts")
    },
    route: JSON.parse(read(join(SITE, "src/route-seo.json"))),
    document: {
        slug: DOC,
        genre: docPub.genre,
        html: md.mdToHtml(md.stripFrontmatter(docMd)),
        src: "HeartBank/publications " + docPub.genre + "/" + DOC + ".md through src/md-to-html.mjs"
    }
};
writeFileSync(join(HERE, "words.json"), JSON.stringify(words, null, 1) + "\n");
const n = (o) => (typeof o === "string" ? 1 : Array.isArray(o) ? o.reduce((a, x) => a + n(x), 0) : o && typeof o === "object" ? Object.values(o).reduce((a, x) => a + n(x), 0) : 0);
console.log(
    "words.json written: %d strings · %d publications · roadmap %d picks · genre %d · index %d · publication %d picks",
    n(words), words.publications.length, words.roadmap.picks.length, words.picks.genre.length, words.picks.index.length, words.picks.publication.length
);
