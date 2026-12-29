# reel builder

Builds the «تحدّي الـ٤٠ من ٤٠» reels: narration (edge-tts) → beat timings → HTML scenes → 1080×1920 mp4.

```bash
cd tools/reel && npm install && pip install edge-tts numpy
python3 build.py reel01.json build/reel01          # narration + sfx + timings.json
node render.mjs reel01.html build/reel01 x q1d+2   # preview still(s) into build/reel01/
node render.mjs reel01.html build/reel01 ../../v50.mp4
```

- `reelNN.json` — narration, one entry per beat (`vo` text, or `timer` seconds, optional `sfx`).
- `reelNN.html` — scenes; elements are timed against beats with `data-in`, `data-out`, `data-on`, `data-pulse` (see `engine.js`).
- `reel.css`, `engine.js`, `assets/logo.png` — shared look and timeline engine.
- Needs Playwright with Chromium and ffmpeg. Behind a TLS-inspecting proxy, set `SSL_CERT_FILE` for `build.py`.
