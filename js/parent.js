import { h, $, icon, roundBtn, toast } from './ui.js';
import * as C from './core.js';

const T = {
  understanding: ['Понимание просьбы', { none: 'Не наблюдал', after_show: 'После показа', after_repeat: 'После повтора, без жеста', first_time: 'С первого раза' }],
  speech: ['Английская речь', { none: 'Не наблюдал', gesture_or_other: 'Жест или другой язык', repeated: 'Повторила за мной', own_word: 'Сама выбрала английское слово', own_request: 'Сама построила просьбу' }],
  desire: ['Желание продолжать', { none: 'Не наблюдал', stopped: 'Остановилась', finished: 'Закончила без возражений', asked_more: 'Сама попросила ещё' }],
};
const OUT = { first: 'сразу', after_replay: 'после повтора звука', after_repeat: 'со второй попытки', shown: 'после показа', skipped: 'пропущен' };
const dt = (s) => new Date(s).toLocaleString('ru', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });

export function observationForm(app, done) {
  const v = { understanding: 'none', speech: 'none', desire: 'none' };
  const note = h('textarea', { rows: 3, maxlength: 2000, placeholder: 'Ситуация, что именно произнесли, была ли подсказка' }), tired = h('input', { type: 'checkbox' });
  return h('form', { class: 'obs', onsubmit: (e) => { e.preventDefault(); app.store.state.observations.push({ id: C.uid(), at: new Date().toISOString(), lessonId: app.lesson.lessonId, ...v, tired: tired.checked, note: note.value.trim() }); app.store.save(); done(); } },
    Object.entries(T).map(([k, [title, opts]]) => h('fieldset', {}, h('legend', {}, title), h('div', { class: 'opts' }, Object.entries(opts).map(([id, t]) => h('label', { class: 'opt' }, h('input', { type: 'radio', name: k, value: id, checked: id === 'none', onchange: () => { v[k] = id; } }), h('span', {}, t)))))),
    h('label', { class: 'line' }, tired, 'Закончили раньше из-за усталости'), h('label', { class: 'stack' }, 'Заметка', note),
    h('button', { class: 'patch', type: 'submit' }, icon('check'), 'Записать'));
}

export function openParent(first = 'plan') {
  const app = window.__lumi || {}; const { store, audio } = app; audio.stop();
  const root = $('#sheet'), body = h('div', { class: 'scroll' });
  const close = () => { audio.stop(); root.replaceChildren(); document.body.classList.remove('sheeted'); app.goHome(); };
  const TABS = { plan: ['Занятие', plan], marks: ['Отметки', marks], log: ['Ответы', log], weeks: ['12 недель', weeks], words: ['Словарь', words], sound: ['Звук', sound], copy: ['Копия', copy] };
  const nav = h('nav', { class: 'tabs' }, Object.entries(TABS).map(([k, [t]]) => h('button', { type: 'button', 'data-k': k, onclick: () => tab(k) }, t)));
  function tab(k) { audio.stop(); nav.querySelectorAll('button').forEach((b) => b.classList.toggle('on', b.dataset.k === k)); body.replaceChildren(...[TABS[k][1]()].flat(9).filter(Boolean)); body.scrollTop = 0; }
  root.replaceChildren(h('div', { class: 'veil' }), h('section', { class: 'paper full', role: 'dialog', 'aria-modal': 'true', 'aria-label': 'Экран папы' }, h('header', {}, h('h2', {}, 'Экран папы'), roundBtn('close', 'Закрыть', close, 'ghost')), nav, body));
  document.body.classList.add('sheeted'); tab(first);

  function plan() {
    const g = app.lesson.guide;
    return [h('p', { class: 'lead' }, 'Занятие 1А, около 32 минут. Три цели: cat, unicorn и просьба The …, please.'),
      h('h3', {}, 'Подготовить'), h('ul', { class: 'ticks' }, g.props.map((p) => h('li', {}, p))),
      h('div', { class: 'plan' }, app.lesson.blocks.map((b) => { const x = g.blocks[b]; return h('details', {}, h('summary', {}, h('b', {}, x.min), ' ', x.title), h('p', {}, x.say.map((s) => h('span', { class: 'say', lang: 'en' }, s))), h('ul', {}, x.do.map((d) => h('li', {}, d))), h('p', { class: 'tip' }, x.tip)); })),
      h('h3', {}, 'Если осталось мало сил'), h('p', {}, 'После первого билета переходите к смене ролей и короткому финалу. Этого достаточно.'),
      h('h3', {}, 'Занятие 1Б, если на неделе есть второй раз'), h('p', {}, 'Проводится целиком с игрушками: просьба с новой картинкой, смена ролей, «Что пропало?», танец или пианино. Если пропустили, ничего догонять не нужно: следующая встреча начинается с пары знакомых ходов.')];
  }
  function marks() {
    const list = h('div', { class: 'list' }); const draw = () => list.replaceChildren(...store.state.observations.slice().reverse().map((o) => h('article', {}, h('time', {}, dt(o.at)), h('p', {}, Object.keys(T).map((k) => h('span', { class: 'tag' }, T[k][0] + ': ' + T[k][1][o[k]].toLowerCase()))), o.tired && h('p', { class: 'quiet' }, 'Закончили раньше из-за усталости'), o.note && h('p', {}, o.note), h('button', { class: 'linkish', onclick: () => { store.state.observations = store.state.observations.filter((x) => x !== o); store.save(); draw(); } }, 'Удалить'))));
    draw(); const slot = h('div'); const form = () => slot.replaceChildren(observationForm(app, () => { form(); draw(); toast('Записано'); })); form();
    return [h('p', { class: 'lead' }, 'Выберите одну показательную ситуацию. Если возможности не было, оставьте «Не наблюдал». На награды отметки не влияют.'), slot, h('h3', {}, 'Записано'), list];
  }
  function log() {
    const runs = {}; for (const e of store.state.events) (runs[e.runId] ??= []).push(e); const R = Object.values(runs).reverse();
    return [h('p', { class: 'lead' }, 'Здесь видно только понимание на слух. Из двух картинок легко угадать, поэтому смотрите на разные дни, голоса и рисунки. Речь приложение не оценивает: её отмечаете вы.'),
      R.length ? h('div', { class: 'list' }, R.map((ev) => h('article', {}, h('time', {}, dt(ev[0].at)), h('p', {}, h('b', {}, ev[0].place === 'mission' ? 'Миссия «Сама»' : 'Первый билет'), ` · ${ev[0].voice === 'b' ? 'голос Совы' : 'голос Луми'}, рисунки ${ev[0].art === 'b' ? 'новые' : 'знакомые'}`), h('p', {}, ev.map((e) => h('span', { class: 'tag o-' + e.outcome }, `${e.target}: ${OUT[e.outcome]}${e.mode === 'adult_voice' ? ', читал папа' : ''}`)))))) : h('p', { class: 'quiet' }, 'Пока нет ни одного хода.')];
  }
  function weeks() {
    return [h('p', { class: 'lead' }, 'Сейчас готова первая неделя. Дальше пока план: следующие занятия собираем после двух недель проб.'),
      h('p', {}, '33 цели возвращаются по расписанию, которое помещается в разминку: цели прошлой встречи и той, что была три встречи назад. Это не больше шести, плюс два места для того, что пока трудно.'),
      h('div', { class: 'plan' }, app.plan.weeks.map((w) => { const r = C.reviewFor(w.week, app.plan.weeks), back = [...r.first, ...r.second]; return h('details', { open: w.week === 1 }, h('summary', {}, h('b', {}, w.week), ' ', w.world, h('em', { lang: 'en' }, w.goals.join(' · ') || 'без новых слов')), h('p', {}, h('b', {}, 'А, понять: '), w.a), h('p', {}, h('b', {}, 'Б, сказать самой: '), w.b), h('p', {}, h('b', {}, 'Миссия: '), w.mission), h('p', { class: 'back' }, h('b', {}, 'Вернуть в разминке: '), back.length ? back.map((x) => h('span', { class: 'tag', lang: 'en' }, x.goal)) : 'пока нечего', back.length ? ' и до двух трудных' : '')); })),
      h('h3', {}, 'Фразы для игры'), table(app.plan.phrases)];
  }
  const table = (rows) => h('div', { class: 'tablebox' }, h('table', {}, h('thead', {}, h('tr', {}, ['English', 'Українська', 'Русский', 'Deutsch (CH)'].map((t) => h('th', {}, t)))), h('tbody', {}, rows.map((r) => h('tr', {}, h('td', { lang: 'en' }, h('b', {}, r.en)), h('td', { lang: 'uk' }, r.uk), h('td', {}, r.ru), h('td', { lang: 'de-CH' }, r.de))))));
  function words() {
    const out = h('div', { class: 'list words' }), q = h('input', { type: 'search', placeholder: 'Найти слово на любом языке', 'aria-label': 'Поиск по словарю', oninput: draw });
    const sel = h('select', { 'aria-label': 'Тема', onchange: draw }, h('option', { value: '' }, 'Все темы'), app.lexicon.lessons.map((l) => h('option', { value: l.n }, l.title))); const n = h('p', { class: 'quiet' });
    function draw() {
      const s = q.value.trim().toLowerCase(); const list = app.lexicon.lessons.filter((l) => !sel.value || l.n === +sel.value).flatMap((l) => l.words).filter((w) => !s || [w.en, w.uk, w.ru, w.de].some((x) => x.toLowerCase().includes(s))); n.textContent = `${list.length} из 123`;
      out.replaceChildren(...list.map((w) => { const [kind, ...p] = w.cmp.split(' · '); const pair = !['Убрать', 'Без пары'].includes(kind) && p.join(' · '); return h('details', {}, h('summary', {}, h('b', { lang: 'en' }, w.en), h('span', { lang: 'uk' }, w.uk), h('span', {}, w.ru), h('span', { lang: 'de-CH' }, w.de)), h('p', { lang: 'en', class: 'say' }, w.ex), pair && h('p', {}, h('b', {}, kind + ': '), pair), h('p', { class: 'tip' }, w.note)); }));
    }
    draw(); return [h('p', { class: 'lead' }, '123 карточки с поправками, немецкий в швейцарской орфографии. Это запас: озвучена и сыграна пока только первая неделя.'), h('div', { class: 'filters' }, q, sel), n, out];
  }
  function sound() {
    const I = app.items, V = [['en-US', 'English, Луми', I.voices.a.lines], ['en-US-b', 'English, Сова', I.voices.b.lines], ...I.locales.slice(1).map((l) => [l, { 'uk-UA': 'Українська', 'ru-RU': 'Русский', 'de-CH': 'Deutsch' }[l], [...Object.keys(I.items), 'tap']])];
    return [h('p', { class: 'lead' }, 'Прослушайте всё до первой игры. Голоса синтезированы, носитель языка их ещё не проверял.'), audio.missing.size ? h('p', { class: 'warn' }, 'Не загрузились: ' + [...audio.missing].join(', ')) : h('p', { class: 'good' }, 'Все записи загружены.'), app.missingImages.length ? h('p', { class: 'warn' }, 'Нет картинок: ' + app.missingImages.join(', ')) : null,
      V.map(([f, t, ids]) => [h('h3', {}, t), h('div', { class: 'jump' }, ids.map((id) => { const x = I.items[id]?.text || I.lines[id]; const loc = f === 'en-US-b' ? 'en-US' : f; const b = h('button', { class: 'chip', lang: loc, disabled: !audio.has(f + '/' + id), onclick: async () => { b.classList.add('on'); const r = await audio.play(f + '/' + id, { force: true }); b.classList.remove('on'); if (r === 'failed') toast('Не прозвучало, нажмите ещё раз'); } }, icon('sound'), x[loc]); return b; }))]),
      h('p', { class: 'quiet' }, 'Чтобы заменить запись, положите свой mp3 с тем же именем в папку assets/audio.')];
  }
  function copy() {
    const area = h('div'); const st = h('p', { class: store.ok ? 'good' : 'warn' }, store.ok ? 'Прогресс сохраняется на этом планшете.' : 'Прогресс не записывается: ' + store.error + '. Сохраните файл сейчас, он берётся из памяти.');
    const file = h('input', { type: 'file', accept: 'application/json,.json', id: 'imp', class: 'vh', onchange: async () => { const f = file.files[0]; file.value = ''; if (f) check(f); } });
    async function check(f) {
      let d; try { if (f.size > 2e6) throw 0; d = JSON.parse(await f.text()); } catch { return area.replaceChildren(h('p', { class: 'warn' }, 'Файл повреждён или это не JSON. Прогресс не изменён.')); }
      const v = C.validateBackup(d, app.known);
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
    const wipe = h('button', { class: 'linkish', onclick: () => area.replaceChildren(h('div', { class: 'confirm' }, h('p', {}, 'Стереть награды, ходы и отметки на этом планшете? Удобно после вашей собственной пробы.'), h('div', { class: 'jump' }, h('button', { class: 'chip', onclick: save }, 'Сначала сохранить'), h('button', { class: 'patch', onclick: async () => { store.state = C.freshState(app.lesson.contentVersion); await store.save(); area.replaceChildren(h('p', { class: 'good' }, 'Готово, всё с начала.')); } }, 'Стереть')))) }, 'Начать с чистого листа');
    return [st, h('p', { class: 'lead' }, 'Safari может удалить данные сайта, если его долго не открывать. Раз в неделю сохраняйте файл в «Файлы».'), h('div', { class: 'jump' }, h('button', { class: 'patch', onclick: save }, 'Сохранить в файл'), h('label', { class: 'patch paperish', for: 'imp' }, 'Восстановить из файла'), file), last, area, h('hr'), wipe, h('p', { class: 'quiet' }, 'В файле нет имени и голоса, только ответы, награды и ваши заметки. Не кладите его в репозиторий: он публичный.')];
  }
}
