// A demo site's front page: language, theme, share, the scene's pause, and each group's sheet (its address is #group, so Back closes it).
(() => {
  const d = document, root = d.documentElement, $ = (q) => d.querySelectorAll(q);
  const store = (k, v) => { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch { /* blocked */ } };
  $("a[data-lang]").forEach((a) => a.addEventListener("click", () => { store("hb-lang", a.dataset.lang); a.hash = location.hash; }));
  const themes = $("[data-theme-choice]");
  const paint = (c) => { c === "auto" ? root.removeAttribute("data-theme") : root.setAttribute("data-theme", c); themes.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.themeChoice === c))); };
  paint(root.getAttribute("data-theme") || "auto");
  themes.forEach((b) => b.addEventListener("click", () => { const c = b.dataset.themeChoice; store("hb-theme", c === "auto" ? null : c); paint(c); }));

  d.getElementById("share").addEventListener("click", async () => {
    const url = location.origin + location.pathname, toast = d.getElementById("toast");
    try { if (navigator.share) { await navigator.share({ title: d.title, url }); return; } } catch (e) { if (e && e.name === "AbortError") return; }
    try { await navigator.clipboard.writeText(url); toast.hidden = false; setTimeout(() => { toast.hidden = true; }, 2200); } catch { /* the address bar still has it */ }
  });

  // The scene rests when the visitor says so or when it is out of sight. On Miss Aquarius's sites it waits for the visitor (.waits).
  const hero = d.querySelector(".hero"), hold = d.querySelector(".hold");
  let held = hero.classList.contains("waits"), away = false;
  const show = () => { hero.classList.toggle("still", held || away); hold.textContent = held ? hold.dataset.play : hold.dataset.pause; };
  hold.addEventListener("click", () => { held = !held; show(); }); show();
  if ("IntersectionObserver" in window) new IntersectionObserver(([e]) => { away = !e.isIntersecting; show(); }).observe(hero);

  let mine = false; // did this page push the sheet's address? then closing goes Back; a shared link to a sheet only clears it
  const here = () => location.hash.length > 1 && d.getElementById(location.hash.slice(1)); // a sheet, or a part inside one
  const sync = () => {
    const at = here(), dlg = at && at.closest("dialog"), now = d.querySelector("dialog[open]");
    if (now && now !== dlg) now.close();
    if (dlg && !dlg.open) { dlg.showModal(); dlg.scrollTop = 0; }
    if (dlg && at !== dlg) at.scrollIntoView();
  };
  $(".card").forEach((a) => a.addEventListener("click", () => { mine = true; }));
  $("dialog").forEach((x) => {
    x.addEventListener("click", (e) => { if (e.target === x || e.target.closest("[data-close]")) x.close(); });
    x.addEventListener("close", () => { const at = here(); if (!at || at.closest("dialog") !== x) return; if (mine) { mine = false; history.back(); } else history.replaceState(null, "", location.pathname + location.search); });
  });
  addEventListener("hashchange", sync); sync();
})();
