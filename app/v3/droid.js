/* bot00 DROID — original synthesized droid beeps, whistles and hums, plus the reactions that use them.
   Every sound is made live with Web Audio oscillators and noise (no recordings), a little different each time:
   chains of pure whistles, beeps and chirps (about 500-3800 Hz, notes of 30-150 ms), quick glides, warbles,
   a low raspberry now and then. Peaks sit at about -12 to -6 dBFS before the app's volume (the snore is
   quieter on purpose, about -15), and everything is rolled off above about 5 kHz.

   GBDroid.init(hooks)   hooks, all optional: { ctx(), out(), muted(), guard(ms), eyes(name), caption(text),
                                  awake(), speaking(), active(),
                                  hsFound()  the hidden robot was picked up or tapped (the app says its line)
                                  hsEnd()    the game ended any other way (stopped, or half an hour passed)
                                  mode()     "voice" | "fx" | "silent"   (missing = "voice"; "silent" = nothing plays)
                                  whisper()  true = every sound at 25 % level, bright edge softened
                                  mind()     { emo: "curious"|"happy"|"calm"|"alert"|"scared"|"sleepy"|"tired",
                                               moving: bool, looking: bool, asleep: bool } }
   GBDroid.play(name)    plays a phrase now, returns its length in ms (0 = nothing played). Names:
                         tap, chatter, trill, happy, sad, wow, error, uhoh, question, alarm, purr, sleep, snore,
                         wake, whistle, hs_whistle, found, hello, thanks, yes, no, giggle, sigh, curious, scan, hm, explore,
                         hum_walk, hum_afraid, hum_bored
   GBDroid.say(text, emo)   speaks a line as droid sounds: about one note per syllable, pauses at commas, a rise
                         for "?", bright and fast for "!", and emo (the mind() names, or "sad") sets register and
                         speed. The same text gives much the same tune each time. It waits its turn behind a
                         phrase already playing (it is dropped, returning 0, if that wait would be over 5 s).
                         Returns the ms from now until the line ends.
   GBDroid.doing()       what it is doing in sound now or in the last 3 s: "" | "snoring" | "humming to itself" |
                         "humming nervously" | "humming while it explores" | "humming as it goes" |
                         "beeping as it explores" | "talking in beeps" | "whistling" | "beeping" | ...
   GBDroid.ambient(on)   ambient life on (default) or off; returns the setting. GBDroid.ambient() just reads it.
   GBDroid.life()        which ambient behaviour applies now, sound or no sound: "asleep" | "afraid" |
                         "exploring" | "moving" | "bored" | "idle" | "" (a person is interacting, or it is off)
   GBDroid.hush()        stops whatever is sounding now
   GBDroid.mood(emotion, valence)   happy / sad / uh-oh beeps when the brain's mood turns
   GBDroid.trouble()     uh-oh
   GBDroid.poke()        the person did something: resets the 60 s sleep timer (and wakes it), stops any hum
   GBDroid.hideSeek.start() / .stop() / .state()
   Reactions it runs itself: shake = "wow!!!", dropped (free fall) = error + dizzy eyes,
   60 s with nobody using it or battery under 15 % = sleep sounds.
   Hide-and-seek (the owner's rules, 1220): from start() to the end of the game this file makes NO sound of its
   own (no beeps when carried, put down, dropped or lying there, no hums, no snores), except a short hi-low
   whistle every 30 s once it is hidden. The app speaks the game's two lines (hooks hsFound and hsEnd; a line
   said in sound-effects mode still comes through say()). "placing": the person carries it off; 5 s after it is
   put down and still (and the opening line is over) it is "hidden". Picked up or tapped while hidden = found.
   Ambient life, only when nobody is interacting (not speaking nor for 3 s after, the microphone not capturing,
   no poke() for 20 s, no phrase playing nor for 1.5 s after, not hiding, awake() not false, the page showing):
   asleep (mind().asleep, or its own doze) = a soft snore every 5-8 s; afraid (emo "scared") = a nervous hum
   every 10-16 s; moving or looking around = a walking hum every 10-18 s, with exploring chirps, sweeps and
   "hm?" in between when it is looking; awake with nobody around for 45 s = a bored hum every 20-35 s.
   A hum or a snore stops at once when a person does something or another sound starts. */
(function (root) {
  "use strict";
  var H = {}, lastPlay = 0, lastName = "", busyUntil = 0;
  var SLEEP_AFTER_MS = 60000, LOW_BATTERY = 0.15;
  var WHISPER = 0.25, QUIET_AFTER_POKE_MS = 20000, BORED_AFTER_MS = 45000, SETTLE_MS = 3000, AFTER_PHRASE_MS = 1500;
  var SAY_MAX_S = 3.5, SAY_MIN_S = 0.35, SAY_WAIT_MAX_MS = 5000;
  var selfUntil = 0;                 // until then, "speaking" from the app is only the ear guard of this file's own sound
  var endAt = 0, endCtx = null;      // audio time the last phrase ends (say() waits behind it)
  var doingWhat = "", doingUntil = 0;

  function now() { return Date.now(); }
  function call(name) { try { return H[name] ? H[name].apply(null, [].slice.call(arguments, 1)) : undefined; } catch (e) { return undefined; } }
  function rnd(a, b) { return a + Math.random() * (b - a); }
  function semi(n) { return Math.pow(2, n / 12); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }

  function mode() { var m = call("mode"); return m === "fx" || m === "silent" ? m : "voice"; }
  function audible() { return mode() !== "silent" && !call("muted"); }
  /* In voice mode the beeps stop while a person is carrying or moving the robot (the owner's rule, 1219): it has a
     voice then, and chirping in someone's hands is noise. They go on when it stands on its own. (A game of
     hide-and-seek has its own, stricter rule: see launch.) "In hand" = the phone's motion sensor has shown steady movement for a third of a second
     (one tap or bump is not carrying) that the robot's own legs did not make, and for 2.5 s after it stops. With no
     motion sensor (a desktop, or motion not switched on) it never counts as in hand. */
  var CARRY_LIN = 0.8, CARRY_ROT = 20, CARRY_FOR_MS = 300, CARRY_GAP_MS = 400, CARRY_HOLD_MS = 2500, SELF_TAIL_MS = 1200;
  var carry = { start: 0, last: 0, t: 0, self: 0 };
  function carryFeed(t, lin, rot) {
    if (lin <= CARRY_LIN && rot <= CARRY_ROT) return;
    if (mind().moving) { carry.self = t; carry.start = 0; return; }       // its own walking shakes the phone too
    if (t - carry.self < SELF_TAIL_MS) return;
    if (!carry.start || t - carry.last > CARRY_GAP_MS) carry.start = t;
    carry.last = t;
    if (t - carry.start >= CARRY_FOR_MS) carry.t = t;
  }
  function inHand() { return !!carry.t && now() - carry.t < CARRY_HOLD_MS; }
  function quietInHand() { return mode() === "voice" && !hs.on && inHand(); }
  var ALIAS = { afraid: "scared", fear: "scared", fearful: "scared", frightened: "scared", excited: "happy", joy: "happy", joyful: "happy",
    playful: "happy", proud: "happy", surprised: "alert", angry: "alert", neutral: "calm", content: "calm", bored: "calm", unhappy: "sad" };
  function emoName(e) { e = String(e || "").toLowerCase(); e = ALIAS[e] || e; return EMO[e] ? e : "curious"; }
  function mind() {
    var m = call("mind"), e;
    if (!m || typeof m !== "object") m = {};
    e = emoName(m.emo);
    return { emo: e, moving: !!m.moving, looking: !!m.looking, asleep: !!m.asleep };
  }

  /* ---------------- synth ---------------- */
  var LEAD = 0.38, SQ = 0.24, FAR = 0.44;                // whistle and triangle notes, square beeps, the across-the-room whistle
  var bus = null, busCtx = null, sink = null;
  function out(ac) {
    if (bus && busCtx === ac) return bus;
    var lp = ac.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 5200; lp.Q.value = -3;   // flat, then 12 dB an octave
    var dest = call("out") || ac.destination; lp.connect(dest); bus = lp; busCtx = ac; return bus;
  }
  function dst(ac) { return sink || out(ac); }
  // each phrase goes through its own level: 1, or a quarter with a softened edge in whisper mode
  function makeSink(ac, full) {                          // full = at its own level even in whisper mode (the hide-and-seek whistle)
    var g = ac.createGain(), w = !full && !!call("whisper"), sh;
    g.gain.value = w ? WHISPER : 1;
    if (w) { sh = ac.createBiquadFilter(); sh.type = "highshelf"; sh.frequency.value = 2600; sh.gain.value = -4; g.connect(sh); sh.connect(out(ac)); }
    else g.connect(out(ac));
    return g;
  }
  function lv(f) { return f <= 1200 ? 1 : Math.pow(1200 / f, 0.3); }   // high whistles a little lower: bright, never piercing
  function hz(f) { return clamp(f, 60, 3800); }
  // one tone: frequencies [[time offset, hz], ...] glide exponentially between points; vib = [rate hz, depth hz]
  function tone(ac, t, pts, dur, type, vol, vib, att, rel) {
    var o = ac.createOscillator(), g = ac.createGain();
    o.type = type || "sine";
    o.frequency.setValueAtTime(pts[0][1], t);
    for (var i = 1; i < pts.length; i++) o.frequency.exponentialRampToValueAtTime(Math.max(40, pts[i][1]), t + pts[i][0]);
    if (vib) { var l = ac.createOscillator(), lg = ac.createGain(); l.frequency.value = vib[0]; lg.gain.value = vib[1]; l.connect(lg); lg.connect(o.frequency); l.start(t); l.stop(t + dur + 0.02); }
    var v = vol == null ? LEAD : vol, a = Math.min(att || 0.008, dur / 4), r = Math.min(rel || 0.03, dur * 0.3);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(v, t + a);
    g.gain.setValueAtTime(v, t + Math.max(a, dur - r)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g); g.connect(dst(ac)); o.start(t); o.stop(t + dur + 0.02);
    return t + dur;
  }
  // a whistle gliding f0 -> f1 (k = level 0..1)
  function wh(ac, t, f0, f1, dur, k, vib, type) {
    f0 = hz(f0); f1 = hz(f1);
    return tone(ac, t, [[0, f0], [dur, f1]], dur, type || "sine", LEAD * (k == null ? 1 : k) * lv(Math.max(f0, f1)), vib);
  }
  // a short steady beep; sq = a square one (buzzier, so lower)
  function bp(ac, t, f, dur, sq, k) {
    f = hz(f);
    return tone(ac, t, [[0, f], [dur, f * rnd(0.98, 1.02)]], dur, sq ? "square" : "triangle", (sq ? SQ : LEAD) * (k == null ? 1 : k) * lv(f));
  }
  // a warble: a whistle wobbling 15-40 times a second
  function wb(ac, t, f0, f1, dur, k, rate, depth) {
    f0 = hz(f0); f1 = hz(f1);
    return tone(ac, t, [[0, f0], [dur, f1]], dur, "sine", LEAD * (k == null ? 1 : k) * lv(Math.max(f0, f1)), [rate || 26, (depth || 0.08) * f0]);
  }
  // a run of n stepped random pitches on one whistle (the sample-and-hold babble of an analogue synth)
  function run(ac, t, n, step, lo, hi, k) {
    var o = ac.createOscillator(), g = ac.createGain(), i, f, top = lo, dur = n * step, v;
    o.type = "sine";
    for (i = 0; i < n; i++) { f = hz(lo * Math.pow(hi / lo, Math.random())); if (f > top) top = f; o.frequency.setValueAtTime(f, t + i * step); }
    v = LEAD * (k == null ? 1 : k) * lv(top);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(v, t + 0.01);
    for (i = 1; i < n; i++) { g.gain.setValueAtTime(v, t + i * step - 0.012); g.gain.linearRampToValueAtTime(v * 0.25, t + i * step - 0.002); g.gain.linearRampToValueAtTime(v, t + i * step + 0.008); }
    g.gain.setValueAtTime(v, t + dur - 0.025); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g); g.connect(dst(ac)); o.start(t); o.stop(t + dur + 0.02);
    return t + dur;
  }
  function buzz(ac, t, f0, f1, dur, vol) {               // a grumbly droid raspberry
    var o = ac.createOscillator(), g = ac.createGain(), l = ac.createOscillator(), lg = ac.createGain();
    o.type = "sawtooth"; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur);
    l.type = "square"; l.frequency.value = 38; lg.gain.value = f0 * 0.35; l.connect(lg); lg.connect(o.frequency);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol || 0.24, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g); g.connect(dst(ac)); o.start(t); l.start(t); o.stop(t + dur + 0.02); l.stop(t + dur + 0.02);
    return t + dur;
  }
  function rattle(ac, t, f0, f1, dur, vol, rate, cut) {  // a soft low fluttering purr (the breath in of a snore)
    var o = ac.createOscillator(), lp = ac.createBiquadFilter(), g = ac.createGain(), am = ac.createGain(), l = ac.createOscillator(), lg = ac.createGain();
    o.type = "sawtooth"; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur);
    lp.type = "lowpass"; lp.frequency.value = cut || 700; lp.Q.value = -3;
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + dur * 0.55); g.gain.linearRampToValueAtTime(0.0001, t + dur);
    am.gain.value = 0.65; l.frequency.value = rate || 22; lg.gain.value = 0.35; l.connect(lg); lg.connect(am.gain);
    o.connect(lp); lp.connect(g); g.connect(am); am.connect(dst(ac));
    o.start(t); l.start(t); o.stop(t + dur + 0.02); l.stop(t + dur + 0.02);
    return t + dur;
  }
  var nz = null, nzCtx = null;
  function hiss(ac, t, dur, f0, f1, vol) {               // a breath of soft filtered noise
    try {
      var sr = ac.sampleRate, i, d, s = 22221, src = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain();
      if (!nz || nzCtx !== ac) {
        nz = ac.createBuffer(1, sr, sr); d = nz.getChannelData(0); nzCtx = ac;
        for (i = 0; i < sr; i++) { s = (s * 16807) % 2147483647; d[i] = s / 1073741823.5 - 1; }
      }
      src.buffer = nz; src.loop = true;
      f.type = "bandpass"; f.Q.value = 1.1; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(f1, t + dur);
      g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + dur * 0.4); g.gain.linearRampToValueAtTime(0.0001, t + dur);
      src.connect(f); f.connect(g); g.connect(dst(ac)); src.start(t, Math.random() * 0.5); src.stop(t + dur + 0.02);
    } catch (e) {}
    return t + dur;
  }
  // a hummed tune on one soft whistle voice. notes: [[hz, seconds, gap after, level 0..1, bend], ...]
  // o: { type, vol, vib: [rate hz, depth as a fraction], trem: [rate hz, depth 0..1], port: glide seconds, att, rel, legato: 0..1 }
  function humLine(ac, t, notes, o) {
    var osc = ac.createOscillator(), g = ac.createGain(), tg = ac.createGain(), t0 = t, i, n, f, d, v, a, r, p, prev = 0, floor = 0.0001, last, sum = 0, l, lg;
    osc.type = o.type || "sine"; tg.gain.value = 1;
    g.gain.setValueAtTime(0.0001, t);
    for (i = 0; i < notes.length; i++) {
      n = notes[i]; f = hz(n[0]); d = n[1]; sum += f; last = i === notes.length - 1;
      v = o.vol * (n[3] == null ? 1 : n[3]) * lv(f);
      a = Math.min(o.att || 0.03, d / 3); r = Math.min(o.rel || 0.05, d / 3); p = Math.min(o.port || 0.02, d * 0.3);
      if (!prev) osc.frequency.setValueAtTime(f, t);
      else { osc.frequency.setValueAtTime(prev, t); osc.frequency.exponentialRampToValueAtTime(f, t + p); }
      prev = f;
      if (n[4]) { prev = hz(f * n[4]); osc.frequency.setValueAtTime(f, t + d * 0.35); osc.frequency.exponentialRampToValueAtTime(prev, t + d); }
      g.gain.setValueAtTime(floor, t); g.gain.linearRampToValueAtTime(v, t + a);
      g.gain.setValueAtTime(v, t + d - r);
      floor = o.legato && !last && !n[2] ? v * o.legato : 0.0001;
      g.gain.linearRampToValueAtTime(floor, t + d);
      t += d + (last ? 0 : (n[2] || 0));
    }
    if (o.vib) { l = ac.createOscillator(); lg = ac.createGain(); l.frequency.value = o.vib[0]; lg.gain.value = o.vib[1] * sum / notes.length; l.connect(lg); lg.connect(osc.frequency); l.start(t0); l.stop(t + 0.02); }
    if (o.trem) { l = ac.createOscillator(); lg = ac.createGain(); l.frequency.value = o.trem[0]; lg.gain.value = o.trem[1]; l.connect(lg); lg.connect(tg.gain); l.start(t0); l.stop(t + 0.02); }
    osc.connect(g); g.connect(tg); tg.connect(dst(ac)); osc.start(t0); osc.stop(t + 0.02);
    return t;
  }

  var lastExplore = "";
  var PHRASES = {
    tap: function (ac, t) {                              // two to four quick cheerful notes, the last one flicking up
      var n = 2 + (Math.random() * 3 | 0), i, f, r;
      for (i = 0; i < n; i++) {
        f = rnd(1300, 2900); r = Math.random();
        if (i === n - 1 || r < 0.28) t = wh(ac, t, f, f * rnd(1.22, 1.6), rnd(0.055, 0.08), 1.12, null, "triangle");
        else if (r < 0.45) t = wh(ac, t, f * 1.3, f, rnd(0.05, 0.065), 1.12);
        else t = bp(ac, t, f, rnd(0.042, 0.065), r < 0.75, 1.12);
        if (i < n - 1) t += rnd(0.012, 0.024);
      }
      return t;
    },
    chatter: function (ac, t) {                          // a fast babble of beeps, chirps and one warble
      var n = 7 + (Math.random() * 4 | 0), i, f = rnd(1400, 2400), r, w = 2 + (Math.random() * (n - 4) | 0);
      for (i = 0; i < n; i++) {
        f = f * semi(rnd(-9, 9)); if (f < 950) f *= 1.8; if (f > 3300) f /= 1.9;
        r = Math.random();
        if (i === w) t = wb(ac, t, f, f * 1.05, rnd(0.08, 0.11), 1, rnd(26, 34), 0.08);
        else if (i === n - 1) t = wh(ac, t, f, f * rnd(1.3, 1.6), 0.09);
        else if (r < 0.3) t = wh(ac, t, f, f * semi(rnd(3, 8)), rnd(0.05, 0.07), 1, null, "triangle");
        else if (r < 0.5) t = wh(ac, t, f, f * semi(-rnd(3, 8)), rnd(0.05, 0.07));
        else t = bp(ac, t, f, rnd(0.04, 0.06), r < 0.78);
        if (i < n - 1) t += rnd(0.01, 0.02);
      }
      return t;
    },
    trill: function (ac, t) { t = wb(ac, t, 1900, 2400, 0.28, 1, 26, 0.12); return wh(ac, t + 0.015, 2300, 3100, 0.07); },
    happy: function (ac, t) {                            // climbing beeps, a bright trill, two yips
      var base = rnd(1000, 1150), steps = [1, 1.26, 1.5, 2, 2.52], i;
      for (i = 0; i < steps.length; i++) t = bp(ac, t, base * steps[i], 0.054, i % 2 === 0) + 0.014;
      t = wb(ac, t, base * 2.5, base * 2.85, 0.24, 1, 24, 0.085) + 0.035;
      t = wh(ac, t, base * 2, base * 2.9, 0.07) + 0.04;
      return wh(ac, t, base * 2.2, base * 3.25, 0.1);
    },
    sad: function (ac, t) {                              // "oh" ... a slow falling whistle and a low boop
      t = bp(ac, t, rnd(1020, 1100), 0.09) + 0.05;
      t = tone(ac, t, [[0, 1000], [0.85, 360]], 0.85, "sine", LEAD, [5.5, 16], 0.03, 0.08) + 0.08;
      return tone(ac, t, [[0, 310], [0.32, 235]], 0.32, "triangle", LEAD * 0.9);
    },
    wow: function (ac, t) {                              // wheeee-oo! !! !
      t = wh(ac, t, 520, 3000, 0.32);
      t = wb(ac, t, 3000, 3150, 0.2, 1, 28, 0.1);
      t = wh(ac, t, 3100, 1700, 0.2) + 0.04;
      for (var i = 0; i < 3; i++) t = bp(ac, t, 2400, 0.05, true) + 0.028;
      return wh(ac, t, 2000, 3300, 0.1);
    },
    error: function (ac, t) {                            // bzzrt! and a falling bwoop-bwoop-bwooo
      t = buzz(ac, t, 240, 120, 0.38, 0.3) + 0.04;
      t = tone(ac, t, [[0, 720], [0.11, 430]], 0.11, "square", SQ) + 0.03;
      t = tone(ac, t, [[0, 580], [0.11, 340]], 0.11, "square", SQ) + 0.03;
      return tone(ac, t, [[0, 460], [0.38, 150]], 0.38, "sawtooth", SQ * 1.1);
    },
    uhoh: function (ac, t) {                             // uh - oh
      t = wh(ac, t, 1180, 1120, 0.15) + 0.06;
      return tone(ac, t, [[0, 820], [0.36, 620]], 0.36, "sine", LEAD, [7, 14]);
    },
    question: function (ac, t) {                         // two notes, then a rise that hangs in the air
      t = bp(ac, t, 950, 0.06, true) + 0.03; t = bp(ac, t, 1250, 0.05) + 0.03;
      t = wh(ac, t, 1000, 2100, 0.24);
      return wb(ac, t, 2100, 2260, 0.08, 0.95, 26, 0.05);
    },
    alarm: function (ac, t) {                            // high falling wails and urgent beeps
      var i;
      for (i = 0; i < 2; i++) t = wh(ac, t, 3300, 1500, 0.26) + 0.05;
      for (i = 0; i < 4; i++) t = bp(ac, t, i % 2 ? 1700 : 2300, 0.06, true) + 0.02;
      return t - 0.02;
    },
    purr: function (ac, t) {                             // a low contented flutter
      tone(ac, t, [[0, 560], [0.6, 660]], 0.6, "sine", 0.05, [22, 60], 0.06, 0.12);
      return tone(ac, t, [[0, 280], [0.6, 330]], 0.6, "triangle", 0.23, [22, 34], 0.06, 0.12);
    },
    sleep: function (ac, t) {                            // powering down... and three soft pulses
      t = tone(ac, t, [[0, 1500], [1.3, 140]], 1.3, "sine", LEAD * 0.75, [5, 40], 0.03, 0.1) + 0.15;
      for (var i = 0; i < 3; i++) t = tone(ac, t, [[0, 300 - i * 30], [0.22, 255 - i * 25]], 0.22, "triangle", 0.24 - i * 0.05, null, 0.03, 0.08) + 0.18;
      return t - 0.18;
    },
    snore: function (ac, t) {                            // a slow fluttering breath in, a soft falling "phew" out
      var d1 = rnd(0.85, 1.05), f = rnd(132, 156), d2 = rnd(0.7, 0.9), top = rnd(600, 660);
      rattle(ac, t, f, f * 1.32, d1, 0.25, rnd(20, 25), 700);
      hiss(ac, t, d1, 420, 800, 0.03);
      t += d1 + rnd(0.2, 0.32);
      hiss(ac, t, d2, 1500, 700, 0.025);
      return tone(ac, t, [[0, top], [d2, top * 0.57]], d2, "sine", 0.16, [4, 7], 0.12, 0.3);
    },
    wake: function (ac, t) {                             // a rising stretch, then a perky chatter
      t = wh(ac, t, 420, 1700, 0.28) + 0.03; t = PHRASES.tap(ac, t) + 0.03;
      return wh(ac, t, 1800, 2900, 0.08);
    },
    whistle: function (ac, t) {                          // a bright two-part whistle, easy to hear across a room
      t = tone(ac, t, [[0, 1500], [0.18, 2900]], 0.18, "sine", FAR) + 0.07;
      return tone(ac, t, [[0, 2900], [0.12, 3000], [0.42, 1700]], 0.42, "sine", FAR, [9, 40]);
    },
    hs_whistle: function (ac, t) {                       // hide-and-seek's hint: two plain notes, high then low ("yoo-hoo")
      t = tone(ac, t, [[0, 2080], [0.05, 2120], [0.3, 2100]], 0.3, "sine", FAR, null, 0.02, 0.05) + 0.06;
      return tone(ac, t, [[0, 1600], [0.06, 1570], [0.46, 1540]], 0.46, "sine", FAR, [5.5, 14], 0.02, 0.12);
    },
    found: function (ac, t) { t = PHRASES.wow(ac, t) + 0.1; return PHRASES.happy(ac, t); },
    hello: function (ac, t) {                            // "hel-LO!" and a little flourish
      t = bp(ac, t, rnd(1350, 1500), 0.08) + 0.03;
      t = wh(ac, t, 1500, 2400, 0.15);
      t = wb(ac, t, 2400, 2500, 0.16, 1, 25, 0.07) + 0.04;
      t = bp(ac, t, 2000, 0.05, true) + 0.02;
      return wh(ac, t, 2100, 3000, 0.08);
    },
    thanks: function (ac, t) {                           // "thank-YOU!": a step up, a glad rise and trill, a yip
      t = wh(ac, t, 1500, 1720, 0.09, 1, null, "triangle") + 0.04;
      t = wh(ac, t, 1900, 2700, 0.16);
      t = wb(ac, t, 2700, 2850, 0.18, 1, 24, 0.07) + 0.035;
      return wh(ac, t, 2400, 3150, 0.075);
    },
    yes: function (ac, t) {                              // "mm-hm!": two quick rises
      t = wh(ac, t, 1300, 1900, 0.08, 1, null, "triangle") + 0.05;
      t = wh(ac, t, 1700, 2600, 0.12) + 0.02;
      return bp(ac, t, 2600, 0.05);
    },
    no: function (ac, t) {                               // "nuh-uh": two falls and a little grumble
      t = wh(ac, t, 1500, 1000, 0.1, 1, null, "triangle") + 0.06;
      t = wh(ac, t, 1100, 600, 0.16) + 0.04;
      return buzz(ac, t, 260, 180, 0.14, 0.22);
    },
    giggle: function (ac, t) {                           // hee-hee-hee: a ripple of tiny rising chirps
      var top = rnd(2600, 3000), k = [1, 0.84, 0.94, 0.79, 0.89, 0.75, 1.02], n = 5 + (Math.random() * 3 | 0), i;
      for (i = 0; i < n; i++) t = wh(ac, t, top * k[i], top * k[i] * 1.13, rnd(0.046, 0.056), 1, null, i % 2 ? "sine" : "triangle") + rnd(0.022, 0.03);
      return wh(ac, t, top * 0.8, top * 1.2, 0.09);
    },
    sigh: function (ac, t) {                             // a soft breathy fall
      hiss(ac, t, 0.6, 2400, 900, 0.04);
      return tone(ac, t, [[0, 920], [0.6, 470]], 0.6, "sine", 0.28, [4.5, 8], 0.06, 0.25);
    },
    curious: function (ac, t) {                          // three to five chirps, each tilting up like a small question
      var n = 3 + (Math.random() * 3 | 0), i, f;
      for (i = 0; i < n; i++) {
        f = rnd(1400, 2500);
        if (i === n - 1) t = wh(ac, t, f, f * rnd(1.45, 1.7), rnd(0.1, 0.13));
        else if (Math.random() < 0.3) t = bp(ac, t, f, rnd(0.04, 0.06), true) + rnd(0.04, 0.09);
        else t = wh(ac, t, f, f * rnd(1.15, 1.4), rnd(0.06, 0.09), 1, null, "triangle") + rnd(0.04, 0.09);
      }
      return t;
    },
    scan: function (ac, t) {                             // a fluttering sweep up and back, then a stepped read-out
      var lo = rnd(750, 900), hi = rnd(2500, 2900);
      t = wb(ac, t, lo, hi, rnd(0.42, 0.55), 1, 18, 0.06);
      t = wh(ac, t, hi, hi * 0.6, 0.14) + 0.04;
      return run(ac, t, 3 + (Math.random() * 3 | 0), 0.06, 1500, 2900, 0.95);
    },
    hm: function (ac, t) {                               // "hm?": a low hum that curls upward
      var f = rnd(680, 780);
      t = bp(ac, t, f, 0.12) + 0.03;
      t = wh(ac, t, f * 1.1, f * 2.1, 0.22);
      return wh(ac, t, f * 2.1, f * 2.5, 0.06);
    },
    explore: function (ac, t) {                          // one of the three looking-around sounds, never the same twice running
      var names = ["curious", "scan", "hm"], n;
      do { n = names[Math.random() * names.length | 0]; } while (n === lastExplore);
      lastExplore = n;
      return PHRASES[n](ac, t);
    },
    /* The three hums are tunes composed for bot00. Each keeps its own notes every time; only the speed, the tuning
       by a hair and the last ornament change. */
    hum_walk: function (ac, t) {                         // a jaunty skipping climb in a major key: do. mi re. sol mi. la sol. do'
      var k = 1047 * semi(rnd(-0.25, 0.25)), s = rnd(0.94, 1.06), deg = [0, 4, 2, 7, 4, 9, 7, 12], notes = [], i, flick = Math.random() < 0.5;
      for (i = 0; i < 7; i++) notes.push(i % 2 === 0 ? [k * semi(deg[i]), 0.22 * s, 0.05 * s, 1] : [k * semi(deg[i]), 0.078 * s, 0.014 * s, 0.82]);
      notes.push([k * semi(12), (flick ? 0.26 : 0.36) * s, 0, 1, flick ? 0 : 1.012]);
      t = humLine(ac, t, notes, { type: "triangle", vol: 0.31, vib: [5.8, 0.006], port: 0.016, att: 0.014, rel: 0.045 });
      if (flick) t = wh(ac, t + 0.02 * s, k * semi(12), k * semi(16), 0.085, 0.9, null, "triangle");
      return t;
    },
    hum_afraid: function (ac, t) {                       // a thin trembling tune that keeps hesitating, close chromatic steps
      var k = 1245 * semi(rnd(-0.25, 0.25)), s = rnd(0.95, 1.07), deg = [0, 3, 2, 3, -1, 1, 0], notes = [], i;
      var len = [0.23, 0.18, 0.26, 0.21, 0.19, 0.26, 0.38], gap = [0.06, 0.045, 0.16, 0.05, 0.045, 0.18, 0];
      for (i = 0; i < 7; i++) notes.push([k * semi(deg[i]), len[i] * s, gap[i] * s * rnd(0.85, 1.25), i === 6 ? 0.85 : 1, i === 6 ? (Math.random() < 0.5 ? 1.03 : 0.972) : 0.988]);
      return humLine(ac, t, notes, { type: "sine", vol: 0.18, vib: [7.5, 0.016], trem: [11, 0.3], port: 0.03, att: 0.05, rel: 0.07 });
    },
    hum_bored: function (ac, t) {                        // a slow, lazy tune sliding downhill, ending in a droop (and sometimes a sigh)
      var k = 587 * semi(rnd(-0.25, 0.25)), s = rnd(0.95, 1.05), deg = [7, 5, 7, 3, 5, 2, 0], notes = [], i;
      var len = [0.45, 0.34, 0.49, 0.38, 0.45, 0.38, 0.69];
      for (i = 0; i < 7; i++) notes.push([k * semi(deg[i]), len[i] * s, 0, i === 6 ? 0.9 : 1, i === 6 ? 0.84 : 0.992]);
      t = humLine(ac, t, notes, { type: "sine", vol: 0.29, vib: [4.5, 0.007], port: 0.09, att: 0.06, rel: 0.08, legato: 0.3 });
      if (Math.random() < 0.5) hiss(ac, t - 0.42 * s, 0.5, 2200, 900, 0.035);
      return t;
    }
  };

  var DOING = { whistle: "whistling", hs_whistle: "whistling", trill: "whistling", snore: "snoring", sleep: "powering down", purr: "purring", giggle: "giggling", sigh: "sighing",
    hum_walk: "humming as it goes", hum_afraid: "humming nervously", hum_bored: "humming to itself",
    explore: "beeping as it explores", curious: "beeping as it explores", scan: "beeping as it explores", hm: "beeping as it explores", alarm: "sounding the alarm" };

  /* ---------------- starting, stopping and queueing sounds ---------------- */
  var live = [];                                          // sinks still sounding: { g, ac, until, amb }
  function fade(s) { try { var t = s.ac.currentTime; s.g.gain.cancelScheduledValues(t); s.g.gain.setValueAtTime(s.g.gain.value, t); s.g.gain.linearRampToValueAtTime(0.0001, t + 0.04); } catch (e) {} }
  function prune(n) { var keep = [], i; for (i = 0; i < live.length; i++) if (live[i].until > n) keep.push(live[i]); live = keep; }
  function cutAmbient() {                                // a hum or a snore gives way at once
    var n = now(), i, cut = false;
    for (i = 0; i < live.length; i++) if (live[i].amb && live[i].until > n) { fade(live[i]); live[i].until = 0; cut = true; }
    if (cut) { amb.until = 0; if (doingUntil > n + 1000) doingUntil = n + 1000; }
    return cut;
  }
  function hush() {
    var n = now(), i;
    for (i = 0; i < live.length; i++) if (live[i].until > n) fade(live[i]);
    live = []; amb.until = 0; endAt = 0; doingUntil = 0;
    if (busyUntil > n) busyUntil = n;
  }
  // fn(ac, t) -> end time. ambient sounds do not count as "busy" and give way to everything else;
  // queue = wait behind a phrase already playing instead of talking over it
  function launch(fn, name, label, ambient, queue) {
    var ac, n = now(), t0, end, wait = 0, ms, total, s, p;
    if (!fn || !audible() || quietInHand()) return 0;
    if (hs.on && name !== "hs_whistle" && name !== "say") return 0;   // hide-and-seek: silent but for its whistle (and a line the app speaks in beeps)
    ac = call("ctx"); if (!ac) return 0;
    try { if (ac.state !== "running") { p = ac.resume(); if (p && p["catch"]) p["catch"](function () {}); } } catch (e) {}
    t0 = ac.currentTime + 0.02;
    if (!ambient) cutAmbient();
    if (queue && endCtx === ac && endAt > t0) {
      wait = Math.round((endAt + 0.07 - t0) * 1000);
      if (wait > SAY_WAIT_MAX_MS) return 0;
      t0 = endAt + 0.07;
    }
    try { s = { g: makeSink(ac, name === "hs_whistle"), ac: ac, until: 0, amb: !!ambient }; } catch (e) { return 0; }
    sink = s.g;
    try { end = fn(ac, t0); } catch (e) { sink = null; fade(s); return 0; }
    sink = null;
    ms = Math.round((end - t0) * 1000); total = wait + ms;
    s.until = n + total + 150; prune(n); live.push(s);
    if (ambient) amb.until = s.until;
    else {
      lastPlay = n; lastName = name; busyUntil = Math.max(busyUntil, n + total + 150);
      if (endCtx !== ac || end > endAt) { endAt = end; endCtx = ac; }
    }
    doingWhat = label || DOING[name] || "beeping"; doingUntil = n + total + 3000;
    selfUntil = Math.max(selfUntil, n + total + 700);
    call("guard", total + 600);                         // the ear ignores its own beeps
    return queue ? total : ms;
  }
  function play(name) {
    if (!PHRASES[name]) return 0;
    return launch(PHRASES[name], name, "", false, false);
  }
  function react(name, eyes, gapMs) {                  // a sound plus its face, not too often
    if (now() - lastPlay < (gapMs || 0)) return false;
    play(name); if (eyes) call("eyes", eyes); return true;
  }
  function doing() { return doingWhat && now() < doingUntil ? doingWhat : ""; }

  /* ---------------- talking in beeps ---------------- */
  // register (hz), how far the tune wanders (semitones), seconds per syllable, and the mix of note shapes
  var EMO = {
    curious: { base: 1500, span: 4.5, slot: 0.105, down: 0.22, up: 0.33, warb: 0.14, sq: 0.25, vol: 1, lo: 520 },
    happy:   { base: 1800, span: 5.5, slot: 0.09,  down: 0.12, up: 0.42, warb: 0.2,  sq: 0.25, vol: 1, lo: 700 },
    calm:    { base: 1250, span: 3,   slot: 0.125, down: 0.3,  up: 0.25, warb: 0.06, sq: 0.1,  vol: 0.95, lo: 520 },
    alert:   { base: 2050, span: 4,   slot: 0.08,  down: 0.25, up: 0.25, warb: 0.12, sq: 0.6,  vol: 1, lo: 800 },
    scared:  { base: 1950, span: 3.5, slot: 0.085, down: 0.4,  up: 0.2,  warb: 0.3,  sq: 0.1,  vol: 0.9, lo: 800, shake: 1 },
    sleepy:  { base: 700,  span: 2,   slot: 0.17,  down: 0.7,  up: 0.1,  warb: 0,    sq: 0,    vol: 0.85, lo: 400, slow: 1 },
    tired:   { base: 820,  span: 2.5, slot: 0.15,  down: 0.6,  up: 0.12, warb: 0,    sq: 0,    vol: 0.88, lo: 420, slow: 1 },
    sad:     { base: 1000, span: 3,   slot: 0.145, down: 0.8,  up: 0.05, warb: 0,    sq: 0,    vol: 0.92, lo: 450, fall: 1 }
  };
  var VOW = { i: 3, y: 2.2, e: 1.6, a: 0, o: -1.8, u: -3 };     // bright vowels sit higher, round ones lower
  function seeded(str) {                                 // the same text always draws the same numbers
    var h = 7, i;
    for (i = 0; i < str.length; i++) h = (h * 31 + str.charCodeAt(i)) % 2147483647;
    if (h < 1) h = 1;
    function next() { h = (h * 16807) % 2147483647; return (h - 1) / 2147483646; }
    next(); next(); next();
    return next;
  }
  // the syllables of a line: { v: vowel, w: starts a word, last: ends a word, p: pause after (1 comma, 2 sentence, 3 trailing off), e: "?", "!" or "." }
  function parseText(text) {
    var out = [], re = /([A-Za-z\u00C0-\u024F0-9']+)|(\.{2,}|\u2026|[.!?]+|[,;:\u2013\u2014]+)/g, m, w, parts, i, s, o, n;
    text = String(text == null ? "" : text);
    while ((m = re.exec(text))) {
      if (m[1]) {
        w = m[1].toLowerCase(); parts = w.match(/[aeiouy\u00E0-\u024F]+|[0-9]/g) || [];
        if (parts.length > 1 && /[^aeiouy]e$/.test(w) && !/[^aeiouy]le$/.test(w)) parts.pop();   // a silent last e
        if (!parts.length) parts = ["a"];
        if (parts.length > 6) parts.length = 6;
        for (i = 0; i < parts.length; i++) out.push({ v: parts[i].charAt(0), w: i === 0 ? 1 : 0, last: i === parts.length - 1 ? 1 : 0, p: 0, e: "" });
      } else if (out.length) {
        s = m[2]; o = out[out.length - 1];
        if (s.indexOf("?") >= 0) { o.p = 2; o.e = "?"; }
        else if (s.indexOf("!") >= 0) { o.p = 2; o.e = "!"; }
        else if (s === ".") { o.p = 2; o.e = "."; }
        else if (s.charAt(0) === "." || s === "\u2026") { o.p = 3; o.e = "."; }
        else if (!o.p) o.p = 1;
      }
    }
    if (!out.length) {                                   // no letters this file can read: a note for every two characters
      n = Math.min(12, Math.round(text.replace(/\s+/g, "").length / 2));
      for (i = 0; i < n; i++) out.push({ v: "a", w: i % 2 ? 0 : 1, last: i % 2 ? 1 : 0, p: 0, e: "" });
    }
    return out;
  }
  var PAUSE = [0, 0.11, 0.19, 0.3];
  // the notes of a spoken line: { notes: [{ t, d, f0, f1, type, k, vib }], dur (s), emo, syllables }
  function sayPlan(text, emo) {
    var e = emoName(emo), E = EMO[e], syl = parseText(text), S = seeded(String(text == null ? "" : text).toLowerCase().replace(/\s+/g, " "));
    var notes = [], i, a, b, n, y, p, fin, mark, bang, d, walk = 0, f, slot, len, gap, u, u2, q, k, t = 0, end = 0, total = 0, sc, keep, acc, thin, carryW, vib, pass, top;
    var tempo = 0.96 + 0.08 * Math.random(), trans = (Math.random() - 0.5) * 0.8;
    if (!syl.length) return { notes: [], dur: 0, emo: e, syllables: 0 };
    // too long for 3.5 s even at top speed: say every second or third syllable (keeping the ends of sentences), then drop the pauses
    for (pass = 0; pass < 4; pass++) {
      total = 0;
      if (pass) for (i = 0; i < syl.length; i++) if (syl[i].p) syl[i].p = pass > 1 || syl[i].p === 1 ? 0 : 1;
      for (i = 0; i < syl.length; i++) total += E.slot + (i < syl.length - 1 ? PAUSE[syl[i].p] : 0);
      keep = (SAY_MAX_S / total) / (0.062 / E.slot);
      if (keep >= 1) break;
      thin = []; acc = 1; carryW = 0;
      for (i = 0; i < syl.length; i++) {
        y = syl[i]; acc += keep;
        if (acc >= 1 || (y.e && pass < 2)) { if (acc >= 1) acc -= 1; if (carryW) y.w = 1; carryW = 0; thin.push(y); }
        else { if (y.w) carryW = 1; if (y.p && thin.length && !thin[thin.length - 1].p) thin[thin.length - 1].p = y.p; if (y.last && thin.length) thin[thin.length - 1].last = 1; }
      }
      syl = thin;
    }
    function add(dt, dur, f0, f1, type, kk, vb) { notes.push({ t: t + dt, d: dur, f0: clamp(f0, E.lo, 3500), f1: clamp(f1, E.lo, 3500), type: type, k: kk, vib: vb || null }); end = t + dt + dur; }
    for (a = 0; a < syl.length; a = b) {
      for (b = a; b < syl.length && !syl[b].e; b++) {}
      if (b < syl.length) b++;
      n = b - a; mark = syl[b - 1].e || "."; bang = mark === "!";
      for (i = a; i < b; i++) {
        y = syl[i]; p = n > 1 ? (i - a) / (n - 1) : 1; fin = i === b - 1;
        u = S(); u2 = S(); q = S();
        walk += (S() - 0.5) * E.span * 1.2;
        if (walk > E.span) walk = 2 * E.span - walk; if (walk < -E.span) walk = -2 * E.span - walk;
        if (E.fall) d = 3 - 7 * p;                       // sad: every sentence sinks
        else if (E.slow) d = 1.5 - 4.5 * p;
        else if (mark === "?") d = -1.5 + 1.5 * p * p;
        else if (bang) d = 2.5 + 2 * Math.sin(Math.PI * p) - p;
        else d = 2 - 4 * p;                              // a statement drifts down
        f = E.base * semi(d + (VOW[y.v] || 0) + walk + (y.w ? 1.2 : 0) + trans) * (0.99 + 0.02 * Math.random());
        f = clamp(f, E.lo * 1.1, 3300);
        slot = E.slot * tempo * (y.w ? 1.1 : 0.92) * (bang ? 0.86 : 1) * (E.shake ? 0.75 + 0.5 * q : 1);
        len = slot * 0.78; gap = slot * 0.22 + (y.last ? 0.012 : 0);
        k = (y.w || fin ? 1 : 0.86) * E.vol;
        vib = E.shake ? [18 + 10 * q, f * 0.04] : (E.slow && len > 0.09 ? [5, f * 0.012] : null);
        if (fin) {
          len = Math.max(len * 1.8, 0.17);
          if (mark === "?") { add(0, len * 0.3, f * semi(-2), f * semi(-2.5), "triangle", k, vib); add(len * 0.3 + 0.012, len, f * semi(-2), f * semi(5 + 4 * u2), "sine", k, vib); len = len * 1.3 + 0.012; }
          else if (bang && !E.fall && !E.slow) {            // a flick up, a glad warble, a yip
            top = Math.min(f * semi(4 + 2 * u2), 3300);
            add(0, len * 0.42, f, top, "sine", k, vib); add(len * 0.42, len * 0.75, top, top * 1.04, "sine", k, [24 + 6 * u, top * 0.05]);
            add(len * 1.17 + 0.03, 0.075, top * semi(-3), Math.min(top * semi(3), 3500), "sine", k, vib); len = len * 1.17 + 0.105;
          }
          else if (E.fall || E.slow) { len *= 1.25; add(0, len, f, f * semi(-5 - 3 * u2), "sine", k, vib || [5, f * 0.012]); }
          else add(0, len, f * semi(1), f * semi(-3 - 2 * u2), "sine", k, vib);
        }
        else if (u < E.down) add(0, len, f * semi(1.5 + 3 * u2), f, "sine", k, vib);
        else if (u < E.down + E.up) add(0, len, f * semi(-2 - 3 * u2), f, u2 < 0.5 ? "sine" : "triangle", k, vib);
        else if (u < E.down + E.up + E.warb && len >= 0.055) add(0, len, f, f * 1.03, "sine", k, [22 + 12 * u2, f * 0.075]);
        else add(0, len, f, f * (0.99 + 0.02 * u2), u2 < E.sq ? "square" : "triangle", k, vib);
        t += len + gap + (i < syl.length - 1 ? PAUSE[y.p] * tempo : 0);
      }
    }
    sc = end > SAY_MAX_S ? SAY_MAX_S / end : (end < SAY_MIN_S ? SAY_MIN_S / end : 1);
    if (sc !== 1) for (i = 0; i < notes.length; i++) { notes[i].t *= sc; notes[i].d = Math.max(0.03, notes[i].d * sc); }
    return { notes: notes, dur: end * sc, emo: e, syllables: syl.length };
  }
  function renderPlan(ac, t0, plan) {
    var i, n, v, end = t0;
    for (i = 0; i < plan.notes.length; i++) {
      n = plan.notes[i]; v = (n.type === "square" ? SQ : LEAD) * n.k * lv(Math.max(n.f0, n.f1));
      end = tone(ac, t0 + n.t, [[0, n.f0], [n.d, n.f1]], n.d, n.type, v, n.vib);
    }
    return end;
  }
  function say(text, emo) {
    var plan;
    if (!audible()) return 0;
    plan = sayPlan(text, emo || mind().emo);
    if (!plan.notes.length) return 0;
    return launch(function (ac, t) { return renderPlan(ac, t, plan); }, "say", "talking in beeps", false, true);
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
  var lastActive = now(), dozing = false, battLow = false, battSaidT = 0;
  function poke() {
    lastActive = now(); amb.lastPokeT = amb.lastHumanT = lastActive;
    cutAmbient();
    if (dozing) { dozing = false; play("wake"); call("eyes", "wake"); }
  }
  function tickSleep() {
    if (!call("awake")) { lastActive = now(); return; }
    if (call("active")) poke();                          // it hears the person: wake up
    else if (call("speaking") && now() > selfUntil) { lastActive = now(); dozing = false; }   // it talks (not its own beeps): eyes open, quietly
    else if (mind().moving) { lastActive = now(); dozing = false; }                           // a body on the move is not asleep
    if (hs.on) { lastActive = now(); return; }
    if (!dozing && now() - lastActive > SLEEP_AFTER_MS) { dozing = true; play("sleep"); }     // the snores that follow are ambient life, below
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

  /* ---------------- ambient life: the sounds it makes for itself when nobody is interacting ---------------- */
  var amb = { on: true, kind: "", nextT: 0, until: 0, step: 0, last: {}, lastPokeT: now(), lastHumanT: now(), spk: false, act: false };
  var EVERY = { asleep: [5000, 7500], afraid: [10000, 15500], moving: [10000, 17500], exploring: [5000, 8500], bored: [20000, 34500] };   // ms between starts
  var FIRST = { asleep: [1500, 3000], afraid: [2000, 4500], moving: [2000, 5000], exploring: [2000, 4500], bored: [500, 4000] };          // ms before the first one
  function sense(n) {                                    // is a person talking to it, or is it talking?
    amb.spk = !!call("speaking") && n > selfUntil; amb.act = !!call("active");
    if (amb.spk || amb.act) amb.lastHumanT = n;
  }
  function lifeAt(n) {
    var m;
    if (!amb.on || hs.on || call("awake") === false) return "";
    if (amb.spk || amb.act) return "";
    if (n - amb.lastPokeT < QUIET_AFTER_POKE_MS || n - amb.lastHumanT < SETTLE_MS) return "";
    m = mind();
    if (m.asleep || dozing) return "asleep";
    if (m.emo === "scared") return "afraid";
    if (m.looking) return "exploring";
    if (m.moving) return "moving";
    return n - amb.lastHumanT >= BORED_AFTER_MS ? "bored" : "idle";
  }
  function tickAmbient() {
    var n = now(), ok = audible(), k, ac, name, label, ms;
    if (!ok && (n < busyUntil || n < amb.until)) hush();  // switched to silent or muted mid-sound
    sense(n);
    if (amb.spk || amb.act) cutAmbient();
    k = lifeAt(n);
    if (k !== amb.kind) {
      amb.kind = k; amb.step = 0;
      if (FIRST[k]) amb.nextT = Math.max(n + rnd(FIRST[k][0], FIRST[k][1]), (amb.last[k] || 0) + EVERY[k][0]);
    }
    if (!ok || !EVERY[k]) return;
    if (n < busyUntil + AFTER_PHRASE_MS || n < amb.until || n < amb.nextT) return;   // never over a phrase or on its heels, never early
    if (root && root.document && root.document.hidden) return;
    ac = call("ctx"); if (!ac || (ac.state && ac.state !== "running")) return;   // no pile-up on an audio clock that is not running
    if (k === "asleep") { name = "snore"; label = "snoring"; }
    else if (k === "afraid") { name = "hum_afraid"; label = "humming nervously"; }
    else if (k === "bored") { name = "hum_bored"; label = "humming to itself"; }
    else if (k === "moving") {
      if (n - (amb.last.hum_walk || 0) < EVERY.moving[0]) { amb.nextT = amb.last.hum_walk + EVERY.moving[0]; return; }
      name = "hum_walk"; label = "humming as it goes";
    }
    else if (amb.step % 2 && n - (amb.last.hum_walk || 0) >= EVERY.moving[0]) { name = "hum_walk"; label = "humming while it explores"; }
    else { name = "explore"; label = "beeping as it explores"; }
    ms = launch(PHRASES[name], name, label, true, false);
    if (!ms) { amb.nextT = n + 1000; return; }
    amb.step++; amb.last[k] = n; amb.last[name] = n; amb.lastName = name;
    amb.nextT = n + rnd(EVERY[k][0], EVERY[k][1]);
  }
  function ambient(on) {
    if (on !== undefined) { amb.on = !!on; if (!amb.on) cutAmbient(); }
    return amb.on;
  }
  function life() { var n = now(); sense(n); return lifeAt(n); }

  /* ---------------- motion: shake, drop, pick-up ---------------- */
  var mo = { seen: 0, fallN: 0, falling: 0, peaks: [], dropT: 0, shakeT: 0, lin: 0, rot: 0, stillSince: 0 };
  function onMotion(ev) {
    var a = ev.accelerationIncludingGravity; if (!a || a.x == null) return;
    var t = now(), mag = Math.sqrt(a.x * a.x + a.y * a.y + a.z * a.z), lin = Math.abs(mag - 9.81);
    var r = ev.rotationRate || {}, rot = Math.abs(r.alpha || 0) + Math.abs(r.beta || 0) + Math.abs(r.gamma || 0);
    mo.seen = t; mo.lin = lin; mo.rot = rot;
    carryFeed(t, lin, rot);
    if (lin > 1.5 || rot > 40) { lastActive = t; if (dozing && lin > 2.5) poke(); }
    if (lin < 0.5 && rot < 12) { if (!mo.stillSince) mo.stillSince = t; } else mo.stillSince = 0;
    if (!call("awake")) return;
    if (hs.on) { mo.falling = 0; mo.fallN = 0; hsMotion(t, lin, rot); return; }   // the game: no drop or shake sounds, only "was I picked up?"
    // dropped: near-weightless for a moment, then the bump
    if (mag < 2.2) { mo.fallN++; if (mo.fallN >= 4 && !mo.falling) mo.falling = t; }
    else {
      if (mo.falling && t - mo.dropT > 3000) { mo.dropT = t; mo.falling = 0; mo.peaks = []; play("error"); call("eyes", "ouch"); }
      mo.falling = 0; mo.fallN = 0;
    }
    // shaken: three strong jolts within a second
    if (mag - 9.81 > 9 && !mo.fallN && t - mo.dropT > 2000) {   // hard jolts only: a fall's weightless moment is not a shake
      mo.peaks.push(t); mo.peaks = mo.peaks.filter(function (p) { return t - p < 1000; });
      if (mo.peaks.length >= 3 && t - mo.shakeT > 2500) { mo.shakeT = t; mo.peaks = []; play("wow"); call("eyes", "wow"); }
    }
  }

  /* ---------------- hide-and-seek ---------------- */
  var HS_STILL_MS = 5000, HS_EVERY_S = 30, HS_NO_MOVE_MS = 120000, HS_MAX_S = 1800;
  var hs = { on: false, phase: "", t0: 0, next: HS_EVERY_S, timer: 0, started: 0, freeT: 0, quietUntil: 0 };
  function hsStart() {
    hush();                                               // whatever was sounding stops: the game is quiet from here
    hs.on = true; hs.phase = "placing"; hs.started = now(); hs.t0 = 0; hs.next = HS_EVERY_S; hs.freeT = 0; hs.quietUntil = 0;
    lastActive = now(); dozing = false; amb.lastPokeT = amb.lastHumanT = lastActive;
    call("eyes", "happy");
    clearInterval(hs.timer); hs.timer = setInterval(hsTick, 250);
  }
  function hsStop(found) {
    if (!hs.on) return; hs.on = false; clearInterval(hs.timer);
    lastActive = now(); amb.lastPokeT = amb.lastHumanT = lastActive;
    if (found) {
      if (H.hsFound) call("hsFound");
      else { play("found"); call("eyes", "found"); call("caption", "you found me!!"); }
    } else call("hsEnd");
  }
  function hsHide(t) { hs.phase = "hidden"; hs.t0 = t; hs.next = HS_EVERY_S; }
  function hsTick() {
    var t = now(), s, ms;
    if (!hs.on) return;
    if (hs.phase === "placing") {
      if (call("speaking")) { hs.freeT = 0; return; }     // its opening line first
      if (!hs.freeT) hs.freeT = t;
      var noSensor = !mo.seen || t - mo.seen > 2000;
      if (noSensor) { if (t - hs.freeT > HS_STILL_MS) hsHide(t); }                       // no motion sensor: it cannot tell, so it just waits 5 s
      else if (carry.t > hs.started && mo.stillSince && t - Math.max(mo.stillSince, hs.freeT) >= HS_STILL_MS) hsHide(t);   // carried off, then put down and still for 5 s
      else if (t - hs.started > HS_NO_MOVE_MS) hsHide(t);                                // never moved: it hides where it stands
      return;
    }
    s = (t - hs.t0) / 1000;
    if (s >= hs.next) {
      hs.next += HS_EVERY_S;
      ms = play("hs_whistle"); call("eyes", "whistle");
      hs.quietUntil = t + ms + 500;                       // the speaker shakes the phone a little: that is not a pick-up
    }
    if (s > HS_MAX_S) hsStop(false);                      // half an hour: give up quietly
  }
  function hsMotion(t, lin, rot) {
    var since;
    if (hs.phase !== "hidden" || t - hs.t0 < 1500 || t < hs.quietUntil) return;
    since = Math.max(hs.t0 + 500, hs.quietUntil);
    if (lin > 2.5 || rot > 90 || carry.t > since) hsStop(true);   // a jolt, or the steady movement of being carried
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
    setInterval(function () { try { if (quietInHand() && live.length) hush(); tickAmbient(); } catch (e) {} }, 400);   // picked up mid-beep: the beep stops
    watchBattery();
  }

  var api = {
    init: init, play: play, say: say, mood: mood, trouble: trouble, poke: poke,
    doing: doing, ambient: ambient, life: life, hush: hush,
    busy: function () { return now() < busyUntil; },
    inHand: inHand,
    dozing: function () { return dozing; },
    batteryLow: function () { return battLow; },
    hideSeek: { start: hsStart, stop: function () { hsStop(false); }, found: function () { hsStop(true); }, state: function () { return hs.on ? { phase: hs.phase, seconds: hs.t0 ? Math.round((now() - hs.t0) / 1000) : 0, nextWhistle: hs.next } : null; } },
    PHRASES: Object.keys(PHRASES),
    _test: { onMotion: onMotion, carry: carry, quietInHand: quietInHand, tickSleep: tickSleep, tickAmbient: tickAmbient, hsTick: hsTick, setSleepAfter: function (ms) { SLEEP_AFTER_MS = ms; }, hs: hs, setLastActive: function (v) { lastActive = v; },
      amb: amb, sayPlan: sayPlan, parseText: parseText, setDozing: function (v) { dozing = !!v; },
      render: function (name, ac, t) { var end; sink = makeSink(ac); try { end = PHRASES[name](ac, t); } finally { sink = null; } return end; } }
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (root) root.GBDroid = api;
})(typeof window === "undefined" ? null : window);
