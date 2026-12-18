/* bot00 DROID — original synthesized droid beeps and whistles, plus the reactions that use them.
   Every sound is made live with Web Audio oscillators (no recordings), a little different each time.

   GBDroid.init(hooks)   hooks: { ctx(), out(), muted(), guard(ms), eyes(name), caption(text),
                                  awake(), speaking(), active() }
   GBDroid.play(name)    tap, chatter, happy, sad, wow, error, uhoh, sleep, snore, wake, whistle,
                         found, question, alarm, purr, trill
   GBDroid.mood(emotion, valence)   happy / sad / uh-oh beeps when the brain's mood turns
   GBDroid.trouble()     uh-oh
   GBDroid.poke()        the person did something: resets the 60 s sleep timer (and wakes it)
   GBDroid.hideSeek.start() / .stop()
   Reactions it runs itself: shake = "wow!!!", dropped (free fall) = error + dizzy eyes,
   60 s with nobody using it or battery under 15 % = sleep sounds,
   hide-and-seek = a whistle at 90, 120, 150 s and every 30 s after, until it is picked up. */
(function (root) {
  "use strict";
  var H = {}, lastPlay = 0, lastName = "", busyUntil = 0;
  var SLEEP_AFTER_MS = 60000, LOW_BATTERY = 0.15;

  function now() { return Date.now(); }
  function call(name) { try { return H[name] ? H[name].apply(null, [].slice.call(arguments, 1)) : undefined; } catch (e) { return undefined; } }
  function rnd(a, b) { return a + Math.random() * (b - a); }

  /* ---------------- synth ---------------- */
  var bus = null, busCtx = null;
  function out(ac) {
    if (bus && busCtx === ac) return bus;
    var lp = ac.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 5200; lp.Q.value = 0.4;
    var dest = call("out") || ac.destination; lp.connect(dest); bus = lp; busCtx = ac; return bus;
  }
  // one tone: frequencies [[time offset, hz], ...] glide exponentially between points
  function tone(ac, t, pts, dur, type, vol, vib) {
    var o = ac.createOscillator(), g = ac.createGain();
    o.type = type || "sine";
    o.frequency.setValueAtTime(pts[0][1], t);
    for (var i = 1; i < pts.length; i++) o.frequency.exponentialRampToValueAtTime(Math.max(40, pts[i][1]), t + pts[i][0]);
    if (vib) { var l = ac.createOscillator(), lg = ac.createGain(); l.frequency.value = vib[0]; lg.gain.value = vib[1]; l.connect(lg); lg.connect(o.frequency); l.start(t); l.stop(t + dur + 0.02); }
    var v = vol == null ? 0.12 : vol, a = Math.min(0.012, dur / 4);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(v, t + a);
    g.gain.setValueAtTime(v, t + Math.max(a, dur - 0.03)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g); g.connect(out(ac)); o.start(t); o.stop(t + dur + 0.02);
    return t + dur;
  }
  function beep(ac, t, f, dur, type, vol) { return tone(ac, t, [[0, f], [dur, f * rnd(0.97, 1.03)]], dur, type, vol); }
  function buzz(ac, t, f0, f1, dur, vol) {               // a grumbly droid raspberry
    var o = ac.createOscillator(), g = ac.createGain(), l = ac.createOscillator(), lg = ac.createGain();
    o.type = "sawtooth"; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur);
    l.type = "square"; l.frequency.value = 38; lg.gain.value = f0 * 0.35; l.connect(lg); lg.connect(o.frequency);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol || 0.08, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g); g.connect(out(ac)); o.start(t); l.start(t); o.stop(t + dur + 0.02); l.stop(t + dur + 0.02);
    return t + dur;
  }

  var PHRASES = {
    tap: function (ac, t) {                              // quick cheerful chatter
      var n = 2 + (Math.random() * 3 | 0);
      for (var i = 0; i < n; i++) { var f = rnd(1100, 2600); t = Math.random() < 0.3 ? tone(ac, t, [[0, f], [0.06, f * rnd(1.2, 1.6)]], 0.06, "triangle", 0.09) : beep(ac, t, f, rnd(0.035, 0.06), "square", 0.045); t += 0.02; }
      return t;
    },
    chatter: function (ac, t) { for (var i = 0; i < 6; i++) { t = beep(ac, t, rnd(900, 2800), rnd(0.03, 0.05), i % 2 ? "square" : "triangle", 0.05) + 0.015; } return t; },
    trill: function (ac, t) { return tone(ac, t, [[0, 1900], [0.32, 2300]], 0.32, "sine", 0.1, [24, 260]); },
    happy: function (ac, t) {                            // climbing beeps, then a bright trill
      var base = rnd(900, 1100), steps = [1, 1.26, 1.5, 2];
      for (var i = 0; i < steps.length; i++) t = beep(ac, t, base * steps[i], 0.06, "square", 0.05) + 0.025;
      return tone(ac, t, [[0, base * 2.2], [0.28, base * 2.5]], 0.28, "sine", 0.11, [22, 220]);
    },
    sad: function (ac, t) {                              // a slow, falling whistle and a low boop
      t = tone(ac, t, [[0, 950], [0.9, 360]], 0.9, "sine", 0.12, [6, 18]) + 0.08;
      return tone(ac, t, [[0, 300], [0.3, 240]], 0.3, "triangle", 0.1);
    },
    wow: function (ac, t) {                              // wheeee-oo! !!
      t = tone(ac, t, [[0, 520], [0.38, 2700]], 0.38, "sine", 0.13);
      t = tone(ac, t, [[0, 2700], [0.18, 2900]], 0.18, "sine", 0.12, [28, 300]);
      t = tone(ac, t, [[0, 2800], [0.22, 1700]], 0.22, "sine", 0.11) + 0.05;
      t = beep(ac, t, 2400, 0.05, "square", 0.05) + 0.035; t = beep(ac, t, 2400, 0.05, "square", 0.05) + 0.035;
      return beep(ac, t, 2400, 0.05, "square", 0.05);
    },
    error: function (ac, t) {                            // bzzrt! and a falling bwoop-bwoop-bwooo
      t = buzz(ac, t, 220, 90, 0.4, 0.09) + 0.04;
      t = tone(ac, t, [[0, 700], [0.12, 420]], 0.12, "square", 0.05) + 0.03;
      t = tone(ac, t, [[0, 560], [0.12, 330]], 0.12, "square", 0.05) + 0.03;
      return tone(ac, t, [[0, 440], [0.4, 140]], 0.4, "sawtooth", 0.05);
    },
    uhoh: function (ac, t) {                             // uh - oh
      t = tone(ac, t, [[0, 1150], [0.16, 1100]], 0.16, "sine", 0.13) + 0.06;
      return tone(ac, t, [[0, 820], [0.36, 640]], 0.36, "sine", 0.13, [7, 14]);
    },
    question: function (ac, t) { t = beep(ac, t, 900, 0.07, "square", 0.05) + 0.03; return tone(ac, t, [[0, 900], [0.25, 1700]], 0.25, "sine", 0.12); },
    alarm: function (ac, t) { for (var i = 0; i < 4; i++) t = beep(ac, t, i % 2 ? 900 : 620, 0.11, "square", 0.05); return t; },
    purr: function (ac, t) { return tone(ac, t, [[0, 260], [0.6, 300]], 0.6, "triangle", 0.07, [18, 30]); },
    sleep: function (ac, t) {                            // powering down... and three soft pulses
      t = tone(ac, t, [[0, 1500], [1.3, 130]], 1.3, "sine", 0.11, [5, 40]) + 0.15;
      for (var i = 0; i < 3; i++) t = tone(ac, t, [[0, 200 - i * 25], [0.22, 170 - i * 25]], 0.22, "sine", 0.06 - i * 0.015) + 0.18;
      return t;
    },
    snore: function (ac, t) { t = tone(ac, t, [[0, 150], [0.9, 120]], 0.9, "triangle", 0.035, [3, 12]) + 0.3; return tone(ac, t, [[0, 260], [0.5, 380]], 0.5, "sine", 0.025); },
    wake: function (ac, t) { t = tone(ac, t, [[0, 420], [0.3, 1500]], 0.3, "sine", 0.11) + 0.03; return PHRASES.tap(ac, t); },
    whistle: function (ac, t) {                          // a bright two-part whistle, easy to hear across a room
      t = tone(ac, t, [[0, 1500], [0.18, 2900]], 0.18, "sine", 0.22) + 0.07;
      return tone(ac, t, [[0, 2900], [0.12, 3000], [0.42, 1700]], 0.42, "sine", 0.22, [9, 40]);
    },
    found: function (ac, t) { t = PHRASES.wow(ac, t) + 0.1; return PHRASES.happy(ac, t); }
  };

  function play(name) {
    if (!PHRASES[name]) return 0;
    var ac = call("ctx"); if (!ac) return 0;
    if (call("muted")) return 0;
    try { if (ac.state !== "running") ac.resume(); } catch (e) {}
    var t0 = ac.currentTime + 0.02, end;
    try { end = PHRASES[name](ac, t0); } catch (e) { return 0; }
    var ms = Math.round((end - t0) * 1000);
    lastPlay = now(); lastName = name; busyUntil = lastPlay + ms + 150;
    call("guard", ms + 600);                            // the ear ignores its own beeps
    return ms;
  }
  function react(name, eyes, gapMs) {                  // a sound plus its face, not too often
    if (now() - lastPlay < (gapMs || 0)) return false;
    play(name); if (eyes) call("eyes", eyes); return true;
  }

  /* ---------------- moods and trouble ---------------- */
  var moodLast = { happy: 0, sad: 0, uhoh: 0 };
  function mood(emotion, valence) {
    if (hs.on) return;
    var v = +valence || 0, k = emotion === "happy" || v > 0.55 ? "happy" : (v < -0.35 ? "sad" : (emotion === "scared" ? "uhoh" : ""));
    if (!k || now() - moodLast[k] < 20000) return;
    moodLast[k] = now(); react(k, k, 1200);
  }
  function trouble() { if (now() - moodLast.uhoh < 6000) return; moodLast.uhoh = now(); react("uhoh", "uhoh", 800); }

  /* ---------------- sleep: nobody around, or a low battery ---------------- */
  var lastActive = now(), dozing = false, snoreT = 0, battLow = false, battSaidT = 0;
  function poke() {
    lastActive = now();
    if (dozing) { dozing = false; play("wake"); call("eyes", "wake"); }
  }
  function tickSleep() {
    if (!call("awake")) { lastActive = now(); return; }
    if (call("active")) poke();                          // it hears the person: wake up
    else if (call("speaking") && now() > busyUntil) { lastActive = now(); dozing = false; }   // it talks (not its own beeps): eyes open, quietly
    if (hs.on) { lastActive = now(); return; }
    if (!dozing && now() - lastActive > SLEEP_AFTER_MS) { dozing = true; snoreT = now(); play("sleep"); }
    else if (dozing && now() - snoreT > 20000) { snoreT = now(); play("snore"); }
  }
  function watchBattery() {
    try {
      if (!root || !root.navigator || !root.navigator.getBattery) return;
      root.navigator.getBattery().then(function (b) {
        function check() {
          var low = !b.charging && b.level <= LOW_BATTERY;
          if (low && (!battLow || now() - battSaidT > 600000) && call("awake")) { battSaidT = now(); play("sleep"); }
          battLow = low;
        }
        b.addEventListener("levelchange", check); b.addEventListener("chargingchange", check); check();
        setInterval(check, 60000);
      }).catch(function () {});
    } catch (e) {}
  }

  /* ---------------- motion: shake, drop, pick-up ---------------- */
  var mo = { seen: 0, fallN: 0, falling: 0, peaks: [], dropT: 0, shakeT: 0, lin: 0, rot: 0, stillSince: 0 };
  function onMotion(ev) {
    var a = ev.accelerationIncludingGravity; if (!a || a.x == null) return;
    var t = now(), mag = Math.sqrt(a.x * a.x + a.y * a.y + a.z * a.z), lin = Math.abs(mag - 9.81);
    var r = ev.rotationRate || {}, rot = Math.abs(r.alpha || 0) + Math.abs(r.beta || 0) + Math.abs(r.gamma || 0);
    mo.seen = t; mo.lin = lin; mo.rot = rot;
    if (lin > 1.5 || rot > 40) { lastActive = t; if (dozing && lin > 2.5) poke(); }
    if (lin < 0.5 && rot < 12) { if (!mo.stillSince) mo.stillSince = t; } else mo.stillSince = 0;
    if (!call("awake")) return;
    // dropped: near-weightless for a moment, then the bump
    if (mag < 2.2) { mo.fallN++; if (mo.fallN >= 4 && !mo.falling) mo.falling = t; }
    else {
      if (mo.falling && t - mo.dropT > 3000) { mo.dropT = t; mo.falling = 0; mo.peaks = []; play("error"); call("eyes", "ouch"); }
      mo.falling = 0; mo.fallN = 0;
    }
    if (hs.on) { hsMotion(t, lin, rot); return; }
    // shaken: three strong jolts within a second
    if (mag - 9.81 > 9 && !mo.fallN && t - mo.dropT > 2000) {   // hard jolts only: a fall's weightless moment is not a shake
      mo.peaks.push(t); mo.peaks = mo.peaks.filter(function (p) { return t - p < 1000; });
      if (mo.peaks.length >= 3 && t - mo.shakeT > 2500) { mo.shakeT = t; mo.peaks = []; play("wow"); call("eyes", "wow"); }
    }
  }

  /* ---------------- hide-and-seek ---------------- */
  var hs = { on: false, phase: "", t0: 0, next: 90, timer: 0, started: 0 };
  function hsStart() {
    hs.on = true; hs.phase = "placing"; hs.started = now(); hs.t0 = 0; hs.next = 90;
    poke(); play("chatter"); call("eyes", "happy");
    call("caption", "hide-n-seek! hide me, then go. I'll whistle to help them find me.");
    clearInterval(hs.timer); hs.timer = setInterval(hsTick, 250);
  }
  function hsStop(found) {
    if (!hs.on) return; hs.on = false; clearInterval(hs.timer);
    lastActive = now();
    if (found) { play("found"); call("eyes", "found"); call("caption", "you found me!!"); }
  }
  function hsTick() {
    var t = now();
    if (hs.phase === "placing") {
      var noSensor = !mo.seen || t - mo.seen > 2000;
      if ((noSensor && t - hs.started > 4000) || (mo.stillSince && t - mo.stillSince > 4000)) { hs.phase = "hidden"; hs.t0 = t; call("caption", ""); }
      else if (t - hs.started > 120000) { hs.phase = "hidden"; hs.t0 = t; }
      return;
    }
    var s = (t - hs.t0) / 1000;
    if (s >= hs.next) { hs.next += 30; play("whistle"); call("eyes", "whistle"); }
    if (s > 1800) hsStop(false);                         // half an hour: give up quietly
  }
  function hsMotion(t, lin, rot) {
    if (hs.phase === "hidden" && t - hs.t0 > 1500 && (lin > 2.5 || rot > 90)) hsStop(true);
  }

  /* ---------------- wiring ---------------- */
  function init(hooks) {
    H = hooks || {};
    if (!root || !root.addEventListener) return;
    root.addEventListener("devicemotion", onMotion);
    root.addEventListener("pointerdown", function (e) {
      if (hs.on && hs.phase === "hidden") { hsStop(true); return; }
      poke();
    }, true);
    root.addEventListener("keydown", function () { poke(); }, true);
    setInterval(tickSleep, 1000);
    watchBattery();
  }

  var api = {
    init: init, play: play, mood: mood, trouble: trouble, poke: poke,
    busy: function () { return now() < busyUntil; },
    dozing: function () { return dozing; },
    batteryLow: function () { return battLow; },
    hideSeek: { start: hsStart, stop: function () { hsStop(false); }, state: function () { return hs.on ? { phase: hs.phase, seconds: hs.t0 ? Math.round((now() - hs.t0) / 1000) : 0, nextWhistle: hs.next } : null; } },
    PHRASES: Object.keys(PHRASES),
    _test: { onMotion: onMotion, tickSleep: tickSleep, hsTick: hsTick, setSleepAfter: function (ms) { SLEEP_AFTER_MS = ms; }, hs: hs, setLastActive: function (v) { lastActive = v; } }
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (root) root.GBDroid = api;
})(typeof window === "undefined" ? null : window);
