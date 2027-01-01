/* Solar maths for the concept mockups.
   Sun position follows the NOAA solar calculator (after Meeus), accurate to
   about a minute for event times between 1900 and 2100.
   Time zones come from the browser's IANA database via Intl. */
(function () {
  const RAD = Math.PI / 180;
  const DEG = 180 / Math.PI;
  const DAY = 86400000;

  // Altitude thresholds in degrees.
  const H = {
    sunrise: -0.833, // upper limb on the horizon, with refraction
    civil: -6,
    nautical: -12,
    astro: -18,
    blue: -4, // blue hour sits between -6 and -4
    golden: 6, // golden hour sits between -4 and +6
  };

  function solarCore(ms) {
    const jd = ms / DAY + 2440587.5;
    const T = (jd - 2451545) / 36525;
    const L0 =
      (((280.46646 + T * (36000.76983 + T * 0.0003032)) % 360) + 360) % 360;
    const M = 357.52911 + T * (35999.05029 - 0.0001537 * T);
    const e = 0.016708634 - T * (0.000042037 + 0.0000001267 * T);
    const Mr = M * RAD;
    const C =
      Math.sin(Mr) * (1.914602 - T * (0.004817 + 0.000014 * T)) +
      Math.sin(2 * Mr) * (0.019993 - 0.000101 * T) +
      Math.sin(3 * Mr) * 0.000289;
    const omega = (125.04 - 1934.136 * T) * RAD;
    const lambda = (L0 + C - 0.00569 - 0.00478 * Math.sin(omega)) * RAD;
    const eps0 =
      23 +
      (26 + (21.448 - T * (46.815 + T * (0.00059 - T * 0.001813))) / 60) / 60;
    const eps = (eps0 + 0.00256 * Math.cos(omega)) * RAD;
    const decl = Math.asin(Math.sin(eps) * Math.sin(lambda));
    const y = Math.tan(eps / 2) ** 2;
    const L0r = L0 * RAD;
    const eot =
      4 *
      DEG *
      (y * Math.sin(2 * L0r) -
        2 * e * Math.sin(Mr) +
        4 * e * y * Math.sin(Mr) * Math.cos(2 * L0r) -
        0.5 * y * y * Math.sin(4 * L0r) -
        1.25 * e * e * Math.sin(2 * Mr)); // minutes
    return { decl, eot };
  }

  /** Sun altitude and azimuth (degrees) at instant ms for a place. */
  function position(ms, lat, lon) {
    const { decl, eot } = solarCore(ms);
    const utcMin = (((ms % DAY) + DAY) % DAY) / 60000;
    let tst = (utcMin + eot + 4 * lon) % 1440;
    if (tst < 0) tst += 1440;
    const ha = (tst / 4 - 180) * RAD;
    const latr = lat * RAD;
    const cosZ =
      Math.sin(latr) * Math.sin(decl) +
      Math.cos(latr) * Math.cos(decl) * Math.cos(ha);
    const zen = Math.acos(Math.max(-1, Math.min(1, cosZ)));
    const alt = 90 - zen * DEG;
    let az =
      Math.atan2(
        Math.sin(ha),
        Math.cos(ha) * Math.sin(latr) - Math.tan(decl) * Math.cos(latr),
      ) *
        DEG +
      180;
    return { alt, az: (az + 360) % 360 };
  }

  function altitude(ms, lat, lon) {
    return position(ms, lat, lon).alt;
  }
  /** Adds to a cache that holds at most `most`: the oldest make way. */
  function keep(cache, key, value, most) {
    if (cache.size >= most) cache.delete(cache.keys().next().value);
    cache.set(key, value);
    return value;
  }
  /** The sun's or the Moon's altitude through one day of a clock (see dayClock), every `step`
      minutes from `from`: what a page draws again and again while only the time changes. */
  const tracks = new Map();
  function track(clock, loc, step, { from = 0, moon = false } = {}) {
    const key = [clock.start, clock.end, loc.lat, loc.lon, step, from, moon].join("|");
    if (tracks.has(key)) return tracks.get(key);
    const out = [];
    for (let m = from; m <= 1440; m += step)
      out.push(moon ? moonPosition(clock.at(m), loc.lat, loc.lon).alt : altitude(clock.at(m), loc.lat, loc.lon));
    return keep(tracks, key, out, 60);
  }

  /** The point on Earth where the sun is directly overhead. */
  function subsolar(ms) {
    const { decl, eot } = solarCore(ms);
    const utcMin = (((ms % DAY) + DAY) % DAY) / 60000;
    let lon = -(utcMin + eot - 720) / 4;
    lon = ((lon + 540) % 360) - 180;
    return { lat: decl * DEG, lon };
  }

  /* ---------- time zones ---------- */
  const fmtCache = {};
  function fmt(tz) {
    return (fmtCache[tz] ||= new Intl.DateTimeFormat("en-GB", {
      timeZone: tz,
      hourCycle: "h23",
      year: "numeric",
      month: "numeric",
      day: "numeric",
      hour: "numeric",
      minute: "numeric",
      second: "numeric",
    }));
  }
  /** Offset of tz from UTC at instant ms, in minutes. */
  function tzOffset(tz, ms) {
    const p = {};
    for (const part of fmt(tz).formatToParts(new Date(ms)))
      p[part.type] = part.value;
    const asUtc = Date.UTC(
      +p.year,
      +p.month - 1,
      +p.day,
      +p.hour % 24,
      +p.minute,
      +p.second,
    );
    return Math.round((asUtc - Math.floor(ms / 1000) * 1000) / 60000);
  }
  /** Calendar parts of instant ms in tz. */
  function localParts(tz, ms) {
    const d = new Date(ms + tzOffset(tz, ms) * 60000);
    return {
      y: d.getUTCFullYear(),
      m: d.getUTCMonth() + 1,
      d: d.getUTCDate(),
      hh: d.getUTCHours(),
      mm: d.getUTCMinutes(),
      ss: d.getUTCSeconds(),
      dow: d.getUTCDay(),
    };
  }
  /** Instant of local wall-clock time y-m-d hh:mm in tz. */
  function localToUtc(tz, y, m, d, minutes = 0) {
    const guess = Date.UTC(y, m - 1, d) + minutes * 60000;
    let ms = guess - tzOffset(tz, guess) * 60000;
    ms = guess - tzOffset(tz, ms) * 60000;
    return ms;
  }
  /** Clock time and real time for one local day. They run together except on the two days a
      year the clocks change, when one hour is skipped or happens twice.
      at(m): the instant the clock reads m minutes after midnight. A time that is skipped gives
      the moment the clocks change, or the day's last moment if the change ends the day;
      one that happens twice gives the first.
      of(t): what the clock reads, in minutes after midnight, at an instant of that day. */
  const clocks = new Map();
  function dayClock(tz, y, m, d) {
    const key = `${tz}|${y}-${m}-${d}`;
    if (clocks.has(key)) return clocks.get(key);
    const next = new Date(Date.UTC(y, m - 1, d + 1));
    const start = localToUtc(tz, y, m, d, 0),
      end = localToUtc(tz, next.getUTCFullYear(), next.getUTCMonth() + 1, next.getUTCDate(), 0);
    const o0 = tzOffset(tz, start),
      shift = tzOffset(tz, end - 1000) - o0;
    // Midnight itself can be the hour that is skipped
    let base = minutesOfDay(tz, start);
    if (base > 720) base -= 1440;
    let change = Infinity; // minutes after `start` that the clocks change
    if (shift) {
      let lo = start,
        hi = end - 1000;
      while (hi - lo > 1000) {
        const mid = (lo + hi) / 2;
        if (tzOffset(tz, mid) === o0) lo = mid;
        else hi = mid;
      }
      change = Math.round((hi - start) / 60000);
    }
    const clock = {
      start,
      end,
      at: (min) => {
        const e = min - base,
          t = start + (e < change ? Math.max(0, e) : Math.max(change, e - shift)) * 60000;
        // Where the day's last hour is the one skipped, stay within the day
        return min < 1440 ? Math.min(t, end - 1) : t;
      },
      of: (t) => {
        const e = (t - start) / 60000;
        return base + (e < change ? e : e + shift);
      },
    };
    if (clocks.size > 400) clocks.clear();
    clocks.set(key, clock);
    return clock;
  }
  function minutesOfDay(tz, ms) {
    const p = localParts(tz, ms);
    return p.hh * 60 + p.mm + p.ss / 60;
  }

  /* ---------- events for one local day ---------- */
  function refine(f, a, b, target) {
    let fa = f(a) - target;
    for (let i = 0; i < 18; i++) {
      const m = (a + b) / 2;
      const fm = f(m) - target;
      if (fa < 0 === fm < 0) {
        a = m;
        fa = fm;
      } else b = m;
    }
    return (a + b) / 2;
  }

  /** Every crossing of each threshold within [start, end). */
  function crossings(lat, lon, start, end, step = 10 * 60000) {
    const f = (t) => altitude(t, lat, lon);
    const samples = [];
    for (let t = start; t <= end; t += step) samples.push([t, f(t)]);
    if (samples[samples.length - 1][0] < end) samples.push([end, f(end)]);
    const out = {};
    for (const [key, h] of Object.entries(H)) {
      out[key] = { rise: [], set: [] };
      for (let i = 1; i < samples.length; i++) {
        const [t0, a0] = samples[i - 1];
        const [t1, a1] = samples[i];
        if (a0 < h && a1 >= h) out[key].rise.push(refine(f, t0, t1, h));
        else if (a0 >= h && a1 < h) out[key].set.push(refine(f, t0, t1, h));
      }
    }
    // Solar noon and midnight: refine extremes with a ternary search.
    let iMax = 0,
      iMin = 0;
    samples.forEach((s, i) => {
      if (s[1] > samples[iMax][1]) iMax = i;
      if (s[1] < samples[iMin][1]) iMin = i;
    });
    const extreme = (i, sign) => {
      let a = samples[Math.max(0, i - 1)][0],
        b = samples[Math.min(samples.length - 1, i + 1)][0];
      for (let k = 0; k < 30; k++) {
        const m1 = a + (b - a) / 3,
          m2 = b - (b - a) / 3;
        if (sign * f(m1) < sign * f(m2)) a = m1;
        else b = m2;
      }
      const t = (a + b) / 2;
      return { t, alt: f(t) };
    };
    out.noon = extreme(iMax, 1);
    out.midnight = extreme(iMin, -1);
    out.samples = samples;
    return out;
  }

  /** Total time within [start,end) that the sun is above h (ms). */
  function timeAbove(c, key, start, end, startAlt, h) {
    const ev = [
      ...c[key].rise.map((t) => [t, 1]),
      ...c[key].set.map((t) => [t, -1]),
    ].sort((a, b) => a[0] - b[0]);
    let up = startAlt >= h,
      last = start,
      total = 0;
    for (const [t, dir] of ev) {
      if (up && dir === -1) total += t - last;
      if (!up && dir === 1) last = t;
      up = dir === 1;
    }
    if (up) total += end - last;
    return total;
  }

  /**
   * Periods within the day when the sun's altitude is in [lo, hi).
   * Returns the morning and evening periods, or one merged period when the
   * sun never climbs past hi (polar winter), so the two run together.
   */
  function band(c, kLo, kHi, lo, hi, start, end, a0) {
    const ev = [
      ...c[kLo].rise.map((t) => [t, "in"]),
      ...c[kLo].set.map((t) => [t, "out"]),
      ...c[kHi].rise.map((t) => [t, "out"]),
      ...c[kHi].set.map((t) => [t, "in"]),
    ].sort((a, b) => a[0] - b[0]);
    let inside = a0 >= lo && a0 < hi;
    let s = inside ? start : null;
    const spans = [];
    for (const [t, kind] of ev) {
      if (kind === "in" && !inside) { s = t; inside = true; }
      else if (kind === "out" && inside) { spans.push([s, t]); inside = false; }
    }
    if (inside) spans.push([s, end]);
    const noon = c.noon.t;
    const out = { am: null, pm: null, merged: null };
    for (const sp of spans) {
      if (sp[0] < noon && sp[1] > noon) out.merged = sp;
      else if (sp[1] <= noon) out.am = out.am || sp;
      else out.pm = sp;
    }
    return out;
  }

  /** Everything the UI needs for one place on one local calendar date. */
  const days = new Map();
  function day(loc, y, m, d) {
    const key = `${loc.id}|${y}-${m}-${d}`;
    return days.get(key) || keep(days, key, workOutDay(loc, y, m, d), 60);
  }
  function workOutDay(loc, y, m, d) {
    const start = localToUtc(loc.tz, y, m, d, 0);
    const next = new Date(Date.UTC(y, m - 1, d + 1));
    const end = localToUtc(
      loc.tz,
      next.getUTCFullYear(),
      next.getUTCMonth() + 1,
      next.getUTCDate(),
      0,
    );
    const c = crossings(loc.lat, loc.lon, start, end);
    const a0 = c.samples[0][1];
    // Daylight is the true time above the horizon, rounded to the minute: two days under a
    // minute apart are then never shown more than a minute apart. It can differ by a minute
    // from the rounded sunset less the rounded sunrise (decided 21 Dec).
    const daylightExact = timeAbove(c, "sunrise", start, end, a0, H.sunrise);
    const daylight = roundMin(daylightExact);
    const first = (arr) => (arr.length ? arr[0] : null);
    const last = (arr) => (arr.length ? arr[arr.length - 1] : null);
    let polar = null;
    if (!c.sunrise.rise.length && !c.sunrise.set.length)
      polar = a0 >= H.sunrise ? "day" : "night";
    return {
      start,
      end,
      y,
      m,
      d,
      sunrise: first(c.sunrise.rise),
      sunset: last(c.sunrise.set),
      civilDawn: first(c.civil.rise),
      civilDusk: last(c.civil.set),
      nauticalDawn: first(c.nautical.rise),
      nauticalDusk: last(c.nautical.set),
      astroDawn: first(c.astro.rise),
      astroDusk: last(c.astro.set),
      // Golden hour: sun between -4 and +6 degrees. Blue hour: between -6 and -4.
      golden: band(c, "blue", "golden", H.blue, H.golden, start, end, a0),
      blue: band(c, "civil", "blue", H.civil, H.blue, start, end, a0),
      noon: c.noon.t,
      noonAlt: c.noon.alt,
      midnightAlt: c.midnight.alt,
      daylight,
      daylightExact, // to the second, for the change since yesterday
      polar,
      samples: c.samples,
    };
  }

  /** Daylight length (ms) for every day of a year, for the year charts. */
  const yearCache = new Map();
  function yearDaylight(loc, year) {
    const key = `${loc.id}|${year}`;
    if (yearCache.has(key)) return yearCache.get(key);
    const out = [];
    const n = (Date.UTC(year + 1, 0, 1) - Date.UTC(year, 0, 1)) / DAY;
    for (let i = 0; i < n; i++) {
      const dt = new Date(Date.UTC(year, 0, 1 + i));
      const y = dt.getUTCFullYear(),
        m = dt.getUTCMonth() + 1,
        d = dt.getUTCDate();
      const start = localToUtc(loc.tz, y, m, d, 0);
      const end = start + DAY;
      const c = crossings(loc.lat, loc.lon, start, end, 20 * 60000);
      out.push({
        m,
        d,
        daylight: timeAbove(
          c,
          "sunrise",
          start,
          end,
          c.samples[0][1],
          H.sunrise,
        ),
        noonAlt: c.noon.alt,
      });
    }
    yearCache.set(key, out);
    return out;
  }

  /* ---------- moon ---------- */
  /** The larger terms of the Moon's uneven motion (Meeus, Astronomical Algorithms, table 47.A):
      degrees, then multiples of the elongation, the Sun's anomaly, the Moon's anomaly and the
      Moon's distance from its node. */
  const MOON_TERMS = [
    [6.288774, 0, 0, 1, 0], [1.274027, 2, 0, -1, 0], [0.658314, 2, 0, 0, 0], [0.213618, 0, 0, 2, 0],
    [-0.185116, 0, 1, 0, 0], [-0.114332, 0, 0, 0, 2], [0.058793, 2, 0, -2, 0], [0.057066, 2, -1, -1, 0],
    [0.053322, 2, 0, 1, 0], [0.045758, 2, -1, 0, 0], [-0.040923, 0, 1, -1, 0], [-0.03472, 1, 0, 0, 0],
    [-0.030383, 0, 1, 1, 0], [0.015327, 2, 0, 0, -2], [-0.012528, 0, 0, 1, 2], [0.01098, 0, 0, 1, -2],
    [0.010675, 4, 0, -1, 0], [0.010034, 0, 0, 3, 0], [0.008548, 4, 0, -2, 0], [-0.007888, 2, 1, -1, 0],
    [-0.006766, 2, 1, 0, 0], [-0.005163, 1, 0, -1, 0], [0.004987, 1, 1, 0, 0],
  ];
  /** How far the Moon is round its phases at an instant: 0 new, 0.25 first quarter, 0.5 full.
      It is the angle from the Sun to the Moon, so a phase falls within minutes of the almanac. */
  function moonFraction(ms) {
    // The almanac's clock runs about 69 seconds ahead of ours.
    const T = ((ms + 69000) / DAY + 2440587.5 - 2451545) / 36525;
    const D = 297.8501921 + 445267.1114034 * T;
    const M = 357.5291092 + 35999.0502909 * T;
    const N = 134.9633964 + 477198.8675055 * T;
    const F = 93.272095 + 483202.0175233 * T;
    const sin = (deg) => Math.sin(deg * RAD);
    let angle = 297.8556777 + 445267.1114042 * T - 0.00188 * T * T;
    for (const [k, d, m, n, f] of MOON_TERMS) angle += k * sin(d * D + m * M + n * N + f * F);
    angle -= (1.914602 - 0.004817 * T) * sin(M) + 0.019993 * sin(2 * M); // the Sun's own unevenness
    return (((angle / 360) % 1) + 1) % 1;
  }
  function moon(ms) {
    const f = moonFraction(ms);
    const illum = (1 - Math.cos(2 * Math.PI * f)) / 2;
    // A principal phase is named only when its exact moment is within a day.
    const principal = ["New moon", "First quarter", "Full moon", "Last quarter"];
    const between = ["Waxing crescent", "Waxing gibbous", "Waning gibbous", "Waning crescent"];
    const before = Math.floor(moonFraction(ms - DAY) * 4),
      after = Math.floor(moonFraction(ms + DAY) * 4);
    return { fraction: f, illum, name: before !== after ? principal[after] : between[after] };
  }

  /** The Moon's distance north or south of the Sun's path (Meeus, table 47.B, larger terms). */
  const MOON_LAT_TERMS = [
    [5.128122, 0, 0, 0, 1], [0.280602, 0, 0, 1, 1], [0.277693, 0, 0, 1, -1], [0.173237, 2, 0, 0, -1],
    [0.055413, 2, 0, -1, 1], [0.046271, 2, 0, -1, -1], [0.032573, 2, 0, 0, 1],
  ];
  /** Moon altitude (degrees) as seen from the place, within about a tenth of a degree. Like the
      sun path, it leaves out the bending of light near the horizon. */
  function moonPosition(ms, lat, lon) {
    const d = ms / DAY + 2440587.5 - 2451545;
    const T = (d + 69 / 86400) / 36525;
    const D = 297.8501921 + 445267.1114034 * T;
    const M = 357.5291092 + 35999.0502909 * T;
    const N = 134.9633964 + 477198.8675055 * T;
    const F = 93.272095 + 483202.0175233 * T;
    const sin = (deg) => Math.sin(deg * RAD), cos = (deg) => Math.cos(deg * RAD);
    let lamDeg = 218.3164477 + 481267.88123421 * T, betaDeg = 0;
    for (const [k, a, m, n, f] of MOON_TERMS) lamDeg += k * sin(a * D + m * M + n * N + f * F);
    for (const [k, a, m, n, f] of MOON_LAT_TERMS) betaDeg += k * sin(a * D + m * M + n * N + f * F);
    const lam = lamDeg * RAD, beta = betaDeg * RAD;
    const eps = (23.4392911 - 0.0130042 * T) * RAD;
    const dec = Math.asin(Math.sin(beta) * Math.cos(eps) + Math.cos(beta) * Math.sin(eps) * Math.sin(lam));
    const ra = Math.atan2(Math.sin(lam) * Math.cos(eps) - Math.tan(beta) * Math.sin(eps), Math.cos(lam));
    const gmst = (280.46061837 + 360.98564736629 * d) * RAD;
    const H = gmst + lon * RAD - ra;
    const latr = lat * RAD;
    const alt = Math.asin(Math.sin(latr) * Math.sin(dec) + Math.cos(latr) * Math.cos(dec) * Math.cos(H));
    // The Moon is near enough that it stands up to a degree lower from the ground than it would
    // from the Earth's centre.
    const km = 385000.56 - 20905.36 * cos(N) - 3699.11 * cos(2 * D - N) - 2955.97 * cos(2 * D);
    return { alt: Math.atan2(Math.sin(alt) - 6371 / km, Math.cos(alt)) * DEG };
  }

  /** Text for a band: { morning, evening } or { single } when merged. */
  function bandText(tz, b) {
    const r = (sp) => (sp ? `${at(tz, sp[0])} to ${at(tz, sp[1])}` : null);
    if (b.merged) return { single: r(b.merged) };
    // Under the midnight sun one period runs through midnight: the day's evening part
    // ends at 00:00 and its morning part starts at 00:00. Show it as one.
    if (b.am && b.pm && at(tz, b.am[0]) === "00:00" && at(tz, b.pm[1]) === "00:00")
      return { single: `${at(tz, b.pm[0])} to ${at(tz, b.am[1])}`, night: true };
    return { morning: r(b.am), evening: r(b.pm) };
  }

  /** Compass point for an azimuth in degrees. */
  function compass(az) {
    const pts = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"];
    return pts[Math.round((((az % 360) + 360) % 360) / 22.5) % 16];
  }

  /* ---------- formatting ---------- */
  function hm(tz, ms) {
    if (ms == null) return "None";
    const p = localParts(tz, ms);
    return String(p.hh).padStart(2, "0") + ":" + String(p.mm).padStart(2, "0");
  }
  /** Nearest whole minute. Event times and durations both use it, so they agree. */
  const roundMin = (ms) => Math.round(ms / 60000) * 60000;
  /** An event's time (sunrise, dusk, noon), rounded to the nearest minute. Clocks use hm. */
  function at(tz, ms) {
    return ms == null ? "None" : hm(tz, roundMin(ms));
  }
  function duration(ms, withSeconds = false) {
    const neg = ms < 0;
    let s = Math.round(Math.abs(ms) / 1000);
    let h = Math.floor(s / 3600);
    let m = Math.floor((s % 3600) / 60);
    if (!withSeconds) {
      const mins = Math.round(Math.abs(ms) / 60000);
      h = Math.floor(mins / 60);
      m = mins % 60;
    }
    s = s % 60;
    let out = withSeconds
      ? (h ? `${h}h ` : "") + (h || m ? `${m}m ` : "") + `${h || m ? String(s).padStart(2, "0") : s}s`
      : `${h}h ${String(m).padStart(2, "0")}m`;
    return (neg ? "−" : "") + out.trim();
  }
  function tzLabel(tz, ms) {
    const off = tzOffset(tz, ms);
    const sign = off < 0 ? "−" : "+";
    const a = Math.abs(off);
    return `UTC${sign}${Math.floor(a / 60)}${a % 60 ? ":" + String(a % 60).padStart(2, "0") : ""}`;
  }
  /** The clock change nearest a local date, in words, such as "Clocks went forward 28 Mar", or ""
      with none within `near` days. It says why every sun time and path has moved by an hour.
      The date is the one the clock showed as it was changed. */
  const notes = new Map();
  function clockNote(tz, { y, m, d }, near) {
    const key = `${tz}|${y}-${m}-${d}|${near}`;
    if (notes.has(key)) return notes.get(key);
    const day0 = Date.UTC(y, m - 1, d),
      noon = (n) => day0 + (n + 0.5) * DAY,
      off = new Map(),
      at = (n) => off.get(n) ?? off.set(n, tzOffset(tz, noon(n))).get(n);
    let best = null;
    for (let n = -near - 1; n <= near + 1; n++) {
      const was = at(n - 1);
      if (at(n) === was) continue;
      let lo = noon(n - 1),
        hi = noon(n);
      while (hi - lo > 1000) {
        const mid = (lo + hi) / 2;
        if (tzOffset(tz, mid) === was) lo = mid;
        else hi = mid;
      }
      const on = new Date(Math.round(hi / 60000) * 60000 + was * 60000),
        away = Math.floor((on - day0) / DAY);
      if (Math.abs(away) <= near && !(best && Math.abs(best.away) <= Math.abs(away)))
        best = { away, on, forward: at(n) > was };
    }
    const MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ");
    const text = best
      ? `Clocks ${best.away < 0 ? "went" : "go"} ${best.forward ? "forward" : "back"} ${best.on.getUTCDate()} ${MON[best.on.getUTCMonth()]}`
      : "";
    if (notes.size > 400) notes.clear();
    notes.set(key, text);
    return text;
  }

  /* ---------- links and the clock ---------- */
  /** A date in a link, as 2026-12-31, or null if there is no such day from 1900 to 2100. */
  function linkDate(text) {
    const [, y, m, d] = (/^(\d{4})-(\d\d)-(\d\d)$/.exec(text) || []).map(Number);
    const t = new Date(Date.UTC(y, m - 1, d));
    return y >= 1900 && y <= 2100 && t.getUTCMonth() === m - 1 && t.getUTCDate() === d ? { y, m, d } : null;
  }
  /** A time in a link, as 07:30, in minutes after midnight, or null. */
  function linkTime(text) {
    const [, h, m] = (/^(\d{1,2}):(\d\d)$/.exec(text) || []).map(Number);
    return h < 24 && m < 60 ? h * 60 + m : null;
  }
  /** Calls fn just after each minute begins, and as soon as the page is seen again. A sleeping
      computer stops a page's timers, so the clock is looked at every few seconds.
      fn gets the day that today() gave last time, as text, to tell a page that showed it. */
  function eachMinute(today, fn) {
    const minute = () => Math.floor(Date.now() / 60000);
    let last = minute(), was = JSON.stringify(today()), timer;
    const look = () => {
      clearTimeout(timer);
      if (minute() !== last) {
        last = minute();
        fn(was);
      }
      was = JSON.stringify(today());
      timer = setTimeout(look, Math.min(5000, 60030 - (Date.now() % 60000)));
    };
    look();
    document.addEventListener("visibilitychange", () => document.hidden || look());
    addEventListener("pageshow", look);
    addEventListener("focus", look);
  }

  window.Sun = {
    track,
    linkDate,
    linkTime,
    eachMinute,
    H,
    DAY,
    RAD,
    DEG,
    position,
    altitude,
    subsolar,
    tzOffset,
    localParts,
    localToUtc,
    minutesOfDay,
    dayClock,
    day,
    yearDaylight,
    moonPosition,
    bandText,
    compass,
    moon,
    hm,
    at,
    roundMin,
    duration,
    tzLabel,
    clockNote,
  };
})();
