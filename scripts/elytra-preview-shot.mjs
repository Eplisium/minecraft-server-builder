// Screenshot every view of elytra-preview.html for each texture. Run from a dir whose node_modules has playwright-core
// (npm i playwright-core in any scratch dir), with the preview dir served over HTTP:
//   node elytra-preview-shot.mjs http://127.0.0.1:8791 <outDir> vanilla=vanilla_elytra.png mine=my_wings.png
// SwiftShader WebGL flags make it work headless in WSL. Then paste the PNGs into one contact sheet (PIL) and look.
import { chromium } from 'playwright-core';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
const [base, out, ...pairs] = process.argv.slice(2);
const root = path.join(os.homedir(), '.cache/ms-playwright');
const dir = fs.readdirSync(root).filter(d => /^chromium-\d+$/.test(d)).sort().pop();
const browser = await chromium.launch({ executablePath: path.join(root, dir, 'chrome-linux64/chrome'),
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage({ viewport: { width: 600, height: 700 } });
page.on('console', m => { if (m.type() === 'error') console.log('console:', m.text()); });
for (const p of pairs) {
  const [name, tex] = p.split('=');
  for (const view of ['back', 'three', 'side', 'front', 'glide']) {
    await page.goto(`${base}/elytra-preview.html?tex=${encodeURIComponent(tex)}&view=${view}`);
    await page.waitForFunction(() => document.title === 'ready');
    await page.waitForTimeout(700);
    await page.screenshot({ path: `${out}/${name}-${view}.png` });
  }
}
await browser.close();
