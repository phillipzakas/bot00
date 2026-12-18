/* bot00's human voice. The phone posts one line of text and how it should sound; this turns it into
   a WAV with a speech model on the same OpenRouter account as the brain (POST /audio/speech).
   The model reads the text word for word; "instructions" carries who is speaking (young, girl or boy),
   the mood, the pace, the pitch and the accent. Nothing here is stored except a small in-memory
   cache of recent short lines, so "Hi!!" is not bought twice. */
import crypto from 'node:crypto';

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
function pitch(t) {
  t = +t || 1.6;
  if (t < 1.25) return 'a lower, warm pitch';
  if (t < 1.5) return 'a natural, middle pitch';
  if (t < 1.8) return 'a bright, light pitch';
  return 'a high, sparkly pitch';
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
  };
}
export function voiceInstructions(v) {
  return 'You are the voice of bot00, a small friendly robot companion. Sound like a real ' +
    (v.gender === 'boy' ? 'young boy' : 'young girl') + ': natural, human and expressive, never robotic or flat. ' +
    'Mood: ' + MOODS[v.mood] + '.' + (v.emo ? ' This line feels ' + FEEL[v.emo] + '.' : '') +
    ' Speak ' + pace(v.speed) + ', in ' + pitch(v.tone) + '.' +
    ' Accent: speak with ' + ACCENTS[v.accent] + ', in pronunciation and inflection.' +
    ' Say the words exactly as written.';
}

const cache = new Map();   // key -> Buffer, newest last
const CACHE_MAX = 60, CACHE_TEXT = 80;

export function makeVoice({ baseUrl, apiKey, model, girl, boy, origin, fetchImpl }) {
  const f = fetchImpl || fetch;
  return async function voice(j) {
    const v = cleanVoice(j);
    if (!v.text) return { status: 400, error: 'no text' };
    if (!apiKey) return { status: 501, error: 'the voice needs the server LLM_API_KEY' };
    const instructions = voiceInstructions(v);
    const who = v.gender === 'boy' ? boy : girl;
    const key = crypto.createHash('sha1').update([model, who, instructions, v.text].join('\n')).digest('hex');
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
      if (v.text.length <= CACHE_TEXT) { cache.set(key, buf); if (cache.size > CACHE_MAX) cache.delete(cache.keys().next().value); }
      return { status: 200, wav: buf };
    } catch (e) {
      return { status: 504, error: e && e.name === 'AbortError' ? 'the voice took too long' : 'voice request failed' };
    } finally { clearTimeout(to); }
  };
}
