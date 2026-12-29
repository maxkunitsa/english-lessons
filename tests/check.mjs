// Проверяет ссылки на файлы, ID и отсутствие внешних запросов.
import fs from 'node:fs'; import path from 'node:path';
const R = path.resolve(import.meta.dirname, '..'), rd = (p) => fs.readFileSync(path.join(R, p), 'utf8'), J = (p) => JSON.parse(rd(p)), bad = [];
const need = (p, min = 100) => { const f = path.join(R, p); if (!fs.existsSync(f) || fs.statSync(f).size < min) bad.push('нет файла ' + p); };
const I = J('data/items.json'), L = J('data/lessons/01a.json');
for (const v of Object.values(I.voices)) for (const l of v.lines) { need(`assets/audio/${v.folder}/${l}.mp3`, 2000); if (!I.items[l] && !I.lines[l]) bad.push('нет текста ' + l); }
for (const loc of I.locales) for (const id of [...Object.keys(I.items), 'tap']) { need(`assets/audio/${loc}/${id}.mp3`, 2000); if (!(I.items[id]?.text || I.lines[id])[loc]) bad.push(`нет текста ${loc}/${id}`); }
I.sfx.forEach((s) => need(`assets/audio/sfx/${s}.mp3`));
const app = rd('js/app.js'), sp = [...app.slice(app.indexOf('const SPRITES'), app.indexOf('function audioKeys')).matchAll(/'([a-z_]+)'/g)].map((m) => m[1]).filter((x) => !['open', 'closed', 'happy', '_'].includes(x));
for (const n of sp) for (const f of ['cat_a', 'cat_b', 'unicorn_a', 'unicorn_b', 'owl'].includes(n) ? ['_open', '_closed', '_happy'] : ['']) need(`assets/img/${n}${f}.webp`);
for (const r of L.requests) if (!I.items[r.audioId] || I.items[r.audioId].targetId !== r.targetId || !L.actors.includes(r.targetId)) bad.push('просьба ' + r.audioId);
for (const g of L.goals) if (!I.goals[g]) bad.push('цель ' + g);
for (const b of L.blocks) if (!L.guide.blocks[b]) bad.push('блок ' + b);
for (const m of rd('css/app.css').matchAll(/url\(\.\.\/([^)]+)\)/g)) need(m[1]);
for (const f of ['index.html', 'css/app.css', ...fs.readdirSync(path.join(R, 'js')).map((x) => 'js/' + x)]) if (/https?:\/\//.test(rd(f))) bad.push('внешняя ссылка в ' + f);
if (bad.length) { console.error(bad.join('\n')); process.exit(1); } console.log('Файлы и ID на месте');
