// Каждый blocks/*.html на 390 (и 1440): скриншот, прокрутка, 404, ошибки консоли.
// Запуск: PW_FROM=<папка с node_modules/playwright>/ node tools/shoot_blocks.mjs <dir с сайтом> <outdir>
import { createRequire } from 'module';
import { readdirSync } from 'fs';
const require = createRequire(process.env.PW_FROM || import.meta.url);
const { chromium } = require('playwright');
const [dir, out] = process.argv.slice(2);
const b = await chromium.launch({ args: ['--mute-audio'] });
const report = [];
for (const f of readdirSync(`${dir}/blocks`).filter(n => n.endsWith('.html'))) {
  for (const w of [390, 1440]) {
    const p = await b.newPage({ viewport: { width: w, height: 900 } });
    const bad = []; const errs = [];
    p.on('response', r => { if (r.status() >= 400) bad.push(r.status() + ' ' + r.url()); });
    p.on('requestfailed', r => bad.push('failed ' + r.url()));
    p.on('pageerror', e => errs.push(e.message));
    p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await p.goto(`file://${dir}/blocks/${f}`, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    const m = await p.evaluate(() => [document.documentElement.scrollWidth, innerWidth, document.documentElement.scrollHeight, [...document.images].filter(i => !i.naturalWidth).length]);
    const name = f.replace('.html', '');
    await p.screenshot({ path: `${out}/01_block_${name}_${w}.png`, fullPage: true, animations: 'disabled' });
    report.push({ block: name, w, hscroll: m[0] > m[1], height: m[2], brokenImages: m[3], bad, errs });
    await p.close();
  }
}
await b.close();
console.log(JSON.stringify(report, null, 0));
