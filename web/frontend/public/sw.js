self.addEventListener('install', event => {
  self.skipWaiting();
});
self.addEventListener('activate', event => {
  event.waitUntil((async ()=>{ await self.clients.claim(); })());
});

const API_CACHE = 'api-cache-v1';
const PMTILES_CACHE = 'pmtiles-cache';
const GEOTIFF_CACHE = 'geotiff-cache';

self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);

  // PMTiles: serve from cache with Range support
  if (url.pathname.endsWith('.pmtiles')) {
    event.respondWith((async () => {
      const cache = await caches.open(PMTILES_CACHE);
      const cached = await cache.match(event.request.url);
      if (!cached) return fetch(event.request);
      const blob = await cached.blob();
      const range = event.request.headers.get('Range');
      if (!range) return new Response(blob, { status: 200, headers: { 'Content-Type': 'application/octet-stream' } });
      const m = /bytes=(\d+)-(\d+)?/.exec(range || '');
      const size = blob.size;
      const start = m ? parseInt(m[1]) : 0;
      const end = m && m[2] ? parseInt(m[2]) : size - 1;
      const chunk = blob.slice(start, end + 1);
      const headers = new Headers({
        'Content-Type': 'application/octet-stream',
        'Content-Range': `bytes ${start}-${end}/${size}`,
        'Accept-Ranges': 'bytes',
        'Content-Length': String(chunk.size)
      });
      return new Response(chunk, { status: 206, headers });
    })());
    return;
  }

  // GeoTIFF simple cache (if previously cached by UI)
  if (url.pathname.endsWith('.tif') || url.pathname.endsWith('.tiff')) {
    event.respondWith((async () => {
      const cache = await caches.open(GEOTIFF_CACHE);
      const cached = await cache.match(event.request.url);
      if (cached) return cached;
      return fetch(event.request);
    })());
    return;
  }

  // Cache-first for API GETs
  if (url.pathname.startsWith('/api/') && event.request.method === 'GET') {
    event.respondWith((async () => {
      const cache = await caches.open(API_CACHE);
      const cached = await cache.match(event.request);
      const net = fetch(event.request).then(resp => { if (resp.ok) cache.put(event.request, resp.clone()); return resp; }).catch(_=>null);
      return cached || net || new Response(JSON.stringify({offline:true}), {status: 202, headers:{'Content-Type':'application/json'}});
    })());
    return;
  }

  // Default: network
});
