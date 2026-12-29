// Один проигрыватель на всё приложение: реплики никогда не накладываются.
const el = new Audio(); el.preload = 'auto';
const blobs = new Map(); let token = 0, finish = null;
export const audio = {
  missing: new Set(), muted: () => false, onMuted: async () => {},
  url: (key) => new URL('../assets/audio/' + key + '.mp3', import.meta.url).href,
  // Держим в памяти только нужное: лишнее от прошлых занятий освобождаем.
  async load(keys, onStep = () => {}) {
    const want = new Set(keys); for (const [k, u] of blobs) if (!want.has(k)) { URL.revokeObjectURL(u); blobs.delete(k); } this.missing.clear(); let n = 0;
    await Promise.all(keys.map(async (k) => {
      if (blobs.has(k)) return onStep(++n, keys.length);
      try {
        const r = await fetch(this.url(k)); if (!r.ok) throw 0;
        const b = await r.blob(); if (b.size < 500) throw 0;
        blobs.set(k, URL.createObjectURL(new Blob([b], { type: 'audio/mpeg' }))); this.missing.delete(k);
      } catch { this.missing.add(k); }
      onStep(++n, keys.length);
    }));
    return this.missing.size === 0;
  },
  // Первое касание разрешает звук на iPad, даже если реплика прозвучит после загрузки.
  unlock() { if (this.ready) return; this.ready = true; const u = blobs.get('sfx/pling'); if (!u) return; el.src = u; el.volume = 0; const p = el.play(); if (p) p.catch(() => {}).then(() => { el.pause(); el.volume = 1; }); else el.volume = 1; },
  has: (k) => blobs.has(k),
  stop() { token++; el.pause(); if (finish) { const f = finish; finish = null; f('stopped'); } },
  // → 'ended' | 'failed' | 'stopped' | 'muted'
  play(key, { force = false, rate = 1 } = {}) {
    this.stop(); const my = ++token;
    if (this.muted() && !force) return Promise.resolve(this.onMuted(key)).then(() => (my === token ? 'muted' : 'stopped'));
    if (!blobs.has(key)) return Promise.resolve('failed');
    return new Promise((res) => {
      let guard, over = false; const done = (r) => { if (over) return; over = true; if (finish === done) finish = null; clearTimeout(guard); el.onended = el.onerror = el.onloadedmetadata = null; res(r); };
      finish = done;
      guard = setTimeout(() => { el.pause(); done('failed'); }, 14000);     // зависший звук не блокирует игру
      el.onended = () => done('ended'); el.onerror = () => done('failed');
      el.volume = 1; el.src = blobs.get(key); el.preservesPitch = el.webkitPreservesPitch = true; el.defaultPlaybackRate = el.playbackRate = rate;
      const p = el.play(); if (p) p.catch(() => done('failed'));
    });
  },
};
