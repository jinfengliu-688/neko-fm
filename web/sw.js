/* global NEKO_CACHE */
importScripts('./assets/offline-index.js');

const base = self.registration.scope;
const prefix = 'neko-fm:' + new URL(base).pathname + ':';
const name = prefix + NEKO_CACHE.version;
const addresses = new Map(NEKO_CACHE.files.map(file => [new URL(file, base).href, file]));
const songs = NEKO_CACHE.files.filter(file => file.endsWith('.mp3'));
const shell = NEKO_CACHE.files.filter(file => !file.endsWith('.mp3') || file.endsWith('/0.mp3'));

async function update() {
  const cache = await caches.open(name);
  for (let i = 0; i < shell.length; i += 5) {
    await cache.addAll(shell.slice(i, i + 5).map(file => new Request(new URL(file, base), { cache: 'reload' })));
  }
  // Preserve the listener's choice to keep a complete offline library on update.
  for (const key of await caches.keys()) {
    if (key === name || !key.startsWith(prefix)) continue;
    const old = await caches.open(key);
    const existing = (await old.keys()).filter(req => req.url.endsWith('.mp3'));
    for (const req of existing) if (addresses.has(req.url) && !await cache.match(req)) await cache.add(req);
  }
  await self.skipWaiting();
}
self.addEventListener('install', event => event.waitUntil(update()));
self.addEventListener('activate', event => event.waitUntil((async () => {
  for (const key of await caches.keys()) {
    if (key !== name && key.startsWith(prefix)) await caches.delete(key);
  }
  await self.clients.claim();
})()));

const pending = new Map();
async function entire(url) {
  const cache = await caches.open(name);
  const hit = await cache.match(url);
  if (hit) return hit;
  if (!pending.has(url)) {
    const task = fetch(url).then(async response => {
      if (response.status !== 200) return response;
      try { await cache.put(url, response.clone()); } catch { /* Network playback still works. */ }
      return response;
    }).finally(() => pending.delete(url));
    pending.set(url, task);
  }
  return (await pending.get(url)).clone();
}

// A cached full MP3 is also the backing store for byte-range seeks offline.
async function serve(req, url) {
  const res = await entire(url);
  const range = req.headers.get('range');
  if (!range || !url.endsWith('.mp3') || !res.ok) return res;
  const match = /^bytes=(\d*)-(\d*)$/.exec(range);
  if (!match) return res;
  const blob = await res.blob();
  const from = match[1] ? Number(match[1]) : Math.max(0, blob.size - Number(match[2]));
  const to = match[1] && match[2] ? Math.min(blob.size - 1, Number(match[2])) : blob.size - 1;
  if (from > to) return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${blob.size}` } });
  return new Response(blob.slice(from, to + 1), {
    status: 206,
    headers: {
      'Content-Range': `bytes ${from}-${to}/${blob.size}`, 'Accept-Ranges': 'bytes',
      'Content-Length': String(to - from + 1), 'Content-Type': 'audio/mpeg',
    },
  });
}
self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET') return;
  const url = new URL(event.request.url);
  url.search = '';
  if (url.href === base) url.pathname += 'index.html';
  if (addresses.has(url.href)) event.respondWith(serve(event.request, url.href));
});

self.addEventListener('message', event => {
  const reply = event.ports[0];
  const store = event.data === 'store';
  if (!reply || (!store && event.data !== 'status')) return;
  event.waitUntil((async () => {
    const cache = await caches.open(name);
    let done = 0;
    for (const path of songs) {
      const url = new URL(path, base).href;
      if (store) {
        try { await entire(url); } catch { /* Report exactly how many files were saved. */ }
      }
      if (await cache.match(url)) done++;
      if (store) reply.postMessage({ done, total: songs.length });
    }
    reply.postMessage({ done, total: songs.length, finished: true, bytes: NEKO_CACHE.bytes });
  })());
});
