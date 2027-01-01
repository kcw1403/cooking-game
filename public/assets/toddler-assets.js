/* PNG/WebP 에셋을 화면에 놓고, 누르면 젤리처럼 튕기며 소리가 나게 함 (유아용)
   먼저 images/manifest.js를 불러온 뒤 이 파일을 불러옵니다. 사용법: .claude/skills/toddler-game-assets/SKILL.md */
window.ToddlerAssets = (() => {
  'use strict';
  const BASE = new URL('images/', document.currentScript.src).href, HIT = 1.2, MIN = 80;   // 터치 영역: 그림보다 20% 넓게, 최소 80px
  const info = name => { const a = (window.ASSETS || {})[name]; if (!a) throw new Error('목록에 없는 에셋: ' + name + ' (npm run assets를 실행했는지 확인)'); return a; };
  // size는 긴 변의 길이. 그림은 여백을 잘라 두었으므로 w, h가 실제 물건의 크기
  const box = (name, size) => { const { w, h } = info(name), k = size / Math.max(w, h); return { w: w * k, h: h * k, hw: Math.max(MIN, w * k * HIT), hh: Math.max(MIN, h * k * HIT) }; };

  const css = document.createElement('style');
  css.textContent = `
    .ta { display: inline-flex; align-items: center; justify-content: center; padding: 0; border: 0; background: none; cursor: pointer; touch-action: manipulation; -webkit-tap-highlight-color: transparent; }
    .ta > span, .ta i, .ta img { display: block; } .ta i { transform-origin: 50% 100%; } .ta img { width: 100%; height: 100%; pointer-events: none; -webkit-user-drag: none; }
    .ta .breathe { animation: ta-breathe 3s ease-in-out infinite; } .ta .float { animation: ta-float 3.4s ease-in-out infinite; }
    @keyframes ta-breathe { 50% { transform: scale(1.025, .975); } } @keyframes ta-float { 50% { transform: translateY(-5%); } }
    @media (prefers-reduced-motion: reduce) { .ta .breathe, .ta .float { animation: none; } }`;
  document.head.appendChild(css);

  /* ---------- 소리: 파일 없이 만듦 ---------- */
  let ctx = null, muted = false;
  function unlock() { try { ctx = ctx || new (window.AudioContext || window.webkitAudioContext)(); if (ctx.state !== 'running') ctx.resume(); } catch (e) { ctx = null; } return ctx; }
  ['pointerdown', 'pointerup', 'touchend', 'keydown'].forEach(t => document.addEventListener(t, unlock, { capture: true, passive: true }));
  function note(from, to, at, dur, vol, type = 'sine') {
    const t = ctx.currentTime + at, o = ctx.createOscillator(), g = ctx.createGain(); o.type = type;
    o.frequency.setValueAtTime(from, t); o.frequency.exponentialRampToValueAtTime(to, t + dur * .6);
    g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + .015); g.gain.exponentialRampToValueAtTime(.0001, t + dur);
    o.connect(g); g.connect(ctx.destination); o.start(t); o.stop(t + dur + .03);
  }
  const SOUND = {
    jelly: () => { note(300, 720, 0, .13, .2); note(560, 380, .11, .2, .12); },                                          // 말랑 '뽀용'
    good: () => [523.25, 659.25, 783.99].forEach((f, i) => note(f, f, i * .12, i === 2 ? .6 : .3, .17, 'triangle')),     // 도-미-솔
    retry: () => { note(392, 392, 0, .22, .12); note(330, 330, .16, .32, .12); },
  };
  const sound = name => { if (!muted && SOUND[name] && unlock()) SOUND[name](); };

  /* ---------- 젤리 바운스 ---------- */
  const JELLY = [[0, 1, 1], [.18, 1.18, .84], [.42, .9, 1.15], [.64, 1.07, .95], [.82, .98, 1.02], [1, 1, 1]], MS = 520;   // [때, 가로, 세로]
  const jelly = el => { el.getAnimations().filter(a => a.id === 'jelly').forEach(a => a.cancel()); const a = el.animate(JELLY.map(([offset, x, y]) => ({ offset, transform: `scale(${x}, ${y})` })), { duration: MS, easing: 'ease-in-out' }); a.id = 'jelly'; };

  /* ---------- HTML: 버튼으로 만들기 ---------- */
  function create(name, { size = 160, label = name, idle = 'breathe', tap = 'jelly', onTap } = {}) {
    const b = document.createElement('button'), s = box(name, size); b.type = 'button'; b.className = 'ta'; b.dataset.asset = name; b.setAttribute('aria-label', label);
    b.style.width = s.hw + 'px'; b.style.height = s.hh + 'px';
    b.innerHTML = `<span style="width:${s.w}px;height:${s.h}px"><i class="${idle}" style="width:100%;height:100%;animation-delay:${(-Math.random() * 3).toFixed(2)}s"><img alt="" draggable="false" decoding="async"></i></span>`;
    const img = b.querySelector('img'), pop = b.firstChild; pop.style.transformOrigin = '50% 100%';
    img.onerror = () => { img.onerror = null; img.src = `${BASE}${name}.${info(name).alt}`; };   // WebP를 못 읽으면 PNG로
    img.src = `${BASE}${name}.webp`;
    const go = () => { jelly(pop); sound(tap); if (onTap) onTap(b); };
    b.addEventListener('pointerdown', go);
    b.addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && !e.repeat) { e.preventDefault(); go(); } });
    return b;
  }

  /* ---------- Canvas: 그리고 눌렸는지 알아내기 ---------- */
  const cache = {};
  const load = name => cache[name] = cache[name] || new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => { if (/\.webp$/.test(i.src)) i.src = `${BASE}${name}.${info(name).alt}`; else no(new Error('못 읽음: ' + name)); }; i.src = `${BASE}${name}.webp`; });
  async function sprite(name, { x, y, size = 160, tap = 'jelly', onTap } = {}) {   // (x, y)는 그림 가운데
    const img = await load(name), s = box(name, size); let t0 = -1e9;
    return {
      x, y, name,
      draw(c, now = performance.now()) {
        const k = (now - t0) / MS; let sx = 1, sy = 1;
        if (k >= 0 && k < 1) { const i = JELLY.findIndex(j => j[0] > k), [a, ax, ay] = JELLY[i - 1], [b, bx, by] = JELLY[i], p = (1 - Math.cos((k - a) / (b - a) * Math.PI)) / 2; sx = ax + (bx - ax) * p; sy = ay + (by - ay) * p; }
        else { const w = Math.sin(now / 480) * .015; sx = 1 + w; sy = 1 - w; }   // 숨쉬기
        c.save(); c.translate(this.x, this.y + s.h / 2); c.scale(sx, sy); c.drawImage(img, -s.w / 2, -s.h, s.w, s.h); c.restore();
      },
      hit(px, py) { return Math.abs(px - this.x) <= s.hw / 2 && Math.abs(py - this.y) <= s.hh / 2; },
      tap() { t0 = performance.now(); sound(tap); if (onTap) onTap(this); },
    };
  }
  // 캔버스를 누르면 맨 위에 그린 것부터 찾아 반응시킴. CSS로 크기를 바꾼 캔버스에서도 맞음
  function listen(canvas, sprites, unit = canvas.width) {
    canvas.style.touchAction = 'manipulation';
    canvas.addEventListener('pointerdown', e => { const r = canvas.getBoundingClientRect(), k = unit / r.width, s = [...sprites].reverse().find(s => s.hit((e.clientX - r.left) * k, (e.clientY - r.top) * k)); if (s) s.tap(); });
  }
  return { create, sprite, listen, load, box, jelly, sound, mute: on => { muted = on; } };
})();
