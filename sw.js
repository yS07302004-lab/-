// 論文アーカイブ：オフラインでも開けるように、ページとデータを端末に保存する
const CACHE = "paper-archive-v5";
const CORE = ["./", "index.html", "papers.json", "mine.json", "glossary.json", "abstracts-ja.json", "icon-180.png"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});
// 同じサイトのファイルは「ネット優先、つながらなければ保存した分」を返す
self.addEventListener("fetch", (e) => {
  const req = e.request;
  const url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== self.location.origin) return;
  const key = url.origin + url.pathname; // ?t=… の違いは無視して1つにまとめる
  e.respondWith(
    fetch(req).then((res) => {
      if (res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(key, copy)); }
      return res;
    }).catch(() => caches.match(key).then((hit) => hit
      || (req.mode === "navigate" ? caches.match(new URL("./", self.registration.scope).href) : null)
      || Response.error()))
  );
});
