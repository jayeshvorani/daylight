/* Brings a page that has been left open up to date. It looks for a newer version when the visitor
   comes back to it, and once an hour while it is on show, and reloads only when nobody is using it.
   The version is the number after ?v= on this file's own address in index.html and phone.html. */
window.Update = (() => {
  const VERSION = /update\.js\?v=(\d+)/;
  const MIN = 60000, KEY = "daylight.update";
  const mine = +(document.currentScript.src.match(VERSION) || [])[1];
  let looked = Date.now(), failed = false, used = 0, newest = mine, asking = false;

  /* resting() says whether the page may reload now; places() gives the ids it is showing. */
  function watch(resting, places) {
    if (!mine || !location.protocol.startsWith("http")) return;
    for (const type of ["pointerdown", "wheel", "touchmove", "keydown"])
      addEventListener(type, () => (used = Date.now()), { capture: true, passive: true });

    async function look() {
      if (asking) return;
      asking = true;
      looked = Date.now();
      try {
        // no-cache: ask the site whether the page has changed, rather than trust the saved copy
        const page = await fetch(location.pathname, { cache: "no-cache" });
        const found = page.ok && (await page.text()).match(VERSION);
        if (found) newest = +found[1];
        failed = !found;
      } catch {
        failed = true; // no connection, perhaps just awake: ask again in a minute
      }
      asking = false;
      reloadIfIdle();
    }

    function reloadIfIdle() {
      if (newest <= mine || document.hidden || document.fullscreenElement) return;
      if (Date.now() - used < MIN / 2 || !resting()) return;
      try {
        // If a reload brought the old page again, wait an hour before the next try. Without
        // storage there is no telling, and the chosen places would be lost, so leave the page be
        const tried = JSON.parse(sessionStorage.getItem(KEY));
        if (tried?.v === newest && Date.now() - tried.at < 60 * MIN) return;
        sessionStorage.setItem(KEY, JSON.stringify({ v: newest, at: Date.now() }));
      } catch {
        return;
      }
      // A link can name places, a date and a time. Keep the places as they are now. The page is
      // resting at the present moment, so let go of the link's date and time
      const url = new URL(location.href);
      if (url.searchParams.get("locs")) url.searchParams.set("locs", places().join(","));
      url.searchParams.delete("date");
      url.searchParams.delete("time");
      history.replaceState(null, "", url.href.replaceAll("%2C", ","));
      location.reload();
    }

    const tick = (wait) => {
      if (document.hidden) return;
      if (Date.now() - looked >= (failed ? MIN : wait)) look();
      else reloadIfIdle();
    };
    setInterval(() => tick(60 * MIN), MIN);
    const back = () => tick(10 * MIN);
    document.addEventListener("visibilitychange", back);
    addEventListener("pageshow", back);
    addEventListener("focus", back);
  }
  return { watch };
})();
