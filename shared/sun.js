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
  function day(loc, y, m, d) {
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
    // With one sunrise and one sunset, daylight is the gap between the two times as
    // shown, so the figure always matches them. Otherwise, time above the horizon.
    const r1 = c.sunrise.rise, s1 = c.sunrise.set;
    const daylightExact = timeAbove(c, "sunrise", start, end, a0, H.sunrise);
    const daylight =
      r1.length === 1 && s1.length === 1 && r1[0] < s1[0]
        ? roundMin(s1[0]) - roundMin(r1[0])
        : roundMin(daylightExact);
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
  function moon(ms) {
    const synodic = 29.530588853;
    const ref = Date.UTC(2000, 0, 6, 18, 14);
    let age = ((ms - ref) / DAY) % synodic;
    if (age < 0) age += synodic;
    const f = age / synodic;
    const illum = (1 - Math.cos(2 * Math.PI * f)) / 2;
    // Principal phases are named only within a day of the exact moment.
    const q = synodic / 4;
    const principal = ["New moon", "First quarter", "Full moon", "Last quarter"];
    const between = ["Waxing crescent", "Waxing gibbous", "Waning gibbous", "Waning crescent"];
    const nearest = Math.round(age / q);
    const name =
      Math.abs(age - nearest * q) <= 1 ? principal[nearest % 4] : between[Math.floor(age / q) % 4];
    return { age, fraction: f, illum, name };
  }

  /** Moon altitude (degrees), low-precision series, good to about a degree. */
  function moonPosition(ms, lat, lon) {
    const d = ms / DAY + 2440587.5 - 2451545;
    const L = (218.316 + 13.176396 * d) * RAD;
    const M = (134.963 + 13.064993 * d) * RAD;
    const F = (93.272 + 13.22935 * d) * RAD;
    const lam = L + 6.289 * RAD * Math.sin(M);
    const beta = 5.128 * RAD * Math.sin(F);
    const eps = 23.4397 * RAD;
    const dec = Math.asin(Math.sin(beta) * Math.cos(eps) + Math.cos(beta) * Math.sin(eps) * Math.sin(lam));
    const ra = Math.atan2(Math.sin(lam) * Math.cos(eps) - Math.tan(beta) * Math.sin(eps), Math.cos(lam));
    const gmst = (280.46061837 + 360.98564736629 * d) * RAD;
    const H = gmst + lon * RAD - ra;
    const latr = lat * RAD;
    const alt = Math.asin(Math.sin(latr) * Math.sin(dec) + Math.cos(latr) * Math.cos(dec) * Math.cos(H));
    return { alt: alt * DEG };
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
      ? (h ? `${h}h ` : "") + (h || m ? `${m}m ` : "") + `${s}s`
      : `${h}h ${String(m).padStart(2, "0")}m`;
    return (neg ? "−" : "") + out.trim();
  }
  function tzLabel(tz, ms) {
    const off = tzOffset(tz, ms);
    const sign = off < 0 ? "−" : "+";
    const a = Math.abs(off);
    return `UTC${sign}${Math.floor(a / 60)}${a % 60 ? ":" + String(a % 60).padStart(2, "0") : ""}`;
  }

  window.Sun = {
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
  };
})();
