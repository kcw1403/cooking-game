/* 인터넷 없이도 놀 수 있게 파일을 기기에 받아 둡니다 (서비스 워커).
   설정 화면(settings.html)에서 받기를 마친 기기에서만 켜집니다.
   - 화면(html): 인터넷이 되면 늘 새것을 받고, 안 되거나 3초 안에 안 오면 받아 둔 것을 씀. 그래서 배포하면 바로 바뀜
   - 그림, 음성 목록: 받아 둔 것을 먼저 쓰고, 뒤에서 새것으로 바꿔 둠
   - 음성 mp3: 받아 둔 것만 씀. 같은 이름의 mp3를 다시 만들면 VOICE_VER와 settings.html의 VOICE_CACHE를 올려야 함 (make-voice-melo.py --redo가 자동으로 올림)
   새 화면이나 그림을 추가하면 FILES에도 적습니다. */
'use strict';
const VOICE_VER = 1;
const CORE = 'core-4', VOICE = 'voice-' + VOICE_VER;
const PAGES = ['index', 'cooking', 'hangul', 'numbers', 'coloring', 'think', 'icecream', 'handwash', 'toothbrush', 'settings'].map(n => n + '.html');
const FILES = ['manifest.webmanifest', 'lang/lang.js', 'lang/zh.js', 'voice/zh/list.js', 'public/icons/icon-192.png', 'public/icons/apple-180.png', 'public/assets/images/bg-kitchen.webp', ['1f300', '1f31f', '1f33d', '1f344', '1f345', '1f347', '1f34c', '1f34e', '1f353', '1f355', '1f359', '1f35a', '1f35e', '1f361', '1f362', '1f36f', '1f373', '1f37d', '1f389', '1f3e0', '1f446', '1f450', '1f4a5', '1f4a7', '1f504', '1f50a', '1f525', '1f52a', '1f60b', '1f6b0', '1f7e9', '1f90f', '1f944', '1f953', '1f955', '1f95a', '1f95b', '1f95e', '1f964', '1f96a', '1f96c', '1f9c0', '1f9c2', '1f9c8', '1f9fd', '1fad1', '1fad2', '1fad7', '1fae7', '23f3', '2668', '2705', '2728', '274c', '2b50', '2b55'].map(c => `img/fluent/${c}.png`)].flat();
const keyOf = url => { const u = new URL(url); if (u.pathname.endsWith('/')) u.pathname += 'index.html'; if (/\.html$/.test(u.pathname)) u.search = ''; u.hash = ''; return u.href; };   // html은 주소 뒤 ?v=…가 달라도 같은 것으로 봄

self.addEventListener('install', e => e.waitUntil((async () => {
  const c = await caches.open(CORE), get = async f => { const r = await fetch(f, { cache: 'no-cache' }); if (!r.ok) throw new Error(f); await c.put(new URL(f, self.registration.scope).href, r); };
  await Promise.all(PAGES.map(get));                 // 화면을 다 받아야 설치됨
  const list = (await (await c.match(new URL('index.html', self.registration.scope).href)).text()).match(/voice\/list\.js\?v=\w+/);
  await get(list ? list[0] : 'voice/list.js');       // 음성 목록: 이것이 없으면 말을 못 함
  await Promise.allSettled(FILES.map(get));          // 그림은 못 받은 것이 있어도 됨 (쓸 때 다시 받음)
  await self.skipWaiting();
})()));
self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (/^(core|voice)-/.test(k) && k !== CORE && k !== VOICE) await caches.delete(k);
  await self.clients.claim();
})()));

async function page(req) {
  const c = await caches.open(CORE), key = keyOf(req.url);
  const net = fetch(req.url, { cache: 'no-cache' }).then(async r => { if (r.ok) await c.put(key, r.clone()); return r; });
  const old = await c.match(key); if (!old) return net;
  const late = new Promise(ok => setTimeout(() => ok(old), 3000));
  return Promise.race([net.catch(() => old), late]);
}
async function asset(req, e) {
  const c = await caches.open(CORE), old = await c.match(req.url);
  const any = () => c.match(req.url, { ignoreSearch: true });   // 인터넷이 없을 때는 버전이 다른 목록이라도 씀
  const net = fetch(req.url, { cache: 'no-cache' }).then(async r => {
    if (r.ok) {
      await c.put(req.url, r.clone());
      const u = new URL(req.url); if (u.search) for (const k of await c.keys()) { const o = new URL(k.url); if (o.pathname === u.pathname && o.search !== u.search) await c.delete(k); }   // list.js?v=예전 것 지우기
    }
    return r;
  });
  if (!old) return net.catch(async err => { const o = await any(); if (o) return o; throw err; });
  e.waitUntil(net.catch(() => {})); return old;
}
async function voice(req) {
  const c = await caches.open(VOICE), old = await c.match(req.url); if (old) return old;
  const r = await fetch(req); if (r.ok && r.status === 200) await c.put(req.url, r.clone()); return r;
}
self.addEventListener('fetch', e => {
  const q = e.request, u = new URL(q.url); if (q.method !== 'GET' || u.origin !== location.origin || !u.href.startsWith(self.registration.scope)) return;
  const path = u.href.slice(self.registration.scope.length).split(/[?#]/)[0];
  if (path === '' || PAGES.includes(path)) e.respondWith(page(q));
  else if (/^voice\/(zh\/)?[0-9a-f]{8}\.mp3$/.test(path)) e.respondWith(voice(q));
  else if (path === 'voice/list.js' || FILES.includes(path) || /^(public\/(icons|assets)|img\/fluent)\//.test(path)) e.respondWith(asset(q, e));
});
