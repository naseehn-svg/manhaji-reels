"""Preview contact sheet: one still near the end of each beat group. Usage: python3 sheet.py 2"""
import json, subprocess, sys, glob, os
from PIL import Image
name = sys.argv[1] if not sys.argv[1].isdigit() else f'reel{int(sys.argv[1]):02d}'; d = f'build/{name}'
t = json.load(open(d + '/timings.json'))
for f in glob.glob(d + '/still_*.png'): os.remove(f)
keys = [k for k in t if k != '_total' and not k.endswith('t')]
want = sys.argv[2:] or keys
times = [round(t[k]['e'] - 0.25, 2) for k in want]
subprocess.run(['node', 'render.mjs', name + '.html', d, 'x'] + [str(x) for x in times], check=True)
W, H, C = 270, 480, 8
rows = (len(times) + C - 1) // C
sh = Image.new('RGB', (W * C, H * rows), 'white')
for i, x in enumerate(times):
    sh.paste(Image.open(f"{d}/still_{x}.png").resize((W, H)), ((i % C) * W, (i // C) * H))
sh.save(d + '/sheet.jpg', quality=85)
