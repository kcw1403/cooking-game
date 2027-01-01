#!/usr/bin/env node
/* 이미지 AI로 만든 원본(assets/raw/)을 게임용 그림(public/assets/images/)으로 바꿉니다.
   흰 배경 지우기 → 여백 자르기 → 크기 맞추기 → PNG·WebP로 줄여 저장 → 목록(manifest.js) 쓰기

   준비:  npm install
   실행:  npm run assets                 바뀐 것만
          npm run assets -- --force      모두 다시
          npm run assets -- char-rabbit  이름을 적은 것만
   파일 이름: <종류>-<영어 이름>.png  (종류: char 캐릭터, item 소품, icon 아이콘, bg 배경)
   그림마다 다르게 할 것은 assets/raw/options.json에 적음. 예: { "item-donut": { "holes": true }, "char-rabbit": { "white": 248 } } */
'use strict';
const fs = require('fs'), path = require('path'), sharp = require('sharp');

const args = process.argv.slice(2), flag = n => args.includes('--' + n);
const rootAt = args.indexOf('--root'), ROOT = rootAt >= 0 ? path.resolve(args[rootAt + 1]) : path.resolve(__dirname, '..');
const only = args.filter((a, i) => !a.startsWith('--') && (rootAt < 0 || i !== rootAt + 1));
const RAW = path.join(ROOT, 'assets/raw'), OUT = path.join(ROOT, 'public/assets/images');
// 종류마다 긴 변의 크기(px)와 용량 한도(KB, WebP). 배경은 1920x1080에 꽉 차게 자름
const TYPE = { char: { size: 512, max: 80 }, item: { size: 384, max: 50 }, icon: { size: 256, max: 25 }, bg: { w: 1920, h: 1080, max: 300 } };
const DEFAULT = { white: 238, holes: false, quality: 86 };   // white: 이 값보다 밝고 색이 없으면 배경으로 봄

/* 흰 배경 지우기. 가장자리에서 이어진 흰색만 지우므로 눈의 흰자나 이빨처럼 안쪽의 흰색은 남음 */
function cutout(px, w, h, { white, holes }) {
  const n = w * h, bg = new Uint8Array(n), stack = [], warn = [];
  const isWhite = i => { const r = px[i * 4], g = px[i * 4 + 1], b = px[i * 4 + 2]; return Math.min(r, g, b) >= white && Math.max(r, g, b) - Math.min(r, g, b) <= 10; };
  const flood = (seed, mark) => {
    let c = 0; stack.push(seed); bg[seed] = mark;
    while (stack.length) {
      const i = stack.pop(), x = i % w; c++;
      for (const j of [x > 0 ? i - 1 : -1, x < w - 1 ? i + 1 : -1, i - w, i + w]) if (j >= 0 && j < n && !bg[j] && isWhite(j)) { bg[j] = mark; stack.push(j); }
    }
    return c;
  };
  let edge = 0, rim = 0;
  const tryEdge = i => { rim++; if (bg[i] || isWhite(i)) { edge++; if (!bg[i]) flood(i, 1); } };
  for (let x = 0; x < w; x++) { tryEdge(x); tryEdge((h - 1) * w + x); }
  for (let y = 0; y < h; y++) { tryEdge(y * w); tryEdge(y * w + w - 1); }
  if (edge / rim < .9) warn.push(`가장자리의 ${Math.round(100 - edge / rim * 100)}%가 흰색이 아님: 배경이 흰색이 아니거나 그림이 화면 끝에서 잘렸습니다`);
  // 팔과 몸 사이, 도넛 구멍처럼 갇힌 흰색: holes가 true일 때만 지움
  let big = 0;
  for (let i = 0; i < n; i++) if (!bg[i] && isWhite(i)) { const c = flood(i, 2); if (c > n * .002) big++; }
  for (let i = 0; i < n; i++) if (bg[i] === 2) bg[i] = holes ? 1 : 0;
  if (big && !holes) warn.push(`안쪽에 갇힌 흰 곳이 ${big}군데 있습니다. 눈이나 이빨이면 그대로 두고, 뚫려야 하는 구멍이면 options.json에 "holes": true를 넣습니다`);

  // 가장자리 다듬기: 배경과 맞닿은 2px은 흰색이 섞여 있으므로, 안쪽 색을 기준으로 섞인 만큼 투명하게 하고 흰색을 빼 냄 (흰 테두리가 남지 않게)
  const dist = new Uint8Array(n).fill(9); let front = [];
  for (let i = 0; i < n; i++) if (bg[i]) { dist[i] = 0; front.push(i); }
  for (let d = 1; d <= 6; d++) { const next = []; for (const i of front) { const x = i % w; for (const j of [x > 0 ? i - 1 : -1, x < w - 1 ? i + 1 : -1, i - w, i + w]) if (j >= 0 && j < n && dist[j] === 9) { dist[j] = d; next.push(j); } } front = next; }
  const src = Uint8Array.from(px); let kept = 0;
  for (let i = 0; i < n; i++) {
    if (bg[i]) { px[i * 4] = px[i * 4 + 1] = px[i * 4 + 2] = px[i * 4 + 3] = 0; continue; }
    kept++; if (dist[i] > 2) continue;
    const x = i % w, y = (i - x) / w; let best = -1, bd = 99;
    for (let dy = -5; dy <= 5; dy++) for (let dx = -5; dx <= 5; dx++) {
      const X = x + dx, Y = y + dy; if (X < 0 || Y < 0 || X >= w || Y >= h) continue;
      const j = Y * w + X, q = dx * dx + dy * dy; if (!bg[j] && dist[j] > 2 && q < bd) { bd = q; best = j; }
    }
    if (best < 0) continue;
    let dot = 0, len = 0; for (let k = 0; k < 3; k++) { const f = 255 - src[best * 4 + k]; dot += (255 - src[i * 4 + k]) * f; len += f * f; }
    if (len < 900) continue;   // 안쪽도 거의 흰색이면 구별할 수 없어 그대로 둠
    const a = Math.max(0, Math.min(1, dot / len));
    if (a > .97) continue;
    for (let k = 0; k < 3; k++) px[i * 4 + k] = a < .04 ? src[best * 4 + k] : Math.max(0, Math.min(255, Math.round((src[i * 4 + k] - 255 * (1 - a)) / a)));
    px[i * 4 + 3] = Math.round(a * 255);
  }
  const fill = kept / n;
  if (fill < .05) warn.push('남은 그림이 5%도 안 됩니다. 흰 캐릭터까지 지워졌는지 확인하고, 그렇다면 options.json의 "white"를 248~252로 올립니다');
  return warn;
}

async function one(file) {
  const name = path.parse(file).name, type = name.split('-')[0], T = TYPE[type], opt = { ...DEFAULT, ...options[name] }, warn = [];
  const src = path.join(RAW, file), out = e => path.join(OUT, `${name}.${e}`);
  let img;
  if (type === 'bg') {
    const m = await sharp(src).metadata(); if (m.width < T.w) warn.push(`원본 너비가 ${m.width}px로 작아서 흐릴 수 있습니다 (${T.w}px 이상 권장)`);
    // crop: 쓸 부분만 [왼쪽, 위, 너비, 높이] (이때는 자른 모양 그대로 너비만 1920으로), blur: 살짝 흐리게
    img = opt.crop ? sharp(await sharp(src).rotate().extract({ left: opt.crop[0], top: opt.crop[1], width: opt.crop[2], height: opt.crop[3] }).png().toBuffer()).resize(T.w, null, { withoutEnlargement: true }) : sharp(src).rotate().resize(T.w, T.h, { fit: 'cover' });
    if (opt.blur) img = img.blur(opt.blur);
    img = img.removeAlpha();
  } else {
    const { data, info } = await sharp(src).rotate().ensureAlpha().raw().toBuffer({ resolveWithObject: true }), { width: w, height: h } = info;
    let clear = 0; for (let i = 3; i < data.length; i += 4) if (data[i] < 8) clear++;
    if (clear / (w * h) < .05) warn.push(...cutout(data, w, h, opt));   // 이미 투명 배경이면 지우지 않음
    // 여백 자르기: 조금이라도 보이는 픽셀의 범위
    let x0 = w, y0 = h, x1 = -1, y1 = -1;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (data[(y * w + x) * 4 + 3] > 12) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    if (x1 < 0) throw new Error('그림이 모두 지워졌습니다. 흰 그림이면 options.json의 "white"를 올립니다');
    const bw = x1 - x0 + 1, bh = y1 - y0 + 1; if (Math.max(bw, bh) < T.size) warn.push(`그림이 ${Math.max(bw, bh)}px로 작습니다. 키우지 않고 그대로 저장합니다 (${T.size}px 이상 권장)`);
    img = sharp(data, { raw: { width: w, height: h, channels: 4 } }).extract({ left: x0, top: y0, width: bw, height: bh }).resize(T.size, T.size, { fit: 'inside', withoutEnlargement: true });
  }
  const buf = await img.png().toBuffer(), size = await sharp(buf).metadata();
  await sharp(buf).webp({ quality: opt.quality, alphaQuality: 95, effort: 5 }).toFile(out('webp'));
  // PNG는 WebP를 못 쓰는 곳에 대비한 것. 배경은 PNG가 너무 커서 JPG로 저장
  const alt = type === 'bg' ? 'jpg' : 'png';
  if (alt === 'jpg') await sharp(buf).jpeg({ quality: 84, mozjpeg: true }).toFile(out('jpg')); else await sharp(buf).png({ palette: true, quality: 92, effort: 8 }).toFile(out('png'));
  const kb = e => Math.round(fs.statSync(out(e)).size / 102.4) / 10;
  if (kb('webp') > T.max) warn.push(`WebP가 ${kb('webp')}KB로 한도(${T.max}KB)를 넘습니다. options.json의 "quality"를 낮춥니다`);
  console.log(`✔ ${name}  ${size.width}x${size.height}  WebP ${kb('webp')}KB  ${alt.toUpperCase()} ${kb(alt)}KB`); warn.forEach(t => console.log('   ⚠ ' + t));
  return warn.length;
}

let options = {};
(async () => {
  fs.mkdirSync(RAW, { recursive: true }); fs.mkdirSync(OUT, { recursive: true });
  const of = path.join(RAW, 'options.json'); if (fs.existsSync(of)) options = JSON.parse(fs.readFileSync(of, 'utf8'));
  const all = fs.readdirSync(RAW).filter(f => /\.(png|jpe?g|webp)$/i.test(f)).sort(), good = all.filter(f => /^(char|item|icon|bg)-[a-z0-9]+(-[a-z0-9]+)*$/.test(path.parse(f).name));
  all.filter(f => !good.includes(f)).forEach(f => console.log(`✘ ${f}: 이름을 <종류>-<영어 이름>으로 바꿔 주세요 (예: char-rabbit.png, item-strawberry.png)`));
  const names = good.map(f => path.parse(f).name), twice = names.filter((n, i) => names.indexOf(n) !== i); if (twice.length) throw new Error('같은 이름의 원본이 둘 있습니다: ' + twice.join(', '));
  // 출처: SOURCES.md의 표에 이름과 라이선스가 있는지 확인
  const sf = path.join(RAW, 'SOURCES.md'), rows = (fs.existsSync(sf) ? fs.readFileSync(sf, 'utf8') : '').split('\n').filter(l => l.startsWith('|')).map(l => l.split('|').slice(1, -1).map(c => c.trim().replace(/`/g, '')));
  const noSource = names.filter(n => !rows.some(r => r[0] === n && r[1] && r[3]));
  let bad = all.length - good.length, did = 0, skipped = 0;
  for (const f of good) {
    const name = path.parse(f).name, dst = path.join(OUT, name + '.webp'), newest = Math.max(fs.statSync(path.join(RAW, f)).mtimeMs, fs.existsSync(of) ? fs.statSync(of).mtimeMs : 0);
    if (only.length && !only.includes(name)) continue;
    if (!only.length && !flag('force') && fs.existsSync(dst) && fs.statSync(dst).mtimeMs > newest) { skipped++; continue; }
    try { await one(f); did++; } catch (e) { bad++; console.log(`✘ ${f}: ${e.message}`); }
  }
  // 목록: 놀이 화면이 <script>로 읽음 (파일을 바로 열어도 되게 JSON 대신 js)
  const list = {};
  for (const f of fs.readdirSync(OUT).filter(f => f.endsWith('.webp')).sort()) { const n = path.parse(f).name, m = await sharp(path.join(OUT, f)).metadata(); list[n] = { type: n.split('-')[0], w: m.width, h: m.height, alt: n.startsWith('bg-') ? 'jpg' : 'png' }; }
  fs.writeFileSync(path.join(OUT, 'manifest.js'), `// scripts/process-assets.js가 만듭니다. 직접 고치지 않습니다.\nwindow.ASSETS = ${JSON.stringify(list, null, 2)};\n`);
  console.log(all.length ? `끝: 만듦 ${did}, 그대로 ${skipped}, 문제 ${bad} / 목록 ${Object.keys(list).length}개` : `assets/raw/에 그림이 없습니다. 이미지 AI로 만든 그림을 char-rabbit.png 같은 이름으로 넣고 다시 실행합니다.`);
  if (noSource.length) console.log(`⚠ 출처나 라이선스가 없습니다: ${noSource.join(', ')}\n  assets/raw/SOURCES.md에 적기 전에는 커밋하지 않습니다.`);
  if (bad || noSource.length) process.exitCode = 1;
})().catch(e => { console.error('✘ ' + e.message); process.exit(1); });
