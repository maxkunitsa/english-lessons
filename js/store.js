import { DB_NAME, freshState } from './core.js';
// Состояние живёт в памяти, каждое действие пишется в IndexedDB. Если запись не удалась, папа видит предупреждение.
export const store = {
  state: freshState(), ok: true, error: '', onStatus: () => {}, _db: null, _q: Promise.resolve(),
  open() {
    return new Promise((res, rej) => {
      if (!globalThis.indexedDB) return rej(new Error('IndexedDB недоступна'));
      const timer = setTimeout(() => rej(new Error('Хранилище не ответило')), 4000);
      const r = indexedDB.open(DB_NAME, 1);
      r.onupgradeneeded = () => r.result.createObjectStore('state');
      r.onsuccess = () => { clearTimeout(timer); res(r.result); };
      r.onerror = () => { clearTimeout(timer); rej(r.error || new Error('Хранилище не открылось')); };
    });
  },
  tx(mode, fn) {
    return new Promise((res, rej) => {
      const t = this._db.transaction('state', mode); const rq = fn(t.objectStore('state'));
      t.oncomplete = () => res(rq.result); t.onerror = t.onabort = () => rej(t.error || new Error('Запись не удалась'));
    });
  },
  async init(contentVersion) {
    this.state = freshState(contentVersion);
    try { this._db = await this.open(); const s = await this.tx('readonly', (o) => o.get('main')); if (s && s.schemaVersion === 1) this.state = s; }
    catch (e) { this.fail(e); }
  },
  fail(e) { this.ok = false; this.error = String((e && e.message) || e); this.onStatus(this); },
  save() {
    const snap = structuredClone(this.state);
    this._q = this._q.then(async () => {
      try {
        if (!this._db) this._db = await this.open();
        await this.tx('readwrite', (o) => o.put(snap, 'main'));
        if (!this.ok) { this.ok = true; this.error = ''; this.onStatus(this); }
      } catch (e) { this._db = null; this.fail(e); }
    });
    return this._q;
  },
};
