// Render a reel page to mp4. Usage: node render.mjs reel01.html build/reel01 out.mp4 [stillTime ...]
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const { chromium } = createRequire(import.meta.url)('playwright');   // pre-installed globally
const [html, dir, out, ...stills] = process.argv.slice(2);
const FPS = 30, WORKERS = 4;
const T = JSON.parse(fs.readFileSync(path.join(dir, 'timings.json'), 'utf8'));
const frames = Math.round(T._total * FPS);
const url = 'file://' + path.resolve(html);
const browser = await chromium.launch();

async function open() {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('pageerror', (e) => { console.error('page error:', e.message); process.exit(1); });
  await page.goto(url);
  await page.evaluate(async (t) => { await document.fonts.ready; window.setup(t); }, T);
  return page;
}

if (stills.length) {            // preview mode: write PNG stills only
  const page = await open();
  for (const s of stills) {
    const m = s.match(/^([a-z]\w*)([+-][\d.]+)?$/);   // beat+sec, or absolute seconds
    const t = m && T[m[1]] ? T[m[1]].s + parseFloat(m[2] || 0) : parseFloat(s);
    await page.evaluate((x) => window.seek(x), t);
    await page.screenshot({ path: path.join(dir, `still_${s.replace(/[^\w.]/g, '_')}.png`) });
  }
  await browser.close();
  process.exit(0);
}

const per = Math.ceil(frames / WORKERS);
const parts = await Promise.all([...Array(WORKERS).keys()].map(async (w) => {
  const page = await open();
  const part = path.join(dir, `part${w}.mp4`);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', part], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise((res, rej) => ff.on('close', (c) => (c ? rej(new Error('ffmpeg ' + c)) : res())));
  for (let f = w * per; f < Math.min(frames, (w + 1) * per); f++) {
    await page.evaluate((x) => window.seek(x), f / FPS);
    const buf = await page.screenshot({ type: 'jpeg', quality: 95 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await done;
  return part;
}));
await browser.close();

const list = path.join(dir, 'parts.txt');
fs.writeFileSync(list, parts.map((p) => `file '${path.resolve(p)}'`).join('\n'));
const mux = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list, '-i', path.join(dir, 'audio.wav'),
  '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], { stdio: 'inherit' });
mux.on('close', (c) => { console.log(c ? 'mux failed' : `wrote ${out} (${frames} frames)`); process.exit(c); });
