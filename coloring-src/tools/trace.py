# -*- coding: utf-8 -*-
"""선 그림 이미지를 색칠 놀이 PICS 항목(칸 regions + 선 details)으로 바꾸는 도구.
사용: python trace.py survey [id...]   칸 번호 지도 만들기
      python trace.py build  [id...]   PICS 항목과 미리보기 만들기
"""
import sys, os, json, math
import numpy as np, cv2
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'custom')      # 원본 선 그림 이미지
OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)
VW, VH = 400, 300
BOX = (12, 12, 388, 288)      # 선까지 포함해 들어가야 하는 범위
INK = '#3a2a20'


def imread(path):
    return cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_GRAYSCALE)


def imwrite(path, img):
    cv2.imencode(os.path.splitext(path)[1], img)[1].tofile(path)


def find_src(pid):
    for ext in ('.png', '.jpg'):
        p = os.path.join(SRC, pid + ext)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(pid)


# ---------------------------------------------------------------- 분석
def analyze(pid, cfg):
    g = imread(find_src(pid))
    crop = cfg.get('crop')
    if crop:
        x0, y0, x1, y1 = crop
        g = g[y0:y1, x0:x1]
    g = cv2.copyMakeBorder(g, 6, 6, 6, 6, cv2.BORDER_CONSTANT, value=255)
    ink = g < cfg.get('thr', 140)
    for (x0, y0, x1, y1) in cfg.get('erase', []):       # 지울 네모
        ink[y0 + 6:y1 + 6, x0 + 6:x1 + 6] = False
    for (x0, y0, x1, y1) in cfg.get('line', []):        # 덧그릴 선 (끊긴 선 잇기)
        tmp = ink.astype(np.uint8)
        cv2.line(tmp, (x0 + 6, y0 + 6), (x1 + 6, y1 + 6), 1, cfg.get('linew', 11))
        ink = tmp > 0
    ink = ndi.binary_opening(ink, iterations=1) | ink     # 그대로 (잡티는 아래에서 제거)
    # 작은 잡티 제거
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8), connectivity=8)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 40:
            ink[lab == i] = False
    dt = cv2.distanceTransform(ink.astype(np.uint8), cv2.DIST_L2, 5)
    sk0 = skeletonize(ink)
    lw = float(2 * np.median(dt[sk0]))
    # 채운 덩어리(눈, 코)
    r = max(3, int(round(lw * cfg.get('blob_k', 0.85))))
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    blob = cv2.morphologyEx(ink.astype(np.uint8), cv2.MORPH_OPEN, ker) > 0
    n, bl, st, _ = cv2.connectedComponentsWithStats(blob.astype(np.uint8), connectivity=8)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < (lw * 1.6) ** 2:
            blob[bl == i] = False
    # 흰 칸
    n, lab = cv2.connectedComponents((~ink).astype(np.uint8), connectivity=4)
    lab = lab.astype(np.int32)
    lab[ink] = 0
    H, W = lab.shape
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    areas = np.bincount(lab.ravel(), minlength=n)
    return dict(g=g, ink=ink, blob=blob, lab=lab, n=n, border=border, areas=areas, lw=lw, H=H, W=W)


def grow(lab, ink):
    idx = ndi.distance_transform_edt(ink, return_distances=False, return_indices=True)
    return lab[idx[0], idx[1]]


def survey(pid, cfg):
    a = analyze(pid, cfg)
    lab, ink = a['lab'], a['ink']
    rng = np.random.RandomState(3)
    col = rng.randint(120, 245, (a['n'], 3)).astype(np.uint8)
    col[0] = 0
    img = col[lab]
    for b in a['border']:
        img[lab == b] = (255, 255, 255)
    img[ink] = (40, 30, 30)
    img[a['blob']] = (0, 0, 200)
    dtw = cv2.distanceTransform((~ink).astype(np.uint8), cv2.DIST_L2, 5)
    rows = []
    ids = [i for i in range(1, a['n']) if a['areas'][i] >= 30]
    pos = ndi.maximum_position(dtw, lab, ids)
    for i, (y, x) in zip(ids, pos):
        rows.append((i, int(a['areas'][i]), int(x) - 6, int(y) - 6, i in a['border']))
        if a['areas'][i] >= int(os.environ.get('MINLAB', 150)):
            s = 0.9 if a['areas'][i] > 3000 else 0.6
            cv2.putText(img, str(i), (int(x) - 12, int(y) + 8), cv2.FONT_HERSHEY_SIMPLEX, s, (0, 0, 0), 2, cv2.LINE_AA)
    v = os.environ.get('VIEW')
    if v:
        vx0, vy0, vx1, vy1 = [int(t) + 6 for t in v.split(',')]
        img = img[vy0:vy1, vx0:vx1]
    sc = 1500 / img.shape[1]
    img = cv2.resize(img, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC if sc > 1 else cv2.INTER_AREA)
    imwrite(os.path.join(OUT, f'survey_{pid}.png'), img)
    print(f'== {pid}: size {a["W"]}x{a["H"]} lw {a["lw"]:.1f} comps {a["n"] - 1}')
    for r in rows:
        if r[1] >= 150:
            print('  id %3d area %7d at (%4d,%4d)%s' % (r[0], r[1], r[2], r[3], ' border' if r[4] else ''))


# ---------------------------------------------------------------- 곡선 맞추기 (Schneider)
def unit(v):
    n = math.hypot(v[0], v[1])
    return v / n if n > 1e-9 else v


def bez_pt(b, t):
    mt = 1 - t
    return (mt ** 3) * b[0] + 3 * (mt ** 2) * t * b[1] + 3 * mt * t * t * b[2] + (t ** 3) * b[3]


def gen_bezier(pts, u, t1, t2):
    b0 = (1 - u) ** 3; b1 = 3 * u * (1 - u) ** 2; b2 = 3 * u * u * (1 - u); b3 = u ** 3
    a1 = np.outer(b1, t1); a2 = np.outer(b2, t2)
    c00 = (a1 * a1).sum(); c01 = (a1 * a2).sum(); c11 = (a2 * a2).sum()
    tmp = pts - np.outer(b0 + b1, pts[0]) - np.outer(b2 + b3, pts[-1])
    x0 = (a1 * tmp).sum(); x1 = (a2 * tmp).sum()
    det = c00 * c11 - c01 * c01
    seg = np.linalg.norm(pts[-1] - pts[0])
    if abs(det) > 1e-9:
        al = (x0 * c11 - x1 * c01) / det; ar = (c00 * x1 - c01 * x0) / det
    else:
        al = ar = 0
    eps = 1e-6 * seg
    if al < eps or ar < eps or al > seg * 3 or ar > seg * 3:
        al = ar = seg / 3
    return np.array([pts[0], pts[0] + t1 * al, pts[-1] + t2 * ar, pts[-1]])


def bez_err(pts, b, u):
    mt = 1 - u
    q = np.outer(mt ** 3, b[0]) + np.outer(3 * mt * mt * u, b[1]) + np.outer(3 * mt * u * u, b[2]) + np.outer(u ** 3, b[3])
    d = ((q - pts) ** 2).sum(1)
    i = int(d.argmax())
    return d[i], i


def reparam(b, pts, u):
    d1 = 3 * (b[1:] - b[:-1]); d2 = 2 * (d1[1:] - d1[:-1])
    out = u.copy()
    for i in range(len(pts)):
        t = u[i]; mt = 1 - t
        q = bez_pt(b, t)
        q1 = mt * mt * d1[0] + 2 * mt * t * d1[1] + t * t * d1[2]
        q2 = mt * d2[0] + t * d2[1]
        num = ((q - pts[i]) * q1).sum(); den = (q1 * q1).sum() + ((q - pts[i]) * q2).sum()
        if abs(den) > 1e-12:
            out[i] = min(1, max(0, t - num / den))
    return out


def fit_cubic(pts, t1, t2, err, depth=0):
    n = len(pts)
    if n == 2:
        d = np.linalg.norm(pts[1] - pts[0]) / 3
        return [np.array([pts[0], pts[0] + t1 * d, pts[1] + t2 * d, pts[1]])]
    seg = np.linalg.norm(pts[1:] - pts[:-1], axis=1)
    u = np.concatenate([[0], np.cumsum(seg)]); u = u / u[-1]
    b = gen_bezier(pts, u, t1, t2)
    e, sp = bez_err(pts, b, u)
    if e < err:
        return [b]
    if e < err * 9:
        for _ in range(5):
            u = reparam(b, pts, u)
            b = gen_bezier(pts, u, t1, t2)
            e, sp = bez_err(pts, b, u)
            if e < err:
                return [b]
    sp = min(max(sp, 1), n - 2)
    tc = unit(pts[max(sp - 2, 0)] - pts[min(sp + 2, n - 1)])
    return fit_cubic(pts[:sp + 1], t1, tc, err, depth + 1) + fit_cubic(pts[sp:], -tc, t2, err, depth + 1)


def end_tan(pts, rev=False, k=3):
    if rev:
        return unit(pts[-1 - min(k, len(pts) - 1)] - pts[-1])
    return unit(pts[min(k, len(pts) - 1)] - pts[0])


def resample(pts, step, closed):
    p = np.asarray(pts, float)
    if closed:
        p = np.vstack([p, p[:1]])
    seg = np.linalg.norm(p[1:] - p[:-1], axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    if s[-1] < 1e-6:
        return p[:1]
    m = max(int(round(s[-1] / step)), 3 if closed else 1)
    t = np.linspace(0, s[-1], m + 1)
    out = np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1)
    return out[:-1] if closed else out


def smooth(p, sigma, closed):
    if len(p) < 5:
        return p
    if closed:
        return np.stack([ndi.gaussian_filter1d(p[:, 0], sigma, mode='wrap'), ndi.gaussian_filter1d(p[:, 1], sigma, mode='wrap')], 1)
    q = np.stack([ndi.gaussian_filter1d(p[:, 0], sigma, mode='nearest'), ndi.gaussian_filter1d(p[:, 1], sigma, mode='nearest')], 1)
    q[0] = p[0]; q[-1] = p[-1]
    return q


def corners(p, closed, k, deg):
    n = len(p)
    if n < 2 * k + 2:
        return []
    idx = np.arange(n)
    if closed:
        a = p[idx] - p[(idx - k) % n]; b = p[(idx + k) % n] - p[idx]
    else:
        a = p[idx] - p[np.clip(idx - k, 0, n - 1)]; b = p[np.clip(idx + k, 0, n - 1)] - p[idx]
    ang = np.degrees(np.abs(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1))))
    if not closed:
        ang[:k] = 0; ang[-k:] = 0
    out = []
    order = np.argsort(-ang)
    used = np.zeros(n, bool)
    for i in order:
        if ang[i] < deg:
            break
        if used[i]:
            continue
        out.append(int(i))
        for d in range(-k, k + 1):
            j = i + d
            if closed:
                used[j % n] = True
            elif 0 <= j < n:
                used[j] = True
    return sorted(out)


def fit_path(pts, closed, tol, step=2.0, sigma=1.6, ck=4, cdeg=58):
    """점 목록(px) → 3차 베지어 목록. tol 은 px."""
    p = resample(pts, step, closed)
    p = smooth(p, sigma / step * 1.0 + 0.6, closed)
    n = len(p)
    cs = corners(p, closed, ck, cdeg)
    bez = []
    if closed:
        if len(cs) == 0:
            cs2 = [0, n // 2]
            smooth_join = True
        elif len(cs) == 1:
            cs2 = [cs[0], (cs[0] + n // 2) % n]
            smooth_join = False
        else:
            cs2 = cs; smooth_join = False
        cs2 = sorted(set(cs2))
        cset = set(cs)
        for a, b in zip(cs2, cs2[1:] + [cs2[0] + n]):
            seg = p[np.arange(a, b + 1) % n]
            if len(seg) < 2:
                continue
            if a % n in cset:
                t1 = end_tan(seg)
            else:
                t1 = unit(p[(a + 2) % n] - p[(a - 2) % n])
            if b % n in cset:
                t2 = end_tan(seg, True)
            else:
                t2 = unit(p[(b - 2) % n] - p[(b + 2) % n])
            bez += fit_cubic(seg, t1, t2, tol * tol)
    else:
        cs2 = [0] + cs + [n - 1]
        for a, b in zip(cs2[:-1], cs2[1:]):
            seg = p[a:b + 1]
            if len(seg) < 2:
                continue
            bez += fit_cubic(seg, end_tan(seg), end_tan(seg, True), tol * tol)
    return bez


def fmt(v):
    s = ('%.1f' % v)
    if s.endswith('.0'):
        s = s[:-2]
    if s == '-0':
        s = '0'
    return s


def bez_to_d(bez, T, closed):
    if not bez:
        return ''
    P = lambda q: fmt(T[0] * q[0] + T[1]) + ' ' + fmt(T[0] * q[1] + T[2])
    d = 'M' + P(bez[0][0])
    for b in bez:
        d += 'C' + P(b[1]) + ' ' + P(b[2]) + ' ' + P(b[3])
    return d + ('Z' if closed else '')


def bez_poly(bez, T, n=10):
    out = []
    for b in bez:
        for t in np.linspace(0, 1, n, endpoint=False):
            q = bez_pt(b, t)
            out.append((T[0] * q[0] + T[1], T[0] * q[1] + T[2]))
    q = bez[-1][3]
    out.append((T[0] * q[0] + T[1], T[0] * q[1] + T[2]))
    return np.array(out)


# ---------------------------------------------------------------- 뼈대 선 따기
NB8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def trace_skeleton(sk):
    sk = sk.copy()
    sk[0] = sk[-1] = False; sk[:, 0] = sk[:, -1] = False
    s8 = sk.astype(np.uint8)
    nb = cv2.filter2D(s8, cv2.CV_16S, np.ones((3, 3), np.float32), borderType=cv2.BORDER_CONSTANT) - s8
    node = sk & (nb != 2)
    nlab, nn = ndi.label(node, structure=np.ones((3, 3)))
    cent = ndi.center_of_mass(node, nlab, range(1, nn + 1)) if nn else []
    deg1 = {}
    for i in range(1, nn + 1):
        ys, xs = np.nonzero(nlab == i) if nn < 400 else (None, None)
    visited = np.zeros_like(sk)
    edges = []
    ys, xs = np.nonzero(node)
    for y, x in zip(ys, xs):
        c = nlab[y, x]
        for dy, dx in NB8:
            qy, qx = y + dy, x + dx
            if not sk[qy, qx] or node[qy, qx] or visited[qy, qx]:
                continue
            path = [(cent[c - 1][1], cent[c - 1][0]), (qx, qy)]
            visited[qy, qx] = True
            cy, cx = qy, qx
            endc = None
            steps = 0
            while True:
                steps += 1
                nxt = None; nodehit = None
                for ey, ex in NB8:
                    ry, rx = cy + ey, cx + ex
                    if not sk[ry, rx]:
                        continue
                    if node[ry, rx]:
                        c2 = nlab[ry, rx]
                        if c2 != c or steps > 2:
                            nodehit = c2
                    elif not visited[ry, rx]:
                        if nxt is None or abs(ey) + abs(ex) == 1:
                            nxt = (ry, rx)
                if nxt is not None and not (nodehit is not None and nodehit != c):
                    cy, cx = nxt; visited[cy, cx] = True; path.append((cx, cy)); continue
                if nodehit is not None:
                    endc = nodehit; path.append((cent[endc - 1][1], cent[endc - 1][0]))
                break
            edges.append(dict(pts=np.array(path, float), a=c, b=endc, closed=False))
    # 마디 없는 고리
    rest = sk & ~node & ~visited
    rl, rn = ndi.label(rest, structure=np.ones((3, 3)))
    for i in range(1, rn + 1):
        ys, xs = np.nonzero(rl == i)
        if len(ys) < 8:
            continue
        cy, cx = ys[0], xs[0]
        path = [(cx, cy)]; visited[cy, cx] = True
        while True:
            nxt = None
            for ey, ex in NB8:
                ry, rx = cy + ey, cx + ex
                if rest[ry, rx] and not visited[ry, rx]:
                    if nxt is None or abs(ey) + abs(ex) == 1:
                        nxt = (ry, rx)
            if nxt is None:
                break
            cy, cx = nxt; visited[cy, cx] = True; path.append((cx, cy))
        edges.append(dict(pts=np.array(path, float), a=None, b=None, closed=True))
    # 마디별 차수
    degc = {}
    for e in edges:
        for k in ('a', 'b'):
            if e[k] is not None:
                degc[e[k]] = degc.get(e[k], 0) + 1
    for i in range(1, nn + 1):
        pass
    return edges, degc, nlab, nb


def side_labels(e, lab, lw):
    """선 양옆의 칸 번호. (경계 표, 한쪽 표, 가장 많은 칸)"""
    p = e['pts']
    n = len(p)
    H, W = lab.shape
    if n < 3:
        return 0, 0, 0
    k = 3
    idx = np.arange(n)
    tan = p[np.clip(idx + k, 0, n - 1)] - p[np.clip(idx - k, 0, n - 1)]
    ln = np.hypot(tan[:, 0], tan[:, 1]) + 1e-9
    nx, ny = -tan[:, 1] / ln, tan[:, 0] / ln
    vb = vd = 0
    cnt = {}
    for i in range(n):
        L = R = 0
        for d in (lw * 0.5 + 2, lw * 0.5 + 4, lw * 0.5 + 6):
            if not L:
                x = int(round(p[i, 0] + nx[i] * d)); y = int(round(p[i, 1] + ny[i] * d))
                if 0 <= x < W and 0 <= y < H:
                    L = lab[y, x]
            if not R:
                x = int(round(p[i, 0] - nx[i] * d)); y = int(round(p[i, 1] - ny[i] * d))
                if 0 <= x < W and 0 <= y < H:
                    R = lab[y, x]
        if L and R:
            if L != R:
                vb += 1
            else:
                vd += 1; cnt[L] = cnt.get(L, 0) + 1
    best = max(cnt, key=cnt.get) if cnt else 0
    return vb, vd, best


# ---------------------------------------------------------------- 만들기
def build(pid, cfg, meta):
    a = analyze(pid, cfg)
    lab, ink, blob, lw = a['lab'].copy(), a['ink'], a['blob'], a['lw']
    H, W = a['H'], a['W']
    border = set(a['border'])
    BG = min(border)
    for b in border:               # 가장자리에 닿는 칸은 모두 바탕
        if not cfg.get('scenery'):
            lab[lab == b] = BG
    if not cfg.get('scenery'):
        border = {BG}
    for src, dst in cfg.get('merge', []):
        lab[lab == src] = dst
    ids = [i for i in np.unique(lab) if i > 0]
    if 'keep' in cfg:
        sel = set(cfg['keep'])
    else:
        sel = set(ids) - border
    sel -= set(cfg.get('drop', []))
    if cfg.get('absorb'):           # 고른 칸에 둘러싸인 칸(무늬)은 그 칸에 합침
        changed = True
        while changed:
            changed = False
            gg = grow(lab, ink)
            pairs = {}
            for A, B in ((gg[:, :-1], gg[:, 1:]), (gg[:-1], gg[1:])):
                mk = A != B
                uq, cn = np.unique(np.stack([A[mk], B[mk]]), axis=1, return_counts=True)
                for (u, v), c in zip(uq.T, cn):
                    pairs.setdefault(int(u), {}); pairs.setdefault(int(v), {})
                    pairs[int(u)][int(v)] = pairs[int(u)].get(int(v), 0) + int(c)
                    pairs[int(v)][int(u)] = pairs[int(v)].get(int(u), 0) + int(c)
            for i, nbm in pairs.items():
                if i in sel or i in border or i in cfg.get('noabsorb', []):
                    continue
                tot = sum(nbm.values()); j = max(nbm, key=nbm.get)
                if j in sel and nbm[j] >= tot * cfg.get('absorb_k', 0.6):
                    lab[lab == i] = j; changed = True
                    break
    # 크기 맞추기: 고른 칸 범위
    g0 = grow(lab, ink)
    m = np.isin(g0, list(sel))
    ys, xs = np.nonzero(m)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    ex = cfg.get('extent')          # 바탕 선(더듬이 등)까지 넣을 범위 [x0,y0,x1,y1] px (원본 좌표)
    if ex:
        x0, y0, x1, y1 = min(x0, ex[0] + 6), min(y0, ex[1] + 6), max(x1, ex[2] + 6), max(y1, ex[3] + 6)
    bw, bh = BOX[2] - BOX[0] - 4.2, BOX[3] - BOX[1] - 4.2
    s = min(bw / (x1 - x0), bh / (y1 - y0)) * cfg.get('zoom', 1)
    tx = (BOX[0] + BOX[2]) / 2 - s * (x0 + x1) / 2 + cfg.get('dx', 0)
    ty = (BOX[1] + BOX[3]) / 2 - s * (y0 + y1) / 2 + cfg.get('dy', 0)
    if cfg.get('ground', True):     # 바닥에 붙이기
        ty = BOX[3] - 2.1 - s * y1 + cfg.get('dy', 0)
        if s * (y1 - y0) < bh * 0.8:
            ty = (BOX[1] + BOX[3]) / 2 - s * (y0 + y1) / 2 + cfg.get('dy', 0)
    T = (s, tx, ty)
    # 작은 칸 합치기
    min_area = cfg.get('min_area', 150)
    while True:
        g = grow(lab, ink)
        cnt = np.bincount(lab.ravel(), minlength=a['n'] + 1)      # 선을 뺀 흰 넓이로 판단
        small = [i for i in sel if cnt[i] * s * s < min_area]
        if not small:
            break
        i = min(small, key=lambda k: cnt[k])
        # 맞닿은 칸 길이
        pairs = {}
        for A, B in ((g[:, :-1], g[:, 1:]), (g[:-1], g[1:])):
            mk = (A != B) & ((A == i) | (B == i))
            o = np.where(A[mk] == i, B[mk], A[mk])
            for v, c in zip(*np.unique(o, return_counts=True)):
                pairs[int(v)] = pairs.get(int(v), 0) + int(c)
        if not pairs:
            sel.discard(i); continue
        dst = max(pairs, key=pairs.get)
        lab[lab == i] = dst
        sel.discard(i)
    g = grow(lab, ink)
    # 칸 윤곽
    tol = cfg.get('tol', 0.55) / s
    regs = []
    # 그리는 순서(넓은 칸부터)를 먼저 정하고, 앞 칸 밑으로 뒤 칸을 조금 넣어 칸 사이 틈을 없앰
    def outer_area(i):
        cs, hier = cv2.findContours((g == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        return sum(cv2.contourArea(c) for c in cs)
    order = sorted(sel, key=lambda i: -outer_area(i))
    over = max(2, int(round(cfg.get('overlap', 1.3) / s)))
    kerO = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * over + 1, 2 * over + 1))
    for oi, i in enumerate(order):
        mask = (g == i).astype(np.uint8)
        later = np.isin(g, order[oi + 1:])
        mask = (mask | (cv2.dilate(mask, kerO) & later.astype(np.uint8))).astype(np.uint8)
        cs, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        if hier is None:
            continue
        d = ''; area = 0; polys = []
        for ci, c in enumerate(cs):
            ar = cv2.contourArea(c)
            if hier[0][ci][3] < 0:             # 바깥 윤곽
                if ar * s * s < 30:
                    continue
                bz = fit_path(c[:, 0, :].astype(float), True, tol)
                d += bez_to_d(bz, T, True); area += ar; polys.append(bez_poly(bz, T))
            else:                               # 구멍: 바탕이면 남기고, 다른 칸이면 메움
                hm = np.zeros_like(mask); cv2.drawContours(hm, cs, ci, 1, -1)
                inside = g[(hm > 0) & (mask == 0)]
                frac_sel = np.isin(inside, list(sel)).mean() if len(inside) else 1
                if frac_sel < 0.5 and ar * s * s >= cfg.get('hole_min', 60):
                    bz = fit_path(c[:, 0, :].astype(float), True, tol)
                    d += bez_to_d(bz, T, True); polys.append(bez_poly(bz, T))
        if d:
            regs.append(dict(id=int(i), d=d, area=area * s * s, vis=float((lab == i).sum()) * s * s, polys=polys))
    # 채운 덩어리 → 눈(EYE) 또는 채운 점
    details = []; eyes = []; fills = []
    n, bl, st, cen = cv2.connectedComponentsWithStats(blob.astype(np.uint8), connectivity=8)
    selbg = sel | (border if cfg.get('bgdetails', True) else set())
    keptblob = np.zeros(blob.shape, bool)
    for i in range(1, n):
        m1 = (bl == i)
        owner = np.bincount(g[m1]).argmax()
        if owner not in selbg or (owner not in sel and cfg.get('bgbox') is not None):
            continue
        cs, _ = cv2.findContours(m1.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=cv2.contourArea)
        ar = cv2.contourArea(c); per = cv2.arcLength(c, True)
        circ = 4 * math.pi * ar / (per * per + 1e-9)
        hull = cv2.convexHull(c)
        filled = np.zeros(m1.shape, np.uint8); cv2.drawContours(filled, [hull], -1, 1, -1)
        hole = (filled > 0) & ~ink & (a['areas'][a['lab']] < cv2.contourArea(hull) * 0.5)   # 덩어리 속 작은 흰 점(반사점)
        har = cv2.contourArea(hull); hper = cv2.arcLength(hull, True)
        hcirc = 4 * math.pi * har / (hper * hper + 1e-9)
        if (hole.sum() > 6 and hole.sum() < har * 0.3 and hcirc > cfg.get('eye_circ', 0.8)) or (cfg.get('eye_force') and hcirc > 0.6):
            mo = cv2.moments(hull); cx, cy = mo['m10'] / mo['m00'], mo['m01'] / mo['m00']
            r = math.sqrt(har / math.pi) * s
            eyes.append((s * cx + tx, s * cy + ty, r)); keptblob |= m1
        elif ar < (lw * cfg.get('fill_min', 2.0)) ** 2:
            continue
        else:
            keptblob |= m1
            bz = fit_path(c[:, 0, :].astype(float), True, tol * 0.8)
            fills.append(dict(d=bez_to_d(bz, T, True), poly=bez_poly(bz, T)))
            if hole.sum() > 12:     # 덩어리 속 흰 무늬
                hc, _ = cv2.findContours(hole.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
                for h in hc:
                    if cv2.contourArea(h) * s * s > 3:
                        bz = fit_path(h[:, 0, :].astype(float), True, tol * 0.6)
                        fills.append(dict(d=bez_to_d(bz, T, True), poly=bez_poly(bz, T), white=True))
    # 선 (칸 안에 있는 열린 선)
    line_ink = ink & ~cv2.dilate(keptblob.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    sk = skeletonize(ink)
    sk &= line_ink
    edges, degc, nlab, nbc = trace_skeleton(sk)
    strokes = []
    for e in edges:
        p = e['pts']
        length = np.linalg.norm(p[1:] - p[:-1], axis=1).sum() if len(p) > 1 else 0
        vb, vd, best = side_labels(e, lab, lw)
        e['len'] = length
        if vb >= vd or best not in selbg:
            continue
        bb = cfg.get('bgbox')
        if best not in sel and bb is not None:
            if not bb or p[:, 0].min() < bb[0] + 6 or p[:, 1].min() < bb[1] + 6 or p[:, 0].max() > bb[2] + 6 or p[:, 1].max() > bb[3] + 6:
                continue
        free = (not e['closed']) and (e['b'] is None or degc.get(e['a'], 0) <= 1 or degc.get(e['b'], 0) <= 1)
        if free and length < lw * cfg.get('spur', 1.6):
            continue
        if length * s < cfg.get('min_stroke', 3):
            continue
        strokes.append(e)
    sd = []
    for e in strokes:
        bz = fit_path(e['pts'], e['closed'], tol, cdeg=65)
        if bz:
            sd.append(dict(d=bez_to_d(bz, T, e['closed']), poly=bez_poly(bz, T), closed=e['closed']))
    # 범위 확인
    allp = np.vstack([q for r in regs for q in r['polys']] + [q['poly'] for q in sd] + [q['poly'] for q in fills] + [np.array([[e[0] - e[2], e[1] - e[2]], [e[0] + e[2], e[1] + e[2]]]) for e in eyes])
    bounds = [float(allp[:, 0].min()) - 2.1, float(allp[:, 1].min()) - 2.1, float(allp[:, 0].max()) + 2.1, float(allp[:, 1].max()) + 2.1]
    res = dict(pid=pid, T=T, regs=regs, eyes=eyes, fills=fills, strokes=sd, bounds=bounds, lw=lw * s)
    preview(pid, a, res, cfg)
    return res


def preview(pid, a, res, cfg):
    K = 3
    img = np.full((VH * K, VW * K, 3), 255, np.uint8)
    rng = np.random.RandomState(5)
    pts = lambda q: np.round(q * K * 16).astype(np.int32)
    for k, r in enumerate(res['regs']):
        col = tuple(int(v) for v in rng.randint(150, 240, 3))
        cv2.fillPoly(img, [pts(q) for q in r['polys']], col, cv2.LINE_AA, 4)
        cv2.polylines(img, [pts(q) for q in r['polys']], True, (38, 52, 74), int(round(4.2 * K)), cv2.LINE_AA, 4)
    plain = np.full((VH * K, VW * K, 3), 255, np.uint8)
    for r in res['regs']:
        cv2.fillPoly(plain, [pts(q) for q in r['polys']], (255, 255, 255), cv2.LINE_AA, 4)
        cv2.polylines(plain, [pts(q) for q in r['polys']], True, (38, 52, 74), int(round(4.2 * K)), cv2.LINE_AA, 4)
    for im in (img, plain):
        for q in res['strokes']:
            cv2.polylines(im, [pts(q['poly'])], q['closed'], (38, 52, 74), int(round(3.4 * K)), cv2.LINE_AA, 4)
        for q in res['fills']:
            cv2.fillPoly(im, [pts(q['poly'])], (255, 255, 255) if q.get('white') else (32, 42, 58), cv2.LINE_AA, 4)
        for (x, y, r) in res['eyes']:
            cv2.circle(im, (int(x * K), int(y * K)), int(r * K), (32, 42, 58), -1, cv2.LINE_AA)
            cv2.circle(im, (int((x - r * .35) * K), int((y - r * .4) * K)), int(r * .35 * K), (255, 255, 255), -1, cv2.LINE_AA)
    for k, r in enumerate(res['regs']):
        mx = np.vstack(r['polys']).mean(0)
        cv2.putText(img, '%d:%d' % (k, r['id']), (int(mx[0] * K) - 20, int(mx[1] * K)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.rectangle(img, (0, 0), (VW * K - 1, VH * K - 1), (0, 0, 255), 1)
    cv2.rectangle(plain, (0, 0), (VW * K - 1, VH * K - 1), (0, 0, 255), 1)
    imwrite(os.path.join(OUT, f'prev_{pid}.png'), np.hstack([plain, img]))


def entry_text(res, meta, names):
    pid = res['pid']
    L = ["  { id: '%s', name: '%s', cat: '%s',   // %s" % (pid, meta['name'], meta['cat'], meta.get('note', '선 그림 원본을 따라 다시 그림')), '    regions: [']
    for k, r in enumerate(res['regs']):
        nm = names.get(r['id'], '칸 %d' % (k + 1))
        L.append("      '%s',   // %s" % (r['d'], nm))
    L.append('    ],')
    parts = []
    for (x, y, r) in res['eyes']:
        parts.append('...EYE(%s, %s, %s)' % (fmt(x), fmt(y), fmt(r)))
    for q in res['fills']:
        parts.append("{ d: '%s', fill: '%s' }" % (q['d'], '#fff' if q.get('white') else INK))
    if res['strokes']:
        parts.append("{ d: '%s' }" % ''.join(q['d'] for q in res['strokes']))
    L.append('    details: [' + (',\n      '.join(parts)) + '] },')
    return '\n'.join(L)


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    from config import CFG, META
    mode = sys.argv[1]
    ids = sys.argv[2:] or list(CFG.keys())
    for pid in ids:
        cfg = CFG.get(pid, {})
        if mode == 'survey':
            survey(pid, cfg)
        else:
            res = build(pid, cfg, META[pid])
            txt = entry_text(res, META[pid], cfg.get('names', {}))
            open(os.path.join(OUT, pid + '.txt'), 'w', encoding='utf-8').write(txt + '\n')
            print('== %s: 칸 %d개, 선 %d, 눈 %d, 채운 점 %d, 길이 %d자, 범위 %s, 선 굵기 %.1f' % (pid, len(res['regs']), len(res['strokes']), len(res['eyes']), len(res['fills']), len(txt), [round(v, 1) for v in res['bounds']], res['lw']))
            print('   넓이: ' + ', '.join('%d:%d=%d' % (k, r['id'], r['vis']) for k, r in enumerate(res['regs'])))
