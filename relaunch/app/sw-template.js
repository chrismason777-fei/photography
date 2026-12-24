const BUILD=__BUILD__,CACHE='portrait-release-'+BUILD,FILES=__FILES__;
const ROOT=new URL('./',self.registration.scope),SHELL=new URL('index.html',ROOT).href;
const offline=()=>new Response('<!doctype html><meta name="viewport" content="width=device-width"><title>Portrait Relaunch — reconnect</title><h1>Reconnect to reopen Portrait Relaunch</h1><p>The offline application files are unavailable. Your saved records have not been deleted. Reconnect and reload this page. Do not clear website data.</p><button onclick="location.reload()">Try again</button>',{status:503,headers:{'Content-Type':'text/html; charset=utf-8'}});
self.addEventListener('install',event=>event.waitUntil((async()=>{
 const cache=await caches.open(CACHE);
 try{for(const path of FILES){const url=new URL(path,ROOT);const response=await fetch(new Request(url,{cache:'reload'}));if(!response.ok)throw Error(path);await cache.put(url,response);}}
 catch(error){await caches.delete(CACHE);throw error;}
 // Repair an evicted predecessor shell after fully caching the replacement.
 // Do not reload any open page or touch IndexedDB. Normal updates still wait for Update Now.
 if(self.registration.active){let predecessorShell=false;for(const name of await caches.keys())if(name!==CACHE&&name.startsWith('portrait-')){const old=await caches.open(name);if(await old.match(SHELL)){predecessorShell=true;break;}}if(!predecessorShell)await self.skipWaiting();}
})()));
self.addEventListener('message',event=>{if(event.data?.type==='READY')event.waitUntil((async()=>{let ready=true;const c=await caches.open(CACHE);for(const path of FILES)if(!await c.match(new URL(path,ROOT)))ready=false;event.ports[0]?.postMessage({build:BUILD,ready});})());if(event.data?.type==='ACTIVATE')event.waitUntil(self.skipWaiting());});
self.addEventListener('activate',event=>event.waitUntil(self.clients.claim()));
self.addEventListener('fetch',event=>{
 const url=new URL(event.request.url);if(event.request.method!=='GET'||url.origin!==ROOT.origin)return;
 if(url.pathname===new URL('version.json',ROOT).pathname){event.respondWith(fetch(event.request,{cache:'no-store'}));return;}
 event.respondWith((async()=>{
  let cache;try{cache=await caches.open(CACHE);}catch{}
  if(event.request.mode==='navigate' && url.pathname.includes('/releases/') && url.pathname.endsWith('/virtual-studio/index.html')){
   try{const hit=await cache?.match(event.request)||await caches.match(event.request);if(hit)return hit;const response=await fetch(event.request);if(response.ok)return response;}catch{}
   return new Response('Virtual Studio assets unavailable. Reconnect to complete the application download.',{status:503,headers:{'Content-Type':'text/plain'}});
  }
  if(event.request.mode==='navigate'){
   try{const shell=await cache?.match(SHELL);if(shell)return shell;}catch{}
   // A missing/evicted cache must never resolve respondWith to undefined.
   try{const response=await fetch(new Request(SHELL,{cache:'reload'}));if(response.ok){try{await cache?.put(SHELL,response.clone());}catch{}return response;}}catch{}
   return offline();
  }
  try{const hit=await cache?.match(event.request)||await caches.match(event.request);if(hit)return hit;}catch{}
  try{return await fetch(event.request);}catch{return new Response('Resource unavailable offline',{status:503,headers:{'Content-Type':'text/plain'}});}
 })());
});
