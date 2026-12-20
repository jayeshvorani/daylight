/* Sky palette driven by the sun's altitude, with a seasonal tint from day length.
   Stops are hand-tuned against photographs of clear skies at each altitude. */
(function () {
  // altitude, zenith, upper sky, horizon, sun glow
  const STOPS = [
    [-90, "#02030a", "#03050f", "#060a1a", "#0b1230"],
    [-18, "#03050f", "#060a1c", "#0b1430", "#141c46"],
    [-12, "#050a1f", "#0b1636", "#1a2656", "#2c3270"],
    [-8, "#0a1636", "#16295c", "#33437e", "#584a8a"],
    [-5, "#12234f", "#233d7a", "#5a5a96", "#b0688a"],
    [-2.5, "#1b3366", "#355691", "#a0709a", "#f08a62"],
    [0, "#26467f", "#4a6fa8", "#e39072", "#ffa45c"],
    [3, "#2f5a99", "#5f8cc4", "#f4b27a", "#ffc46e"],
    [7, "#3466ac", "#6c9dd2", "#f2cf9e", "#ffe2a3"],
    [14, "#2f6dbe", "#6aa6de", "#c9dff0", "#fff1cf"],
    [30, "#2869c4", "#5fa0e2", "#b7d8f4", "#fffaeb"],
    [90, "#1f5fc0", "#4f94e0", "#a9d1f6", "#ffffff"],
  ];

  const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const PAL = STOPS.map(([a, ...cs]) => [a, ...cs.map(hex)]);

  function mix(a, b, t) {
    return [0, 1, 2].map((i) => a[i] + (b[i] - a[i]) * t);
  }
  function rgb(c, alpha = 1) {
    const [r, g, b] = c.map((v) => Math.round(Math.max(0, Math.min(255, v))));
    return alpha >= 1 ? `rgb(${r},${g},${b})` : `rgba(${r},${g},${b},${alpha})`;
  }
  function smooth(t) {
    return t * t * (3 - 2 * t);
  }

  /**
   * Colours for a sun altitude.
   * season: 0 for a very short day (cool, muted), 1 for a very long day (warm).
   */
  function palette(alt, season = 0.5) {
    let i = 1;
    while (i < PAL.length - 1 && PAL[i][0] < alt) i++;
    const a = PAL[i - 1],
      b = PAL[i];
    const t = smooth(Math.max(0, Math.min(1, (alt - a[0]) / (b[0] - a[0]))));
    const out = [1, 2, 3, 4].map((k) => mix(a[k], b[k], t));
    // Seasonal tint: short winter days read cooler and greyer, long summer days warmer.
    const s = season - 0.5;
    const warm = [255, 196, 140],
      cool = [150, 170, 200];
    const day = Math.max(0, Math.min(1, (alt + 6) / 12));
    for (const k of [1, 2])
      out[k] = mix(out[k], s > 0 ? warm : cool, Math.abs(s) * 0.22 * day);
    const [zenith, upper, horizon, glow] = out;
    const lum = (c) => (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255;
    return {
      zenith,
      upper,
      horizon,
      glow,
      light: lum(upper) > 0.42,
      lum: lum(upper),
    };
  }

  /** Named phase of the light, for labels. */
  function phase(alt, rising) {
    if (alt >= 6) return "Daylight";
    if (alt >= -0.833) return "Golden hour";
    if (alt >= -4) return "Civil twilight, golden hour";
    if (alt >= -6) return "Civil twilight, blue hour";
    if (alt >= -12) return rising ? "Nautical dawn" : "Nautical dusk";
    if (alt >= -18) return rising ? "Astronomical dawn" : "Astronomical dusk";
    return "Night";
  }

  /** Map a day length (ms) to the 0..1 season value used by palette(). */
  function seasonFromDaylight(ms) {
    const h = ms / 3600000;
    return Math.max(0, Math.min(1, (h - 8) / 9));
  }

  window.Sky = { palette, phase, mix, rgb, hex, seasonFromDaylight };
})();
