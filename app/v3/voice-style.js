/* bot00 VOICE STYLE: the knobs in Brain → Settings → voice.
   gender "girl" or "boy"            mood   cheerful, calm, sleepy, silly, shy, excited, sad
   accent american, english, ...     tone   1 (low and warm) to 2 (high and sparkly)
   robot  "little", "some" or "lot": how robotic the little voice sounds
   Speed is the app's existing vSpeed (saved in pb2_voice), so every timing that already reads vSpeed
   stays right. All of it is sent with each line to the server voice (/api/voice), which turns it into
   directions for the speech model. The pitch/rate numbers below are only for the phone's own voice,
   the stand-in when the server voice cannot answer. Stored in localStorage "bot00_vstyle". */
(function () {
  var KEY = "bot00_vstyle";
  var DEF = { tone: 1.6, gender: "girl", mood: "cheerful", accent: "american", robot: "some" };
  var ROBOTS = [{ id: "little", say: "a little" }, { id: "some", say: "some" }, { id: "lot", say: "a lot" }];   // how much robot colour the server puts on the voice (server/voice.mjs)
  var ACCENTS = ["american", "english", "australian", "italian", "russian", "greek", "german", "spanish"];   // the same list as server/voice.mjs
  var MOODS = {
    cheerful: { p: 1.04, r: 1.0, v: 1, say: "happy and bright" },
    calm: { p: 0.97, r: 0.9, v: 1, say: "gentle and slow" },
    sleepy: { p: 0.92, r: 0.8, v: 0.85, say: "slow and dozy" },
    silly: { p: 1.12, r: 1.06, v: 1, say: "squeaky and bouncy" },
    shy: { p: 1.02, r: 0.88, v: 0.75, say: "quiet and careful" },
    excited: { p: 1.1, r: 1.08, v: 1, say: "full of energy" },
    sad: { p: 0.94, r: 0.86, v: 0.85, say: "small and blue" }
  };
  var st = Object.assign({}, DEF);
  try {
    var j = JSON.parse(localStorage.getItem(KEY) || "null");
    if (j) {
      if (typeof j.tone === "number" && isFinite(j.tone)) st.tone = Math.max(1, Math.min(2, j.tone));
      if (j.gender === "girl" || j.gender === "boy") st.gender = j.gender;
      if (ACCENTS.indexOf(j.accent) >= 0) st.accent = j.accent;
      if (MOODS[j.mood]) st.mood = j.mood;
      if (j.robot === "little" || j.robot === "some" || j.robot === "lot") st.robot = j.robot;
    }
  } catch (e) {}
  function save() { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {} }

  /* Which kind of voice a device voice is, from its name (Apple, Microsoft, Google desktop) or
     its Android voice code. "" when the name does not say. */
  var KID = /\b(ana|child|kid)\b/i;
  var GIRL = /\b(female|samantha|ava|allison|susan|victoria|karen|moira|tessa|fiona|veena|zoe|nicky|kathy|serena|kate|joelle|aria|jenny|michelle|emma|sonia|libby|natasha|clara|hazel|zira|heera|catherine|isha|amy|salli|joanna|kendra|kimberly|ivy|ruth|olivia|nora|martha|stephanie|shelley|sandy|flo|grandma|evelyn|jessica|sara|elizabeth|ashley|amber|cora|monica|nancy|jane|aoede|kore|leda|zephyr)\b/i;
  var BOY = /\b(male|alex|daniel|fred|tom|aaron|arthur|gordon|rishi|oliver|evan|nathan|reed|rocko|eddy|ralph|albert|junior|lee|james|guy|christopher|eric|steffan|davis|andrew|brian|ryan|william|liam|david|mark|george|richard|thomas|noah|grandpa|matthew|joey|justin|kevin|russell|brandon|jason|tony|roger|jacob|puck|charon|fenrir|orus)\b/i;
  var A_GIRL = /-x-(iob|iog|tpc|tpf|sfg|ioc)-/i, A_BOY = /-x-(iol|iom|tpd|iod)-/i;
  function kindOf(v) {
    if (!v) return "";
    var n = String(v.name || ""), u = String(v.voiceURI || "");
    if (KID.test(n)) return "kid";
    if (/\bfemale\b/i.test(n) || A_GIRL.test(u) || A_GIRL.test(n)) return "girl";
    if (/\bmale\b/i.test(n) || A_BOY.test(u) || A_BOY.test(n)) return "boy";
    if (GIRL.test(n)) return "girl";
    if (BOY.test(n)) return "boy";
    return "";
  }
  /* Score bonus for the automatic pick: a child voice always fits; the chosen gender fits;
     the other one is pushed down. */
  function genderScore(v) {
    var k = kindOf(v);
    if (k === "kid") return 10;
    if (!k) return 0;
    return k === st.gender ? 6 : -6;
  }
  function mood() { return MOODS[st.mood] || MOODS.cheerful; }

  window.GBVoiceStyle = {
    get: function () { return Object.assign({}, st); },
    set: function (k, v) {
      if (k === "tone") { v = +v; if (isFinite(v)) st.tone = Math.max(1, Math.min(2, v)); }
      else if (k === "gender" && (v === "girl" || v === "boy")) st.gender = v;
      else if (k === "accent" && ACCENTS.indexOf(v) >= 0) st.accent = v;
      else if (k === "mood" && MOODS[v]) st.mood = v;
      else if (k === "robot" && (v === "little" || v === "some" || v === "lot")) st.robot = v;
      else return false;
      save(); return true;
    },
    moods: function () { return Object.keys(MOODS).map(function (k) { return { id: k, say: MOODS[k].say }; }); },
    accents: function () { return ACCENTS.slice(); },
    robots: function () { return ROBOTS.slice(); },
    speedWord: function (v) { v = +v || 1; return v < 0.72 ? "very slow" : v < 0.92 ? "slow" : v < 1.1 ? "natural" : v < 1.28 ? "quick" : "fast"; },   // the same steps the server turns into a pace
    toneWord: function (t) { t = +t || 1.6; return t < 1.25 ? "low and warm" : t < 1.5 ? "middle" : t < 1.8 ? "bright" : "high and sparkly"; },
    mood: mood,
    kindOf: kindOf,
    genderScore: genderScore,
    /* The lift for one line: a real child voice needs only a little. */
    pitchFor: function (v) { return (kindOf(v) === "kid" ? 1 + (st.tone - 1) * 0.25 : st.tone) * mood().p; },
    rateFor: function () { return mood().r; },
    volumeFor: function () { return mood().v; }
  };
})();
