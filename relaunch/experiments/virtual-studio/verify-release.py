import functools, threading, tempfile, shutil, json, os, time
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root = Path(__file__).parent.resolve()
site = Path(tempfile.mkdtemp(prefix='studio-version-recovery-', dir='/workspace/scratch'))
project = site / 'studio'
project.mkdir()
(project / 'index.html').write_text('<h1>Old controls</h1><label>Aim yaw<input></label><script>navigator.serviceWorker.register("./sw.js")</script>')
(project / 'sw.js').write_text('''self.addEventListener('install',e=>e.waitUntil(caches.open('old-studio').then(c=>c.addAll(['./','./index.html']))));self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));self.addEventListener('fetch',e=>e.respondWith(caches.match(e.request).then(async hit=>{if(hit)return hit;if(e.request.mode==='navigate'&&new URL(e.request.url).pathname===self.registration.scope.replace(location.origin,''))return caches.match('./index.html');return fetch(e.request)})));''')
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a): pass
server = ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(site)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base = f'http://127.0.0.1:{server.server_port}/studio/'
with sync_playwright() as pw:
 browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 context = browser.new_context(viewport={'width':1180,'height':820})
 page = context.new_page()
 page.goto(base)
 page.evaluate('navigator.serviceWorker.ready')
 page.reload()
 assert page.get_by_role('heading', name='Old controls').is_visible()
 shutil.copytree(root/'dist',project,dirs_exist_ok=True)
 for file in project.rglob('*'):
  if file.is_file():os.utime(file,(time.time()+2,time.time()+2))
 manifest=json.loads((project/'version.json').read_text())
 page.goto(base+manifest['entry'])
 page.get_by_text('Version 0.1.1',exact=True).wait_for()
 page.wait_for_function('Boolean(window.studioExperiment)')
 assert page.locator('#advanced').evaluate('(e)=>!e.open')
 assert not page.locator('#yaw').is_visible()
 for id in ['sweep','raise','reach','power','width','height']:
  assert page.locator('#'+id).is_visible(),id
 assert page.locator('#portrait').is_visible() and page.locator('#studio').is_visible()
 page.get_by_role('button',name='Check for updates',exact=True).click()
 page.get_by_text('Latest version is running.',exact=True).wait_for()
 page.evaluate('navigator.serviceWorker.ready')
 page.wait_for_function('''async expected => await new Promise(resolve => {const channel=new MessageChannel();let timer=setTimeout(()=>resolve(false),250);channel.port1.onmessage=e=>{clearTimeout(timer);resolve(e.data===expected)};navigator.serviceWorker.controller?.postMessage({type:'BUILD'},[channel.port2]);})''', arg=manifest['build'])
 page.reload()
 page.get_by_text('Version 0.1.1',exact=True).wait_for()
 page.wait_for_function('Boolean(window.studioExperiment)');print(page.evaluate('''async()=>({controller:navigator.serviceWorker.controller?.scriptURL,caches:await Promise.all((await caches.keys()).map(async n=>({n,urls:(await (await caches.open(n)).keys()).map(r=>r.url)})))})'''),flush=True);context.set_offline(True)
 page.reload()
 page.wait_for_function('Boolean(window.studioExperiment)')
 assert page.get_by_text('Version 0.1.1',exact=True).is_visible()
 page.screenshot(path=str(root/'reports/phase-0.1/versioned-controls.png'),full_page=True)
 browser.close()
server.shutdown()
print('PASS: cached legacy root bypass, version/build visible, mathematical controls collapsed, primary controls and Combined visible, manual version check, reload and offline startup')
