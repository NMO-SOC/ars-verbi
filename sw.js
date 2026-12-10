// Offline support: network first, so students always get the latest page; the last copy is the fallback.
const C = "ars-verbi";
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== "GET" || u.origin !== location.origin || u.pathname.includes("question")) return;
  e.respondWith(fetch(r).then(res => {
    if (res.ok) { const c = res.clone(); caches.open(C).then(k => k.put(r, c)); }
    return res;
  }).catch(() => caches.match(r)));
});
