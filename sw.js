/* Offline support for the Vands trip page: keeps a copy of the page and of the photos it shows
   on the reader's own device. Photos are fetched from their original hosts; nothing is re-hosted. */
const CN = 'vands-offline-v1';
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CN).then(c => c.add(new Request('./', {cache: 'reload'}))).catch(() => {}).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => { e.waitUntil(self.clients.claim()); });

function page(req) {
  // Always take the newest page from the network; the saved copy is only for when there is no network at all.
  return fetch(new Request(req.url, {cache: 'no-cache'})).then(res => {
    if (res.ok) { const cp = res.clone(); caches.open(CN).then(c => c.put('./', cp)); }
    return res;
  }).catch(() => caches.match('./').then(m => m || Response.error()));
}

self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url);
  if (u.origin === location.origin && (r.mode === 'navigate' || u.pathname.endsWith('/') || u.pathname.endsWith('/index.html'))) {
    e.respondWith(page(r));
    return;
  }
  if (r.destination === 'image' && u.origin !== location.origin) {
    e.respondWith(caches.match(r.url, {ignoreVary: true}).then(m => m || fetch(r).then(res => {
      if (res.ok || res.type === 'opaque') { const cp = res.clone(); caches.open(CN).then(c => c.put(r.url, cp)); }
      return res;
    })));
  }
});
