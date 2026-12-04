# -*- coding: utf-8 -*-
"""coloring.html 의 PICS 로 목록 이미지(contact-sheet), 그림별 png·txt, index.csv 를 다시 만든다.
사용: python gen.py sheet | pics id1 id2 ... | csv
크롬 헤드리스로 화면을 찍는다."""
import os, sys, re, json, subprocess, shutil, csv, io, glob
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, '..', '..')
HAND = os.path.join(HERE, '..')
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
CHROME = next((p for p in (os.path.join(b, s) for b in (os.environ.get('ProgramFiles', ''), os.environ.get('ProgramFiles(x86)', ''))
                           for s in ('Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe')) if os.path.exists(p)), 'chrome')
src = open(os.path.join(REPO, 'coloring.html'), encoding='utf-8').read().replace('\r\n', '\n')
a = src.index('const E = (cx, cy, rx, ry)')
b = src.index('\n];', src.index('const PICS = [')) + 3
c0 = src.index('const CATS = ['); c1 = src.index('\n];', c0) + 3
PAGE = '''<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>
html, body { margin: 0; padding: 0; background: #f4efe6; font-family: 'Malgun Gothic', sans-serif; color: #4a3426; }
#sheet { width: 2104px; height: 3862px; box-sizing: border-box; padding: 5px 0; }
.row { display: flex; height: 214px; align-items: flex-start; }
.lab { width: 136px; font-size: 19px; font-weight: bold; padding: 74px 0 0 8px; box-sizing: border-box; white-space: nowrap; overflow: hidden; }
.cell { width: 240px; margin-right: 6px; }
.cell canvas { width: 240px; height: 180px; background: #fff; border: 1px solid #d8cfc0; box-sizing: border-box; display: block; }
.cap { font-size: 13px; line-height: 22px; white-space: nowrap; overflow: hidden; }
#one { display: block; background: #fff; }
</style></head><body><script>
%s
%s
const VW = 400, VH = 300;
function drawPic(cv, pic, K) {
  const ctx = cv.getContext('2d'); ctx.setTransform(K, 0, 0, K, 0, 0);
  ctx.lineJoin = ctx.lineCap = 'round'; ctx.strokeStyle = '#4a3426';
  const tmp = document.createElement('canvas'); tmp.width = cv.width; tmp.height = cv.height;
  const t = tmp.getContext('2d'); t.setTransform(K, 0, 0, K, 0, 0); t.lineJoin = t.lineCap = 'round'; t.strokeStyle = '#4a3426';
  pic.regions.forEach(d => { const p = new Path2D(d); t.globalCompositeOperation = 'destination-out'; t.fill(p); t.globalCompositeOperation = 'source-over'; t.lineWidth = 4.2; t.stroke(p); });
  pic.details.forEach(dt => { const p = new Path2D(dt.d); if (dt.fill) { t.fillStyle = dt.fill; t.fill(p); } else { t.lineWidth = 3.4; t.stroke(p); } });
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, cv.width, cv.height); ctx.drawImage(tmp, 0, 0);
}
const mode = location.hash.slice(1);
if (mode === 'sheet') {
  const s = document.createElement('div'); s.id = 'sheet'; document.body.appendChild(s);
  CATS.forEach((c, i) => { const r = document.createElement('div'); r.className = 'row';
    const l = document.createElement('div'); l.className = 'lab'; l.textContent = (i + 1) + '. ' + c[1]; r.appendChild(l);
    PICS.filter(p => p.cat === c[0]).forEach(p => { const d = document.createElement('div'); d.className = 'cell';
      const cv = document.createElement('canvas'); cv.width = 480; cv.height = 360; drawPic(cv, p, 1.2); d.appendChild(cv);
      const cap = document.createElement('div'); cap.className = 'cap'; cap.textContent = p.name + ' (' + p.id + ') · ' + p.regions.length + '칸'; d.appendChild(cap); r.appendChild(d); });
    s.appendChild(r); });
} else if (mode.startsWith('pic=')) {
  const p = PICS.find(q => q.id === mode.slice(4)); const cv = document.createElement('canvas'); cv.id = 'one'; cv.width = 800; cv.height = 600; drawPic(cv, p, 2); document.body.appendChild(cv);
} else {
  const pre = document.createElement('pre'); pre.id = 'info';
  pre.textContent = JSON.stringify(PICS.map(p => [p.id, p.name, p.cat, p.regions.length, p.details.length])); document.body.appendChild(pre);
}
</script></body></html>''' % (src[a:b], src[c0:c1])
html = os.path.abspath(os.path.join(OUT, 'gen.html'))
open(html, 'w', encoding='utf-8').write(PAGE)
URL = 'file:///' + html.replace('\\', '/')


def shot(hash_, w, h, out):
    if os.path.exists(out):
        os.remove(out)
    subprocess.run([CHROME, '--headless=old', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1', '--no-first-run',
                    '--user-data-dir=' + os.path.abspath(os.path.join(OUT, 'chrome-profile')), '--window-size=%d,%d' % (w, h), '--screenshot=' + out, URL + '#' + hash_],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    return out


def info():
    r = subprocess.run([CHROME, '--headless=old', '--disable-gpu', '--no-first-run', '--user-data-dir=' + os.path.abspath(os.path.join(OUT, 'chrome-profile')), '--dump-dom', URL + '#info'],
                       check=True, capture_output=True, timeout=180)
    dom = r.stdout.decode('utf-8', 'replace')
    m = re.search(r'<pre id="info">(.*?)</pre>', dom, re.S)
    import html as H
    return json.loads(H.unescape(m.group(1)))


def folders():
    rows = list(csv.reader(io.open(os.path.join(HAND, 'index.csv'), encoding='utf-8-sig')))
    return rows


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    mode = sys.argv[1]
    if mode == 'sheet':
        tmp = shot('sheet', 2104, 3862, os.path.abspath(os.path.join(OUT, 'contact-sheet.png')))
        shutil.copyfile(tmp, os.path.join(HAND, 'contact-sheet.png'))
        print('made contact-sheet.png', os.path.getsize(tmp))
    elif mode == 'pics':
        rows = folders(); fol = {r[0]: r[3] for r in rows[1:]}; nm = {r[0]: (r[1], r[2]) for r in rows[1:]}
        for pid in sys.argv[2:]:
            tmp = shot('pic=' + pid, 800, 600, os.path.abspath(os.path.join(OUT, 'pic_%s.png' % pid)))
            shutil.copyfile(tmp, os.path.join(HAND, 'pics', fol[pid], pid + '.png'))
            s0 = src.index("  { id: '%s'," % pid)
            ends = [e for e in (src.find("\n  { id: '", s0 + 5), src.find("\n\n  /* ", s0 + 5), src.find("\n];", s0 + 5)) if e > 0]
            body = src[s0:min(ends)].rstrip() + '\n'
            head = '// %s (%s) — coloring.html PICS 항목 원문\n' % nm[pid]
            open(os.path.join(HAND, 'pics', fol[pid], pid + '.txt'), 'w', encoding='utf-8', newline='\n').write(head + body)
            print('pics', fol[pid], pid)
    elif mode == 'csv':
        inf = {r[0]: r for r in info()}
        rows = folders(); ch = 0
        for r in rows[1:]:
            n = [str(inf[r[0]][3]), str(inf[r[0]][4])]
            if r[4:6] != n:
                print('csv', r[0], r[4:6], '->', n); ch += 1
            r[4:6] = n
        out = io.StringIO(); csv.writer(out, lineterminator='\n').writerows(rows)
        open(os.path.join(HAND, 'index.csv'), 'w', encoding='utf-8-sig', newline='').write(out.getvalue())
        print('csv rows', len(rows) - 1, 'changed', ch)
