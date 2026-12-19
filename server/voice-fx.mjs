/* bot00 voice effects: turns the speech model's WAV into the little robot's voice.
   Plain JavaScript on mono samples, no dependencies. A recipe ("dsp") is a small object; every block
   is optional and they run in this order:
     shift    1.0-1.6        resample: pitch AND formants up (a smaller body), and that much faster
              or {to, min, max}: measure this line's own speaking pitch and shift it so the
              middle lands on `to` Hz, never less than min or more than max. The speech model
              reads some lines much higher than others; this keeps the little voice the same size.
     stretch  0.7-1.6        longer or shorter without changing pitch (gives back the time shift took)
              or {keep}: stretch so the line ends up `keep` times as long as the speech model read it
     hp, lp   Hz             high-pass and low-pass
     ring     {hz, mix}      ring modulation (a buzz or metallic edge)
     comb     {ms, fb, mix}  a short feedback delay: a small tin-body resonance. {tune: n} instead of ms
                             tunes it to n times the line's speaking pitch
     voc      {carrier, hz, bands, mix}   channel vocoder; carrier "saw" or "square" at hz is a robot
                             note ({tune: n} instead of hz: n times the line's speaking pitch),
                             "noise" takes the voicing out: a real whisper
     crush    {bits, hold}   fewer bits, held samples: digital grit
     trem     {hz, depth}    amplitude wobble
     gain     0-1            final level (1 = full; whisper mode uses 0.25 or less)
   applyFx(wavBuffer, dsp) returns a 16-bit mono WAV. */

function num(v, lo, hi, d) { v = +v; return Number.isFinite(v) ? Math.max(lo, Math.min(hi, v)) : d; }

/* A recipe cleaned to known blocks and safe ranges. */
export function cleanDsp(d) {
  d = d && typeof d === 'object' ? d : {};
  const o = {};
  if (d.shift && typeof d.shift === 'object') { const lo = num(d.shift.min, 0.8, 1.8, 1.08), hi = num(d.shift.max, 0.8, 1.8, 1.42); o.shift = { to: num(d.shift.to, 120, 700, 350), min: Math.min(lo, hi), max: Math.max(lo, hi) }; }
  else if (d.shift != null) o.shift = num(d.shift, 0.7, 1.8, 1);
  if (d.stretch && typeof d.stretch === 'object') o.stretch = { keep: num(d.stretch.keep, 0.6, 1.5, 1) };
  else if (d.stretch != null) o.stretch = num(d.stretch, 0.6, 1.8, 1);
  if (d.hp != null) o.hp = num(d.hp, 20, 2000, 150);
  if (d.lp != null) o.lp = num(d.lp, 1500, 16000, 9000);
  if (d.ring && typeof d.ring === 'object') o.ring = { hz: num(d.ring.hz, 5, 4000, 60), mix: num(d.ring.mix, 0, 1, 0.2) };
  if (d.comb && typeof d.comb === 'object') o.comb = { ms: num(d.comb.ms, 0.5, 20, 3), tune: d.comb.tune != null ? num(d.comb.tune, 0.25, 4, 1) : 0, fb: num(d.comb.fb, 0, 0.9, 0.3), mix: num(d.comb.mix, 0, 1, 0.25) };
  if (d.voc && typeof d.voc === 'object') {
    const c = d.voc.carrier === 'noise' || d.voc.carrier === 'square' ? d.voc.carrier : 'saw';
    o.voc = { carrier: c, hz: num(d.voc.hz, 60, 900, 260), tune: d.voc.tune != null ? num(d.voc.tune, 0.25, 4, 1) : 0, bands: Math.round(num(d.voc.bands, 6, 28, 16)), mix: num(d.voc.mix, 0, 1, 0.2) };
  }
  if (d.crush && typeof d.crush === 'object') o.crush = { bits: Math.round(num(d.crush.bits, 4, 16, 12)), hold: Math.round(num(d.crush.hold, 1, 8, 1)) };
  if (d.trem && typeof d.trem === 'object') o.trem = { hz: num(d.trem.hz, 0.5, 60, 8), depth: num(d.trem.depth, 0, 1, 0.2) };
  if (d.gain != null) o.gain = num(d.gain, 0, 1, 1);
  return o;
}

/* ---------- WAV in and out ---------- */
export function parseWav(buf) {
  if (!buf || buf.length < 44 || buf.toString('ascii', 0, 4) !== 'RIFF' || buf.toString('ascii', 8, 12) !== 'WAVE') return null;
  let p = 12, fmt = null, data = null;
  while (p + 8 <= buf.length) {
    const id = buf.toString('ascii', p, p + 4); let size = buf.readUInt32LE(p + 4); const body = p + 8;
    if (size > buf.length - body) size = buf.length - body;          // a streamed file may say 0xFFFFFFFF
    if (id === 'fmt ') fmt = { format: buf.readUInt16LE(body), ch: buf.readUInt16LE(body + 2), rate: buf.readUInt32LE(body + 4), bits: buf.readUInt16LE(body + 14) };
    else if (id === 'data') { data = { at: body, size }; break; }
    p = body + size + (size & 1);
  }
  if (!fmt || !data || !fmt.ch || !fmt.rate) return null;
  const bytes = fmt.bits >> 3, frame = bytes * fmt.ch, n = Math.floor(data.size / frame);
  const x = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    let s = 0;
    for (let c = 0; c < fmt.ch; c++) {
      const q = data.at + i * frame + c * bytes;
      if (fmt.format === 3 && fmt.bits === 32) s += buf.readFloatLE(q);
      else if (fmt.bits === 16) s += buf.readInt16LE(q) / 32768;
      else if (fmt.bits === 24) s += buf.readIntLE(q, 3) / 8388608;
      else if (fmt.bits === 32) s += buf.readInt32LE(q) / 2147483648;
      else if (fmt.bits === 8) s += (buf.readUInt8(q) - 128) / 128;
      else return null;
    }
    x[i] = s / fmt.ch;
  }
  return { rate: fmt.rate, x };
}
export function encodeWav(x, rate) {
  const n = x.length, b = Buffer.alloc(44 + n * 2);
  b.write('RIFF', 0); b.writeUInt32LE(36 + n * 2, 4); b.write('WAVE', 8); b.write('fmt ', 12); b.writeUInt32LE(16, 16);
  b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22); b.writeUInt32LE(rate, 24); b.writeUInt32LE(rate * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34);
  b.write('data', 36); b.writeUInt32LE(n * 2, 40);
  for (let i = 0; i < n; i++) { const v = Math.max(-1, Math.min(1, x[i])); b.writeInt16LE(Math.round(v * 32767), 44 + i * 2); }
  return b;
}

/* ---------- the blocks ---------- */
function biquad(x, rate, type, f0, Q) {             // RBJ cookbook
  f0 = Math.max(10, Math.min(rate * 0.49, f0));
  const w = 2 * Math.PI * f0 / rate, cs = Math.cos(w), al = Math.sin(w) / (2 * Q);
  let b0, b1, b2; const a0 = 1 + al, a1 = -2 * cs, a2 = 1 - al;
  if (type === 'lp') { b0 = (1 - cs) / 2; b1 = 1 - cs; b2 = b0; }
  else if (type === 'hp') { b0 = (1 + cs) / 2; b1 = -(1 + cs); b2 = b0; }
  else { b0 = al; b1 = 0; b2 = -al; }                // band-pass, peak gain 1
  const y = new Float32Array(x.length); let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  for (let i = 0; i < x.length; i++) {
    const v = (b0 * x[i] + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2) / a0;
    x2 = x1; x1 = x[i]; y2 = y1; y1 = v; y[i] = v;
  }
  return y;
}
function filt(x, rate, type, f0) { return biquad(biquad(x, rate, type, f0, 0.54), rate, type, f0, 1.31); }   // 4th order Butterworth

function shift(x, rate, f) {                         // read faster: pitch and formants up by f
  if (Math.abs(f - 1) < 0.005) return x;
  if (f > 1) x = filt(x, rate, 'lp', rate * 0.47 / f);
  const n = Math.floor((x.length - 1) / f), y = new Float32Array(Math.max(0, n));
  for (let i = 0; i < n; i++) { const p = i * f, k = Math.floor(p), a = p - k; y[i] = x[k] * (1 - a) + x[k + 1] * a; }
  return y;
}
function stretch(x, rate, f) {                       // WSOLA: longer or shorter, same pitch
  if (Math.abs(f - 1) < 0.01 || x.length < rate * 0.08) return x;
  const N = Math.round(rate * 0.03) & ~1, Hs = N >> 1, tol = Math.round(rate * 0.008), Ha = Hs / f;
  const y = new Float32Array(Math.ceil(x.length * f) + 2 * N), ws = new Float32Array(y.length), win = new Float32Array(N);
  for (let i = 0; i < N; i++) win[i] = 0.5 - 0.5 * Math.cos(2 * Math.PI * (i + 0.5) / N);
  let prev = 0, end = 0;
  for (let k = 0; ; k++) {
    let a = Math.round(k * Ha);
    if (k > 0) {
      const tgt = prev + Hs; let best = 0, bc = -Infinity;
      if (tgt + N < x.length) for (let d = -tol; d <= tol; d++) {
        const s = a + d; if (s < 0 || s + N >= x.length) continue;
        let c = 0; for (let i = 0; i < N; i += 2) c += x[s + i] * x[tgt + i];
        if (c > bc) { bc = c; best = d; }
      }
      a += best;
    }
    if (a + N > x.length) break;
    const o = k * Hs; if (o + N > y.length) break;
    for (let i = 0; i < N; i++) { y[o + i] += x[a + i] * win[i]; ws[o + i] += win[i]; }
    prev = a; end = o + N;
  }
  for (let i = 0; i < end; i++) if (ws[i] > 1e-3) y[i] /= ws[i];
  return y.subarray(0, end);
}
function ring(x, rate, r) {
  const y = new Float32Array(x.length), w = 2 * Math.PI * r.hz / rate;
  for (let i = 0; i < x.length; i++) y[i] = x[i] * (1 - r.mix) + x[i] * Math.sin(w * i) * r.mix;
  return y;
}
function comb(x, rate, c) {
  const D = Math.max(1, Math.round(c.ms * rate / 1000)), y = new Float32Array(x.length), z = new Float32Array(x.length);
  for (let i = 0; i < x.length; i++) { z[i] = x[i] + (i >= D ? c.fb * z[i - D] : 0); y[i] = x[i] * (1 - c.mix) + z[i] * (1 - c.fb) * c.mix; }
  return y;
}
function rms(x) { let s = 0; for (let i = 0; i < x.length; i++) s += x[i] * x[i]; return Math.sqrt(s / Math.max(1, x.length)); }
function voc(x, rate, v) {
  const n = x.length, car = new Float32Array(n);
  if (v.carrier === 'noise') { let s = 0x2545F491; for (let i = 0; i < n; i++) { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; car[i] = ((s >>> 0) / 4294967296) * 2 - 1; } }   // the same noise every time, so a line caches
  else { let ph = 0; const inc = v.hz / rate; for (let i = 0; i < n; i++) { ph += inc; if (ph >= 1) ph -= 1; car[i] = v.carrier === 'square' ? (ph < 0.5 ? 0.7 : -0.7) : 2 * ph - 1; } }
  const soft = v.carrier === 'noise';                      // a whisper: no low hum (breath has little below 300 Hz), and it must not follow each pulse of the voice
  const lo = soft ? 320 : 140, hi = Math.min(9500, rate * 0.45), ratio = Math.pow(hi / lo, 1 / v.bands), Q = Math.sqrt(ratio) / (ratio - 1);
  const wet = new Float32Array(n), ka = Math.exp(-1 / (rate * (soft ? 0.012 : 0.004))), kr = Math.exp(-1 / (rate * (soft ? 0.03 : 0.018)));
  for (let b = 0; b < v.bands; b++) {
    const fc = lo * Math.pow(ratio, b + 0.5), xb = biquad(biquad(x, rate, 'bp', fc, Q), rate, 'bp', fc, Q), cb = biquad(biquad(car, rate, 'bp', fc, Q), rate, 'bp', fc, Q);
    const cr = rms(cb) || 1; let e = 0;
    for (let i = 0; i < n; i++) { const a = Math.abs(xb[i]); e = a > e ? a + (e - a) * ka : a + (e - a) * kr; wet[i] += cb[i] / cr * e; }
  }
  const g = (rms(x) || 1e-9) / (rms(wet) || 1e-9), y = new Float32Array(n);
  for (let i = 0; i < n; i++) y[i] = x[i] * (1 - v.mix) + wet[i] * g * v.mix;
  return y;
}
function crush(x, c) {
  const y = new Float32Array(x.length), q = Math.pow(2, c.bits - 1); let held = 0;
  for (let i = 0; i < x.length; i++) { if (i % c.hold === 0) held = Math.round(x[i] * q) / q; y[i] = held; }
  return y;
}
function trem(x, rate, t) {
  const y = new Float32Array(x.length), w = 2 * Math.PI * t.hz / rate;
  for (let i = 0; i < x.length; i++) y[i] = x[i] * (1 - t.depth * (0.5 - 0.5 * Math.cos(w * i)));
  return y;
}

/* The middle speaking pitch of a line in Hz (0 when it has no voiced part): autocorrelation on
   40 ms frames of a half-rate copy. */
export function medianF0(x, rate) {
  const k = rate >= 16000 ? 2 : 1, r = rate / k, n = Math.floor(x.length / k), y = new Float32Array(n);
  for (let i = 0; i < n; i++) y[i] = k === 2 ? (x[2 * i] + x[2 * i + 1]) / 2 : x[i];
  const N = Math.round(r * 0.04), hop = Math.round(r * 0.02), lo = Math.floor(r / 800), hi = Math.ceil(r / 80), out = [], c = new Float32Array(hi + 2);
  for (let s = 0; s + N + hi < n; s += hop) {
    let e = 0; for (let i = 0; i < N; i++) e += y[s + i] * y[s + i];
    if (e / N < 1e-4) continue;
    let best = 0, bl = 0;
    for (let l = lo; l <= hi; l++) { let a = 0, b = 0; for (let i = 0; i < N; i++) { a += y[s + i] * y[s + i + l]; b += y[s + i + l] * y[s + i + l]; } c[l] = a / Math.sqrt(e * b + 1e-12); if (c[l] > best) { best = c[l]; bl = l; } }
    if (best < 0.6) continue;
    for (let l = lo + 1; l < bl; l++) if (c[l] > 0.9 * best && c[l] >= c[l - 1] && c[l] >= c[l + 1]) { bl = l; break; }   // the shortest good lag: not an octave too low
    out.push(r / bl);
  }
  if (out.length < 4) return 0;
  out.sort((p, q) => p - q); return out[out.length >> 1];
}

/* samples in, samples out. `info`, when given, is filled with what was measured and chosen. */
export function process(x, rate, dsp, info) {
  const d = cleanDsp(dsp);
  let f0 = 0;
  if ((d.shift && typeof d.shift === 'object') || (d.comb && d.comb.tune) || (d.voc && d.voc.tune)) f0 = medianF0(x, rate);
  if (d.shift && typeof d.shift === 'object') d.shift = f0 ? Math.max(d.shift.min, Math.min(d.shift.max, d.shift.to / f0)) : (d.shift.min + d.shift.max) / 2;
  if (d.stretch && typeof d.stretch === 'object') d.stretch = Math.max(0.6, Math.min(1.8, d.stretch.keep * (d.shift || 1)));
  const f1 = f0 * (d.shift || 1);                                  // the pitch the line will have after the shift
  if (d.comb && d.comb.tune && f1) d.comb.ms = Math.max(0.5, Math.min(20, 1000 / (f1 * d.comb.tune)));
  if (d.voc && d.voc.tune && f1) d.voc.hz = Math.max(60, Math.min(900, f1 * d.voc.tune));
  if (info) { info.f0 = Math.round(f0); info.shift = +(d.shift || 1).toFixed(3); info.out = Math.round(f1); }
  if (d.shift) x = shift(x, rate, d.shift);
  if (d.stretch) x = stretch(x, rate, d.stretch);
  if (d.hp) x = filt(x, rate, 'hp', d.hp);
  if (d.lp) x = filt(x, rate, 'lp', d.lp);
  if (d.ring) x = ring(x, rate, d.ring);
  if (d.comb) x = comb(x, rate, d.comb);
  if (d.voc) x = voc(x, rate, d.voc);
  if (d.crush) x = crush(x, d.crush);
  if (d.trem) x = trem(x, rate, d.trem);
  let peak = 0; for (let i = 0; i < x.length; i++) { const a = Math.abs(x[i]); if (a > peak) peak = a; }
  const g = (peak > 1e-6 ? 0.89 / peak : 1) * (d.gain == null ? 1 : d.gain);
  const y = new Float32Array(x.length); for (let i = 0; i < x.length; i++) y[i] = x[i] * g;
  const f = Math.min(y.length, Math.round(rate * 0.006));          // no click at either end
  for (let i = 0; i < f; i++) { y[i] *= i / f; y[y.length - 1 - i] *= i / f; }
  return y;
}
/* WAV in, WAV out. A file this cannot read is returned as it came. */
export function applyFx(wav, dsp, info) {
  const w = parseWav(wav); if (!w || !w.x.length) return wav;
  return encodeWav(process(w.x, w.rate, dsp, info), w.rate);
}
