// End-to-end check of server.mjs on this computer: the access gate, the API routes, the model
// proxy (against a fake model server) and the relay (a fake chip and a fake phone).
//   cd server && npm test
import { spawn } from 'node:child_process';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import WebSocket from 'ws';

const here = path.dirname(fileURLToPath(import.meta.url));
const PORT = 18080, LLM_PORT = 18081;
const BASE = `http://127.0.0.1:${PORT}`;
const ACCESS_KEY = 'test-access', RELAY_KEY = 'test-relay';
let failed = 0;
const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) failed++; };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// A fake OpenAI-style model server that streams two chunks and records what it was sent.
let llmSeen = null;
const llm = http.createServer((req, res) => {
  let b = ''; req.on('data', (c) => (b += c));
  req.on('end', () => {
    llmSeen = { path: req.url, auth: req.headers.authorization, body: b };
    res.writeHead(200, { 'Content-Type': 'text/event-stream' });
    res.write('data: {"choices":[{"delta":{"content":"hel"}}]}\n\n');
    setTimeout(() => { res.end('data: {"choices":[{"delta":{"content":"lo"}}]}\n\ndata: [DONE]\n\n'); }, 50);
  });
}).listen(LLM_PORT, '127.0.0.1');

const srv = spawn(process.execPath, [path.join(here, 'server.mjs')], {
  env: { ...process.env, PORT: String(PORT), HOST: '127.0.0.1', ACCESS_KEY, RELAY_KEY, COOKIE_SECURE: '0',
    LLM_BASE_URL: `http://127.0.0.1:${LLM_PORT}/v1`, LLM_API_KEY: 'sk-server' },
  stdio: ['ignore', 'pipe', 'inherit'],
});
await new Promise((r) => srv.stdout.once('data', r));

function wsOpen(url, headers) {
  return new Promise((resolve) => {
    const ws = new WebSocket(url, { headers });
    const msgs = [];
    ws.on('message', (d) => msgs.push(d.toString()));
    ws.on('open', () => resolve({ ws, msgs, ok: true }));
    ws.on('unexpected-response', (_q, r) => resolve({ ok: false, status: r.statusCode }));
    ws.on('error', () => resolve({ ok: false }));
  });
}
const waitFor = async (msgs, pred, ms = 2000) => {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) { const m = msgs.find(pred); if (m) return m; await sleep(20); }
  return null;
};

try {
  // gate
  let r = await fetch(BASE + '/', { redirect: 'manual' });
  check(r.status === 303 && r.headers.get('location') === '/login', 'a visitor without the key is sent to /login');
  r = await fetch(BASE + '/api/config');
  check(r.status === 401, 'the API refuses a visitor without the key');
  r = await fetch(BASE + '/login', { method: 'POST', body: 'key=wrong', headers: { 'content-type': 'application/x-www-form-urlencoded' }, redirect: 'manual' });
  check(r.status === 401, 'a wrong key is refused');
  r = await fetch(BASE + '/login', { method: 'POST', body: 'key=' + ACCESS_KEY, headers: { 'content-type': 'application/x-www-form-urlencoded' }, redirect: 'manual' });
  const cookie = (r.headers.get('set-cookie') || '').split(';')[0];
  check(r.status === 303 && cookie.startsWith('bot00_access='), 'the right key sets the access cookie');
  const H = { cookie };

  // app + API
  r = await fetch(BASE + '/', { headers: H });
  check(r.status === 200 && (await r.text()).includes('<html'), 'the app page loads with the cookie');
  r = await fetch(BASE + '/api/config', { headers: H });
  const cfg = await r.json();
  check(r.ok && cfg.fast && cfg.active && cfg.dream, 'GET /api/config gives the model lineup');
  r = await fetch(BASE + '/api/device', { method: 'POST', headers: H });
  const dev = await r.json();
  check(typeof dev.token === 'string' && /^[a-f0-9]{16}$/.test(dev.did), 'POST /api/device mints a device token');
  r = await fetch(BASE + '/api/device', { headers: { ...H, 'x-pb-device': dev.token } });
  const dj = await r.json();
  check(dj.did === dev.did && dj.hasPass === true && dj.balanceUsd > 0, 'GET /api/device: same did, a pass and a balance');

  // model proxy, streamed
  r = await fetch(BASE + '/api/llm-stream?target=openrouter', { method: 'POST', headers: { ...H, 'content-type': 'application/json' }, body: JSON.stringify({ model: 'm', messages: [] }) });
  const streamed = await r.text();
  check(r.ok && streamed.includes('hel') && streamed.includes('[DONE]'), 'the brain stream passes through');
  check(llmSeen?.path === '/v1/chat/completions' && llmSeen.auth === 'Bearer sk-server', 'the server key goes upstream, not to the phone');
  await fetch(BASE + '/api/llm?target=openrouter', { method: 'POST', headers: { ...H, 'content-type': 'application/json', 'x-openrouter-key': 'sk-phone' }, body: '{}' }).then((x) => x.text());
  check(llmSeen?.auth === 'Bearer sk-phone', "a phone's own key is used when it sends one");
  r = await fetch(BASE + '/api/llm?target=groq-audio', { method: 'POST', headers: H, body: 'x' });
  check(r.status === 501, 'ears answer 501 when no speech-to-text is set');

  // relay
  const WS = `ws://127.0.0.1:${PORT}/d/gb-abc123`;
  let bad = await wsOpen(WS + '?k=nope');
  check(!bad.ok, 'a chip with the wrong relay key is refused');
  bad = await wsOpen(WS);
  check(!bad.ok, 'a phone without the cookie is refused');

  const phone = await wsOpen(WS, H);
  check(phone.ok, 'a phone with the cookie joins');
  phone.ws.send(JSON.stringify({ t: 'attach', id: 'gb-abc123', code: 'gb-abc123' }));
  check(!!(await waitFor(phone.msgs, (m) => m === '{"t":"status","awake":0}')), 'the phone hears awake 0 before the chip is there');

  const chip = await wsOpen(WS + '?k=' + RELAY_KEY);
  check(chip.ok, 'a chip with the relay key joins');
  chip.ws.send(JSON.stringify({ t: 'hello', id: 'gb-abc123', caps: ['hb'], boot: { reset: 'power' } }));
  check(!!(await waitFor(phone.msgs, (m) => m.includes('"awake":1') && m.includes('power'))), 'the phone hears awake 1 with the boot reason');

  chip.ws.send('{"t":"hb"}');
  check(!!(await waitFor(chip.msgs, (m) => m === '{"t":"hb_ack"}')), 'the chip heartbeat gets hb_ack');

  phone.ws.send(JSON.stringify({ t: 'pose', lr: '95,85' }));
  check(!!(await waitFor(chip.msgs, (m) => m.includes('"pose"') && m.includes('95,85'))), 'a pose reaches the chip');
  chip.ws.send(JSON.stringify({ t: 'ack', rid: 7, ok: 1, queued_ms: 0 }));
  check(!!(await waitFor(phone.msgs, (m) => m.includes('"ack"') && m.includes('"rid":7'))), 'the chip ack reaches the phone');

  chip.ws.close();
  phone.msgs.length = 0;
  check(!!(await waitFor(phone.msgs, (m) => m === '{"t":"status","awake":0}')), 'the phone hears awake 0 when the chip leaves');
  phone.ws.close();
} catch (e) {
  console.error(e); failed++;
} finally {
  srv.kill(); llm.close();
}
console.log(failed ? `\n${failed} FAILED` : '\nall PASS');
process.exit(failed ? 1 : 0);
