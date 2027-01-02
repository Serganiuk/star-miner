const C = 'star-miner-38', FILES = ['./', 'index.html', 'style.css', 'calc.js', 'awake.js', 'art.js', 'art-ready.js', 'trade.js', 'hauling.js', 'flight.js', 'app.js', 'manifest.webmanifest', 'icon-192.png'];
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(C).then(c => c.addAll(FILES))); });
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
// newest copy first, the saved copy when there is no internet
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin || /\/(live|history\.json|runs\.json)$/.test(new URL(e.request.url).pathname)) return;
  e.respondWith(fetch(e.request).then(r => { if (r.ok) { const k = r.clone(); caches.open(C).then(c => c.put(e.request, k)); } return r; }).catch(() => caches.match(e.request)));
});
