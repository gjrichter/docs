// usage: node examples/capture.mjs flat thumbs [name ...]      (from the docs/ixmaps folder)
// Loads each example page headless, runs the render preflight (container size, ixmaps present,
// elements drawn), and writes a compact 640x480 WebP thumbnail per page into <thumbsDir>.
// Needs Playwright (resolved from PW_DIR, default: the ixmaps-gl test folder) and `cwebp` on the PATH.
// The full-size PNG is written to the system temp folder, not into the repository.
import { createRequire } from 'module';
import fs from 'fs'; import os from 'os'; import path from 'path'; import { execFileSync } from 'child_process';
const require = createRequire((process.env.PW_DIR || '/Users/gjrichter/Sites/ixmaps/dev/gl/test') + '/');
const { chromium } = require('playwright');
const [pagesDir, thumbsDir, ...only] = process.argv.slice(2);
fs.mkdirSync(thumbsDir, { recursive: true });
const files = fs.readdirSync(pagesDir).filter(f => f.endsWith('.html') && (!only.length || only.includes(f.replace('.html', ''))));
const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const results = [];
for (const f of files) {
  const name = f.replace('.html', '');
  const page = await browser.newPage({ viewport: { width: 1000, height: 750 }, deviceScaleFactor: 1 });
  const logs = [];
  page.on('console', m => logs.push(m.type() + ': ' + m.text()));
  page.on('pageerror', e => logs.push('pageerror: ' + e.message));
  await page.goto('file://' + path.resolve(pagesDir, f), { waitUntil: 'load' });
  // gate 1+2
  const gates = await page.evaluate(() => { const d = document.getElementById('map'); return { size: d.offsetWidth + 'x' + d.offsetHeight, ixmaps: typeof window.ixmaps }; });
  // gate 3: poll for the theme being drawn (elements > 0 and stable), max 120 s
  let n = 0, last = -1, stable = 0, t0 = Date.now();
  while (Date.now() - t0 < 120000) {
    await page.waitForTimeout(2000);
    n = await page.evaluate(() => document.querySelectorAll('#map svg circle, #map svg path, #map svg rect, #map svg image').length);
    if (n > 0 && n === last) { if (++stable >= 2) break; } else stable = 0;
    last = n;
  }
  await page.waitForTimeout(1500);
  const png = path.join(os.tmpdir(), 'ixmaps-example-' + name + '.png'), webp = path.join(thumbsDir, name + '.webp');
  await page.screenshot({ path: png });
  execFileSync('cwebp', ['-quiet', '-q', '82', '-resize', '640', '480', png, '-o', webp]);
  const errs = logs.filter(l => /^(error|pageerror)/.test(l) && !/GPU|WebGL|swiftshader|favicon/i.test(l));
  results.push({ name, gates, elements: n, seconds: Math.round((Date.now() - t0) / 1000), errors: errs.slice(0, 3), webpKB: Math.round(fs.statSync(webp).size / 1024) });
  console.log(JSON.stringify(results.at(-1)));
  await page.close();
}
await browser.close();
