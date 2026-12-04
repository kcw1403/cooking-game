// coloring.html 의 그림 도우미 함수 원문 (PICS 항목 코드가 이 함수를 씁니다)
/* ================= 그림 =================
   그림판 크기 400×300. regions: 칠할 수 있는 칸(뒤에 있는 칸부터 앞에 있는 칸 순서). 앞 칸이 뒤 칸을 가립니다.
   details: 칸 위에 그리는 눈·입 같은 선과 점 (칠하지 않음). {d, fill} 은 채운 점, {d} 는 선.
   새 그림을 넣을 때는 .claude/skills/svg-3d-style 의 "색칠 그림" 규칙을 따릅니다. */
const E = (cx, cy, rx, ry) => `M${cx - rx} ${cy}a${rx} ${ry} 0 1 0 ${rx * 2} 0a${rx} ${ry} 0 1 0 ${-rx * 2} 0Z`;   // 타원
const EYE = (x, y, r = 7) => [{ d: E(x, y, r, r), fill: '#3a2a20' }, { d: E(x - r * .35, y - r * .4, r * .35, r * .35), fill: '#fff' }];
// 아래 도우미는 절대 좌표 "x y" 쌍만 쓰는 경로(M L Q C Z)에만 씁니다. E()로 만든 타원에는 MX·TX를 쓰지 않습니다.
const ER = (cx, cy, rx, ry) => `M${cx - rx} ${cy}a${rx} ${ry} 0 1 1 ${rx * 2} 0a${rx} ${ry} 0 1 1 ${-rx * 2} 0Z`;   // 거꾸로 도는 타원: E()에 이어 붙이면 구멍
const RR = (x, y, w, h, r) => `M${x + r} ${y}L${x + w - r} ${y}Q${x + w} ${y} ${x + w} ${y + r}L${x + w} ${y + h - r}Q${x + w} ${y + h} ${x + w - r} ${y + h}L${x + r} ${y + h}Q${x} ${y + h} ${x} ${y + h - r}L${x} ${y + r}Q${x} ${y} ${x + r} ${y}Z`; // 둥근 네모
const PAIR = /(-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?)/g;
const MX = d => d.replace(PAIR, (m, x, y) => `${400 - x} ${y}`);                        // 좌우 뒤집기 (그림판 가운데 기준)
const TX = (d, dx, dy = 0) => d.replace(PAIR, (m, x, y) => `${+x + dx} ${+y + dy}`);    // 옮기기
const f1 = v => +v.toFixed(1);
const STAR = (cx, cy, ro, ri, n = 5) => Array.from({ length: n * 2 }, (_, k) => { const r = k % 2 ? ri : ro, a = -Math.PI / 2 + k * Math.PI / n; return `${k ? 'L' : 'M'}${f1(cx + r * Math.cos(a))} ${f1(cy + r * Math.sin(a))}`; }).join('') + 'Z';
const PETAL = (cx, cy, deg, r0, r1, w) => {   // 꽃잎·날개 모양 (deg 방향으로 r0에서 r1까지)
  const c = Math.cos(deg * Math.PI / 180), s = Math.sin(deg * Math.PI / 180), p = (t, o) => `${f1(cx + c * t - s * o)} ${f1(cy + s * t + c * o)}`;
  return `M${p(r0, 0)}C${p(r0 + (r1 - r0) * .15, w)} ${p(r1, w * .9)} ${p(r1, 0)}C${p(r1, -w * .9)} ${p(r0 + (r1 - r0) * .15, -w)} ${p(r0, 0)}Z`;
};
const RAY = (cx, cy, r1, r2, deg, w) => { const p = (r, a) => `${f1(cx + r * Math.cos(a * Math.PI / 180))} ${f1(cy + r * Math.sin(a * Math.PI / 180))}`; return `M${p(r1, deg - w)}L${p(r2, deg)}L${p(r1, deg + w)}Z`; };
const SCALLOP = (cx, cy, r, b, n) => {        // 꽃 테두리처럼 물결진 동그라미 (사자 갈기)
  let d = ''; for (let i = 0; i <= n; i++) {
    const a = i / n * 2 * Math.PI - Math.PI / 2, x = f1(cx + r * Math.cos(a)), y = f1(cy + r * Math.sin(a));
    if (!i) d += `M${x} ${y}`; else { const m = (i - .5) / n * 2 * Math.PI - Math.PI / 2; d += `Q${f1(cx + (r + b) * Math.cos(m))} ${f1(cy + (r + b) * Math.sin(m))} ${x} ${y}`; }
  } return d + 'Z';
};
const SPARK = (cx, cy, r) => { const q = r * .2; return `M${cx} ${cy - r}Q${cx + q} ${cy - q} ${cx + r} ${cy}Q${cx + q} ${cy + q} ${cx} ${cy + r}Q${cx - q} ${cy + q} ${cx - r} ${cy}Q${cx - q} ${cy - q} ${cx} ${cy - r}Z`; };
const HEART = (cx, cy, s) => `M${cx} ${cy + s * .9}C${cx - s * 1.4} ${cy} ${cx - s * .8} ${cy - s * 1.1} ${cx} ${cy - s * .35}C${cx + s * .8} ${cy - s * 1.1} ${cx + s * 1.4} ${cy} ${cx} ${cy + s * .9}Z`;
const DROP = (x, y) => `M${x} ${y}C${x + 6} ${y + 10} ${x + 14} ${y + 18} ${x + 14} ${y + 28}C${x + 14} ${y + 40} ${x - 14} ${y + 40} ${x - 14} ${y + 28}C${x - 14} ${y + 18} ${x - 6} ${y + 10} ${x} ${y}Z`;
const CLOUD = (x, y) => TX('M0 43Q-2 18 25 20Q32 0 58 6Q82 0 88 24Q110 26 106 48Q100 60 80 58L18 60Q0 58 0 43Z', x, y);   // 너비 110, 높이 60
const GROUND = (y = 270) => `M0 ${y}Q100 ${y - 14} 200 ${y - 4}Q300 ${y + 6} 400 ${y - 8}L400 300L0 300Z`;
const TIP = (ax, ay, tx, ty, bx, by, k = .3) => `M${ax} ${ay}L${f1(tx + (ax - tx) * k)} ${f1(ty + (ay - ty) * k)}Q${tx} ${ty} ${f1(tx + (bx - tx) * k)} ${f1(ty + (by - ty) * k)}L${bx} ${by}Z`;   // 끝이 둥근 세모 (a·b 밑동, t 끝)
const RSTAR = (cx, cy, ro, ri, n = 5, k = .22, a0 = -90) => {   // 끝이 둥근 별
  const P = Array.from({ length: n * 2 }, (_, i) => { const r = i % 2 ? ri : ro, a = (a0 + i * 180 / n) * Math.PI / 180; return [cx + r * Math.cos(a), cy + r * Math.sin(a)]; });
  const L = (p, q, t) => `${f1(p[0] + (q[0] - p[0]) * t)} ${f1(p[1] + (q[1] - p[1]) * t)}`;
  let d = ''; for (let i = 0; i < n * 2; i += 2) { const o = P[i], a = P[(i + n * 2 - 1) % (n * 2)], b = P[i + 1]; d += `${i ? 'L' : 'M'}${L(o, a, k)}Q${f1(o[0])} ${f1(o[1])} ${L(o, b, k)}L${f1(b[0])} ${f1(b[1])}`; }
  return d + 'Z';
};
// 수박 왼쪽 반쪽: 껍질, 흰 속, 빨간 속 (오른쪽 반쪽은 MX로 뒤집어 씀)
const WM_HALF = ['M30 106L192 106L192 266C104 266 30 196 30 106Z', 'M44 106L192 106L192 252C114 252 44 188 44 106Z', 'M58 106L192 106L192 238C122 238 58 180 58 106Z'];
// 딸기 한 알 (딸기, 꼭지, 잎, 반짝이)
const SB = ['M200 266C150 250 96 190 100 130C104 96 150 84 200 96C250 84 296 96 300 130C304 190 250 250 200 266Z', 'M190 78L193 42Q200 30 207 42L210 78Z',
  'M138 100C150 70 170 70 180 84C186 60 214 60 220 84C230 70 250 70 262 100C240 114 220 102 200 112C180 102 160 114 138 100Z',
  'M138 142C138 126 150 118 158 122C152 134 150 146 148 158C142 158 138 152 138 142Z'];
// 우산 천 왼쪽 두 조각 (오른쪽 두 조각은 MX로 뒤집어 씀)
const UMB = ['M200 40Q90 50 40 150Q80 130 120 150Q140 80 200 40Z', 'M200 40Q140 80 120 150Q160 130 200 150Z'];
// 양말 몸통, 발끝 (뒤 양말은 TX로 옮겨 씀)
const SOCK = 'M120 40L180 40L180 180Q180 220 220 230L250 236Q276 244 270 268Q264 286 236 282L150 270Q120 262 120 220Z';
const SOCK_TOE = 'M236 236Q276 244 270 268Q264 286 236 282Q222 260 236 236Z';
// 회전목마 말 머리 (목, 귀 포함)
const CAR_HORSE = 'M104 204Q90 178 88 160L76 166Q66 162 70 150L86 134L96 118L104 132Q122 140 124 160L126 200Z';
// 장화 몸통
const BOOT = 'M130 50L210 50L210 220L280 230Q310 236 310 262L310 280L130 280Z';
// 장갑 한 짝: 엄지, 손, 목, 하트 (다른 짝은 MX)
const MITTEN = ['M112 172Q70 164 72 132Q80 110 112 130Z', 'M110 260L110 140Q110 80 160 80Q210 80 210 140L210 260Z', RR(104, 236, 112, 40, 10), HEART(160, 168, 20)];
const SB_SEEDS = [[176, 136], [224, 136], [200, 156], [160, 180], [240, 180], [200, 196], [176, 220], [224, 220], [264, 146], [136, 196]];
// 동물 그림 공용 뼈대 ("부드러운 기하": 큰 머리 + 서양배 모양 몸 + 둥근 앞발, 바닥선 y=288, 가운데 x=200)
const PEAR = (top, w, bot = 288) => `M200 ${top}C${200 - w * .66} ${top} ${200 - w} ${top + 48} ${200 - w * .95} ${bot - 40}C${200 - w * .92} ${bot - 12} ${200 - w * .55} ${bot} 200 ${bot}C${200 + w * .55} ${bot} ${200 + w * .92} ${bot - 12} ${200 + w * .95} ${bot - 40}C${200 + w} ${top + 48} ${200 + w * .66} ${top} 200 ${top}Z`;   // 몸
const HEAD = (top, bot, w) => { const m = (top + bot) / 2 + 4; return `M200 ${top}C${200 - w * .72} ${top} ${200 - w} ${m - 42} ${200 - w * .98} ${m}C${200 - w * .95} ${bot - 22} ${200 - w * .54} ${bot} 200 ${bot}C${200 + w * .54} ${bot} ${200 + w * .95} ${bot - 22} ${200 + w * .98} ${m}C${200 + w} ${m - 42} ${200 + w * .72} ${top} 200 ${top}Z`; };   // 머리
const MUZ = (cy, w, h) => `M200 ${cy - h}C${200 + w * .65} ${cy - h} ${200 + w} ${cy - h * .5} ${200 + w} ${cy}C${200 + w} ${cy + h * .6} ${200 + w * .55} ${cy + h} 200 ${cy + h}C${200 - w * .55} ${cy + h} ${200 - w} ${cy + h * .6} ${200 - w} ${cy}C${200 - w} ${cy - h * .5} ${200 - w * .65} ${cy - h} 200 ${cy - h}Z`;   // 주둥이·배
const NOSE = (y, w = 17, h = 20) => `M${200 - w} ${y}C${200 - w} ${y - 9} ${200 + w} ${y - 9} ${200 + w} ${y}C${200 + w} ${y + h * .5} ${206} ${y + h * .8} 200 ${y + h * .8}C194 ${y + h * .8} ${200 - w} ${y + h * .5} ${200 - w} ${y}Z`;   // 코
const PAW = 'M142 288C136 270 148 258 166 258C184 258 196 270 190 288Z';                   // 왼쪽 앞발 (오른쪽은 MX)
const TOES = 'M160 272L160 286M174 272L174 286M226 272L226 286M240 272L240 286';          // 발가락 선
const MOUTH = y => `M200 ${y}L200 ${y + 9}M184 ${y + 8}Q192 ${y + 18} 200 ${y + 9}Q208 ${y + 18} 216 ${y + 8}`;   // 입
const FLUFF = (cx, cy, rx, ry, b, n) => {     // 양털처럼 물결진 타원 (물결 높이 b, 물결 수 n)
  let d = ''; for (let i = 0; i <= n; i++) {
    const a = i / n * 2 * Math.PI, x = f1(cx + rx * Math.cos(a)), y = f1(cy + ry * Math.sin(a));
    if (!i) d += `M${x} ${y}`; else { const m = (i - .5) / n * 2 * Math.PI; d += `Q${f1(cx + (rx + b) * Math.cos(m))} ${f1(cy + (ry + b) * Math.sin(m))} ${x} ${y}`; }
  } return d + 'Z';
};
