// Keeps the site readable offline: newest version when online, last saved copy when not.
const CACHE = 'low-poly-notes';
const CORE = ['./', 'index.html', 'style.css', 'data.js', 'app.js', 'keyboard.js', 'viewer.js', 'vendor/three.min.js', 'icon.svg', 'manifest.webmanifest', 'vendor/rubik.woff2'];
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE))); });
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || !e.request.url.startsWith(self.registration.scope)) return;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    try {
      const res = await fetch(e.request, { signal: AbortSignal.timeout(6000), cache: 'no-cache' });
      if (res.status === 200) cache.put(e.request, res.clone());
      return res;
    } catch (err) {
      const old = await cache.match(e.request, { ignoreSearch: true });
      if (old) return old;
      throw err;
    }
  })());
});
