// Чистая логика без DOM: ходы, награды, повторения, проверка резервной копии.
export const SCHEMA = 1;
export const DB_NAME = 'lumi-english-lessons';
export const SCALES = {
  understanding: ['none', 'after_show', 'after_repeat', 'first_time'],
  speech: ['none', 'gesture_or_other', 'repeated', 'own_word', 'own_request'],
  desire: ['none', 'stopped', 'finished', 'asked_more'],
};
export const OUTCOMES = ['first', 'after_replay', 'after_repeat', 'shown', 'skipped'];
export const MODES = ['listen', 'mission', 'adult_voice'];
export const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);

export function freshState(contentVersion = '1.0.0') {
  return {
    schemaVersion: SCHEMA, contentVersion, createdAt: new Date().toISOString(),
    settings: { muted: false, lastBackup: null },
    lessons: {}, missions: {}, awards: [], events: [], observations: [],
  };
}

export function shuffle(list, rand = Math.random) {
  const a = list.slice();
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}

// Четыре хода: каждый герой дважды цель, один раз слева и один раз справа.
export function makeRounds(actors, rand = Math.random) {
  const pairs = actors.flatMap((target) => ['left', 'right'].map((side) => ({ target, side })));
  return shuffle(pairs, rand).map((p, i) => ({ ...p, id: 'r' + (i + 1) }));
}

export const newTurn = () => ({ phase: 'idle', heard: false, attempt: 0, replays: 0, firstChoice: null, outcome: null });

export function newRun(cfg, actors, { demo = true, variant = 0, rand } = {}) {
  return { runId: uid(), variant, stage: demo ? 'demo' : 'rounds', demoIndex: 0, index: 0, rounds: makeRounds(actors, rand).slice(0, cfg.rounds), turn: newTurn() };
}

// Состояния хода: idle → playing → choose → (retry | help) → done.
export function step(turn, ev, target, maxAttempts = 2) {
  const t = { ...turn };
  switch (ev.type) {
    case 'PLAY':
      if (!['idle', 'choose', 'retry'].includes(t.phase)) return turn;
      if (t.heard && t.phase !== 'retry') t.replays += 1;
      t.phase = 'playing'; return t;
    case 'PLAYED': if (t.phase !== 'playing') return turn; t.heard = true; t.phase = 'choose'; return t;
    case 'PLAY_FAILED': if (t.phase !== 'playing') return turn; t.phase = 'idle'; return t;
    case 'CHOOSE':
      if (t.phase !== 'choose') return turn;            // пока просьба не прозвучала, касание не считается
      if (t.firstChoice === null) t.firstChoice = ev.id;
      if (ev.id === target) {
        t.outcome = t.attempt > 0 ? 'after_repeat' : t.replays > 0 ? 'after_replay' : 'first';
        t.phase = 'done'; return t;
      }
      t.attempt += 1;
      if (t.attempt >= maxAttempts) { t.phase = 'help'; t.outcome = 'shown'; } else t.phase = 'retry';
      return t;
    case 'SHOWN': if (t.phase !== 'help') return turn; t.phase = 'done'; return t;
    case 'SKIP': if (t.phase === 'done') return turn; t.outcome = t.outcome || 'skipped'; t.phase = 'done'; return t;
    case 'PAUSE': if (t.phase === 'help' || t.phase === 'done') return turn; t.phase = 'idle'; return t;
    default: return turn;
  }
}

export function grant(state, id) {
  if (state.awards.includes(id)) return false;
  state.awards.push(id); return true;
}

export function turnEvent(run, mode, art, voice, place) {
  const r = run.rounds[run.index], t = run.turn;
  return { id: run.runId + ':' + r.id, runId: run.runId, roundId: r.id, at: new Date().toISOString(), place, mode, target: r.target, side: r.side, art, voice, firstChoice: t.firstChoice, attempts: t.attempt, replays: t.replays, outcome: t.outcome };
}
export function addEvent(state, ev) {
  if (state.events.some((e) => e.id === ev.id)) return false;
  state.events.push(ev); if (state.events.length > 600) state.events.splice(0, state.events.length - 600);
  return true;
}

// Повторения, которые помещаются: цели прошлой встречи А и той, что была три встречи назад, плюс два места для трудного.
export function reviewFor(week, weeks) {
  const g = (n) => (weeks.find((w) => w.week === n) || { goals: [] }).goals.map((goal) => ({ goal, from: n }));
  return { first: g(week - 1), second: g(week - 3), reserve: 2 };
}

const isObj = (x) => x !== null && typeof x === 'object' && !Array.isArray(x);
const str = (x, max = 80) => typeof x === 'string' && x.length <= max;
const nat = (x, max = 1e6) => Number.isInteger(x) && x >= 0 && x <= max;
const date = (x) => str(x, 40) && !Number.isNaN(Date.parse(x));

export function makeBackup(state) {
  return { app: DB_NAME, formatVersion: SCHEMA, contentVersion: state.contentVersion, exportedAt: new Date().toISOString(), state };
}

function checkRun(run, known, where, bad) {
  if (run === null || run === undefined) return;
  if (!isObj(run) || !str(run.runId) || !nat(run.variant, 50) || !['demo', 'rounds', 'final'].includes(run.stage) || !nat(run.demoIndex, 4) || !nat(run.index, 4) || !Array.isArray(run.rounds) || run.rounds.length > 4) return bad(where + ': ход игры повреждён');
  if (!run.rounds.every((r) => isObj(r) && str(r.id) && known.actors.includes(r.target) && ['left', 'right'].includes(r.side))) return bad(where + ': неизвестный герой');
  if (run.stage === 'rounds' && run.index >= run.rounds.length) return bad(where + ': номер хода вне списка');
  const t = run.turn;
  if (!isObj(t) || !['idle', 'playing', 'choose', 'retry', 'help', 'done'].includes(t.phase) || typeof t.heard !== 'boolean' || !nat(t.attempt, 9) || !nat(t.replays) || !(t.firstChoice === null || known.actors.includes(t.firstChoice)) || !(t.outcome === null || OUTCOMES.includes(t.outcome))) bad(where + ': состояние хода повреждено');
}

// Возвращает { ok, errors, state }. Исходное состояние не меняет.
export function validateBackup(data, known) {
  const errors = []; const bad = (m) => { errors.push(m); };
  if (!isObj(data)) return { ok: false, errors: ['Это не файл сохранения'] };
  if (data.app !== DB_NAME) return { ok: false, errors: ['Файл от другого приложения'] };
  if (data.formatVersion !== SCHEMA) return { ok: false, errors: ['Версия файла не поддерживается: ' + String(data.formatVersion).slice(0, 20)] };
  if (!str(data.contentVersion, 20) || !date(data.exportedAt)) bad('Нет версии содержания или даты');
  const s = data.state;
  if (!isObj(s)) return { ok: false, errors: ['В файле нет прогресса'] };
  if (s.schemaVersion !== SCHEMA) bad('Версия прогресса не поддерживается');
  if (!str(s.contentVersion, 20) || !date(s.createdAt)) bad('Нет даты создания');
  if (!isObj(s.settings) || typeof s.settings.muted !== 'boolean' || !(s.settings.lastBackup === null || date(s.settings.lastBackup))) bad('Настройки повреждены');
  if (!Array.isArray(s.awards) || !s.awards.every((a) => known.awards.includes(a)) || new Set(s.awards).size !== s.awards.length) bad('Неизвестная награда');
  if (!isObj(s.lessons)) bad('Нет раздела занятий');
  else for (const [id, l] of Object.entries(s.lessons)) {
    if (!known.lessons.includes(id)) { bad('Неизвестное занятие: ' + id.slice(0, 20)); continue; }
    if (!isObj(l) || !(l.block === null || known.blocks.includes(l.block)) || !Array.isArray(l.seen) || !l.seen.every((b) => known.blocks.includes(b)) || !(l.show === null || ['dance', 'piano'].includes(l.show)) || typeof l.participated !== 'boolean' || !nat(l.finished)) { bad('Занятие повреждено'); continue; }
    checkRun(l.run, known, 'Первый билет', bad);
  }
  if (!isObj(s.missions)) bad('Нет раздела миссий');
  else for (const [id, m] of Object.entries(s.missions)) {
    if (!known.missions.includes(id)) { bad('Неизвестная миссия: ' + id.slice(0, 20)); continue; }
    if (!isObj(m) || !nat(m.runs) || !nat(m.finished)) { bad('Миссия повреждена'); continue; }
    checkRun(m.run, known, 'Миссия', bad);
  }
  if (!Array.isArray(s.events) || s.events.length > 600 || !s.events.every((e) => isObj(e) && str(e.id) && str(e.runId) && str(e.roundId) && date(e.at) && str(e.place) && MODES.includes(e.mode) && known.actors.includes(e.target) && ['left', 'right'].includes(e.side) && ['a', 'b'].includes(e.art) && ['a', 'b'].includes(e.voice) && (e.firstChoice === null || known.actors.includes(e.firstChoice)) && nat(e.attempts, 9) && nat(e.replays) && OUTCOMES.includes(e.outcome))) bad('Журнал ответов повреждён');
  if (!Array.isArray(s.observations) || s.observations.length > 500 || !s.observations.every((o) => isObj(o) && str(o.id) && date(o.at) && known.lessons.includes(o.lessonId) && Object.keys(SCALES).every((k) => SCALES[k].includes(o[k])) && typeof o.tired === 'boolean' && str(o.note, 2000))) bad('Отметки папы повреждены');
  return errors.length ? { ok: false, errors } : { ok: true, errors, state: structuredClone(s) };
}
