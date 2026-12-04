# -*- coding: utf-8 -*-
"""trace.py build 가 만든 out/<id>.txt 를 coloring.html 의 PICS 항목에 넣는다."""
import os, sys, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.join(HERE, '..', '..', 'coloring.html')
sys.path.insert(0, HERE)
from config import META
src = open(HTML, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in src else '\n'
t = src.replace('\r\n', '\n')
if not os.path.exists(os.path.join(HERE, 'out', 'coloring.before.html')):
    open(os.path.join(HERE, 'out', 'coloring.before.html'), 'w', encoding='utf-8', newline='').write(src)
# 사용: python apply.py [id...]   id를 안 주면 out/<id>.txt 가 있는 그림을 모두 교체
ids = sys.argv[1:] or [p for p in META if os.path.exists(os.path.join(HERE, 'out', p + '.txt'))]
for pid in ids:
    new = open(os.path.join(HERE, 'out', pid + '.txt'), encoding='utf-8').read().rstrip('\n')
    key = "  { id: '%s'," % pid
    a = t.index(key)
    assert t.count(key) == 1, pid
    ends = [e for e in (t.find("\n  { id: '", a + 5), t.find("\n\n  /* ", a + 5), t.find("\n];", a + 5)) if e > 0]
    b = min(ends)
    old = t[a:b]
    assert old.rstrip().endswith('] },'), (pid, old[-60:])
    t = t[:a] + new + t[b:]
    print(pid, len(old), '->', len(new))
open(HTML, 'w', encoding='utf-8', newline='').write(t.replace('\n', nl))
print('total', len(src), '->', len(t))
