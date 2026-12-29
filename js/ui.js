export function h(tag, props = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v === undefined || v === null || v === false) continue;
    if (k === 'class') e.className = v;
    else if (k === 'html') e.innerHTML = v;                       // только константы из кода
    else if (k === 'style') for (const [p, x] of Object.entries(v)) e.style.setProperty(p, x);
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else e.setAttribute(k, v === true ? '' : v);
  }
  for (const c of kids.flat(9)) if (c !== null && c !== undefined && c !== false) e.append(c.nodeType ? c : document.createTextNode(c));
  return e;
}
export const $ = (s, r = document) => r.querySelector(s);
export const wait = (ms) => new Promise((r) => setTimeout(r, ms));
export const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const P = {
  home: '<path d="M4 11.5 12 4l8 7.5M6.5 10v9.5h11V10M10 19.5v-5h4v5"/>',
  moon: '<path d="M19.5 14.5A8 8 0 0 1 9.5 4.5a8 8 0 1 0 10 10Z"/>',
  sound: '<path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.500ZM15.5 9a4.2 4.2 0 0 1 0 6M18 6.500a7.8 7.8 0 0 1 0 11"/>',
  mute: '<path d="M4 9.5v5h3.500L12 18.500v-13L7.5 9.500ZM16 10l4 4M20 10l-4 4"/>',
  next: '<path d="M5 12h13M12.5 6l6 6-6 6"/>',
  again: '<path d="M19 12a7 7 0 1 1-2.2-5.100M19 4v4.500h-4.5"/>',
  hand: '<path d="M9 12V5.500a1.5 1.5 0 0 1 3 0V11m0-.5a1.5 1.5 0 0 1 3 0V12m0-1a1.5 1.5 0 0 1 3 0v4a5.5 5.5 0 0 1-5.5 5.500c-2.5 0-3.8-1-5-3L5 14.500c-.9-1.5 1-2.7 2.2-1.500L9 14.5"/>',
  ear: '<path d="M7 9.500a5 5 0 0 1 10 0c0 3.2-3 3.800-3 6.500a2.700 2.700 0 0 1-5 1.300M9.800 9.700a2.200 2.200 0 0 1 4.400 0c0 1.600-1.900 1.800-1.900 3.600"/>',
  mouth: '<path d="M3.500 11.500c3-4 6-4.500 8.500-2.800 2.500-1.700 5.500-1.200 8.500 2.800-3 5-6 6.500-8.500 6.500s-5.500-1.500-8.500-6.500Zm0 0c5.500 1.200 11.500 1.200 17 0"/>',
  snail: '<path d="M3 18.500h15.500c1.700 0 2.500-1.300 2.500-3V8.500M21 8.500l1.200-3M21 8.500l-1.500-3M16.500 18.500A6.200 6.200 0 1 0 5 15.300c0 1.800 1.300 3.200 3 3.200M13.300 15.500a2.700 2.700 0 1 0-2.700 2.200"/>',
  skip: '<path d="M6 6l7 6-7 6M13 6l7 6-7 6"/>',
  star: '<path d="M12 4l2.400 5 5.600.700-4.100 3.800 1.100 5.500-5-2.800-5 2.800 1.100-5.500L4 9.700 9.600 9Z"/>',
  close: '<path d="M6 6l12 12M18 6 6 18"/>',
  book: '<path d="M12 6.500C10 5 7 4.5 4 5v13c3-.5 6 0 8 1.5 2-1.5 5-2 8-1.500V5c-3-.5-6 0-8 1.500Zm0 0v13"/>',
  check: '<path d="M5 12.5 10 17.5 19.5 7"/>',
  up: '<path d="M6 15l6-6 6 6"/>',
};
export const icon = (n) => h('span', { class: 'ico', 'aria-hidden': 'true', html: `<svg viewBox="0 0 24 24">${P[n]}</svg>` });
export const roundBtn = (n, label, onclick, cls = '') => h('button', { class: 'round ' + cls, type: 'button', 'aria-label': label, title: label, onclick }, icon(n));
export const img = (name, alt = '', cls = '') => h('img', { src: `assets/img/${name}.webp`, alt, class: cls, draggable: 'false' });
// Герой: три кадра одной фигурки (смотрит, моргает, радуется).
export function actor(name, { alt = '', faces = ['open', 'closed', 'happy'], cls = '' } = {}) {
  const e = h('span', { class: 'actor ' + cls, style: { '--blink': (3.4 + Math.random() * 3).toFixed(2) + 's', '--late': (-Math.random() * 5).toFixed(2) + 's' } }, h('i', { class: 'shade' }), h('span', { class: 'body' }, faces.map((f, i) => img(`${name}_${f}`, i ? '' : alt, 'f-' + f))));
  if (!faces.includes('happy')) { e.happy = null; return e; }
  e.happy = (on = true) => { e.classList.toggle('is-happy', on); };
  return e;
}
let tt;
export function toast(text, ms = 3200) { const t = $('#toast'); t.textContent = text; t.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => t.classList.remove('on'), ms); }
export async function fly(fromEl, toEl, name = 'ticket') {
  const a = fromEl.getBoundingClientRect(), b = toEl.getBoundingClientRect(), w = Math.max(60, a.width);
  const t = img(name, '', 'flyer'); document.body.append(t); t.style.width = w + 'px';
  const x0 = a.left + a.width / 2 - w / 2, y0 = a.top, x1 = b.left + b.width / 2 - w / 2, y1 = b.top + b.height * .42;
  const dur = calm() ? 300 : 950;
  const an = t.animate([
    { transform: `translate(${x0}px,${y0}px) rotate(-6deg) scale(1)` },
    { transform: `translate(${(x0 + x1) / 2}px,${Math.min(y0, y1) - 70}px) rotate(14deg) scale(1.25)`, offset: .45 },
    { transform: `translate(${x1}px,${y1}px) rotate(0deg) scale(.8)` }], { duration: dur, easing: 'cubic-bezier(.45,.05,.35,1)', fill: 'forwards' });
  await Promise.race([an.finished.catch(() => {}), wait(dur + 400)]); t.remove();
}
export function sparkle(el, n = 14) {
  if (calm()) return; const b = el.getBoundingClientRect();
  for (let i = 0; i < n; i++) {
    const s = img('star', '', 'spark'); document.body.append(s); const a = Math.random() * 6.28, d = 60 + Math.random() * 120, x = b.left + b.width / 2, y = b.top + b.height / 2;
    s.animate([{ transform: `translate(${x}px,${y}px) scale(.2)`, opacity: 1 }, { transform: `translate(${x + Math.cos(a) * d}px,${y + Math.sin(a) * d - 30}px) scale(${.5 + Math.random() * .6}) rotate(${a * 60}deg)`, opacity: 0 }], { duration: 900 + Math.random() * 700, easing: 'ease-out', fill: 'forwards' }).finished.finally(() => s.remove());
  }
}
