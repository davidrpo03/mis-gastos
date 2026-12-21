// Abre desde la copia del celular y busca la versión nueva por detrás. Subir C en cada publicación.
const P='misgastos-',C=P+'v33',F=['./','index.html','manifest.json','apple-touch-icon.png','icon-192.png','icon-512.png','fonts/Geist-Variable.woff2','fonts/GeistMono-Variable.woff2'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(F.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting()))});
// Solo borra cachés de esta app: otras apps del mismo dominio guardan las suyas aquí.
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith(P)&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const q=e.request;if(q.method!=='GET'||!q.url.startsWith(self.location.origin))return;
 const c=caches.open(C),net=c.then(k=>fetch(q,{cache:'no-cache'}).then(r=>r.ok?k.put(q,r.clone()).then(()=>r):r));
 e.waitUntil(net.catch(()=>{}));
 e.respondWith(c.then(k=>k.match(q,{ignoreSearch:true})).then(r=>r||net))});
