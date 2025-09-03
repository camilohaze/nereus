import { test, expect } from '@playwright/test';

test('Service worker registers and serves .pmtiles from cache with Range', async ({ page }) => {
  await page.goto('/');

  // Wait for SW to be ready (registered in main.tsx)
  const ready = await page.evaluate(async () => {
    if (!('serviceWorker' in navigator)) return false;
    const reg = await navigator.serviceWorker.ready;
    return !!reg.active;
  });
  expect(ready).toBeTruthy();

  // Fetch the dummy pmtiles and cache it under pmtiles-cache
  const ok = await page.evaluate(async () => {
    const url = new URL('/dummy.pmtiles', location.origin).href;
    const r = await fetch(url);
    if (!r.ok) return false;
    const blob = await r.blob();
    const cache = await caches.open('pmtiles-cache');
    await cache.put(url, new Response(blob));
    return true;
  });
  expect(ok).toBeTruthy();

  // Now request a byte range; SW should respond from cache with 206
  const result = await page.evaluate(async () => {
    const r = await fetch('/dummy.pmtiles', { headers: { 'Range': 'bytes=0-3' } });
    const text = await r.text();
    return { status: r.status, cr: r.headers.get('content-range'), len: text.length, text };
  });

  expect(result.status).toBe(206);
  expect(result.cr).toBeTruthy();
  expect(result.len).toBe(4);
});
