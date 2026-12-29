// Запуск: node tests/e2e.cjs (нужен пакет playwright). Проходит миссию, проверяет возобновление, награды, сбои и импорт.
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), assert = require('assert');
const root = path.resolve(__dirname, '..'), T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.mp3': 'audio/mpeg', '.woff2': 'font/woff2' };
const srv = http.createServer((q, w) => { let p = path.join(root, decodeURIComponent(q.url.split('?')[0].replace(/^\/english-lessons/, ''))); if (p.endsWith('/')) p += 'index.html'; fs.readFile(p, (e, b) => { w.writeHead(e ? 404 : 200, { 'content-type': T[path.extname(p)] || 'text/plain' }); w.end(e ? '' : b); }); });
const tap = (p, s) => p.locator(s).first().dispatchEvent('click');
const st = (p) => p.evaluate(() => JSON.parse(JSON.stringify(window.__lumi.store.state)));
const phase = (p, x) => p.waitForSelector(`[data-phase=${x}]`, { timeout: 20000 });
const run = async (p) => (await st(p)).missions['01a-home'].run;
async function turn(p, kind) {
  await phase(p, 'idle'); await p.waitForTimeout(400); const r = await run(p), t = r.rounds[r.index].target, name = { cat: 'Кот', unicorn: 'Единорог' }, wrong = t === 'cat' ? 'unicorn' : 'cat';
  await tap(p, `.spot[aria-label="${name[t]}"]`); assert.equal((await run(p)).turn.firstChoice, null, 'касание до звука');
  await tap(p, '.asker .speak'); await phase(p, 'choose');
  if (kind === 'ok') { await tap(p, `.spot[aria-label="${name[t]}"]`); await tap(p, `.spot[aria-label="${name[t]}"]`); }
  else { await tap(p, `.spot[aria-label="${name[wrong]}"]`); await phase(p, 'playing'); await phase(p, 'choose'); if (kind === 'help') await tap(p, `.spot[aria-label="${name[wrong]}"]`); else await tap(p, `.spot[aria-label="${name[t]}"]`); }
  await p.waitForFunction((n) => { const s = window.__lumi.store.state; return s.events.length > n; }, r.index, { timeout: 20000 });
}
const tests = {
  async mission(b, url) {
    const c = await b.newContext({ viewport: { width: 1180, height: 745 } }), p = await c.newPage(), out = []; p.on('request', (r) => { if (!r.url().startsWith(url) && !r.url().startsWith('blob:')) out.push(r.url()); });
    await p.goto(url); await p.waitForSelector('.home'); await tap(p, '.solo'); await tap(p, '.toy'); await p.waitForTimeout(1800); await tap(p, '.round.go');
    await p.waitForSelector('.asker'); await tap(p, '.asker .speak'); await turn(p, 'ok'); await turn(p, 'repeat');
    await phase(p, 'idle'); const before = await run(p); assert.equal(before.index, 2); await p.waitForTimeout(300); await p.close();
    const q = await c.newPage(); await q.goto(url); await q.waitForSelector('.home'); assert.deepEqual((await st(q)).awards, ['star-01'], 'звезда за первый выбор'); await tap(q, '.solo'); await q.waitForSelector('.asker');
    const after = await run(q); assert.equal(after.index, 2); assert.deepEqual(after.rounds, before.rounds); await turn(q, 'help'); await turn(q, 'ok'); await q.waitForSelector('.bowing');
    const s = await st(q); assert.deepEqual(s.events.map((e) => e.outcome), ['first', 'after_repeat', 'shown', 'first']); assert.equal(s.awards.length, 1); assert.equal(s.missions['01a-home'].finished, 1); assert.deepEqual(s.observations, []); assert.deepEqual(out, []);
    // импорт
    await tap(q, '.round.go'); await q.locator('.dadkey').dispatchEvent('click', { detail: 0 }); await tap(q, '[data-k=copy]');
    await q.setInputFiles('#imp', { name: 'x.json', mimeType: 'application/json', buffer: Buffer.from('{oops') }); await q.waitForSelector('text=Файл повреждён'); await q.setInputFiles('#imp', { name: 'x.json', mimeType: 'application/json', buffer: Buffer.from('{"app":"lumi-english-lessons","formatVersion":7}') }); await q.waitForSelector('text=Версия файла не поддерживается'); assert.equal((await st(q)).events.length, 4);
    const [d] = await Promise.all([q.waitForEvent('download'), tap(q, 'text=Сохранить в файл')]); const f = await d.path(); await tap(q, 'text=Начать с чистого листа'); await tap(q, '.confirm .patch'); await q.waitForSelector('text=всё с начала'); assert.equal((await st(q)).events.length, 0);
    await q.setInputFiles('#imp', { name: 'x.json', mimeType: 'application/json', buffer: fs.readFileSync(f) }); await tap(q, '.confirm .patch'); await q.waitForSelector('text=Прогресс восстановлен'); assert.equal((await st(q)).events.length, 4);
  },
  async lantern(b, url) {
    const p = await (await b.newContext({ viewport: { width: 820, height: 1105 } })).newPage(); await p.goto(url); await p.waitForSelector('.home');
    for (let i = 0; i < 2; i++) { await tap(p, '.together'); await tap(p, '.prep+.patch'); await tap(p, '[aria-label="Закончить сегодня"]'); assert.equal(await p.locator('.biglan').isDisabled(), true, 'без участия фонарика нет'); await tap(p, '.ends .patch'); await tap(p, '.biglan'); await p.waitForSelector('.biglan.lit'); assert.deepEqual((await st(p)).awards, ['lantern-01']); await tap(p, 'text=Домой'); await p.waitForSelector('.home'); }
    assert.equal((await st(p)).lessons['01a'].finished, 2);
  },
  async missingAudio(b, url) {
    const p = await (await b.newContext()).newPage(); await p.route('**/en-US-b/ask_cat.mp3', (r) => r.fulfill({ status: 404 })); await p.goto(url); await p.waitForSelector('.home'); await tap(p, '.solo'); await p.waitForTimeout(300);
    assert.ok(await p.locator('.solo.off').count()); assert.ok(await p.locator('.home').count()); assert.deepEqual((await st(p)).events, []);
  },
  async noStorage(b, url) {
    const p = await (await b.newContext()).newPage(); await p.addInitScript(() => { Object.defineProperty(window, 'indexedDB', { value: undefined }); }); await p.goto(url); await p.waitForSelector('.home'); await p.waitForSelector('#toast.on'); assert.equal(await p.evaluate(() => window.__lumi.store.ok), false);
    await tap(p, '.together'); await tap(p, '.prep+.patch'); await p.waitForSelector('.welcome'); await tap(p, '[aria-label^="Домой"]'); await p.locator('.dadkey').dispatchEvent('click', { detail: 0 }); await tap(p, '[data-k=copy]'); await p.waitForSelector('text=Прогресс не записывается');
  },
};
srv.listen(0, async () => {
  const url = `http://localhost:${srv.address().port}/english-lessons/`, b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] }); let fail = 0; const only = process.argv[2];
  await Promise.all(Object.entries(tests).filter(([n]) => !only || n === only).map(async ([n, f]) => { try { await f(b, url); console.log('✓', n); } catch (e) { fail++; console.log('✗', n, e.message.split('\n').slice(0, 6).join('\n')); } }));
  await b.close(); srv.close(); process.exit(fail ? 1 : 0);
});
