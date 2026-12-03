// Скриншоты страницы на 1440/834/390 + проверка горизонтальной прокрутки, 404 и ошибок консоли.
// Запуск: PW_FROM=<папка с node_modules/playwright>/ node tools/shoot.mjs <url> <outdir> [prefix]
import { createRequire } from 'module';
const require = createRequire(process.env.PW_FROM || import.meta.url);
const { chromium } = require('playwright');
const [url, out, prefix = '01'] = process.argv.slice(2);
const b = await chromium.launch({ args: ['--mute-audio'] });
const report = [];
for (const w of [1440, 834, 390]) {
  const p = await b.newPage({ viewport: { width: w, height: 900 }, deviceScaleFactor: 1 });
  const bad = []; const errs = [];
  p.on('response', r => { if (r.status() >= 400) bad.push(r.status() + ' ' + r.url()); });
  p.on('requestfailed', r => bad.push('failed ' + r.url()));
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto(url, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(400);
  const sw = await p.evaluate(() => [document.documentElement.scrollWidth, innerWidth, document.documentElement.scrollHeight]);
  await p.screenshot({ path: `${out}/${prefix}_${w}.png`, fullPage: true, animations: 'disabled' });
  report.push({ w, scrollWidth: sw[0], innerWidth: sw[1], height: sw[2], hscroll: sw[0] > sw[1], bad, errs });
  await p.close();
}
await b.close();
console.log(JSON.stringify(report));
