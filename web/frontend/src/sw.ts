/// <reference lib="WebWorker" />
import {precacheAndRoute} from 'workbox-precaching'
import {registerRoute, Route} from 'workbox-routing'
import {NetworkFirst, StaleWhileRevalidate, NetworkOnly} from 'workbox-strategies'
import {BackgroundSyncPlugin} from 'workbox-background-sync'
declare let self: ServiceWorkerGlobalScope
precacheAndRoute(self.__WB_MANIFEST || [])

// API GET cache
registerRoute(({url, request}) => url.pathname.startsWith('/api/') && request.method==='GET',
  new NetworkFirst({ cacheName:'api-cache', networkTimeoutSeconds:3 }))

// Tiles cache
registerRoute(({url}) => url.origin.includes('demotiles.maplibre.org'),
  new StaleWhileRevalidate({ cacheName:'tiles-cache' }))

// PMTiles from CacheStorage with Range support
const pmtilesRoute = new Route(({url}) => url.pathname.endsWith('.pmtiles'),
  async ({url, request}) => {
    const cache = await caches.open('pmtiles-cache')
    const cached = await cache.match(url.href)
    if(!cached) return fetch(request)
    const blob = await cached.blob()
    const range = request.headers.get('Range')
    if(!range) return new Response(blob, {status:200, headers:{'Content-Type':'application/octet-stream'}})
    const m = /bytes=(\d+)-(\d+)?/.exec(range || ''); const size = blob.size
    const start = m ? parseInt(m[1]) : 0; const end = m && m[2] ? parseInt(m[2]) : size-1
    const chunk = blob.slice(start, end+1)
    const headers = new Headers({
      'Content-Type':'application/octet-stream',
      'Content-Range': `bytes ${start}-${end}/${size}`,
      'Accept-Ranges': 'bytes',
      'Content-Length': String(chunk.size)
    })
    return new Response(chunk, {status:206, headers})
  })
registerRoute(pmtilesRoute)

// GeoTIFF simple cache
const geotiffRoute = new Route(({url}) => url.pathname.endsWith('.tif') || url.pathname.endsWith('.tiff'),
  async ({url, request}) => {
    const cache = await caches.open('geotiff-cache')
    const cached = await cache.match(url.href)
    if(cached) return cached
    return fetch(request)
  })
registerRoute(geotiffRoute)

// Background Sync for writes
const anyQueue = new BackgroundSyncPlugin('any-api-post-queue', { maxRetentionTime: 24*60 })
registerRoute(({url, request}) => url.pathname.startsWith('/api/') && ['POST','PUT','DELETE'].includes(request.method),
  new NetworkOnly({ plugins:[anyQueue] }), ['POST','PUT','DELETE'])
