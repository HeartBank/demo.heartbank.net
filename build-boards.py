#!/usr/bin/env python3
"""Draw the heartbank.net redesign (MA roadmap A765, /build phase 2): every board, canvas.json, and the measured heights.

    node words.mjs && python3 build-boards.py && python3 build-index.py && python3 build-wall.py

ONE source for both languages, both themes and both widths, so the boards cannot drift from each other. Each board is the
responsive page itself at a fixed design width (390 or 1280), built on the shared base (hb.css, byte-identical to
login.333.eco's, refused when it is not) and this site's layer (net.css).
⭐ Every word comes from words.json, which words.mjs reads from the LIVE site's source (/build Default 18); none is typed here
except the few marked NEW below, which are listed for the founder's ruling and /check.
Khmer is OUR draft (the site's own, unreviewed) and every Khmer board says so in its footer, as the live site does.
"""
import hashlib, html as H, io, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from brand import EMBLEM

W = json.load(io.open(os.path.join(HERE, "words.json"), encoding="utf-8"))

# ── the shared base must be the shared base ────────────────────────────────────────────────────────────────────────────
HB_SRC = os.path.join(HERE, "..", "..", "..", "333", "333.eco", "login.333.eco", "public", "hb.css")
_sha = lambda p: hashlib.sha256(io.open(p, "rb").read()).hexdigest()
if os.path.exists(HB_SRC) and _sha(HB_SRC) != _sha(os.path.join(HERE, "hb.css")):
    sys.exit("hb.css differs from login.333.eco/public/hb.css — copy it again (cp …/hb.css hb.css); never edit the copy")

V = lambda f: _sha(os.path.join(HERE, f))[:8]
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,500;6..72,600'
         '&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&family=Noto+Sans+Khmer:wght@400;500;600&display=swap">')
CRAWLERS = "".join('<meta name="%s" content="noindex,nofollow">' % n for n in ("googlebot", "bingbot", "slurp", "yandex"))

esc = H.escape
SM = lambda h: h.replace("℠", '<span class="sm">℠</span>')  # the service mark set small (/build Default 2); ® keeps its size
def pk(d, lang):
    """A {en, km} pair → the language's text."""
    return d[lang]

def find(picks, start):
    exact = [p for p in picks if p["en"] == start]
    hits = exact or [p for p in picks if p["en"].startswith(start)]
    assert len(hits) == 1, "pick %r: %d hits" % (start, len(hits))
    return hits[0]

# NEW words: not in the live site. Each is listed in the ledger handed to the founder (never on a board as a list).
NEW = {
    "allpubs": {"en": "All publications →", "km": "ការបោះពុម្ពផ្សាយទាំងអស់ →"},  # the genre page's "← All publications", its arrow turned
}

# ── drawing helpers (art, never a real person; a heart is always the B-Emblem, /build Default 5) ─────────────────────────
EMB_CX, EMB_CY, EMB_W = 12.7237, 11.2776, 18.0826  # the path's measured centre and drawn width (brand.json mark.geometry)

def heart(x, y, w, fill="var(--accent)", rot=0):
    """A B-Emblem centred at (x, y), drawn w units wide (already the .8 of a stock heart's width the caller wanted)."""
    s = w / EMB_W
    r = " rotate(%g)" % rot if rot else ""
    return '<path transform="translate(%g %g)%s scale(%.4f) translate(%g %g)" d="%s" fill="%s"/>' % (x, y, r, s, -EMB_CX, -EMB_CY, EMBLEM, fill)

SKIN = ["#d9a47a", "#b98a63", "#e0b48a", "#8d5b3c", "#c99a6e", "#a8744f"]
def person(x, y, s, top, skin, hair="#2a1d17", style="short", ground="var(--surface-2)"):
    """The parameterised head-and-shoulders: circle ground, top, skin, hair, one distinguishing piece."""
    hairs = {
        "short": '<path d="M-13 -9 C-13 -24 13 -24 13 -9 C8 -16 -8 -16 -13 -9 Z" fill="%s"/>' % hair,
        "bun": '<path d="M-13 -9 C-13 -24 13 -24 13 -9 C8 -16 -8 -16 -13 -9 Z" fill="%s"/><circle cx="0" cy="-26" r="6" fill="%s"/>' % (hair, hair),
        "grey": '<path d="M-13 -7 C-14 -24 14 -24 13 -7 C9 -15 -9 -15 -13 -7 Z" fill="#c9c4c0"/>',
        "pigtails": '<path d="M-13 -8 C-13 -23 13 -23 13 -8 C8 -15 -8 -15 -13 -8 Z" fill="%s"/><circle cx="-16" cy="-6" r="5" fill="%s"/><circle cx="16" cy="-6" r="5" fill="%s"/>' % (hair, hair, hair),
        "cap": '<path d="M-14 -11 C-13 -25 13 -25 14 -11 Z" fill="%s"/><rect x="-2" y="-14" width="22" height="4" rx="2" fill="%s"/>' % (top, top),
        "long": '<path d="M-14 -6 C-16 -26 16 -26 14 -6 L15 12 C10 6 10 -8 9 -12 C4 -16 -4 -16 -9 -12 C-10 -8 -10 6 -15 12 Z" fill="%s"/>' % hair,
    }
    return ('<g transform="translate(%g %g) scale(%g)"><circle r="34" fill="%s" stroke="var(--line)" stroke-width="1.5"/>'
            '<path d="M-23 30 C-23 10 -13 4 0 4 C13 4 23 10 23 30 A34 34 0 0 1 -23 30 Z" fill="%s"/>'
            '<circle cy="-8" r="13" fill="%s"/>%s</g>') % (x, y, s, ground, top, skin, hairs[style])

def book(x, y, s=1, c="var(--bg)"):
    return ('<g transform="translate(%g %g) scale(%g)"><path d="M-16 -2 L0 2 L16 -2 L16 12 L0 16 L-16 12 Z" fill="%s" stroke="var(--line-strong)" stroke-width="1.2"/>'
            '<path d="M0 2 L0 16" stroke="var(--line-strong)" stroke-width="1.2"/></g>') % (x, y, s, c)

def svg(vb, body, label):
    return '<svg viewBox="%s" role="img" aria-label="%s">%s</svg>' % (vb, esc(label), body)

LEAF = ["#6f9f78", "#5b8c66", "#86b48c", "#4f7f5b"]

def hero_scene():
    canopy = "".join('<circle cx="%d" cy="%d" r="%d" fill="%s"/>' % c for c in (
        (250, 104, 58, LEAF[1]), (390, 104, 58, LEAF[1]), (320, 76, 70, LEAF[0]), (276, 62, 44, LEAF[2]), (366, 60, 46, LEAF[2]),
        (320, 128, 54, LEAF[3]), (232, 140, 30, LEAF[0]), (410, 140, 30, LEAF[0])))
    hearts = "".join(heart(x, y, w, f, r) for x, y, w, f, r in (
        (262, 70, 15, "var(--accent)", -8), (318, 44, 17, "#fbf6ee", 6), (372, 76, 15, "var(--accent)", 10), (296, 112, 14, "#e9b45a", -4),
        (350, 120, 15, "#fbf6ee", 0), (236, 116, 12, "#e9b45a", 8), (404, 112, 12, "var(--accent)", -6), (322, 88, 13, "var(--accent)", 0)))
    trunk = ('<path d="M308 252 C312 214 310 178 302 152 C312 160 318 160 320 150 C322 160 328 160 338 152 C330 178 328 214 332 252 Z" fill="#8a5a3c"/>'
             '<path d="M300 252 C306 246 334 246 340 252" stroke="#6e452d" stroke-width="3" fill="none" stroke-linecap="round"/>')
    ground = '<path d="M0 246 C170 232 470 232 640 246 L640 300 L0 300 Z" fill="var(--warm-2)"/>'
    people = (person(118, 228, .82, "#c0603f", SKIN[0], style="bun", ground="var(--warm)") + book(118, 266, 1.05)
              + person(196, 244, .64, "var(--accent)", SKIN[2], style="pigtails", ground="var(--warm)")
              + person(458, 232, .8, "#4f7a62", SKIN[1], style="grey", ground="var(--warm)") + book(458, 268, 1)
              + person(540, 240, .7, "#6b5b95", SKIN[3], style="cap", ground="var(--warm)"))
    return svg("0 0 640 300", ground + trunk + canopy + hearts + people,
               "Drawing: four people, one reading, sit under a tree whose leaves include small blue hearts.")

def paper_spot():
    return svg("0 0 150 112",
               '<rect x="30" y="18" width="84" height="92" rx="6" fill="var(--surface-2)" stroke="var(--line)"/>'
               '<rect x="22" y="10" width="84" height="92" rx="6" fill="var(--bg)" stroke="var(--line-strong)"/>'
               + "".join('<line x1="34" y1="%d" x2="%d" y2="%d" stroke="var(--line-strong)" stroke-width="3" stroke-linecap="round"/>' % (y, x2, y)
                         for y, x2 in ((30, 92), (42, 88), (54, 94), (66, 78), (78, 86)))
               + '<circle cx="96" cy="88" r="15" fill="var(--accent)"/>' + heart(96, 88, 15, "var(--accent-ink)"),
               "Drawing: a paper with a seal bearing the heart mark.")

def door_spot(kind):
    if kind == "mission":
        b = (person(46, 70, .82, "#c0603f", SKIN[0], style="long") + person(174, 70, .82, "#4f7a62", SKIN[3], style="short")
             + '<path d="M78 46 C96 14 124 14 142 46" fill="none" stroke="var(--accent)" stroke-width="3" stroke-linecap="round" stroke-dasharray="2 7"/>'
             + heart(110, 24, 17))
        return svg("0 0 220 110", b, "Drawing: a heart passes between two people.")
    if kind == "about":
        b = ('<path d="M40 30 L110 40 L180 30 L180 96 L110 106 L40 96 Z" fill="var(--bg)" stroke="var(--line-strong)" stroke-width="2"/>'
             '<path d="M110 40 L110 106" stroke="var(--line-strong)" stroke-width="2"/>'
             + "".join('<line x1="52" y1="%d" x2="98" y2="%d" stroke="var(--line-strong)" stroke-width="3" stroke-linecap="round"/>' % (y, y + 1) for y in (52, 64, 76))
             + heart(145, 70, 26))
        return svg("0 0 220 110", b, "Drawing: an open book with the heart mark on one page.")
    if kind == "roadmap":
        b = ('<line x1="24" y1="70" x2="196" y2="70" stroke="#8a5a3c" stroke-width="2"/>'
             '<path d="M104 70 C106 52 106 44 102 36 L118 36 C114 44 114 52 116 70 Z" fill="#8a5a3c"/>'
             '<circle cx="110" cy="26" r="22" fill="%s"/><circle cx="94" cy="32" r="14" fill="%s"/><circle cx="128" cy="32" r="14" fill="%s"/>' % (LEAF[0], LEAF[1], LEAF[1])
             + heart(110, 22, 11, "#fbf6ee")
             + '<path d="M110 70 C104 84 92 90 80 98 M110 70 C116 84 128 90 142 98 M110 70 L110 100" stroke="#8a5a3c" stroke-width="2.5" fill="none" stroke-linecap="round"/>')
        return svg("0 0 220 110", b, "Drawing: a small tree with its roots below the ground line.")
    if kind == "tree":
        heads = [(110, 22), (70, 58), (150, 58), (44, 94), (90, 94), (130, 94), (176, 94)]
        lines = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]
        b = "".join('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="var(--line-strong)" stroke-width="2"/>' % (heads[a][0], heads[a][1], heads[c][0], heads[c][1]) for a, c in lines)
        tops = ["#4f7a62", "#c0603f", "var(--accent)", "#6b5b95", "#e9b45a", "#c0603f", "#4f7a62"]
        b += "".join('<circle cx="%d" cy="%d" r="11" fill="%s"/><circle cx="%d" cy="%d" r="5" fill="%s"/>' % (x, y + 2, tops[i], x, y - 3, SKIN[i % 6]) for i, (x, y) in enumerate(heads))
        return svg("0 0 220 112", b, "Drawing: a family tree of three generations, no names.")
    if kind == "mcp":
        b = ('<rect x="70" y="10" width="80" height="96" rx="8" fill="var(--surface-2)" stroke="var(--line-strong)" stroke-width="2"/>'
             '<path d="M78 18 L132 26 L132 98 L78 104 Z" fill="var(--bg)" stroke="var(--line-strong)" stroke-width="2"/>'
             '<path d="M90 52 L100 60 L90 68" stroke="var(--accent)" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
             '<line x1="104" y1="68" x2="118" y2="68" stroke="var(--accent)" stroke-width="3" stroke-linecap="round"/>'
             '<circle cx="124" cy="64" r="3" fill="var(--ink-dim)"/>')
        return svg("0 0 220 112", b, "Drawing: an open door with a command prompt inside.")
    if kind == "forest":
        trees = "".join('<path d="M%d 96 L%d 70" stroke="#8a5a3c" stroke-width="3"/><circle cx="%d" cy="%d" r="%d" fill="%s"/>' % (x, x, x, 60 - (i % 2) * 6, r, LEAF[i % 4])
                        for i, (x, r) in enumerate(((40, 18), (78, 22), (118, 26), (158, 20), (190, 16))))
        return svg("0 0 220 110", '<line x1="16" y1="96" x2="204" y2="96" stroke="var(--line-strong)" stroke-width="2"/>' + trees, "Drawing: a forest of five trees.")
    raise KeyError(kind)

def layer_spot(i):
    g = [
        '<line x1="8" y1="20" x2="56" y2="20" stroke="#8a5a3c" stroke-width="2"/><path d="M32 20 C28 34 18 40 10 50 M32 20 C36 34 46 40 54 50 M32 20 L32 56 M32 34 C26 44 24 50 22 58 M32 34 C38 44 40 50 42 58" stroke="#8a5a3c" stroke-width="3" fill="none" stroke-linecap="round"/>',
        '<path d="M24 58 C26 40 26 24 22 8 L42 8 C38 24 38 40 40 58 Z" fill="#8a5a3c"/><path d="M30 18 C32 22 32 26 30 30 M36 34 C34 38 34 42 36 46" stroke="#6e452d" stroke-width="2" fill="none"/>',
        '<circle cx="32" cy="32" r="26" fill="#c9915f"/><circle cx="32" cy="32" r="19" fill="none" stroke="#a8744f" stroke-width="2"/><circle cx="32" cy="32" r="12" fill="#8a5a3c"/>' + heart(32, 32, 12, "#fbf6ee"),
        '<path d="M32 60 L32 30 M32 40 L14 22 M32 34 L50 16 M22 30 L10 32 M44 24 L54 28" stroke="#8a5a3c" stroke-width="3.5" fill="none" stroke-linecap="round"/>',
        '<path d="M12 52 C10 26 30 10 54 10 C54 34 38 54 12 52 Z" fill="%s"/><path d="M12 52 C24 40 36 28 48 16" stroke="%s" stroke-width="2.5" fill="none"/>' % (LEAF[0], LEAF[3]),
        '<path d="M8 22 L56 22" stroke="#8a5a3c" stroke-width="6" stroke-linecap="round"/><path d="M32 26 C24 38 24 46 32 50 C40 46 40 38 32 26 Z" fill="#e9b45a"/>',
        "".join('<ellipse cx="32" cy="20" rx="7" ry="13" fill="#e9a3b3" transform="rotate(%d 32 32)"/>' % a for a in range(0, 360, 72)) + '<circle cx="32" cy="32" r="6" fill="#e9b45a"/>',
        '<rect x="6" y="20" width="52" height="12" rx="3" fill="#a8744f"/><rect x="6" y="34" width="52" height="12" rx="3" fill="#8a5a3c"/><rect x="6" y="48" width="52" height="10" rx="3" fill="#6e452d"/><ellipse cx="32" cy="39" rx="5" ry="3.5" fill="#e9b45a"/><path d="M32 20 C30 14 34 10 38 8" stroke="%s" stroke-width="2.5" fill="none" stroke-linecap="round"/>' % LEAF[0],
        '<path d="M32 14 C34 8 38 6 42 6" stroke="#6e452d" stroke-width="3" fill="none" stroke-linecap="round"/><circle cx="32" cy="36" r="20" fill="#c0603f"/><path d="M36 12 C44 8 50 12 52 16 C44 18 40 16 36 12 Z" fill="%s"/>' % LEAF[0],
    ][i]
    return '<svg viewBox="0 0 64 64" aria-hidden="true">%s</svg>' % g

# ── the frame ────────────────────────────────────────────────────────────────────────────────────────────────────────
def wordmark_html(beating=True):
    return ('<span aria-hidden="true">Heart<svg%s viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="%s"/></svg>ank<sup>®</sup></span>'
            '<span class="sr">HeartBank®</span>') % (' class="beating"' if beating else "", EMBLEM)

SHARE_ICON = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12M12 3l-4 4M12 3l4 4M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7" fill="none" '
              'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')

def header(lang):
    org = W["org"][lang]
    langs = "".join('<a href="#"%s%s>%s</a>' % (' class="on" aria-current="true"' if code == lang else "", ' lang="km"' if code == "km" else ' lang="en"', esc(label))
                    for code, label in org["langs"])
    return ('<header><a class="wordmark" href="#">%s</a><div class="head-end"><nav class="seg" aria-label="%s">%s</nav>'
            '<button type="button" class="share" aria-label="%s">%s<span class="lbl">%s</span></button></div></header>') % (
        wordmark_html(), esc(org["langLabel"]), langs, esc(org["shareAria"]), SHARE_ICON, esc(org["share"]))

GENRES = {g["slug"]: g for g in W["genres"]}
def genre_name(slug, lang, heading=False):
    g = GENRES[slug]
    return g["name"] if lang == "en" else (g["km"]["heading"] if heading else g["km"]["name"])

def nav(lang, current):
    m = W["menu"]
    items = [("publications", pk(m["publications"], lang))]
    items += [("g:" + s, genre_name(s, lang)) for s in ("white-papers", "positions", "annual-reports", "press")]
    items += [("mission", pk(m["mission"], lang)), ("about", W["pages"]["about"]["eyebrow"][lang]),
              ("roadmap", pk(m["roadmap"], lang)), ("tree", pk(m["treeOfHumanity"], lang)), ("mcp", pk(m["mcp"], lang))]
    out = []
    for key, label in items:
        cls = ' class="sub"' if key.startswith("g:") else ""
        cur = ' aria-current="page"' if key == current else (' aria-current="true"' if key == "publications" and (current or "").startswith("g:") else "")
        out.append('<a href="#"%s%s>%s</a>' % (cls, cur, esc(label)))
    return '<nav class="nav has-more" aria-label="%s">%s<span class="nav-more" aria-hidden="true">›</span></nav>' % ("Pages" if lang == "en" else "ទំព័រ", "".join(out))

def footer(lang, theme):
    org, f = W["org"][lang], W["footer"]
    nb = pk(f["nobank"], lang)
    first, rest = re.match(r"^(.+?[.។])\s*(.*)$", nb, re.S).groups()
    seg = "".join('<button type="button"%s>%s</button>' % (' class="on" aria-pressed="true"' if k == ("dark" if theme == "dark" else "auto") else "", esc(v))
                  for k, v in org["seg"])
    who = "".join('<p class="who">%s</p>' % w for w in org["who"][:2])
    terms = '<p class="who"><a class="link" href="#">%s</a> · <a class="link" href="#">%s</a></p>' % (esc(pk(f["terms"], lang)), esc(pk(f["privacy"], lang)))
    km_mark = '<p class="foot-note">%s</p>' % esc(f["draftMarkKm"]["km"]) if lang == "km" else ""
    return ('<footer class="site"><p class="slogan">%s <a class="wordmark" href="#">%s</a></p>'
            '<p class="disc"><span class="nw">%s</span> %s</p><p class="foot-note">%s</p>%s'
            '<div class="foot-row">%s%s<div class="seg" role="group" aria-label="%s">%s</div></div></footer>') % (
        esc(pk(f["slogan"], lang)), wordmark_html(False), esc(first), esc(rest), esc(org["visits"]), km_mark, who, terms, esc(org["segLabel"]), seg)

def page(lang, theme, current, main, width, title):
    vp = "width=%d" % width
    return ("<!doctype html>\n<html lang=\"%s\" data-theme=\"%s\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"%s\">%s"
            "<title>%s</title>%s<link rel=\"stylesheet\" href=\"hb.css?v=%s\"><link rel=\"stylesheet\" href=\"brand/motion.css?v=%s\">"
            "<link rel=\"stylesheet\" href=\"net.css?v=%s\"><style>[hidden]{display:none!important}</style></head>\n<body><div class=\"app\">%s%s<main>%s</main>%s</div>"
            "<p class=\"board-note\">drawing · %d px</p></body></html>\n") % (
        lang, theme, vp, CRAWLERS, esc(title), FONTS, V("hb.css"), V("brand/motion.css"), V("net.css"), header(lang), nav(lang, current), main, footer(lang, theme), width)

# ── publications ─────────────────────────────────────────────────────────────────────────────────────────────────────
PUBS = W["publications"]
def date_key(p):
    m = re.search(r"\d{4}-\d{2}-\d{2}", p.get("date") or "")
    return m.group(0) if m else ""
def newest(genre, n, include_planned=False):
    ps = [p for p in PUBS if p["genre"] == genre and (include_planned or p["status"] != "Planned")]
    ps.sort(key=date_key, reverse=True)
    return ps[:n]
def eyebrow(p, lang, with_type=True):
    parts = []
    if with_type: parts.append(p["type"] if lang == "en" else W["typeKm"][p["type"]])
    parts.append(p["status"] if lang == "en" else W["statusKm"][p["status"]])
    if p.get("date"): parts.append(p["date"] if lang == "en" else p["dateKm"])
    return " · ".join(esc(x) for x in parts)
def doc_item(p, lang, abstract=True, with_type=False):
    ab = '<span class="abs" lang="en">%s</span>' % p["abstract"] if abstract else ""
    return ('<li><a class="doc" href="#"><span class="meta">%s</span><span class="title" lang="en">%s</span>%s</a></li>') % (
        eyebrow(p, lang, with_type), SM(esc(p["title"])), SM(ab))

def first_sentence(slug, lang):
    """The genre's description, its first sentence (the live genre page's own words, EN and KM alike)."""
    d = GENRES[slug]["description"] if lang == "en" else GENRES[slug]["km"]["description"]
    m = re.match(r"^(.+?[.។])(\s|$)", d)
    return m.group(1) if m else d

# ── the pages ────────────────────────────────────────────────────────────────────────────────────────────────────────
PAGES = W["pages"]
def home(lang, forest=False):
    about = PAGES["about"]
    one = '<section class="hero"><div class="scene">%s</div><h1>%s</h1></section>' % (hero_scene(), esc(about["lede"][lang]))
    wp = newest("white-papers", 3)
    feat = wp[0]
    shelf_wp = ('<section class="shelf"><div class="shelf-head"><h2><a href="#">%s</a></h2></div><p class="shelf-note">%s</p>'
                '<a class="feature" href="#">%s<div><p class="meta">%s</p><p class="title" lang="en">%s</p><p class="abs" lang="en">%s</p></div></a>'
                '<ul class="docs">%s</ul></section>') % (
        esc(genre_name("white-papers", lang, heading=True)), esc(first_sentence("white-papers", lang)),
        paper_spot(), eyebrow(feat, lang), SM(esc(feat["title"])), SM(feat["abstract"]), "".join(doc_item(p, lang, abstract=False) for p in wp[1:]))
    shelves = [shelf_wp]
    for g, n in (("positions", 3), ("annual-reports", 1), ("press", 1)):
        ps = newest(g, n, include_planned=g in ("annual-reports", "press"))
        note = first_sentence(g, lang)
        shelves.append('<section class="shelf"><div class="shelf-head"><h2><a href="#">%s</a></h2></div><p class="shelf-note">%s</p><ul class="docs">%s</ul></section>' % (
            esc(genre_name(g, lang, heading=True)), esc(note), "".join(doc_item(p, lang, abstract=(g != "positions")) for p in ps)))
    shelves.append('<p><a class="back" href="#">%s</a></p>' % esc(NEW["allpubs"][lang]))
    rm = find(W["roadmap"]["picks"], "The Tree as Roadmap")
    rml = find(W["roadmap"]["picks"], "HeartBank® is best understood")
    doors = [("mission", PAGES["mission"]["eyebrow"][lang], PAGES["mission"]["title"][lang], PAGES["mission"]["lede"][lang]),
             ("about", PAGES["about"]["eyebrow"][lang], PAGES["about"]["title"][lang], PAGES["about"]["lede"][lang]),
             ("roadmap", pk(W["menu"]["roadmap"], lang), rm[lang], rml[lang]),
             ("tree", PAGES["tree-of-humanity"]["eyebrow"][lang], PAGES["tree-of-humanity"]["title"][lang], PAGES["tree-of-humanity"]["lede"][lang]),
             ("mcp", PAGES["mcp"]["eyebrow"][lang], PAGES["mcp"]["title"][lang], PAGES["mcp"]["lede"][lang])]
    cards = "".join('<a class="door" href="#">%s<span class="eyebrow">%s</span><span class="title">%s</span><span class="lede">%s</span></a>' % (
        door_spot(k), esc(e), SM(esc(t)), SM(l)) for k, e, t, l in doors)
    if forest:
        # ⛔ no name and no host here: the forest is not public yet (MA A763, local until the founder's go); the board shows WHERE its card goes
        cards = ('<a class="door later" href="#">%s<span class="lede owed">[ the forest\'s card: its name, address and one line, '
                 'written when it is live ]</span></a>' % door_spot("forest")) + cards
    return one + "".join(shelves) + '<section class="doors">%s</section>' % cards

def genre_page(lang, slug="positions", empty=False):
    g = GENRES[slug]
    gp = W["picks"]["genre"]
    pubs = [] if empty else sorted([p for p in PUBS if p["genre"] == slug], key=date_key, reverse=True)
    lst = ('<p class="lede">%s</p>' % pk(find(gp, "No documents in this genre yet"), lang)) if empty else \
        '<ul class="docs">%s</ul>' % "".join(doc_item(p, lang) for p in pubs)
    ceo = pk(find(gp, "CEO:"), lang)
    return ('<a class="back" href="#">%s</a><h1>%s</h1><p class="lede">%s</p>%s'
            '<div class="colophon"><p>%s</p><p>HeartBank<sup>®</sup> · %s <a href="#">miss.aquarius@heartbank.ceo</a>.</p></div>') % (
        esc(pk(find(gp, "← All publications"), lang)), esc(genre_name(slug, lang, heading=True)),
        esc(g["description"] if lang == "en" else g["km"]["description"]), lst,
        pk(find(gp, "All documents dedicated to the commons"), lang), esc(ceo))

def doc_page(lang, state="body"):
    pp = W["picks"]["publication"]
    if state == "missing":
        return '<h1>%s</h1><p class="lede">%s</p><p><a class="back" href="#">%s</a></p>' % (
            esc(pk(find(pp, "Document not found"), lang)), esc(pk(find(pp, "No publication is registered"), lang)), "← " + esc(genre_name("positions", lang, heading=True)))
    if state == "planned":
        p = next(x for x in PUBS if x["slug"] == "2026")
        gslug = "annual-reports"
    else:
        p = next(x for x in PUBS if x["slug"] == W["document"]["slug"])
        gslug = p["genre"]
    head = '<a class="back" href="#">← %s</a><div class="doc-head"><p class="meta">%s</p><h1 lang="en">%s</h1>%s</div>' % (
        esc(genre_name(gslug, lang, heading=True)), eyebrow(p, lang),
        SM(esc(p["title"])), ('<p class="doi">DOI <a href="#">%s</a></p>' % esc(p["doi"])) if p.get("doi") else "")
    if state == "planned":
        tgt = (" — target " + p["date"]) if lang == "en" else (" — គោលដៅ " + p["dateKm"])
        body = ('<div class="callout"><h2>%s%s</h2><p>%s</p></div><h2>%s</h2><p class="lede" lang="en">%s</p>') % (
            esc(pk(find(pp, "Planned"), lang)), esc(tgt), esc(pk(find(pp, "This page reserves"), lang)), esc(pk(find(pp, "Planned scope"), lang)), p["abstract"])
    elif state == "failed":
        body = '<div class="callout"><p>%s</p></div>' % pk(find(pp, "This document could not be loaded"), lang)
    else:
        draft = '<div class="callout"><p>%s</p></div>' % pk(find(pp, "<strong>Draft.</strong>"), lang) if p["status"] == "Draft" else ""
        doc_html = W["document"]["html"]
        if state == "first":
            # the board shows the opening of the document; every word up to the cut is the document's own
            cut = [m.start() for m in re.finditer(r"<h2", doc_html)]
            doc_html = doc_html[: cut[2]] if len(cut) > 2 else doc_html
        body = draft + '<div class="prose" lang="en">%s</div>' % stamp_tables(doc_html)
    colo = ('<div class="colophon"><p>%s</p><p><em>%s</em></p><p>%s <a href="#">miss.aquarius@heartbank.ceo</a>.</p></div>') % (
        pk(find(pp, "Dedicated to the commons under"), lang), pk(find(pp, "Institutional document of HeartBank"), lang), esc(pk(find(pp, "Office of the CEO:"), lang)))
    return head + body + colo

def stamp_tables(h):
    """stackLabels(): every cell gets data-label from its column's header, so a table stacks on a phone (hb.css)."""
    def one(m):
        t = m.group(0)
        heads = [re.sub(r"<[^>]+>", "", x).strip() for x in re.findall(r"<th[^>]*>(.*?)</th>", t, re.S)]
        if not heads: return t
        def row(r):
            i = [0]
            def cell(c):
                lab = heads[i[0]] if i[0] < len(heads) else ""
                i[0] += 1
                return '<td data-label="%s"' % esc(lab)
            return re.sub(r"<td(?=[\s>])", cell, r.group(0))
        return re.sub(r"<tr>.*?</tr>", row, t, flags=re.S)
    return re.sub(r"<table>.*?</table>", one, h, flags=re.S)

def roadmap_page(lang):
    R = W["roadmap"]; rp = R["picks"]
    sm = {s["key"]: s for s in R["statusMeta"]}
    chip = lambda k: '<span class="chip %s"><i></i>%s</span>' % (k, esc(sm[k][lang]))
    desc = {"sprouted": "Live in the world", "reaching": "Being cultivated now", "seeded": "Designed and documented", "promised": "The horizon"}
    statuses = "".join('<li>%s<span>%s</span></li>' % (chip(k), esc(pk(find(rp, desc[k]), lang))) for k in ("sprouted", "reaching", "seeded", "promised"))
    layers = R["layers"][lang]
    now, nxt, later = (pk(find(rp, w), lang) for w in ("Now", "Next", "Later"))
    cards = ""
    for i, L in enumerate(layers):
        dl = '<div><dt>%s</dt><dd>%s<br>%s</dd></div>' % (esc(now), chip(L["now"]["status"]), esc(L["now"]["text"]))
        if L.get("next"): dl += '<div><dt>%s</dt><dd>%s</dd></div>' % (esc(nxt), esc(L["next"]))
        if L.get("later"): dl += '<div><dt>%s</dt><dd>%s</dd></div>' % (esc(later), esc(L["later"]))
        cards += '<section class="layer">%s<div><p class="eyebrow">%s</p><h2>%s</h2><p class="maps">%s</p></div><p class="body">%s</p><dl>%s</dl></section>' % (
            layer_spot(i), esc(L["part"]), SM(esc(L["name"])), SM(esc(L["maps"])), SM(esc(L["body"])), SM(dl))
    faces = [("Tree of Humanity →", "the literal global family tree"), ("Mission →", "what the institution exists to do"),
             (None, "the architecture of the steward"), (None, "the institution's inaugural white paper")]
    fixed = ["Miss Aquarius →", "HeartBank: An Introduction →"]
    fl = ""
    for j, (a, b) in enumerate(faces):
        label = pk(find(rp, a), lang) if a else fixed[j - 2]
        fl += '<li><a href="#">%s</a><span>%s</span></li>' % (esc(label), esc(pk(find(rp, b), lang)))
    return ('<p class="eyebrow" style="margin-top:14px">%s</p><h1>%s</h1><p class="lede it">%s</p>'
            '<p>%s</p><p>%s</p><p>%s</p><h2 style="font-size:var(--fs-20);margin-top:28px">%s</h2><ul class="statuses">%s</ul>'
            '<div class="layers">%s</div><h2 style="font-size:var(--fs-20);margin-top:36px">%s</h2><ul class="faces">%s</ul>') % (
        esc(pk(find(rp, "Product Roadmap"), lang)), esc(pk(find(rp, "The Tree as Roadmap"), lang)), pk(find(rp, "HeartBank® is best understood"), lang),
        pk(find(rp, "Most roadmaps are quarter grids"), lang), pk(find(rp, "Each layer carries the same three columns"), lang),
        pk(find(rp, "The literal tree"), lang).replace('href=""', 'href="#"'),
        esc(pk(find(rp, "The four statuses"), lang)), statuses, cards, pk(find(rp, "The roadmap is one face"), lang), fl)

# ── the boards ───────────────────────────────────────────────────────────────────────────────────────────────────────
PH, DT = 390, 1280
BOARDS = [
    # file, page (wall tab), title, width, lang, theme, current-nav, builder
    ("HomeEnPhone.html", "home", "1 · Home, English, phone", PH, "en", "light", None, lambda: home("en")),
    ("HomeEnDesktop.html", "home", "2 · Home, English, desktop", DT, "en", "light", None, lambda: home("en")),
    ("HomeKmPhone.html", "home", "3 · Home, Khmer, phone", PH, "km", "light", None, lambda: home("km")),
    ("HomeEnDarkPhone.html", "home", "4 · Home, English, phone, dark", PH, "en", "dark", None, lambda: home("en")),
    ("HomeForestPhone.html", "home", "5 · Home, once the forest is live", PH, "en", "light", None, lambda: home("en", forest=True)),
    ("GenreEnPhone.html", "writing", "6 · Position Papers, English, phone", PH, "en", "light", "g:positions", lambda: genre_page("en")),
    ("GenreEnDesktop.html", "writing", "7 · Position Papers, English, desktop", DT, "en", "light", "g:positions", lambda: genre_page("en")),
    ("GenreKmPhone.html", "writing", "8 · Position Papers, Khmer, phone", PH, "km", "light", "g:positions", lambda: genre_page("km")),
    ("DocumentEnPhone.html", "writing", "9 · A document, English, phone (its opening)", PH, "en", "light", "g:positions", lambda: doc_page("en", "first")),
    ("DocumentEnDesktop.html", "writing", "10 · A document, English, desktop (whole)", DT, "en", "light", "g:positions", lambda: doc_page("en")),
    ("DocumentKmPhone.html", "writing", "11 · A document, Khmer, phone (its opening)", PH, "km", "light", "g:positions", lambda: doc_page("km", "first")),
    ("DocumentEnDarkPhone.html", "writing", "12 · A document, English, phone, dark (its opening)", PH, "en", "dark", "g:positions", lambda: doc_page("en", "first")),
    ("RoadmapEnPhone.html", "roadmap", "13 · Product Roadmap, English, phone", PH, "en", "light", "roadmap", lambda: roadmap_page("en")),
    ("RoadmapEnDesktop.html", "roadmap", "14 · Product Roadmap, English, desktop", DT, "en", "light", "roadmap", lambda: roadmap_page("en")),
    ("RoadmapKmPhone.html", "roadmap", "15 · Product Roadmap, Khmer, phone", PH, "km", "light", "roadmap", lambda: roadmap_page("km")),
    ("StatePlannedPhone.html", "states", "16 · A planned document (Annual Report 2026)", PH, "en", "light", "g:annual-reports", lambda: doc_page("en", "planned")),
    ("StateFailedPhone.html", "states", "17 · A document that could not load", PH, "en", "light", "g:positions", lambda: doc_page("en", "failed")),
    ("StateMissingPhone.html", "states", "18 · No document at this address", PH, "en", "light", "g:positions", lambda: doc_page("en", "missing")),
    ("StateEmptyPhone.html", "states", "19 · A genre with no documents yet", PH, "en", "light", "g:press", lambda: genre_page("en", "press", empty=True)),
    ("StatePlannedKmPhone.html", "states", "20 · A planned document, Khmer", PH, "km", "light", "g:annual-reports", lambda: doc_page("km", "planned")),
]
PAGES_WALL = [{"id": "home", "name": "Home"}, {"id": "writing", "name": "Writing"}, {"id": "roadmap", "name": "Roadmap"}, {"id": "states", "name": "States"}]

def write_all():
    for f, _pg, title, w, lang, theme, cur, build in BOARDS:
        doc = page(lang, theme, cur, build(), w, title.split("·", 1)[1].strip() + " — heartbank.net drawing")
        io.open(os.path.join(HERE, f), "w", encoding="utf-8").write(doc)

def measure():
    """Heights from real Chrome at each board's own width (measure.mjs); screenshots land in shots/ for review."""
    r = subprocess.run(["node", os.path.join(HERE, "measure.mjs")] + ["%s:%d" % (b[0], b[3]) for b in BOARDS], capture_output=True, text=True)
    if r.returncode: sys.exit("measure.mjs failed:\n" + r.stdout + r.stderr)
    return json.loads(r.stdout)

def canvas(heights):
    arts, x_by_page = [], {}
    for f, pg, title, w, *_ in BOARDS:
        x = x_by_page.get(pg, 0)
        arts.append({"file": f, "x": x, "y": 0, "w": w, "h": heights[f], "title": title, "page": pg})
        x_by_page[pg] = x + w + 120
    json.dump({"pages": PAGES_WALL, "artboards": arts}, io.open(os.path.join(HERE, "canvas.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

if __name__ == "__main__":
    write_all()
    hs = measure()
    json.dump(hs, io.open(os.path.join(HERE, "heights.json"), "w"), indent=0)
    canvas(hs)
    print("%d boards written; canvas.json + heights.json from measured pages" % len(BOARDS))
