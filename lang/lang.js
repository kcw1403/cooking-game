/* 언어 고르기: 한국어(처음) 또는 중국어(간체자). 고른 것은 기기에 기억합니다(localStorage 'lang').
   놀이 코드는 모두 한국어로 쓰고, 중국어일 때만 여기서 바꿉니다.
   - 말: VOICE.play()가 window.LANG.say()로 문장을 바꾼 뒤 voice/zh/의 mp3를 재생
   - 글: 화면에 새로 나타나거나 바뀐 글자를 지켜보다가 번역표(lang/zh.js)로 바꿈. 놀이가 정답을 견줄 때 쓰는 값(data-*)은 한국어 그대로
   번역표에 없는 것은 한국어로 남고 LANG.miss에 모입니다 (tools/lang-check.html로 확인).
   모든 화면의 voice/list.js 바로 다음에 불러옵니다. 번역하지 않을 곳에는 data-nolang을 붙입니다. */
'use strict';
window.VOICE_DIR = 'voice/';
window.setLang = l => { try { l === 'ko' ? localStorage.removeItem('lang') : localStorage.setItem('lang', l); } catch (e) {} location.reload(); };
(() => {
  let lang = new URLSearchParams(location.search).get('lang'); if (!lang) try { lang = localStorage.getItem('lang'); } catch (e) {}   // 주소의 ?lang=zh는 도구와 시험용
  if (lang !== 'zh') return;
  if (/\/hangul\.html$/.test(location.pathname)) { location.replace('index.html'); return; }   // 한글 놀이터는 중국어에 없음
  document.documentElement.lang = 'zh-CN';
  const KO = /[가-힣]/, PUNCT = { '!': '！', '?': '？', '.': '。' }, memo = new Map(), miss = new Set();
  // 문장이나 낱말 하나. 번역이 없으면 null
  function find(t) {
    const { WORDS, LINES, RULES } = window.LANG_ZH; if (LINES[t]) return LINES[t];
    for (const [re, f] of RULES) { const m = t.match(re), r = m && f(m); if (r) return r; }
    const m = t.match(/^(.*?)([!?.]*)$/s); return WORDS[m[1]] ? WORDS[m[1]] + [...m[2]].map(c => PUNCT[c]).join('') : null;
  }
  const say = t => { const k = t.trim().replace(/\s+/g, ' '), r = KO.test(k) ? find(k) : k; if (!r) miss.add(k); return r || k; };
  function text(t) {   // 화면 글: 앞뒤의 그림 글자와 빈칸은 그대로 두고 가운데만
    if (!KO.test(t)) return t; if (memo.has(t)) return memo.get(t);
    if (/\S\n\s*\S/.test(t)) { const r = t.split('\n').map(text).join('\n'); memo.set(t, r); return r; }   // 여러 줄은 줄마다
    const m = t.match(/^([^가-힣0-9]*)(.*?)([^가-힣0-9!?.)%]*)$/s), core = m[2].replace(/\s+/g, ' ');
    let r = find(core); r = r ? m[1] + r + m[3] : t.replace(/[가-힣](?:[가-힣 ·]*[가-힣])?[!?.]?/g, w => find(w) || w.split(' ').map(x => find(x) || x).join(''));
    if (KO.test(r)) miss.add(t.trim()); memo.set(t, r); return r;
  }
  const skip = n => { const p = n.parentElement; return !p || /^(SCRIPT|STYLE)$/.test(p.tagName) || p.closest('[data-nolang]'); };
  const fix = n => { if (KO.test(n.data) && !skip(n)) { const r = text(n.data); if (r !== n.data) n.data = r; } };
  const walk = n => { if (n.nodeType === 3) { fix(n); return; } if (n.nodeType !== 1) return; const w = document.createTreeWalker(n, 4); while (w.nextNode()) fix(w.currentNode); };
  window.LANG = { code: 'zh', say, text, find, miss, start() {
    walk(document.documentElement);
    new MutationObserver(l => l.forEach(m => m.type === 'characterData' ? fix(m.target) : m.addedNodes.forEach(walk))).observe(document, { childList: true, characterData: true, subtree: true });
  } };
  window.VOICE_DIR = 'voice/zh/';
  const v = (document.currentScript.src.match(/\?v=\w+/) || [''])[0];
  document.write(`<style>body{font-family:-apple-system,"PingFang SC","Microsoft YaHei","Noto Sans CJK SC","Noto Sans SC",sans-serif !important}</style><script src="lang/zh.js${v}"><\/script><script src="voice/zh/list.js${v}"><\/script><script>LANG.start()<\/script>`);
})();
