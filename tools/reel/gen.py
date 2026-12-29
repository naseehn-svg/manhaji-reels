"""Generate reelNN.json + reelNN.html for parts 2-7 from the compact definitions in reels_data.py.

Usage: python3 gen.py [part ...]
"""
import json, re, sys

OPS = set('+−×=←')


def A(t=None, out=None, anim=None, on=None, pulse=None):
    s = ''
    if t: s += f' data-in="{t}"'
    if out: s += f' data-out="{out}"'
    if anim: s += f' data-anim="{anim}"'
    if on: s += f' data-on="{on}"'
    if pulse: s += f' data-pulse="{pulse}"'
    return s


def eq(*toks, t=None, out=None, sm=False):
    """Equation row, right-to-left. A token 'x^time' pops in at that time."""
    spans = ''
    for k in toks:
        tm = None
        if '^' in k: k, tm = k.split('^')
        if k.startswith('☐'):          # blank box, optionally filled in later: '☐٧^time'
            spans += f'<span class="bx"><b{A(tm, anim="pop") if tm else ""}>{k[1:]}</b></span>'
            continue
        spans += f'<span class="{"op" if k in OPS else ""}"{A(tm, anim="pop") if tm else ""}>{k}</span>'
    return f'<div class="eqn{" sm" if sm else ""}"{A(t, out, "pop" if t else None)}>{spans}</div>'


def cells(digs, on=None, t=None, out=None, pulse=None):
    on, pulse = on or {}, pulse or {}
    c = ''.join(f'<div class="cell"{A(on=on.get(i), pulse=pulse.get(i))}>{d}</div>' for i, d in enumerate(digs))
    return f'<div class="cells"{A(t, out, "pop" if t else None)}>{c}</div>'


def col(top, bot, op, res, times, t=None, out=None, marks=(), fill=None):
    """Column arithmetic. times: reveal time of each result digit, ones first.
    marks: (column from right, text, time, strike top digit?)."""
    n = max(len(top), len(bot), len(res))
    mk = {m[0]: m for m in marks}
    h = f'<div class="col" style="grid-template-columns:repeat({n + 1},auto)"{A(t, out, "pop" if t else None)}>'
    h += '<div class="d mk"></div>' + ''.join(
        f'<div class="d mk"{A(mk[r][2], anim="pop")}>{mk[r][1]}</div>' if r in mk else '<div class="d mk"></div>'
        for r in range(n - 1, -1, -1))
    h += '<div class="d"></div>'
    for i, ch in enumerate(top.rjust(n)):
        r = n - 1 - i
        h += f'<div class="d"{A(on=mk[r][2] + ":struck") if r in mk and mk[r][3] else ""}>{ch.strip()}</div>'
    h += f'<div class="d opc">{op}</div>'
    for ch in bot.rjust(n):
        h += (f'<div class="d q"><span{A(fill[1], anim="pop")}>{fill[0]}</span></div>' if ch == '?' else f'<div class="d">{ch.strip()}</div>')
    h += '<div class="d res"></div>'
    for i, ch in enumerate(res.rjust(n)):
        r = n - 1 - i
        h += f'<div class="d res"><span{A(times[r], anim="pop") if ch.strip() else ""}>{ch.strip()}</span></div>'
    return h + '</div>'


def ans(html, t, small='', cls=''):
    sm = f'<small>{small}</small>' if small else ''
    return f'<div class="answer {cls}"{A(t, anim="pop")}><svg><use href="#check"/></svg><span>{html}</span>{sm}</div>'


def stamp(ok, t, small=''):
    sm = f'<small>{small}</small>' if small else ''
    if ok: return f'<div class="answer txt"{A(t, anim="pop")}><svg><use href="#check"/></svg>صح{sm}</div>'
    return f'<div class="answer txt no"{A(t, anim="pop")}><svg><use href="#cross"/></svg>خطأ{sm}</div>'


def wrong(text, t, out=None, strike=None, fs=92):
    return f'<div class="wrong" style="font-size:{fs}px;justify-self:center"{A(t, out, "pop", on=(strike + ":x") if strike else None)}>{text}</div>'


def nums(items, cls='sm', gap=18, t=None, out=None, rtl=False):
    """items: (text, time, extra classes)"""
    c = ''.join(f'<div class="numcard {cls} {x[2] if len(x) > 2 else ""}"{A(x[1], anim="pop")}>{x[0]}</div>' for x in items)
    return f'<div class="row{"" if rtl else " ltr"}" style="gap:{gap}px"{A(t, out)}>{c}</div>'


def tag(text, t, cls='', out=None):
    return f'<div class="tag {cls}"{A(t, out, "pop")}>{text}</div>'


def emo(e, n, base, step=0.12, size=96, off=0.0, out=None):
    s = ''.join(f'<span{A(f"{base}+{off + step * i:.2f}", anim="pop")}>{e}</span>' for i in range(n))
    return f'<div class="emo" style="font-size:{size}px"{A(out=out)}>{s}</div>'


def grid(r, c, t, out=None):
    it = ''.join(f'<i class="r{y + 1}"></i>' for y in range(r) for _ in range(c))
    return f'<div class="grid" style="grid-template-columns:repeat({c},auto)"{A(t, out, "pop")}>{it}</div>'


def mc(opts, ok, t, tok, out=None, fs=44):
    """Vertical multiple-choice list; option `ok` turns green at time tok."""
    rows = ''.join(f'<div class="optl"{A(on=f"{tok}:ok") if i == ok else ""}><b>{"أبجد"[i]}</b><span>{o}</span></div>' for i, o in enumerate(opts))
    return f'<div class="optlist" style="font-size:{fs}px"{A(t, out)}>{rows}</div>'


def mc2(opts, ok, t, tok, out=None, fs=64):
    """2x2 grid for one-word options."""
    rows = ''.join(f'<div class="opt" style="font-size:{fs}px"{A(on=f"{tok}:ok") if i == ok else ""}><b>{"أبجد"[i]}</b>{o}</div>' for i, o in enumerate(opts))
    return f'<div class="opts"{A(t, out)}>{rows}</div>'


def parts(items, gap=26):
    """Labelled words in a row: (word, label, time, tag class)."""
    c = ''.join(f'<div class="chunk"{A(x[2], anim="pop")}><div class="numcard sm" style="direction:rtl;font-size:{x[4] if len(x) > 4 else 74}px">{x[0]}</div>'
                f'<div class="tag {x[3]}">{x[1]}</div></div>' for x in items)
    return f'<div class="row" style="gap:{gap}px;align-items:flex-start">{c}</div>'


def slot(*kids):
    return '<div class="slot" style="width:100%;justify-items:center">' + ''.join(kids) + '</div>'


def stack(*kids, t=None, out=None):
    return f'<div class="stack"{A(t, out)}>' + ''.join(kids) + '</div>'


def card(html, t, cls='note', out=None):
    return f'<div class="card {cls}"{A(t, out)}>{html}</div>'


TIMER = ('<div class="timer" data-timer="%s"><div class="dial"><svg viewBox="0 0 200 200"><circle cx="100" cy="100" r="80" fill="#fff" stroke="#F3D3E0" '
         'stroke-width="18"/><circle class="ring" cx="100" cy="100" r="80" fill="none" stroke="#D80263" stroke-width="18" stroke-linecap="round"/></svg>'
         '<div class="tnum">٢</div></div><span>جاوب قبل نجم!</span></div>')
SQUARES = ('<i style="left:70px;top:1540px;width:90px;height:90px;background:#A8C523"></i><i style="left:190px;top:1650px;width:60px;height:60px;background:#00A2D6"></i>'
           '<i style="left:860px;top:1560px;width:110px;height:110px;background:#7A1F8C"></i><i style="left:740px;top:1690px;width:70px;height:70px;background:#F7931E"></i>'
           '<i style="left:480px;top:1660px;width:50px;height:50px;background:#FFD23F"></i>')
AR = lambda n: str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def build(part, R):
    symbols = re.search(r'<svg width="0".*?</svg>', open('reel01.html', encoding='utf-8').read(), re.S).group(0)
    symbols = symbols.replace('</svg>', '  <symbol id="cross" viewBox="0 0 100 100"><circle cx="50" cy="50" r="46" fill="#fff"/>'
                              '<path d="M32 32l36 36M68 32L32 68" stroke="#E0263C" stroke-width="12" stroke-linecap="round"/></symbol>\n</svg>')
    beats = [{"id": "h1", "vo": R['hook_vo'], "gap": 0.45}]
    scenes, steps, score, qn = [], [], R['start'], 0
    for qi, q in enumerate(R['qs']):
        ids = [f"q{qi + 1}{chr(97 + k)}" for k in range(len(q['beats']))]
        sub = lambda s: re.sub(r'\$([a-z])', lambda m: ids[ord(m.group(1)) - 97], s)
        scored = q.get('score', True)
        for k, vo in enumerate(q['beats']):
            b = {"id": ids[k], "vo": vo}
            if k == 0 and q.get('trap'): b["sfx"] = "alert"
            if k == len(ids) - 1: b["gap"] = 0.55
            if scored and k == q.get('score_beat', len(ids) - 1): b["sfx"] = "ding"
            beats.append(b)
            if k == 0 and q.get('timer'): beats.append({"id": f"q{qi + 1}t", "timer": 2})
        if scored:
            score += q.get('marks', 1); qn += 1
            steps.append(f"{ids[q.get('score_beat', len(ids) - 1)]}:{score}")
        nxt = f"q{qi + 2}a" if qi + 1 < len(R['qs']) else "o1"
        chip = q.get('chip') or (f"السؤال {AR(qn)}" if not q.get('trap') else "انتبه… فخّ!")
        g = q.get('guide', [])
        bub = ''.join(f'<div class="bubble"{A(sub(tm), sub(g[i + 1][0]) if i + 1 < len(g) else None, "pop")}>{tx}</div>' for i, (tm, tx) in enumerate(g))
        guide = f'<div class="guide"{A(sub(g[0][0]))}><svg><use href="#star"/></svg><div class="slot">{bub}</div></div>' if g else ''
        scenes.append(f'''
  <section class="scene" data-in="{ids[0]}" data-out="{nxt}" data-anim="fade">
    <div class="qchip{' trap' if q.get('trap') else ''}" data-in="{ids[0]}" data-anim="pop">{chip}<small>{q.get('src', '')}</small></div>
    <div class="card qtext" data-in="{ids[0]}+0.2">{q['text']}</div>
    {sub(q['body'])}
    {guide}
    {TIMER % f"q{qi + 1}t" if q.get('timer') else ''}
  </section>''')
    beats += [{"id": "o1", "vo": R['o1'], "sfx": "tada", "gap": 0.5}, {"id": "o2", "vo": R['o2'], "gap": 1.0}]
    name = R.get('name', f"reel{part:02d}")
    series = R.get('series', 'تحدّي الـ٤٠ من ٤٠ · رياضيات ثالث ابتدائي')
    hookbub = R.get('hookbub', f"معنا الآن {AR(R['start'])} من ٤٠ … نكمل!")
    cfg = '{\n  "voice": "ar-SA-HamedNeural",\n  "rate": "%s",\n  "gap": 0.22,\n  "scenes": [\n' + ',\n'.join(
        '    ' + json.dumps(b, ensure_ascii=False) for b in beats) + '\n  ]\n}\n'
    cfg = cfg % R.get('rate', '+18%')
    open(name + '.json', 'w', encoding='utf-8').write(cfg)
    q1 = "q1a"
    html = f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<title>تحدّي الـ٤٠ من ٤٠ — الجزء {AR(part)}</title>
<link rel="stylesheet" href="reel.css">
</head>
<body>
<!-- generated by gen.py from reels_data.py — edit those, not this file -->
{symbols}
<div id="stage">
  <div class="pinkbg" data-out="{q1}" data-anim="fade">{SQUARES}</div>
  <div class="pinkbg" data-in="o1" data-anim="fade">{SQUARES}</div>
  <img id="logo" src="assets/logo.png" alt="منهجي">
  <div id="series"><span>{series}</span></div>
  <div id="counter" data-in="{q1}" data-out="o1" data-anim="fade" data-start="{R['start']}" data-steps="{' '.join(steps)}">
    <div class="pill"><svg><use href="#star"/></svg><span dir="rtl"><span class="num">٠</span> من ٤٠</span></div>
    <div class="track"><div class="fill"></div></div>
  </div>

  <section class="scene mid white" data-out="{q1}" data-anim="fade" style="gap:30px">
    <div class="partchip" data-in="h1" data-anim="pop">الجزء {AR(part)} من {R.get('parts', '٧')}</div>
    <svg class="star" style="width:330px;height:330px" data-in="h1+0.1" data-anim="pop" data-pulse="h1+1.2"><use href="#star"/></svg>
    <div class="h1 yellow" data-in="h1+0.3">{R['title']}</div>
    <div class="h2" data-in="h1+0.7">{R['hook']}</div>
    <div class="bubble" data-in="h1+1.2" data-anim="pop" style="font-size:54px">{hookbub}</div>
  </section>
{''.join(scenes)}

  <section class="scene mid white" data-in="o1" data-anim="fade" style="gap:28px">
    <div class="row ltr" data-in="o1" data-anim="pop" style="gap:10px">
      <svg style="width:220px;height:220px" data-pulse="o1+0.3"><use href="#star"/></svg><div class="score yellow" style="font-size:180px" dir="rtl">{AR(score)}<small>من</small>٤٠</div>
    </div>
    <div class="h2" data-in="o1+0.4">{R['pocket']}</div>
    <div class="gold" data-in="o1@0.35" data-anim="pop"><small>حيلة اليوم</small><div>{R['trick']}</div></div>
    {R['outro']}
  </section>
</div>
<script src="engine.js"></script>
</body>
</html>
'''
    open(name + '.html', 'w', encoding='utf-8').write(html)
    print(name, 'beats', len(beats), 'score', R['start'], '->', score)


if __name__ == '__main__':
    import importlib
    mod = 'reels_data'
    if len(sys.argv) > 1 and not sys.argv[1].isdigit(): mod = sys.argv.pop(1)
    REELS = importlib.import_module(mod).REELS
    for p in ([int(x) for x in sys.argv[1:]] or sorted(REELS)):
        build(p, REELS[p])
