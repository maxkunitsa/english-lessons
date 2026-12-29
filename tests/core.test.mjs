import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import * as C from '../js/core.js';
const J = (p) => JSON.parse(fs.readFileSync(new URL('../' + p, import.meta.url))), D = J('data/words.json'), W = D.words, ids = W.map((w) => w.id);
const lesson = (n) => J(`data/lessons/${C.pad(n)}.json`);
const seeded = (s) => () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 2 ** 32; };
test('180 слов, по 10 на тему, швейцарская орфография', () => { assert.equal(W.length, 180); assert.equal(new Set(ids).size, 180); for (let n = 1; n <= 24; n++) assert.ok([0, 10].includes(W.filter((w) => w.l === n).length)); assert.ok(!/ß/.test(JSON.stringify(D))); });
test('ход: все верные в любом порядке', () => { let t = C.newTurn(['a', 'b']); ({ t } = C.choose(t, 'b')); assert.equal(t.done, false); ({ t } = C.choose(t, 'a')); assert.equal(t.done, true); assert.equal(C.outcome(t), 'first'); });
test('ход по порядку и подсказка после двух промахов', () => { let t = C.newTurn(['a', 'b'], true), hit; ({ t, hit } = C.choose(t, 'b')); assert.equal(hit, false); assert.equal(t.hint, false); ({ t } = C.choose(t, 'c')); assert.equal(t.hint, true); ({ t } = C.choose(t, 'a')); ({ t } = C.choose(t, 'b')); assert.equal(t.done, true); assert.equal(C.outcome(t), 'shown'); });
test('награда не повторяется', () => { const s = C.freshState(); assert.equal(C.grant(s, 'star-1'), true); assert.equal(C.grant(s, 'star-1'), false); });
test('следующее занятие открывается по порядку, папа может открыть всё', () => { const s = C.freshState(); assert.equal(C.isOpen(s, 1), true); assert.equal(C.isOpen(s, 2), false); C.lessonState(s, 1).finished = 1; assert.equal(C.isOpen(s, 2), true); assert.equal(C.nextLesson(s), 2); s.settings.openAll = true; assert.equal(C.isOpen(s, 20), true); });
test('забытое слово возвращается на следующем занятии', () => { const s = C.freshState(); C.answer(s, 'cat', 1, true); C.answer(s, 'cat', 3, true); assert.ok(s.words.cat.due >= 5); C.answer(s, 'cat', 5, false); assert.equal(s.words.cat.due, 6); });
test('варианты ответа не повторяются', () => { const r = seeded(3); for (const w of W) { const x = C.wordRound(w, W, r); assert.equal(x.o.length, 3, w.id); assert.equal(new Set([...x.t, ...x.o]).size, 4); } });
function run(pRight, missions, seed) {
  const s = C.freshState(), r = seeded(seed), back = Object.fromEntries(ids.map((i) => [i, 0]));
  for (let n = 1; n <= 24; n++) {
    const L = lesson(n); L.words.forEach((w) => C.learn(s, w, n)); const rv = L.steps.find((x) => x.type === 'review');
    if (rv) for (const w of C.due(s, W, n, rv.n, r)) { back[w.id]++; C.answer(s, w.id, n, r() < pRight); }
    if (missions) for (const x of C.missionRounds(L, W, s, r)) if (x.w) { if (!L.words.includes(x.w)) back[x.w]++; C.answer(s, x.w, n, r() < pRight); }
  }
  return back;
}
test('повторения помещаются: каждое слово возвращается', () => {
  const full = run(.85, true, 7), low = W.filter((w) => w.l <= 20 && full[w.id] < 2).map((w) => w.id); assert.deepEqual(low, [], 'с миссиями каждое слово до занятия 20 возвращается минимум дважды');
  const bare = run(.85, false, 7); assert.deepEqual(W.filter((w) => w.l <= 22 && bare[w.id] < 1).map((w) => w.id), [], 'даже без миссий каждое слово возвращается хотя бы раз');
});
test('миссия: 9–14 ходов', () => { const s = C.freshState(); for (let n = 1; n <= 24; n++) { const m = C.missionRounds(lesson(n), W, s, seeded(n)); assert.ok(m.length >= 9 && m.length <= 14, n + ': ' + m.length); } });
test('старый прогресс первой версии переносится', () => { const old = { schemaVersion: 1, contentVersion: '1.0.0', createdAt: new Date().toISOString(), settings: { muted: true, lastBackup: null }, lessons: { '01a': { finished: 2 } }, missions: { '01a-home': { runs: 3, finished: 3 } }, awards: ['lantern-01', 'star-01'], events: [], observations: [{ id: 'x', at: new Date().toISOString(), lessonId: '01a', understanding: 'none', speech: 'own_word', desire: 'finished', tired: false, note: 'ok' }] }; const n = C.migrate(old); assert.equal(n.schemaVersion, 2); assert.equal(n.pilot.finished, 2); assert.equal(n.observations.length, 1); assert.equal(n.settings.muted, true); const v = C.validateBackup({ app: C.DB_NAME, formatVersion: 1, exportedAt: new Date().toISOString(), state: old }, ids); assert.equal(v.ok, true, String(v.errors)); });
test('копия: своя проходит, испорченная нет', () => { const s = C.freshState(); C.answer(s, 'cat', 1, true); C.addEvent(s, { n: 1, place: 'pick', s: 'x', out: 'first', voice: 'a', read: false }); C.grant(s, 'lantern-24'); const b = JSON.parse(JSON.stringify(C.makeBackup(s))); assert.equal(C.validateBackup(b, ids).ok, true); for (const f of [(x) => { x.state.awards.push('star-25'); }, (x) => { x.state.words.zzz = { s: 0, due: 1, seen: 1, right: 0 }; }, (x) => { x.formatVersion = 9; }, (x) => { x.state.lessons['99'] = {}; }, (x) => { x.state.settings.lang = 'fr'; }]) { const c = structuredClone(b); f(c); assert.equal(C.validateBackup(c, ids).ok, false); } });
