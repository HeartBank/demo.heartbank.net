#!/usr/bin/env python3
"""The front page and the wall of a demo site, from its demo.json and its canvas.json files.

    python3 kit/build.py            in a demo repo -> index.html · km/index.html · wall.html
    node kit/shots.mjs              the covers (and og.png); run it after a board that is a cover changes: a stale cover stops this build

⛔ kit/ is a COPY. Its one source is brand.333.eco/demo/ (sync.py puts it here, check.py proves it). Never edit it in a demo repo.
It reads boards and never writes one, and it carries its own colors (tokens.json), so updating it cannot change a dated drawing.
"""
import hashlib, html, json, pathlib, re, sys

KIT = pathlib.Path(__file__).resolve().parent
ROOT = KIT.parent
sys.path.insert(0, str(KIT)); sys.dont_write_bytecode = True
import art

die = lambda m: sys.exit("demo kit: " + m)
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
W, S, TOK, LOGOS = load(KIT / "words.json"), load(ROOT / "demo.json"), load(KIT / "tokens.json"), load(KIT / "logos.json")
W.update(S.get("words", {}))
esc = lambda s: html.escape(s, quote=True)
h8 = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()[:8]
HOST = S["host"]

# ── colors: the site's one accent, and everything around it worked out from it, with the contrast checked here ──
def rgb(h): return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
def hx(c): return "#" + "".join("%02x" % round(max(0, min(1, v)) * 255) for v in c)
def mix(a, b, t): return hx([x * (1 - t) + y * t for x, y in zip(rgb(a), rgb(b))])
def lum(h): return sum(w * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for w, v in zip((.2126, .7152, .0722), rgb(h)))
def ratio(a, b): x, y = sorted((lum(a), lum(b)), reverse=True); return (x + .05) / (y + .05)
def until(c, toward, on, want):
    for i in range(101):
        m = mix(c, toward, i / 100)
        if ratio(m, on) >= want: return m
    die("no shade of %s reads on %s" % (c, on))

A, AD = S["accent"]
L, D = TOK["l"], TOK["d"]
lbg, dbg = mix("#ffffff", A, .025), mix(D["bg"], A, .06)
CREAM = "#fff8ee"
light = {"bg": lbg, "surface": mix(lbg, A, .06), "line": mix(lbg, L["ink"], .14), "line-strong": mix(lbg, L["ink"], .34), "ink": L["ink"], "ink-dim": until(L["ink-dim"], "#000000", mix(lbg, A, .06), 4.6), "accent": until(A, "#000000", lbg, 4.6),
         "wall": until(A, "#000000", CREAM, 5.2), "on-wall": CREAM, "c1": until(A, "#000000", CREAM, 6), "t1": CREAM, "c2": "#ffd97a", "t2": "#33210a", "c3": mix("#ffffff", A, .15), "t3": until(A, "#000000", mix("#ffffff", A, .15), 8), "c4": "#0c3f47", "t4": "#e6f6f7"}
dark = {"bg": dbg, "surface": mix(dbg, "#ffffff", .06), "line": mix(dbg, "#ffffff", .1), "line-strong": mix(dbg, "#ffffff", .24), "ink": D["ink"], "ink-dim": until(D["ink-dim"], "#ffffff", mix(dbg, "#ffffff", .06), 4.6), "accent": until(AD, "#ffffff", dbg, 4.6),
        "wall": mix(until(A, "#000000", CREAM, 9), "#12091c", .5), "on-wall": CREAM, "c1": mix(until(A, "#000000", CREAM, 8), "#0a0a0f", .35), "t1": CREAM, "c2": "#44310b", "t2": "#ffeec4", "c3": mix(dbg, AD, .2), "t3": mix(AD, "#ffffff", .7), "c4": "#08292f", "t4": "#e6f6f7"}
for name, p in (("light", light), ("dark", dark)):
    for a, b in (("ink", "bg"), ("ink-dim", "surface"), ("accent", "bg"), ("on-wall", "wall"), ("t1", "c1"), ("t2", "c2"), ("t3", "c3"), ("t4", "c4")):
        if ratio(p[a], p[b]) < 4.5: die("%s: %s on %s is %.2f, under 4.5" % (name, a, b, ratio(p[a], p[b])))
css_vars = lambda p, extra: ";".join("--%s:%s" % kv for kv in p.items()) + ";" + extra
SHOW_L, SHOW_D = "color-scheme:light;--bl-l:inline;--bl-d:none;--day:1;--lamp:0", "color-scheme:dark;--bl-l:none;--bl-d:inline;--day:0;--lamp:1"
VARS = ":root{%s}@media(prefers-color-scheme:dark){:root:not([data-theme=light]){%s}}:root[data-theme=dark]{%s}" % (css_vars(light, SHOW_L), css_vars(dark, SHOW_D), css_vars(dark, SHOW_D))

# ── the boards: every one of every canvas, versions of one screen folded into one row ──
VAR = re.compile(r"(En|Km|Dark)(?=[A-Z.]|$)")
pages, boards = {}, []
for cv in S["canvases"]:
    d = cv.get("dir", ""); base = d + "/" if d else ""
    c = load(ROOT / d / "canvas.json")
    for p in c.get("pages") or [{"id": "page-1", "name": "Canvas"}]: pages[base + p["id"]] = p["name"]
    first = base + (c.get("pages") or [{"id": "page-1"}])[0]["id"]
    for b in c["artboards"]:
        f, t = b["file"], b.get("title", b["file"])
        stem = f[:-8] if f.endswith(".dc.html") else f[:-5]
        kinds = set(VAR.findall(stem))
        boards.append(dict(b, href=base + f, path=ROOT / d / f, page=base + b["page"] if "page" in b else first, title=t, stem=base + VAR.sub("", stem), km="Km" in kinds, night="Dark" in kinds, wide=b["w"] >= 1000))
def clean(t):
    "the title without what the chips already say -> code, title, note"
    note = ""
    m = re.search(r"\s+·\s+STALE: (.*)$", t)
    if m: note, t = m[1], t[:m.start()]
    t = re.sub(r",\s*(English|Khmer|dark|phone|desktop)(?=,|$)", "", t); t = re.sub(r"\s*\(Khmer\)$", "", t)
    m = re.match(r"^([A-Z]{0,4}\d+[A-Za-z]{0,2})\s+·\s+(.*)$", t)
    return (m[1], m[2], note) if m else ("", t, note)

groups, used = [], set()
for gr in S.get("groups") or [{"id": k.replace("/", "-"), "pages": [k], "name": {"en": v, "km": v}} for k, v in pages.items()]:
    if gr.get("parts"): gr = dict(gr, pages=[p for x in gr["parts"] for p in x["pages"]])  # a subdomain, and the things on it
    for p in gr["pages"]:
        if p not in pages: die("demo.json: group %s names a page no canvas has: %s" % (gr["id"], p))
        if p in used: die("demo.json: page %s is in two groups" % p)
        used.add(p)
    rows = {}
    for p in gr["pages"]:
        for b in sorted((b for b in boards if b["page"] == p), key=lambda b: (b["y"], b["x"])):
            key = (p, b["stem"], b["wide"]); r = rows.setdefault(key, [])
            if any((o["km"], o["night"]) == (b["km"], b["night"]) for o in r): r = rows.setdefault(key + (b["href"],), [])
            r.append(b)
    parts = [dict(x, rows=[r for k, r in rows.items() if k[0] in x["pages"]]) for x in gr.get("parts") or [{"pages": gr["pages"]}]]
    groups.append(dict(gr, parts=parts, rows=[r for x in parts for r in x["rows"]], boards=[b for x in parts for r in x["rows"] for b in r]))
if set(pages) - used: die("demo.json: no group shows these pages: " + ", ".join(sorted(set(pages) - used)))
# A card is an ADDRESS (founder 2026-12-25): the domain's own page, then thank., then the rest as a visitor meets them, another domain's last.
# A site that draws one address only says which ("address"), and its sections are the cards.
OWN = HOST.removeprefix("demo."); isaddr = lambda n: bool(re.fullmatch(r"(<tag>\.)?([a-z0-9-]+\.)+[a-z]{2,}", n)); names = [(gr["name"]["en"], gr["name"]["km"]) for gr in groups]
if S.get("address"):
    if not isaddr(S["address"]) or any(isaddr(a) or isaddr(b) for a, b in names): die("demo.json: \"address\" is for a site that draws ONE address; its cards are that address's sections, not addresses")
else:
    for a, b in names:
        if not isaddr(a) or a != b: die("demo.json: the card \"%s\" is not an address, written the same in both languages. Name it by its address and put the product in \"parts\"; if every drawing here is of one address, say \"address\": \"%s\"" % (a, OWN))
    if len({a for a, _ in names}) < len(names): die("demo.json: two cards share an address; make them parts of one")
    rank = lambda a: 0 if a == OWN else 1 if a == "thank." + OWN else 2 if a.endswith("." + OWN) else 3; ranks = [rank(a) for a, _ in names]
    if ranks != sorted(ranks): die("demo.json: the cards' order is %s, thank.%s, its other addresses, then other domains'. Now: %s" % (OWN, OWN, ", ".join(a for a, _ in names)))

# ── covers: a small picture of the real drawing, stamped with what it was taken from ──
def deps(b):
    "the board's bytes and every local stylesheet it links"
    s = b["path"].read_bytes(); m = hashlib.sha256(s)
    for c in re.findall(rb'href="([^":?]+\.css)', s): m.update((b["path"].parent / c.decode()).read_bytes())
    return m.hexdigest()[:12]
by = {b["href"]: b for b in boards}
def picks(gr, km):
    good = lambda rows: [r[0]["href"] for r in rows if not r[0]["wide"] and "STALE" not in r[0]["title"]]
    lead = [h for x in gr.get("parts", []) for h in good(x["rows"])[:1]] if len(gr.get("parts", [])) > 1 else []  # one from each part first
    want = gr.get("covers") or (lead + [h for h in good(gr["rows"]) if h not in lead])[:max(3, min(4, len(lead)))] or [gr["boards"][0]["href"]]
    out = []
    for f in want:
        if f not in by: die("demo.json: a cover names a board no canvas has: " + f)
        b = by[f]; twin = next((o for o in boards if km and o["stem"] == b["stem"] and o["wide"] == b["wide"] and o["km"] and not o["night"]), b)
        out.append(twin)
    return out
cname = lambda b: "covers/" + re.sub(r"[^A-Za-z0-9]+", "-", b["href"][:-5]) + ".webp"
HERO = S["hero"]
def pins(km): return picks({"covers": HERO["pins"], "rows": []}, km)
need = {}
for km in (False, True):
    for b in pins(km) + [b for gr in groups for b in picks(gr, km)]: need[cname(b)] = b
manifest = [{"cover": k, "href": b["href"], "w": b["w"], "h": b["h"], "deps": deps(b)} for k, b in sorted(need.items())]
if "--covers" in sys.argv: print(json.dumps(manifest)); sys.exit()
have = load(ROOT / "covers/covers.json") if (ROOT / "covers/covers.json").exists() else {}
stale = [m["cover"] for m in manifest if have.get(m["cover"]) != m["deps"] or not (ROOT / m["cover"]).exists()]
if stale: die("%d covers are missing or older than their drawing (%s…). Run: node kit/shots.mjs" % (len(stale), stale[0]))
def cov(b): return "%s?v=%s" % (cname(b), h8(ROOT / cname(b)))

# ── the page ──
SHARE = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12M7 8l5-5 5 5M5 13v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6"/></svg>'
ARROW = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,600&amp;family=IBM+Plex+Sans:wght@400;500;600&amp;family=Noto+Sans+Khmer:wght@400;600&amp;display=swap">'
CRAWL = "".join('<meta name="%s" content="noindex,nofollow">' % c for c in ("googlebot", "bingbot", "slurp", "yandex"))
THEME = '<script>try{var t=localStorage.getItem("hb-theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}catch(e){}</script>'
PICK = '<script>(function(){var s,z="",l=(navigator.language||"").toLowerCase();try{s=localStorage.getItem("hb-lang")}catch(e){}try{z=Intl.DateTimeFormat().resolvedOptions().timeZone}catch(e){}if(s==="km"||(!s&&(l.indexOf("km")===0||((!l||l.indexOf("en")===0)&&z==="Asia/Phnom_Penh"))))location.replace("km/"+location.search+location.hash)})()</script>'
def icons(up): return '<link rel="manifest" href="%ssite.webmanifest"><link rel="icon" type="image/svg+xml" href="%sfavicon.svg"><link rel="icon" type="image/png" sizes="96x96" href="%sfavicon-96x96.png"><link rel="apple-touch-icon" sizes="180x180" href="%sapple-touch-icon.png">' % ((up,) * 4)
def logo(name): return LOGOS["heartbank"] if S["body"] == "heartbank" else (LOGOS[S["body"]] if S["body"] else "") + "<span>%s</span>" % esc(name)
def to(up, h): return h if re.match(r"https?://", h) else up + h  # a link of the site's own (demo.json), or an address elsewhere
def counter(up): return '<script src="%sanalytics.js?v=%s"></script>\n' % (up, h8(ROOT / "analytics.js")) if (ROOT / "analytics.js").exists() else ""  # a site with no visit counter gets none
if not (ROOT / "analytics.js").exists() and ("counts visits" in W["small"]["en"] if not S.get("small") else "ounts visits" in S["small"]["en"]): die("demo.json: the small print says this site counts visits, and it has no analytics.js. Write its own \"small\"")
def motion(up): return '<script src="%skit/logo-motion.js?v=%s" defer></script>' % (up, h8(KIT / "logo-motion.js")) if S["body"] in ("factory333", "siliconwat", "thonly") else ""
def tag(b, lg):
    "what a chip says: the language when it is not the page's own, and night"
    return " · ".join((["ខ្មែរ" if b["km"] else "EN"] if b["km"] != (lg == "km") or not b["night"] else []) + ([W["night"][lg]] if b["night"] else []))
def marks(t): return re.sub("[℠™]", lambda m: '<span class="sm">%s</span>' % m[0], esc(t))

def page(lg):
    km, up = lg == "km", "../" if lg == "km" else ""
    w = lambda k: esc(W[k][lg])
    pick = lambda o: o.get(lg) or o["en"]
    linked = []
    def link(b): linked.append(b["href"]); return "%s%s?v=%s&amp;w=%d" % (up, esc(b["href"]), h8(b["path"]), b["w"])
    cards, sheets = [], []
    ids = {gr["id"] for gr in groups}; total = len(groups); fill = {1: ["full"], 2: ["half", "half"], 4: ["half"] * 4}.get(total)
    if not fill:
        pat = ["big", "", "", "", "", "", "big", "", "", ""]
        fill = [pat[i % 10] for i in range(total)]
        used_cells = sum(2 if f else 1 for f in fill); spare = -used_cells % 3
        if spare == 1: fill[next(i for i in reversed(range(total)) if not fill[i])] = "big"
        elif spare == 2: fill[-1] = "full" if not fill[-1] else fill[-1]
    for i, gr in enumerate(groups):
        n = len(gr["rows"]); count = esc(W["screen"][lg] if n == 1 else W["screens"][lg] % n)
        P_ = picks(gr, km)[:4 if fill[i] in ("big", "full") else 3]
        shots = "".join('<img src="%s%s" width="390" height="800" alt="" loading="lazy">' % (up, cov(b)) for b in P_)
        name, many = marks(pick(gr["name"])), len(gr["parts"]) > 1
        line = lambda x: ("<strong>%s</strong> " % marks(pick(x["name"])) if x.get("name") else "") + (esc(pick(x["say"])) if x.get("say") else "")
        say = " · ".join('<span class="nb">%s</span>' % marks(pick(x["name"])) for x in gr["parts"]) if many else esc(pick(gr["say"])) if gr.get("say") else line(gr["parts"][0])
        cards.append('<a class="card k%d %s" href="#%s"><span class="fan n%d">%s</span><span class="t"><span class="count">%s</span><b>%s</b>%s</span></a>' % (3 if total == 1 else i % 4 + 1, fill[i], gr["id"], len(P_), shots, count, name, "<i>%s</i>" % say if say else ""))
        rows, starts_at = [], {id(x["rows"][0]): x for x in gr["parts"]} if many else {}
        for r in gr["rows"]:
            x = starts_at.get(id(r))
            if x: rows.append('%s<h3%s>%s</h3>%s<ul>' % ("</ul>" if rows else "", "" if x["pages"][0] in ids else ' id="%s"' % x["pages"][0], marks(pick(x["name"])), "<p>%s</p>" % esc(pick(x["say"])) if x.get("say") else ""))
            r = sorted(r, key=lambda b: (b["night"], b["km"] != km)); b = r[0]
            code, title, note = clean(next((o for o in r if not o["km"] and not o["night"]), b)["title"])
            only = "" if b["km"] == km and not b["night"] else '<span class="tag">%s</span>' % esc(tag(b, lg))
            chips = "".join('<a class="chip" href="%s"%s aria-label="%s">%s</a>' % (link(o), ' lang="km"' if o["km"] else "", esc("%s, %s" % (title, tag(o, lg))), esc(tag(o, lg))) for o in r[1:])
            rows.append('<li><a class="go" href="%s" lang="en">%s<span>%s%s</span></a>%s%s%s</li>' % (link(b), '<span class="code">%s</span>' % esc(code) if code else "", esc(title), '<small>%s</small>' % esc("Stale: " + note) if note else "", only, '<span class="tag">%s</span>' % w("computer") if b["wide"] else "", chips))
        extra = "".join('<a class="proto" href="%s"><span><b>%s</b><i>%s</i></span>%s</a>' % (esc(to(up, x["href"])), esc(pick(x["name"])), esc(pick(x["say"])), ARROW) for x in gr.get("links", []))
        sheets.append('<dialog id="%s" aria-labelledby="h-%s"><div class="sheet"><div class="top"><div><h2 id="h-%s">%s</h2>%s</div><button type="button" class="x" data-close aria-label="%s"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>%s<a class="onwall" href="%swall.html#%s">%s%s</a>%s</ul></div></dialog>'
                      % (gr["id"], gr["id"], gr["id"], name, "<p>%s</p>" % say if say and not many else "", w("close"), extra, up, gr["id"], w("on_wall"), ARROW, ("" if many else "<ul>") + "".join(rows)))
    if sorted(linked) != sorted(b["href"] for b in boards): die("the %s page links %d boards, the canvases hold %d" % (lg, len(linked), len(boards)))
    first = S.get("start")
    starts = ('<a class="start proto1" href="%s"><span class="eyebrow">%s</span><b>%s</b><i>%s</i><span class="cta">%s</span></a>' % (esc(to(up, first["href"])), w("start"), esc(pick(first["name"])), esc(pick(first["say"])), ARROW) if first else "")
    strip = "".join('<img src="%s%s" width="390" height="800" alt="" loading="lazy">' % (up, cov(b)) for b in (pins(km) * 3)[:9])
    starts += '<a class="start" href="%swall.html"><span class="say2">%s<b>%s</b><i>%s</i><span class="cta">%s%s</span></span><span class="strip" aria-hidden="true">%s</span></a>' % (up, "" if first else '<span class="eyebrow">%s</span>' % w("start"), w("wall"), w("wall_how"), w("wall_go"), ARROW, strip)
    ps = [up + cov(b) for b in pins(km)]
    seg = '<nav class="seg" aria-label="%s"><a href="%s" lang="en" hreflang="en" data-lang="en"%s>EN</a><a href="%s" lang="km" hreflang="km" data-lang="km"%s>ខ្មែរ</a></nav>' % (w("lang"), up or "./", ' aria-current="true"' if not km else "", "./" if km else "km/", ' aria-current="true"' if km else "")
    og = S["og"]; url = "https://%s/%s" % (HOST, "km/" if km else ""); img = "https://%s/og.png?v=%s" % (HOST, h8(ROOT / "og.png") if (ROOT / "og.png").exists() else "0")
    meta = "".join('<meta %s="%s" content="%s">' % (a, k, esc(v)) for a, k, v in (("name", "description", og["description"]), ("property", "og:type", "website"), ("property", "og:url", url), ("property", "og:site_name", HOST + " drawings"), ("property", "og:title", og["title"]), ("property", "og:description", og["description"]), ("property", "og:image", img), ("property", "og:image:width", "1200"), ("property", "og:image:height", "630"), ("property", "og:image:alt", og["alt"]), ("name", "twitter:card", "summary_large_image"), ("name", "twitter:title", og["title"]), ("name", "twitter:description", og["description"]), ("name", "twitter:image", img)))
    return f"""<!doctype html>
<html lang="{lg}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light dark">
{THEME}{"" if km else PICK}
{CRAWL}
<title>{esc(og["title"])}</title>{meta}
<meta name="theme-color" content="{light["bg"]}" media="(prefers-color-scheme: light)"><meta name="theme-color" content="{dark["bg"]}" media="(prefers-color-scheme: dark)">
{icons(up)}
{FONTS}
<style>{VARS}</style><link rel="stylesheet" href="{up}kit/shell.css?v={h8(KIT / "shell.css")}">
{counter(up)}<script src="{up}kit/shell.js?v={h8(KIT / "shell.js")}" defer></script>{motion(up)}
</head>
<body>
<a class="skip" href="#drawings">{w("skip")}</a>
<header><a class="brand" href="{up or "./"}">{logo(S["name"])}</a><div class="tools">{seg}<button type="button" class="ic" id="share" aria-label="{w("share")}">{SHARE}</button></div></header>
<main>
<section class="hero{" waits" if S.get("motion") == "waits" else ""}"><div class="say"><h1>{esc(pick(HERO.get("h1", W["h1"])))}</h1><p>{esc(pick(HERO["lede"]))}</p></div>{art.narrow(ps, light["wall"])}{art.wide(ps, light["wall"])}<button type="button" class="hold" data-pause="{w("pause")}" data-play="{w("play")}">{w("pause")}</button></section>
<div class="starts{" two" if first else ""}">{starts}</div>
<h2 class="over" id="drawings">{w("groups")}</h2>
<div class="cards">{"".join(cards)}</div>
{"".join(sheets)}
</main>
<footer><p>{w("small") if not S.get("small") else esc(pick(S["small"]))}</p><div class="seg" role="group" aria-label="{w("theme")}">{"".join('<button type="button" data-theme-choice="%s" aria-pressed="%s">%s</button>' % (c, str(c == "auto").lower(), w(c)) for c in ("auto", "light", "dark"))}</div></footer>
<p id="toast" role="status" hidden>{w("copied")}</p>
</body>
</html>
"""

def wall():
    data = []
    for gr in groups:
        many = len(gr["parts"]) > 1; head = 150 if many else 0; y0, items, secs = head, [], []
        for p in gr["pages"]:
            x = next((x for x in gr["parts"] if many and x["pages"][0] == p), None)
            if x: secs.append([p, x["name"], y0 - head, len(x["rows"])])
            mine = [b for b in gr["boards"] if b["page"] == p]
            x1, y1 = min(b["x"] for b in mine), min(b["y"] for b in mine)
            items += [[b["href"] + "?v=" + h8(b["path"]), b["title"], b["x"] - x1, b["y"] - y1 + y0, b["w"], b["h"]] for b in sorted(mine, key=lambda b: (b["y"], b["x"]))]
            y0 = max(i[3] + i[5] for i in items) + 250 + head
        data.append({"id": gr["id"], "name": gr["name"], "p": gr["pages"], "n": len(gr["rows"]), "s": secs, "b": items})
    ui = {k: W[k] for k in ("back", "fit", "zin", "zout", "wall_how", "groups")}
    js = json.dumps({"g": data, "w": ui}, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light dark">
{THEME}
{CRAWL}
<title>{esc(HOST)}: the wall</title>
<meta name="theme-color" content="{light["bg"]}" media="(prefers-color-scheme: light)"><meta name="theme-color" content="{dark["bg"]}" media="(prefers-color-scheme: dark)">
{icons("")}
{FONTS}
<style>{VARS}</style><link rel="stylesheet" href="kit/wall.css?v={h8(KIT / "wall.css")}">
{counter("")}</head>
<body>
<header><a class="brand" id="home" href="./">{logo(S["name"])}</a><nav id="tabs"></nav><div class="seg" id="lang"><button type="button" data-l="en" lang="en">EN</button><button type="button" data-l="km" lang="km">ខ្មែរ</button></div></header>
<main id="stage"><div id="world"></div></main>
<div class="zoom"><button type="button" id="out">&#8722;</button><button type="button" id="fit"></button><button type="button" id="in">+</button></div>
<p class="hint" id="hint"></p>
<script type="application/json" id="data">{js}</script>
<script src="kit/wall.js?v={h8(KIT / "wall.js")}"></script>
</body>
</html>
"""

(ROOT / "km").mkdir(exist_ok=True)
for name, text in (("index.html", page("en")), ("km/index.html", page("km")), ("wall.html", wall())): (ROOT / name).write_text(text, encoding="utf-8")
print("%s: %d boards in %d groups, %d rows; index.html, km/index.html, wall.html written" % (HOST, len(boards), len(groups), sum(len(g_["rows"]) for g_ in groups)))
