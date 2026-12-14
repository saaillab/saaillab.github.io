const CACHE_NAME = 'saail-lab-v8';

// Never cache or serve empty bodies: a 0-byte 200 from a bad CDN sync would otherwise stick in the cache.
function isUsable(res) {
  if (!res || !res.ok) return false;
  const len = res.headers.get('content-length');
  return len === null || Number(len) > 0;
}

async function cachePut(req, res) {
  if (!isUsable(res)) return;
  const copy = res.clone();
  const body = await copy.clone().arrayBuffer();
  if (body.byteLength === 0) return;
  const cache = await caches.open(CACHE_NAME);
  await cache.put(req, copy);
}

async function matchUsable(req) {
  const cached = await caches.match(req);
  if (!cached) return undefined;
  const body = await cached.clone().arrayBuffer();
  if (body.byteLength === 0) {
    const cache = await caches.open(CACHE_NAME);
    await cache.delete(req);
    return undefined;
  }
  return cached;
}
const CORE_SHELL = [
  '/',
  '/tools/',
  '/datasets/',
  '/publications/',
  '/annual-report/',
  '/fact-sheet/',
  '/news/',
  '/collaborations/',
  '/resources/',
  '/search-index.json',
  '/i18n/sw-full.json',
  '/site.webmanifest',
  '/favicon.svg',
  '/images/logo/saail-crest.png',
  '/vendor/ort/ort.wasm.min.js',
  '/vendor/ort/ort-wasm-simd-threaded.mjs'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(CORE_SHELL.map((u) => new Request(u, { cache: 'reload' }))).catch(() => {}))
  );
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // Cache-first with background refresh for ONNX weights, i18n JSON, demo imagery, and Astro assets
  if (
    url.pathname.startsWith('/models/') ||
    url.pathname.startsWith('/i18n/') ||
    url.pathname === '/search-index.json' ||
    url.pathname.startsWith('/vendor/') ||
    url.pathname.startsWith('/images/demo/') ||
    url.pathname.startsWith('/images/gallery/') ||
    url.pathname.startsWith('/images/media-kit/') ||
    url.pathname.startsWith('/_astro/')
  ) {
    event.respondWith(
      matchUsable(req).then((cached) => {
        if (cached) {
          event.waitUntil(
            fetch(req).then((res) => cachePut(req, res)).catch(() => {})
          );
          return cached;
        }
        return fetch(req).then((res) => {
          event.waitUntil(cachePut(req, res.clone()).catch(() => {}));
          return res;
        });
      })
    );
    return;
  }

  // Network-first with cached fallback for HTML navigations
  if (req.mode === 'navigate' || (req.headers.get('accept') || '').includes('text/html')) {
    event.respondWith(
      fetch(req)
        .then((res) => {
          event.waitUntil(cachePut(req, res.clone()).catch(() => {}));
          return res;
        })
        .catch(() => matchUsable(req).then((c) => c || matchUsable('/')))
    );
  }
});
