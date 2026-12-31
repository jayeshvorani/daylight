/* The year at a place, the light bands and the words of the figures, for both pages. */
(() => {
  const S = window.Sun;

  /* ---------- the year: daylight per day, solstices, equinoxes, polar spans ---------- */
  const yearCache = new Map();
  function yearInfo(loc, year) {
    const key = loc.id + "|" + year;
    if (yearCache.has(key)) return yearCache.get(key);
    const yd = S.yearDaylight(loc, year);
    const n = yd.length;
    // Sun's declination at noon UTC each day finds the solstices and equinoxes.
    const dec = [];
    for (let i = -1; i <= n; i++)
      dec.push(S.subsolar(Date.UTC(year, 0, 1 + i, 12)).lat);
    const at = (i) => dec[i + 1];
    const noonOf = (i) => Date.UTC(year, 0, 1 + i, 12);
    const events = [];
    let iMax = 0,
      iMin = 0;
    for (let i = 0; i < n; i++) {
      if (at(i) > at(iMax)) iMax = i;
      if (at(i) < at(iMin)) iMin = i;
    }
    for (const [i, kind] of [
      [iMax, "june"],
      [iMin, "december"],
    ]) {
      // Parabola through three noon samples gives the moment of the extreme.
      const a = at(i - 1),
        b = at(i),
        c = at(i + 1);
      const off = (a - c) / (2 * (a - 2 * b + c)) || 0;
      events.push({ kind, t: noonOf(i) + off * S.DAY });
    }
    for (let i = 0; i < n; i++) {
      const a = at(i - 1),
        b = at(i);
      if (a < 0 !== b < 0)
        events.push({
          kind: a < 0 ? "march" : "september",
          t: noonOf(i - 1) + (a / (a - b)) * S.DAY,
        });
    }
    events.sort((p, q) => p.t - q.t);
    const info = {
      yd,
      n,
      events,
      maxDl: Math.max(...yd.map((d) => d.daylight)),
      minDl: Math.min(...yd.map((d) => d.daylight)),
      midnightSun: dayRuns(yd, (d) => d.daylight >= S.DAY - 60000),
      polarNight: dayRuns(yd, (d) => d.daylight <= 60000),
    };
    // Each place and year is some 60 KB. Three are in use at a time: the oldest make way
    if (yearCache.size > 30) yearCache.delete(yearCache.keys().next().value);
    yearCache.set(key, info);
    return info;
  }
  /** Runs of days that match, as [first, last] indexes, joined round the year end. */
  function dayRuns(yd, pred) {
    const n = yd.length;
    const out = [];
    let s = null;
    for (let i = 0; i < n; i++) {
      if (pred(yd[i])) {
        if (s === null) s = i;
      } else if (s !== null) {
        out.push([s, i - 1]);
        s = null;
      }
    }
    if (s !== null) out.push([s, n - 1]);
    if (out.length > 1 && out[0][0] === 0 && out[out.length - 1][1] === n - 1) {
      const last = out.pop();
      out[0] = [last[0], out[0][1] + n];
    }
    return out;
  }
  /** The year ring's days: the year centred on the selected date, not its calendar year.
      Index i is still days from 1 January of the selected year, so the ring turns as
      before, but a day more than half a year from the selected date is taken from the
      year before or after: on 14 March 2027 the December side of the ring is December
      2026. Each solstice and equinox is the one nearest the selected date, so its label
      gives the date it really falls on there. */
  const ringCache = new Map();
  function ringInfo(loc, date) {
    const key = `${loc.id}|${date.y}-${date.m}-${date.d}`;
    if (ringCache.has(key)) return ringCache.get(key);
    const y = date.y,
      jan1 = Date.UTC(y, 0, 1);
    const own = yearInfo(loc, y);
    const n = own.n;
    const doy = Math.round((Date.UTC(y, date.m - 1, date.d) - jan1) / S.DAY);
    const fromYear = (yy, m, d) => {
      const yi = yearInfo(loc, yy);
      const k = Math.round((Date.UTC(yy, m - 1, d) - Date.UTC(yy, 0, 1)) / S.DAY);
      return yi.yd[Math.max(0, Math.min(yi.n - 1, k))];
    };
    const yd = own.yd.map((day, i) =>
      i - doy > n / 2 ? fromYear(y - 1, day.m, day.d) : doy - i > n / 2 ? fromYear(y + 1, day.m, day.d) : day,
    );
    const sel = Date.UTC(y, date.m - 1, date.d);
    const nearest = {};
    for (const yy of [y - 1, y, y + 1])
      for (const e of yearInfo(loc, yy).events) {
        const lp = S.localParts(loc.tz, e.t);
        const day = Date.UTC(lp.y, lp.m - 1, lp.d);
        const away = Math.abs(day - sel);
        if (!nearest[e.kind] || away < nearest[e.kind].away)
          nearest[e.kind] = { ...e, away, i: Math.round((day - jan1) / S.DAY) };
      }
    const info = {
      yd,
      n,
      events: Object.values(nearest).sort((a, b) => a.t - b.t),
      maxDl: Math.max(...yd.map((d) => d.daylight)),
      minDl: Math.min(...yd.map((d) => d.daylight)),
      midnightSun: dayRuns(yd, (d) => d.daylight >= S.DAY - 60000),
      polarNight: dayRuns(yd, (d) => d.daylight <= 60000),
    };
    if (ringCache.size > 60) ringCache.clear();
    ringCache.set(key, info);
    return info;
  }
  // Near the equator the seasons are named by month, short as the dates are, so the
  // same names fit every cell at 1280 px.
  function eventName(kind, lat) {
    if (Math.abs(lat) < 10)
      return {
        june: "Jun solstice",
        december: "Dec solstice",
        march: "Mar equinox",
        september: "Sep equinox",
      }[kind];
    const north = lat >= 0;
    return {
      june: north ? "Summer solstice" : "Winter solstice",
      december: north ? "Winter solstice" : "Summer solstice",
      march: north ? "Spring equinox" : "Autumn equinox",
      september: north ? "Autumn equinox" : "Spring equinox",
    }[kind];
  }
  /** The next solstice or equinox on or after the selected date, in local days. */
  function nextEvent(c) {
    const p = c.locs[0];
    const sel = Date.UTC(c.date.y, c.date.m - 1, c.date.d);
    for (const y of [c.date.y, c.date.y + 1]) {
      for (const e of yearInfo(p.loc, y).events) {
        const lp = S.localParts(p.loc.tz, e.t);
        const day = Date.UTC(lp.y, lp.m - 1, lp.d);
        if (day >= sel)
          return { ...e, lp, days: Math.round((day - sel) / S.DAY) };
      }
    }
    return null;
  }

  /* ---------- light bands ---------- */
  const BANDS = [
    [6, "#f7e7bf", "Daylight"],
    [-4, "#f2a764", "Golden hour"],
    [-6, "#5468c4", "Blue hour"],
    [-12, "#2c3a7c", "Nautical twilight"],
    [-18, "#1a2352", "Astronomical twilight"],
    [-91, "#0c1230", "Night"],
  ];
  const BAND = (alt) => BANDS.find(([a]) => alt >= a)[1];
  /** The phase name, in the same terms as the timeline legend. */
  const phaseOf = (alt) => BANDS.find(([a]) => alt >= a)[2];

  /* ---------- words and figures ---------- */
  const moonSvg = (f) => {
    const k = Math.cos(2 * Math.PI * f),
      rx = Math.abs(k) * 9,
      waxing = f < 0.5;
    const outer = waxing ? 1 : 0,
      inner = k > 0 ? (waxing ? 0 : 1) : waxing ? 1 : 0;
    return `<svg class="moonglyph" viewBox="0 0 20 20"><circle cx="10" cy="10" r="9" fill="rgba(255,255,255,0.14)"/><path d="M10 1 A9 9 0 0 ${outer} 10 19 A${rx} 9 0 0 ${inner} 10 1Z" fill="#f3eedf"/></svg>`;
  };
  const riseText = (d, tz, which) => {
    const t = which === "rise" ? d.sunrise : d.sunset;
    return t ? S.at(tz, t) : "None";
  };
  // Why there is no sunrise or sunset, shown under "None" so values stay one size.
  // In a far northern or southern summer one of the two can slip past midnight.
  const polarWhy = (d) =>
    d.polar === "day" ? "Sun up all day"
      : d.polar === "night" ? "Polar night"
        : !d.sunset ? "Sun still up at midnight"
          : !d.sunrise ? "Sun already up at midnight" : "";
  // Why a light band never happens today, from how high and low the sun gets.
  const bandWhy = (d, lo, hi) =>
    d.midnightAlt >= hi
      ? d.polar === "day" ? "Sun up all day" : "Sun not low enough"
      : d.noonAlt <= lo
        ? d.polar === "night" ? "Polar night" : "Sun not high enough"
        : "";
  // In a time-range cell "None" is set at the range size, like the ranges beside it.
  const noneHtml = (sub) => `<div class="pair">None</div>${sub ? `<div class="sub">${sub}</div>` : ""}`;
  const pairHtml = (b, sub) =>
    !b.single && !b.morning && !b.evening
      ? noneHtml(sub)
      : b.single
      ? `<div class="pair">${b.single}</div><div class="sub">One period around ${b.night ? "midnight" : "midday"}</div>`
      : `<div class="pair"><span>Morning</span>${b.morning || "None"}</div><div class="pair"><span>Evening</span>${b.evening || "None"}</div>`;
  const gap = (ms) => {
    const m = Math.round(ms / 60000);
    return m < 60 ? `${m}m` : `${Math.floor(m / 60)}h ${String(m % 60).padStart(2, "0")}m`;
  };
  const dayLen = (d) => S.duration(d.daylight);
  // Today's day length at the main place: "today" in a caption always means the real
  // calendar day, never the date being viewed.
  const todayDay = (loc) => {
    const t = S.localParts(loc.tz, Date.now());
    const ck = `${loc.id}|${t.y}-${t.m}-${t.d}`;
    if (!TODAY_DAY.has(ck)) TODAY_DAY.set(ck, { date: Date.UTC(t.y, t.m - 1, t.d), day: S.day(loc, t.y, t.m, t.d) });
    return TODAY_DAY.get(ck);
  };
  const TODAY_DAY = new Map(); // today's figures, by place and date
  const SOL_DAY = new Map(); // daylight on solstice dates and today, by place and local date

  window.Year = {
    yearInfo, ringInfo, eventName, nextEvent, BANDS, BAND, phaseOf, moonSvg, riseText,
    polarWhy, bandWhy, noneHtml, pairHtml, gap, dayLen, todayDay, SOL_DAY,
  };
})();
