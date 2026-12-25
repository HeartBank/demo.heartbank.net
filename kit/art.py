"""The scene every demo site shares: a person at a drawing table, and that site's own screens pegged on a line above it.
Two compositions, wide and narrow, from one set of parts. Colors that change with the site or the hour are CSS variables (build.py
sets --wall…; shell.css the rest). Every shape's own attributes are the finished still picture; the motion is CSS (/build Default 34).
The hand is heartbank.org's kitchen (art/kitchen.py): the same heads, the same light."""

n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")


def attrs(k): return "".join(f' {q.rstrip("_").replace("_", "-")}="{v}"' for q, v in k.items())
def g(x, y, body, s=1, cls="", flip=False, rot=0, k=None):
    t = f"translate({n(x)} {n(y)})" + (f" rotate({rot})" if rot else "") + (f" scale({'-' if flip else ''}{s} {s})" if s != 1 or flip else "")
    if cls: body = f'<g class="{cls}"' + (f' style="--k:{k}"' if k is not None else "") + f">{body}</g>"
    return f'<g transform="{t}">{body}</g>'
def P(d, fill="none", **k): return f'<path d="{d}" fill="{fill}"{attrs(k)}/>'
def L(d, c, w, **k): return P(d, "none", stroke=c, stroke_width=w, stroke_linecap="round", stroke_linejoin="round", **k)
def C(x, y, r, f, **k): return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{f}"{attrs(k)}/>'
def R(x, y, w, h, f, rx=0, **k): return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"' + (f' rx="{rx}"' if rx else "") + f' fill="{f}"{attrs(k)}/>'


SK, SK2, INK = "#b87346", "#94552f", "#2b1410"


def head():
    "profile facing right, neck at 0,0, about 84 high; hair tied in a long tail, a pencil behind the ear"
    h = g(-27, -58, P("M4 -6C-26 -16 -44 6 -40 40C-38 62 -46 74 -52 82C-30 82 -16 62 -16 38C-16 20 -8 14 6 14Z", "#2a1722") + L("M-8 -4C-26 0 -32 20 -29 44", "#7b4a63", 2.2, opacity=".8"), cls="tail")
    h += P("M-12 12L-10 -20H16L15 14C6 20 -6 19 -12 12Z", SK2)
    h += P("M-24 -44C-26 -72 -8 -84 10 -82C30 -80 36 -66 35 -52C36 -47 41 -42 42 -38C42 -35 37 -35 36 -33C37 -29 36 -27 35 -25C36 -17 30 -11 20 -11C2 -10 -20 -20 -24 -44Z", SK)
    h += L("M36 -58C35 -52 41 -44 42 -38", "var(--rim)", 2, opacity="var(--edge)")
    h += P("M-26 -34C-38 -70 -14 -94 14 -89C31 -86 38 -74 36 -60C26 -68 14 -70 4 -63C2 -52 -3 -46 -6 -38C-11 -28 -20 -26 -26 -34Z", "#2a1722") + L("M-17 -64C-11 -78 2 -84 15 -82", "#7b4a63", 2.4, opacity=".8")
    h += C(-27, -56, 6, "#f0b429")
    h += L("M20 -46Q25.5 -41.5 31 -46", INK, 2.4) + L("M18 -56Q25 -60 31.5 -56.5", INK, 2.4)
    h += L("M35 -27C31 -21.5 26 -21.5 21 -26", "#7a2f1c", 2.4) + C(22, -34, 5.5, "#e4572e", opacity=".22")
    h += P("M-7 -48C-13 -50 -14 -36 -6 -34Z", SK) + L("M-8 -45C-11 -44 -10 -39 -7 -38", SK2, 1.6) + C(-6, -30, 2.8, "#f0b429")
    return h + L("M-22 -44L16 -57", "#e9a63a", 4) + L("M15 -56.6L20 -58.4", "#f6dcb4", 3.4) + L("M-22 -44L-25 -43", "#d9573f", 4.4)


def artist(kr):
    "seated behind the table, facing right (flip her); waist at 0,0; the drawing hand is at 126,-64"
    o = P("M-52 10C-60 -52 -54 -112 -26 -134C-6 -146 22 -142 35 -120C48 -96 46 -40 42 10Z", "#fbeed8")
    o += P("M-52 10C-60 -52 -54 -112 -26 -134C-37 -100 -36 -48 -22 10Z", "#d9bd97", opacity=".6") + L("M32 -124C46 -100 46 -56 43 -14", "var(--rim)", 3, opacity=".9")
    o += g(5, -138, head(), rot=13)
    # the krama, knotted at the front
    o += P("M-28 -136C-12 -122 14 -122 30 -132C37 -126 34 -114 26 -110C6 -101 -20 -108 -33 -122C-36 -128 -34 -133 -28 -136Z", f"url(#{kr})") + P("M14 -110C24 -96 28 -78 26 -60L9 -62C11 -78 7 -94 2 -106Z", f"url(#{kr})")
    # the arm that draws: a small true movement of the hand and its pencil
    o += L("M-8 -100C-8 -72 8 -52 34 -46", "#fbeed8", 31) + L("M-22 -92C-22 -64 -4 -40 24 -33", "#d9bd97", 3, opacity=".9")
    hand = L("M52 -47C70 -45 90 -53 108 -62", SK, 15) + L("M118 -92L141 -40", "#e9a63a", 5) + L("M141 -40L144 -33", "#f6dcb4", 4) + L("M144.4 -32.4L145 -31", INK, 2.4) + P("M102 -70C110 -77 126 -76 131 -68C135 -60 130 -52 120 -52C110 -51 101 -56 102 -70Z", SK) + L("M118 -71C124 -68 129 -64 131 -60M114 -66C120 -63 125 -59 127 -55", SK2, 1.6, opacity=".7")
    # the sleeve ends in a cuff, over the forearm, so the arm comes out of the shirt
    cuff = L("M14 -58C28 -50 40 -47 50 -47", "#fbeed8", 31) + P("M52 -63C59 -58 60 -38 55 -31C62 -33 67 -40 66 -48C65 -57 60 -62 52 -63Z", "#d9bd97") + L("M-6 -54C10 -38 30 -32 50 -31", "#d9bd97", 2.6)
    return o + f'<g class="arm"><g class="hand">{hand}</g>{cuff}</g>'


def board(ln):
    "the tilted drawing board seen a little from above, its foot at 0,0; the sheet carries a phone being drawn"
    o = L("M44 0L74 -74M150 0L132 -52", "var(--wood2)", 8)
    o += P("M-6 -6L48 -122L222 -122L190 -6Z", "var(--wood2)") + P("M-6 -12L48 -128L222 -128L190 -12Z", "var(--wood3)") + L("M48 -127H221", "var(--rim)", 2.2, opacity=".8")
    o += P("M32 -26L70 -116H190L166 -26Z", "var(--paper)")
    # the phone, skewed with the sheet
    ph = R(0, 0, 62, 80, "none", 9, stroke=ln, stroke_width=3) + R(9, 11, 44, 24, ln, 4, opacity=".28") + L("M10 45H50M10 54H38", ln, 3, opacity=".75") + R(10, 62, 26, 9, ln, 4.5)
    o += f'<g transform="translate(110 -112) skewX(-21)">{ph}</g>' + L("M66 -44H92M72 -56H94M78 -68H100", ln, 2, opacity=".35")
    return o + P("M64 -119L76 -119L73 -111L61 -111Z", "#f0b429") + P("M182 -119L194 -119L191 -111L179 -111Z", "#f0b429")


def lamp(k):
    "a jointed lamp, its foot at 0,0, its shade over the board to the right"
    o = f'<g class="lamplight"><path d="M108 -206L62 0H300L160 -196Z" fill="url(#cone{k})"/></g>'
    o += P("M-26 0C-26 -10 26 -10 26 0Z", "var(--metal)") + L("M0 -6L-26 -112L74 -214", "var(--metal)", 6) + C(-26, -112, 7, "#f0b429") + C(74, -214, 6, "#f0b429")
    return o + g(82, -216, P("M-10 -12C6 -18 20 -12 26 -4L58 26C40 44 10 40 -8 26Z", "#e4572e") + P("M-10 -12C-2 -14 4 -14 8 -13C0 4 -2 18 4 34C-2 32 -6 29 -8 26Z", "#b63c1d", opacity=".7") + P("M8 34C20 46 48 40 58 26C40 20 18 24 8 34Z", "var(--bulb)"), rot=12)


def steam(): return "".join(f'<g class="steam" style="--k:{i}">{L(d, "var(--steam)", w)}</g>' for i, (d, w) in enumerate((("M-7 0C-14 -12 0 -22 -7 -36", 4.6), ("M7 -2C0 -16 14 -28 6 -44", 5))))
def cup(): return g(0, -44, steam()) + P("M-20 -36H20L15 0H-15Z", "#1f7a80") + P("M-20 -36H-6L-8 0H-15Z", "#2f9aa0") + L("M19 -29C33 -30 32 -10 16 -11", "#1f7a80", 5) + P("M-20 -36C-20 -41 20 -41 20 -36C20 -32 -20 -32 -20 -36Z", "#5a2f1c")
def jar():
    o = "".join(L(f"M{x} -30L{x + dx} {y}", c, 5) + L(f"M{x + dx} {y}L{x + dx + dx * .08:.1f} {y - 7}", "#f6dcb4", 4) for x, dx, y, c in ((-9, -9, -78, "#e4572e"), (0, 3, -88, "#f0b429"), (9, 13, -72, "#2f9aa0")))
    return o + P("M-19 -42H19L16 0H-16Z", "#fbeed8") + P("M-19 -42H-7L-6 0H-16Z", "#d9bd97", opacity=".7") + L("M-17 -28H17M-16.500 -22H16.500", "#c23b4a", 2.4)
def leaf(l, w, c): return P(f"M0 0C{n(l * .25)} {-w} {n(l * .75)} {-w} {l} 0C{n(l * .75)} {n(w * .8)} {n(l * .25)} {n(w * .8)} 0 0Z", c) + L(f"M4 0H{n(l * .9)}", "var(--vein)", 1.6)
def plant():
    o = "".join(g(0, -46, leaf(l, w, "var(--leaf)" if i % 2 else "var(--leaf2)"), rot=a, cls="sway", k=i) for i, (l, w, a) in enumerate(((104, 20, -96), (92, 19, -58), (92, 19, -132), (70, 16, -26), (70, 16, -160))))
    return o + P("M-30 -52H30L22 0H-22Z", "#c4683c") + P("M-30 -52H-12L-10 0H-22Z", "#de8553") + R(-33, -58, 66, 11, "#de8553", 4)
def gecko():
    "the house gecko on the wall; it flicks its tail"
    c, d = "var(--gecko)", "var(--gecko2)"
    t = f'<g class="flick">{L("M0 16C2 32 -10 40 -4 54", c, 5)}</g>'
    return t + L("M-3 -6L-15 -13L-18 -9M3 -6L15 -15L19 -12M-3 10L-15 15L-16 20M3 10L14 17L14 22", c, 3.4) + P("M0 -16C8 -10 7 12 0 20C-7 12 -8 -10 0 -16Z", c) + P("M0 -34C8 -31 8 -18 0 -13C-8 -18 -8 -31 0 -34Z", c) + C(-4.500, -26, 1.7, INK) + C(4.500, -26, 1.7, INK) + "".join(C(x, y, 1.4, d) for x, y in ((-2, -6), (2, 0), (-2, 6), (1, 12)))


def rolls():
    "finished drawings, rolled up in a basket"
    o = "".join(g(x, -40, R(-9, -y, 18, y, c, 3) + R(-9, -y, 6, y, "#000", 3, opacity=".1") + C(0, -y, 9, "#fff3d8") + C(0, -y, 4.500, "#c9a27a") + R(-9, -y * .55, 18, 6, b), rot=a) for x, y, a, c, b in ((-24, 92, -13, "#fbeed8", "#e4572e"), (-6, 116, -4, "#fff8ea", "#2f9aa0"), (12, 98, 5, "#fbeed8", "#f0b429"), (28, 82, 14, "#fff8ea", "#e4572e")))
    return o + P("M-46 -62H46L36 0H-36Z", "#dda768") + "".join(L(f"M{-44 + i} {-50 + i * 1.1}H{44 - i}", "#a9713c", 2.2) for i in (0, 10, 20, 30, 40)) + R(-50, -68, 100, 11, "#c88a4a", 5)
def books():
    return R(-62, -20, 124, 20, "#1f7a80", 4) + R(-54, -15, 112, 10, "#fff3d8", 2) + R(-52, -38, 108, 18, "#e4572e", 4) + R(-44, -34, 96, 9, "#fff3d8", 2) + g(4, -38, R(-50, -15, 96, 15, "#f0b429", 4) + R(-43, -11, 86, 7, "#fff3d8", 2), rot=-3)
def triangle():
    return P("M-44 0L40 0L40 -84Z M-4 -12L28 -12L28 -44Z", "#9fd8dc", fill_rule="evenodd", opacity=".85") + "".join(L(f"M{-24 + i * 12} 0V-5", "#1f7a80", 1.6) for i in range(5))


def screen(i, x, y, w, h, href, k, rot):
    "one real screen, pegged to the line at x,y; the image is the drawing itself, only shrunk"
    b = R(-w / 2 + 5, 11, w, h, "#000", 11, opacity=".2") + R(-w / 2 - 4, 4, w + 8, h + 8, "var(--sheet)", 13)
    b += f'<clipPath id="s{k}{i}"><rect x="{n(-w / 2)}" y="8" width="{n(w)}" height="{n(h)}" rx="9"/></clipPath><image href="{href}" x="{n(-w / 2)}" y="8" width="{n(w)}" height="{n(h)}" preserveAspectRatio="xMidYMin slice" clip-path="url(#s{k}{i})"/>'
    b += R(-5, -9, 10, 25, "#e9b872", 3) + L("M0 -7V14", "#a9713c", 1.6) + R(-6, 1, 12, 3, "#8f5630", 1)
    return g(x, y, b, rot=rot, cls="hang", k=i)


def line(x1, y1, x2, y2, sag, at):
    q = lambda t: ((1 - t) ** 2 * x1 + 2 * t * (1 - t) * (x1 + x2) / 2 + t * t * x2, (1 - t) ** 2 * y1 + 2 * t * (1 - t) * ((y1 + y2) / 2 + sag) + t * t * y2)
    return L(f"M{x1} {y1}Q{n((x1 + x2) / 2)} {n((y1 + y2) / 2 + sag)} {x2} {y2}", "var(--string)", 2.6), [q(t) for t in at]


def defs(k): return (f'<defs><radialGradient id="lg{k}"><stop offset="0" stop-color="#ffc861" stop-opacity=".6"/><stop offset=".5" stop-color="#ffb04a" stop-opacity=".2"/><stop offset="1" stop-color="#ffb04a" stop-opacity="0"/></radialGradient>'
    f'<linearGradient id="cone{k}" x1=".4" y1="0" x2=".5" y2="1"><stop offset="0" stop-color="#ffe9a8" stop-opacity=".75"/><stop offset="1" stop-color="#ffd27a" stop-opacity=".08"/></linearGradient>'
    f'<linearGradient id="bm{k}" x1="0" y1="0" x2=".5" y2="1"><stop offset="0" stop-color="#fff6d8" stop-opacity=".34"/><stop offset="1" stop-color="#fff6d8" stop-opacity=".04"/></linearGradient>'
    f'<pattern id="kr{k}" width="9" height="9" patternUnits="userSpaceOnUse"><rect width="9" height="9" fill="#fff6ea"/><path d="M0 0H4.5V9H0ZM0 0V4.5H9V0Z" fill="#c23b4a" opacity=".62"/></pattern></defs>')


def sun(k, x, y, w, h):
    "the window's light on the wall, by day"
    f = lambda a, b, c, d: P(f"M{n(x + a * w + c * -h * .42)} {n(y + c * h)}H{n(x + b * w + c * -h * .42)}L{n(x + b * w - d * h * .42)} {n(y + d * h)}H{n(x + a * w - d * h * .42)}Z", f"url(#bm{k})")
    return f'<g class="beam">{f(0, .47, 0, .47)}{f(.53, 1, 0, .47)}{f(0, .47, .53, 1)}{f(.53, 1, .53, 1)}</g>'


def table(x, y, w, H, k=3):
    return R(x, y, w, 24, "var(--wood)", 5) + L(f"M{x + 4} {y + 2}H{x + w - 4}", "var(--rim)", 2.2, opacity=".75") + R(x + 14, y + 24, w - 28, H - y - 24, "var(--wood2)") + "".join(R(x + 34 + i * (w - 48) / k, y + 40, (w - 48) / k - 20, 40, "var(--wood)", 6) + C(x + 24 + (i + .5) * (w - 48) / k, y + 60, 4.5, "#f0b429") for i in range(k))


def wide(pins, ln):
    W, H = 1240, 716
    o = defs("w") + sun("w", 860, 40, 330, 470) + f'<circle class="lamplight" cx="870" cy="470" r="420" fill="url(#lgw)"/>'
    rope, at = line(520, 26, 1262, 20, 74, (.13, .305, .475, .645, .815))
    o += rope + "".join(screen(i, x, y, 98, 204, h, "w", r) for i, ((x, y), h, r) in enumerate(zip(at, pins, (-2, 1.5, -1, 2, -1.5))))
    o += g(1206, 384, gecko(), rot=-24)
    y = 584
    o += g(1070, y, artist("krw"), s=1.32, flip=True)
    o += g(118, y, rolls()) + g(268, y, triangle()) + g(400, y, books())
    o += table(-20, y, 1280, H, 5) + g(742, y, board(ln), s=1.02) + g(654, y, lamp("w"), s=.98)
    o += g(596, y, plant(), s=.86) + g(1150, y, cup()) + g(1204, y, jar(), s=.95)
    # her drawing arm passes in front of the board
    return f'<svg class="scene on-wide" viewBox="0 0 {W} {H}" preserveAspectRatio="xMaxYMax slice" aria-hidden="true">{o}{g(1070, y, arm(), s=1.32, flip=True)}</svg>'


def arm():
    a = artist("krw"); i = a.index('<g class="arm">'); return a[i:]


def narrow(pins, ln):
    W, H = 366, 520
    o = defs("n") + sun("n", 210, 20, 170, 300) + '<circle class="lamplight" cx="170" cy="340" r="230" fill="url(#lgn)"/>'
    rope, at = line(-14, 18, 380, 12, 44, (.19, .5, .81))
    o += rope + "".join(screen(i, x, y, 78, 162, h, "n", r) for i, ((x, y), h, r) in enumerate(zip(at, pins, (-2, 1.5, -1.5))))
    y = 446
    o += g(286, y, artist("krn"), s=1.0, flip=True) + table(-20, y, 406, H) + g(56, y, board(ln), s=.74) + g(34, y, lamp("n"), s=.72) + g(338, y, cup(), s=.82)
    return f'<svg class="scene on-narrow" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice" aria-hidden="true">{o}{g(286, y, arm(), s=1.0, flip=True)}</svg>'
