/* 홈 화면 아이콘 만들기: 한글 놀이터의 들판과 동물 친구 그림으로 public/icons/에 PNG를 만듭니다.
   실행 (저장소 폴더에서, Playwright 필요): node tools/make-icons.js [동물 이름, 처음 값 rabbit] */
const { chromium } = require('playwright'), path = require('path'), root = path.resolve(__dirname, '..');
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 512, height: 512 } });
  await p.goto('file://' + path.join(root, 'hangul.html'));
  // safe: 안드로이드가 동그랗게 잘라도 얼굴이 남게 조금 작게 그림
  const draw = (who, safe) => {
    const face = ANIMAL.guestSVG(who, '', '-8 -34 136 142').replace('<svg ', '<svg style="position:absolute;left:0;bottom:0;width:100%;height:100%;overflow:visible" ');
    const field = $('field').querySelector('svg').outerHTML.replace('<svg ', '<svg style="position:absolute;left:-30%;bottom:-8%;width:160%;height:118%" ');
    const k = safe ? 66 : 84;
    const d = document.createElement('div'); d.id = 'icon'; d.style.cssText = 'position:fixed;inset:0;z-index:99;overflow:hidden;background:#aee6ff';
    d.innerHTML = field + `<div class="pal happy" style="position:absolute;left:${(100 - k) / 2}%;bottom:${safe ? 10 : 0}%;width:${k}%;height:${k * 1.04}%;filter:drop-shadow(0 6px 10px rgba(40,70,30,.25))">${face}</div>`;
    document.body.append(d);
  };
  const who = process.argv[2] || 'rabbit';
  for (const [name, size, safe] of [['icon-512', 512, 0], ['icon-192', 192, 0], ['apple-180', 180, 0], ['mask-512', 512, 1]]) {
    await p.reload(); await p.evaluate(([f, w, s]) => eval('(' + f + ')')(w, s), [draw.toString(), who, safe]);
    const buf = await p.screenshot(), q = await b.newPage({ viewport: { width: size, height: size } });
    await q.setContent(`<body style="margin:0"><img style="display:block;width:${size}px;height:${size}px" src="data:image/png;base64,${buf.toString('base64')}">`); await q.waitForTimeout(150);
    await q.screenshot({ path: path.join(root, 'public/icons', name + '.png') }); await q.close();
  }
  await b.close(); console.log('public/icons/에 아이콘 4개를 만들었습니다.');
})();
