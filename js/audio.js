// Один проигрыватель на всё приложение: реплики никогда не накладываются.
const el = new Audio(); el.preload = 'auto';
const blobs = new Map(); let token = 0, finish = null;
export const audio = {
  missing: new Set(), muted: () => false, onMuted: async () => {},
  url: (key) => new URL('../assets/audio/' + key + '.mp3', import.meta.url).href,
  async load(keys) {
    await Promise.all(keys.map(async (k) => {
      try {
        const r = await fetch(this.url(k)); if (!r.ok) throw 0;
        const b = await r.blob(); if (b.size < 500) throw 0;
        blobs.set(k, URL.createObjectURL(new Blob([b], { type: 'audio/mpeg' }))); this.missing.delete(k);
      } catch { this.missing.add(k); }
    }));
    return this.missing.size === 0;
  },
  has: (k) => blobs.has(k),
  stop() { token++; el.pause(); if (finish) { const f = finish; finish = null; f('stopped'); } },
  // → 'ended' | 'failed' | 'stopped' | 'muted'
  play(key, { force = false } = {}) {
    this.stop(); const my = ++token;
    if (this.muted() && !force) return Promise.resolve(this.onMuted(key)).then(() => (my === token ? 'muted' : 'stopped'));
    if (!blobs.has(key)) return Promise.resolve('failed');
    return new Promise((res) => {
      let guard; const done = (r) => { if (finish !== done) return; finish = null; clearTimeout(guard); el.onended = el.onerror = el.onloadedmetadata = null; res(r); };
      finish = done;
      guard = setTimeout(() => { el.pause(); done('failed'); }, 9000);     // зависший звук не блокирует игру
      el.onended = () => done('ended'); el.onerror = () => done('failed');
      el.src = blobs.get(key);
      const p = el.play(); if (p) p.catch(() => done('failed'));
    });
  },
};
