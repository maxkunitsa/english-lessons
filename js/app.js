import { h, $, wait, icon, roundBtn, img, toast, sparkle } from './ui.js';
import { audio } from './audio.js';
import { store } from './store.js';
import { pic, files, src } from './pic.js';
import { games } from './games.js';
import * as C from './core.js';
import { openParent, observationForm } from './parent.js';

const app = { prompts: null, data: null, words: [], byId: {}, path: null, lesson: null, texts: {}, missingImages: [], goHome: () => map(), store, audio };
window.__lumi = app;
const view = $('#view'), hud = $('#hud'), sheet = $('#sheet');
const S = () => store.state, save = () => store.save(), lang = () => S().settings.lang;
const G = games(app), ui = G.ui;
const FEED = ['yes', 'great', 'well_done', 'listen_again', 'thank_you', 'goodbye', 'hello', 'super', 'new_star'];
let screen = 0;

function mount(bg) {
  screen++; audio.stop(); G.finger(null); $('#bg').className = 'bg-' + bg; document.body.dataset.scene = bg;
  view.className = ''; view.replaceChildren(); hud.replaceChildren(); sheet.replaceChildren(); document.body.classList.remove('sheeted'); view.style.animation = 'none'; void view.offsetWidth; view.style.animation = '';
  const my = screen; return () => my === screen;
}
function sheetOpen(title, ...kids) {
  const close = () => { audio.stop(); sheet.replaceChildren(); document.body.classList.remove('sheeted'); };
  sheet.replaceChildren(h('div', { class: 'veil', onclick: close }), h('section', { class: 'paper', role: 'dialog', 'aria-modal': 'true', 'aria-label': title }, h('header', {}, h('h2', {}, title), roundBtn('close', 'Закрыть', close, 'ghost')), h('div', { class: 'scroll' }, ...kids)));
  document.body.classList.add('sheeted'); return close;
}
const get = async (u) => { const r = await fetch(u); if (!r.ok) throw new Error(u); return r.json(); };
const loadImg = (u) => new Promise((res) => { const i = new Image(); i.onload = res; i.onerror = () => { app.missingImages.push(u); res(); }; i.src = u; });
const common = () => [...['map', 'next'].map((k) => `${lang()}/p_${k}`), 'en-a/_hello', 'sfx/chime', 'sfx/pling'];

async function boot() {
  view.className = 'splash'; view.replaceChildren(h('div', { class: 'moonlet' }), h('p', {}, 'Луми зажигает фонарики…'));
  try { let r; [app.data, app.prompts, app.path, r] = await Promise.all(['data/words.json', 'data/prompts.json', 'data/map-path.json', 'data/ready.json'].map(get)); app.ready = r.lessons; }
  catch { view.replaceChildren(h('p', {}, 'Игра не загрузилась. Проверьте интернет.'), h('button', { class: 'patch', onclick: () => location.reload() }, 'Ещё раз')); return; }
  app.words = app.data.words; for (const w of app.words) app.byId[w.id] = w;
  store.onStatus = (s) => { if (!s.ok) toast('Папе: прогресс не сохраняется на планшете. Откройте экран папы → «Копия».', 6000); };
  await store.init();
  audio.muted = () => S().settings.muted;
  audio.onMuted = async (key) => { const t = app.texts[key]; if (t) { toast('Прочитайте вслух: ' + t, 2800); await wait(1500); } };
  const p = innerHeight > innerWidth ? 'p' : 'l';
  await Promise.all([audio.load(common()), loadImg(`assets/img/map_${p}.webp`), ...['lantern_on', 'lantern_off', 'star', 'lumi_offer_open', 'owl_open'].map((n) => loadImg(`assets/img/${n}.webp`))]);
  document.addEventListener('visibilitychange', () => { if (document.hidden) audio.stop(); }); addEventListener('pagehide', () => audio.stop());
  for (let i = 0; i < 12; i++) $('#motes').append(h('i', { style: { left: Math.random() * 100 + '%', top: 25 + Math.random() * 70 + '%', '--d': 7 + Math.random() * 9 + 's', '--o': -Math.random() * 12 + 's' } }));
  map();
}

/* ───────────── Карта ───────────── */
function holdButton() {
  let t; const b = h('button', { class: 'dadkey', type: 'button', 'aria-label': 'Экран папы. Удерживайте две секунды' }, h('i', { class: 'ring' }), icon('book'), h('span', {}, 'Папе'));
  const off = () => { clearTimeout(t); b.classList.remove('hold'); }, on = (e) => { e.preventDefault(); off(); b.classList.add('hold'); t = setTimeout(() => { off(); openParent(app); }, 1600); };
  b.addEventListener('pointerdown', on); ['pointerup', 'pointerleave', 'pointercancel'].forEach((x) => b.addEventListener(x, off)); b.addEventListener('contextmenu', (e) => e.preventDefault());
  b.addEventListener('click', (e) => { if (e.detail === 0) openParent(app); else toast('Папе: удерживайте кнопку две секунды'); }); return b;
}
let greeted = false;
function map(fresh = null) {
  const live = mount('map'), s = S(), cur = C.nextLesson(s), P = app.path[innerHeight > innerWidth ? 'p' : 'l']; document.body.dataset.scene = 'map';
  const lit = app.words.filter((w) => s.words[w.id]).length, stars = s.awards.filter((a) => a.startsWith('star-')).length;
  const isle = h('div', { class: 'isle' }, app.data.lessons.map(({ n, title }, i) => {
    const st = s.lessons[n] || {}, open = n <= app.ready && C.isOpen(s, n), done = !!st.finished, now = open && n === cur && !done;
    return h('button', { class: 'node ' + (done ? 'done' : open ? 'open' : 'off') + (now ? ' now' : ''), type: 'button', 'data-n': n, 'aria-label': `${ui('lesson')} ${n}. ${title}`, style: { left: P[i][0] + '%', top: P[i][1] + '%' }, onclick: () => (open ? card(n) : toast(n > app.ready ? 'Это занятие ещё готовится' : ui('soon'))) }, img(done ? 'lantern_on' : 'lantern_off'), h('b', {}, n), s.awards.includes('star-' + n) && img('star', '', 'st'));
  }));
  view.className = 'map'; const bar = G.todo('map'); bar.set('tap', 'map');
  view.replaceChildren(h('div', { class: 'sea' }), isle, h('div', { class: 'maphead' }, h('span', { class: 'count' }, img('lantern_on'), `${lit} ${ui('words')}`), stars ? h('span', { class: 'count' }, img('star'), stars) : null), h('div', { class: 'mapfoot' }, bar));
  hud.append(h('span', { class: 'grow' }), holdButton());
  const el = isle.querySelector('.now'); if (el) G.finger(el, 2500);
  if (fresh) setTimeout(() => { if (live()) sparkle(isle.querySelector(`[data-n="${fresh}"]`), 20); }, 400);
  if (!greeted) view.addEventListener('pointerdown', () => { greeted = true; }, { once: true });
}
function card(n) {
  greeted = true; const L = app.data.lessons[n - 1], st = C.lessonState(S(), n), w = app.words.filter((x) => x.l === n); G.finger(null);
  const pics = w.length ? w.map((x) => x.pic) : ['unicorn', 'star_s', 'lumi_hello', 'love', 'owl'];
  sheetOpen(`${n}. ${L.title}`, h('div', { class: 'lcard' }, h('div', { class: 'wpics' }, pics.map((p) => h('span', {}, pic(p)))),
    h('div', { class: 'go2' },
      h('button', { class: 'patch', type: 'button', 'data-go': 'lesson', onclick: () => start(n) }, h('img', { src: src('lumi_hello'), alt: '' }), st.step ? ui('go_on') : st.finished ? ui('again') : ui('lesson'), h('small', {}, w.length ? `${w.length} ${ui('words')}` : L.theme)),
      h('button', { class: 'patch teal', type: 'button', 'data-go': 'mission', disabled: !st.finished && !S().settings.openAll, onclick: () => mission(n) }, h('img', { src: src('owl'), alt: '' }), ui('mission'), h('small', {}, st.finished || S().settings.openAll ? '★' : ui('after_lesson'))), n === C.LESSONS && st.finished ? diplomaButton() : null)));
}

/* ───────────── Загрузка занятия ───────────── */
function assets(L, rounds) {
  const au = new Set(common()), im = new Set(), add = (v, k, s) => { const key = `en-${v}/${k}`; au.add(key); app.texts[key] = s; }, word = (id) => { const w = app.byId[id]; for (const l of ['en', 'ru', 'uk', 'de']) { au.add(l + '/' + id); app.texts[l + '/' + id] = w[l]; } pics(w.pic); }, pics = (p) => files(p).forEach((f) => im.add(f));
  const round = (r, v) => { if (r.k) add(r.v || v, r.k, r.s); [...(r.t || [r.p]), ...(r.o || [])].forEach(pics); };
  FEED.forEach((k) => { au.add('en-a/_' + k); au.add('en-b/_' + k); }); for (const k of Object.keys(app.prompts)) if (k !== 'ui') au.add(`${lang()}/p_${k}`);
  if (rounds) rounds.forEach((r) => round(r, 'b'));
  else { L.words.forEach((id) => { word(id); add('a', app.byId[id].k, app.byId[id].q); });
    for (const s of L.steps) { (s.rounds || s.ask || []).forEach((r) => round(r, s.type === 'truth' ? 'b' : 'a')); (s.frames || []).forEach((f) => { add(f.who === 'owl' ? 'b' : 'a', f.k, f.s); f.cast.forEach(pics); }); if (s.out) { Object.values(s.out).forEach((o) => { add('a', o.k, o.s); pics(o.p); }); s.slots.flat().forEach((x) => pics(x.p)); } } }
  ['lumi_yes', 'lumi_no', 'lumi_hello'].forEach(pics); for (const f of ['lumi_offer_open', 'lumi_offer_closed', 'lumi_wave_open', 'lumi_wave_happy', 'owl_open', 'owl_closed', 'owl_happy']) im.add(`assets/img/${f}.webp`);
  return { au: [...au], im: [...im] };
}
async function prepare(L, rounds, bg) {
  const live = mount(bg), bar = h('i'), box = h('div', { class: 'loadbar' }, bar); view.className = 'splash'; view.replaceChildren(h('div', { class: 'moonlet' }), h('p', {}, ui('loading')), box);
  const A = assets(L, rounds); app.missingImages = []; let a = 0, b = 0; const step = () => { bar.style.width = (100 * (a + b)) / (A.au.length + A.im.length) + '%'; };
  await Promise.all([audio.load(A.au, (n) => { a = n; step(); }), ...A.im.map((u) => loadImg(u).then(() => { b++; step(); }))]);
  if (live() && audio.missing.size) toast(`Папе: не загрузились реплики (${audio.missing.size}). Их текст появится на экране.`, 5000);
  return live();
}
async function fetchLesson(n) { try { return await get(`data/lessons/${C.pad(n)}.json`); } catch { toast('Занятие не загрузилось. Проверьте интернет.', 5000); map(); return null; } }

/* ───────────── Занятие ───────────── */
async function start(n) {
  audio.unlock(); const L = await fetchLesson(n); if (!L) return; app.lesson = L; const st = C.lessonState(S(), n);
  const R = L.steps.find((s) => s.type === 'review'); if (R) { R.rounds = C.due(S(), app.words, n, R.n).map((w, i) => ({ ...C.wordRound(w, app.words), v: i % 2 ? 'b' : 'a' })); }
  if (!(await prepare(L, null, L.bg))) return;
  runStep(Math.min(st.step || 0, L.steps.length - 1));
}
function bars(L, i, next) {
  const mute = () => { const s = S().settings; s.muted = !s.muted; save(); audio.stop(); b.replaceChildren(icon(s.muted ? 'mute' : 'sound')); toast(s.muted ? 'Звук выключен: реплики читает папа' : 'Звук включён'); runStep(i); };
  const b = roundBtn(S().settings.muted ? 'mute' : 'sound', 'Звук реплик', mute, 'ghost');
  hud.append(roundBtn('home', 'На карту, место сохранится', () => map(), 'ghost'), h('span', { class: 'beads', role: 'img', 'aria-label': `Часть ${i + 1} из ${L.steps.length}` }, L.steps.map((_, k) => h('i', { class: k < i ? 'lit' : k === i ? 'now' : '' }))), b, next ? roundBtn('skip', 'Пропустить эту часть', next, 'ghost') : null);
}
function runStep(i) {
  const L = app.lesson, n = L.n, s = L.steps[i], st = C.lessonState(S(), n), live = mount(L.bg); st.step = i || null; save();
  const done = () => { if (live()) runStep(i + 1); }; bars(L, i, s.type !== 'finish' && done);
  switch (s.type) {
    case 'hello': return G.tale({ frames: s.frames, prompt: 'hello', done, live });
    case 'review': return s.rounds.length ? G.ask({ rounds: s.rounds, place: 'review', prompt: 'review', n, done, live }) : done();
    case 'meet': return G.meet({ ids: s.words, n, done, live });
    case 'pick': return G.ask({ rounds: s.rounds, place: 'pick', prompt: s.word ? 'listen_tap' : 'listen_many', n, done, live });
    case 'order': return G.ask({ rounds: s.rounds, place: 'order', prompt: 'in_order', ordered: true, n, done, live });
    case 'truth': return G.truth({ rounds: s.rounds, n, done, live });
    case 'read': return G.ask({ rounds: s.rounds, place: 'read', prompt: 'read', read: true, n, done, live });
    case 'boss': return G.boss({ step: s, done, live });
    case 'detect': return G.detect({ ids: s.words, done, live });
    case 'story': return G.tale({ frames: s.frames, prompt: 'story', live, done: () => { if (live()) G.ask({ rounds: s.ask, place: 'story', prompt: 'listen_tap', n, done, live }); } });
    default: return finishStep(L, live);
  }
}
function diploma() {
  const known = app.words.filter((w) => S().words[w.id]).length, stars = S().awards.filter((a) => a.startsWith('star-')).length;
  sheetOpen('Диплом', h('div', { class: 'diploma', lang: 'en' }, h('div', { class: 'heroes' }, ['owl', 'lumi_hello', 'unicorn'].map((p) => h('span', {}, pic(p)))), h('h3', {}, 'Diploma'), h('p', {}, 'The Big Show is a big success!'), h('b', {}, `${known} English words`), stars ? h('div', { class: 'dstars', 'aria-label': `${stars} stars` }, Array.from({ length: stars }, () => img('star'))) : null, h('p', { class: 'sign' }, 'Lumi and Owl')));
  sparkle($('#sheet .diploma h3'), 24); audio.play('en-a/_well_done');
}
const diplomaButton = () => h('button', { class: 'patch', type: 'button', 'data-go': 'diploma', onclick: diploma }, icon('star'), 'Диплом');
function finishStep(L, live) {
  const n = L.n, st = C.lessonState(S(), n), last = n === C.LESSONS;
  G.finish({ L, live, done: () => { C.grant(S(), 'lantern-' + n); st.finished++; st.step = null; save(); },
    extra: () => [h('button', { class: 'patch', type: 'button', 'data-go': 'map', onclick: () => map(n) }, icon('home'), ui('to_map')), h('button', { class: 'patch teal', type: 'button', onclick: () => mission(n) }, icon('star'), ui('mission')),
      h('button', { class: 'patch paperish', type: 'button', onclick: () => sheetOpen(`${ui('offscreen')}: ${L.dad.title}`, h('p', { class: 'lead' }, L.dad.do), L.dad.say.map((s) => h('p', { class: 'say', lang: 'en' }, s)), h('p', { class: 'quiet' }, 'По желанию. Принимайте любой ответ: жест, другой язык или одно слово.')) }, icon('hand'), ui('offscreen')),
      h('button', { class: 'patch paperish', type: 'button', onclick: () => sheetOpen('Три отметки папы', observationForm(app, n, () => { sheet.replaceChildren(); document.body.classList.remove('sheeted'); toast('Записано'); })) }, icon('book'), 'Папе'), last && diplomaButton()] });
}

/* ───────────── Миссия «Сама»: голос Совы, новые слова вперемешку со старыми ───────────── */
async function mission(n) {
  audio.unlock(); const L = await fetchLesson(n); if (!L) return; app.lesson = L; const rounds = C.missionRounds(L, app.words, S()), bg = ['glade', 'stage', 'home', 'road', 'camp'][(C.lessonState(S(), n).missions + n) % 5];
  if (!(await prepare(L, rounds, bg))) return; const live = mount(bg);
  hud.append(roundBtn('home', 'На карту', () => map(), 'ghost'), h('span', { class: 'grow' }));
  G.ask({ rounds, place: 'mission', voice: 'b', prompt: 'mission', n, live, done: async () => {
    const st = C.lessonState(S(), n), isNew = C.grant(S(), 'star-' + n); st.missions++; save(); const star = img('star', 'Звезда'); star.style.height = '34dvh';
    view.className = 'play fin'; view.replaceChildren(h('span'), star, h('div', { class: 'finbtns' }, h('button', { class: 'patch', type: 'button', 'data-go': 'map', onclick: () => map(n) }, icon('home'), ui('to_map')), h('button', { class: 'patch teal', type: 'button', onclick: () => mission(n) }, icon('again'), ui('again'))));
    sparkle(star, 26); await audio.play('sfx/chime'); if (live()) await audio.play('en-b/_' + (isNew ? 'new_star' : 'well_done'));
  } });
}
addEventListener('resize', () => { if (document.body.dataset.scene === 'map' && !document.body.classList.contains('sheeted')) map(); });
app.map = map; app.start = start; app.mission = mission; app.runStep = runStep;
boot();
