// Чистая логика без DOM: ходы, повторения, награды, перенос старого прогресса, проверка копии.
export const SCHEMA = 2;
export const DB_NAME = 'lumi-english-lessons';
export const LESSONS = 24;
export const LANGS = ['ru', 'uk', 'de'];
export const SCALES = {
  understanding: ['none', 'after_show', 'after_repeat', 'first_time'],
  speech: ['none', 'gesture_or_other', 'repeated', 'own_word', 'own_request'],
  desire: ['none', 'stopped', 'finished', 'asked_more'],
};
export const PLACES = ['pick', 'review', 'order', 'truth', 'read', 'story', 'mission'];
export const OUT = ['first', 'second', 'shown'];
export const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
export const pad = (n) => String(n).padStart(2, '0');

export function freshState() {
  return { schemaVersion: SCHEMA, createdAt: new Date().toISOString(), settings: { muted: false, lang: 'ru', openAll: false, lastBackup: null }, lessons: {}, words: {}, awards: [], events: [], observations: [] };
}
export function shuffle(list, rand = Math.random) {
  const a = list.slice();
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
export const lessonState = (s, n) => (s.lessons[n] ??= { step: null, finished: 0, missions: 0 });
export const isOpen = (s, n) => n === 1 || s.settings.openAll || !!s.lessons[n]?.finished || !!s.lessons[n - 1]?.finished;
export const nextLesson = (s) => { for (let n = 1; n <= LESSONS; n++) if (!s.lessons[n]?.finished) return n; return LESSONS; };
export function grant(state, id) { if (state.awards.includes(id)) return false; state.awards.push(id); return true; }

/* Ход: нужно найти все верные картинки (по порядку или нет). После двух промахов верная картинка подсвечивается. */
export const newTurn = (targets, ordered = false) => ({ left: targets.slice(), ordered, tries: 0, hint: false, done: false });
export function choose(t, pic) {
  if (t.done) return { t, hit: false };
  const ok = t.ordered ? t.left[0] === pic : t.left.includes(pic);
  if (ok) { const left = t.left.slice(); left.splice(left.indexOf(pic), 1); return { t: { ...t, left, hint: t.hint && left.length > 0, done: left.length === 0 }, hit: true }; }
  const tries = t.tries + 1; return { t: { ...t, tries, hint: tries >= 2 }, hit: false };
}
export const outcome = (t) => OUT[Math.min(t.tries, 2)];

/* Повторения: слово становится нужным через 1, 2, 4 и 7 занятий. Мест в разминке меньше, чем слов, поэтому первыми идут те,
   что возвращались реже всего. Не узнала сразу: слово снова в очереди на следующем занятии. Ничего не отнимаем. */
const GAP = [1, 2, 4, 7];
export function learn(state, id, n) { const w = (state.words[id] ??= { s: 0, due: n + 1, seen: 0, right: 0 }); w.seen++; return w; }
export function answer(state, id, n, first) {
  const w = learn(state, id, n);
  if (first) { w.right++; w.due = Math.max(w.due, n + GAP[Math.min(w.s, 3)]); if (w.s < 4) w.s++; } else { w.s = Math.max(0, w.s - 1); w.due = n + 1; }
  return w;
}
export function due(state, words, n, count, rand = Math.random) {
  const list = shuffle(words.filter((w) => w.l < n), rand).map((w) => ({ w, st: state.words[w.id] || { s: 0, due: w.l + 1, seen: 0 } }));
  const late = (x) => (x.st.due > n ? 1 : 0), hard = list.filter((x) => x.st.s === 0 && x.st.seen > 1 && !late(x)).slice(0, 2);   // два места для того, что пока трудно
  const rest = list.filter((x) => !hard.includes(x)).sort((a, b) => late(a) - late(b) || a.st.seen - b.st.seen || a.st.due - b.st.due);
  return shuffle(hard.concat(rest).slice(0, count), rand).map((x) => x.w);
}
const AVOID = [['sister', 'girl'], ['brother', 'boy'], ['slow', 'snail']];
const clash = (a, b) => AVOID.some((p) => p.includes(a) && p.includes(b));
export function wordRound(w, words, rand = Math.random) {
  const pool = shuffle(words.filter((x) => x.l === w.l && x.id !== w.id && (x.g || '') === (w.g || '') && x.pic !== w.pic && !clash(x.id, w.id)), rand), o = [];
  for (const x of pool) if (o.length < 3 && !o.some((y) => clash(x.id, y.id))) o.push(x);
  return { s: w.q, k: w.k, w: w.id, t: [w.pic], o: o.map((x) => x.pic) };
}
export function missionRounds(lesson, words, state, rand = Math.random) {
  const own = words.filter((w) => w.l === lesson.n), R = shuffle(own, rand).slice(0, 5).concat(due(state, words, lesson.n, own.length ? 6 : 11, rand)).map((w) => wordRound(w, words, rand));
  const hard = shuffle(lesson.mission, rand).slice(0, lesson.n === 1 ? 4 : 2); const all = shuffle(R, rand); const cut = Math.ceil(all.length / 2);
  return [...all.slice(0, cut), hard[0], ...all.slice(cut), ...hard.slice(1)].filter(Boolean);
}
export function addEvent(state, e) { state.events.push({ at: new Date().toISOString(), ...e }); if (state.events.length > 1500) state.events.splice(0, state.events.length - 1500); }

/* ───── Старый прогресс и копии ───── */
const isObj = (x) => x !== null && typeof x === 'object' && !Array.isArray(x);
const str = (x, max = 80) => typeof x === 'string' && x.length <= max;
const nat = (x, max = 1e6) => Number.isInteger(x) && x >= 0 && x <= max;
const date = (x) => str(x, 40) && !Number.isNaN(Date.parse(x));

export function migrate(s) {
  if (!isObj(s)) return null;
  if (s.schemaVersion === SCHEMA) return s;
  if (s.schemaVersion !== 1) return null;
  const n = freshState(); if (date(s.createdAt)) n.createdAt = s.createdAt;
  n.settings.muted = !!s.settings?.muted; n.settings.lastBackup = s.settings?.lastBackup || null;
  n.observations = (s.observations || []).map((o) => ({ ...o, lessonId: '1' }));
  n.pilot = { awards: s.awards || [], finished: s.lessons?.['01a']?.finished || 0, missions: Object.values(s.missions || {}).reduce((a, m) => a + (m.finished || 0), 0) };
  return n;
}
export const makeBackup = (state) => ({ app: DB_NAME, formatVersion: SCHEMA, exportedAt: new Date().toISOString(), state });
export function validateBackup(data, wordIds) {
  const errors = [], bad = (m) => { errors.push(m); };
  if (!isObj(data)) return { ok: false, errors: ['Это не файл сохранения'] };
  if (data.app !== DB_NAME) return { ok: false, errors: ['Файл от другого приложения'] };
  if (![1, SCHEMA].includes(data.formatVersion)) return { ok: false, errors: ['Версия файла не поддерживается: ' + String(data.formatVersion).slice(0, 20)] };
  if (!date(data.exportedAt)) bad('Нет даты');
  if (!isObj(data.state) || data.state.schemaVersion !== data.formatVersion) return { ok: false, errors: ['В файле нет прогресса'] };
  let s; try { s = migrate(structuredClone(data.state)); } catch { return { ok: false, errors: ['Прогресс повреждён'] }; }
  const award = (a) => /^(lantern|star)-([1-9]|1\d|2[0-4])$/.test(a), num = (k) => /^([1-9]|1\d|2[0-4])$/.test(k);
  if (!date(s.createdAt)) bad('Нет даты создания');
  const t = s.settings; if (!isObj(t) || typeof t.muted !== 'boolean' || typeof t.openAll !== 'boolean' || !LANGS.includes(t.lang) || !(t.lastBackup === null || date(t.lastBackup))) bad('Настройки повреждены');
  if (!Array.isArray(s.awards) || !s.awards.every((a) => str(a) && award(a)) || new Set(s.awards).size !== s.awards.length) bad('Неизвестная награда');
  if (!isObj(s.lessons) || !Object.entries(s.lessons).every(([k, l]) => num(k) && isObj(l) && (l.step === null || nat(l.step, 40)) && nat(l.finished) && nat(l.missions))) bad('Занятия повреждены');
  if (!isObj(s.words) || !Object.entries(s.words).every(([k, w]) => wordIds.includes(k) && isObj(w) && nat(w.s, 4) && nat(w.due, 99) && nat(w.seen) && nat(w.right))) bad('Слова повреждены');
  if (!Array.isArray(s.events) || s.events.length > 1500 || !s.events.every((e) => isObj(e) && date(e.at) && nat(e.n, LESSONS) && PLACES.includes(e.place) && str(e.s, 200) && OUT.includes(e.out) && ['a', 'b'].includes(e.voice) && typeof e.read === 'boolean')) bad('Журнал ответов повреждён');
  if (!Array.isArray(s.observations) || s.observations.length > 500 || !s.observations.every((o) => isObj(o) && str(o.id) && date(o.at) && str(o.lessonId, 10) && Object.keys(SCALES).every((k) => SCALES[k].includes(o[k])) && typeof o.tired === 'boolean' && str(o.note, 2000))) bad('Отметки папы повреждены');
  return errors.length ? { ok: false, errors } : { ok: true, errors, state: s };
}
