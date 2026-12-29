// Картинка по короткой записи: "cat", "red:ball", "3*star_s", "big.dog", "cat@in:box", "#7", части через "+", второй предмет у той же опоры через "&".
import { h } from './ui.js';
const A = { cat: 'cat_a_open', unicorn: 'unicorn_a_open', owl: 'owl_open', lumi: 'lumi_open', lumi_hello: 'lumi_wave_open', ticket: 'ticket', lantern_on: 'lantern_on', podium: 'podium' };
const COL = { red: '#e8332f', blue: '#3f7df0', green: '#3fae4d', yellow: '#ffe02e', white: '', black: '#3b3742', pink: '#ff86b8', orange: '#ff8b1f', purple: '#9a55d6', brown: '#9a6238' };
export const src = (n) => 'assets/img/' + (A[n] || 'w/' + n) + '.webp';
const im = (n, cls = '') => h('img', { src: src(n), alt: '', class: cls, draggable: 'false' });
export function files(p) {
  const out = new Set();
  for (const part of p.split('+')) for (const bit of part.split('&')) {
    let x = bit.replace(/^\d+\*/, ''); if (x[0] === '#') { out.add(src('star_s')); continue; }
    if (x.includes('@')) { const i = x.lastIndexOf('@'), [pos, ...rest] = x.slice(i + 1).split(':'), base = rest.length > 1 ? rest[1] + '_w' : rest[0]; x = x.slice(0, i); if (base) { if (base === 'box') { out.add(src(pos === 'in' ? 'box' : 'box_closed')); if (pos === 'in') out.add(src('box_front')); } else out.add(src(base)); } if (!base && pos === 'in') { out.add(src('box')); out.add(src('box_front')); } }
    x = x.replace(/^(big|small)\./, ''); out.add(src(x.includes(':') ? x.split(':')[1] + '_w' : x));
  }
  return [...out];
}
function thing(p) {
  let size = ''; const m = p.match(/^(big|small)\.(.+)$/); if (m) { size = m[1]; p = m[2]; }
  let e;
  if (p[0] === '#') { const n = +p.slice(1); e = h('span', { class: 'numeral' }, h('b', {}, n), h('span', { class: 'dots' }, Array.from({ length: n }, () => im('star_s')))); }
  else if (p.includes(':')) { const [c, x] = p.split(':'), u = `url(${new URL(src(x + '_w'), document.baseURI).href})`; e = h('span', { class: 'tint' }, im(x + '_w'), COL[c] ? h('i', { style: { background: COL[c], '-webkit-mask-image': u, 'mask-image': u } }) : null); }
  else e = im(p);
  return h('span', { class: 'th ' + size }, e);
}
function place(part) {
  const [first, ...more] = part.split('&'), i = first.lastIndexOf('@'), x = first.slice(0, i), [pos, ...rest] = first.slice(i + 1).split(':'), base = rest.join(':'), kind = rest[rest.length - 1], all = [[x, pos], ...more.map((q) => { const j = q.lastIndexOf('@'); return [q.slice(0, j), q.slice(j + 1)]; })];
  const inside = base === 'box' && all.some(([, q]) => q === 'in'), b = base === 'box' ? (inside ? 'box' : 'box_closed') : base;
  return h('span', { class: `scene b-${kind} p-${pos}` + (inside ? ' inside' : '') }, h('span', { class: 'base' }, ['cat', 'horse', 'mouse', 'unicorn'].includes(kind) ? thing(b) : im(b)), all.map(([t, q]) => h('span', { class: 'it i-' + q + (/^(small\.|big\.)?[a-z]*:?hat$|:bow$/.test(t) ? ' wear' : '') }, thing(t.replace(/^big\./, '')))), inside && h('span', { class: 'base fr' }, im('box_front')));
}
const COLS = [0, 1, 2, 2, 2, 3, 3, 4, 4, 3, 5];
function one(part) {
  const m = part.match(/^(\d+)\*(.+)$/); if (!m || +m[1] === 1) { const q = m ? m[2] : part; return q.includes('@') ? place(q) : h('span', { class: 'solo-pic' }, thing(q)); }
  const n = +m[1], c = COLS[n] || 5; return h('span', { class: 'many', style: { '--c': c, '--r': Math.ceil(n / c) } }, Array.from({ length: n }, () => h('span', { class: 'cell' }, thing(m[2]))));
}
export function pic(p) { const parts = p.split('+'); return h('span', { class: 'pic' + (parts.length > 1 ? ' multi' : ''), style: { '--n': parts.length } }, parts.map((x) => h('span', { class: 'part' }, one(x)))); }
