// Every drawing of one group on a surface you can drag and zoom. Only the drawings near the window load, six at a time, nearest first,
// and the first view is close enough to read (a group can hold 160 screens; loading them all at once is what made the old wall crawl).
(() => {
  const d = document, id = (x) => d.getElementById(x), data = JSON.parse(id("data").textContent), stage = id("stage"), world = id("world"), tabs = id("tabs");
  let s = 1, tx = 0, ty = 0, cur = null, frames = [], busy = 0, lang = "en", timer;
  const store = (k, v) => { try { localStorage.setItem(k, v); } catch { /* blocked */ } };
  try { const l = localStorage.getItem("hb-lang"); lang = l === "km" || (!l && (navigator.language || "").toLowerCase().startsWith("km")) ? "km" : "en"; } catch { /* blocked */ }
  // the part of the window nothing covers
  const room = () => { const r = d.querySelector("header").getBoundingClientRect(), side = innerWidth >= 1024; return { x: side ? r.right : 0, y: side ? 0 : r.bottom, w: innerWidth - (side ? r.right : 0), h: innerHeight - (side ? 0 : r.bottom) }; };

  function load() {
    const cx = (innerWidth / 2 - tx) / s, cy = (innerHeight / 2 - ty) / s, m = 300 / s;
    const near = frames.filter((f) => !f.src && f.x < (innerWidth - tx) / s + m && f.x + f.w > -tx / s - m && f.y < (innerHeight - ty) / s + m && f.y + f.h > -ty / s - m)
      .sort((a, b) => Math.hypot(a.x + a.w / 2 - cx, a.y - cy) - Math.hypot(b.x + b.w / 2 - cx, b.y - cy));
    while (busy < 6 && near.length) {
      const f = near.shift(), el = d.createElement("iframe"), group = cur; let over = false; f.src = true; busy++;
      const done = () => { if (over) return; over = true; el.classList.add("on"); if (group === cur) { busy--; load(); } };
      el.title = f.title; el.tabIndex = -1; el.setAttribute("scrolling", "no"); el.addEventListener("load", done); setTimeout(done, 5000); el.src = f.href; f.el.append(el);
    }
  }
  const apply = () => { world.style.transform = `translate(${tx}px,${ty}px) scale(${s})`; clearTimeout(timer); timer = setTimeout(load, 90); };
  function zoomAt(k, cx, cy) { const n = Math.min(3, Math.max(.04, s * k)); tx = cx - (cx - tx) * (n / s); ty = cy - (cy - ty) * (n / s); s = n; apply(); }
  function fit() { const r = room(), W = Math.max(...frames.map((f) => f.x + f.w)), H = Math.max(...frames.map((f) => f.y + f.h)), p = 32; s = Math.min((r.w - 2 * p) / W, (r.h - 2 * p - 60) / (H + 80), 1); tx = r.x + (r.w - W * s) / 2; ty = r.y + p + 60 * s + Math.max(0, (r.h - 2 * p - (H + 80) * s) / 2); apply(); }
  function start() { const r = room(), f = frames[0]; s = r.w < 700 ? Math.min(.72, (r.w - 48) / f.w) : Math.min(.62, (r.w - 80) / f.w); tx = r.x + (r.w < 700 ? 24 : 40); ty = r.y + 24 + 64 * s + (r.y ? 0 : 20); apply(); }
  function see(f) { const r = room(); if (f.x * s + tx < r.x || (f.x + f.w) * s + tx > r.x + r.w || f.y * s + ty < r.y || f.y * s + ty > r.y + r.h - 80) { tx = r.x + (r.w - f.w * s) / 2 - f.x * s; ty = r.y + 80 - f.y * s; apply(); } }

  // to one part of a subdomain: its heading near the top, its first drawing beside the panel
  function part(p) { const x = cur.s.find((q) => q[0] === p); if (x) { start(); ty -= x[2] * s; apply(); } for (const t of tabs.children) if (t.dataset.part) t.dataset.part === (x || cur.s[0] || [])[0] && t.dataset.id === cur.id ? t.setAttribute("aria-current", "true") : t.removeAttribute("aria-current"); }
  function show(gid) {
    cur = data.g.find((g) => g.id === gid) || data.g.find((g) => g.p.includes(gid)) || data.g[0]; busy = 0; world.textContent = "";
    frames = cur.b.map(([href, title, x, y, w, h]) => {
      const el = d.createElement("a"), cap = d.createElement("span"); el.className = "frame"; el.href = href; el.target = "_blank"; el.rel = "noopener"; el.draggable = false;
      el.style.cssText = `left:${x}px;top:${y}px;width:${w}px;height:${h}px`; cap.className = "cap"; cap.textContent = title; el.append(cap); world.append(el);
      const f = { href, title, x, y, w, h, el, src: false }; el.addEventListener("focus", () => { if (el.matches(":focus-visible")) see(f); }); return f;
    });
    for (const [, name, y] of cur.s) { const h = d.createElement("h2"); h.className = "sec"; h.style.top = y + "px"; h.dataset.en = name.en; h.dataset.km = name.km || name.en; h.textContent = h.dataset[lang]; world.append(h); }
    for (const t of tabs.children) { const on = t.dataset.id === cur.id; if (t.dataset.part) { t.hidden = !on; continue; } on ? t.setAttribute("aria-current", "true") : t.removeAttribute("aria-current"); if (on) t.scrollIntoView({ block: "nearest", inline: "center" }); }
    start(); part(gid);
  }
  function words() {
    d.documentElement.lang = lang; const w = (k) => data.w[k][lang];
    id("home").href = lang === "km" ? "km/" : "./"; id("home").title = w("back"); tabs.setAttribute("aria-label", w("groups"));
    id("fit").textContent = w("fit"); id("in").setAttribute("aria-label", w("zin")); id("out").setAttribute("aria-label", w("zout")); id("hint").textContent = w("wall_how");
    d.querySelectorAll("[data-l]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.l === lang)));
    world.querySelectorAll(".sec").forEach((h) => { h.textContent = h.dataset[lang]; });
    const at = tabs.querySelector("[data-part][aria-current]")?.dataset.part;
    tabs.replaceChildren(...data.g.flatMap((g) => { const b = d.createElement("button"), n = d.createElement("span"); b.type = "button"; b.className = "tab"; b.dataset.id = g.id; b.textContent = g.name[lang] || g.name.en; n.textContent = g.n; b.append(n); if (cur && g.id === cur.id) b.setAttribute("aria-current", "true"); b.addEventListener("click", () => { history.replaceState(null, "", "#" + g.id); show(g.id); });
      return [b, ...g.s.map(([p, name, , c]) => { const e = d.createElement("button"), m = d.createElement("span"); e.type = "button"; e.className = "tab sub"; e.dataset.id = g.id; e.dataset.part = p; e.hidden = !cur || cur.id !== g.id; e.textContent = name[lang] || name.en; m.textContent = c; e.append(m); if (p === at && !e.hidden) e.setAttribute("aria-current", "true"); e.addEventListener("click", () => { history.replaceState(null, "", "#" + p); part(p); }); return e; })]; }));
  }
  d.querySelectorAll("[data-l]").forEach((b) => b.addEventListener("click", () => { lang = b.dataset.l; store("hb-lang", lang); words(); }));
  id("fit").addEventListener("click", fit); id("in").addEventListener("click", () => zoomAt(1.3, innerWidth / 2, innerHeight / 2)); id("out").addEventListener("click", () => zoomAt(1 / 1.3, innerWidth / 2, innerHeight / 2));
  const quiet = () => id("hint").classList.add("gone");
  stage.addEventListener("wheel", (e) => { e.preventDefault(); quiet(); if (e.ctrlKey || e.metaKey) zoomAt(Math.pow(.992, e.deltaY), e.clientX, e.clientY); else { tx -= e.deltaX; ty -= e.deltaY; apply(); } }, { passive: false });

  // The pointer is captured only once a drag has begun, so a tap still lands on the drawing under it.
  const pts = new Map(); let from = null, moved = false, gap = 0;
  stage.addEventListener("pointerdown", (e) => { if (!pts.size) { moved = false; from = { x: e.clientX, y: e.clientY }; } pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); gap = 0; });
  stage.addEventListener("pointermove", (e) => {
    const p = pts.get(e.pointerId); if (!p) return;
    if (!moved && pts.size === 1 && Math.hypot(e.clientX - from.x, e.clientY - from.y) < 7) return;
    if (!moved) { moved = true; stage.classList.add("drag"); quiet(); for (const k of pts.keys()) try { stage.setPointerCapture(k); } catch { /* gone */ } }
    const dx = e.clientX - p.x, dy = e.clientY - p.y; pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pts.size === 1) { tx += dx; ty += dy; apply(); }
    else { const [a, b] = [...pts.values()], g = Math.hypot(a.x - b.x, a.y - b.y); tx += dx / 2; ty += dy / 2; if (gap) zoomAt(g / gap, (a.x + b.x) / 2, (a.y + b.y) / 2); else apply(); gap = g; }
  });
  const up = (e) => { pts.delete(e.pointerId); gap = 0; if (!pts.size) stage.classList.remove("drag"); };
  addEventListener("pointerup", up); addEventListener("pointercancel", up);
  stage.addEventListener("click", (e) => { if (moved && e.detail) { e.preventDefault(); e.stopPropagation(); } }, true);
  stage.addEventListener("scroll", () => { stage.scrollLeft = stage.scrollTop = 0; });
  addEventListener("keydown", (e) => { if (e.metaKey || e.ctrlKey) return; if (e.key === "+" || e.key === "=") zoomAt(1.3, innerWidth / 2, innerHeight / 2); else if (e.key === "-") zoomAt(1 / 1.3, innerWidth / 2, innerHeight / 2); else if (e.key === "0") fit(); });
  addEventListener("hashchange", () => show(location.hash.slice(1)));
  words(); show(location.hash.slice(1));
})();
