/* bot00 EYES — smooth, expressive companion-bot eyes drawn at full screen resolution.
   Two glowing white shapes on black, with Pixar-style pupils (a dark pupil and two highlights) that
   follow the gaze and grow or shrink with feeling. Every shape value rides a spring, so moves overshoot and settle
   (squash and stretch, anticipation, follow-through) instead of snapping.

   GBEyes.draw(ctx, W, H, s, now)  once a frame, after the pixel layer is copied to the screen.
     s = { emo, valence, energy, think, looking, listen, closed, sleepy, sneaky, shake, gaze:{x,y,w} }
   GBEyes.fx(name)                  a one-shot reaction: wow, tap, ouch, uhoh, happy, sad, found,
                                    whistle, wake
   GBEyes.metrics(W, H)             where the eyes sit (used by the wake screen and tests) */
(function (root) {
  "use strict";
  var KEYS = ["w", "h", "r", "x", "y", "lidTop", "tilt", "lidBot", "s", "p"];   // p = pupil size
  function spring(v) { return { v: v, vel: 0 }; }
  function makeEye() { var e = {}; KEYS.forEach(function (k) { e[k] = spring(k === "w" || k === "h" || k === "s" || k === "p" ? 1 : k === "r" ? 0.4 : 0); }); return e; }
  var L = makeEye(), R = makeEye();
  var layer = null, lctx = null, lastT = 0;
  var blink = { until: 0, next: 0, dbl: false };
  var sac = { x: 0, y: 0, next: 0 };
  var fx = { name: "", t0: 0, dur: 0 };
  var zs = [];   // floating z's while asleep

  var FX_MS = { wow: 1100, tap: 260, ouch: 2300, uhoh: 1600, happy: 1300, sad: 2200, found: 1800, whistle: 1000, wake: 700, pet: 1500, scold: 2600 };
  function fire(name) { if (!FX_MS[name]) return; fx = { name: name, t0: nowMs(), dur: FX_MS[name] }; if (name === "tap") blink.until = 0; }
  function nowMs() { return (root && root.performance && root.performance.now) ? root.performance.now() : Date.now(); }

  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }

  function metrics(W, H) {
    var ew = Math.min(W * 0.25, H * 0.26);           // twice the old eye (12 of 96 px wide)
    return { ew: ew, eh: ew * 1.25, cx: W / 2, cy: H * 0.24, sep: ew * 0.68 };
  }

  /* where each value wants to be this frame */
  function targets(s, t) {
    var a = { w: 1, h: 1, r: 0.4, x: 0, y: 0, lidTop: 0, tilt: 0, lidBot: 0, s: 1, p: 1 }, b;
    var emo = s.emo || "curious", v = +s.valence || 0, e = s.energy == null ? 0.4 : +s.energy;
    if (emo === "calm") { a.h = 0.92; a.lidTop = 0.08; }
    else if (emo === "happy") { a.lidBot = 0.52; a.h = 0.96; a.p = 1.12; }
    else if (emo === "alert") { a.h = 1.12; a.w = 0.96; a.r = 0.46; a.p = 0.82; }
    else if (emo === "scared") { a.w = 0.82; a.h = 0.9; a.tilt = -0.5; a.r = 0.46; a.p = 0.7; }
    else if (emo === "sleepy") { a.lidTop = 0.55; }
    else if (emo === "tired") { a.lidTop = 0.62; a.h = 0.9; }
    if (v < -0.35 && emo !== "happy") { a.tilt = Math.min(a.tilt, -0.55); a.lidTop = Math.max(a.lidTop, 0.16); a.y += 0.12; }
    if (v > 0.55 && emo !== "scared") a.lidBot = Math.max(a.lidBot, 0.3);
    else if (v > 0.15 && emo !== "scared") a.lidBot = Math.max(a.lidBot, 0.12);   // a resting smile when it feels good
    if (v < -0.35) a.p = Math.max(a.p, 1.22);   // sad: big puppy pupils
    a.s = 0.97 + clamp(e, 0, 1) * 0.06;
    a.y += 0.035 * Math.sin(t / 1700);   // breathing bob
    b = JSON.parse(JSON.stringify(a));
    if (emo === "curious") { a.h = 1.08; b.h = 0.94; b.lidTop = 0.14; b.tilt = 0.12; }

    // gaze: touch / person first, else lively idle glances
    var gx = sac.x, gy = sac.y;
    if (s.gaze && s.gaze.w > 0) { gx = gx * (1 - s.gaze.w) + s.gaze.x * s.gaze.w; gy = gy * (1 - s.gaze.w) + s.gaze.y * s.gaze.w; }
    if (s.think) { var side = Math.floor(t / 1100) % 2 ? 1 : -1; gx = 0.38 * side; gy = -0.34; a.lidBot = b.lidBot = Math.max(a.lidBot, 0.14); }
    if (s.looking) { gx = Math.sin(t / 650) * 0.4; gy = 0; a.lidTop = b.lidTop = 0.3; a.lidBot = b.lidBot = 0.2; }
    if (s.sneaky) { gx = Math.sin(t / 1400) * 0.45; gy = 0.05; a.lidTop = b.lidTop = 0.36; a.lidBot = b.lidBot = 0.1; a.tilt = 0.25; b.tilt = 0.25; }
    if (s.listen > 0) { var k = clamp(s.listen, 0, 1); a.s = b.s = a.s + 0.1 * k; a.r = b.r = 0.46; a.p = b.p = Math.max(a.p, 1 + 0.15 * k); if (!a.lidBot) { a.lidTop *= 1 - k; b.lidTop *= 1 - k; } }
    if (s.sleepy) { a.lidTop = Math.max(a.lidTop, 0.45); b.lidTop = Math.max(b.lidTop, 0.45); }
    a.x = b.x = gx; a.y += gy; b.y += gy;

    // one-shot reactions
    var p = fx.name ? (t - fx.t0) / fx.dur : 2;
    if (p >= 0 && p < 1) {
      var n = fx.name;
      if (n === "wow") { [a, b].forEach(function (q) { q.s = 1.2; q.r = 0.5; q.lidTop = 0; q.lidBot = 0; q.tilt = 0; q.h = 1.1; q.y = -0.12; q.p = 0.62; }); }
      else if (n === "tap") { [a, b].forEach(function (q) { q.h = 0.72; q.w = 1.16; q.lidBot = 0.35; q.p = 1.2; }); }
      else if (n === "pet") {   // petted: happy squint, a little wiggle, big soft pupils
        [a, b].forEach(function (q, i) { q.lidBot = 0.58; q.lidTop = 0; q.tilt = 0; q.p = 1.3; q.s = 1.06 + 0.04 * Math.sin(p * Math.PI * 6);
          q.y = -0.12 - 0.08 * Math.abs(Math.sin(p * Math.PI * 3)); q.x = 0.1 * Math.sin(p * Math.PI * 4 + i); }); }
      else if (n === "scold") {   // told off: droop, look down and away, big wet pupils
        [a, b].forEach(function (q) { q.tilt = -0.8; q.lidTop = 0.34; q.lidBot = 0; q.y = 0.36; q.s = 0.88; q.p = 1.35; q.x = -0.22; }); }
      else if (n === "ouch") { if (p > 0.32) { var ang = t / 140; a.x = Math.cos(ang) * 0.3; a.y = Math.sin(ang) * 0.3; b.x = Math.cos(ang + Math.PI) * 0.3; b.y = Math.sin(ang + Math.PI) * 0.3; a.s = b.s = 0.82; a.lidTop = b.lidTop = 0.12; } }
      else if (n === "uhoh") { [a, b].forEach(function (q) { q.s = 0.84; q.tilt = -0.65; q.lidTop = 0.2; q.lidBot = 0; q.y = 0.22; q.p = 0.8; }); a.x = b.x = -0.3; }
      else if (n === "happy" || n === "found") { [a, b].forEach(function (q) { q.lidBot = 0.6; q.lidTop = 0; q.tilt = 0; q.y = -0.18 - 0.12 * Math.abs(Math.sin(p * Math.PI * (n === "found" ? 4 : 2))); q.s = 1.1; q.p = 1.2; }); }
      else if (n === "sad") { [a, b].forEach(function (q) { q.tilt = -0.75; q.lidTop = 0.3; q.lidBot = 0; q.y = 0.28; q.s = 0.9; q.p = 1.3; }); }
      else if (n === "whistle") { [a, b].forEach(function (q) { q.s = 1.15; q.r = 0.5; q.lidTop = 0; }); a.x = b.x = Math.sin(p * Math.PI * 3) * 0.45; }
      else if (n === "wake") { [a, b].forEach(function (q) { q.h = 1.2; q.w = 0.92; q.lidTop = 0; }); }
    } else fx.name = "";

    // closed (asleep, napping, dreaming) and blinks
    var shut = s.closed || (blink.until > t);
    if (shut && !(fx.name === "wow" || fx.name === "wake")) { a.h = b.h = 0.06; a.w = b.w = 1.06; a.lidTop = b.lidTop = 0; a.lidBot = b.lidBot = 0; a.tilt = b.tilt = 0; }
    if (s.closed) { a.y = b.y = 0.1 + 0.03 * Math.sin(t / 900); a.x = b.x = 0; }
    return [a, b];
  }

  function step(eye, tg, steps, soft) {
    var k = soft ? 0.09 : 0.2, d = soft ? 0.78 : 0.7;
    for (var i = 0; i < steps; i++) KEYS.forEach(function (key) {
      var sp = eye[key], kk = (key === "x" || key === "y") ? k * 0.8 : k;
      sp.vel += (tg[key] - sp.v) * kk; sp.vel *= d; sp.v += sp.vel;
    });
  }

  function life(s, t) {
    if (!blink.next) blink.next = t + 1500;
    if (!s.closed && t > blink.next) {
      blink.until = t + 90; blink.next = t + (blink.dbl ? 220 : 2400 + Math.random() * 3600); blink.dbl = !blink.dbl && Math.random() < 0.18;
    }
    if (t > sac.next) {
      var big = Math.random() < 0.3;
      sac.x = big ? (Math.random() * 2 - 1) * 0.4 : sac.x * 0.4 + (Math.random() * 2 - 1) * 0.12;
      sac.y = big ? (Math.random() * 2 - 1) * 0.22 : sac.y * 0.4 + (Math.random() * 2 - 1) * 0.08;
      sac.next = t + 900 + Math.random() * 2600;
    }
  }

  function rr(c, x, y, w, h, r) {
    r = Math.max(0, Math.min(r, w / 2, h / 2));
    c.beginPath(); c.moveTo(x + r, y); c.lineTo(x + w - r, y); c.quadraticCurveTo(x + w, y, x + w, y + r);
    c.lineTo(x + w, y + h - r); c.quadraticCurveTo(x + w, y + h, x + w - r, y + h); c.lineTo(x + r, y + h);
    c.quadraticCurveTo(x, y + h, x, y + h - r); c.lineTo(x, y + r); c.quadraticCurveTo(x, y, x + r, y); c.closePath();
  }

  function drawEye(c, m, e, side, t, s) {
    var sc = Math.max(0.2, e.s.v), w = m.ew * Math.max(0.3, e.w.v) * sc, h = m.eh * Math.max(0.03, e.h.v) * sc;
    var jit = s.shake > 0.01 ? s.shake * m.ew * 0.12 : 0;
    var cx = m.cx + side * m.sep + e.x.v * m.ew * 0.6 + (jit ? Math.sin(t * 0.07 + side) * jit : 0);
    var cy = m.cy + e.y.v * m.eh * 0.5 + (jit ? Math.cos(t * 0.06 + side) * jit : 0);
    if (fx.name === "ouch" && (t - fx.t0) / fx.dur < 0.32) {                 // squeezed  > <  for the bump
      c.strokeStyle = "#fff"; c.lineWidth = m.ew * 0.13; c.lineCap = "round"; c.lineJoin = "round";
      var a = m.ew * 0.36, dir = -side;
      c.beginPath(); c.moveTo(m.cx + side * m.sep - dir * a, cy - a * 0.8); c.lineTo(m.cx + side * m.sep + dir * a, cy); c.lineTo(m.cx + side * m.sep - dir * a, cy + a * 0.8); c.stroke();
      return;
    }
    if (h < m.eh * 0.1) {                                                  // closed: a soft curved line
      c.strokeStyle = "#fff"; c.lineWidth = Math.max(3, m.ew * 0.075); c.lineCap = "round";
      c.beginPath(); c.moveTo(cx - w / 2, cy); c.quadraticCurveTo(cx, cy + (s.closed ? m.eh * 0.16 : 0), cx + w / 2, cy); c.stroke();
      return;
    }
    var x0 = cx - w / 2, y0 = cy - h / 2;
    c.save();
    var rad = Math.min(w, h) * clamp(e.r.v, 0.05, 0.5);
    c.fillStyle = "#fff"; rr(c, x0, y0, w, h, rad); c.fill();
    // pupil: follows the gaze inside the eye, two highlights (Pixar style)
    var pr = Math.min(w, h * 1.1) * 0.3 * clamp(e.p.v, 0.5, 1.5);
    if (h > m.eh * 0.2 && pr > 2) {
      var mx = Math.max(0, w / 2 - pr * 1.05), my = Math.max(0, h / 2 - pr * 1.05);
      var px = cx + clamp(e.x.v / 0.45, -1, 1) * mx * 0.85, py = cy + clamp(e.y.v / 0.4, -1, 1) * my * 0.7 + h * 0.04;
      c.save(); rr(c, x0, y0, w, h, rad); c.clip();
      c.fillStyle = "#0b0c14"; c.beginPath(); c.arc(px, py, pr, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#fff";
      c.beginPath(); c.arc(px - pr * 0.36, py - pr * 0.38, pr * 0.3, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.arc(px + pr * 0.34, py + pr * 0.32, pr * 0.12, 0, Math.PI * 2); c.fill();
      c.restore();
    }
    c.globalCompositeOperation = "destination-out";
    var lt = clamp(e.lidTop.v, 0, 0.95), tl = clamp(e.tilt.v, -1, 1);
    if (lt > 0.01 || Math.abs(tl) > 0.01) {                                // top lid: slanted for cross (+) or sad (-)
      var inner = y0 + h * lt + tl * h * 0.34, outer = y0 + h * lt - tl * h * 0.34;
      var xi = side < 0 ? x0 + w : x0, xo = side < 0 ? x0 : x0 + w, pad = w * 0.2;
      c.beginPath(); c.moveTo(xo + (side < 0 ? -pad : pad), y0 - h); c.lineTo(xi + (side < 0 ? pad : -pad), y0 - h);
      c.lineTo(xi + (side < 0 ? pad : -pad), inner); c.lineTo(xo + (side < 0 ? -pad : pad), outer); c.closePath(); c.fill();
    }
    var lb = clamp(e.lidBot.v, 0, 0.9);
    if (lb > 0.01) {                                                       // happy cheek: an arc that pushes up from below
      c.beginPath(); c.ellipse(cx, y0 + h * (1.55 - lb), w * 0.78, h * 0.62, 0, 0, Math.PI * 2); c.fill();
    }
    c.restore();
  }

  function draw(ctx, W, H, s, now) {
    if (!ctx || !W || !H) return;
    s = s || {}; var t = now == null ? nowMs() : now;
    var dt = lastT ? Math.min(100, Math.max(0, t - lastT)) : 16; lastT = t;
    var steps = Math.max(1, Math.round(dt / 16.7));
    life(s, t);
    var tg = targets(s, t);
    step(L, tg[0], steps, s.closed); step(R, tg[1], steps, s.closed);
    var m = metrics(W, H);
    var dpr = (ctx.getTransform && ctx.getTransform().a) || 1;
    if (!layer && root && root.document) { layer = root.document.createElement("canvas"); lctx = layer.getContext("2d"); }
    if (!layer) return;
    var pw = Math.ceil(W * dpr), ph = Math.ceil(H * dpr);
    if (layer.width !== pw || layer.height !== ph) { layer.width = pw; layer.height = ph; }
    lctx.setTransform(1, 0, 0, 1, 0, 0); lctx.clearRect(0, 0, pw, ph); lctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    drawEye(lctx, m, L, -1, t, s); drawEye(lctx, m, R, 1, t, s);
    // z's drift up while asleep
    if (s.closed && s.zzz) { if (!zs.length || t - zs[zs.length - 1].t0 > 1300) zs.push({ t0: t }); }
    zs = zs.filter(function (z) { return t - z.t0 < 3600; });
    zs.forEach(function (z) {
      var p = (t - z.t0) / 3600; lctx.globalAlpha = Math.sin(p * Math.PI) * 0.9; lctx.fillStyle = "#fff";
      lctx.font = "700 " + Math.round(m.ew * (0.2 + p * 0.22)) + "px system-ui,-apple-system,sans-serif";
      lctx.fillText("z", m.cx + m.sep + m.ew * (0.55 + p * 0.5) + Math.sin(p * 6) * m.ew * 0.08, m.cy - m.eh * (0.2 + p * 1.0));
      lctx.globalAlpha = 1;
    });
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.shadowColor = "rgba(255,255,255,0.55)"; ctx.shadowBlur = m.ew * 0.22 * dpr;
    ctx.drawImage(layer, 0, 0); ctx.restore();
  }

  var api = { draw: draw, fx: fire, metrics: metrics, _state: function () { return { L: L, R: R, fx: fx }; } };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (root) root.GBEyes = api;
})(typeof window === "undefined" ? null : window);
