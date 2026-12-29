import { h, $, wait, icon, roundBtn, img, actor, toast, fly, sparkle } from './ui.js';
import { audio } from './audio.js';
import { store } from './store.js';
import * as C from './core.js';
import { openParent, observationForm } from './parent.js';

const app = { items: null, lesson: null, plan: null, lexicon: null, missingImages: [], known: null, voiceKey, missionReady, goHome: () => home(), store, audio };
const view = $('#view'), hud = $('#hud'), note = $('#note'), sheet = $('#sheet');
const NAME = { cat: 'Кот', unicorn: 'Единорог' };
const LANG = { 'en-US': 'English', 'uk-UA': 'Українська', 'ru-RU': 'Русский', 'de-CH': 'Deutsch' };
let screen = 0, onHide = null;

function voiceKey(line, voice = 'a') { return app.items.voices[voice].folder + '/' + line; }
const say = (line, voice) => audio.play(voiceKey(line, voice));
const askId = (target) => app.lesson.requests.find((r) => r.targetId === target).audioId;
const S = () => store.state;
const L = () => (S().lessons['01a'] ??= { block: null, seen: [], show: null, participated: false, finished: 0, run: null });
const M = () => (S().missions[app.lesson.mission.id] ??= { runs: 0, finished: 0, run: null });
const save = () => store.save();

function mount(scene, cls, ...kids) {
  screen++; audio.stop(); onHide = null;
  $('#bg').className = 'bg-' + scene; document.body.dataset.scene = scene;
  view.className = cls; view.replaceChildren(...kids.flat(9).filter(Boolean)); hud.replaceChildren(); note.replaceChildren(); sheet.replaceChildren(); document.body.classList.remove('sheeted');
  const my = screen; return () => my === screen;
}

/* ───────────── Старт ───────────── */
const SPRITES = ['cat_a', 'cat_b', 'unicorn_a', 'unicorn_b', 'owl'].flatMap((n) => ['open', 'closed', 'happy'].map((f) => n + '_' + f))
  .concat(['lumi_open', 'lumi_closed', 'lumi_wave_open', 'lumi_wave_happy', 'lumi_offer_open', 'lumi_offer_closed', 'ticket', 'star', 'lantern_on', 'lantern_off', 'sack', 'piano', 'tutu', 'stump', 'podium', 'cloud', 'bg_home_l', 'bg_home_p', 'bg_stage_l', 'bg_stage_p', 'bg_glade_l', 'bg_glade_p']);
function audioKeys() {
  const I = app.items, k = [];
  for (const v of Object.values(I.voices)) for (const l of v.lines) k.push(v.folder + '/' + l);
  for (const loc of I.locales.slice(1)) { for (const id of Object.keys(I.items)) k.push(loc + '/' + id); k.push(loc + '/tap'); }
  return k.concat(I.sfx.map((s) => 'sfx/' + s));
}
function missionReady() {
  const need = ['a', 'b'].flatMap((v) => app.items.voices[v].lines.map((l) => voiceKey(l, v)));
  return need.every((k) => audio.has(k)) && !app.missingImages.some((n) => !n.startsWith('bg_'));
}
async function boot() {
  view.className = 'splash'; view.replaceChildren(h('div', { class: 'moonlet' }), h('p', {}, 'Луми зажигает фонарики…'));
  const get = async (u) => { const r = await fetch(u); if (!r.ok) throw new Error(u); return r.json(); };
  try { [app.items, app.lesson, app.plan, app.lexicon] = await Promise.all(['data/items.json', 'data/lessons/01a.json', 'data/plan.json', 'data/lexicon.json'].map(get)); }
  catch (e) { view.replaceChildren(h('p', {}, 'Игра не загрузилась. Проверьте интернет.'), h('button', { class: 'patch', onclick: () => location.reload() }, 'Ещё раз')); return; }
  app.known = { actors: app.lesson.actors, lessons: [app.lesson.lessonId], missions: [app.lesson.mission.id], blocks: app.lesson.blocks, awards: [app.lesson.participationReward, app.lesson.missionReward] };
  store.onStatus = (s) => { if (!s.ok) toast('Папе: прогресс не сохраняется на планшете. Откройте экран папы → «Копия».', 6000); };
  await store.init(app.lesson.contentVersion);
  audio.muted = () => S().settings.muted;
  audio.onMuted = async (key) => { const id = key.split('/')[1], t = app.items.items[id] || app.items.lines[id]; if (t) toast('Прочитайте вслух: ' + (t.text ? t.text['en-US'] : t['en-US']), 2600); await wait(1500); };
  await Promise.all([audio.load(audioKeys()), ...SPRITES.map((n) => new Promise((res) => { const i = new Image(); i.onload = res; i.onerror = () => { app.missingImages.push(n); res(); }; i.src = `assets/img/${n}.webp`; }))]);
  document.addEventListener('visibilitychange', () => { if (document.hidden) { audio.stop(); onHide && onHide(); } });
  addEventListener('pagehide', () => { audio.stop(); onHide && onHide(); });
  for (let i = 0; i < 16; i++) $('#motes').append(h('i', { style: { left: Math.random() * 100 + '%', top: 25 + Math.random() * 70 + '%', '--d': 7 + Math.random() * 9 + 's', '--o': -Math.random() * 12 + 's' } }));
  home();
}

/* ───────────── Главный экран ───────────── */
function holdButton() {
  let t; const b = h('button', { class: 'dadkey', type: 'button', 'aria-label': 'Экран папы. Удерживайте две секунды' }, h('i', { class: 'ring' }), icon('book'), h('span', {}, 'Папе'));
  const off = () => { clearTimeout(t); b.classList.remove('hold'); };
  const on = (e) => { e.preventDefault(); off(); b.classList.add('hold'); t = setTimeout(() => { off(); openParent(); }, 1600); };
  b.addEventListener('pointerdown', on); ['pointerup', 'pointerleave', 'pointercancel'].forEach((x) => b.addEventListener(x, off));
  b.addEventListener('contextmenu', (e) => e.preventDefault());
  b.addEventListener('click', (e) => { if (e.detail === 0) openParent(); else toast('Папе: удерживайте кнопку две секунды'); });
  return b;
}
function home(fresh = null) {
  const l = L(), m = M(), ready = missionReady(), has = (id) => S().awards.includes(id);
  const lumi = h('button', { class: 'lumi-home', type: 'button', 'aria-label': 'Луми здоровается', onclick: async () => { lumi.classList.add('hop'); await say('hello'); lumi.classList.remove('hop'); } }, actor('lumi', { alt: 'Дракончик Луми', faces: ['open', 'closed'] }));
  const lan = h('span', { class: 'prize lan' }, img(has('lantern-01') ? 'lantern_on' : 'lantern_off', has('lantern-01') ? 'Фонарик горит' : 'Фонарик ещё не зажжён'));
  const star = h('span', { class: 'prize st' + (has('star-01') ? '' : ' empty') }, img('star', has('star-01') ? 'Звезда получена' : 'Место для звезды'));
  const card = (cls, title, sub, pics, go, off) => h('button', { class: 'door ' + cls + (off ? ' off' : ''), type: 'button', 'aria-label': title + '. ' + sub, onclick: go }, h('span', { class: 'pics' }, pics), h('b', {}, title), h('small', {}, sub));
  mount('home', 'home',
    h('h1', {}, h('span', {}, 'Луми'), h('small', {}, 'и два билета на шоу')),
    h('div', { class: 'shelf' }, lan, star), lumi,
    h('div', { class: 'doors' },
      card('together', 'Вместе', l.block ? 'Продолжить' : l.finished ? 'Сыграть снова' : 'Играем с папой', [img('cat_a_open'), img('ticket', '', 'tick'), img('unicorn_a_open')], startLesson),
      card('solo', 'Сама', !ready ? 'Пока не готово: нет звука' : m.run ? 'Продолжить' : m.finished ? 'Другие артисты' : 'Раздай билеты', [img('owl_open'), img('ticket', '', 'tick')], () => (ready ? startMission() : toast('Папе: не загрузились реплики. Обновите страницу или играйте вместе.')), !ready)));
  hud.append(h('span', { class: 'grow' }), holdButton());
  if (fresh) { const e = fresh === 'star-01' ? star : lan; setTimeout(() => { sparkle(e); audio.play('sfx/chime'); }, 350); }
}

/* ───────────── Занятие вместе ───────────── */
function startLesson() {
  const l = L();
  if (l.block) return runBlock(l.block);
  sheetOpen('Перед началом', h('div', { class: 'prep' }, h('p', {}, 'Экран нужен примерно половину времени. Главное происходит с настоящими игрушками.'), h('ul', { class: 'ticks' }, app.lesson.guide.props.map((p) => h('li', {}, p))), h('p', { class: 'quiet' }, 'Около 32 минут. Закончить можно раньше: после смены ролей занятие уже состоялось.')),
    h('button', { class: 'patch big', onclick: () => { L().seen = []; L().show = null; L().participated = false; L().run = null; runBlock('welcome'); } }, 'Начинаем', icon('next')));
}
function sheetOpen(title, ...kids) {
  const box = h('section', { class: 'paper', role: 'dialog', 'aria-modal': 'true', 'aria-label': title }, h('header', {}, h('h2', {}, title), roundBtn('close', 'Закрыть', close, 'ghost')), h('div', { class: 'scroll' }, ...kids));
  function close() { sheet.replaceChildren(); document.body.classList.remove('sheeted'); }
  sheet.replaceChildren(h('div', { class: 'veil', onclick: close }), box); document.body.classList.add('sheeted'); return close;
}
const BLOCK = { welcome, reveal, ticket: ticketBlock, swap, show, languages, bonus, finish };
function runBlock(id) {
  const l = L(); l.block = id; if (!l.seen.includes(id)) l.seen.push(id); save(); BLOCK[id]();
}
function participate() { const l = L(); if (!l.participated) { l.participated = true; } save(); }
function lessonHud(id, { next = true } = {}) {
  const B = app.lesson.blocks, i = B.indexOf(id), g = app.lesson.guide.blocks[id];
  const mute = () => { const s = S().settings; s.muted = !s.muted; save(); audio.stop(); onHide && onHide(); b.replaceChildren(icon(s.muted ? 'mute' : 'sound')); b.setAttribute('aria-pressed', s.muted); toast(s.muted ? 'Звук выключен: реплики читает папа' : 'Звук включён'); };
  const b = roundBtn(S().settings.muted ? 'mute' : 'sound', 'Звук реплик', mute, 'ghost');
  hud.append(roundBtn('home', 'Домой, место сохранится', () => home(), 'ghost'),
    h('span', { class: 'beads', role: 'img', 'aria-label': `Часть ${i + 1} из ${B.length}: ${g.title}` }, B.map((x, k) => h('i', { class: k < i ? 'lit' : k === i ? 'now' : '' }))),
    b, id !== 'finish' && roundBtn('moon', 'Закончить сегодня', () => runBlock('finish'), 'ghost'));
  const go = next && i < B.length - 1 ? roundBtn('next', 'Дальше', () => runBlock(B[i + 1]), 'go') : null;
  note.append(h('button', { class: 'cue', type: 'button', onclick: () => guide(id) }, h('b', {}, 'Папе'), h('span', {}, g.cue), icon('up')), go || '');
  return go;
}
function guide(id) {
  const g = app.lesson.guide.blocks[id], B = app.lesson.blocks;
  const close = sheetOpen(`${g.title} · ${g.min} мин`, h('div', { class: 'guide' },
    h('div', { class: 'col' }, h('h3', {}, 'Скажите'), g.say.map((s) => h('p', { class: 'say', lang: 'en' }, s))),
    h('div', { class: 'col' }, h('h3', {}, 'Сделайте'), h('ol', {}, g.do.map((s) => h('li', {}, s))), h('p', { class: 'tip' }, g.tip))),
    h('h3', {}, 'Перейти к другой части'), h('div', { class: 'jump' }, B.map((b) => h('button', { class: 'chip' + (b === id ? ' on' : ''), onclick: () => { close(); runBlock(b); } }, app.lesson.guide.blocks[b].title))));
}

function welcome() {
  const lumi = h('button', { class: 'hero', type: 'button', 'aria-label': 'Луми здоровается' }, actor('lumi_wave', { alt: 'Луми машет', faces: ['open', 'happy'] }));
  const pick = (id, pic, t) => { const b = h('button', { class: 'choice' + (L().show === id ? ' on' : ''), type: 'button', 'aria-pressed': L().show === id, onclick: () => { L().show = id; save(); view.querySelectorAll('.choice').forEach((x) => { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); }); sparkle(b, 8); go.classList.add('pulse'); } }, img(pic), h('b', {}, t)); return b; };
  const live = mount('stage', 'welcome', h('div', { class: 'left' }, lumi, h('div', { class: 'twotix' }, img('ticket', 'Два золотых билета'), img('ticket'))), h('div', { class: 'choices' }, pick('dance', 'tutu', 'Танец'), pick('piano', 'piano', 'Пианино')));
  const go = lessonHud('welcome');
  lumi.addEventListener('click', async () => { lumi.firstChild.happy(); await say('hello'); if (live()) lumi.firstChild.happy(false); });
}

function reveal() {
  const order = app.lesson.actors; let out = 0, busy = false;
  const sack = h('button', { class: 'sack', type: 'button', 'aria-label': 'Волшебный мешок' }, img('sack', 'Мешок, в котором кто-то прячется'));
  const slot = order.map((a) => { const x = actor(a + '_a', { alt: NAME[a] }); return h('button', { class: 'toy hid', type: 'button', 'aria-label': NAME[a], disabled: true, onclick: () => name(a, x) }, x); });
  const live = mount('stage', 'reveal', slot[0], sack, slot[1]); const go = lessonHud('reveal');
  async function name(a, x) { x.happy(); const r = await say(a); if (live()) { x.happy(false); if (r === 'failed') toast('Звук не загрузился. Назовите артиста сами.'); } }
  sack.addEventListener('click', async () => {
    if (busy || out > 1) { if (!busy) { const k = Math.random() < .5 ? 0 : 1; slot[k].click(); } return; }
    busy = true; sack.classList.add('shake'); await wait(550); if (!live()) return; sack.classList.remove('shake');
    const s = slot[out], a = order[out]; s.classList.remove('hid'); s.disabled = false; sparkle(s, 10); out++; sack.classList.toggle('empty', out > 1);
    await name(a, s.firstChild); busy = false; if (out > 1 && live()) go.classList.add('pulse');
  });
}

/* ───────────── Общий движок «билет по просьбе» ───────────── */
function tickets({ place, cfg, art, voice, scene, holder, demo, onChoice, onDone, buildHud }) {
  const who = app.items.voices[voice].who, run = holder.run, R = () => run.rounds[run.index];
  const asker = who === 'owl' ? actor('owl', { alt: 'Сова' }) : actor('lumi_offer', { alt: 'Луми с билетом', faces: ['open', 'closed'] });
  const tick = img('ticket', '', 'tick'), spk = h('button', { class: 'speak', type: 'button', 'aria-label': 'Послушать просьбу' }, h('i'), h('i'), icon('sound'));
  const base = scene === 'stage' ? 'podium' : 'stump';
  const spots = {}; for (const a of app.lesson.actors) { const x = actor(a + '_' + art, { alt: NAME[a] }); spots[a] = h('button', { class: 'spot', type: 'button', 'aria-label': NAME[a], onclick: () => choose(a) }, x, img(base, '', 'base')); spots[a].actor = x; }
  const stubs = h('div', { class: 'stubs', 'aria-hidden': 'true' }, run.rounds.map(() => img('ticket')));
  const row = h('div', { class: 'row' });
  const live = mount(scene, 'tickets ' + who + (place === 'lesson' ? ' lsn' : ''), h('div', { class: 'asker' }, img('cloud', '', 'puff'), asker, tick, spk), row, stubs);
  buildHud(() => skip());
  let busy = false; run.turn = C.step(run.turn, { type: 'PAUSE' });
  onHide = () => { run.turn = C.step(run.turn, { type: 'PAUSE' }); save(); if (!busy) paint(); };
  const set = (ev) => { const n = C.step(run.turn, ev, R().target, cfg.maxAttempts); const ch = n !== run.turn; run.turn = n; if (ch) save(); return ch; };
  function lay() { const o = run.stage === 'rounds' ? (R().side === 'left' ? [R().target, other(R().target)] : [other(R().target), R().target]) : app.lesson.actors; row.replaceChildren(...o.map((a) => spots[a])); }
  const other = (a) => app.lesson.actors.find((x) => x !== a);
  function paint() {
    const p = run.turn.phase, r = run.stage === 'rounds';
    view.dataset.phase = r ? p : 'demo'; spk.classList.toggle('call', !busy && (!r || p === 'idle' || p === 'help')); spk.classList.toggle('on', p === 'playing');
    [...stubs.children].forEach((s, i) => s.classList.toggle('used', r && i < run.index));
  }
  async function give(a, thank = true) { tick.classList.add('gone'); await fly(tick, spots[a]); if (!live()) return; spots[a].actor.happy(); sparkle(spots[a], 8); if (thank) await say('thanks', voice); await wait(450); if (!live()) return; spots[a].actor.happy(false); tick.classList.remove('gone'); }
  async function listen() {
    set({ type: 'PLAY' }); spk.classList.remove('oops'); paint();
    const r = await say(askId(R().target), voice); if (!live()) return;
    set({ type: r === 'ended' || r === 'muted' ? 'PLAYED' : 'PLAY_FAILED' }); if (r === 'failed') spk.classList.add('oops'); paint();
  }
  async function demoAll() {
    busy = true; paint();
    while (run.demoIndex < demo.length) {
      const a = demo[run.demoIndex]; spk.classList.add('on'); const r = await say(askId(a), voice); spk.classList.remove('on'); if (!live()) return;
      if (r === 'failed' || r === 'stopped') { busy = false; spk.classList.toggle('oops', r === 'failed'); return paint(); }
      await wait(350); if (!live()) return; await give(a); if (!live()) return; run.demoIndex++; save(); await wait(300); if (!live()) return;
    }
    run.stage = 'rounds'; save(); busy = false; await swapSides(); paint();
  }
  async function swapSides() { row.classList.add('mix'); await wait(320); if (!live()) return; lay(); row.classList.remove('mix'); }
  async function showAnswer() { busy = true; paint(); await say(askId(R().target), voice); if (!live()) return; await give(R().target); if (!live()) return; set({ type: 'SHOWN' }); busy = false; next(); }
  spk.addEventListener('click', async () => { if (busy) return; if (run.stage === 'demo') return demoAll(); const p = run.turn.phase; if (p === 'help') return showAnswer(); if (p === 'idle' || p === 'choose') listen(); });
  async function choose(a) {
    if (busy) return; if (run.stage !== 'rounds' || run.turn.phase !== 'choose') { spk.classList.remove('nudge'); void spk.offsetWidth; spk.classList.add('nudge'); return; }
    set({ type: 'CHOOSE', id: a }); onChoice(); const p = run.turn.phase; paint();
    if (p === 'done') { busy = true; await give(a); if (live()) { busy = false; next(); } return; }
    busy = true; spots[a].classList.add('nope'); await wait(600); if (!live()) return; spots[a].classList.remove('nope'); busy = false;
    if (p === 'help') showAnswer(); else listen();
  }
  async function next() {
    C.addEvent(S(), C.turnEvent(run, S().settings.muted ? 'adult_voice' : place === 'mission' ? 'mission' : 'listen', art, voice, place));
    if (run.index + 1 >= run.rounds.length) { run.stage = 'final'; save(); return onDone(live); }
    run.index++; run.turn = C.newTurn(); save(); await swapSides(); if (live()) paint();
  }
  function skip() { if (busy) return; if (run.stage === 'demo') { run.stage = 'rounds'; run.demoIndex = demo.length; save(); lay(); return paint(); } if (run.stage !== 'rounds') return; audio.stop(); set({ type: 'SKIP' }); next(); }
  if (run.stage === 'final') { onDone(live); return; }
  lay(); paint(); if (run.stage === 'rounds' && run.turn.phase === 'done') next();
}

function ticketBlock() {
  const l = L(), cfg = app.lesson.ticket; if (!l.run || l.run.stage === 'final') { l.run = C.newRun(cfg, app.lesson.actors); save(); }
  let go;
  tickets({ place: 'lesson', cfg, art: cfg.art, voice: cfg.voice, scene: cfg.scene, holder: l, demo: cfg.demo, onChoice: participate,
    buildHud: () => { go = lessonHud('ticket'); }, onDone: () => { view.classList.add('over'); go.classList.add('pulse'); [...view.querySelectorAll('.spot')].forEach((s) => s.actor.happy()); } });
}

function swap() {
  const step = (n, pics, t, s) => h('li', {}, h('i', { class: 'num' }, n), h('span', { class: 'pics' }, pics), h('b', {}, t), h('small', {}, s));
  const ok = h('button', { class: 'patch big', type: 'button', onclick: () => { participate(); sparkle(ok); audio.play('sfx/pling'); ok.classList.add('done'); ok.replaceChildren(icon('check'), 'Роли поменяли'); go.classList.add('pulse'); } }, 'Мы поиграли');
  mount('home', 'swap', h('div', { class: 'restcard' }, h('h2', {}, 'Экран отдыхает'), h('p', { class: 'lead' }, 'Положите планшет экраном вниз. Теперь просит дочка.'),
    h('ol', { class: 'steps' }, step('1', [img('lumi_offer_open'), img('cat_a_open')], 'Папа просит', 'Дочка передаёт игрушку'), step('2', [img('ticket')], 'Меняетесь', 'Билет переходит к дочке'), step('3', [img('unicorn_a_happy')], 'Дочка решает', 'Папа ждёт и выполняет')),
    h('div', { class: 'ladder' }, h('span', {}, 'жест'), h('span', {}, 'любой язык'), h('span', { lang: 'en' }, 'cat'), h('span', { lang: 'en' }, 'cat, please'), h('span', { lang: 'en' }, 'The cat, please.')),
    h('p', { class: 'quiet' }, 'Каждый из этих ответов получает игрушку. Времени никто не считает.'), ok));
  const go = lessonHud('swap'); if (L().participated && L().seen.includes('show')) go.classList.add('pulse');
}

const prop = () => (L().show ? h('span', { class: 'prop' }, img(L().show === 'piano' ? 'piano' : 'tutu')) : null);
function show() {
  const A = app.lesson.actors, X = {}; for (const a of A) { const x = actor(a + '_a', { alt: NAME[a] }); X[a] = h('button', { class: 'player wait', type: 'button', 'aria-label': 'Пригласить: ' + NAME[a], disabled: true, onclick: () => pick(a) }, x); X[a].actor = x; X[a].style.setProperty('--slot', A.indexOf(a)); }
  const lumi = actor('lumi_offer', { alt: 'Луми', faces: ['open', 'closed'], cls: 'mc' }); lumi.prepend(img('cloud', '', 'puff'));
  const frames = h('div', { class: 'frames', 'aria-hidden': 'true' }, h('i'), h('i'), h('i'));
  const play = h('button', { class: 'speak call', type: 'button', 'aria-label': 'Смотреть историю' }, h('i'), h('i'), icon('next'));
  const live = mount('stage', 'show', prop(), h('span', { class: 'mark m0' }), h('span', { class: 'mark m1' }), lumi, X[A[0]], X[A[1]], play, frames); const go = lessonHud('show');
  let f = 0, place = 0, free = false, busy = false; const dot = () => [...frames.children].forEach((d, i) => d.classList.toggle('on', i <= f)); dot();
  async function enter(a) { X[a].style.setProperty('--slot', place++); X[a].classList.remove('wait'); X[a].classList.add('walk'); await wait(1000); if (!live()) return; X[a].classList.remove('walk'); X[a].actor.happy(); await say('thanks'); if (live()) X[a].actor.happy(false); }
  async function bow() { for (const a of A) { X[a].classList.add('bow'); X[a].actor.happy(); } sparkle(view, 22); await audio.play('sfx/chime'); await wait(300); }
  const reset = () => { place = 0; for (const a of A) { X[a].className = 'player wait'; X[a].actor.happy(false); X[a].style.setProperty('--slot', A.indexOf(a)); } };
  play.addEventListener('click', async () => {
    if (busy) return; busy = true; play.classList.add('away');
    if (f === 0) { await say('hello'); if (!live()) return; await say('ask_cat'); if (!live()) return; await enter('cat'); f = 1; }
    else if (f === 1) { await say('ask_uni'); if (!live()) return; await enter('unicorn'); f = 2; }
    else if (f === 2) { await bow(); if (!live()) return; f = 3; play.replaceChildren(h('i'), h('i'), icon('again')); play.setAttribute('aria-label', 'Ещё раз, теперь выбирает дочка'); go.classList.add('pulse'); }
    else { await say('again'); if (!live()) return; reset(); free = true; busy = false; f = 0; dot(); for (const a of A) { X[a].disabled = false; X[a].classList.add('ask'); } view.classList.add('choosing'); return; }
    if (!live()) return; dot(); busy = false; play.classList.remove('away');
  });
  async function pick(a) {
    if (!free || busy) return; busy = true; participate(); X[a].disabled = true; for (const b of A) X[b].classList.remove('ask');
    await say(askId(a)); if (!live()) return; await enter(a); if (!live()) return; f = place; dot(); busy = false;
    if (place < 2) { for (const b of A) if (!X[b].disabled) X[b].classList.add('ask'); return; }
    busy = true; await bow(); if (!live()) return; free = false; view.classList.remove('choosing'); f = 3; busy = false; play.classList.remove('away');
  }
}

function languages() {
  let cur = 'unicorn'; const opened = new Set(); let my;
  const big = h('div', { class: 'bigtoy' }), cards = h('div', { class: 'cards' }), cmp = h('div', { class: 'cmp', 'aria-live': 'polite' });
  const tabs = h('div', { class: 'minis' }, app.lesson.actors.map((a) => h('button', { class: 'mini', type: 'button', 'aria-label': NAME[a], 'data-a': a, onclick: () => { audio.stop(); cur = a; opened.clear(); draw(); } }, img(a + '_a_open'))));
  my = mount('stage', 'languages', h('div', { class: 'lhs' }, tabs, big), h('div', { class: 'rhs' }, cards, cmp)); lessonHud('languages');
  function draw() {
    const it = app.items.items[cur]; tabs.querySelectorAll('.mini').forEach((m) => m.classList.toggle('on', m.dataset.a === cur));
    const x = actor(cur + '_a', { alt: NAME[cur] }); big.replaceChildren(x);
    cards.replaceChildren(...app.items.locales.map((loc) => {
      const en = loc === 'en-US', word = h('b', { lang: loc }, opened.has(loc) ? it.text[loc] : '• • •');
      const c = h('button', { class: 'lang' + (en ? ' en' : '') + (opened.has(loc) ? ' open' : ''), type: 'button', disabled: !en && !opened.has('en-US'), onclick: async () => {
        c.classList.add('on'); const r = await audio.play(en ? voiceKey(cur) : loc + '/' + cur); if (!my()) return; c.classList.remove('on');
        if (r === 'stopped') return; if (r === 'failed') toast('Эта запись не загрузилась'); opened.add(loc); word.textContent = it.text[loc]; c.classList.add('open'); cards.querySelectorAll('.lang').forEach((b) => { b.disabled = false; }); hint(it);
      } }, icon('sound'), h('span', {}, LANG[loc]), word); return c;
    })); hint(it);
  }
  function hint(it) {
    const got = Object.keys(it.compare.pairs).filter((l) => opened.has(l));
    cmp.replaceChildren(...(got.length ? [h('p', {}, it.compare.title), h('div', {}, h('span', { lang: 'en' }, cur === 'unicorn' ? h('span', {}, h('u', {}, 'uni'), 'corn') : 'cat'), got.map((l) => h('span', { lang: l }, it.compare.pairs[l])))] : []));
  }
  draw();
}

function bonus() {
  const A = app.lesson.actors, X = {}; let busy = false;
  for (const a of A) { const x = actor(a + '_a', { alt: NAME[a] }); X[a] = h('button', { class: 'player ask', type: 'button', 'aria-label': 'Позвать: ' + NAME[a], onclick: () => call(a) }, x); X[a].actor = x; X[a].style.setProperty('--slot', A.indexOf(a)); }
  const live = mount('stage', 'show bonus', prop(), X.cat, X.unicorn); lessonHud('bonus');
  async function call(a) { if (busy) return; busy = true; participate(); for (const b of A) X[b].classList.remove('dance'); const r = await say(askId(a)); if (!live()) return; busy = false; if (r === 'failed') toast('Позовите артиста голосом'); X[a].classList.add('dance'); X[a].actor.happy(); X[A.find((b) => b !== a)].actor.happy(false); sparkle(X[a], 8); }
}

function finish() {
  const l = L(), id = app.lesson.participationReward; let k = 0;
  const owl = actor('owl', { alt: 'Сова в шарфе' });
  const spk = h('button', { class: 'speak call', type: 'button', 'aria-label': 'Сова просит артиста' }, h('i'), h('i'), icon('sound'));
  const lan = h('button', { class: 'biglan', type: 'button', 'aria-label': 'Зажечь фонарик' }, img('lantern_off', '', 'off'), img('lantern_on', '', 'on'));
  const end = h('div', { class: 'ends' }), msg = h('p', { class: 'msg' });
  const live = mount('stage', 'finish', h('div', { class: 'guest' }, owl, spk), h('div', { class: 'award' }, lan, msg), end); lessonHud('finish', { next: false });
  spk.addEventListener('click', async () => { spk.classList.remove('call'); spk.classList.add('on'); const r = await say(k++ % 2 ? 'ask_cat' : 'ask_uni', 'b'); if (!live()) return; spk.classList.remove('on'); spk.classList.toggle('oops', r === 'failed'); if (r !== 'failed') { owl.happy(); await wait(900); if (live()) owl.happy(false); } });
  const lit = S().awards.includes(id); let shining = false;
  function draw() {
    view.classList.toggle('done', shining);
    lan.disabled = !l.participated || shining; lan.classList.toggle('ready', l.participated && !shining); lan.classList.toggle('lit', shining);
    msg.textContent = shining ? 'Goodbye!' : l.participated ? 'Коснись фонарика' : '';
    end.replaceChildren(...(shining ? [h('button', { class: 'patch', onclick: () => { reset(); runBlock('welcome'); } }, icon('again'), 'Снова'), h('button', { class: 'patch', onclick: () => home() }, icon('home'), 'Домой'), h('button', { class: 'patch paperish', onclick: () => sheetOpen('Три отметки папы', observationForm(app, () => { sheet.replaceChildren(); document.body.classList.remove('sheeted'); toast('Записано'); })) }, icon('book'), 'Папе: три отметки')]
      : l.participated ? [] : [h('button', { class: 'patch', onclick: () => { participate(); draw(); } }, icon('check'), 'Мы играли с игрушками')]));
  }
  const reset = () => { l.seen = []; l.show = null; l.participated = false; l.run = null; };
  lan.addEventListener('click', async () => {
    if (!l.participated || shining) return; shining = true; C.grant(S(), id); l.finished++; l.block = null; save(); draw(); sparkle(lan, lit ? 10 : 24);
    await audio.play('sfx/chime'); if (live()) { await say('bye'); }
  });
  draw();
}

/* ───────────── Самостоятельная миссия ───────────── */
function startMission() {
  const m = M(), cfg = app.lesson.mission;
  if (!m.run) { m.run = C.newRun(cfg, app.lesson.actors, { variant: m.runs % cfg.variants.length }); m.runs++; save(); }
  const v = cfg.variants[m.run.variant] || cfg.variants[0], had = S().awards.includes(app.lesson.missionReward); let fresh = false;
  const leave = () => home(fresh ? app.lesson.missionReward : null);
  const meet = !L().seen.includes('reveal') && m.runs === 1 && m.run.stage === 'demo' && m.run.demoIndex === 0;
  const go = () => tickets({ place: 'mission', cfg, art: v.art, voice: v.voice, scene: v.scene, holder: m, demo: cfg.demo,
    onChoice: () => { if (C.grant(S(), app.lesson.missionReward)) fresh = !had; save(); },
    buildHud: (skip) => { hud.append(roundBtn('home', 'Домой, место сохранится', leave, 'ghost'), h('span', { class: 'grow' }), roundBtn('hand', 'Как играть', () => helpSheet(), 'ghost')); note.append(h('span', { class: 'grow' }), roundBtn('next', 'Следующий ход', skip, 'go small')); },
    onDone: () => bowPick(v, m, leave) });
  if (meet) return introduce(v, go, leave); go();
}
function helpSheet() {
  audio.stop(); onHide && onHide(); const play = (k) => audio.play(k);
  sheetOpen('Как играть', h('div', { class: 'howto' }, h('div', { class: 'howpic', 'aria-hidden': 'true' }, h('span', { class: 'speak still' }, icon('sound')), icon('next'), img('ticket'), icon('next'), h('span', { class: 'tapme' }, img('cat_a_open'), icon('hand'))),
    h('div', { class: 'jump' }, app.items.locales.map((loc) => h('button', { class: 'chip', onclick: () => play(loc + '/tap') }, icon('sound'), LANG[loc])))));
  play(voiceKey('tap'));
}
// Если совместную часть пропустили, сначала знакомим с обоими героями.
function introduce(v, then, leave) {
  const seen = new Set(), A = app.lesson.actors; const go = roundBtn('next', 'Дальше', then, 'go');
  const live = mount(v.scene, 'reveal meet', A.map((a) => { const x = actor(a + '_' + v.art, { alt: NAME[a] }); const b = h('button', { class: 'toy ask', type: 'button', 'aria-label': NAME[a], onclick: async () => { b.classList.remove('ask'); x.happy(); const r = await say(a); if (!live()) return; x.happy(false); if (r === 'ended' || r === 'muted') seen.add(a); if (seen.size === 2) go.classList.add('pulse'); } }, x); return b; }));
  hud.append(roundBtn('home', 'Домой', leave, 'ghost')); note.append(h('span', { class: 'grow' }), go);
}
function bowPick(v, m, leave) {
  const A = app.lesson.actors; let done = false; const stars = h('div', { class: 'award mini' }, img('star', 'Звезда'));
  const over = () => { if (!done) { done = true; m.run = null; m.finished++; save(); } };
  const X = {}; const live = mount(v.scene, 'reveal meet bowing', A.map((a) => { const x = actor(a + '_' + v.art, { alt: NAME[a] }); X[a] = x; return h('button', { class: 'toy ask', type: 'button', 'aria-label': 'Поклон: ' + NAME[a], onclick: async (e) => { const b = e.currentTarget; b.classList.remove('bow'); void b.offsetWidth; b.classList.add('bow'); x.happy(); sparkle(b, 12); await say(a); } }, x); }), S().awards.includes(app.lesson.missionReward) && stars);
  over(); note.append(h('span', { class: 'grow' }), roundBtn('home', 'Домой', leave, 'go pulse')); hud.append(roundBtn('home', 'Домой', leave, 'ghost'));
  say('done').then((r) => { if (live() && r === 'ended' && S().awards.includes(app.lesson.missionReward)) { sparkle(stars, 14); audio.play('sfx/chime'); } });
}
window.__lumi = app;
boot();
