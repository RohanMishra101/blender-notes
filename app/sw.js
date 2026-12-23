// Keeps the site readable offline: newest version when online, last saved copy when not.
// Files in vendor/ and pictures come from the saved copy first. Change the number after changing vendor/.
const CACHE = 'low-poly-notes-3';
const CORE = ['./', 'index.html', 'style.css', 'data.js', 'app.js', 'keyboard.js', 'book.js', 'viewer.js', 'vendor/three.min.js', 'icon.svg', 'manifest.webmanifest', 'vendor/rubik.woff2', 'vendor/vollkorn.woff2'];
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE))); });
self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith('low-poly-notes') && k !== CACHE) await caches.delete(k);
  await self.clients.claim();
})()));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || !e.request.url.startsWith(self.registration.scope)) return;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE), path = new URL(e.request.url).pathname;
    const get = async wait => {
      // The time limit is for the first answer only, so a big model can still finish on a slow connection.
      const stop = new AbortController(), timer = wait && setTimeout(() => stop.abort(), wait);
      const res = await fetch(e.request, { signal: stop.signal, cache: 'no-cache' }).finally(() => clearTimeout(timer));
      if (res.status === 200) e.waitUntil(cache.put(e.request, res.clone()).catch(() => {}));
      return res;
    };
    const vendor = path.includes('/vendor/');
    if (vendor || /\.(webp|png|jpe?g|svg)$/i.test(path)) {
      const saved = await cache.match(e.request);
      if (saved) { if (!vendor) e.waitUntil(get().catch(() => {})); return saved; }
    }
    try { return await get(6000); } catch (err) {
      const old = await cache.match(e.request, { ignoreSearch: true });
      if (old) return old;
      throw err;
    }
  })());
});
