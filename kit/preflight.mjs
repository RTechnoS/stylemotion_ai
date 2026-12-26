#!/usr/bin/env node
// Fast Playwright pre-flight check for stylemotion_ai templates.
// Catches JS syntax/runtime errors, blank canvases, and harvests optional window.__sfxEvents
// in ~1-2 seconds before HyperFrames spends 1-2 minutes rendering.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const workDir = path.resolve(process.argv[2]);
const dur = parseFloat(process.argv[3] || '4.0');
const sfxOut = process.argv[4] || '';

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.woff2': 'font/woff2',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.svg': 'image/svg+xml',
  '.json': 'application/json',
};

const server = http.createServer((req, res) => {
  const cleanUrl = (req.url || '/').split('?')[0];
  let rel = cleanUrl === '/' ? 'index.html' : cleanUrl.replace(/^\/+/, '');
  const full = path.resolve(workDir, rel);
  if (!full.startsWith(workDir) || !fs.existsSync(full) || fs.statSync(full).isDirectory()) {
    res.writeHead(404); res.end('Not found'); return;
  }
  const ext = path.extname(full).toLowerCase();
  res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
  fs.createReadStream(full).pipe(res);
});

await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const port = server.address().port;

let browser;
const errors = [];
try {
  browser = await chromium.launch({
    headless: true,
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
  });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`));
  page.on('console', (msg) => {
    if (msg.type() === 'error') errors.push(`console.error: ${msg.text()}`);
  });

  await page.goto(`http://127.0.0.1:${port}/index.html`, { waitUntil: 'networkidle', timeout: 25000 });
  await page.waitForTimeout(180);

  // Probe early, middle, and late timestamps via HyperFrames hf-seek event (+ check camera occlusion at EVERY probe!)
  const probes = [Math.min(0.2, dur * 0.1), dur * 0.5, Math.max(0, dur - 0.2)];
  const occlusions = [];
  for (const t of probes) {
    const occ = await page.evaluate((time) => {
      window.__hfThreeTime = time;
      window.dispatchEvent(new CustomEvent('hf-seek', { detail: { time } }));
      if (typeof window.__checkCameraOcclusion === 'function') {
        try { return window.__checkCameraOcclusion(); } catch { return null; }
      }
      return null;
    }, t);
    if (occ) occlusions.push(`t=${t.toFixed(2)}s (${occ})`);
    await page.waitForTimeout(30);
  }

  // Seek back to mid-frame and sample canvas synchronously BEFORE WebGL buffer swap!
  const info = await page.evaluate((time) => {
    window.__hfThreeTime = time;
    window.dispatchEvent(new CustomEvent('hf-seek', { detail: { time } }));
    const out = { sfxEvents: Array.isArray(window.__sfxEvents) ? window.__sfxEvents : [], blank: false };
    const cv = document.querySelector('canvas');
    if (cv && cv.width > 0 && cv.height > 0) {
      try {
        const tmp = document.createElement('canvas');
        tmp.width = 24; tmp.height = 42;
        const g = tmp.getContext('2d');
        g.drawImage(cv, 0, 0, 24, 42);
        const d = g.getImageData(0, 0, 24, 42).data;
        let minV = 255, maxV = 0;
        for (let i = 0; i < d.length; i += 4) {
          const lum = (d[i] + d[i + 1] + d[i + 2]) / 3;
          if (lum < minV) minV = lum;
          if (lum > maxV) maxV = lum;
        }
        out.lumSpan = Math.round(maxV - minV);
        if (maxV - minV < 3 && maxV < 6) out.blank = true;
      } catch { /* ignore cross-origin */ }
    }
    return out;
  }, dur * 0.5);

  if (sfxOut && info.sfxEvents.length > 0) {
    fs.writeFileSync(sfxOut, JSON.stringify(info.sfxEvents, null, 2), 'utf-8');
  }
  if (info.blank) {
    console.warn('preflight warning: mid-frame canvas appears completely black (check lighting/camera/errors)');
  }
  if (occlusions.length > 0) {
    console.warn(`preflight warning: camera sightline occluded at ${occlusions.join(', ')}`);
  }
} finally {
  if (browser) await browser.close();
  server.close();
}

if (errors.length > 0) {
  console.error('preflight failed with browser errors:');
  for (const e of errors) console.error('  -', e);
  process.exit(1);
}
