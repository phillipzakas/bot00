/* bot00 EYES: "final" (round 4: the acting of "motion" on the gumdrop of "glow", finished to the reviewers' measurements; the eyes now also keep themselves on the glass).
   Two soft glowing gumdrops on black. No pupils. Each eye is ONE closed outline made of two halves
   that always meet with upright sides: a round dome on top and a flatter base below that a cheek lifts
   from the inner side, drawn with a fat round pen. Lids never cut the shape: a lowering lid is the same dome pressed flatter, a lifting cheek is
   the same base pushed up into one arc, a smile is the same outline bowed into a thick crescent and a
   closed eye is the same outline pressed into one pen line. So no pose and no in-between frame can
   have a corner, and every pose is recognisably the same gumdrop.
   The gaze anchor is light, not ink: a soft brighter core inside the white that slides toward where
   the eyes look, a few frames before the eyes themselves travel.

   GBEyes.draw(ctx, W, H, s, now)   once a frame, after the app has painted black
   GBEyes.fx(name)                  wow, tap, pet, scold, ouch, uhoh, happy, sad, found, whistle, wake
   GBEyes.metrics(W, H)             {ew, eh, cx, cy, sep} */
(function (root) {
  "use strict";
  var PI = Math.PI;
  function nowMs() { return (root && root.performance && root.performance.now) ? root.performance.now() : Date.now(); }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function ss(e, a, b) { var k = clamp((e - a) / (b - a), 0, 1); return k * k * (3 - 2 * k); }
  function pulse(e, a, b, f) { return ss(e, a, a + f) * (1 - ss(e, b - f, b)); }
  function sign(v) { return v < 0 ? -1 : 1; }

  /* the gumdrop: widest point below the middle, round dome above it (NT0), a flatter base (NB0) that the cheek (CK0) lifts from the inner side (CS0);
     H0 makes it 1.23 times as tall as wide on screen */
  var E0 = 0.18, HB0 = 0.82, NT0 = 1.95, NB0 = 2.6, CK0 = 0.2, CS0 = 1, SH0 = 0.1, H0 = 1.11, LEAN = 0.061, PEN = 0.1;
  var GAP = 0.38;                                    // least clear space between the eyes, as a share of one eye's width (asked for: 0.30)

  /* ---------- springs: [frequency rad/s, damping ratio]. Under 1 = overshoot and settle ---------- */
  var EK = ["x", "y", "s", "w", "h", "lt", "nt", "tau", "skew", "hb", "nb", "ck", "bow", "rot", "wn", "cl", "sh", "cs", "pl"];
  var EW = [[21, 0.62], [21, 0.58], [19, 0.5], [22, 0.46], [22, 0.46], [27, 0.72], [15, 0.85], [15, 0.78], [15, 0.8], [20, 0.6], [15, 0.85], [20, 0.62], [17, 0.74], [14, 0.6], [26, 0.5], [30, 0.9], [15, 0.85], [15, 0.85], [15, 0.85]];
  var GK = ["roll", "bright", "warm", "glint", "sep", "stars", "shut", "slp", "lx", "ly", "px", "py", "halo"];
  var GW = [[13, 0.5], [9, 1], [7, 1], [12, 1], [18, 0.62], [22, 1], [24, 1], [4.5, 1], [34, 0.78], [34, 0.78], [15, 0.72], [15, 0.72], [11, 0.9]];
  function resetEye(q) { q.x = 0; q.y = 0; q.s = 1; q.w = 1; q.h = H0; q.lt = 0; q.nt = NT0; q.tau = 0; q.skew = 0; q.hb = HB0; q.nb = NB0; q.ck = CK0; q.bow = 0; q.rot = LEAN; q.wn = 0; q.cl = 0; q.sh = SH0; q.cs = CS0; q.pl = 0; return q; }
  function resetG(g) { g.roll = 0; g.bright = 1; g.warm = 0; g.glint = 0; g.sep = 1; g.stars = 0; g.shut = 0; g.slp = 0; g.lx = 0; g.ly = 0; g.px = 0; g.py = 0; g.halo = 1; return g; }
  function springs(keys, proto) { var o = {}, i; for (i = 0; i < keys.length; i++) o[keys[i]] = { v: proto[keys[i]], vel: 0 }; return o; }
  var TA = resetEye({}), TB = resetEye({}), TG = resetG({});
  var L = springs(EK, TA), R = springs(EK, TA), G = springs(GK, TG);
  function stepSet(sp, tg, keys, spec, dt) {
    var i, s, w, z;
    for (i = 0; i < keys.length; i++) {
      s = sp[keys[i]]; w = spec[i][0]; z = spec[i][1];
      s.vel += (w * w * (tg[keys[i]] - s.v) - 2 * z * w * s.vel) * dt; s.v += s.vel * dt;
    }
  }
  function snapSet(sp, tg, keys) { for (var i = 0; i < keys.length; i++) { sp[keys[i]].v = tg[keys[i]]; sp[keys[i]].vel = 0; } }
  function copyEye(a, b) { for (var i = 0; i < EK.length; i++) b[EK[i]] = a[EK[i]]; }

  var layer = null, lctx = null, lastT = 0, trem = 0, tny = 0;      // tny: 1 on a small display (eye under about 50 px wide), 0 on a phone
  var blink = { t0: -1e9, next: 0, dbl: false };
  var sac = { x: 0, y: 0, roll: 0, next: 0, dir: 0 };
  var fx = { name: "", t0: 0, dur: 0 };
  var ent = { think: -1, look: -1, sneak: -1, doze: -1 };        // when each working state began: their little routines start from the top
  var gz = { x: 0, y: 0, l: 0, useL: false };          // where the eyes look this frame (l: a stronger look than the travel, for the side-eye)
  var zs = [], zfade = 0;
  var SP = [{ x: 0, y: 0, r: 0, rot: 0, a: 0 }, { x: 0, y: 0, r: 0, rot: 0, a: 0 }];   // never more than two twinkles
  var OL = { ex: 0, ey: 0, w: 1, h: 1, r: 1, cl: 0, sc: 1, hx: 0, area: 0, top: 0, bot: 0, x0: 0, x1: 0, y0: 0 }, OR = { ex: 0, ey: 0, w: 1, h: 1, r: 1, cl: 0, sc: 1, hx: 0, area: 0, top: 0, bot: 0, x0: 0, x1: 0, y0: 0 };
  var N = 32, U = [], TY = [], BY = [];
  (function () { for (var i = 0; i <= N; i++) { U.push(-Math.cos(PI * i / N)); TY.push(0); BY.push(0); } U[0] = -1; U[N] = 1; })();
  var KS = [1, 0.965, 0.86, 0.66, 0.4, 0.17, 0], COL = ["", "", "", "", "", "", ""], colKey = "";

  var FX_MS = { wow: 1100, tap: 380, ouch: 2300, uhoh: 1600, happy: 1300, sad: 2200, found: 1950, whistle: 1000, wake: 1000, pet: 1500, scold: 2800 };
  function fire(name) {
    if (!FX_MS[name]) return; fx.name = name; fx.t0 = nowMs(); fx.dur = FX_MS[name]; blink.t0 = -1e9; G.stars.v = 0; G.stars.vel = 0; G.glint.v = 0; G.glint.vel = 0;
    if (name === "wake" && G.shut.v > 0.88) { wakeSoft(L); wakeSoft(R); }
  }
  /* waking from a shut eye: the round shoulders are set while the lids still hide them, so each eye opens straight into a soft pebble and is never a flat-lidded bowl on the way */
  function wakeSoft(E) { E.cl.v = 1; E.cl.vel = 0; E.lt.v = 0.45; E.lt.vel = 0; E.sh.v = WSH; E.pl.v = WPL; E.nt.v = 2.1; E.nb.v = 2; E.ck.v = 0; E.cs.v = 0; E.sh.vel = E.pl.vel = E.nt.vel = E.nb.vel = E.ck.vel = E.cs.vel = 0; }
  var WSH = 0.6, WPL = 0.1, WTOP = 0.6, wkT = 0;      // wkT: 1 while waking, fading out after (so an interrupted wake cannot pop)

  function metrics(W, H) {
    var ew = Math.min(W * 0.25, H * 0.26);
    return { ew: ew, eh: ew * 1.2, cx: W / 2, cy: H * 0.24, sep: ew * 0.69 };
  }

  /* ---------- poses: all of them are settings of the one gumdrop ---------- */
  function gum(q) { q.lt = 0; q.nt = NT0; q.tau = 0; q.skew = 0; q.hb = HB0; q.nb = NB0; q.ck = CK0; q.bow = 0; q.rot = LEAN; q.wn = 0; q.cl = 0; q.sh = SH0; q.cs = CS0; q.pl = 0; q.w = 1; q.h = H0; }
  /* the open smile: eyes stay open and on you; the cheek pushes the whole base up as one deep round arc from one fat round end to the other */
  function smileOpen(q, k) { gum(q); q.h = 1.03; q.lt = 0.045; q.nt = 2.4; q.hb = 0.38; q.nb = 2.2; q.ck = 0.53 + 0.1 * k; q.cs = 0; q.w = 1.18; q.rot = 0.01; }
  /* the peak: the outline bows into a thick crescent with round tips */
  function arcs(q) { gum(q); q.h = 1; q.cs = 0; q.bow = 1; q.w = 1.2; q.rot = 0; }
  /* sorry eyes: the dome wilts from the inner shoulder toward the outer side (inner end up = sad, never the angry V) */
  function droop(q, k) { q.bow = 0; q.cl = 0; q.wn = 0; q.sh = SH0; q.cs = 0; q.pl = 0; q.ck = 0.03; q.hb = HB0; q.nb = 3.2; q.tau = 0.5 * k; q.skew = 0.2 * k; q.lt = 0.1 * k; q.nt = 2.3; q.w = 1; q.h = 0.98; q.rot = LEAN + 0.05 * k; }
  /* a small smooth egg: fear and worry (the tremble does the rest) */
  function egg(q) { gum(q); q.cs = 0; q.nt = 2.1; q.nb = 2.3; q.hb = 0.8; q.ck = 0; q.tau = 0.16; q.h = 1.05; q.w = 0.95; q.rot = 0.085; }
  function shutPose(q) { gum(q); q.h = 1; q.cl = 1; }
  /* heavy with sleep: a low lid over round shoulders, the whole eye sagging toward its outer corner (never inward: that would be cross) */
  function drowsy(q, lt) { q.lt = lt; q.sh = 0.42; q.pl = 0.52; q.nt = 2.1; q.nb = 2; q.ck = 0; q.cs = 0; q.tau = 0.05; q.skew = 0; q.h = 1.02; q.w = 1.04; q.rot = -0.08; }
  function twinkle(i, x, y, r, e, t0, t1) {           // pops in at a readable size, turns slowly, tucks in a little and is gone (never a speck, never a grey ghost)
    if (e < t0 || e > t1) return;
    var k = (e - t0) / 170, o = k >= 1 ? 1 : 1 + 2.2 * Math.pow(k - 1, 3) + 1.2 * Math.pow(k - 1, 2), p = SP[i];
    p.x = x; p.y = y; p.r = r * (0.62 + 0.38 * Math.max(0, o)) * (1 - 0.3 * ss(e, t1 - 80, t1)); p.rot = (e - t0) / 1100; p.a = 1;
  }

  /* ---------- where every value wants to be this frame ---------- */
  function targets(s, t) {
    var a = TA, b = TB, g = TG, i, q, sd, k, e;
    resetEye(a); resetG(g); trem = 0; SP[0].a = 0; SP[1].a = 0;
    var emo = s.emo || "curious", v = clamp(+s.valence || 0, -1, 1), en = s.energy == null ? 0.4 : clamp(+s.energy || 0, 0, 1);
    var sm = 0, peak = 0, sadk = 0, gyBias = 0, doze = 0;

    if (emo === "calm") { a.lt = 0.12; a.nt = 2.05; a.nb = 2.5; a.h = 0.9; a.w = 1.04; a.y = 0.04; a.ck = 0.2; a.rot = 0.045; g.halo = 0.9; }
    else if (emo === "alert") { a.h = 1.19; a.w = 0.92; a.s = 1.04; a.y = -0.07; a.nt = 2.25; a.rot = 0.025; g.bright = 1.08; g.halo = 1.7; }
    else if (emo === "scared") { egg(a); a.s = 0.7; a.y = -0.03; g.sep = 0.86; g.halo = 0.9; trem = 0.012; }
    else if (emo === "sleepy") { drowsy(a, 0.55); a.y = 0.13; g.bright = 0.86; g.halo = 0.7; }
    else if (emo === "tired") { drowsy(a, 0.6); a.rot = -0.11; a.y = 0.15; g.bright = 0.82; g.halo = 0.6; }
    else if (emo === "happy") sm = 0.7;

    if (v < -0.35 && emo !== "happy") {
      sadk = clamp((-v - 0.1) / 0.6, 0.45, 1);
      if (emo !== "scared") {
        a.tau = Math.max(a.tau, 0.5 * sadk); a.skew = 0.2 * sadk; a.lt = Math.max(a.lt, 0.1 * sadk); a.nb = 3.2; a.ck = 0.03; a.cs = 0; a.sh = SH0; a.pl = 0; a.rot = LEAN + 0.05 * sadk;
        a.y += 0.08 + 0.1 * sadk; a.s *= 1 - 0.08 * sadk;
        g.bright = Math.min(g.bright, 1 - 0.12 * sadk); g.warm = -0.6 * sadk; g.halo = Math.min(g.halo, 0.8); gyBias = 0.08 * sadk;
      }
    }
    if (v > 0.55 && emo !== "scared") sm = Math.max(sm, v);
    if (emo === "happy" && v > 0.85) peak = 1;                 // delighted: the only mood that shuts into crescents
    if (peak) {
      arcs(a); a.y = -0.08 - 0.03 * Math.abs(Math.sin(t / 300)); a.s = 1.08; g.warm = 1; g.bright = 1.14; g.halo = 1.3;
    } else if (sm > 0) {
      smileOpen(a, sm); a.y = -0.02 - 0.05 * sm; a.s = 1 + 0.05 * sm; g.warm = 0.3 + 0.5 * sm; g.bright = 1.04 + 0.06 * sm; g.halo = 1.15;
    } else if (!sadk && emo !== "scared") {                     // content: the cheek lifts a little, wider, warmer
      var content = clamp((v - 0.12) / 0.3, 0, 1);
      a.ck += 0.07 * content; a.hb -= 0.08 * content; a.w *= 1 + 0.04 * content; a.s *= 1 + 0.02 * content; a.y -= 0.02 * content; g.warm = 0.3 * content; g.bright += 0.04 * content;
    }
    a.s *= 0.97 + 0.06 * en;
    a.y += 0.025 * Math.sin(t / 1700); a.s *= 1 + 0.008 * Math.sin(t / 1700 + 1);          // breathing
    copyEye(a, b);
    if (emo === "sleepy" || emo === "tired" || s.sleepy) {      // nodding off: the lids sink slowly, the pair sags, then catches itself and re-opens; one eye is heavier
      if (ent.doze < 0) ent.doze = t; e = (t - ent.doze) % 5200; k = ss(e, 300, 3300) * (1 - ss(e, 3300, 3620));
      if (emo !== "sleepy" && emo !== "tired" && !sadk && sm <= 0 && !peak) { drowsy(a, 0.5); drowsy(b, 0.5); }
      k *= 1 + 0.5 * tny;                                       // a small display needs a deeper nod to show it
      a.lt += 0.07 * k; b.lt += 0.07 + 0.09 * k; a.y += 0.05 * k; b.y += 0.05 * k + 0.012; doze = k; if (b.nb < 2.6 && b.sh > 0.3) { b.nb = 2.6; b.hb += 0.03; }      // the heavier eye: a slightly fuller base, so its lower tips stay fat
    } else ent.doze = -1;
    if (peak && !s.closed) { var tw = t % 2000; twinkle(0, -1.5, -0.86, 0.17, tw, 0, 1150); twinkle(1, 1.52, -0.72, 0.14, (tw + 1000) % 2000, 0, 1150); }

    /* gaze: a touch or a person first, else idle glances */
    var gx = sac.x, gy = sac.y;
    gz.useL = false;
    if (s.gaze && s.gaze.w > 0) { var gw = clamp(+s.gaze.w || 0, 0, 1); gx = gx * (1 - gw) + clamp(+s.gaze.x || 0, -0.6, 0.6) * gw; gy = gy * (1 - gw) + clamp(+s.gaze.y || 0, -0.6, 0.6) * gw; }
    g.roll = sac.roll + 0.03 * doze;
    if (s.think) {                                              // "hmm": the pair drifts up to one side; the far eye is a little smaller under a light lid, still clearly an eye
      if (ent.think < 0) ent.think = t; e = t - ent.think;
      var side = Math.floor(e / 3400) % 2 ? 1 : -1;
      gx = 0.3 * side + 0.035 * Math.sin(e / 900); gy = -0.34 + 0.03 * Math.sin(e / 1300); g.roll = 0.06 * side;
      q = side > 0 ? a : b;
      if (!peak) { q.s *= 0.955; q.lt = Math.max(q.lt, sm > 0 ? 0.1 : 0.18); q.tau *= 0.4; q.skew *= 0.4; }                // with the look's own size rule the far eye is about 89% as wide and 72% as tall as the near one
    } else ent.think = -1;
    if (s.looking) {                                            // searching: tall and narrow, a big sweep with a clear dwell at each side
      if (ent.look < 0) ent.look = t; e = (t - ent.look) % 2200;
      gx = 0.45 * (e < 1100 ? lerp(-1, 1, ss(e, 0, 300)) : lerp(1, -1, ss(e, 1100, 1400))); gy = -0.05; g.roll = gx * 0.1;
      if (!peak && sm <= 0) { for (i = 0; i < 2; i++) { q = i ? b : a; q.h *= 1.15; q.w *= 0.85; q.lt = 0; q.tau = 0; q.skew = 0; q.y -= 0.04; q.nt = 2.4; q.rot = 0.02; } g.halo = Math.max(g.halo, 1.25); }
    } else ent.look = -1;
    if (s.sneaky) {                                             // playful side-eye: the gumdrop half-lidded under a soft dome, a shallow smile base, slide, hold, dart
      if (ent.sneak < 0) ent.sneak = t; e = t - ent.sneak;
      if (e < 600) k = ss(e, 0, 600); else { e = (e - 600) % 3400; k = e < 1400 ? 1 : e < 2800 ? -1 : lerp(-1, 1, ss(e, 2800, 3400)); }
      gx = 0.21 * k; gy = 0.02; gz.l = 0.45 * k; gz.useL = true; g.roll = 0.09 * k; g.warm = Math.max(g.warm, 0.35); g.bright = Math.max(g.bright, 1.08); g.halo = 1.1;
      for (i = 0; i < 2; i++) {
        q = i ? b : a; sd = i ? 1 : -1;
        var near = sd * k > 0 ? 1 : 0;                           // a knowing look: a round dome for a lid (no level stretch: that made toast), its top leaning toward the peek; below it a shallow smile on two fat round ends; the eye away from the peek is clearly more shut
        q.bow = 0; q.tau = 0; q.skew = 0; q.lt = near ? 0.13 : 0.33; q.sh = 0.55; q.pl = 0; q.nt = 2.1; q.hb = near ? 0.33 : 0.4; q.nb = 2.1; q.ck = near ? 0.32 : 0.34; q.cs = 0; q.w = 1.06; q.h = 1.03; q.y += near ? 0.01 : 0.04; q.rot = 0.02;
      }
    } else ent.sneak = -1;
    if (s.listen > 0) {                                         // attentive and warm: a little bigger, cheeks up, head on one side; the halo opens to 1.6x and breathes (1.5 to 1.7) (the mic is live)
      k = clamp(+s.listen || 0, 0, 1);
      for (i = 0; i < 2; i++) { q = i ? b : a; q.s *= 1 + 0.045 * k; q.y -= 0.03 * k; if (sm <= 0 && !peak && !sadk) { q.lt *= 1 - k; q.tau *= 1 - k; q.ck += 0.06 * k; q.hb -= 0.05 * k; } }
      g.bright += 0.03 * k; g.warm += 0.3 * k * (g.warm < 0 ? 0.5 : 1); g.halo = lerp(g.halo, 1.6 + 0.2 * tny + 0.1 * Math.sin(t / 430), k); g.roll += (0.075 + 0.03 * tny) * k;      // on a small display: 6 degrees and 1.8x, so it cannot be taken for neutral
    }
    if (s.shake > 0.01) { var sh = clamp(+s.shake || 0, 0, 1); for (i = 0; i < 2; i++) { q = i ? b : a; q.s *= 1 + 0.1 * sh; q.h *= 1 + 0.07 * sh * Math.sin(t / 48 + i); } }
    gz.x = gx; gz.y = gy + gyBias;

    fxApply(a, b, g, t);

    /* the look shapes the eyes: the eye on the looked-at side is the bigger one (one rule, about 11% apart), lids follow the look */
    gx = gz.x; gy = gz.y;
    var ax = Math.min(1, Math.abs(gx) / 0.45), lead, open;
    for (i = 0; i < 2; i++) {
      q = i ? b : a; sd = i ? 1 : -1; lead = clamp(sd * gx / 0.45, -1, 1); open = (1 - q.bow) * (1 - q.cl) * (sm > 0 ? 0.35 : 1);
      q.s *= 1 + 0.055 * lead; q.w *= 1 - 0.04 * ax;
      if (gy > 0) { q.lt += gy * 0.5 * (1 - q.lt) * open; q.nt += gy * 1.4 * open; q.h *= 1 - gy * 0.06; }
      else { q.hb += gy * 0.3 * open; q.h *= 1 - gy * 0.1; }
    }
    g.sep *= 1 - 0.05 * ax;
    g.lx = gz.useL ? gz.l : gx; g.ly = gy; g.px = gx; g.py = gy;

    var asleep = s.closed && !(fx.name === "wow" || fx.name === "wake");
    if (asleep) {
      g.shut = 1; g.slp = 1; g.roll = 0; g.sep = 1; g.lx = g.ly = g.px = g.py = 0; g.halo = 0.6;
      for (i = 0; i < 2; i++) { q = i ? b : a; q.x = 0; q.y = 0; q.s = 1; q.wn = 0; q.tau = 0; q.skew = 0; q.rot = 0.03; }
    }
  }

  /* ---------- one-shot reactions. Each starts with a beat of anticipation, hits its pose through the
     springs (so it overshoots), plays, lets go with a small pop and settles ---------- */
  function fxApply(a, b, g, t) {
    if (!fx.name) return;
    var e = t - fx.t0, n = fx.name, i, q, sd, ph, k, hop;
    if (e < 0 || e >= fx.dur) { fx.name = ""; return; }
    for (i = 0; i < 2; i++) {
      q = i ? b : a; sd = i ? 1 : -1;
      if (n === "wow") {                                         // squash, then a big gumdrop that grows more in height than in width
        if (e < 90) { q.h = Math.min(q.h, 1) * 0.6; q.w *= 1.15; q.y += 0.06; }
        else if (e < 830) { k = Math.exp(-(e - 90) / 330); gum(q); q.rot = 0.03; q.nt = 2.5; q.s = 1.22 + sd * 0.04 * Math.sin(e / 85) * k; q.h = 1.16 + 0.08 * Math.sin(e / 55) * k; q.w = 1 - 0.06 * Math.sin(e / 55) * k; q.y = -0.13; q.x = 0.02 * Math.sin(e / 40) * k; }
      } else if (n === "tap") {                                  // a touched squish: a quick open smile, then a pop
        if (e < 120) { q.h = Math.min(q.h, 1) * 0.64; q.w *= 1.14; q.hb = Math.min(q.hb, 0.24); q.ck = Math.max(q.ck, 0.2); q.cs = 0; q.nt = Math.max(q.nt, 2.5); q.nb = 2.6; q.y += 0.05; }
        else if (e < 240) { q.h *= 1.07; q.w *= 0.97; q.y -= 0.03; }
      } else if (n === "pet") {                                  // dip, melt into thick crescents, rock from side to side, reopen with a pop
        if (e < 110) { q.h = Math.min(q.h, 1) * 0.8; q.w *= 1.08; q.y += 0.08; }
        else if (e < 1180) {
          ph = (e - 110) / 1070; k = Math.sin(ph * PI * 4) * Math.sin(ph * PI);
          arcs(q); q.s = 1.1 + 0.03 * Math.sin(ph * PI * 8); q.x = 0.17 * k; q.y = -0.09 - 0.05 * Math.abs(k);
        } else if (e < 1340) { gum(q); q.s = 1.09; q.h = 1.05 * H0; q.w = 0.98; q.x = 0; q.y = -0.05; }
      } else if (n === "scold") {                                // startled widen, wilt and look away, one glance back up, recover
        if (e < 190) { gum(q); q.rot = 0.03; q.nt = 2.5; q.nb = 3.5; q.ck = 0.055; q.cs = 0; q.h = 1.12; q.w = 1.04; q.s = 1.1; q.y = -0.08; q.x = 0; }
        else if (e < 1450) { droop(q, 1); q.s = 0.75; q.x = 0.006 * Math.sin(e / 42); q.y = 0.05 + 0.07 * ss(e, 300, 1450); }
        else if (e < 2080) { droop(q, 0.45); q.s = 0.92; q.x = 0; q.y = 0.02; }
        else if (e < 2460) {                                   // forgiven slowly: no pop. Eases up to 96% of itself, then settles to full size
          k = ss(e, 2080, 2460); droop(q, 0.45 * (1 - k)); q.nt = lerp(2.3, NT0, k); q.nb = lerp(3.2, NB0, k); q.ck = lerp(0.03, CK0, k); q.cs = CS0 * k; q.h = lerp(0.98, H0, k); q.s = lerp(0.92, 0.96, k); q.x = 0; q.y = 0.02 * (1 - k);
        } else q.s *= lerp(0.96, 1, ss(e, 2460, 2800));
      } else if (n === "ouch") {
        if (e < 700) { shutPose(q); q.wn = e > 50 ? 1 : 0; q.w = 0.9; q.s = 0.96; q.y = e < 130 ? 0.1 : 0; q.x = 0; }
        else if (e < 2080) {
          ph = e / 190 + (i ? PI : 0); gum(q);
          q.h = 1; q.lt = 0.2 + 0.08 * Math.sin(ph); q.sh = 0.7; q.nt = 2; q.nb = 2.1; q.x = Math.cos(ph) * 0.1; q.y = 0.02 + Math.sin(ph) * 0.13; q.s = 0.9 + 0.1 * Math.sin(ph + 0.6);
        } else { q.x += 0.1 * Math.sin((e - 2080) / 28) * (1 - ss(e, 2080, 2300)); }
      } else if (n === "uhoh") {
        if (e < 110) { gum(q); q.h = 1.1; q.s = 1.05; q.y = -0.08; }
        else if (e < 1420) { egg(q); q.s = e < 1100 ? 0.72 : 0.68; q.y = e < 1100 ? 0.03 : 0.1; q.x = 0.01 * Math.sin(e / 38); }
      } else if (n === "happy") {
        if (e < 90) { q.h = Math.min(q.h, 1) * 0.8; q.w *= 1.08; q.y += 0.07; }
        else if (e < 1080) { hop = Math.abs(Math.sin(PI * (e - 90) / 495)); arcs(q); q.s = 1.08; q.x = 0; q.y = -0.06 - 0.16 * hop; q.h = 1 + 0.08 * hop; }
        else if (e < 1210) { gum(q); q.s = 1.07; q.h = 1.04 * H0; q.y = -0.04; }
      } else if (n === "found") {
        if (e < 80) { q.h = Math.min(q.h, 1) * 0.8; q.w *= 1.08; q.y += 0.07; }
        else if (e < 480) { gum(q); q.rot = 0.03; q.nt = 2.5; q.nb = 2.9; q.ck = 0.02; q.cs = 0; q.s = 1.22; q.h = 1.1; q.y = -0.12; q.x = 0; }      // "you found me!": held wide for a real beat
        else if (e < 1670) { hop = Math.abs(Math.sin(PI * (e - 480) / 400)); arcs(q); q.s = 1.14; q.x = 0.06 * Math.sin((e - 480) / 130); q.y = -0.06 - 0.2 * hop; q.h = 1 + 0.1 * hop; }
        else if (e < 1820) { gum(q); q.s = 1.09; q.h = 1.05 * H0; q.w = 0.98; q.x = 0; q.y = -0.05; }
      } else if (n === "sad") {                                  // a sigh: heavy lids, straight down, a slow blink. Dry.
        k = ss(e, 0, 500) * (1 - ss(e, 1900, 2200));
        if (k > 0.02) { droop(q, k); q.lt = 0.26 * k; q.nt = lerp(NT0, 2.8, k); q.nb = lerp(NB0, 2.8, k); q.s = lerp(q.s, 0.94, k); q.y = lerp(q.y, 0.1, k); q.x = lerp(q.x, 0, k); if (e > 1380 && e < 1640) q.cl = 1; }
      } else if (n === "whistle") {
        if (e < 80) { q.h *= 0.85; q.y += 0.05; }
        else if (e < 860) { hop = Math.abs(Math.sin(PI * (e - 80) / 260)); gum(q); q.h = H0 * (1 + 0.07 * hop); q.s = 1.03; q.x = 0; q.y = -0.07 - 0.15 * hop; q.w = 0.97; }      // calling out: three bounces up
      } else if (n === "wake") {                                 // one eye first
        if (e < 90) { shutPose(q); q.h = 0.9; q.w = 1.06; q.y = 0.06; q.x = 0; q.s = 1; q.sh = WSH; q.pl = WPL; q.nt = 2.1; q.nb = 2; q.ck = 0; q.cs = 0; q.lt = i ? 0.5 : 0.4; }
        else if (e < 560) {                                    // drowsy and soft; the second eye follows 150 ms behind. A rounder dome than sleepy (less level lid), shoulders ready before the lids part
          if (i && e < 240) { shutPose(q); q.w = 1.04; q.y = 0.08; q.lt = 0.5; } else { gum(q); drowsy(q, i ? 0.5 : 0.4); q.y = i ? 0.075 : 0.06; }
          q.sh = WSH; q.pl = WPL; q.nt = 2.1; q.nb = 2; q.ck = 0; q.cs = 0; q.x = 0; q.s = 1;
        } else if (e < 800) { k = ss(e, 560, 780); gum(q); q.lt = (i ? 0.5 : 0.4) * (1 - ss(e, 560, 730)); q.h = H0 * (1 + 0.07 * k); q.w = 1 - 0.03 * k; q.s = 1 + 0.02 * k; q.y = 0.06 - 0.11 * k; q.x = 0; }      // a slow stretch, not a startle
      }
    }
    if (n === "wow") { if (e >= 90 && e < 830) { g.bright = 1.15; g.roll = 0; g.sep = 1; g.halo = e < 520 ? 0.6 : 1.3; gz.x = 0; gz.y = 0; gz.useL = false; } }
    else if (n === "tap") { if (e < 240) g.warm = Math.max(g.warm, 0.4); }
    else if (n === "pet") {
      if (e >= 110 && e < 1180) { ph = (e - 110) / 1070; g.roll = 0.17 * Math.sin(ph * PI * 4) * Math.sin(ph * PI); g.warm = 1; g.bright = 1.16; g.sep = 1; g.halo = 1.5; gz.x = 0; gz.y = 0; gz.useL = false; }
      else if (e >= 1180) { g.warm = 0.75; g.bright = 1.1; g.halo = 1.6; }                 // afterglow
      twinkle(0, -1.52, -0.86, 0.19, e, 250, 800); twinkle(1, 1.54, -0.72, 0.15, e, 560, 1120);
    } else if (n === "scold") {
      gz.useL = false; g.roll = 0;
      if (e < 190) { gz.x = 0; gz.y = 0; g.halo = 1.5; g.bright = 1.08; }
      else if (e < 1450) { gz.x = -0.3; gz.y = 0.34; g.bright = 0.88; g.warm = -0.7; g.sep = 0.95; g.halo = 0.7; g.glint = pulse(e, 430, 1430, 200); trem = 0.004; }
      else if (e < 2080) { gz.x = 0; gz.y = -0.12; g.bright = 0.96; g.warm = -0.2; g.halo = 0.9; }      // looks up at you
      else { gz.x = 0; gz.y = 0; g.warm = 0.25; g.halo = 1.2; }
    } else if (n === "ouch") {
      if (e < 700) { g.sep = 0.9; g.roll = 0; g.halo = 0.6; gz.x = 0; gz.y = 0; gz.useL = false; }
      else if (e < 2080) { g.roll = 0.1 * Math.sin(e / 380); g.stars = 1; g.sep = 1; g.bright = 0.92; gz.x = 0.12 * Math.sin(e / 300); gz.y = 0; gz.useL = false; }
    } else if (n === "uhoh") {
      if (e >= 110 && e < 1420) { g.sep = 0.9; g.roll = 0; trem = 0.006; gz.useL = false; gz.x = e < 620 ? -0.1 : e < 1100 ? 0.1 : 0; gz.y = e < 1100 ? 0.04 : 0.14; }
    } else if (n === "happy") {
      if (e >= 90 && e < 1080) { g.warm = 1; g.bright = 1.12; g.roll = 0; g.sep = 1; g.halo = 1.3; gz.x = 0; gz.y = 0; gz.useL = false; }
      else if (e >= 1080) g.warm = 0.6;
    } else if (n === "found") {
      if (e >= 480 && e < 1670) { g.warm = 1; g.bright = 1.18; g.sep = 1; g.halo = 1.5; g.roll = 0.1 * Math.sin((e - 480) / 130); gz.x = 0; gz.y = 0; gz.useL = false; }
      else if (e >= 80 && e < 480) { g.bright = 1.15; g.roll = 0; g.sep = 1; g.halo = 0.6; gz.x = 0; gz.y = 0; gz.useL = false; }
      else if (e >= 1670) { g.warm = 0.75; g.bright = 1.1; g.halo = 1.5; }
      twinkle(0, -1.52, -0.95, 0.2, e, 550, 1130); twinkle(1, 1.54, -0.8, 0.16, e, 870, 1470);
    } else if (n === "sad") {
      k = ss(e, 0, 500) * (1 - ss(e, 1900, 2200)); g.bright = lerp(g.bright, 0.88, k); g.warm = lerp(g.warm, -0.6, k); g.halo = lerp(g.halo, 0.7, k); g.roll *= 1 - k;
      gz.x *= 1 - k; gz.y = lerp(gz.y, 0.3, k); gz.useL = false;
    } else if (n === "whistle") { if (e >= 80 && e < 860) { g.roll = 0; g.sep = 1; gz.x = 0; gz.y = -0.14; gz.useL = false; g.halo = 1.3; } }
    else if (n === "wake") { if (e < 560) { g.roll = e < 90 ? 0 : -0.04; g.bright = 0.9; g.sep = 1; g.halo = 0.7; gz.x = 0; gz.y = 0; gz.useL = false; } else if (e < 800) g.halo = 1.3; }
  }

  /* ---------- idle life: blinks, glances, a curious tilt now and then ---------- */
  function life(s, t) {
    if (root && root.__EYES_LAB && root.__EYES_LAB.noLife) { sac.x = sac.y = sac.roll = 0; return; }
    if (!blink.next) blink.next = t + 1500;
    if (!s.closed && !fx.name && t > blink.next) {
      blink.t0 = t; blink.next = t + (blink.dbl ? 300 : 2400 + Math.random() * 3600); blink.dbl = !blink.dbl && Math.random() < 0.18;
    }
    if (t > sac.next) {                                        // mostly on you; a glance away now and then, and back
      var away = Math.abs(sac.x) > 0.12 || Math.abs(sac.y) > 0.09, big = !away && Math.random() < 0.55;
      if (away) { sac.x = (Math.random() * 2 - 1) * 0.04; sac.y = (Math.random() * 2 - 1) * 0.03; sac.roll = 0; sac.next = t + 1300 + Math.random() * 2200; }
      else if (big) {
        sac.dir = sac.dir ? -sac.dir : sign(Math.random() - 0.5);                              // big glances take turns: left, then right
        sac.x = sac.dir * (0.16 + Math.random() * 0.18); sac.y = (Math.random() * 2 - 1) * 0.14;
        sac.roll = Math.random() < 0.6 ? sign(sac.x) * (0.04 + Math.random() * 0.04) : 0;            // head on one side: curious
        sac.next = t + 800 + Math.random() * 1400;
      } else { sac.x = (Math.random() * 2 - 1) * 0.09; sac.y = (Math.random() * 2 - 1) * 0.05; sac.roll = Math.random() < 0.25 ? sign(Math.random() - 0.5) * 0.05 : 0; sac.next = t + 900 + Math.random() * 1500; }
      if ((big || away) && !s.closed && !fx.name && Math.random() < 0.45 && t - blink.t0 > 600) blink.t0 = t;   // eyes blink as they turn
    }
  }
  /* a blink: shut in 70 ms, held for 30, open over 170 with a small overshoot. 1 = shut */
  function blinkC(t) {
    var e = t - blink.t0, k;
    if (e < 0 || e > 270) return 0;
    if (e < 70) { k = e / 70; return k * k; }
    if (e < 100) return 1;
    k = (e - 100) / 170 - 1;
    return -(2.1 * k * k * k + 1.1 * k * k);
  }

  /* ---------- drawing ---------- */
  /* where one eye sits and how big it is this frame (before the two are kept apart) */
  function layout(o, E, sd, m, t, s, cl) {
    var sc = Math.max(0.2, E.s.v);
    var st = clamp(Math.abs(E.y.vel) * 0.04 - Math.abs(E.x.vel) * 0.025, -0.1, 0.12);     // stretch along the move
    var w = m.ew * Math.max(0.3, E.w.v) * sc * (1 - 0.6 * st), h = m.eh * Math.max(0.1, E.h.v) * sc * (1 + st);
    var slp = clamp(G.slp.v, 0, 1), f = clamp(E.bow.v, 0, 1), own = clamp(E.cl.v, 0, 1);
    if (own > cl) cl = own;
    cl *= 1 - f * (1 - slp);
    var ex = sd * m.sep * G.sep.v + (E.x.v + G.px.v * 1.45) * m.ew, ey = (E.y.v + G.py.v) * m.eh;
    if (cl > 0) { w *= 1 + 0.07 * cl; ey += 0.03 * cl * m.eh; }          // closing: the eye squashes a little wider
    else if (cl < 0) { h *= 1 - cl * 0.5; w *= 1 + cl * 0.3; }           // reopening: a small pop
    ey += (0.1 + 0.03 * Math.sin(t / 900)) * slp * m.eh; w *= 1 + 0.06 * slp;
    if (s.shake > 0.01) { var jit = clamp(+s.shake || 0, 0, 1) * m.ew * 0.1; ex += Math.sin(t * 0.07 + sd) * jit; ey += Math.cos(t * 0.06 + sd * 2) * jit; }
    if (trem) { ex += Math.sin(t / 28 + sd) * trem * m.ew; ey += Math.cos(t / 23 + sd) * trem * 0.6 * m.eh; }
    o.ex = ex; o.ey = ey; o.w = w; o.h = h; o.cl = cl; o.sc = sc;
    o.r = Math.min(PEN * m.ew * clamp(sc, 0.6, 1.12) * (1 - 0.26 * Math.max(cl, 0)), w * 0.46, h * 0.46);
    o.hx = w / 2 + h * 0.35 * Math.abs(Math.sin(E.rot.v));               // half-width along the line between the eyes
  }
  /* never fused: at least GAP of an eye's width stays clear between the two, in every frame; then keep the pair on the glass */
  function spacing(a, b, m, W) {
    var need = GAP * Math.max(a.w, b.w), gap = (b.ex - b.hx) - (a.ex + a.hx), d, lim;
    if (gap < need) { d = (need - gap) / 2; a.ex -= d; b.ex += d; }
    lim = W / 2 - m.ew * 0.05;
    d = 0;
    if (b.ex + b.hx > lim) d = lim - (b.ex + b.hx);
    if (a.ex - a.hx + d < -lim) d = (-lim - (a.ex - a.hx) + d) * 0.5;
    a.ex += d; b.ex += d;
    lim = m.cy - m.ew * 0.1;
    if (a.ey - a.h / 2 < -lim) a.ey = a.h / 2 - lim;
    if (b.ey - b.h / 2 < -lim) b.ey = b.h / 2 - lim;
  }

  /* the outline of one eye this frame, in the eye's own frame: fills TY and BY (and SQ for the squeezed > <). Used twice a frame: once to learn how far the eye reaches, once to paint it */
  var SQ = { on: 0, vx: 0, tx: 0, oy: 0, my: 0 }, sA = 0, sB = 0, sCl = 0, sF = 0, sTmin = 0, sBmax = 0;
  function shape(o, E, sd, lx) {
    var r = o.r, A = Math.max(o.w / 2 - r, 1), B = Math.max(o.h / 2 - r, 1), cl = o.cl > 0 ? o.cl : 0;
    var slp = clamp(G.slp.v, 0, 1);
    sA = A; sB = B; sCl = cl; sF = 0; sTmin = 0; sBmax = 0;
    o.area = 0; o.top = 0; o.bot = 0;

    var wn = clamp(E.wn.v, 0, 1.2);
    SQ.on = 0;
    if (wn > 0.08 && cl > 0.8) {                                // ouch: the shut line folds into a squeezed  > <
      SQ.on = 1; SQ.vx = -sd * A * 0.62; SQ.tx = sd * A * 0.8; SQ.oy = A * 0.62 * wn; SQ.my = 0.3 * B;
      return;
    }

    var lt = clamp(E.lt.v, 0, 1), nt = clamp(E.nt.v, 1.8, 5), tau = clamp(E.tau.v, -0.2, 0.7) * sd;
    var hb = clamp(E.hb.v, 0.04, 1), nb = clamp(E.nb.v, 1.8, 6), f = clamp(E.bow.v, 0, 1);
    var sh = clamp(E.sh.v, 0.06, 0.8), cs = -sd * clamp(E.cs.v, -1.2, 1.2), pl = clamp(E.pl.v, 0, 0.8), ipl = 1 / (1 - pl);
    // sh: least dome height, so a low lid keeps round shoulders; pl: a level stretch in the middle of the lid; cs: the cheek pushes up from the inner side
    var kk = clamp(-sd * E.skew.v + lx * 0.45 * (1 - f), -0.45, 0.45);      // the dome's top leans to the inner side when sorry, and toward the look
    var apex = -1 + 2 * lt, eq = E0, base = E0 + hb;
    if (apex > eq - sh) eq = apex + sh;                                    // a lid lower than the widest point takes the widest point down with it
    if (eq > base - 0.06) eq = base - 0.06;
    var HT = Math.max(eq - apex, 0.02), HB = base - eq, ck = clamp(E.ck.v, 0, HB + 0.5 * HT);
    var low = clamp((HT + HB) / 1.2, 0.3, 1); tau *= low; kk *= low;          // a short eye cannot carry a steep wilt: keep it a pebble, never a wedge
    var it = 1 / nt, ib = 1 / nb, sag = 0.1 + 0.3 * slp, eC = 0.4;
    var clT = cl * (1 - WTOP * wkT * (1 - cl));                            // waking: the dome leaves the shut line a little before the base does, so a half-open eye is a low dome, never a bowl
    var i, u, au, u2, ue, top, bot, bw, C, tmin = 1e9, bmax = -1e9, area = 0, px = 0, pt = 0, pb = 0;
    for (i = 0; i <= N; i++) {
      u = U[i]; au = u < 0 ? -u : u; u2 = u * u;
      ue = u - kk * (1 - u2); if (ue < 0) ue = -ue; if (ue > 1) ue = 1;
      if (pl > 0.005) ue = ue <= pl ? 0 : (ue - pl) * ipl;
      top = eq - HT * (ue >= 1 ? 0 : Math.pow(1 - Math.pow(ue, nt), it)) * (1 - tau * u);          // the dome
      bot = eq + HB * (au >= 1 ? 0 : Math.pow(1 - Math.pow(au, nb), ib)) - ck * (1 - u2) * (1 + cs * u);   // the base, lifted by one cheek arc
      if (f > 0) {                                                                                   // the crescent: a round bow, fat in the middle, blunt round tips
        bw = -0.66 + 2.3 * (1 - Math.sqrt(1 - 0.6 * u2));
        top = top + (bw - top) * f; bot = bot + (bw + 0.33 * (1 - 0.72 * u2) - bot) * f;
      }
      if (cl > 0) { C = eC + sag * (0.4 - u2); top += (C - top) * clT; bot += (C - bot) * cl; }      // shutting: both edges melt into one line
      if (bot < top) top = bot = (top + bot) * 0.5;
      top *= B; bot *= B;
      if (top < tmin) tmin = top; if (bot > bmax) bmax = bot;
      if (i) area += (U[i] * A - px) * ((bot - top) + (pb - pt)) * 0.5;
      px = U[i] * A; pt = top; pb = bot; TY[i] = top; BY[i] = bot;
    }
    o.area = area + 2 * r * (2 * A + (bmax - tmin)) * 0.92 + PI * r * r;     // inner shape plus the pen around it (close enough to compare poses)
    o.top = tmin - r; o.bot = bmax + r;
    sF = f; sTmin = tmin; sBmax = bmax;
  }

  /* how far one eye's outline reaches, pen included, measured from the pair's centre on the glass (the pair's roll and the eye's own lean applied) */
  function reach(o, E, sd, lx, roll) {
    shape(o, E, sd, lx);
    var an = roll - sd * E.rot.v, co = Math.cos(an), si = Math.sin(an), cr = Math.cos(roll), sr = Math.sin(roll);
    var ox = o.ex * cr - o.ey * sr, oy = o.ex * sr + o.ey * cr, x0 = 1e9, x1 = -1e9, y0 = 1e9, i, x, X, Y;
    if (SQ.on) {
      for (i = 0; i < 3; i++) { x = i === 1 ? SQ.vx : SQ.tx; Y = SQ.my + (i - 1) * SQ.oy; X = x * co - Y * si; Y = x * si + Y * co; if (X < x0) x0 = X; if (X > x1) x1 = X; if (Y < y0) y0 = Y; }
    } else {
      for (i = 0; i <= N; i++) {
        x = U[i] * sA;
        X = x * co - TY[i] * si; Y = x * si + TY[i] * co; if (X < x0) x0 = X; if (X > x1) x1 = X; if (Y < y0) y0 = Y;
        X = x * co - BY[i] * si; Y = x * si + BY[i] * co; if (X < x0) x0 = X; if (X > x1) x1 = X; if (Y < y0) y0 = Y;
      }
    }
    o.x0 = ox + x0 - o.r; o.x1 = ox + x1 + o.r; o.y0 = oy + y0 - o.r;
  }
  /* room left before a margin, made soft: with more than k to spare nothing changes; with less, the pair is eased back and never crosses (it stops travelling, it does not bounce) */
  function ease(d, k) { return d >= k ? d : k * Math.exp((d - k) / k); }

  function paint(c, o, E, sd, m, t, lx, ly, flat, glint) {
    var r = o.r, i;
    c.save(); c.translate(o.ex, o.ey); c.rotate(-sd * E.rot.v);
    c.lineWidth = 2 * r; c.lineJoin = "round"; c.lineCap = "round";
    shape(o, E, sd, lx);
    if (SQ.on) {
      c.lineWidth = 2 * r; c.strokeStyle = COL[2];
      c.beginPath(); c.moveTo(SQ.tx, SQ.my - SQ.oy); c.lineTo(SQ.vx, SQ.my); c.lineTo(SQ.tx, SQ.my + SQ.oy); c.stroke(); c.restore(); return;
    }
    var A = sA, B = sB, cl = sCl, f = sF, tmin = sTmin, bmax = sBmax, d;

    /* the gaze anchor: a broad soft core of brighter light that sits toward the look. Light only: no dark, no dot, no edge */
    var cyv = (tmin + bmax) * 0.5, hv = (bmax - tmin) * 0.5 + r, wv = A + r;
    var gcx = clamp(lx * 0.72, -0.36, 0.36) * wv * (1 - 0.5 * f), gcy = cyv + (clamp(ly * 0.72, -0.36, 0.36) - 0.06) * hv;
    var R1 = (0.8 + 0.3 * flat) * m.ew * clamp(o.sc, 0.6, 1.3);
    var grad = c.createRadialGradient(gcx, gcy, 0, gcx, gcy, R1);
    for (i = 0; i < 7; i++) grad.addColorStop(i / 6, COL[i]);
    c.fillStyle = grad; c.strokeStyle = grad;
    c.beginPath(); c.moveTo(U[0] * A, TY[0]);
    for (i = 1; i <= N; i++) c.lineTo(U[i] * A, TY[i]);
    for (i = N; i >= 0; i--) c.lineTo(U[i] * A, BY[i]);
    c.closePath(); c.fill(); c.stroke();

    if (glint > 0.03 && bmax - tmin > B * 0.5 && f < 0.3 && cl < 0.3) {       // told off: one thin short glint hugging the lower rim: a moist shine, not a tear; gone in a second
      var u0 = -sd * 0.08 + 0.07 * Math.sin(t / 240), span = 0.4, th = 0.043 * o.h * glint, i0 = -1, i1 = -1, d;
      for (i = 0; i <= N; i++) { d = (U[i] - u0) / span; if (d > -1 && d < 1) { if (i0 < 0) i0 = i; i1 = i; } }
      if (i1 > i0) {
        c.fillStyle = "rgba(255,255,255," + (0.95 * glint).toFixed(3) + ")";
        c.beginPath();
        for (i = i0; i <= i1; i++) { if (i === i0) c.moveTo(U[i] * A, BY[i] + 0.5 * r); else c.lineTo(U[i] * A, BY[i] + 0.5 * r); }
        for (i = i1; i >= i0; i--) { d = (U[i] - u0) / span; c.lineTo(U[i] * A, BY[i] + 0.5 * r - th * (1 - d * d)); }
        c.closePath(); c.fill();
      }
    }
    c.restore();
  }

  /* twinkles, dizzy stars and z's stay wholly on the glass: a point given in the pair's frame is pulled back inside the left, right and top edges (result in KP.ox, KP.oy) */
  var KP = { x: 0, y: 0, c: 1, s: 0, W: 0, pad: 0, ox: 0, oy: 0 };
  function keep(x, y, rad) {
    var X = KP.x + x * KP.c - y * KP.s, Y = KP.y + x * KP.s + y * KP.c, lo = rad + KP.pad;
    if (X < lo) X = lo; else if (X > KP.W - lo) X = KP.W - lo;
    if (Y < lo) Y = lo;
    X -= KP.x; Y -= KP.y; KP.ox = X * KP.c + Y * KP.s; KP.oy = Y * KP.c - X * KP.s;
  }

  /* a soft four-point twinkle: round tips, same pen feel as the eyes */
  function star(c, x, y, r, rot) {
    c.save(); c.translate(x, y); c.rotate(rot);
    var k = r * 0.2, w = r * 0.72, rr = r * 0.9;
    c.lineWidth = r * 0.2; c.lineJoin = "round";
    c.beginPath(); c.moveTo(0, -rr); c.quadraticCurveTo(k, -k, w, 0); c.quadraticCurveTo(k, k, 0, rr);
    c.quadraticCurveTo(-k, k, -w, 0); c.quadraticCurveTo(-k, -k, 0, -rr); c.closePath(); c.fill(); c.stroke(); c.restore();
  }

  function shade(lum, warm, cool) {
    var r = 255, gg = 255, b = 255;
    if (warm > 0) { gg -= 10 * warm; b -= 22 * warm; cool *= 1 - Math.min(1, warm); } else { r += 17 * warm; gg += 6 * warm; }      // warm = white with a hint of peach, rim included (never cream, never olive)
    r *= 1 - 0.035 * cool; gg *= 1 - 0.015 * cool;
    return "rgb(" + Math.round(r * lum) + "," + Math.round(gg * lum) + "," + Math.round(Math.min(255, b * lum)) + ")";
  }
  function colours(bright, warm, flat, slp) {
    var lc = clamp(0.5 + 0.5 * bright, 0.8, 1), lift = clamp((bright - 1) / 0.16, 0, 1);
    var base = Math.min(0.97, 0.77 + 0.09 * lift + 0.16 * Math.max(warm, 0)), lr = lc * (base + (0.97 - base) * flat), floor = lerp(0.79, 0.6, slp), i, key;      // warm states glow to the edge: a happy eye is never dimmer than a neutral one
    if (lr < floor) lr = floor; if (lc < lr) lc = lr;
    key = Math.round(lc * 250) + "," + Math.round(lr * 250) + "," + Math.round(warm * 60);
    if (key === colKey) return;
    colKey = key;
    for (i = 0; i < 7; i++) COL[i] = shade(lr + (lc - lr) * KS[i], warm, 1 - KS[i]);
  }

  function draw(ctx, W, H, s, now) {
    if (!ctx || !W || !H) return;
    s = s || {}; var t = now == null ? nowMs() : now;
    var first = !lastT, dt = first ? 16.7 : clamp(t - lastT, 0, 100); lastT = t;
    var m = metrics(W, H);
    tny = clamp((54 - m.ew) / 6, 0, 1);
    life(s, t);
    targets(s, t);
    wkT = fx.name === "wake" ? 1 : Math.max(0, wkT - dt / 120);
    if (first) { snapSet(L, TA, EK); snapSet(R, TB, EK); snapSet(G, TG, GK); }
    else {
      var n = Math.max(1, Math.ceil(dt / 8.4)), h = dt / n / 1000, i;
      for (i = 0; i < n; i++) { stepSet(L, TA, EK, EW, h); stepSet(R, TB, EK, EW, h); stepSet(G, TG, GK, GW, h); }
    }
    var dpr = (ctx.getTransform && ctx.getTransform().a) || 1;
    if (!layer && root && root.document) { layer = root.document.createElement("canvas"); lctx = layer.getContext("2d"); }
    if (!layer) return;
    var c = lctx;
    var by = Math.round(Math.max(0, m.cy - m.eh * 2.1) * dpr), pw = Math.ceil(W * dpr), ph = Math.ceil(Math.min(H, m.cy + m.eh * 2.1) * dpr) - by;
    if (layer.width !== pw || layer.height !== ph) { layer.width = pw; layer.height = ph; }
    c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, pw, ph);
    var dx = m.ew * 0.0213 * Math.sin(t / 7300), dy = m.ew * 0.016 * Math.sin(t / 9100 + 1);                   // slow drift so a held pose never sits on the same pixels
    if (m.ew < 45) dx = Math.round((m.cx + dx) * dpr) / dpr - m.cx;                                            // small display: the pair's centre line sits on a whole pixel, so the two eyes are drawn the same width

    var bright = G.bright.v, warm = clamp(G.warm.v, -1, 1), slp = clamp(G.slp.v, 0, 1);
    bright *= 1 - 0.22 * slp;
    var roll = G.roll.v;
    if (Math.abs(roll) <= 0.001) roll = 0;
    var shut = clamp(G.shut.v / 0.88, 0, 1), bl = blinkC(t), cl = shut > bl ? shut : bl;
    layout(OL, L, -1, m, t, s, cl); layout(OR, R, 1, m, t, s, cl);
    spacing(OL, OR, m, W);
    var lx = clamp(G.lx.v, -0.6, 0.6), ly = clamp(G.ly.v, -0.6, 0.6), glint = clamp(G.glint.v, 0, 1);

    /* stay on the glass: measure where the two outlines really reach this frame (pose, slide, gaze, roll, drift) and ease the pair back so that no part of an eye
       comes within 3% of the screen width of the left, right or top edge. Only the pair's place changes: size, pose and the sliding gaze core are untouched,
       and with room to spare nothing moves at all */
    reach(OL, L, -1, lx, roll); reach(OR, R, 1, lx, roll);
    var mg = 0.03 * W, kn = 0.04 * m.ew, gx0 = m.cx + dx, gy0 = m.cy + dy;
    var dl = gx0 + Math.min(OL.x0, OR.x0) - mg, dr = W - mg - (gx0 + Math.max(OL.x1, OR.x1)), dt2 = gy0 + Math.min(OL.y0, OR.y0) - mg;
    var sft = (ease(dl, kn) - dl) - (ease(dr, kn) - dr);
    gx0 += sft + ((dr - dl) * 0.5 - sft) * clamp((2 * kn - dl - dr) / kn, 0, 1);      // (should the pair ever be as wide as the glass, it glides to the middle)
    gy0 += ease(dt2, kn) - dt2;
    KP.x = gx0; KP.y = gy0; KP.c = Math.cos(roll); KP.s = Math.sin(roll); KP.W = W; KP.pad = 0.012 * W;
    c.setTransform(dpr, 0, 0, dpr, gx0 * dpr, gy0 * dpr - by);
    if (roll) c.rotate(roll);

    var flat = Math.max(clamp((L.bow.v + R.bow.v) * 0.5, 0, 1), Math.max(OL.cl, 0) * 0.8);
    colours(bright, warm, flat, slp);
    paint(c, OL, L, -1, m, t, lx, ly, flat, glint);
    paint(c, OR, R, 1, m, t, lx, ly, flat, glint);

    var i2, p, ym = (OL.ey + OR.ey) * 0.5, xm = (OL.ex + OR.ex) * 0.5;
    c.fillStyle = c.strokeStyle = shade(1, warm * 0.5, 0);
    for (i2 = 0; i2 < SP.length; i2++) { p = SP[i2]; if (p.a > 0.5) { keep(xm + p.x * m.ew, ym + p.y * m.eh, p.r * m.ew); star(c, KP.ox, KP.oy, p.r * m.ew, p.rot); } }
    var stv = clamp(G.stars.v, 0, 1);
    if (stv > 0.5) {                                           // dizzy: stars circle overhead (three, or two on a small screen), never specks
      var ns = m.ew < 45 ? 2 : 3;
      for (i2 = 0; i2 < ns; i2++) {
        var an = t / 260 + i2 * PI * 2 / ns, dz = 0.5 + 0.5 * Math.sin(an);
        var sr2 = Math.max(6, m.ew * (0.13 + 0.035 * dz) * (0.7 + 0.3 * stv));
        keep(xm + Math.cos(an) * m.ew * 0.95, ym - m.eh * 0.98 + Math.sin(an) * m.ew * 0.16, sr2); star(c, KP.ox, KP.oy, sr2, 0.3 * Math.sin(an * 0.5 + i2 * 2));
      }
    }
    c.globalAlpha = 1;
    if (s.closed && s.zzz && m.ew >= 45) { zfade = 1; if (!zs.length || t - zs[zs.length - 1].t0 > 1800) zs.push({ t0: t }); }
    else if (zs.length) { zfade -= dt / 280; if (zfade <= 0) zs.length = 0; }                 // awake: the z's are gone in a blink
    while (zs.length && t - zs[0].t0 >= 3600) zs.shift();
    if (zs.length) {                                           // z's drawn with the same round pen, rising from the outer corner of the eye
      c.strokeStyle = shade(0.9, -0.2, 0); c.lineJoin = "round"; c.lineCap = "round";
      for (i2 = 0; i2 < zs.length; i2++) {
        var zp = (t - zs[i2].t0) / 3600, zk = ss(zp, 0, 0.09) * (1 - ss(zp, 0.88, 1)), zz = m.ew * (0.075 + zp * 0.075) * zk;
        if (zk < 0.5) continue;                                 // a z is drawn clearly or not at all: it pops in and out by size, never as a faint ghost
        var zx = OR.ex + m.ew * (0.5 + zp * 0.36) + Math.sin(zp * 6) * m.ew * 0.05, zy = OR.ey - m.eh * (0.2 + zp * 0.72);
        keep(zx, zy, zz * 1.45); zx = KP.ox; zy = KP.oy;
        c.globalAlpha = 0.9 * clamp(zfade, 0, 1); c.lineWidth = zz * 0.62;
        c.beginPath(); c.moveTo(zx - zz, zy - zz); c.lineTo(zx + zz, zy - zz); c.lineTo(zx - zz, zy + zz); c.lineTo(zx + zz, zy + zz); c.stroke();
      }
      c.globalAlpha = 1;
    }

    /* one glow pass over the band the eyes live in. Its size is a signal: bigger when alert or listening, cut while it pops */
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
    var hl = clamp(G.halo.v, 0.1, 3.2), ga = clamp(0.36 + 0.16 * hl, 0.3, 0.85) * clamp(0.5 + 0.5 * bright, 0.6, 1);
    ctx.shadowColor = warm > 0 ? "rgba(255," + Math.round(246 - 14 * warm) + "," + Math.round(238 - 40 * warm) + "," + ga.toFixed(3) + ")" : "rgba(" + Math.round(235 + 40 * warm) + "," + Math.round(242 + 20 * warm) + ",255," + ga.toFixed(3) + ")";
    ctx.shadowBlur = m.ew * 0.09 * dpr * hl;
    ctx.drawImage(layer, 0, by); ctx.restore();
  }

  var api = { draw: draw, fx: fire, metrics: metrics, _state: function () { return { L: L, R: R, G: G, fx: fx, OL: OL, OR: OR, SP: SP }; } };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (root) root.GBEyes = api;
})(typeof window === "undefined" ? null : window);
