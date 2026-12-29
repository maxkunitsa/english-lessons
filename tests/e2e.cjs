// Запуск: node tests/e2e.cjs [с] [по] (нужен пакет playwright). Сам проходит занятия и миссии на ускоренном времени в двух положениях планшета,
// иногда ошибается, проверяет, что каждая кнопка видна и доступна, что звук есть, а прогресс сохраняется.
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), assert = require('assert');
const root = path.resolve(__dirname, '..'), T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.mp3': 'audio/mpeg', '.woff2': 'font/woff2' };
const srv = http.createServer((q, w) => { let p = path.join(root, decodeURIComponent(q.url.split('?')[0].replace(/^\/english-lessons/, ''))); if (p.endsWith('/')) p += 'index.html'; fs.readFile(p, (e, b) => { w.writeHead(e ? 404 : 200, { 'content-type': T[path.extname(p)] || 'text/plain' }); w.end(e ? '' : b); }); });
const from = +(process.argv[2] || 1), to = +(process.argv[3] || JSON.parse(fs.readFileSync(path.join(root, 'data/ready.json'))).lessons), shots = process.env.SHOTS;
const st = (p) => p.evaluate(() => JSON.parse(JSON.stringify(window.__lumi.store.state)));
const FAST = () => {
  const T = window.setTimeout; window.setTimeout = (f, t, ...a) => T(f, (t || 0) / 20, ...a); window.__heard = []; let src = '';
  HTMLMediaElement.prototype.play = function () { const e = this; window.__heard.push(e.src); T(() => e.onended && e.onended(), 12); return Promise.resolve(); };
};
// Один шаг «ребёнка»: что нажать сейчас. Возвращает подпись или null, если надо подождать.
const move = () => {
  const V = document.querySelector('#view'), q = (s) => V.querySelector(s), A = window.__lumi, bad = (window.__bad ??= new Set()), vis = (e) => e && getComputedStyle(e).visibility !== 'hidden' && e.getClientRects().length;
  let what0 = ''; const hit = (e, what) => { what = what0 + what; const r = e.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2, t = document.elementFromPoint(x, y); if (!t || !(e.contains(t) || t.contains(e) && t === e)) bad.add(what + ': кнопку закрывает ' + (t ? t.className || t.tagName : 'край экрана')); if (r.left < -2 || r.top < -2 || r.right > innerWidth + 2 || r.bottom > innerHeight + 2) bad.add(what + ': кнопка за краем экрана'); if (Math.min(r.width, r.height) < 44) bad.add(what + ': кнопка мельче 44 точек, ' + Math.round(r.width) + 'x' + Math.round(r.height)); e.click(); return what.slice(what0.length); };
  const L0 = A.lesson; what0 = L0 ? L0.n + '-' + A.store.state.lessons[L0.n]?.step + ' ' : ''; if (document.documentElement.scrollWidth > innerWidth + 1) bad.add('экран шире планшета');
  const todo = q('.todo'); if (!todo || !todo.textContent.trim()) if (!V.classList.contains('splash') && !q('[data-go=map]')) bad.add('нет подсказки: ' + V.className);
  if (q('[data-go=map]')) return 'END';
  if (vis(q('.biglan.ready'))) return hit(q('.biglan'), 'фонарик');
  if (vis(q('.detect'))) { const n = q('.detect .bigarrow'); if (vis(n)) return hit(n, 'дальше'); if (q('.lang.on')) return null; const l = q('.lang:not(.open)'); return l && hit(l, 'язык'); }
  if (vis(q('.words'))) { const n = q('.playbar .bigarrow'); if (vis(n)) return hit(n, 'дальше'); if (q('.card.on')) return null; const c = q('.words .card:not(.open)'); return c && hit(c, 'новое слово'); }
  if (q('.lumibtn.glowy')) return hit(q('.lumibtn'), 'Луми слушает');
  if (q('.slotrow')) { const r = [...V.querySelectorAll('.slotrow')].find((x) => !x.querySelector('.sel')); if (!r) return null; return hit(r.children[Math.random() * r.children.length | 0], 'слово фразы'); }
  if (q('.yesno')) { if (!q('.todo.tap')) return null; const g = q('.yn.glow'); return hit(g || q(Math.random() < .5 ? '.yn.y' : '.yn.n'), 'да или нет'); }
  if (q('.tale')) return q('.tale .bigarrow').classList.contains('pulse') ? hit(q('.tale .bigarrow'), 'дальше') : null;
  if (q('.grid.idle')) { const g = q('.card.glow') || (() => { const L = [...V.querySelectorAll('.grid .card:not(.hit):not(.gone):not(.no)')]; return L[Math.random() * L.length | 0]; })(); return g && hit(g, 'картинка'); }
  return null;
};
async function play(p, label, dir) {
  let idle = 0, last = '', shot = new Set(), at = Date.now();
  for (;;) {
    const info = await p.evaluate(() => `${window.__lumi.lesson?.n}-${window.__lumi.store.state.lessons[window.__lumi.lesson?.n]?.step}`);
    const m = await p.evaluate(move); if (m === 'END') return;
    if (m) { idle = 0; last = info + ' ' + m; if (shots && !shot.has(info + m)) { shot.add(info + m); await p.screenshot({ path: `${shots}/${label}_${info}_${m}_${dir}.png` }); } } else if (++idle > 400) throw new Error(`${label}: игра остановилась после «${last}» (${info})`);
    if (Date.now() - at > 240000) throw new Error(label + ': слишком долго'); await p.waitForTimeout(12);
  }
}
(async () => {
  await new Promise((r) => srv.listen(0, r)); const url = `http://localhost:${srv.address().port}/english-lessons/`, b = await chromium.launch(); let fail = 0;
  if (shots) fs.mkdirSync(shots, { recursive: true });
  await Promise.all([['лежит', 1180, 745], ['стоит', 820, 1105]].map(async ([dir, width, height]) => {
    const c = await b.newContext({ viewport: { width, height } }), p = await c.newPage(), out = new Set(), errs = new Set(), miss = new Set(); await p.addInitScript(FAST);
    p.on('request', (r) => { if (!r.url().startsWith(url) && !/^(blob|data):/.test(r.url())) out.add(r.url()); }); p.on('pageerror', (e) => errs.add(e.message)); p.on('response', (r) => { if (r.status() === 404 && !/favicon/.test(r.url())) miss.add(r.url().replace(url, '')); });
    await p.goto(url); await p.waitForSelector('.isle');
    try {
      await p.evaluate((n) => { const s = window.__lumi.store.state; for (let i = 1; i < n; i++) s.lessons[i] = { step: null, finished: 1, missions: 0 }; window.__lumi.map(); }, from);
      for (let n = from; n <= to; n++) {
        await p.waitForSelector(`.node.now[data-n="${n}"]`); await p.click(`.node[data-n="${n}"]`); await p.click('[data-go=lesson]'); await p.waitForSelector('.todo'); await play(p, 'занятие ' + n, dir);
        const s = await st(p); assert.equal(s.lessons[n].finished, 1); assert.equal(s.lessons[n].step, null); assert(s.awards.includes('lantern-' + n));
        await p.click('[data-go=map]'); await p.waitForSelector('.isle'); await p.click(`.node[data-n="${n}"]`); await p.click('[data-go=mission]'); await p.waitForSelector('.todo'); await play(p, 'миссия ' + n, dir);
        assert((await st(p)).awards.includes('star-' + n)); await p.click('[data-go=map]'); await p.waitForSelector('.isle'); console.log(`${dir}: занятие ${n} и миссия пройдены`);
      }
      // Закрыли посреди занятия: после открытия продолжаем с того же места.
      await p.evaluate((n) => window.__lumi.start(n), from); await p.waitForSelector('.todo'); await p.evaluate(() => window.__lumi.runStep(3)); await p.waitForTimeout(400); await p.reload(); await p.waitForSelector('.isle'); assert.equal((await st(p)).lessons[from].step, 3);
      // Выключенный звук: занятие идёт до конца, реплики на экране.
      await p.evaluate(() => { window.__lumi.store.state.settings.muted = true; }); await p.click(`.node[data-n="${from}"]`); await p.click('[data-go=lesson]'); await p.waitForSelector('.todo'); await p.evaluate(() => { window.__heard.length = 0; }); await play(p, 'без звука', dir); assert.equal((await p.evaluate(() => window.__heard.length)), 0); await p.evaluate(() => { window.__lumi.store.state.settings.muted = false; });
      // Экран папы, копия и восстановление.
      await p.click('[data-go=map]'); await p.waitForSelector('.isle'); await p.locator('.dadkey').dispatchEvent('click', { detail: 0 }); await p.waitForSelector('[data-k=copy]');
      for (const k of await p.$$eval('[data-k]', (l) => l.map((x) => x.dataset.k))) { await p.click(`[data-k="${k}"]`); await p.waitForTimeout(60); if (shots) await p.screenshot({ path: `${shots}/папа_${k}_${dir}.png` }); }
      await p.click('[data-k=copy]'); await p.setInputFiles('#imp', { name: 'x.json', mimeType: 'application/json', buffer: Buffer.from('{oops') }); await p.waitForSelector('text=Файл повреждён'); const had = await st(p);
      const [d] = await Promise.all([p.waitForEvent('download'), p.click('text=Сохранить в файл')]), f = await d.path(); await p.click('text=Начать с чистого листа'); await p.click('.confirm .patch'); await p.waitForSelector('text=всё с начала'); assert.equal((await st(p)).events.length, 0);
      await p.setInputFiles('#imp', { name: 'x.json', mimeType: 'application/json', buffer: fs.readFileSync(f) }); await p.click('.confirm .patch'); await p.waitForFunction((n) => window.__lumi.store.state.events.length === n, had.events.length);
    } catch (e) { fail++; console.error(dir, 'ОШИБКА', e.message); await p.screenshot({ path: `/tmp/fail_${dir}.png` }).catch(() => {}); }
    const bad = await p.evaluate(() => [...(window.__bad || [])]).catch(() => []); for (const [t, l] of [['чужие адреса', [...out]], ['ошибки', [...errs]], ['нет файлов', [...miss]], ['вёрстка', bad]]) if (l.length) { fail++; console.error(dir, t, l.length, '\n  ' + l.slice(0, 12).join('\n  ')); }
  }));
  await b.close(); srv.close(); console.log(fail ? 'Есть проблемы' : 'Всё прошло'); process.exit(fail ? 1 : 0);
})();
