/* bot00's voice. The phone posts one line of text and how it should sound; this turns it into a WAV.
   Two steps: a speech model on the same OpenRouter account as the brain (POST /audio/speech) reads the
   line word for word as a very young, eager little character ("instructions" carries who is speaking,
   the mood, the pace and the accent), then voice-fx.mjs makes it the little robot: each line's pitch
   is moved up to the same small-creature height (so it never sounds like an adult), and a light robot
   colour is laid on it. How much robot ("little", "some", "lot") is the phone's choice. In whisper
   mode the voicing is taken out (a real whisper) and the level is a quarter of normal.
   The recipes below were picked by a design team and listening tests, then corrected by a person's
   ear: the AI listeners could not hear a loudness flutter, so measure (and listen) before trusting them.
   Nothing here is stored except a small in-memory cache of recent short lines. */
import crypto from 'node:crypto';
import { applyFx } from './voice-fx.mjs';

export const ACCENTS = {
  american: 'a General American accent',
  english: 'an English (southern British) accent',
  australian: 'an Australian accent',
  italian: 'a clear Italian accent: Italian vowels, rhythm and melody',
  russian: 'a clear Russian accent: Russian consonants, rolled r and intonation',
  greek: 'a clear Greek accent: Greek vowels, rhythm and intonation',
  german: 'a clear German accent: German consonants and intonation',
  spanish: 'a clear Spanish accent: Spanish vowels, rhythm and melody',
};
const MOODS = {
  cheerful: 'cheerful, warm and bright, smiling as you speak',
  calm: 'calm, gentle and soft',
  sleepy: 'sleepy and dozy, a little yawny',
  silly: 'silly, giggly and bouncy',
  shy: 'shy, quiet and careful',
  excited: 'very excited and full of energy',
  sad: 'a little sad and small',
};
const FEEL = {   // the feeling of this one line, from the brain
  happy: 'happy', curious: 'curious and wondering', calm: 'calm', alert: 'alert and surprised',
  scared: 'scared and shaky', sleepy: 'sleepy', tired: 'tired',
};
function pace(s) {
  s = +s || 1;
  if (s < 0.72) return 'very slowly, with clear pauses';
  if (s < 0.92) return 'slowly and unhurried';
  if (s < 1.1) return 'at a natural, relaxed pace';
  if (s < 1.28) return 'a little quickly';
  return 'quickly';
}
/* The request the phone sends, cleaned to known values. */
export function cleanVoice(j) {
  j = j && typeof j === 'object' ? j : {};
  return {
    text: String(j.text || '').replace(/\s+/g, ' ').trim().slice(0, 600),
    gender: j.gender === 'boy' ? 'boy' : 'girl',
    mood: MOODS[j.mood] ? j.mood : 'cheerful',
    accent: ACCENTS[j.accent] ? j.accent : 'american',
    emo: FEEL[j.emo] ? j.emo : '',
    speed: Math.max(0.5, Math.min(1.6, +j.speed || 1)),
    tone: Math.max(1, Math.min(2, +j.tone || 1.6)),
    robot: ROBOT[j.robot] ? j.robot : 'some',
    whisper: !!(j.whisper && j.whisper !== '0'),
  };
}
/* Who is speaking. This is the base of every line in every mood; it never names a line's words and
   never asks for a high or squeaky voice (the model then overshoots; the effects set the height). */
const CHARACTER = 'Voice of a tiny baby robot who behaves like an overjoyed puppy: tail-wagging, thrilled to learn and full of admiration for the person in front of it. ' +
  'Sound like a small child of about six, never a grown-up: light and bright in your natural speaking register, with no adult smoothness and no announcer polish. ' +
  'Put the joy into bouncy rhythm, eager quick starts and a bright stress on the word that matters, while the voice itself stays easy and unforced. ' +
  'Short phrases with a small beat between them; crisp, distinct words; do not rush. ' +
  'When the line is calm, long or sad, stay the same small child: plain, earnest, a bit unsure, in short breaths, never a soothing or storytelling adult.';
/* The effects for each amount of robot. shift.to is the speaking pitch (Hz) every line is moved to, so
   a line the model reads low is lifted more: the voice is the same small size on every line. The robot
   colour is a quiet sawtooth "shadow" that sings the voice's own melody along with it (voc, follow).
   The first version held the shadow on one note and added a 34 Hz flutter: a person heard that as
   jittery and weird (the voice was off the held note most of the time, and the flutter shook the
   loudness by a fifth), so both are gone. Nothing here may wobble the loudness. */
const robot = (voc, lp) => ({ shift: { to: 348, min: 1.1, max: 1.45 }, stretch: { keep: 0.97 }, hp: 260, lp,
  voc: { carrier: 'saw', tune: 1, follow: true, bands: 20, mix: voc }, gain: 1 });
export const ROBOT = { little: robot(0.26, 9500), some: robot(0.44, 9200), lot: robot(0.58, 9000) };
/* Whisper mode: the model whispers, then the voicing is replaced by breath noise shaped like the words
   (a real whisper, not a quiet voice), and the level is a quarter. */
const WHISPER = {
  add: 'Whisper this whole line for real: only breath, no voice at all, as if someone is asleep nearby. Go a little slower, shape every consonant clearly, and stay the same small eager child, never a hushed grown-up.',
  dsp: { shift: 1.28, stretch: { keep: 1.05 }, hp: 380, lp: 8500, voc: { carrier: 'noise', bands: 24, mix: 1 }, gain: 0.25 },
};
const BOY = { max: 1.6 };                 // a boy's voice starts lower: allow a larger shift to reach the same height
/*}RECIPES*/
export function voiceInstructions(v) {
  return CHARACTER + ' This character is a ' + (v.gender === 'boy' ? 'little boy' : 'little girl') + '.' +
    ' Mood: ' + MOODS[v.mood] + '.' + (v.emo ? ' This line feels ' + FEEL[v.emo] + '.' : '') +
    ' Speak ' + pace(v.speed) + '.' +
    ' Accent: speak with ' + ACCENTS[v.accent] + ', in pronunciation and inflection.' +
    (v.whisper ? ' ' + WHISPER.add : '') +
    ' Say the words exactly as written.';
}
/* The effects for this line: the robot amount, the tone slider (1-2, 1.6 is as designed) moving the
   pitch a little, a boy's larger shift, and the whisper changes on top. */
export function voiceDsp(v) {
  const d = JSON.parse(JSON.stringify(ROBOT[v.robot] || ROBOT.some));
  if (d.shift && typeof d.shift === 'object') {
    d.shift.to = Math.round(d.shift.to * (0.85 + 0.25 * (v.tone - 1)));   // tone 1 = 15% lower, 1.6 = as designed, 2 = 10% higher
    if (v.gender === 'boy') d.shift.max = Math.max(d.shift.max || 0, BOY.max);
  }
  return v.whisper ? Object.assign(d, JSON.parse(JSON.stringify(WHISPER.dsp))) : d;
}

const cache = new Map();   // key -> Buffer, newest last
const CACHE_MAX = 60, CACHE_TEXT = 80;

export function makeVoice({ baseUrl, apiKey, model, girl, boy, origin, fetchImpl }) {
  const f = fetchImpl || fetch;
  return async function voice(j) {
    const v = cleanVoice(j);
    if (!v.text) return { status: 400, error: 'no text' };
    if (!apiKey) return { status: 501, error: 'the voice needs the server LLM_API_KEY' };
    const instructions = voiceInstructions(v), dsp = voiceDsp(v);
    const who = v.gender === 'boy' ? boy : girl;
    const key = crypto.createHash('sha1').update([model, who, instructions, JSON.stringify(dsp), v.text].join('\n')).digest('hex');
    const hit = cache.get(key);
    if (hit) { cache.delete(key); cache.set(key, hit); return { status: 200, wav: hit, cached: true }; }
    const ac = new AbortController(), to = setTimeout(() => ac.abort(), 20000);
    try {
      const r = await f(baseUrl + '/audio/speech', {
        method: 'POST', signal: ac.signal,
        headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + apiKey, 'HTTP-Referer': origin || 'https://localhost', 'X-Title': 'bot00' },
        body: JSON.stringify({ model, voice: who, input: v.text, instructions, response_format: 'wav' }),
      });
      const buf = Buffer.from(await r.arrayBuffer());
      if (r.status !== 200) {
        let m = ''; try { const e = JSON.parse(buf.toString()); m = (e.error && e.error.message) || e.message || ''; } catch { m = buf.toString(); }
        return { status: r.status === 401 || r.status === 402 ? r.status : 502, error: String(m).replace(/\s+/g, ' ').slice(0, 160), upstream: r.status };
      }
      if (buf.length < 100) return { status: 502, error: 'empty audio' };
      let wav = buf; try { wav = applyFx(buf, dsp); } catch { wav = buf; }   // the plain reading is better than no voice
      if (v.text.length <= CACHE_TEXT) { cache.set(key, wav); if (cache.size > CACHE_MAX) cache.delete(cache.keys().next().value); }
      return { status: 200, wav };
    } catch (e) {
      return { status: 504, error: e && e.name === 'AbortError' ? 'the voice took too long' : 'voice request failed' };
    } finally { clearTimeout(to); }
  };
}
