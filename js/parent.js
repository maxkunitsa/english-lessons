import { h, $, icon, roundBtn, toast } from './ui.js';
import * as C from './core.js';

const T = {
  understanding: ['Понимание просьбы', { none: 'Не наблюдал', after_show: 'После показа', after_repeat: 'После повтора, без жеста', first_time: 'С первого раза' }],
  speech: ['Английская речь', { none: 'Не наблюдал', gesture_or_other: 'Жест или другой язык', repeated: 'Повторила за мной', own_word: 'Сама выбрала английское слово', own_request: 'Сама построила просьбу' }],
  desire: ['Желание продолжать', { none: 'Не наблюдал', stopped: 'Остановилась', finished: 'Закончила без возражений', asked_more: 'Сама попросила ещё' }],
};
const dt = (s) => new Date(s).toLocaleString('ru', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });

export function observationForm(app, n, done) {
  const v = { understanding: 'none', speech: 'none', desire: 'none' };
  const note = h('textarea', { rows: 3, maxlength: 2000, placeholder: 'Ситуация, что именно произнесли, была ли подсказка' }), tired = h('input', { type: 'checkbox' });
  return h('form', { class: 'obs', onsubmit: (e) => { e.preventDefault(); app.store.state.observations.push({ id: C.uid(), at: new Date().toISOString(), lessonId: String(n), ...v, tired: tired.checked, note: note.value.trim() }); app.store.save(); done(); } },
    Object.entries(T).map(([k, [title, opts]]) => h('fieldset', {}, h('legend', {}, title), h('div', { class: 'opts' }, Object.entries(opts).map(([id, t]) => h('label', { class: 'opt' }, h('input', { type: 'radio', name: k, value: id, checked: id === 'none', onchange: () => { v[k] = id; } }), h('span', {}, t)))))),
    h('label', { class: 'line' }, tired, 'Закончили раньше из-за усталости'), h('label', { class: 'stack' }, 'Заметка', note),
    h('button', { class: 'patch', type: 'submit' }, icon('check'), 'Записать'));
}

export function openParent(app, first = 'plan') {
  const { store, audio } = app; audio.stop();
  const root = $('#sheet'), body = h('div', { class: 'scroll' });
  const close = () => { audio.stop(); root.replaceChildren(); document.body.classList.remove('sheeted'); app.goHome(); };
  const TABS = { plan: ['Занятие', plan], marks: ['Отметки', marks], log: ['Ответы', log], weeks: ['Программа', weeks], words: ['Словарь', words], sound: ['Звук', sound], copy: ['Копия', copy] };
  const nav = h('nav', { class: 'tabs' }, Object.entries(TABS).map(([k, [t]]) => h('button', { type: 'button', 'data-k': k, onclick: () => tab(k) }, t)));
  function tab(k) { audio.stop(); nav.querySelectorAll('button').forEach((b) => b.classList.toggle('on', b.dataset.k === k)); body.replaceChildren(...[TABS[k][1]()].flat(9).filter(Boolean)); body.scrollTop = 0; }
  root.replaceChildren(h('div', { class: 'veil' }), h('section', { class: 'paper full', role: 'dialog', 'aria-modal': 'true', 'aria-label': 'Экран папы' }, h('header', {}, h('h2', {}, 'Экран папы'), roundBtn('close', 'Закрыть', close, 'ghost')), nav, body));
  document.body.classList.add('sheeted');

  const st = () => store.state, D = app.data;
  const table = (rows) => h('div', { class: 'tablebox' }, h('table', {}, h('thead', {}, h('tr', {}, ['English', 'Українська', 'Русский', 'Deutsch (CH)'].map((t) => h('th', {}, t)))), h('tbody', {}, rows.map((r) => h('tr', {}, h('td', { lang: 'en' }, h('b', {}, r.en)), h('td', { lang: 'uk' }, r.uk), h('td', {}, r.ru), h('td', { lang: 'de-CH' }, r.de))))));
  function plan() {
    const n = C.nextLesson(st()), s = st().settings, L = D.lessons[n - 1];
    const pick = h('div', { class: 'jump' }, [['ru', 'Русский'], ['uk', 'Українська'], ['de', 'Deutsch']].map(([k, t]) => h('button', { class: 'chip' + (s.lang === k ? ' on' : ''), type: 'button', onclick: () => { s.lang = k; store.save(); audio.load([k + '/p_map', k + '/p_next', 'en-a/_hello', 'sfx/chime', 'sfx/pling']); tab('plan'); } }, t)));
    const all = h('input', { type: 'checkbox', checked: s.openAll, onchange: () => { s.openAll = all.checked; store.save(); } });
    return [h('p', { class: 'lead' }, `Дальше: занятие ${n}, «${L.title}» (${L.theme.toLowerCase()}). Занятие идёт на экране, примерно 20–25 минут. Прервать можно в любой момент, место сохранится.`),
      h('h3', {}, 'Язык подсказок'), h('p', {}, 'На этом языке Луми объясняет, что сейчас делать. Сами задания всегда на английском.'), pick,
      h('label', { class: 'line' }, all, 'Открыть все занятия и миссии на карте'),
      h('h3', {}, 'Как устроено'), h('ul', { class: 'ticks' }, ['Цветная полоса сверху говорит, что делать: слушать, нажать, сказать или прочитать. Касание полосы повторяет подсказку голосом.', 'Кнопка с улиткой повторяет фразу медленнее.', 'После двух промахов верная картинка светится. Ничего не отнимается.', 'Где написано «Скажи вслух», приложение ничего не проверяет. Подойдёт любая попытка, можно и промолчать.', 'Миссию дочка проходит сама в другой день: голос Совы, новые слова вперемешку со старыми.', 'Пропустили неделю? Просто продолжайте с того же фонарика.'].map((t) => h('li', {}, t)))];
  }
  function marks() {
    const list = h('div', { class: 'list' }); const draw = () => list.replaceChildren(...store.state.observations.slice().reverse().map((o) => h('article', {}, h('time', {}, dt(o.at) + ' · занятие ' + o.lessonId), h('p', {}, Object.keys(T).map((k) => h('span', { class: 'tag' }, T[k][0] + ': ' + T[k][1][o[k]].toLowerCase()))), o.tired && h('p', { class: 'quiet' }, 'Закончили раньше из-за усталости'), o.note && h('p', {}, o.note), h('button', { class: 'linkish', onclick: () => { store.state.observations = store.state.observations.filter((x) => x !== o); store.save(); draw(); } }, 'Удалить'))));
    draw(); const slot = h('div'); const form = () => slot.replaceChildren(observationForm(app, C.nextLesson(st()), () => { form(); draw(); toast('Записано'); })); form();
    return [h('p', { class: 'lead' }, 'Выберите одну показательную ситуацию. Если возможности не было, оставьте «Не наблюдал». На награды отметки не влияют.'), slot, h('h3', {}, 'Записано'), list];
  }
  function log() {
    const days = {}; for (const e of st().events) { const k = e.at.slice(0, 10) + '|' + e.n + '|' + (e.place === 'mission' ? 'm' : 'l'); (days[k] ??= []).push(e); } const R = Object.entries(days).reverse().slice(0, 40);
    const weak = D.words.filter((w) => { const x = st().words[w.id]; return x && x.seen > 1 && x.s === 0; });
    return [h('p', { class: 'lead' }, 'Здесь видно только понимание на слух и чтение. Речь приложение не оценивает: её отмечаете вы.'), weak.length ? h('p', {}, h('b', {}, 'Пока трудно, вернутся первыми: '), weak.map((w) => h('span', { class: 'tag', lang: 'en' }, w.en))) : null,
      R.length ? h('div', { class: 'list' }, R.map(([k, ev]) => { const [, n, p] = k.split('|'), ok = ev.filter((e) => e.out === 'first').length, miss = ev.filter((e) => e.out !== 'first'); return h('article', {}, h('time', {}, dt(ev[0].at)), h('p', {}, h('b', {}, `${p === 'm' ? 'Миссия' : 'Занятие'} ${n}: `), `${ok} из ${ev.length} с первого раза`, ev.some((e) => e.read) ? ', реплики читал папа' : ''), miss.length ? h('p', {}, 'Со второй попытки или после показа: ', miss.map((e) => h('span', { class: 'tag o-' + (e.out === 'second' ? 'after_repeat' : 'shown'), lang: 'en' }, e.s))) : null); })) : h('p', { class: 'quiet' }, 'Пока нет ни одного хода.')];
  }
  function weeks() {
    return [h('p', { class: 'lead' }, '24 занятия, по два в неделю: 18 тематических, по 10 новых слов, и 6 приключений без новых слов.'), h('p', {}, 'В начале занятия возвращаются 12 старых слов, в приключении 16, в миссии ещё 6 или 11. Первыми идут слова, которые повторялись реже всего, и до двух трудных. Если проходить и миссии, каждое слово из первых 19 занятий вернётся минимум дважды.'),
      D.worlds.map((w) => [h('h3', {}, w.title), h('div', { class: 'plan' }, D.lessons.filter((l) => l.n >= w.a && l.n <= w.z).map((l) => { const ws = D.words.filter((x) => x.l === l.n); return h('details', {}, h('summary', {}, h('b', {}, l.n), ' ', l.title, h('em', {}, st().lessons[l.n]?.finished ? 'пройдено' : '')), h('p', {}, l.theme, ws.length ? ': ' : '', ws.map((x) => h('span', { class: 'tag', lang: 'en' }, x.en)))); }))])];
  }
  function words() {
    const out = h('div', { class: 'list words' }), q = h('input', { type: 'search', placeholder: 'Найти слово на любом языке', 'aria-label': 'Поиск по словарю', oninput: draw }), n = h('p', { class: 'quiet' });
    const sel = h('select', { 'aria-label': 'Тема', onchange: draw }, h('option', { value: '' }, 'Все темы'), D.lessons.filter((l) => !l.adv).map((l) => h('option', { value: l.n }, `${l.n}. ${l.theme}`)));
    function draw() { const s = q.value.trim().toLowerCase(), list = D.words.filter((w) => (!sel.value || w.l === +sel.value) && (!s || [w.en, w.uk, w.ru, w.de].some((x) => x.toLowerCase().includes(s)))); n.textContent = `${list.length} из ${D.words.length}`; out.replaceChildren(table(list)); }
    draw(); return [h('p', { class: 'lead' }, '180 слов на четырёх языках, немецкий в швейцарской орфографии. 57 слов добавлены к проверенному словарю, их переводы носитель ещё не смотрел.'), h('div', { class: 'filters' }, q, sel), n, out];
  }
  function sound() {
    const box = h('div'), sel = h('select', { 'aria-label': 'Занятие', onchange: draw }, D.lessons.filter((l) => !l.adv && l.n <= app.ready).map((l) => h('option', { value: l.n, selected: l.n === C.nextLesson(st()) }, `${l.n}. ${l.theme}`)));
    async function draw() {
      const ws = D.words.filter((w) => w.l === +sel.value), rows = [['en', 'English, слово', (w) => 'en/' + w.id, (w) => w.en], ['en', 'English, Луми', (w) => 'en-a/' + w.k, (w) => w.q], ['en', 'English, Сова', (w) => 'en-b/' + w.k, (w) => w.q], ['uk', 'Українська', (w) => 'uk/' + w.id, (w) => w.uk], ['ru', 'Русский', (w) => 'ru/' + w.id, (w) => w.ru], ['de', 'Deutsch', (w) => 'de/' + w.id, (w) => w.de]];
      box.replaceChildren(h('p', { class: 'quiet' }, 'Загружаю…')); await audio.load([st().settings.lang + '/p_map', 'en-a/_hello', 'sfx/chime', 'sfx/pling', ...rows.flatMap((r) => ws.map(r[2]))]); if (!box.isConnected) return;
      box.replaceChildren(audio.missing.size ? h('p', { class: 'warn' }, 'Не загрузились: ' + [...audio.missing].join(', ')) : '', ...rows.map(([l, t, k, x]) => h('div', {}, h('h3', {}, t), h('div', { class: 'jump' }, ws.map((w) => { const b = h('button', { class: 'chip', type: 'button', lang: l, disabled: !audio.has(k(w)), onclick: async () => { b.classList.add('on'); await audio.play(k(w), { force: true }); b.classList.remove('on'); } }, icon('sound'), x(w)); return b; })))));
    }
    setTimeout(draw); return [h('p', { class: 'lead' }, 'Голоса синтезированы и проверены программой распознавания речи, но не носителем языка. Если слово звучит странно, запишите его: заменить можно одним mp3 с тем же именем.'), h('div', { class: 'filters' }, sel), box];
  }
  function copy() {
    const area = h('div'); const st = h('p', { class: store.ok ? 'good' : 'warn' }, store.ok ? 'Прогресс сохраняется на этом планшете.' : 'Прогресс не записывается: ' + store.error + '. Сохраните файл сейчас, он берётся из памяти.');
    const file = h('input', { type: 'file', accept: 'application/json,.json', id: 'imp', class: 'vh', onchange: async () => { const f = file.files[0]; file.value = ''; if (f) check(f); } });
    async function check(f) {
      let d; try { if (f.size > 2e6) throw 0; d = JSON.parse(await f.text()); } catch { return area.replaceChildren(h('p', { class: 'warn' }, 'Файл повреждён или это не JSON. Прогресс не изменён.')); }
      const v = C.validateBackup(d, D.words.map((w) => w.id));
      if (!v.ok) return area.replaceChildren(h('p', { class: 'warn' }, 'Файл не подходит. Прогресс не изменён.'), h('ul', {}, v.errors.map((e) => h('li', {}, e))));
      const sum = (s) => `наград ${s.awards.length}, ходов ${s.events.length}, отметок ${s.observations.length}`;
      area.replaceChildren(h('div', { class: 'confirm' }, h('p', {}, h('b', {}, 'Сейчас: '), sum(store.state)), h('p', {}, h('b', {}, 'Из файла от ' + dt(d.exportedAt) + ': '), sum(v.state)), h('p', {}, 'Текущий прогресс будет заменён целиком.'), h('div', { class: 'jump' }, h('button', { class: 'chip', onclick: save }, 'Сначала сохранить текущий'), h('button', { class: 'patch', onclick: async () => { store.state = v.state; await store.save(); area.replaceChildren(h('p', { class: 'good' }, 'Прогресс восстановлен.')); } }, 'Заменить'))));
    }
    async function save() {
      const s = store.state; s.settings.lastBackup = new Date().toISOString(); store.save();
      const name = 'lumi-' + new Date().toISOString().slice(0, 10) + '.json', blob = new Blob([JSON.stringify(C.makeBackup(s), null, 1)], { type: 'application/json' });
      const a = h('a', { href: URL.createObjectURL(blob), download: name }); document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 60000); last.textContent = 'Последняя копия: ' + dt(s.settings.lastBackup);
    }
    const last = h('p', { class: 'quiet' }, store.state.settings.lastBackup ? 'Последняя копия: ' + dt(store.state.settings.lastBackup) : 'Копий ещё не было.');
    const wipe = h('button', { class: 'linkish', onclick: () => area.replaceChildren(h('div', { class: 'confirm' }, h('p', {}, 'Стереть награды, ходы и отметки на этом планшете? Удобно после вашей собственной пробы.'), h('div', { class: 'jump' }, h('button', { class: 'chip', onclick: save }, 'Сначала сохранить'), h('button', { class: 'patch', onclick: async () => { store.state = C.freshState(); await store.save(); area.replaceChildren(h('p', { class: 'good' }, 'Готово, всё с начала.')); } }, 'Стереть')))) }, 'Начать с чистого листа');
    return [st, h('p', { class: 'lead' }, 'Safari может удалить данные сайта, если его долго не открывать. Раз в неделю сохраняйте файл в «Файлы».'), h('div', { class: 'jump' }, h('button', { class: 'patch', onclick: save }, 'Сохранить в файл'), h('label', { class: 'patch paperish', for: 'imp' }, 'Восстановить из файла'), file), last, area, h('hr'), wipe, h('p', { class: 'quiet' }, 'В файле нет имени и голоса, только ответы, награды и ваши заметки. Не кладите его в репозиторий: он публичный.')];
  }
  tab(first);
}
