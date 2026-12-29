// Игры. Каждая рисует экран, говорит, что сделать сейчас, и вызывает done(), когда шаг пройден.
import { h, $, wait, icon, actor, sparkle, img } from './ui.js';
import { audio } from './audio.js';
import { pic } from './pic.js';
import * as C from './core.js';

const view = $('#view');
const ICON = { listen: 'ear', tap: 'hand', say: 'mouth', read: 'book' };
const PRAISE = ['great', 'super', 'well_done', 'yes'];
const COLS = { 2: [2, 1], 3: [3, 1], 4: [4, 1], 5: [5, 1], 6: [3, 2], 7: [4, 2], 8: [4, 2] }, COLSP = { 2: [2, 1], 3: [2, 2], 4: [2, 2], 5: [2, 3], 6: [2, 3], 7: [2, 4], 8: [2, 4] };
const tall = () => innerHeight > innerWidth;

export function games(app) {
  const S = () => app.store.state, lang = () => S().settings.lang;
  const ui = (k) => app.prompts.ui[k][lang()];
  const tell = (k) => audio.play(`${lang()}/p_${k}`);
  const en = (k, v = 'a') => audio.play(`en-${v}/${k}`);
  const save = () => app.store.save();

  /* Крупная подсказка: что делать прямо сейчас. Касание повторяет её голосом. */
  function todo(key) {
    const em = h('span', { class: 'em' }), t = h('span'), b = h('button', { class: 'todo', type: 'button', onclick: () => { if (b.say) b.say(); } }, em, t); let last = '';
    b.set = (mode, k, extra = '') => { const s = ui(k) + extra; if (last === mode + s) return; last = mode + s; b.className = 'todo ' + mode + ' fresh'; em.replaceChildren(icon(ICON[mode])); t.textContent = s; setTimeout(() => b.classList.remove('fresh'), 420); };
    b.say = () => { if (!b.busy) tell(key); }; b.setAttribute('aria-live', 'polite'); return b;
  }
  let fing;
  function finger(el, after = 0) {
    clearTimeout(fing); document.querySelectorAll('.finger').forEach((x) => x.remove()); if (!el) return;
    fing = setTimeout(() => { if (!el.isConnected) return; const r = el.getBoundingClientRect(), f = h('div', { class: 'finger' }, icon('hand')); f.style.transform = `translate(${r.left + r.width / 2 - 20}px,${r.top + r.height * .62}px)`; document.body.append(f); }, after);
  }
  const speaker = (label = '') => h('button', { class: 'speak', type: 'button', 'aria-label': ui('repeat') }, h('i'), h('i'), icon('sound'), label && h('small', {}, label));
  const turtle = () => h('button', { class: 'speak sm', type: 'button', 'aria-label': ui('slow') }, icon('snail'), h('small', {}, ui('slow')));
  const asker = (v) => (v === 'b' ? actor('owl') : actor('lumi_offer', { faces: ['open', 'closed'] }));

  /* ── Послушай и выбери: одна картинка, несколько или по порядку. Слово можно и прочитать. ── */
  function ask({ rounds, place, voice = 'a', prompt, ordered = false, read = false, n, start = 0, onIndex = () => {}, done, live }) {
    let i = start, turn, busy = true, R, v, cards = {}, order = 0, heard = false, seq = 0;
    const bar = todo(prompt), spk = speaker(ui('repeat')), slow = turtle(), said = h('div', { class: 'said' + (read ? ' big' : ''), lang: 'en' }), who = h('span', { style: { display: 'contents' } });
    const grid = h('div', { class: 'grid' }), dots = h('div', { class: 'dotsbar', 'aria-hidden': 'true' }, rounds.map(() => h('i')));
    view.className = 'play'; view.replaceChildren(bar, h('div', { class: 'playbar' }, who, read ? said : null, h('div', { class: 'voice' }, spk, slow), read ? null : said), grid, dots);
    const key = () => (R.k ? `en-${v}/${R.k}` : 'en/' + R.w), isOrder = () => ordered || R.order;
    async function speak(rate = 1) {
      bar.set('listen', 'listen'); grid.classList.add('wait'); grid.classList.remove('idle'); spk.classList.add('on'); finger(null);
      const r = await audio.play(key(), { rate }); if (!live() || r === 'stopped') return r; spk.classList.remove('on'); spk.classList.toggle('oops', r === 'failed'); if (r === 'failed') { said.textContent = R.s; said.classList.add('on'); }
      heard = true; ready(); return r;
    }
    function ready() {
      grid.classList.remove('wait'); grid.classList.add('idle'); busy = false; const more = turn.left.length;
      if (turn.hint) bar.set('tap', 'glow'); else if (isOrder()) bar.set('tap', 'tap_order'); else if (R.t.length > 1) bar.set('tap', more === R.t.length ? 'tap_all' : 'tap_more', ': ' + more); else bar.set(read ? 'read' : 'tap', read ? 'read' : 'tap');
      glow(); if (i === 0 && !turn.hint) finger(grid.children[0], 6000);
    }
    function glow() { for (const p in cards) cards[p].classList.toggle('glow', turn.hint && (isOrder() ? turn.left[0] === p : turn.left.includes(p))); }
    async function tap(p) {
      const c = cards[p]; if (turn.done || c.classList.contains('hit') || c.classList.contains('gone')) return; if (busy && !heard && !read) return; finger(null); const my = ++seq, same = () => live() && my === seq;
      audio.stop(); spk.classList.remove('on'); const { t, hit } = C.choose(turn, p); turn = t;
      if (hit) {
        c.classList.remove('glow', 'gone'); c.classList.add('hit'); c.append(h('i', { class: 'tickmark' }, isOrder() ? ++order : '✓')); sparkle(c, 6);
        if (turn.done) { busy = true; return finish(); }
        audio.play('sfx/pling'); return ready();
      }
      busy = true; c.classList.add('no'); await wait(550); c.classList.remove('no'); if (!turn.left.includes(p)) c.classList.add('gone'); if (!same()) return;
      if (turn.tries === 1) { await en('_listen_again', v); if (!same()) return; } else if (turn.tries === 2) { bar.busy = true; await tell('look'); bar.busy = false; if (!same()) return; }
      heard = false; if (read && turn.tries === 1) return ready(); speak(turn.tries > 1 ? .85 : 1);
    }
    async function finish() {
      grid.classList.remove('idle'); said.textContent = R.s; said.classList.add('on'); bar.set('listen', 'listen'); const out = C.outcome(turn), a = who.firstChild; a.happy && a.happy();
      if (R.w) C.answer(S(), R.w, n, out === 'first'); C.addEvent(S(), { n, place, s: R.s, out, voice: v, read: !!S().settings.muted }); save();
      if (read) await audio.play(key()); else await (i % 2 && !R.last ? audio.play('sfx/pling') : en('_' + PRAISE[(i / 2 | 0) % PRAISE.length], v)); if (!live()) return; await wait(read ? 300 : 700); if (!live()) return;
      i++; onIndex(i); if (i >= rounds.length) { finger(null); return done(); } next();
    }
    function next(first = false) {
      R = rounds[i]; v = R.v || voice; order = 0; heard = false; busy = true; turn = C.newTurn(R.t, isOrder()); cards = {};
      const all = C.shuffle([...R.t, ...R.o]), a = asker(v), L = COLS[all.length], P = COLSP[all.length]; who.replaceChildren(a);
      grid.style.setProperty('--cols', (tall() ? P : L)[0]); grid.style.setProperty('--rows', (tall() ? P : L)[1]); grid.className = 'grid wait'; grid.dataset.n = all.length;
      grid.replaceChildren(...all.map((p, k) => (cards[p] = h('button', { class: 'card', type: 'button', 'aria-label': 'Картинка ' + (k + 1), 'data-p': p, onclick: () => tap(p) }, pic(p)))));
      said.classList.toggle('on', read); said.textContent = read ? R.s : ''; [...dots.children].forEach((d, k) => d.classList.toggle('on', k <= i));
      if (!first) go();
    }
    async function go() { if (read) { heard = true; return ready(); } await wait(250); if (live()) speak(); }
    spk.addEventListener('click', () => { if (!bar.busy) speak(); }); slow.addEventListener('click', () => { if (!bar.busy) speak(.72); });
    next(true); (async () => { bar.set('listen', 'listen'); bar.busy = true; await tell(prompt); bar.busy = false; if (live()) go(); })();
  }

  /* ── Приветствие и история ── */
  function tale({ frames, prompt, done, live }) {
    let i = 0; const bar = todo(prompt), cast = h('div', { class: 'cast' }), said = h('div', { class: 'said', lang: 'en' }), who = h('span', { style: { display: 'contents' } }), rep = speaker(), slow = turtle(), nx = h('button', { class: 'round go bigarrow', type: 'button', 'aria-label': 'Дальше' }, icon('next'));
    view.className = 'play'; view.replaceChildren(bar, h('span'), h('div', { class: 'tale' }, cast, h('div', { class: 'talebar' }, who, said, rep, slow, nx)));
    async function speak(rate = 1) {
      const F = frames[i], v = F.who === 'owl' ? 'b' : 'a'; bar.set('listen', 'listen'); nx.classList.remove('pulse'); finger(null); rep.classList.add('on'); who.firstChild.happy?.();
      const r = await audio.play(`en-${v}/${F.k}`, { rate }); if (!live() || r === 'stopped') return; rep.classList.remove('on'); who.firstChild.happy?.(false); bar.set('tap', 'arrow'); nx.classList.add('pulse'); if (i === 0) finger(nx, 2500);
    }
    function show() { const F = frames[i]; who.replaceChildren(F.who === 'owl' ? actor('owl') : actor('lumi_wave', { faces: ['open', 'happy'] })); if (F.who !== 'owl') who.firstChild.happy(false); said.textContent = F.s; cast.replaceChildren(...(F.cast.length ? F.cast : [F.who === 'owl' ? 'owl' : 'lumi_hello']).map((p) => h('div', { class: 'who' }, pic(p)))); }
    nx.addEventListener('click', () => { finger(null); if (bar.busy) { bar.busy = false; } i++; if (i >= frames.length) { audio.stop(); return done(); } show(); speak(); });
    rep.addEventListener('click', () => speak()); slow.addEventListener('click', () => speak(.72));
    show(); (async () => { bar.set('listen', 'listen'); bar.busy = true; await tell(prompt); if (!bar.busy) return; bar.busy = false; if (live() && i === 0) speak(); })();
  }

  /* ── Новые слова ── */
  function meet({ ids, n, done, live }) {
    const bar = todo('meet'), seen = new Set(), grid = h('div', { class: 'grid words' }), nx = h('button', { class: 'round go bigarrow', type: 'button', 'aria-label': 'Дальше', style: { visibility: 'hidden' } }, icon('next')); let first = null;
    const W = ids.map((id) => app.byId[id]);
    view.className = 'play'; view.replaceChildren(bar, h('div', { class: 'playbar' }, actor('lumi_offer', { faces: ['open', 'closed'] }), nx), grid);
    const point = () => { const c = [...grid.children].find((x) => !x.classList.contains('open')); if (c) finger(c, 3500); };
    grid.append(...W.map((w) => {
      const card = h('button', { class: 'card', type: 'button', 'aria-label': 'Новое слово', 'data-w': w.id }, pic(w.pic), h('span', { class: 'lab', lang: 'en' }, w.en)), tr = h('button', { class: 'tr', type: 'button', lang: lang() }, icon('sound'), h('span', {}, { ru: 'по-русски', uk: 'українською', de: 'auf Deutsch' }[lang()])), cell = h('div', { class: 'cellw' }, card, tr);
      card.addEventListener('click', async () => {
        if (bar.busy) { bar.busy = false; } finger(null); const again = seen.has(w.id); bar.set('listen', 'listen'); grid.querySelectorAll('.card.on').forEach((x) => x.classList.remove('on')); card.classList.add('on');
        let r = await audio.play('en/' + w.id); if (!live() || r === 'stopped') return card.classList.remove('on'); cell.classList.add('open'); card.classList.add('open'); await wait(350); if (!live() || !card.classList.contains('on')) return;
        r = await en(w.k); if (!live()) return; card.classList.remove('on'); if (r === 'stopped') return; if (!again) { seen.add(w.id); C.learn(S(), w.id, n); save(); }
        if (seen.size === ids.length) { nx.style.visibility = ''; nx.classList.add('pulse'); bar.set('tap', 'arrow'); if (!first) { first = 1; tell('next'); } finger(nx, 2500); } else { bar.set('tap', 'tap'); point(); }
      });
      tr.addEventListener('click', async () => { tr.lastChild.textContent = w[lang()]; await audio.play(lang() + '/' + w.id); });
      return cell;
    }));
    nx.addEventListener('click', () => { finger(null); audio.stop(); done(); });
    bar.busy = true; bar.set('listen', 'listen'); tell('meet').then(() => { if (!live() || !bar.busy) return; bar.busy = false; bar.set('tap', 'tap'); finger(grid.children[0], 800); });
  }

  /* ── Командуешь ты: дочка собирает просьбу, говорит вслух, Луми выполняет ── */
  function boss({ step, done, live }) {
    let round = 0; const bar = todo('boss'), said = h('div', { class: 'said', lang: 'en' }), spk = speaker(ui('repeat')), slow = turtle(), body = h('div', { class: 'boss' }), voice = h('div', { class: 'voice', style: { visibility: 'hidden' } }, spk, slow), dots = h('div', { class: 'dotsbar' }, [0, 1, 2, 3].map(() => h('i')));
    let cur = null, saying = false; const used = new Set();
    view.className = 'play'; view.replaceChildren(bar, h('div', { class: 'playbar' }, said, voice), body, dots);
    async function speak(rate = 1) { bar.set('listen', 'listen'); spk.classList.add('on'); const r = await en2(cur.k, rate); if (!live() || r === 'stopped') return r; spk.classList.remove('on'); if (saying) bar.set('say', 'say'); return r; }
    const en2 = (k, rate) => audio.play('en-a/' + k, { rate });
    spk.addEventListener('click', () => cur && speak()); slow.addEventListener('click', () => cur && speak(.72));
    function pickScreen(speakIt) {
      const sel = step.slots.map(() => null); saying = false; cur = null; said.classList.remove('on'); voice.style.visibility = 'hidden'; bar.say = () => tell('boss'); [...dots.children].forEach((d, k) => d.classList.toggle('on', k <= round));
      const rows = step.slots.map((slot, r) => h('div', { class: 'slotrow' }, slot.map((x, j) => h('button', { class: 'card tile', type: 'button', lang: 'en', 'data-s': r + '-' + j, onclick: (e) => { finger(null); sel[r] = j; [...e.currentTarget.parentNode.children].forEach((b, k) => b.classList.toggle('sel', k === j)); audio.play('sfx/pling'); if (!sel.includes(null)) setTimeout(() => live() && !cur && say(sel.join('-')), 450); else finger(rows[sel.indexOf(null)].children[0], 2500); } }, pic(x.p), h('b', {}, x.w)))));
      body.style.setProperty('--rows', rows.length); body.replaceChildren(...rows); bar.set('tap', 'choose'); if (speakIt) { bar.busy = true; tell('boss').then(() => { bar.busy = false; }); } finger(rows[0].children[0], speakIt ? 3500 : 5000);
    }
    async function say(k) {
      cur = step.out[k]; used.add(k); finger(null); said.textContent = cur.s; said.classList.add('on'); voice.style.visibility = ''; bar.say = () => tell('say');
      const lumi = actor('lumi_offer', { faces: ['open', 'closed'] }), b = h('button', { class: 'lumibtn', type: 'button', 'aria-label': 'Луми слушает' }, lumi); body.replaceChildren(h('div', { class: 'bossres' }, b)); let ok = false;
      b.addEventListener('click', async () => {
        if (!ok) return; ok = false; saying = false; finger(null); audio.stop(); b.classList.remove('glowy'); const c = h('div', { class: 'card hit' }, pic(cur.p)); body.firstChild.append(c); sparkle(c, 18); lumi.classList.add('is-happy'); bar.set('listen', 'listen'); await audio.play('sfx/chime'); if (!live()) return; await en(['_great', '_super', '_thank_you', '_well_done'][round % 4]); if (!live()) return; await wait(700); if (!live()) return;
        round++; if (round >= 4) return done(); pickScreen(false);
      });
      await wait(200); if (!live()) return; await speak(); if (!live()) return; if (round === 0) await tell('say'); if (!live()) return; saying = true; ok = true; b.classList.add('glowy'); bar.set('say', 'say'); finger(b, 3500);
    }
    pickScreen(true);
  }

  /* ── Правда или нет ── */
  function truth({ rounds, n, done, live }) {
    let i = 0, R, heard = false, tries = 0, busy = false; const bar = todo('truth'), spk = speaker(ui('repeat')), slow = turtle(), said = h('div', { class: 'said', lang: 'en' }), owl = actor('owl'), shown = h('div', { class: 'card shown' }), dots = h('div', { class: 'dotsbar' }, rounds.map(() => h('i')));
    const yes = h('button', { class: 'yn y', type: 'button', lang: 'en', onclick: () => tap(true) }, h('img', { src: 'assets/img/w/lumi_yes.webp', alt: '' }), 'Yes'), no = h('button', { class: 'yn n', type: 'button', lang: 'en', onclick: () => tap(false) }, h('img', { src: 'assets/img/w/lumi_no.webp', alt: '' }), 'No');
    view.className = 'play'; view.replaceChildren(bar, h('div', { class: 'playbar' }, owl, h('div', { class: 'voice' }, spk, slow), said), h('div', { class: 'yesno' }, shown, h('div', { class: 'btns' }, yes, no)), dots);
    async function speak(rate = 1) { bar.set('listen', 'listen'); finger(null); spk.classList.add('on'); const r = await audio.play('en-b/' + R.k, { rate }); if (!live() || r === 'stopped') return; spk.classList.remove('on'); heard = true; busy = false; bar.set('tap', 'yesno'); if (i === 0) finger(yes, 5000); }
    function next() { R = rounds[i]; heard = false; tries = 0; said.classList.remove('on'); for (const b of [yes, no]) b.classList.remove('no', 'glow'); shown.className = 'card shown'; shown.replaceChildren(pic(R.p)); [...dots.children].forEach((d, k) => d.classList.toggle('on', k <= i)); }
    async function tap(a) {
      if (busy || !heard) return; busy = true; finger(null); audio.stop(); const b = a ? yes : no;
      if (a !== R.a) { tries++; b.classList.add('no'); await wait(400); if (!live()) return; (a ? no : yes).classList.toggle('glow', tries > 0); await en('_listen_again', 'b'); if (live()) speak(.85); return; }
      said.textContent = R.s; said.classList.toggle('on', R.a); shown.classList.add(R.a ? 'hit' : 'gone'); owl.happy(); sparkle(b, 8); C.addEvent(S(), { n, place: 'truth', s: R.s, out: tries ? 'second' : 'first', voice: 'b', read: !!S().settings.muted }); save();
      await en('_' + PRAISE[i % 3], 'b'); if (!live()) return; owl.happy(false); await wait(500); if (!live()) return; i++; busy = false; if (i >= rounds.length) return done(); next(); speak();
    }
    spk.addEventListener('click', () => !bar.busy && speak()); slow.addEventListener('click', () => !bar.busy && speak(.72));
    next(); bar.set('listen', 'listen'); bar.busy = true; tell('truth').then(() => { bar.busy = false; if (live()) speak(); });
  }

  /* ── Сыщик слов: одно слово на четырёх языках ── */
  function detect({ ids, done, live }) {
    let i = 0; const bar = todo('detect'), big = h('div', { class: 'card bigpic' }), cards = h('div', { class: 'cards' }), cmp = h('div', { class: 'cmp', 'aria-live': 'polite' }), nx = h('button', { class: 'round go bigarrow', type: 'button', 'aria-label': 'Дальше' }, icon('next'));
    const ORDER = ['en', 'de', 'ru', 'uk'], NAME = { en: 'English', de: 'Deutsch', ru: 'Русский', uk: 'Українська' };
    view.className = 'play'; view.replaceChildren(bar, h('span'), h('div', { class: 'detect' }, big, h('div', { class: 'rhs' }, cards, cmp, nx)));
    function draw() {
      const w = app.byId[ids[i]], open = new Set(); big.replaceChildren(pic(w.pic)); cmp.replaceChildren(); nx.style.visibility = 'hidden'; nx.classList.remove('pulse');
      const B = {}; const point = () => { const l = ORDER.find((x) => !open.has(x)); for (const x of ORDER) B[x].classList.toggle('ask', x === l); };
      cards.replaceChildren(...ORDER.map((l) => { const word = h('b', { lang: l }, '• • •'); return (B[l] = h('button', { class: 'lang' + (l === 'en' ? ' en' : ''), type: 'button', 'data-l': l, onclick: async () => {
        bar.busy = false; finger(null); bar.set('listen', 'listen'); B[l].classList.add('on'); word.textContent = w[l]; const r = await audio.play(l + '/' + w.id); if (!live()) return; B[l].classList.remove('on'); if (r === 'stopped') return; open.add(l); B[l].classList.add('open'); point();
        if (open.size === 4) { const c = w.cmp; if (c) cmp.replaceChildren(h('p', {}, ui(c.kind === 'meaning' ? 'parts' : 'alike')), h('div', {}, h('span', { lang: 'en' }, w.en), c.w.map((x) => h('span', {}, x)))); nx.style.visibility = ''; nx.classList.add('pulse'); bar.set('tap', 'arrow'); finger(nx, 3000); } else bar.set('tap', 'lang');
      } }, icon('sound'), h('span', {}, NAME[l]), word)); })); point();
    }
    nx.addEventListener('click', () => { finger(null); audio.stop(); i++; if (i >= ids.length) return done(); draw(); bar.set('tap', 'lang'); });
    draw(); bar.set('listen', 'listen'); bar.busy = true; tell('detect').then(() => { if (!live() || !bar.busy) return; bar.busy = false; bar.set('tap', 'lang'); });
  }

  /* ── Финал ── */
  function finish({ L, done, extra, live }) {
    const bar = todo('finish'), lan = h('button', { class: 'biglan ready', type: 'button', 'aria-label': 'Зажечь фонарик' }, img('lantern_off', '', 'off'), img('lantern_on', '', 'on')), row = h('div', { class: 'wordrow' }, L.words.map((id) => h('span', { lang: 'en' }, app.byId[id].en))), btns = h('div', { class: 'finbtns' }); let lit = false;
    view.className = 'play fin'; view.replaceChildren(bar, lan, row, btns); bar.set('tap', 'lantern'); tell('finish'); finger(lan, 1800);
    lan.addEventListener('click', async () => { if (lit) return; lit = true; finger(null); lan.classList.remove('ready'); lan.classList.add('lit'); done(); sparkle(lan, 26); bar.style.visibility = 'hidden'; btns.replaceChildren(...extra()); await audio.play('sfx/chime'); for (const s of row.children) { if (!live()) return; s.classList.add('lit'); await wait(110); } if (live()) await en('_goodbye'); });
  }
  return { ask, tale, meet, boss, truth, detect, finish, finger, ui, tell, en, todo };
}
