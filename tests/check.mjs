// Проверяет, что у каждого готового занятия есть все картинки и озвучка, и что игра не ходит на чужие серверы.
import fs from 'node:fs'; import path from 'node:path';
import { files } from '../js/pic.js'; import * as C from '../js/core.js';
const R = path.resolve(import.meta.dirname, '..'), rd = (p) => fs.readFileSync(path.join(R, p), 'utf8'), J = (p) => JSON.parse(rd(p)), bad = new Set();
const need = (p, min = 100) => { const f = path.join(R, p); if (!fs.existsSync(f) || fs.statSync(f).size < min) bad.add('нет файла ' + p); };
const ready = +(process.argv[2] || J('data/ready.json').lessons), W = J('data/words.json').words, P = J('data/prompts.json'), pics = (x) => files(x).forEach((f) => need(f)), say = (v, k) => need(`assets/audio/en-${v}/${k}.mp3`, 1500);
const round = (r, v) => { if (r.k) say(r.v || v, r.k); [...(r.t || [r.p]), ...(r.o || [])].forEach(pics); if (r.t && new Set([...r.t, ...r.o]).size !== r.t.length + r.o.length) bad.add('повтор картинки: ' + r.s); };
for (const k of ['yes', 'great', 'well_done', 'listen_again', 'thank_you', 'goodbye', 'hello', 'super', 'new_star']) for (const v of 'ab') say(v, '_' + k);
for (const k of Object.keys(P)) if (k !== 'ui') for (const l of C.LANGS) need(`assets/audio/${l}/p_${k}.mp3`, 1500);
for (const s of ['chime', 'pling']) need(`assets/audio/sfx/${s}.mp3`);
for (let n = 1; n <= ready; n++) {
  const L = J(`data/lessons/${C.pad(n)}.json`), own = W.filter((w) => w.l === n);
  if (own.length !== L.words.length || (own.length && own.length !== 10)) bad.add(`занятие ${n}: слов ${own.length}`);
  for (const w of own) { for (const l of ['en', ...C.LANGS]) need(`assets/audio/${l}/${w.id}.mp3`, 1500); say('a', w.k); say('b', w.k); pics(w.pic); if (C.wordRound(w, W).o.length < 2) bad.add('мало вариантов: ' + w.id); }
  for (const s of L.steps) {
    (s.rounds || s.ask || []).forEach((r) => round(r, s.type === 'truth' ? 'b' : 'a')); (s.frames || []).forEach((f) => { say(f.who === 'owl' ? 'b' : 'a', f.k); f.cast.forEach(pics); });
    if (s.out) { s.slots[0].forEach((_, i) => s.slots[1].forEach((_, j) => { if (!s.out[i + '-' + j] && s.slots.length === 2) bad.add(`занятие ${n}: нет ответа ${i}-${j}`); })); Object.values(s.out).forEach((o) => { say('a', o.k); pics(o.p); }); s.slots.flat().forEach((x) => pics(x.p)); }
  }
  L.mission.forEach((r) => round(r, 'b'));
}
for (const c of ['css/app.css', 'css/game.css']) for (const m of rd(c).matchAll(/url\(['"]?\.\.\/([^)'"]+)/g)) need(m[1]);
for (const f of ['index.html', 'css/app.css', 'css/game.css', ...fs.readdirSync(path.join(R, 'js')).map((x) => 'js/' + x)]) if (/https?:\/\/(?!www\.w3\.org)/.test(rd(f))) bad.add('внешняя ссылка в ' + f);
if (bad.size) { console.error([...bad].slice(0, 40).join('\n'), '\nвсего:', bad.size); process.exit(1); } console.log(`Занятия 1–${ready}: всё на месте`);
