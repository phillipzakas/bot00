/* bot00 REINFORCEMENT: a tap on the screen is a pat (praise, like petting a puppy); "stop that" is a
   telling-off. Each one is remembered with what bot00 had just said or done, so the brain can do more
   of what earned praise and less of what got it told off. Kept on this phone in localStorage
   "bot00_reinforce" (the last 30). The eyes read boost(): a glow of happiness or sadness that fades
   over about 20 seconds.
   GBReinforce.pet(what)      a pat; one record per 15 s of petting
   GBReinforce.scold(what)    a telling-off
   GBReinforce.isScold(text)  true for "stop that", "stop it", "bad bot", "don't do that", ...
   GBReinforce.boost()        -1..1, for the eyes
   GBReinforce.block()        the lines added to the brain's system prompt */
(function (root) {
  "use strict";
  var KEY = "bot00_reinforce", MAX = 30, HALF_MS = 9000;
  var log = [], glow = { v: 0, t: 0 }, lastPetT = 0;
  try { var j = JSON.parse(root.localStorage.getItem(KEY) || "[]"); if (Array.isArray(j)) log = j.filter(function (x) { return x && (x.k === "+" || x.k === "-") && typeof x.t === "number"; }).slice(-MAX); } catch (e) {}
  function save() { try { root.localStorage.setItem(KEY, JSON.stringify(log.slice(-MAX))); } catch (e) {} }
  function now() { return Date.now(); }
  function clean(s) { return String(s || "").replace(/\s+/g, " ").trim().slice(0, 120); }
  function boost() { if (!glow.t) return 0; var v = glow.v * Math.pow(0.5, (now() - glow.t) / HALF_MS); return Math.abs(v) < 0.02 ? 0 : v; }
  function setGlow(d) { var v = boost() + d; glow = { v: Math.max(-1, Math.min(1, v)), t: now() }; }
  function add(k, what) {
    log.push({ t: now(), k: k, w: clean(what) }); log = log.slice(-MAX); save();
  }
  var SCOLD = /\b(stop (that|it|doing that)|bad (bot|boy|girl|robot|bot00)|(don'?t|do not) do that|quit (it|that)|cut (it|that) out|knock (it|that) off|no no+|that'?s (bad|not nice|naughty)|naughty)\b/i;
  function ago(ms) {
    var m = Math.round(ms / 60000);
    if (m < 1) return "just now"; if (m < 60) return m + " min ago";
    var h = Math.round(m / 60); if (h < 24) return h + " h ago"; return Math.round(h / 24) + " days ago";
  }
  var api = {
    pet: function (what) {
      setGlow(0.55);
      var t = now(); if (t - lastPetT < 15000) return false;   // one record per bout of petting
      lastPetT = t; add("+", what); return true;
    },
    scold: function (what) { setGlow(-0.9); add("-", what); lastPetT = 0; return true; },
    isScold: function (text) { return SCOLD.test(String(text || "")); },
    boost: boost,
    recent: function () { return log.slice(); },
    clear: function () { log = []; save(); },
    block: function () {
      var t = now(), pos = 0, neg = 0;
      log.forEach(function (x) { if (x.k === "+") pos++; else neg++; });
      var s = "\n\n== PRAISE AND TELLING-OFF ==\nWhen your person taps your screen, that is a pat, like petting a puppy: praise for what you were just doing or saying. It feels good. Be happy, and do more of what earned it. When they say \"stop that\" (or \"stop it\", \"bad bot\", \"don't do that\"), that is a telling-off: feel sad for a moment, stop what you were doing, and do less of it.";
      var last = log.slice(-8);
      if (last.length) {
        s += "\nWhat happened lately (" + pos + (pos === 1 ? " pat, " : " pats, ") + neg + (neg === 1 ? " telling-off" : " telling-offs") + " remembered):";
        last.forEach(function (x) { s += "\n" + (x.k === "+" ? "+ petted" : "- told off") + " (" + ago(t - x.t) + ")" + (x.w ? " after you said: \"" + x.w + "\"" : ""); });
      }
      return s;
    }
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (root) root.GBReinforce = api;
})(typeof window === "undefined" ? (typeof globalThis !== "undefined" ? globalThis : null) : window);
