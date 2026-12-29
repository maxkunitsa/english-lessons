import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import * as C from '../js/core.js';
const A = ['cat', 'unicorn'], known = { actors: A, lessons: ['01a'], missions: ['01a-home'], blocks: ['welcome', 'reveal', 'ticket', 'swap', 'show', 'languages', 'bonus', 'finish'], awards: ['lantern-01', 'star-01'] };
const run = (evs) => evs.reduce((t, e) => C.step(t, e, 'cat', 2), C.newTurn());
const P = { type: 'PLAY' }, D = { type: 'PLAYED' }, F = { type: 'PLAY_FAILED' }, ok = { type: 'CHOOSE', id: 'cat' }, no = { type: 'CHOOSE', id: 'unicorn' };

test('четыре хода сбалансированы', () => {
  const orders = new Set();
  for (let i = 0; i < 400; i++) { const r = C.makeRounds(A); assert.equal(r.length, 4); for (const a of A) assert.deepEqual(r.filter((x) => x.target === a).map((x) => x.side).sort(), ['left', 'right']); orders.add(r.map((x) => x.target[0] + x.side[0]).join()); }
  assert.equal(orders.size, 24);
});
test('касание до просьбы не считается', () => { const t = C.newTurn(); assert.equal(C.step(t, ok, 'cat'), t); assert.equal(run([P, ok]).firstChoice, null); });
test('исходы различимы', () => {
  assert.equal(run([P, D, ok]).outcome, 'first'); assert.equal(run([P, D, P, D, ok]).outcome, 'after_replay');
  assert.equal(run([P, D, no, P, D, ok]).outcome, 'after_repeat');
  const h = run([P, D, no, P, D, no]); assert.equal(h.phase, 'help'); assert.equal(h.outcome, 'shown'); assert.equal(C.step(h, ok, 'cat'), h);
  assert.equal(run([P, D, { type: 'SKIP' }]).outcome, 'skipped');
});
test('сбой звука не штрафует и не двигает ход', () => { const t = run([P, F]); assert.deepEqual([t.phase, t.attempt, t.replays, t.outcome], ['idle', 0, 0, null]); });
test('быстрое второе касание не меняет завершённый ход', () => { const t = run([P, D, ok]); assert.equal(C.step(t, ok, 'cat'), t); });
test('после паузы ждём нового касания', () => assert.equal(run([P, D, { type: 'PAUSE' }]).phase, 'idle'));
test('награда выдаётся один раз', () => { const s = C.freshState(); assert.equal(C.grant(s, 'lantern-01'), true); assert.equal(C.grant(s, 'lantern-01'), false); assert.equal(s.awards.length, 1); });
test('событие не дублируется', () => { const s = C.freshState(), r = C.newRun({ rounds: 4 }, A); r.turn = { ...r.turn, outcome: 'first' }; const e = C.turnEvent(r, 'mission', 'b', 'b', 'mission'); C.addEvent(s, e); C.addEvent(s, e); assert.equal(s.events.length, 1); });
function full() { const s = C.freshState(); s.lessons['01a'] = { block: 'ticket', seen: ['welcome'], show: 'piano', participated: true, finished: 1, run: C.newRun({ rounds: 4 }, A) }; const r = C.newRun({ rounds: 4 }, A, { demo: false }); r.index = 2; s.missions['01a-home'] = { runs: 1, finished: 0, run: r }; r.turn.outcome = 'first'; r.turn.firstChoice = 'cat'; C.addEvent(s, C.turnEvent(r, 'mission', 'b', 'b', 'mission')); s.observations.push({ id: 'x', at: s.createdAt, lessonId: '01a', understanding: 'first_time', speech: 'own_word', desire: 'none', tired: false, note: 'ок' }); C.grant(s, 'star-01'); return s; }
test('копия восстанавливается без потерь', () => { const s = full(), v = C.validateBackup(JSON.parse(JSON.stringify(C.makeBackup(s))), known); assert.deepEqual(v.errors, []); assert.deepEqual(v.state, JSON.parse(JSON.stringify(s))); });
test('плохие копии отклоняются', () => {
  const bad = (f) => { const b = JSON.parse(JSON.stringify(C.makeBackup(full()))); f(b); assert.equal(C.validateBackup(b, known).ok, false, f.toString()); };
  bad((b) => { b.formatVersion = 2; }); bad((b) => { b.app = 'x'; }); bad((b) => { b.state.awards.push('star-01'); }); bad((b) => { b.state.awards = ['gold']; }); bad((b) => { b.state.lessons.zz = {}; }); bad((b) => { b.state.missions['01a-home'].run.index = 9; }); bad((b) => { b.state.missions['01a-home'].run.rounds[0].target = 'dog'; }); bad((b) => { b.state.events[0].outcome = 'learned'; }); bad((b) => { b.state.observations[0].speech = 1; }); bad((b) => { delete b.state; });
  for (const x of [null, [], 'x', 5]) assert.equal(C.validateBackup(x, known).ok, false);
});
test('повторения помещаются: 33 первых, 27 вторых, не больше шести', () => {
  const { weeks } = JSON.parse(fs.readFileSync(new URL('../data/plan.json', import.meta.url))); assert.equal(weeks.length, 12); assert.equal(weeks.flatMap((w) => w.goals).length, 33);
  let a = 0, b = 0; for (const w of weeks) { const r = C.reviewFor(w.week, weeks); a += r.first.length; b += r.second.length; assert.ok(r.first.length + r.second.length <= 6); } assert.deepEqual([a, b], [33, 27]);
});
test('словарь: 123 карточки, швейцарская орфография', () => { const w = JSON.parse(fs.readFileSync(new URL('../data/lexicon.json', import.meta.url))).lessons.flatMap((l) => l.words); assert.equal(w.length, 123); assert.equal(new Set(w.map((x) => x.en)).size, 123); assert.ok(!JSON.stringify(w).includes('ß')); });
