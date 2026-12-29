// Tiny deterministic timeline: every element's state is a pure function of time,
// so frames can be rendered one by one with window.seek(t).
//
//  data-in="beat[+sec]"   element enters at that time      data-out="beat[+sec]"  leaves
//  data-anim="up|pop|fade|left|right"                      data-pulse="beat[+sec]" quick bump
//  data-on="beat[+sec]:class ..."  adds a class from that time on
//  data-timer="beat"      countdown ring shown during that beat
//  #counter[data-steps="beat:1 beat:2"]  score value
(() => {
  let T = {};
  const at = (expr) => {
    const m = expr.trim().match(/^(\w+)(?:([+-][\d.]+)|@([\d.]+))?$/);   // beat, beat+sec, beat@fraction
    if (!m || !T[m[1]]) throw new Error('bad time ' + expr);
    const b = T[m[1]];
    return b.s + (m[2] ? parseFloat(m[2]) : m[3] ? parseFloat(m[3]) * (b.e - b.s) : 0);
  };
  const clamp = (x) => Math.max(0, Math.min(1, x));
  const outCubic = (p) => 1 - Math.pow(1 - p, 3);
  const outBack = (p) => { const c = 1.70158; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); };
  const AR = (n) => String(n).replace(/\d/g, (d) => '٠١٢٣٤٥٦٧٨٩'[d]);
  let items = [], ons = [], timers = [], counter = null;

  window.setup = (timings) => {
    T = timings;
    items = [...document.querySelectorAll('[data-in],[data-out],[data-pulse]')].map((el) => ({
      el, anim: el.dataset.anim || 'up',
      tin: el.dataset.in ? at(el.dataset.in) : -1,
      tout: el.dataset.out ? at(el.dataset.out) : Infinity,
      pulse: el.dataset.pulse ? el.dataset.pulse.split(/\s+/).map(at) : [],
    }));
    ons = [...document.querySelectorAll('[data-on]')].flatMap((el) =>
      el.dataset.on.trim().split(/\s+/).map((s) => { const [b, c] = s.split(':'); return { el, t: at(b), c }; }));
    timers = [...document.querySelectorAll('[data-timer]')].map((el) => ({ el, b: T[el.dataset.timer] }));
    const c = document.getElementById('counter');
    if (c) counter = { el: c, num: c.querySelector('.num'), bar: c.querySelector('.fill'),
      steps: c.dataset.steps.trim().split(/\s+/).map((s) => { const [b, v] = s.split(':'); return { t: at(b), v: +v }; }) };
  };

  window.seek = (t) => {
    for (const it of items) {
      const pin = clamp((t - it.tin) / 0.45), pout = clamp((t - it.tout) / 0.3);
      let o = (it.tin < 0 ? 1 : outCubic(pin)) * (1 - pout), tr = '';
      const e = it.anim === 'pop' ? outBack(pin) : outCubic(pin);
      if (it.tin >= 0) {
        if (it.anim === 'up') tr = `translateY(${(1 - e) * 60}px)`;
        else if (it.anim === 'pop') tr = `scale(${0.4 + 0.6 * e})`;
        else if (it.anim === 'left') tr = `translateX(${(1 - e) * -120}px)`;
        else if (it.anim === 'right') tr = `translateX(${(1 - e) * 120}px)`;
      }
      for (const p of it.pulse) {
        const q = (t - p) / 0.5;
        if (q > 0 && q < 1) tr += ` scale(${1 + 0.22 * Math.sin(Math.PI * q)})`;
      }
      it.el.style.opacity = o.toFixed(3);
      it.el.style.transform = tr;
      it.el.style.visibility = o <= 0.001 ? 'hidden' : 'visible';
    }
    for (const o of ons) o.el.classList.toggle(o.c, t >= o.t);
    for (const tm of timers) {
      const p = (t - tm.b.s) / (tm.b.e - tm.b.s), on = p >= 0 && p < 1;
      tm.el.style.visibility = on ? 'visible' : 'hidden';
      if (on) {
        tm.el.querySelector('.tnum').textContent = AR(Math.ceil((1 - p) * (tm.b.e - tm.b.s)));
        tm.el.querySelector('.ring').style.strokeDashoffset = (p * 502).toFixed(1);
      }
    }
    if (counter) {
      let v = +(counter.el.dataset.start || 0), last = -9;
      for (const s of counter.steps) if (t >= s.t) { v = s.v; last = s.t; }
      counter.num.textContent = AR(v);
      counter.bar.style.width = (v / 40 * 100) + '%';
      const q = (t - last) / 0.5;
      counter.el.querySelector('.pill').style.transform = q > 0 && q < 1 ? `scale(${1 + 0.25 * Math.sin(Math.PI * q)})` : '';
    }
  };
})();
