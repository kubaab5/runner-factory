// first-session check: instant start, coach lines, shield, second visit opens the menu
import { chromium } from '@playwright/test';
const out = process.argv[2];
const exe = process.env.CHROME;
const b = await chromium.launch({ executablePath: exe });
for (const [n, w, h, touch] of [['desk', 1280, 720, false], ['phone', 390, 844, true], ['small', 800, 450, false]]) {
  const c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: touch, isMobile: touch });
  const p = await c.newPage();
  const errs = [];
  p.on('pageerror', (e) => errs.push(String(e)));
  await p.goto('http://localhost:4180/?debug');
  await p.waitForFunction(() => window.__ms, null, { timeout: 30000 });
  await p.waitForTimeout(2500);
  const s0 = await p.evaluate(() => [window.__ms.state(), document.getElementById('coach').textContent]);
  await p.screenshot({ path: `${out}/${n}-1.png` });
  if (touch) await p.touchscreen.tap(200, 500);
  else await p.mouse.move(w / 2 + 200, h / 2 - 40);
  await p.waitForTimeout(3500);
  const s1 = await p.evaluate(() => document.getElementById('coach').textContent);
  await p.evaluate(() => { const q = window.__ms.player(); q.ghostUntil = 0; q.head.x = 3295; q.head.y = 0; q.angle = q.target = 0; });
  await p.waitForTimeout(700);
  const s2 = await p.evaluate(() => [window.__ms.player().alive, document.getElementById('coach').textContent]);
  await p.screenshot({ path: `${out}/${n}-2.png` });
  await p.reload();
  await p.waitForFunction(() => window.__ms, null, { timeout: 30000 });
  await p.waitForTimeout(800);
  console.log(n, s0, s1, s2, 'reload:', await p.evaluate(() => window.__ms.state()), errs);
  await c.close();
}
await b.close();
