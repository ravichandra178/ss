// PWA Service Worker
const CACHE_NAME = 'ott-pwa-cache-v1';
const PRECACHE_URLS = [
  '/',
  '/index.html',
  '/manifest.json',
  '/favicon.ico',
  '/logo192.png',
  '/logo512.png'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(PRECACHE_URLS))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  const currentCache = CACHE_NAME;
  event.waitUntil(
    caches.keys().then(cacheNames => {
      return cacheNames.map(cache => {
        if (cache !== currentCache) {
          return caches.delete(cache);
        }
      });
    })
    .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  // Don't cache video/protected content
  if (event.request.url.includes('/api/') || event.request.url.includes('/media/') || event.request.url.includes('/video/')) {
    event.respondWith(fetch(event.request));
    return;
  }

  event.respondWith(
    caches.match(event.request).then(response => {
      if (response) {
        return response;
      }
      return fetch(event.request).then(networkResponse => {
        // Cache for future requests
        caches.open(CACHE_NAME).then(cache => {
          cache.put(event.request, networkResponse.clone());
        });
        return networkResponse;
      });
    })
  );
});
