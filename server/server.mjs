#!/usr/bin/env node
/**
 * bot00 self-host server: one Node process for your own domain.
 *
 *   1. serves the app in ../app (the page your phone opens)
 *   2. answers the /api/* routes the app needs, with YOUR model keys kept here
 *   3. runs the robot relay (/d/<pairing code>): the chip and the phone both dial in over
 *      WebSocket and this server passes motor commands between them
 *   4. keeps everything behind an access key, so strangers cannot spend your model credits
 *
 * Settings come from environment variables (see .env.example). Run it behind Caddy, which
 * adds HTTPS: the phone's camera and mic, and the chip's relay link, all need HTTPS.
 *
 *   cd server && npm install && node --env-file=.env server.mjs
 */

import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { WebSocketServer } from 'ws';
import { makeVoice } from './voice.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const env = process.env;

const PORT = Number(env.PORT || 8080);
const HOST = env.HOST || '127.0.0.1';                       // Caddy sits in front; keep this local
const APP_DIR = path.resolve(env.APP_DIR || path.join(__dirname, '..', 'app'));
const ACCESS_KEY = (env.ACCESS_KEY || '').trim();          // what you type once on each phone
const RELAY_KEY = (env.RELAY_KEY || '').trim();            // what each robot chip carries in secrets.py
const OPEN = env.OPEN === '1';                             // 1 = no access key (local testing only)
const COOKIE_SECURE = env.COOKIE_SECURE !== '0';           // 0 only for plain-http local testing

// The brain: any OpenAI-compatible /chat/completions server. OpenRouter by default.
const LLM_BASE_URL = (env.LLM_BASE_URL || 'https://openrouter.ai/api/v1').replace(/\/+$/, '');
const LLM_API_KEY = (env.LLM_API_KEY || env.OPENROUTER_API_KEY || '').trim();
/* The human voice: a speech model on the same account as the brain (see voice.mjs). */
const VOICE_MODEL = (env.VOICE_MODEL || 'google/gemini-3.8-flash-lite-tts').trim();
const speakLine = makeVoice({ baseUrl: LLM_BASE_URL, apiKey: LLM_API_KEY, model: VOICE_MODEL,
  girl: (env.VOICE_GIRL || 'Laomedeia').trim(), boy: (env.VOICE_BOY || 'Puck').trim(), origin: env.PUBLIC_ORIGIN });
const MODELS = {
  fast: env.MODEL_FAST || 'google/gemma-4-31b-it',
  active: env.MODEL_ACTIVE || 'google/gemini-3.8-flash',
  dream: env.MODEL_DREAM || 'google/gemini-3.8-flash',
  fallback: env.MODEL_FALLBACK || 'google/gemma-4-31b-it',
};

// The ears (speech to text). Any one of these turns them on.
const WHISPER_URL = (env.WHISPER_URL || '').trim();        // your own whisper server, OpenAI style
const GROQ_API_KEY = (env.GROQ_API_KEY || '').trim();
const DEEPINFRA_API_KEY = (env.DEEPINFRA_API_KEY || '').trim();

if (!OPEN && !ACCESS_KEY) {
  console.error('Set ACCESS_KEY (or OPEN=1 for local testing only). See server/.env.example.');
  process.exit(1);
}
if (!OPEN && !RELAY_KEY) {
  console.error('Set RELAY_KEY: the robot chip sends it to join the relay. See server/.env.example.');
  process.exit(1);
}

const MAX_BODY = 25 * 1024 * 1024;   // audio clips and camera frames ride in request bodies

// ---------- access gate ----------

const COOKIE = 'bot00_access';
const COOKIE_VAL = crypto.createHmac('sha256', ACCESS_KEY || 'open').update('bot00-access-v1').digest('hex');

function safeEq(a, b) {
  const x = Buffer.from(String(a)), y = Buffer.from(String(b));
  return x.length === y.length && crypto.timingSafeEqual(x, y);
}

function cookies(req) {
  const out = {};
  for (const part of String(req.headers.cookie || '').split(';')) {
    const i = part.indexOf('=');
    if (i > 0) out[part.slice(0, i).trim()] = decodeURIComponent(part.slice(i + 1).trim());
  }
  return out;
}

function hasAccess(req) {
  return OPEN || safeEq(cookies(req)[COOKIE] || '', COOKIE_VAL);
}

function setAccessCookie(res) {
  const flags = ['Path=/', 'HttpOnly', 'SameSite=Lax', 'Max-Age=31536000'];
  if (COOKIE_SECURE) flags.push('Secure');
  res.setHeader('Set-Cookie', `${COOKIE}=${COOKIE_VAL}; ${flags.join('; ')}`);
}

const LOGIN_PAGE = (msg) => `<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>bot00</title>
<style>body{font:16px system-ui;background:#0b0b1a;color:#ddd;display:flex;min-height:100vh;align-items:center;justify-content:center;margin:0}
form{display:flex;flex-direction:column;gap:12px;width:min(320px,90vw)}input,button{font:inherit;padding:12px;border-radius:8px;border:1px solid #445}
input{background:#15152a;color:#fff}button{background:#6b5cff;color:#fff;border:0}p{color:#f88;margin:0}</style></head>
<body><form method="post" action="/login"><h2 style="margin:0">bot00</h2>${msg ? `<p>${msg}</p>` : ''}
<input name="key" type="password" placeholder="access key" autocomplete="current-password" autofocus>
<button>open</button></form></body></html>`;

function readBody(req, limit = MAX_BODY) {
  return new Promise((resolve, reject) => {
    const chunks = []; let n = 0;
    req.on('data', (c) => { n += c.length; if (n > limit) { reject(new Error('too large')); req.destroy(); } else chunks.push(c); });
    req.on('end', () => resolve(Buffer.concat(chunks)));
    req.on('error', reject);
  });
}

async function handleLogin(req, res, url) {
  if (req.method === 'POST') {
    let key = '';
    try { key = new URLSearchParams((await readBody(req, 4096)).toString()).get('key') || ''; } catch { /* empty */ }
    if (safeEq(key.trim(), ACCESS_KEY)) {
      setAccessCookie(res);
      res.writeHead(303, { Location: '/' });
      return res.end();
    }
    await new Promise((r) => setTimeout(r, 800));   // slows down guessing
    return sendHtml(res, 401, LOGIN_PAGE('wrong key'));
  }
  return sendHtml(res, 200, LOGIN_PAGE(''));
}

// ---------- small helpers ----------

function sendHtml(res, status, html) {
  res.writeHead(status, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' });
  res.end(html);
}

function sendJson(res, status, obj) {
  const body = JSON.stringify(obj);
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
  res.end(body);
}

function noContent(req, res) { req.resume(); res.writeHead(204); res.end(); }

// Pass a request on to an upstream API, streaming the answer back as it arrives.
// opts.fallback: a second body to try once if the first gets "No endpoints found" (404).
// opts.label: logs the shape (model and parameter names, never the content) of a failed call.
async function forward(req, res, target, headers, body, opts = {}) {
  let up;
  try {
    up = await fetch(target, { method: 'POST', headers, body });
    if (!up.ok && opts.label) {
      const text = await up.text();
      console.log(`[llm] ${up.status} ${opts.label}: ${text.replace(/\s+/g, ' ').slice(0, 300)}`);
      if (up.status === 404 && opts.fallback && /no endpoints found/i.test(text)) {
        up = await fetch(target, { method: 'POST', headers, body: opts.fallback });
        if (!up.ok) {
          const t2 = await up.text();
          console.log(`[llm] retry ${up.status} ${opts.label}: ${t2.replace(/\s+/g, ' ').slice(0, 300)}`);
          up = new Response(t2, { status: up.status, headers: up.headers });
        } else console.log(`[llm] retry ok without require_parameters: ${opts.label}`);
      } else up = new Response(text, { status: up.status, headers: up.headers });
    }
  } catch (e) {
    return sendJson(res, 502, { error: 'upstream unreachable', detail: String(e.cause?.code || e.message) });
  }
  const out = { 'Content-Type': up.headers.get('content-type') || 'application/json', 'Cache-Control': 'no-cache, no-transform', 'X-Accel-Buffering': 'no' };
  res.writeHead(up.status, out);
  if (typeof res.flushHeaders === 'function') res.flushHeaders();
  if (!up.body) return res.end();
  const reader = up.body.getReader();
  res.on('close', () => { try { reader.cancel(); } catch { /* gone */ } });
  try {
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      res.write(value);
    }
  } catch { /* client or upstream went away */ }
  res.end();
}

// ---------- /api ----------

function deviceDid(token) {
  return crypto.createHmac('sha256', COOKIE_VAL).update(String(token)).digest('hex').slice(0, 16);
}

let modelCache = { at: 0, data: null };
async function modelCatalog() {
  if (modelCache.data && Date.now() - modelCache.at < 3600_000) return modelCache.data;
  const r = await fetch(LLM_BASE_URL + '/models', { headers: LLM_API_KEY ? { Authorization: 'Bearer ' + LLM_API_KEY } : {} });
  if (!r.ok) throw new Error('models ' + r.status);
  const j = await r.json();
  // Only models that can do the job: no ':free' models (rate-limited, and some only make tool
  // calls), and only models that accept response_format, since every reply is strict JSON.
  const usable = (m) => !/:free$/.test(m.id) && Array.isArray(m.supported_parameters) && m.supported_parameters.includes('response_format');
  const all = (Array.isArray(j.data) ? j.data : []).filter(usable).map((m) => ({ ...m, id: m.id, name: m.name || m.id }));
  const price = (m) => Number(m.pricing?.prompt || 0) + Number(m.pricing?.completion || 0);
  const wanted = new Set(Object.values(MODELS));
  const simple = all.filter((m) => wanted.has(m.id)).sort((a, b) => price(a) - price(b));
  modelCache = { at: Date.now(), data: { simple, all } };
  return modelCache.data;
}

// OpenRouter sends one model to many providers, and some of them reject response_format
// ("response_format is not supported by the ..."), so a reply fails at random. Asking it
// to route only to providers that support every parameter in the request fixes that.
// A request that already sets provider.require_parameters is left as it is.
// What a call asked for, for the log: model, parameter names, provider settings. No messages.
function callShape(body) {
  try {
    const j = JSON.parse(body.toString('utf8'));
    const img = JSON.stringify(j.messages || []).includes('image_url');
    const keys = Object.keys(j).filter((k) => k !== 'messages' && k !== 'model' && k !== 'provider');
    const extra = keys.map((k) => (k === 'reasoning' || k === 'response_format' ? `${k}=${JSON.stringify(j[k]).slice(0, 80)}` : k));
    return `${j.model} [${extra.join(', ')}]${img ? ' +image' : ''}${j.provider ? ' provider=' + JSON.stringify(j.provider) : ''}`;
  } catch { return 'unparsed body'; }
}

function requireParams(body) {
  try {
    const j = JSON.parse(body.toString('utf8'));
    if (!j || typeof j !== 'object' || !j.response_format) return body;
    j.provider = j.provider && typeof j.provider === 'object' ? j.provider : {};
    if (j.provider.require_parameters === undefined) j.provider.require_parameters = true;
    return Buffer.from(JSON.stringify(j));
  } catch { return body; }
}

async function handleApi(req, res, url) {
  const p = url.pathname;

  if (p === '/api/config') {
    return sendJson(res, 200, { ok: true, ...MODELS });
  }

  // A phone gets a device token (its relay and journal id). No credits, no balance:
  // this is a private, single-key server.
  if (p === '/api/device') {
    if (req.method === 'POST') {
      req.resume();
      const token = crypto.randomBytes(24).toString('hex');
      return sendJson(res, 200, { ok: true, token, did: deviceDid(token) });
    }
    const tok = String(req.headers['x-pb-device'] || '');
    return sendJson(res, 200, {
      ok: true, did: tok ? deviceDid(tok) : undefined,
    });
  }

  if ((p === '/api/llm' || p === '/api/llm-stream') && req.method === 'POST') {
    const target = url.searchParams.get('target') || '';
    let body;
    try { body = await readBody(req); } catch { return sendJson(res, 413, { error: 'too large' }); }

    if (target === 'openrouter') {
      const key = String(req.headers['x-openrouter-key'] || '').trim() || LLM_API_KEY;   // a phone's own key wins
      const h = { 'Content-Type': 'application/json' };
      if (key) h.Authorization = 'Bearer ' + key;
      if (LLM_BASE_URL.includes('openrouter.ai')) {
        h['HTTP-Referer'] = env.PUBLIC_ORIGIN || 'https://localhost'; h['X-Title'] = 'bot00';
        const strict = requireParams(body);
        const opts = { label: callShape(strict) };
        if (strict !== body) opts.fallback = body;   // only undo what this server added
        return forward(req, res, LLM_BASE_URL + '/chat/completions', h, strict, opts);
      }
      return forward(req, res, LLM_BASE_URL + '/chat/completions', h, body, { label: callShape(body) });
    }

    if (target === 'groq-audio' || target === 'deepinfra-audio') {
      const ct = String(req.headers['content-type'] || '');
      if (WHISPER_URL) return forward(req, res, WHISPER_URL, { 'Content-Type': ct }, body);
      if (target === 'groq-audio' && GROQ_API_KEY) {
        return forward(req, res, 'https://api.groq.com/openai/v1/audio/transcriptions', { 'Content-Type': ct, Authorization: 'Bearer ' + GROQ_API_KEY }, body);
      }
      if (target === 'deepinfra-audio' && DEEPINFRA_API_KEY) {
        return forward(req, res, 'https://api.deepinfra.com/v1/openai/audio/transcriptions', { 'Content-Type': ct, Authorization: 'Bearer ' + DEEPINFRA_API_KEY }, body);
      }
      return sendJson(res, 501, { error: 'speech-to-text is not set up on this server' });
    }

    return sendJson(res, 501, { error: 'unknown target', target });
  }

  if (p === '/api/voice' && req.method === 'POST') {
    let j;
    try { j = JSON.parse((await readBody(req, 8192)).toString('utf8')); } catch { return sendJson(res, 400, { error: 'bad request' }); }
    const t0 = Date.now(), out = await speakLine(j);
    if (out.status !== 200) {
      console.log(`[voice] ${out.status}${out.upstream ? ' upstream ' + out.upstream : ''} ${out.error}`);   // never the words
      return sendJson(res, out.status, { error: out.error });
    }
    if (!out.cached && Date.now() - t0 > 4000) console.log(`[voice] slow ${Date.now() - t0}ms for ${String(j.text || '').length} chars`);
    res.writeHead(200, { 'Content-Type': 'audio/wav', 'Content-Length': out.wav.length, 'Cache-Control': 'no-store' });
    return res.end(out.wav);
  }

  // How a voice line played on the phone (which route, clip length against real time, the audio clock).
  // Numbers and short codes only, never words; one line in this server's own log. Nothing is stored.
  if (p === '/api/voicelog' && req.method === 'POST') {
    try {
      const j = JSON.parse((await readBody(req, 1024)).toString('utf8')), out = [];
      for (const k of ['p', 'why', 'arm', 'dur', 'wall', 'rc', 're', 'wd', 'bad', 'rm', 'sr', 'cs', 'cr', 'mic', 'mf', 'pz', 'fed', 'as', 'ios', 'os']) {
        const v = j[k];
        if (typeof v === 'number' && Number.isFinite(v)) out.push(k + '=' + (+v.toFixed(2)));
        else if (typeof v === 'string' && /^[\w .-]{1,20}$/.test(v)) out.push(k + '=' + v);
      }
      if (out.length) console.log('[voiceplay] ' + out.join(' '));
    } catch { /* not worth an answer */ }
    res.writeHead(204); return res.end();
  }

  if (p === '/api/models') {
    try { return sendJson(res, 200, await modelCatalog()); }
    catch (e) { return sendJson(res, 502, { error: String(e.message) }); }
  }

  if (p === '/api/gallery') return sendJson(res, 200, { entries: [] });

  // Telemetry the hosted app sends home. Nothing is stored.
  if (['/api/hit', '/api/ev', '/api/journal', '/api/log', '/api/events', '/api/episodes'].includes(p)) {
    return noContent(req, res);
  }

  req.resume();
  return sendJson(res, 501, { error: 'not available on this server', path: p });
}

// ---------- static app ----------

const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png',
  '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.ico': 'image/x-icon',
  '.woff2': 'font/woff2', '.woff': 'font/woff', '.mp4': 'video/mp4', '.wav': 'audio/wav',
  '.mp3': 'audio/mpeg', '.wasm': 'application/wasm', '.onnx': 'application/octet-stream',
  '.tflite': 'application/octet-stream', '.txt': 'text/plain; charset=utf-8',
};

function serveStatic(req, res, url) {
  let rel;
  try { rel = decodeURIComponent(url.pathname); } catch { return sendJson(res, 400, { error: 'bad path' }); }
  if (rel.includes('\0')) return sendJson(res, 400, { error: 'bad path' });
  if (rel === '/' || rel === '/index.html') rel = '/v3/next.html';
  let file = path.resolve(APP_DIR, '.' + rel);
  if (file !== APP_DIR && !file.startsWith(APP_DIR + path.sep)) return sendJson(res, 403, { error: 'forbidden' });
  fs.stat(file, (err, st) => {
    if (!err && st.isDirectory()) { file = path.join(file, 'index.html'); st = fs.existsSync(file) ? fs.statSync(file) : null; }
    if (err || !st || !st.isFile()) { res.writeHead(404, { 'Content-Type': 'text/plain' }); return res.end('not found'); }
    res.writeHead(200, {
      'Content-Type': MIME[path.extname(file).toLowerCase()] || 'application/octet-stream',
      'Content-Length': st.size,
      'Cache-Control': 'no-cache',
    });
    if (req.method === 'HEAD') return res.end();
    fs.createReadStream(file).pipe(res);
  });
}

// ---------- HTTP ----------

const server = http.createServer(async (req, res) => {
  let url;
  try { url = new URL(req.url || '/', 'http://x'); } catch { return sendJson(res, 400, { error: 'bad url' }); }
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('Referrer-Policy', 'same-origin');

  if (url.pathname === '/healthz') return sendJson(res, 200, { ok: true, chips: rooms.size });
  if (url.pathname === '/login') return handleLogin(req, res, url);

  if (!hasAccess(req)) {
    req.resume();
    if (url.pathname.startsWith('/api/')) return sendJson(res, 401, { error: 'sign in first' });
    res.writeHead(303, { Location: '/login' });
    return res.end();
  }

  try {
    if (url.pathname.startsWith('/api/')) return await handleApi(req, res, url);
    return serveStatic(req, res, url);
  } catch (e) {
    console.error(e);
    if (!res.headersSent) sendJson(res, 500, { error: 'server error' });
    else res.end();
  }
});

// ---------- relay ----------
//
// Same wire protocol as the hosted relay (see app/relay-transport.js and firmware/relay_chip.py):
// both sides open wss://<host>/d/<pairing code>. The chip proves itself with ?k=RELAY_KEY, the
// phone with its access cookie. The relay
//   - tells phones {"t":"status","awake":0|1} when the chip comes and goes
//   - answers the chip's exact '{"t":"hb"}' with '{"t":"hb_ack"}'
//   - sends phones {"t":"alive","quiet_ms"} every 30 s for a chip that sends heartbeats
//   - drops a chip that has been silent for 45 s (a robot that lost power never says goodbye)

const HB_TEXT = '{"t":"hb"}';
const HB_ACK = '{"t":"hb_ack"}';
const CHIP_SILENT_MS = 45_000;
const ALIVE_MS = 30_000;
const MAX_FRAME = 64 * 1024;

const rooms = new Map();   // code -> { chip: ws|null, chipBoot, chipHb, lastRx, phones: Set<ws> }
function room(code) {
  let r = rooms.get(code);
  if (!r) { r = { chip: null, chipBoot: undefined, chipHb: false, lastRx: 0, phones: new Set() }; rooms.set(code, r); }
  return r;
}
function tidy(code) {
  const r = rooms.get(code);
  if (r && !r.chip && r.phones.size === 0) rooms.delete(code);
}
function toPhones(r, text) {
  for (const p of r.phones) if (p.readyState === 1) p.send(text);
}
function statusText(r) {
  const awake = r.chip && r.chip.readyState === 1 ? 1 : 0;
  const m = { t: 'status', awake };
  if (awake && r.chipBoot !== undefined) m.boot = r.chipBoot;
  return JSON.stringify(m);
}

const wss = new WebSocketServer({ noServer: true, perMessageDeflate: false, maxPayload: MAX_FRAME });

server.on('upgrade', (req, socket, head) => {
  let url;
  try { url = new URL(req.url || '/', 'http://x'); } catch { socket.destroy(); return; }
  const m = /^\/d\/([A-Za-z0-9_-]{1,40})$/.exec(url.pathname);
  if (!m) { socket.write('HTTP/1.1 404 Not Found\r\n\r\n'); socket.destroy(); return; }
  const code = m[1].toLowerCase();
  const k = url.searchParams.get('k');
  let role = null;
  if (k !== null) { if (OPEN || safeEq(k, RELAY_KEY)) role = 'chip'; }
  else if (hasAccess(req)) role = 'phone';
  if (!role) {
    // Say so in the log (once a minute per code): a robot that cannot pair is nearly always one of these two.
    const why = k !== null ? 'chip refused: its RELAY_KEY (firmware secrets.py) is not this server\'s' : 'phone refused: not signed in';
    const at = refusedAt.get(code + why) || 0;
    if (Date.now() - at > 60_000) { refusedAt.set(code + why, Date.now()); if (refusedAt.size > 200) refusedAt.clear(); console.log(`relay: ${code} ${why}`); }
    socket.write('HTTP/1.1 401 Unauthorized\r\n\r\n'); socket.destroy(); return;
  }
  wss.handleUpgrade(req, socket, head, (ws) => (role === 'chip' ? onChip(ws, code) : onPhone(ws, code)));
});
const refusedAt = new Map();

function onChip(ws, code) {
  const r = room(code);
  if (r.chip && r.chip !== ws) { try { r.chip.close(4000, 'replaced'); } catch { /* gone */ } }
  r.chip = ws; r.chipBoot = undefined; r.chipHb = false; r.lastRx = Date.now();
  console.log(`relay: chip ${code} connected`);

  ws.on('message', (data, isBinary) => {
    if (r.chip !== ws) return;
    r.lastRx = Date.now();
    if (isBinary) return;
    const text = data.toString();
    if (text === HB_TEXT) { ws.send(HB_ACK); return; }
    let msg; try { msg = JSON.parse(text); } catch { return; }
    if (!msg || typeof msg !== 'object') return;
    if (msg.t === 'hello') {
      r.chipBoot = msg.boot;
      r.chipHb = Array.isArray(msg.caps) && msg.caps.includes('hb');
      toPhones(r, statusText(r));
      return;
    }
    toPhones(r, text);   // acks, wifi_status and anything newer firmware sends
  });
  ws.on('pong', () => { if (r.chip === ws) r.lastRx = Date.now(); });
  ws.on('close', () => {
    if (r.chip !== ws) return;
    r.chip = null; r.chipBoot = undefined;
    console.log(`relay: chip ${code} gone`);
    toPhones(r, statusText(r));
    tidy(code);
  });
  ws.on('error', () => {});
  toPhones(r, statusText(r));
}

function onPhone(ws, code) {
  const r = room(code);
  r.phones.add(ws);
  console.log(`relay: phone joined ${code} (its chip is ${r.chip && r.chip.readyState === 1 ? 'connected' : 'NOT connected'})`);
  ws.on('message', (data, isBinary) => {
    if (isBinary) return;
    const text = data.toString();
    let msg; try { msg = JSON.parse(text); } catch { return; }
    if (!msg || typeof msg !== 'object') return;
    if (msg.t === 'attach') { ws.send(statusText(r)); }
    if (r.chip && r.chip.readyState === 1) r.chip.send(text);
  });
  ws.on('close', () => { r.phones.delete(ws); tidy(code); });
  ws.on('error', () => {});
}

// Drop silent chips; tell phones a heartbeating chip is still there.
let aliveTick = 0;
setInterval(() => {
  const now = Date.now();
  aliveTick += 5000;
  const sendAlive = aliveTick >= ALIVE_MS;
  if (sendAlive) aliveTick = 0;
  for (const [, r] of rooms) {
    if (!r.chip) continue;
    const quiet = now - r.lastRx;
    if (quiet > CHIP_SILENT_MS) { try { r.chip.terminate(); } catch { /* gone */ } continue; }
    if (sendAlive && r.chipHb) toPhones(r, JSON.stringify({ t: 'alive', quiet_ms: quiet }));
  }
}, 5000).unref();

server.listen(PORT, HOST, () => {
  console.log(`bot00 server on http://${HOST}:${PORT}`);
  console.log(`  app:    ${APP_DIR}`);
  console.log(`  brain:  ${LLM_BASE_URL} (${LLM_API_KEY ? 'server key set' : 'NO server key: phones need their own'})`);
  console.log(`  models: ${JSON.stringify(MODELS)}`);
  console.log(`  ears:   ${WHISPER_URL || (GROQ_API_KEY && 'groq') || (DEEPINFRA_API_KEY && 'deepinfra') || 'off'}`);
  console.log(`  access: ${OPEN ? 'OPEN (no key, testing only)' : 'access key required'}`);
});
