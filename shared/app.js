/* Shared state and controls for the concept mockups:
   locations, the date odometer, time travel, and ambient / interactive modes.

   URL parameters (useful for screenshots):
     date=2026-06-21   time=06:30   mode=interactive|ambient   locs=london,tokyo,sydney */
(function () {
  const S = window.Sun;
  const COLORS = ["#ffc66d", "#7fe0ff", "#ff8fc7"];
  const MONTHS = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
  ];
  const MON = MONTHS.map((m) => m.slice(0, 3));
  const DOW = [
    "Sunday",
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
  ];
  const byId = Object.fromEntries(window.CITIES.map((c) => [c.id, c]));
  const params = new URLSearchParams(location.search);
  const subs = [];

  /* ---------- state ---------- */
  const state = {
    locs: [],
    date: null, // { y, m, d } in the primary location
    timeMin: null, // null = live clock, otherwise minutes after midnight in the primary location
    interactive: false,
    pinned: false,
    computed: null,
  };

  function loadLocs() {
    const fromUrl = params.get("locs");
    let ids = fromUrl ? fromUrl.split(",") : null;
    if (!ids) {
      try {
        ids = JSON.parse(localStorage.getItem("sun.locs"));
      } catch (e) {
        ids = null;
      }
    }
    state.locs = [...new Set(Array.isArray(ids) ? ids : [])]
      .map((id) => byId[id])
      .filter(Boolean)
      .slice(0, 3);
    // Nothing chosen yet: open where the visitor seems to be. Not saved, so it follows them
    state.guessed = !state.locs.length;
    if (state.guessed) state.locs = [byId[window.HERE.guess()]];
  }
  function saveLocs() {
    state.guessed = false;
    if (params.get("locs")) return;
    try {
      localStorage.setItem("sun.locs", JSON.stringify(state.locs.map((l) => l.id)));
    } catch (e) {
      /* storage unavailable: keep the choice for this session only */
    }
  }

  function today() {
    const p = S.localParts(state.locs[0].tz, Date.now());
    return { y: p.y, m: p.m, d: p.d };
  }
  function isToday() {
    const t = today();
    return t.y === state.date.y && t.m === state.date.m && t.d === state.date.d;
  }

  function shiftDate(days = 0, months = 0, years = 0) {
    let { y, m, d } = state.date;
    if (months || years) {
      const target = new Date(Date.UTC(y + years, m - 1 + months, 1));
      const ty = target.getUTCFullYear(),
        tm = target.getUTCMonth() + 1;
      const dim = new Date(Date.UTC(ty, tm, 0)).getUTCDate();
      y = ty;
      m = tm;
      d = Math.min(d, dim);
    }
    const dt = new Date(Date.UTC(y, m - 1, d + days));
    let ny = dt.getUTCFullYear();
    if (ny < 1900 || ny > 2100) return false;
    state.date = { y: ny, m: dt.getUTCMonth() + 1, d: dt.getUTCDate() };
    return true;
  }

  /* ---------- computation ---------- */
  function compute() {
    const p0 = state.locs[0];
    const live = S.localParts(p0.tz, Date.now());
    const minutes = state.timeMin ?? live.hh * 60 + live.mm + live.ss / 60;
    const { y, m, d } = state.date;
    // Live is this very moment; any other time is read off that day's clock, which is not simply
    // minutes since midnight on the days the clocks change.
    const isLive = state.timeMin == null && y === live.y && m === live.m && d === live.d;
    const instant = isLive ? Date.now() : S.dayClock(p0.tz, y, m, d).at(minutes);
    const locs = state.locs.map((loc, i) => {
      const lp = S.localParts(loc.tz, instant);
      const today = S.day(loc, lp.y, lp.m, lp.d);
      const prevDate = new Date(Date.UTC(lp.y, lp.m - 1, lp.d - 1));
      const prev = S.day(
        loc,
        prevDate.getUTCFullYear(),
        prevDate.getUTCMonth() + 1,
        prevDate.getUTCDate(),
      );
      const pos = S.position(instant, loc.lat, loc.lon);
      const rising = S.altitude(instant + 60000, loc.lat, loc.lon) > pos.alt;
      return {
        loc,
        color: COLORS[i],
        local: lp,
        day: today,
        prev,
        delta: today.daylightExact - prev.daylightExact,
        alt: pos.alt,
        az: pos.az,
        rising,
        minutes: lp.hh * 60 + lp.mm + lp.ss / 60,
        season: Sky.seasonFromDaylight(today.daylight),
        phase: Sky.phase(pos.alt, rising),
      };
    });
    state.computed = {
      instant,
      minutes: locs[0].minutes, // what the clock really reads, also when the time asked for is skipped
      live: state.timeMin == null,
      today: isToday(),
      date: state.date,
      locs,
      moon: S.moon(instant),
      subsolar: S.subsolar(instant),
    };
    return state.computed;
  }

  let queued = false;
  function update() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(() => {
      queued = false;
      const c = compute();
      subs.forEach((fn) => fn(c, state));
      refreshControls(c);
    });
  }

  /* ---------- mode ---------- */
  let idleTimer = null;
  function setInteractive(on, pin) {
    const leaving = state.interactive && !on;
    if (pin !== undefined) state.pinned = pin;
    state.interactive = on;
    document.body.classList.toggle("is-interactive", on);
    document.body.classList.toggle("is-ambient", !on);
    clearTimeout(idleTimer);
    if (leaving) {
      closePicker();
      // Pages whose resting view always shows the live time go back to now, by any route
      if (App.restToNow) backToNow();
    }
    if (on && !state.pinned) idleTimer = setTimeout(() => setInteractive(false), 20000);
  }
  function poke() {
    if (!state.interactive) setInteractive(true);
    else if (!state.pinned) setInteractive(true);
  }

  /* ---------- date odometer ---------- */
  const drums = [];
  function mountDrums(el, opts = {}) {
    el.classList.add("odo");
    el.innerHTML = "";
    const defs = [
      { key: "d", label: "Day", width: opts.dayWidth || "2.2ch" },
      { key: "m", label: "Month", width: opts.monthWidth || "3.6ch" },
      { key: "y", label: "Year", width: opts.yearWidth || "4.4ch" },
      { key: "t", label: "Time", width: opts.timeWidth || "4.6ch" },
    ];
    const row = document.createElement("div");
    row.className = "odo-row";
    el.appendChild(row);
    for (const def of defs) {
      const wrap = document.createElement("div");
      wrap.className = "odo-drum odo-" + def.key;
      wrap.innerHTML = `<div class="odo-label">${def.label}</div><div class="odo-window" style="width:${def.width}"><div class="odo-track"></div></div>`;
      row.appendChild(wrap);
      const track = wrap.querySelector(".odo-track");
      const items = [];
      for (let k = -3; k <= 3; k++) {
        const it = document.createElement("div");
        it.className = "odo-item";
        track.appendChild(it);
        items.push({ k, el: it });
      }
      const drum = { def, wrap, items, anim: 0, accum: 0 };
      drums.push(drum);
      wrap.addEventListener(
        "wheel",
        (e) => {
          e.preventDefault();
          e.stopPropagation();
          poke();
          // The time drum moves the clock smoothly; date drums step one unit at a time.
          const raw = e.deltaMode === 1 ? e.deltaY * 33 : e.deltaY;
          gateScroll(raw, (px) =>
            def.key === "t" ? travel(scrollMinutes(px)) : wheelStep(drum, px),
          );
        },
        { passive: false },
      );
    }
    const foot = document.createElement("div");
    foot.className = "odo-foot";
    el.appendChild(foot);
    const sub = document.createElement("div");
    sub.className = "odo-sub";
    foot.appendChild(sub);
    if (opts.todayButton !== false) {
      const btn = document.createElement("button");
      btn.className = "chip odo-today";
      btn.textContent = "Now";
      btn.title = "Back to now, live";
      btn.onclick = backToNow;
      foot.appendChild(btn);
    }
    renderDrums();
  }

  function backToNow() {
    pending = 0; // drop any scroll still easing in
    App.followPlace(); // the globe turns back to the main place too
    state.date = today();
    state.timeMin = null;
    update();
  }

  function drumValue(key, k) {
    const { y, m, d } = state.date;
    if (key === "d") return new Date(Date.UTC(y, m - 1, d + k)).getUTCDate();
    if (key === "m") return MON[(((m - 1 + k) % 12) + 12) % 12];
    if (key === "t") {
      const base = state.computed ? state.computed.minutes : (state.timeMin ?? 0);
      const t = (((Math.floor(base) + k * 60) % 1440) + 1440) % 1440;
      return String(Math.floor(t / 60)).padStart(2, "0") + ":" + String(t % 60).padStart(2, "0");
    }
    return y + k;
  }

  function renderDrums() {
    if (!state.date) return;
    for (const drum of drums) {
      for (const it of drum.items) {
        const pos = it.k + drum.anim;
        const ang = pos * 34;
        const visible = Math.abs(pos) < 2.6;
        it.el.textContent = visible ? drumValue(drum.def.key, it.k) : "";
        it.el.style.transform = `translateY(-50%) rotateX(${-ang}deg) translateZ(var(--odo-r))`;
        it.el.style.opacity = Math.max(
          0,
          Math.cos(Math.min(Math.PI / 2, (Math.abs(ang) * Math.PI) / 180)) **
            3,
        ).toFixed(3);
        it.el.classList.toggle("is-current", Math.abs(pos) < 0.5);
      }
    }
    document.querySelectorAll(".odo-sub").forEach((s) => {
      const { y, m, d } = state.date;
      const dow = new Date(Date.UTC(y, m - 1, d)).getUTCDay();
      s.textContent = DOW[dow];
    });
    document
      .querySelectorAll(".odo-today")
      .forEach((b) => b.classList.toggle("is-today", isToday() && state.timeMin == null));
  }

  let animRaf = null;
  function animateDrums() {
    cancelAnimationFrame(animRaf);
    const step = () => {
      let moving = false;
      for (const drum of drums) {
        drum.anim *= 0.78;
        if (Math.abs(drum.anim) < 0.004) drum.anim = 0;
        else moving = true;
      }
      renderDrums();
      if (moving) animRaf = requestAnimationFrame(step);
    };
    animRaf = requestAnimationFrame(step);
  }

  function stepDrum(key, dir) {
    learnt();
    const before = { ...state.date };
    const ok =
      key === "d"
        ? shiftDate(dir)
        : key === "m"
          ? shiftDate(0, dir)
          : shiftDate(0, 0, dir);
    if (!ok) return;
    const after = state.date;
    const changed = {
      d: before.d !== after.d,
      m: before.m !== after.m,
      y: before.y !== after.y,
    };
    // Odometer carry: a drum rolls whenever its value changes.
    for (const drum of drums) if (changed[drum.def.key]) drum.anim += dir;
    animateDrums();
    update();
  }

  function wheelStep(drum, deltaY) {
    drum.accum += deltaY;
    const unit = 24;
    while (Math.abs(drum.accum) >= unit) {
      const dir = Math.sign(drum.accum);
      drum.accum -= dir * unit;
      stepDrum(drum.def.key, dir);
    }
  }

  /* ---------- locations ---------- */
  /** Changes the places. A page showing the live time keeps to it: the new main place may
      already be on another day. */
  function changePlaces(edit) {
    const live = state.timeMin == null && isToday();
    edit();
    if (live) state.date = today();
    App.followPlace();
    saveLocs();
    update();
  }
  const locEls = [];
  function mountLocations(el, opts = {}) {
    el.classList.add("locs");
    locEls.push({ el, opts });
    renderLocations();
  }
  function renderLocations() {
    const c = state.computed;
    const time = (loc) => (c ? S.hm(loc.tz, c.instant) : "");
    const ids = state.locs.map((l) => l.id).join();
    for (const loc of locEls) {
      const { el, opts } = loc;
      // The same places: only their times change, so a press or the keyboard's place is not lost
      if (loc.ids === ids) {
        el.querySelectorAll(".loc-time").forEach((t, i) => (t.textContent = time(state.locs[i])));
        continue;
      }
      loc.ids = ids;
      const focused = el.contains(document.activeElement);
      el.innerHTML = "";
      state.locs.forEach((loc, i) => {
        const chip = document.createElement("div");
        chip.className = "loc-chip" + (i === 0 ? " is-primary" : "");
        const t = time(loc);
        chip.innerHTML =
          `<span class="loc-dot" style="background:${COLORS[i]}"></span>` +
          `<span class="loc-name">${loc.name}</span>` +
          (opts.showTime !== false
            ? `<span class="loc-time">${t}</span>`
            : "") +
          (state.locs.length > 1
            ? `<button class="loc-x" title="Remove" aria-label="Remove ${loc.name}">×</button>`
            : "");
        chip.onclick = (e) => {
          if (e.target.classList.contains("loc-x")) changePlaces(() => state.locs.splice(i, 1));
          else if (i > 0) changePlaces(() => state.locs.unshift(...state.locs.splice(i, 1)));
        };
        if (i > 0) {
          chip.tabIndex = 0;
          chip.setAttribute("role", "button");
          chip.setAttribute("aria-label", `Make ${loc.name} the main place`);
          chip.onkeydown = (e) => {
            if (e.target !== chip || (e.key !== "Enter" && e.key !== " ")) return;
            e.preventDefault();
            chip.click();
          };
        }
        el.appendChild(chip);
      });
      if (state.locs.length < 3) {
        const add = document.createElement("button");
        add.className = "loc-add";
        add.textContent = "+ Add place";
        add.onclick = (e) => {
          e.stopPropagation();
          openPicker(add);
        };
        el.appendChild(add);
      }
      if (focused) el.querySelector("[tabindex], button")?.focus();
    }
  }

  // A page may draw itself larger than the window and scale the result down to fit
  // (App.scale below 1). Elements and the pointer are then measured on screen, so these
  // give the page's own coordinates. At scale 1 they change nothing.
  function box(el) {
    const r = el.getBoundingClientRect();
    const k = window.App.scale;
    if (k === 1) return r;
    return {
      left: r.left / k, top: r.top / k, right: r.right / k, bottom: r.bottom / k,
      x: r.left / k, y: r.top / k, width: r.width / k, height: r.height / k,
    };
  }
  const pageW = () => innerWidth / window.App.scale;
  const pageH = () => innerHeight / window.App.scale;

  function openPicker(anchor) {
    closePicker();
    const pop = document.createElement("div");
    pop.className = "picker glass";
    pop.innerHTML =
      '<input class="picker-input" placeholder="Search cities" aria-label="Search cities" autocomplete="off" role="combobox" aria-expanded="true" aria-controls="picker-list"><div class="picker-list" id="picker-list" role="listbox" aria-label="Cities"></div>';
    document.body.appendChild(pop);
    const r = box(anchor);
    const below = r.bottom + 330 < pageH();
    pop.style.left = Math.min(r.left, pageW() - 300) + "px";
    // Above: clear the whole panel the button sits in, so no value shows half-covered.
    const host = anchor.closest(".glass") || anchor;
    const top = Math.min(r.top, box(host).top);
    if (below) pop.style.top = r.bottom + 8 + "px";
    else pop.style.bottom = pageH() - top + 8 + "px";
    const input = pop.querySelector("input");
    const list = pop.querySelector(".picker-list");
    // The row the arrow keys are on, which Enter picks. Typing puts it on the first match
    let row = -1;
    const mark = (n) => {
      const rows = [...list.querySelectorAll(".picker-item")];
      row = rows.length ? Math.max(-1, Math.min(rows.length - 1, n)) : -1;
      rows.forEach((el, i) => {
        el.id = "picker-" + i;
        el.setAttribute("role", "option");
        el.setAttribute("aria-selected", i === row);
        el.classList.toggle("is-active", i === row);
      });
      if (row < 0) return input.removeAttribute("aria-activedescendant");
      input.setAttribute("aria-activedescendant", "picker-" + row);
      rows[row].scrollIntoView({ block: "nearest" });
    };
    const draw = () => {
      const fold = (t) => t.normalize("NFD").replace(/\p{Diacritic}/gu, "").replace(/ø/g, "o").replace(/æ/g, "ae").toLowerCase();
      const q = fold(input.value.trim());
      const taken = new Set(state.locs.map((l) => l.id));
      const hits = window.CITIES.filter(
        (c) =>
          !taken.has(c.id) &&
          (fold(c.name).includes(q) || fold(c.country).includes(q)),
      ).slice(0, 40);
      list.innerHTML =
        (q || !window.HERE.canAsk
          ? ""
          : '<div class="picker-item picker-here"><span>Use my location</span><span class="picker-country">Nearest city</span></div>') +
        (hits
          .map(
            (c) =>
              `<div class="picker-item" data-id="${c.id}"><span>${c.name}</span><span class="picker-country">${c.country}</span></div>`,
          )
          .join("") || '<div class="picker-empty">No match</div>');
      mark(q ? 0 : -1);
    };
    list.onclick = (e) => {
      const it = e.target.closest(".picker-item");
      if (!it) return;
      if (it.classList.contains("picker-here")) {
        const say = (t) => (it.innerHTML = `<span>${t}</span>`);
        say("Finding your location…");
        window.HERE.locate().then((c) => {
          if (state.locs[0].id === c.id) return say(`${c.name} is your nearest city`);
          closePicker();
          changePlaces(() => (state.locs = window.HERE.put(state.locs, c, state.guessed)));
        }, (err) => say(err.message));
        return;
      }
      closePicker();
      changePlaces(() => state.locs.push(byId[it.dataset.id]));
    };
    input.onkeydown = (e) => {
      if (e.key === "ArrowDown") mark(row + 1);
      else if (e.key === "ArrowUp") mark(row - 1);
      else if (e.key === "Enter" && !e.isComposing) list.children[row]?.click();
      else return;
      e.preventDefault();
      poke();
    };
    input.oninput = () => {
      draw();
      poke(); // typing counts as input, so the idle timer starts again
    };
    pop.onclick = (e) => e.stopPropagation();
    draw();
    setTimeout(() => input.focus(), 0);
  }
  function closePicker() {
    document.querySelectorAll(".picker").forEach((p) => p.remove());
  }

  /* ---------- time travel ---------- */
  const scrubbers = [];
  function mountScrubber(el) {
    el.classList.add("scrub");
    el.innerHTML =
      '<span class="scrub-label">Time</span><input type="range" min="0" max="1439" step="1"><span class="scrub-time"></span><button class="chip scrub-live">Live</button>';
    const input = el.querySelector("input");
    input.oninput = () => {
      state.timeMin = +input.value;
      poke();
      update();
    };
    el.querySelector(".scrub-live").onclick = () => {
      state.timeMin = null;
      update();
    };
    el.addEventListener(
      "wheel",
      (e) => {
        e.preventDefault();
        e.stopPropagation();
        poke();
        const cur = state.timeMin ?? state.computed.minutes;
        state.timeMin = Math.max(
          0,
          Math.min(1439, Math.round(cur + Math.sign(e.deltaY) * 10)),
        );
        update();
      },
      { passive: false },
    );
    scrubbers.push(el);
  }
  /* ---------- moving through time ---------- */
  // Tuned for a Magic Trackpad. Slow scrolling moves about a quarter of a minute per
  // pixel; fast scrolling rises smoothly to about 1.5 minutes per pixel.
  const MPP_SLOW = 0.25,
    MPP_FAST = 1.5,
    V_SLOW = 3, // px per event at or below which scrolling counts as slow
    V_FAST = 40; // px per event at or above which it counts as fast
  let vel = 0;
  function scrollMinutes(px) {
    vel = vel * 0.7 + Math.abs(px) * 0.3;
    const f = Math.min(1, Math.max(0, (vel - V_SLOW) / (V_FAST - V_SLOW)));
    return px * (MPP_SLOW + (MPP_FAST - MPP_SLOW) * f * f * (3 - 2 * f));
  }

  // After the fingers lift, macOS keeps sending scroll events whose size shrinks
  // steadily (momentum). A browser cannot see that phase, so it is recognised by its
  // shape. An event smaller than the one before is held back rather than applied. If
  // the next events grow again, or nothing follows within 160 ms, it was the fingers
  // and the held amount is applied then (about 30 ms late, hidden by the easing).
  // If three events in a row shrink, it is momentum: the held amount and the rest of
  // the run are dropped. Equal sizes, as from a steady finger, are neutral. A change of
  // direction or a pause starts afresh. The native app reads NSEvent.momentumPhase
  // and needs none of this.
  const mom = { last: 0, sign: 0, t: 0, run: 0, held: [], timer: null };
  function release() {
    const h = mom.held;
    mom.held = [];
    for (const [fn, px] of h) fn(px);
  }
  function gateScroll(px, apply) {
    const now = performance.now(),
      a = Math.abs(px),
      sg = Math.sign(px);
    clearTimeout(mom.timer);
    if (now - mom.t > 160 || sg !== mom.sign || a > mom.last) {
      if (mom.run < 3) release();
      mom.held = [];
      mom.run = 0;
    } else if (a < mom.last) mom.run++;
    mom.last = a;
    mom.sign = sg;
    mom.t = now;
    if (mom.run === 0) apply(px);
    else if (mom.run < 3) mom.held.push([apply, px]);
    else mom.held = []; // momentum: drop
    if (mom.held.length)
      mom.timer = setTimeout(() => {
        if (mom.run < 3) release();
      }, 160);
  }

  // Scrolls add to a target; each frame the clock covers 35% of what is left, so it
  // settles in about 120 ms and never passes the target. When input has been quiet
  // for 140 ms the clock eases to the nearest whole minute.
  let pending = 0,
    lastInput = 0,
    easeRaf = null;
  function travel(minutes) {
    learnt();
    pending += minutes;
    lastInput = performance.now();
    if (!easeRaf) easeRaf = requestAnimationFrame(easeStep);
  }
  function easeStep() {
    easeRaf = null;
    if (Math.abs(pending) > 0.01) {
      const mv = pending * 0.35;
      pending -= mv;
      advance(mv);
    } else if (pending !== 0) {
      advance(pending);
      pending = 0;
    }
    if (pending === 0 && performance.now() - lastInput > 140) {
      const t = state.timeMin ?? 0,
        r = Math.round(t) - t;
      if (Math.abs(r) < 1e-6) {
        if (state.timeMin != null) state.timeMin = Math.round(t);
        return;
      }
      pending = r;
    }
    easeRaf = requestAnimationFrame(easeStep);
  }
  /** Move the clock by a number of minutes, rolling the date at midnight. */
  function advance(minutes) {
    let t = (state.timeMin ?? state.computed.minutes) + minutes;
    while (t >= 1440) {
      t -= 1440;
      stepDrum("d", 1);
    }
    while (t < 0) {
      t += 1440;
      stepDrum("d", -1);
    }
    state.timeMin = t;
    update();
  }

  function setTime(minutes) {
    learnt();
    pending = 0; // drop any scroll still easing in
    state.timeMin =
      minutes == null ? null : Math.max(0, Math.min(1439, minutes));
    update();
  }

  /* ---------- showing that the date and time can be scrolled ---------- */
  // As the page opens each drum rolls and comes back in turn, ending with the time, and a few
  // words show in the middle of the screen (is-telling) for the first seconds. Any scroll, click or key ends it. Shown on three openings at most, and not
  // again once the visitor has moved the date or time.
  const HINT = "sun.hint";
  let demo = null;
  function hinted(n) {
    try {
      return n == null ? +localStorage.getItem(HINT) || 0 : localStorage.setItem(HINT, n);
    } catch (e) {
      return 0;
    }
  }
  function learnt() {
    if (hinted() < 3) hinted(3);
  }
  // Which drum rolls when (ms), and how far
  const ROLLS = [
    { key: "d", from: 500, to: 1500, by: 1 },
    { key: "m", from: 1600, to: 3100, by: 3 }, // three months, so the sun's path visibly moves
    { key: "y", from: 3200, to: 4200, by: 1 },
    { key: "t", from: 4300, to: 7300, by: 240 },
  ];
  function endDemo() {
    if (!demo) return;
    state.date = demo.live ? today() : demo.date;
    state.timeMin = demo.timeMin;
    demo = null;
    document.body.classList.remove("is-showing", "is-telling");
    for (const drum of drums) drum.wrap.classList.remove("is-shown");
    compute(); // a scroll that has just begun starts from this moment
    update();
  }
  function startDemo() {
    if (demo || state.interactive || hinted() >= 3) return;
    hinted(hinted() + 1);
    const me = (demo = {
      date: { ...state.date },
      timeMin: state.timeMin,
      live: state.timeMin == null && isToday(),
    });
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const start = state.computed.minutes;
    const way = start < 720 ? 1 : -1; // towards midday: more to see
    document.body.classList.add("is-showing", "is-telling");
    let t = 0,
      last = performance.now(),
      shown = 0;
    const step = (now) => {
      if (demo !== me) return;
      t += Math.min(50, Math.max(0, now - last));
      last = now;
      if (t >= 7800) return endDemo();
      requestAnimationFrame(step);
      if (t >= 5500) document.body.classList.remove("is-telling");
      if (calm) return;
      const roll = ROLLS.find((r) => t >= r.from && t < r.to);
      for (const drum of drums)
        drum.wrap.classList.toggle("is-shown", !!roll && drum.def.key === roll.key);
      // Out and back within the roll's time, resting a moment at the far end
      const f = roll ? Math.sin((Math.PI * (t - roll.from)) / (roll.to - roll.from)) : 0;
      if (roll && roll.key === "t") {
        state.timeMin = start + way * roll.by * f * f;
        update();
        return;
      }
      if (state.timeMin !== me.timeMin) {
        state.timeMin = me.timeMin;
        update();
      }
      const k = roll ? Math.min(roll.by, Math.floor(f * (roll.by + 0.5))) : 0;
      const id = k ? roll.key + k : "";
      if (id === (shown || "")) return;
      const was = state.date;
      state.date = me.date;
      if (k) shiftDate(...{ d: [k], m: [0, k], y: [0, 0, k] }[roll.key]);
      const dir = k && (!shown || k > +shown.slice(1)) ? 1 : -1;
      for (const drum of drums)
        if (was[drum.def.key] !== undefined && was[drum.def.key] !== state.date[drum.def.key])
          drum.anim += dir;
      shown = id;
      animateDrums();
      update();
    };
    requestAnimationFrame(step);
  }

  function refreshControls(c) {
    renderDrums();
    renderLocations();
    for (const el of scrubbers) {
      const input = el.querySelector("input");
      if (document.activeElement !== input) input.value = Math.round(c.minutes);
      el.querySelector(".scrub-time").textContent = S.hm(
        state.locs[0].tz,
        c.instant,
      );
      el.classList.toggle("is-live", c.live);
    }
  }

  /* ---------- init ---------- */
  function init() {
    loadLocs();
    state.date = S.linkDate(params.get("date")) || today();
    state.timeMin = S.linkTime(params.get("time"));
    const mode = params.get("mode");
    setInteractive(mode === "interactive", mode === "interactive");

    // First in line for every input, so the page is back at its own time before the input acts
    const early = setTimeout(startDemo, 1200);
    for (const type of ["wheel", "pointerdown", "keydown"])
      window.addEventListener(
        type,
        () => {
          clearTimeout(early);
          endDemo();
        },
        { capture: true, passive: true },
      );

    // Scrolling anywhere moves through time; over a drum it jumps by that drum's unit.
    window.addEventListener(
      "wheel",
      (e) => {
        if (e.target.closest(".picker")) return;
        e.preventDefault();
        poke();
        const raw = e.deltaMode === 1 ? e.deltaY * 33 : e.deltaY;
        gateScroll(raw, (px) => travel(scrollMinutes(px)));
      },
      { passive: false },
    );
    window.addEventListener("mousemove", () => {
      if (state.interactive && !state.pinned) setInteractive(true);
    });
    document.addEventListener("click", closePicker);
    // A button pressed with the mouse gives the keyboard back, so that Space pins as usual
    window.addEventListener("click", (e) => e.detail && e.target.closest("button")?.blur());
    window.addEventListener("keydown", (e) => {
      // Shortcuts of the browser's own, such as Cmd+Right. Some keyboards need Alt to type [ and ]
      const typed = e.altKey && (e.key === "[" || e.key === "]");
      if (e.metaKey || ((e.ctrlKey || e.altKey) && !typed)) return;
      // Space presses the button the keyboard is on
      if (e.key === " " && e.target.tagName === "BUTTON") return;
      // In the picker's search field only Esc is ours; every other key types
      if (e.target.tagName === "INPUT" && e.target.type !== "range" && e.key !== "Escape") return;
      // Keys that change the date or time also bring up the controls and reset the idle timer.
      if (["ArrowRight", "ArrowLeft", "ArrowUp", "ArrowDown", "[", "]", "t", "T"].includes(e.key)) poke();
      if (e.key === " ") {
        if (e.defaultPrevented) return;
        e.preventDefault();
        setInteractive(!state.pinned, !state.pinned);
      } else if (e.key === "ArrowRight") stepDrum("d", 1);
      else if (e.key === "ArrowLeft") stepDrum("d", -1);
      else if (e.key === "ArrowUp") stepDrum("m", -1);
      else if (e.key === "ArrowDown") stepDrum("m", 1);
      else if (e.key === "t" || e.key === "T") backToNow();
      else if (e.key === "[") travel(-15);
      else if (e.key === "]") travel(15);
      else if (e.key === "Escape") {
        closePicker();
        setInteractive(false, false);
      }
    });
    S.eachMinute(today, (was) => {
      if (state.timeMin != null) return;
      // At midnight a page showing today rolls over to the new day
      if (JSON.stringify(state.date) === was) state.date = today();
      update();
    });
    update();
  }

  /** Screen rectangles of visible elements, padded, so stars can avoid text. */
  function textRects(selector, pad = 14) {
    return [...document.querySelectorAll(selector)]
      .filter((el) => getComputedStyle(el).opacity !== "0" && el.getClientRects().length > 0)
      .map((el) => box(el))
      .map((r) => ({ l: r.left - pad, t: r.top - pad, r: r.right + pad, b: r.bottom + pad }));
  }
  function inRects(rects, x, y) {
    return rects.some((q) => x > q.l && x < q.r && y > q.t && y < q.b);
  }

  window.App = {
    scale: 1,
    followPlace() {}, // the page turns its globe back to the main place here
    box,
    textRects,
    inRects,
    state,
    COLORS,
    MONTHS,
    MON,
    DOW,
    init,
    update,
    compute,
    subscribe: (fn) => subs.push(fn),
    mountDrums,
    mountLocations,
    mountScrubber,
    setTime,
    setInteractive,
    poke,
    backToNow,
  };
})();
