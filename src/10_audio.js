/* ============================================================
   JIZURA — audio: decode, energy envelope, onset, BPM & beat grid
   ============================================================ */
(() => {
'use strict';

J.analyzeAudio = async (file) => {
  const buf = await file.arrayBuffer();
  const AC = window.AudioContext || window.webkitAudioContext;
  const ac = new AC();
  let audioBuffer;
  try { audioBuffer = await ac.decodeAudioData(buf.slice(0)); } finally { try { ac.close(); } catch (e) {} }
  const sr = audioBuffer.sampleRate, len = audioBuffer.length, ch = audioBuffer.numberOfChannels;
  const mono = new Float32Array(len);
  for (let c = 0; c < ch; c++) { const d = audioBuffer.getChannelData(c); for (let i = 0; i < len; i++) mono[i] += d[i] / ch; }
  const rate = 50, hop = Math.round(sr / rate), n = Math.floor(len / hop);
  const energy = new Float32Array(n), flux = new Float32Array(n);
  let prevHP = 0, prevX = 0;
  for (let f = 0; f < n; f++) {
    let e = 0, eh = 0;
    for (let i = f * hop, end = Math.min(len, (f + 1) * hop); i < end; i++) {
      const x = mono[i]; e += x * x;
      const hp = 0.92 * (prevHP + x - prevX); prevHP = hp; prevX = x; eh += hp * hp;
    }
    energy[f] = Math.sqrt(e / hop);
    flux[f] = Math.sqrt(eh / hop);
  }
  // onset strength: positive change of log high-passed energy vs local mean
  const onset = new Float32Array(n);
  for (let f = 1; f < n; f++) {
    const cur = Math.log(1e-4 + flux[f]);
    let m = 0, k = 0; for (let j = Math.max(0, f - 4); j < f; j++) { m += Math.log(1e-4 + flux[j]); k++; }
    onset[f] = Math.max(0, cur - m / Math.max(1, k));
  }
  // tempo via autocorrelation (70..180 BPM)
  const minLag = Math.round(rate * 60 / 180), maxLag = Math.round(rate * 60 / 70);
  let best = 0, bestLag = Math.round(rate * 0.5);
  const scores = [];
  for (let lag = minLag; lag <= maxLag; lag++) {
    let s = 0; for (let f = lag; f < n; f++) s += onset[f] * onset[f - lag];
    const bpm = 60 * rate / lag;
    const w = Math.exp(-0.5 * Math.pow(Math.log2(bpm / 125) / 0.7, 2));
    s *= w; scores[lag] = s;
    if (s > best) { best = s; bestLag = lag; }
  }
  let lagF = bestLag;
  if (scores[bestLag - 1] != null && scores[bestLag + 1] != null) {
    const a = scores[bestLag - 1], b = scores[bestLag], c = scores[bestLag + 1];
    const d = (a - 2 * b + c); if (d !== 0) lagF = bestLag + 0.5 * (a - c) / d;
  }
  const period = lagF / rate;
  // phase
  let bestPh = 0, bestPS = -1;
  for (let ph = 0; ph < lagF; ph += 0.5) {
    let s = 0; for (let t = ph; t < n; t += lagF) s += onset[Math.round(t)] || 0;
    if (s > bestPS) { bestPS = s; bestPh = ph; }
  }
  const beats = [];
  for (let t = bestPh / rate; t < audioBuffer.duration; t += period) beats.push(+t.toFixed(4));
  // normalised energy (0..1, 95th percentile)
  const sorted = Array.from(energy).sort((a, b) => a - b);
  const p95 = sorted[Math.floor(sorted.length * 0.95)] || 1;
  const energyN = new Float32Array(n);
  for (let f = 0; f < n; f++) energyN[f] = Math.min(1, energy[f] / p95);
  // waveform peaks for the timeline
  const bins = 1600, peaks = new Float32Array(bins), per = Math.max(1, Math.floor(len / bins));
  for (let b = 0; b < bins; b++) { let m = 0; for (let i = b * per, e = Math.min(len, (b + 1) * per); i < e; i += 4) { const v = Math.abs(mono[i]); if (v > m) m = v; } peaks[b] = m; }
  return {
    name: file.name, duration: audioBuffer.duration, sampleRate: sr, buffer: audioBuffer,
    bpm: Math.round(60 / period * 10) / 10, beats, energy: energyN, energyRate: rate, peaks,
  };
};

/* 16-bit PCM WAV of an AudioBuffer, cut / padded to `duration` seconds (the soundtrack next to an MP4 whose
   audio track some players cannot play, or when the browser has no audio encoder) */
J.audioWav = (buffer, duration, offset = 0) => {
  const sr = buffer.sampleRate, chn = Math.min(2, buffer.numberOfChannels);
  const n = Math.max(1, Math.round((duration > 0 ? duration : buffer.duration) * sr));
  const bytes = n * chn * 2, ab = new ArrayBuffer(44 + bytes), v = new DataView(ab);
  const str = (o, s) => { for (let i = 0; i < s.length; i++) v.setUint8(o + i, s.charCodeAt(i)); };
  str(0, 'RIFF'); v.setUint32(4, 36 + bytes, true); str(8, 'WAVE'); str(12, 'fmt ');
  v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, chn, true); v.setUint32(24, sr, true);
  v.setUint32(28, sr * chn * 2, true); v.setUint16(32, chn * 2, true); v.setUint16(34, 16, true); str(36, 'data'); v.setUint32(40, bytes, true);
  const ch = []; for (let c = 0; c < chn; c++) ch.push(buffer.getChannelData(c));
  const L = buffer.length, i0 = Math.max(0, Math.round(offset * sr)); let o = 44;
  for (let i = 0; i < n; i++) for (let c = 0; c < chn; c++) {
    const j = i + i0, x = j < L ? Math.max(-1, Math.min(1, ch[c][j])) : 0;
    v.setInt16(o, x < 0 ? x * 0x8000 : x * 0x7fff, true); o += 2;
  }
  return new Blob([ab], { type: 'audio/wav' });
};

/* the last song, kept in SQLite Server (or fallback IndexedDB) so a reload does not silently drop the audio from exports */
const IDB = { db: null };
IDB.open = () => IDB.db || (IDB.db = new Promise((res, rej) => {
  if (typeof indexedDB === 'undefined') return rej(new Error('no IndexedDB'));
  const r = indexedDB.open('jizura', 1);
  r.onupgradeneeded = () => { r.result.createObjectStore('files'); };
  r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error);
}));

J.hashBuffer = async (buffer) => {
  try {
    if (typeof crypto !== 'undefined' && crypto.subtle) {
      const hashBuf = await crypto.subtle.digest('SHA-256', buffer);
      return Array.from(new Uint8Array(hashBuf)).map(b => b.toString(16).padStart(2, '0')).join('');
    }
  } catch (e) {}
  let h = 0; const bytes = new Uint8Array(buffer);
  for (let i = 0; i < bytes.length; i += 64) h = ((h << 5) - h + bytes[i]) | 0;
  return 'fb_' + Math.abs(h);
};

J.hashString = async (str) => {
  const enc = new TextEncoder().encode(str);
  return J.hashBuffer(enc);
};

J.saveSong = async (file, projectId) => {
  let savedServer = false;
  if (projectId) {
    try {
      const res = await fetch(`/api/projects/${encodeURIComponent(projectId)}/audio`, {
        method: 'POST',
        headers: {
          'Content-Type': file.type || 'audio/mpeg',
          'X-Audio-Filename': encodeURIComponent(file.name || 'song.mp3')
        },
        body: file
      });
      if (res.ok) savedServer = true;
    } catch (e) {}
  }
  try {
    const db = await IDB.open(), data = await file.arrayBuffer();
    await new Promise((res, rej) => {
      const tx = db.transaction('files', 'readwrite');
      tx.objectStore('files').put({ name: file.name, type: file.type, data }, 'song');
      tx.oncomplete = res;
      tx.onerror = () => rej(tx.error);
    });
    return true;
  } catch (e) {
    return savedServer;
  }
};

J.loadSong = async (projectId, expectedName) => {
  if (projectId) {
    try {
      const res = await fetch(`/api/projects/${encodeURIComponent(projectId)}/audio`);
      if (res.ok) {
        const blob = await res.blob();
        if (blob && blob.size > 0) {
          return new File([blob], expectedName || 'song.mp3', { type: blob.type || 'audio/mpeg' });
        }
      }
    } catch (e) {}
  }
  try {
    const db = await IDB.open();
    const rec = await new Promise((res, rej) => {
      const tx = db.transaction('files', 'readonly');
      const q = tx.objectStore('files').get('song');
      q.onsuccess = () => res(q.result);
      q.onerror = () => rej(q.error);
    });
    if (!rec || !rec.data) return null;
    return new File([rec.data], rec.name || 'song', { type: rec.type || '' });
  } catch (e) {
    return null;
  }
};

J.saveFontData = async (key, data) => {
  try { const db = await IDB.open(); await new Promise((res, rej) => { const tx = db.transaction('files', 'readwrite'); tx.objectStore('files').put({ data }, 'font:' + key); tx.oncomplete = res; tx.onerror = () => rej(tx.error); }); return true; } catch (e) { return false; }
};
J.loadFontData = async (key) => {
  try { const db = await IDB.open(); const rec = await new Promise((res, rej) => { const tx = db.transaction('files', 'readonly'); const q = tx.objectStore('files').get('font:' + key); q.onsuccess = () => res(q.result); q.onerror = () => rej(q.error); }); return rec && rec.data ? rec.data : null; } catch (e) { return null; }
};
J.forgetSong = async (projectId) => {
  if (projectId) {
    try {
      await fetch(`/api/projects/${encodeURIComponent(projectId)}/audio`, { method: 'DELETE' });
    } catch (e) {}
  }
  try {
    const db = await IDB.open();
    await new Promise(res => {
      const tx = db.transaction('files', 'readwrite');
      tx.objectStore('files').delete('song');
      tx.oncomplete = res;
      tx.onerror = res;
    });
  } catch (e) {}
};

/* rebuild a beat grid from a user BPM + first-beat offset */
J.beatGrid = (bpm, offset, duration) => {
  const out = []; if (!(bpm > 0)) return out;
  const p = 60 / bpm;
  for (let t = offset; t < duration + 0.01; t += p) if (t >= 0) out.push(+t.toFixed(4));
  return out;
};

/* Deterministic procedural demo audio track (chill synth beat) when no user song is loaded */
let demoCache = null;
J.createDemoAudio = (duration = 20.62, bpm = 120) => {
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return null;
  const targetDur = Math.max(duration > 0 ? duration : 20.62, 5);
  const targetBpm = bpm > 0 ? bpm : 120;
  const roundedDur = Math.round(targetDur * 10) / 10;
  const roundedBpm = Math.round(targetBpm);
  if (demoCache && Math.abs(demoCache.duration - roundedDur) < 0.2 && demoCache.bpm === roundedBpm) {
    return demoCache;
  }

  const ac = new AC();
  const sr = ac.sampleRate || 44100;
  const dur = roundedDur;
  const N = Math.max(1, Math.round(dur * sr));
  const buf = ac.createBuffer(2, N, sr);
  try { ac.close(); } catch (e) {}

  const left = buf.getChannelData(0);
  const right = buf.getChannelData(1);

  // Deterministic LCG random generator (avoids Math.random)
  let seed = 123456789;
  const lcg = () => {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    return (seed / 4294967296) * 2 - 1;
  };

  const beatSec = 60 / targetBpm;
  const barSec = beatSec * 4;

  // Chord progression: Fmaj7 -> Em7 -> Dm7 -> Cmaj7 (chill lo-fi vibe)
  const chords = [
    { root: 87.31, notes: [174.61, 220.00, 261.63, 329.63] }, // Fmaj7
    { root: 82.41, notes: [164.81, 196.00, 246.94, 293.66] }, // Em7
    { root: 73.42, notes: [146.83, 174.61, 220.00, 261.63] }, // Dm7
    { root: 65.41, notes: [130.81, 164.81, 196.00, 246.94] }  // Cmaj7
  ];

  const twoPi = Math.PI * 2;
  const twoPiOverSr = twoPi / sr;

  // 1. Synthesize chords and bass
  const numBars = Math.ceil(dur / barSec);
  for (let bar = 0; bar < numBars; bar++) {
    const chord = chords[bar % chords.length];
    const tBarStart = bar * barSec;
    const barLen = Math.min(barSec, dur - tBarStart);
    if (barLen <= 0) break;

    const iStart = Math.round(tBarStart * sr);
    const iEnd = Math.min(N, Math.round((tBarStart + barLen) * sr));
    const bassPhaseInc = chord.root * twoPiOverSr;
    const notePhaseIncs = chord.notes.map(f => f * twoPiOverSr);
    const nLen = iEnd - iStart;

    let bassPh = 0;
    const notePhs = new Float64Array(chord.notes.length);

    for (let i = 0; i < nLen; i++) {
      const t = i / sr;
      const env = (t < 0.08 ? t / 0.08 : 1) * Math.max(0, 1 - (t / barSec) * 0.7);
      const bassVal = Math.sin(bassPh) * 0.18 * env;
      bassPh += bassPhaseInc;

      let chordL = 0, chordR = 0;
      for (let c = 0; c < 4; c++) {
        const v = Math.sin(notePhs[c]) * 0.045 * env;
        notePhs[c] += notePhaseIncs[c];
        const pan = c * 0.13 + 0.3;
        chordL += v * (1 - pan);
        chordR += v * pan;
      }
      const idx = iStart + i;
      left[idx] += bassVal * 0.7 + chordL;
      right[idx] += bassVal * 0.7 + chordR;
    }
  }

  // 2. Synthesize drums (Kick, Snare, Hi-hat)
  const numBeats = Math.ceil(dur / beatSec);
  for (let b = 0; b < numBeats; b++) {
    const tBeat = b * beatSec;
    if (tBeat >= dur) break;
    const beatInBar = b % 4;

    // Kick on beat 0 and beat 2
    if (beatInBar === 0 || beatInBar === 2) {
      const kickDur = 0.18;
      const kSamples = Math.min(Math.round(kickDur * sr), N - Math.round(tBeat * sr));
      const iStart = Math.round(tBeat * sr);
      for (let k = 0; k < kSamples; k++) {
        const t = k / sr;
        const f = 45 + 95 * Math.exp(-t * 28);
        const a = Math.exp(-t * 16) * 0.32;
        const val = Math.sin(twoPi * f * t) * a;
        left[iStart + k] += val;
        right[iStart + k] += val;
      }
    }

    // Snare on beat 1 and beat 3
    if (beatInBar === 1 || beatInBar === 3) {
      const snareDur = 0.15;
      const sSamples = Math.min(Math.round(snareDur * sr), N - Math.round(tBeat * sr));
      const iStart = Math.round(tBeat * sr);
      for (let s = 0; s < sSamples; s++) {
        const t = s / sr;
        const noise = lcg();
        const tone = Math.sin(twoPi * 185 * t);
        const a = Math.exp(-t * 22) * 0.18;
        const val = (noise * 0.65 + tone * 0.35) * a;
        left[iStart + s] += val;
        right[iStart + s] += val;
      }
    }

    // Hi-hat on 8th notes
    for (let h = 0; h < 2; h++) {
      const tHat = tBeat + h * (beatSec / 2);
      if (tHat >= dur) break;
      const hatDur = 0.04;
      const hSamples = Math.min(Math.round(hatDur * sr), N - Math.round(tHat * sr));
      const iStart = Math.round(tHat * sr);
      const hatVol = (h === 0 ? 0.07 : 0.04);
      for (let j = 0; j < hSamples; j++) {
        const t = j / sr;
        const noise = lcg();
        const a = Math.exp(-t * 80) * hatVol;
        const val = noise * a;
        left[iStart + j] += val * 0.8;
        right[iStart + j] += val * 0.9;
      }
    }
  }

  // 3. Normalize & soft clip
  let peakVal = 0;
  for (let i = 0; i < N; i++) {
    const al = Math.abs(left[i]), ar = Math.abs(right[i]);
    if (al > peakVal) peakVal = al;
    if (ar > peakVal) peakVal = ar;
  }
  const gain = peakVal > 0.65 ? 0.65 / peakVal : 0.85;
  for (let i = 0; i < N; i++) {
    left[i] = Math.tanh(left[i] * gain);
    right[i] = Math.tanh(right[i] * gain);
  }

  // 4. Generate beats
  const beats = [];
  for (let t = 0; t < dur + 0.01; t += beatSec) {
    beats.push(+t.toFixed(4));
  }

  // 5. Energy envelope (50Hz)
  const rate = 50, hop = Math.round(sr / rate), numFrames = Math.floor(N / hop);
  const energy = new Float32Array(numFrames);
  for (let f = 0; f < numFrames; f++) {
    let sum = 0;
    const start = f * hop, end = Math.min(N, (f + 1) * hop);
    for (let i = start; i < end; i++) {
      const m = (left[i] + right[i]) * 0.5;
      sum += m * m;
    }
    energy[f] = Math.sqrt(sum / hop);
  }
  const sorted = Array.from(energy).sort((a, b) => a - b);
  const p95 = sorted[Math.floor(sorted.length * 0.95)] || 0.1;
  const energyN = new Float32Array(numFrames);
  for (let f = 0; f < numFrames; f++) energyN[f] = Math.min(1, energy[f] / p95);

  // 6. Waveform peaks (1600 bins)
  const bins = 1600, peaks = new Float32Array(bins), per = Math.max(1, Math.floor(N / bins));
  for (let b = 0; b < bins; b++) {
    let m = 0;
    for (let i = b * per, end = Math.min(N, (b + 1) * per); i < end; i += 4) {
      const v = Math.abs((left[i] + right[i]) * 0.5);
      if (v > m) m = v;
    }
    peaks[b] = m;
  }

  const res = {
    name: 'Demo Soundtrack',
    isDemo: true,
    duration: dur,
    sampleRate: sr,
    buffer: buf,
    bpm: targetBpm,
    beats: beats,
    energy: energyN,
    energyRate: rate,
    peaks: peaks
  };
  demoCache = res;
  return res;
};
})();
