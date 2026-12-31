/* The globe and its year ring, for both pages. The page gives it a canvas and says where it sits:
   now() returns the globe's scale, the screen's pixel ratio and what is in the sky behind it.
   drawn() is called after each drawing, once the ring's labels have their places. */
window.makeGlobe = ({ App, canvas: gcv, GLOBE, GPAD, GLOBE_POS, L, skylineFor, skylineAt, daynessOf, keyBox, now, drawn = () => {} }) => {
  const S = window.Sun,
    K = window.Sky,
    { ringInfo } = window.Year,
    RAD = Math.PI / 180,
    FONT = "system-ui, -apple-system, sans-serif";
  let gs = 1, dpr = 1, skyPath = [], skyLabels = [], ringPlaced = [];
  const gx = gcv.getContext("2d");
  const view = { lon: 0, lat: 0, user: false };
  const mask = (() => {
    const bin = atob(WORLD_MASK.data);
    const u = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
    return u;
  })();
  const rowBytes = WORLD_MASK.w / 8;
  const isLand = (lat, lon) => {
    const col =
      Math.floor(((lon + 180) / 360) * WORLD_MASK.w) % WORLD_MASK.w;
    const row = Math.min(
      WORLD_MASK.h - 1,
      Math.floor(((90 - lat) / 180) * WORLD_MASK.h),
    );
    return (mask[row * rowBytes + (col >> 3)] >> (7 - (col & 7))) & 1;
  };
  // Land as a smooth coverage value: bilinear over the 0.5° mask, sharpened, so coastlines are clean, not stepped.
  const LW = WORLD_MASK.w,
    LH = WORLD_MASK.h;
  const land = new Uint8Array(LW * LH);
  for (let r = 0; r < LH; r++)
    for (let q = 0; q < LW; q++)
      land[r * LW + q] = (mask[r * rowBytes + (q >> 3)] >> (7 - (q & 7))) & 1;
  function landAt(latDeg, lonDeg) {
    const fx = ((lonDeg + 180) / 360) * LW - 0.5,
      fy = ((90 - latDeg) / 180) * LH - 0.5;
    const x0 = Math.floor(fx),
      y0 = Math.floor(fy),
      tx = fx - x0,
      ty = fy - y0;
    const X0 = ((x0 % LW) + LW) % LW,
      X1 = (X0 + 1) % LW;
    const Y0 = Math.max(0, Math.min(LH - 1, y0)),
      Y1 = Math.max(0, Math.min(LH - 1, y0 + 1));
    const v =
      (land[Y0 * LW + X0] * (1 - tx) + land[Y0 * LW + X1] * tx) * (1 - ty) +
      (land[Y1 * LW + X0] * (1 - tx) + land[Y1 * LW + X1] * tx) * ty;
    const t = Math.max(0, Math.min(1, (v - 0.3) / 0.4));
    return t * t * (3 - 2 * t);
  }
  function project(lat, lon) {
    const l0 = view.lon * RAD,
      p0 = view.lat * RAD;
    return {
      x: Math.cos(lat) * Math.sin(lon - l0),
      y:
        Math.cos(p0) * Math.sin(lat) -
        Math.sin(p0) * Math.cos(lat) * Math.cos(lon - l0),
      z:
        Math.sin(p0) * Math.sin(lat) +
        Math.cos(p0) * Math.cos(lat) * Math.cos(lon - l0),
    };
  }
  const sunAltAt = (lat, lon, ss) =>
    Math.asin(
      Math.sin(lat) * Math.sin(ss.lat * RAD) +
        Math.cos(lat) *
          Math.cos(ss.lat * RAD) *
          Math.cos(lon - ss.lon * RAD),
    ) / RAD;

  // The globe is rendered pixel by pixel at the screen's own resolution, then cached
  // until the view, the sun or the size changes.
  const OCEAN_DAY = [30, 84, 148],
    OCEAN_NIGHT = [6, 10, 26],
    LAND_DAY = [182, 176, 146],
    LAND_NIGHT = [44, 52, 80],
    TWI = [232, 136, 92];
  const shade = document.createElement("canvas");
  const shx = shade.getContext("2d");
  let shadeKey = "",
    ball = { key: "" };
  /** What each point of the disc shows from one side, whatever the time: where it is on Earth,
      whether it is land, and how much the edge of the globe dims it. */
  function ballFor(N) {
    const key = [N, view.lon.toFixed(2), view.lat.toFixed(2)].join("|");
    if (ball.key === key) return ball;
    const at = new Uint32Array(N * N),
      vals = new Float32Array(N * N * 6);
    let n = 0;
    const p0 = view.lat * RAD,
      l0 = view.lon * RAD;
    const sp0 = Math.sin(p0),
      cp0 = Math.cos(p0);
    const edge = N / 2;
    for (let j = 0; j < N; j++) {
      const y = 1 - ((j + 0.5) / N) * 2;
      for (let i = 0; i < N; i++) {
        const x = ((i + 0.5) / N) * 2 - 1;
        const rho = Math.hypot(x, y);
        const a = Math.max(0, Math.min(1, (1 - rho) * edge + 0.5));
        if (a <= 0) continue;
        const sc = Math.min(1, rho),
          cc = Math.sqrt(1 - sc * sc);
        const lat = Math.asin(cc * sp0 + (rho ? (y * sc * cp0) / rho : 0));
        const lon = l0 + Math.atan2(x * sc, rho * cp0 * cc - y * sp0 * sc);
        let lonDeg = (lon / RAD) % 360;
        if (lonDeg >= 180) lonDeg -= 360;
        if (lonDeg < -180) lonDeg += 360;
        const cl = Math.cos(lat);
        at[n] = (j * N + i) * 4;
        vals.set([cl * Math.cos(lon), cl * Math.sin(lon), Math.sin(lat), landAt(lat / RAD, lonDeg), 0.6 + 0.4 * cc, a * 255], n++ * 6);
      }
    }
    return (ball = { key, at: at.subarray(0, n), vals, img: shx.createImageData(N, N) });
  }
  function renderGlobe(ss, R, scale) {
    const N = Math.max(40, Math.round(2 * R * gs * dpr * scale));
    const { key, at, vals, img } = ballFor(N);
    const lit = [key, ss.lat.toFixed(2), ss.lon.toFixed(2)].join("|");
    if (lit === shadeKey) return;
    shadeKey = lit;
    if (shade.width !== N) shade.width = shade.height = N;
    const px = img.data;
    // The sun's direction: with a point's own, it gives how high the sun stands there
    const sz = Math.sin(ss.lat * RAD),
      sx = Math.cos(ss.lat * RAD) * Math.cos(ss.lon * RAD),
      sy = Math.cos(ss.lat * RAD) * Math.sin(ss.lon * RAD);
    for (let n = 0, q = 0; n < at.length; n++, q += 6) {
      const up = vals[q] * sx + vals[q + 1] * sy + vals[q + 2] * sz,
        cover = vals[q + 3],
        k = at[n];
      const light = (0.62 + 0.38 * Math.max(0, up)) * vals[q + 4];
      // Twilight lies within 8 degrees of the horizon; beyond it the sun's exact height does not show
      let day = up > 0 ? 1 : 0, tw = 0;
      if (up > -0.14 && up < 0.11) {
        const alt = Math.asin(up) / RAD;
        day = Math.max(0, Math.min(1, (alt + 6) / 12)) ** 1.2;
        tw = Math.max(0, 1 - Math.abs(alt + 2) / 6) * 0.38;
      }
      for (let ch = 0; ch < 3; ch++) {
        const night = OCEAN_NIGHT[ch] + (LAND_NIGHT[ch] - OCEAN_NIGHT[ch]) * cover;
        const dayc = OCEAN_DAY[ch] + (LAND_DAY[ch] - OCEAN_DAY[ch]) * cover;
        const v = night + (dayc - night) * day;
        px[k + ch] = (v + (TWI[ch] - v) * tw) * light;
      }
      px[k + 3] = vals[q + 5];
    }
    shx.putImageData(img, 0, 0);
  }

  let ringRot = null,
    ringRaf = null;
  function drawGlobe(c) {
    ({ gs, dpr, skyPath, skyLabels } = now());
    const pd = GPAD(),
      BW = GLOBE.w + 2 * pd.x,
      BH = GLOBE.h + 2 * pd.y;
    const R = GLOBE.R,
      ox = BW / 2,
      oy = BH / 2;
    gx.setTransform(dpr * gs, 0, 0, dpr * gs, 0, 0);
    gx.clearRect(0, 0, BW, BH);
    const ss = c.subsolar;
    const p = c.locs[0];
    if (!view.user) {
      view.lon = p.loc.lon;
      view.lat = Math.max(-40, Math.min(40, p.loc.lat * 0.55));
    }

    // Year ring: one tick per day, length = daylight. The selected date sits at the top.
    const info = ringInfo(p.loc, c.date);
    const doy = Math.round(
      (Date.UTC(c.date.y, c.date.m - 1, c.date.d) -
        Date.UTC(c.date.y, 0, 1)) /
        S.DAY,
    );
    const target = -Math.PI / 2 - (doy / info.n) * Math.PI * 2;
    if (ringRot === null) ringRot = target;
    let diff = Math.atan2(
      Math.sin(target - ringRot),
      Math.cos(target - ringRot),
    );
    ringRot += diff * 0.25;
    if (Math.abs(diff) < 0.002) ringRot = target;
    const ang = (i) => ringRot + (i / info.n) * Math.PI * 2;
    const span = info.maxDl - info.minDl;
    gx.lineCap = "round";
    // Ticks stay at least 2.6 screen px apart and 1.1 px wide at every globe scale:
    // a smaller globe draws every second or third day rather than a grey blur.
    const tickGap = (2 * Math.PI * GLOBE.ringIn * gs) / info.n;
    const tickStep = Math.max(1, Math.ceil(2.6 / tickGap));
    // Winter ticks are blue at night. On a day sky that blue disappears, so they turn a
    // pale ice blue as the sun comes up.
    const dayness = daynessOf(p.alt);
    const winter = K.mix([96, 132, 220], [226, 238, 255], dayness);
    // The pointer's tip: clear of the selected day's tick, however long the day, and of the
    // midnight sun arc where the day is inside it
    const inSpan = (i, [s0, s1]) => (((i - s0) % info.n) + info.n) % info.n <= s1 - s0;
    const dayTip = (i) => GLOBE.ringIn + 4 + (info.yd[i].daylight / S.DAY) * GLOBE.ringLen;
    const pk = 1 / Math.max(gs, 0.6); // the pointer keeps its screen size
    const pointerR = Math.max(
      GLOBE.ringIn + GLOBE.ringLen + 2,
      dayTip(doy) + 4 + 5 / gs,
      info.midnightSun.some((run) => inSpan(doy, run)) ? GLOBE.ringIn + GLOBE.ringLen + 10 + 4 / gs : 0,
    );
    // Spread evenly from the selected date, so the spacing also holds where the year joins
    const ticks = Math.floor(info.n / tickStep);
    for (let j = 0; j < ticks; j++) {
      const off = (j * info.n) / ticks;
      const i = (doy + Math.round(off)) % info.n;
      const d = info.yd[i];
      const a = ang(doy + off);
      const t = span > 0 ? (d.daylight - info.minDl) / span : 0.5;
      gx.strokeStyle =
        i === doy
          ? "#ffffff"
          : K.rgb(K.mix(winter, [255, 196, 110], t), 0.8 + 0.15 * dayness);
      gx.lineWidth = (i === doy ? 2.4 : 1.1) / gs;
      const r0 = GLOBE.ringIn - (i === doy ? 3 : 0),
        r1 = dayTip(i) + (i === doy ? 4 : 0);
      gx.beginPath();
      gx.moveTo(ox + Math.cos(a) * r0, oy + Math.sin(a) * r0);
      gx.lineTo(ox + Math.cos(a) * r1, oy + Math.sin(a) * r1);
      gx.stroke();
    }
    // Midnight sun and polar night spans, as arcs just past the tips of their ticks
    for (const [runs, col, rArc] of [
      [info.midnightSun, "rgba(255,214,140,0.9)", GLOBE.ringIn + GLOBE.ringLen + 9],
      [info.polarNight, "rgba(140,160,255,0.95)", GLOBE.ringIn + 9],
    ]) {
      gx.strokeStyle = col;
      gx.lineWidth = 2;
      for (const [s0, s1] of runs) {
        gx.beginPath();
        gx.arc(ox, oy, rArc, ang(s0), ang(s1 + 1));
        gx.stroke();
      }
    }
    // Start and end dates of each span, in the span's colour
    gx.textBaseline = "middle";
    gx.textAlign = "center";
    gx.font = `600 ${(10.5 / gs).toFixed(1)}px ${FONT}`;
    // Each label sits just beyond the end of its arc, pushed out by its own
    // half-extent along the radius so it never touches the arc or the ticks.
    const spanFs = 10.5 / gs;
    const spanLabels = [];
    for (const [runs, col, rArc] of [
      [info.midnightSun, "#ffd68c", GLOBE.ringIn + GLOBE.ringLen + 9],
      [info.polarNight, "#a9b6ff", GLOBE.ringIn + 9],
    ]) {
      for (const [s0, s1] of runs) {
        if (s1 - s0 + 1 >= info.n) continue;
        for (const [idx, at] of [[s0, ang(s0)], [s1, ang(s1 + 1)]]) {
          const dd = info.yd[((idx % info.n) + info.n) % info.n];
          const t = `${dd.d} ${App.MON[dd.m - 1].toUpperCase()}`;
          const hw = gx.measureText(t).width / 2 + 4 / gs,
            hh = spanFs * 0.75;
          const rLab =
            rArc + 4 / gs + hw * Math.abs(Math.cos(at)) + hh * Math.abs(Math.sin(at));
          let lx = ox + Math.cos(at) * rLab;
          const ly = oy + Math.sin(at) * rLab;
          // Beside the pointer, not on it, when the span starts or ends near the selected date
          const clear = hw + 4.5 * pk + 4 / gs;
          if (ly - hh < oy - pointerR && ly + hh > oy - pointerR - 8 * pk && Math.abs(lx - ox) < clear)
            lx = ox + ((idx === s0 ? s0 > doy : s1 >= doy) ? clear : -clear);
          spanLabels.push([t, lx, ly, col]);
        }
      }
    }
    // Ring labels sit on a dark backing so they read on day and dawn skies too.
    // A label that would sit on the sun's path in the sky behind, or on a sunrise, sunset
    // or noon label, or on the skyline, the ring
    // key or another of the ring's labels, slides along beside the ring (sideways under or over it, up or down
    // beside it) until both are clear.
    const gpos = GLOBE_POS();
    const skyL = L(), ringSk = skylineFor(p.loc.id);
    const ringKey = keyBox(); // taller where there is midnight sun
    ringPlaced = []; // labels already drawn, so that none sits on another
    const onPath = (l0, t0, w0, h0) => {
      const near = 3 / gs;
      if (ringPlaced.some((q) => l0 < q.r + near && l0 + w0 > q.l - near && t0 < q.b + near && t0 + h0 > q.t - near)) return true;
      const L = gpos.left + l0 * gs - 5,
        T = gpos.top + t0 * gs - 5,
        Rr = L + w0 * gs + 10,
        B = T + h0 * gs + 10;
      return (
        (ringKey.left < Rr && ringKey.right > L && ringKey.top < B && ringKey.bottom > T) ||
        skyPath.some(([px, py]) => px > L && px < Rr && py > T && py < B) ||
        skyLabels.some((b) => b.l < Rr && b.r > L && b.t < B && b.b > T) ||
        skyL.hy - skylineAt(ringSk, (L + Rr) / 2, (Rr - L) / 2) < B
      );
    };
    const ringLabel = (t, x, y, col, fs) => {
      const w = gx.measureText(t).width,
        padX = 4 / gs,
        h = fs * 1.45;
      const across = gx.textAlign === "center";
      for (const k of [0, -1, 1, -2, 2, -3, 3, -4, 4, -5, 5, -6, 6]) {
        const dx = across ? (k * 12) / gs : 0,
          dy = across ? 0 : (k * 8) / gs;
        const lx0 = (gx.textAlign === "left" ? x : gx.textAlign === "right" ? x - w : x - w / 2) + dx;
        if (lx0 - padX < 2 || lx0 + w + padX > BW - 2) continue;
        if (!onPath(lx0 - padX, y + dy - h / 2, w + padX * 2, h)) {
          x += dx;
          y += dy;
          break;
        }
      }
      const lx =
        gx.textAlign === "left" ? x : gx.textAlign === "right" ? x - w : x - w / 2;
      ringPlaced.push({ text: t, l: lx - padX, r: lx + w + padX, t: y - h / 2, b: y + h / 2 });
      gx.save();
      gx.fillStyle = "rgba(8,12,30,0.55)";
      gx.beginPath();
      gx.roundRect(lx - padX, y - h / 2, w + padX * 2, h, h / 2);
      gx.fill();
      gx.fillStyle = col;
      gx.fillText(t, x, y);
      gx.restore();
    };
    // Solstices (filled diamonds) and equinoxes (outlined), with short labels
    const rfs = 10.5 / gs;
    gx.font = `600 ${rfs.toFixed(1)}px ${FONT}`;
    gx.textBaseline = "middle";
    let nearSelected = false;
    const mk = 5 * pk; // half a marker, corner to corner
    const marks = [{ l: ox - 4.5 * pk, r: ox + 4.5 * pk, t: oy - pointerR - 8 * pk, b: oy - pointerR }];
    for (const e of info.events) {
      const lp = S.localParts(p.loc.tz, e.t);
      const i = e.i; // days from 1 January of the selected year; may fall outside it
      // The pointer marks the selected date and always shows, unless the selected date is
      // this solstice or equinox. A marker closer than 16 screen px to it is eased along
      // the ring to 16 px, on its own side, so the two never touch at any globe size.
      let a = ang(i);
      if (i === doy) nearSelected = true;
      else {
        const rr = (GLOBE.ringIn + GLOBE.ringLen + 14) * gs;
        const arcPx = (Math.abs(i - doy) * 2 * Math.PI * rr) / info.n;
        if (arcPx < 16) a = ang(doy) + Math.sign(i - doy) * (16 / rr);
      }
      const inSun = info.midnightSun.some((run) => inSpan(i, run));
      const r = GLOBE.ringIn + GLOBE.ringLen + (inSun ? 20 : 14);
      const x = ox + Math.cos(a) * r,
        y = oy + Math.sin(a) * r;
      const sol = e.kind === "june" || e.kind === "december";
      gx.save();
      gx.translate(x, y);
      gx.rotate(Math.PI / 4);
      if (sol) {
        gx.fillStyle = "#ffd28a";
        const ds = 3.5 / Math.max(gs, 0.6); // markers keep their screen size
        // A thin dark edge keeps the markers readable on a golden or pale sky
        gx.fillRect(-ds, -ds, 2 * ds, 2 * ds);
        gx.strokeStyle = "rgba(8,12,30,0.6)";
        gx.lineWidth = 1 / gs;
        gx.strokeRect(-ds - 0.5 / gs, -ds - 0.5 / gs, 2 * ds + 1 / gs, 2 * ds + 1 / gs);
      } else {
        gx.strokeStyle = "#ffffff";
        const ds = 3 / Math.max(gs, 0.6);
        gx.strokeStyle = "rgba(8,12,30,0.45)";
        gx.lineWidth = 3 / gs;
        gx.strokeRect(-ds, -ds, 2 * ds, 2 * ds);
        gx.strokeStyle = "#ffffff";
        gx.lineWidth = 1 / gs;
        gx.strokeRect(-ds, -ds, 2 * ds, 2 * ds);
      }
      gx.restore();
      // Side labels keep a 7 px gap from their marker at every scale; top and bottom
      // labels clear theirs by the text's own height.
      const lr =
        r +
        (7 / gs) * Math.abs(Math.cos(a)) +
        (7 + 0.62 * rfs) * Math.abs(Math.sin(a));
      const tx = ox + Math.cos(a) * lr,
        ty = oy + Math.sin(a) * lr;
      const label = `${lp.d} ${App.MON[lp.m - 1].toUpperCase()}`;
      gx.textAlign =
        Math.cos(a) > 0.35
          ? "left"
          : Math.cos(a) < -0.35
            ? "right"
            : "center";
      // Near the top, where the selected date's pointer is, set the label beside its
      // marker, away from the pointer, so it is not read as the selected date.
      const offTop = i - doy;
      let txx = null;
      if (offTop !== 0 && Math.abs(offTop) < 30 && Math.sin(a) < -0.9) {
        gx.textAlign = offTop > 0 ? "left" : "right";
        txx = x + (offTop > 0 ? 8 : -8) / gs;
      }
      const fx = txx ?? tx,
        fy = txx === null ? ty : y;
      const w = gx.measureText(label).width;
      const lx =
        gx.textAlign === "left"
          ? fx
          : gx.textAlign === "right"
            ? fx - w
            : fx - w / 2;
      if (lx < 2 || lx + w > BW - 2 || fy < 6 || fy > BH - 6)
        continue;
      marks.push({ of: label, l: x - mk, r: x + mk, t: y - mk, b: y + mk });
      ringLabel(label, fx, fy, sol ? "#ffd28a" : "rgba(255,255,255,0.92)", rfs);
    }
    // The span dates come last, and keep off the markers and the pointer too
    ringPlaced.push(...marks);
    gx.textAlign = "center";
    for (const [t, x, y, col] of spanLabels) ringLabel(t, x, y, col, rfs);
    // Pointer for the selected date, left out when a solstice or equinox marker sits there
    gx.fillStyle = nearSelected ? "rgba(0,0,0,0)" : "#fff";
    gx.beginPath();
    gx.moveTo(ox, oy - pointerR);
    gx.lineTo(ox - 4.5 * pk, oy - pointerR - 8 * pk);
    gx.lineTo(ox + 4.5 * pk, oy - pointerR - 8 * pk);
    gx.closePath();
    gx.fill();

    // Atmosphere
    let g = gx.createRadialGradient(ox, oy, R * 0.97, ox, oy, R * 1.12);
    g.addColorStop(0, "rgba(110,170,255,0.35)");
    g.addColorStop(1, "rgba(110,170,255,0)");
    gx.fillStyle = g;
    gx.beginPath();
    gx.arc(ox, oy, R * 1.12, 0, 7);
    gx.fill();

    renderGlobe(ss, R, drag ? 0.5 : 1);
    gx.save();
    gx.imageSmoothingEnabled = true;
    gx.imageSmoothingQuality = "high";
    gx.drawImage(shade, ox - R, oy - R, R * 2, R * 2);
    gx.beginPath();
    gx.arc(ox, oy, R, 0, 7);
    gx.clip();
    // Faint graticule every 30°, so the globe reads as a sphere when it is all night
    gx.strokeStyle = "rgba(255,255,255,0.07)";
    gx.lineWidth = 0.6;
    const trace = (fn) => {
      gx.beginPath();
      let on = false;
      for (let t = 0; t <= 180; t += 3) {
        const [la, lo] = fn(t);
        const q = project(la * RAD, lo * RAD);
        if (q.z <= 0) {
          on = false;
          continue;
        }
        const x = ox + q.x * R,
          y = oy - q.y * R;
        on ? gx.lineTo(x, y) : gx.moveTo(x, y);
        on = true;
      }
      gx.stroke();
    };
    for (let la = -60; la <= 60; la += 30) trace((t) => [la, t * 2 - 180]);
    for (let lo = -180; lo < 180; lo += 30) trace((t) => [t - 90, lo]);
    for (const city of window.CITIES) {
      const lat = city.lat * RAD,
        lon = city.lon * RAD;
      const q = project(lat, lon);
      if (q.z <= 0.05) continue;
      const night = Math.max(
        0,
        Math.min(1, (-sunAltAt(lat, lon, ss) - 2) / 8),
      );
      if (!night) continue;
      const x = ox + q.x * R,
        y = oy - q.y * R;
      g = gx.createRadialGradient(x, y, 0, x, y, 3.5);
      g.addColorStop(0, `rgba(255,220,160,${0.8 * night})`);
      g.addColorStop(1, "rgba(255,190,120,0)");
      gx.fillStyle = g;
      gx.beginPath();
      gx.arc(x, y, 3.5, 0, 7);
      gx.fill();
    }
    // Terminator
    const s = [
      Math.cos(ss.lat * RAD) * Math.cos(ss.lon * RAD),
      Math.cos(ss.lat * RAD) * Math.sin(ss.lon * RAD),
      Math.sin(ss.lat * RAD),
    ];
    const u0 = Math.abs(s[2]) < 0.9 ? [0, 0, 1] : [1, 0, 0];
    const cross = (a, b) => [
      a[1] * b[2] - a[2] * b[1],
      a[2] * b[0] - a[0] * b[2],
      a[0] * b[1] - a[1] * b[0],
    ];
    const norm = (v) => {
      const n = Math.hypot(...v);
      return v.map((x) => x / n);
    };
    const u = norm(cross(s, u0)),
      v = cross(s, u);
    gx.strokeStyle = "rgba(255,200,140,0.55)";
    gx.lineWidth = 0.8;
    gx.beginPath();
    let on = false;
    for (let t = 0; t <= 360; t += 3) {
      const ct = Math.cos(t * RAD),
        st = Math.sin(t * RAD);
      const pv = [0, 1, 2].map((k) => u[k] * ct + v[k] * st);
      const q = project(Math.asin(pv[2]), Math.atan2(pv[1], pv[0]));
      if (q.z <= 0) {
        on = false;
        continue;
      }
      const x = ox + q.x * R,
        y = oy - q.y * R;
      on ? gx.lineTo(x, y) : gx.moveTo(x, y);
      on = true;
    }
    gx.stroke();
    gx.restore();

    // Place pins, named. Places on the far side are left out until the globe is turned.
    const pins = [];
    c.locs.forEach((o, i) => {
      const q = project(o.loc.lat * RAD, o.loc.lon * RAD);
      if (q.z <= 0) return; // on the far side: drag the globe to bring it round
      const x = ox + q.x * R,
        y = oy - q.y * R;
      pins.push({ o, i, x, y });
      gx.fillStyle = o.color;
      gx.strokeStyle = "rgba(0,0,0,0.7)";
      gx.lineWidth = 1;
      gx.beginPath();
      gx.arc(x, y, 3.5, 0, 7);
      gx.fill();
      gx.stroke();
      if (i === 0) {
        gx.strokeStyle = o.color;
        gx.lineWidth = 1.2;
        gx.beginPath();
        gx.arc(x, y, 7.5, 0, 7);
        gx.stroke();
      }
    });
    // Each name carries a dot in its pin's colour, so it can be read as its own place's
    // wherever it sits. It goes beside its own pin, on the disc (never over the year
    // ring), clear of every other pin and name, and nearer its own pin than any other.
    // Failing that it takes any clear spot on the disc with a thin line back to its pin;
    // only as a last resort does it leave the disc.
    const fs = 11 / gs;
    gx.font = `600 ${fs.toFixed(1)}px ${FONT}`;
    gx.textBaseline = "middle";
    const placed = pins.map(({ x, y }) => ({ l: x - 5, t: y - 5, r: x + 5, b: y + 5 }));
    const onDisc = (b) =>
      [[b.l, b.t], [b.r, b.t], [b.l, b.b], [b.r, b.b]].every(([qx, qy]) => Math.hypot(qx - ox, qy - oy) < R - 2);
    const distTo = (b, px, py) => Math.hypot(Math.max(b.l - px, 0, px - b.r), Math.max(b.t - py, 0, py - b.b));
    for (const { o, i, x, y } of pins) {
      const dotR = fs * 0.3,
        dotW = dotR * 2 + fs * 0.35;
      const w = gx.measureText(o.loc.name).width + dotW;
      const own = placed[pins.findIndex((p2) => p2.o === o)];
      const others = pins.filter((p2) => p2.o !== o);
      const candidate = (dx, dy, al, strict = true) => {
        const tx = x + dx,
          ty = y + dy;
        const l = al === "left" ? tx : al === "right" ? tx - w : tx - w / 2;
        const box = { l: l - 4, t: ty - fs * 0.62, r: l + w + 4, b: ty + fs * 0.62 };
        const mine = distTo(box, x, y);
        const clear =
          !placed.some((b) => b !== own && box.l < b.r && box.r > b.l && box.t < b.b && box.b > b.t) &&
          (!strict || others.every((p2) => distTo(box, p2.x, p2.y) > mine + 4));
        return clear ? { tx, ty, al, box, inside: onDisc(box), far: Math.hypot(dx, dy), strict } : null;
      };
      let pick = null;
      const base = i === 0 ? 11 : 7;
      // First pass: nearest to its own pin. Second pass, for a crowded edge of the disc:
      // any clear spot on the disc, always tied to its pin by a line.
      for (const [strict, extras] of [
        [true, [0, 8, 16, 26, 38]],
        [false, [0, 8, 16, 26, 38, 52, 68]],
      ]) {
      for (const extra of extras) {
        const off = base + extra,
          dv = off + fs * 0.6,
          dd = off * 0.75;
        const tries = [
          [off, 0, "left"],
          [-off, 0, "right"],
          [0, -dv, "center"],
          [0, dv, "center"],
          [dd, -dd - fs * 0.3, "left"],
          [-dd, -dd - fs * 0.3, "right"],
          [dd, dd + fs * 0.3, "left"],
          [-dd, dd + fs * 0.3, "right"],
        ];
        for (const [dx, dy, al] of tries) {
          const cnd = candidate(dx, dy, al, strict);
          if (cnd && cnd.inside) {
            pick = cnd;
            break;
          }
        }
        if (pick) break;
      }
      if (pick) break;
      }
      // Still nothing: search the whole disc for the clear spot nearest the pin
      if (!pick) {
        for (let ty = oy - R; ty <= oy + R; ty += fs * 0.5)
          for (let tx = ox - R; tx <= ox + R; tx += 3) {
            const cnd = candidate(tx - x, ty - y, "left", false);
            if (cnd && cnd.inside && (!pick || cnd.far < pick.far)) pick = cnd;
          }
      }
      // Last resort: beside its own pin even if that reaches the ring
      if (!pick) pick = candidate(base, 0, "left") || candidate(-base, 0, "right");
      if (!pick) continue;
      placed.push(pick.box);
      if (pick.far > base + 10 || !pick.strict) {
        // A thin line back to the pin, from the label's nearest edge
        const nx = Math.max(pick.box.l, Math.min(x, pick.box.r)),
          ny = Math.max(pick.box.t, Math.min(y, pick.box.b));
        gx.strokeStyle = "rgba(255,255,255,0.55)";
        gx.lineWidth = 1 / gs;
        gx.beginPath();
        gx.moveTo(x, y);
        gx.lineTo(nx, ny);
        gx.stroke();
      }
      gx.fillStyle = "rgba(4,8,20,0.6)";
      gx.beginPath();
      gx.roundRect(pick.box.l, pick.box.t, pick.box.r - pick.box.l, pick.box.b - pick.box.t, 4);
      gx.fill();
      const tl = pick.box.l + 4;
      gx.fillStyle = o.color;
      gx.beginPath();
      gx.arc(tl + dotR, pick.ty, dotR, 0, 7);
      gx.fill();
      gx.textAlign = "left";
      gx.fillStyle = "#fff";
      gx.fillText(o.loc.name, tl + dotW, pick.ty);
    }

    cancelAnimationFrame(ringRaf);
    if (ringRot !== target)
      ringRaf = requestAnimationFrame(() =>
        drawGlobe(App.state.computed),
      );
    drawn();
  }

  let drag = null;
  gcv.addEventListener("pointerdown", (e) => {
    if (drag) return; // one finger turns it
    gcv.setPointerCapture(e.pointerId);
    drag = { id: e.pointerId, x: e.clientX, y: e.clientY, lon: view.lon, lat: view.lat };
  });
  gcv.addEventListener("pointermove", (e) => {
    if (drag?.id !== e.pointerId) return;
    const dx = (e.clientX - drag.x) / App.scale,
      dy = (e.clientY - drag.y) / App.scale;
    if (!drag.moved && Math.hypot(dx, dy) < 3) return; // a click leaves it as it is
    drag.moved = view.user = true;
    view.lon = drag.lon - dx * 0.5;
    view.lat = Math.max(-80, Math.min(80, drag.lat + dy * 0.5));
    drawGlobe(App.state.computed);
  });
  for (const end of ["pointerup", "pointercancel"])
    gcv.addEventListener(end, (e) => {
      if (drag?.id !== e.pointerId) return;
      drag = null;
      drawGlobe(App.state.computed);
    });
  gcv.addEventListener("dblclick", () => {
    view.user = false;
    App.update();
  });

  return {
    draw: drawGlobe,
    /** Turns back to the main place at the next drawing. */
    follow() { view.user = false; },
    get turned() { return view.user; },
    get labels() { return ringPlaced; },
  };
};
