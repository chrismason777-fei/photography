"""Actual renderer/control checks, with one retained context and no real personal data."""
import functools,threading,hashlib,json
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1];out=root/'tests/studio-results'
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'dist')));threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']);p=b.new_page(viewport={'width':1180,'height':820},has_touch=True);p.goto(f'http://127.0.0.1:{server.server_port}/');p.wait_for_selector('h1');p.get_by_role('button',name='Virtual Studio',exact=True).click();p.wait_for_function('document.querySelector("iframe")?.contentWindow.studioIntegration');f=p.frames[1];f.locator('[data-mode=experiment]').click();f.locator('details').evaluate_all('(nodes)=>nodes.forEach(n=>n.open=true)');f.locator('#adaptive').uncheck()
 for style,slug in [('rembrandt','rembrandt'),('loop','loop'),('butterfly','butterfly'),('split','split'),('short','short'),('broad','broad'),('frontal','soft-frontal'),('low-key','low-key')]:
  f.locator('#preset').select_option(style);im=f.locator('#reference-content img');im.evaluate('(i)=>i.decode()');assert im.get_attribute('src').endswith('/lighting/'+slug+'.webp')
 f.locator('#preset').select_option('frontal');f.get_by_role('button',name='Portrait',exact=True).click();f.wait_for_timeout(800);before=f.locator('#portrait .viewport').screenshot();cfg=f.evaluate('studioExperiment.configuration()')
 f.locator('#feather-x').evaluate('(e)=>{e.value=12;e.dispatchEvent(new Event("input"))}');f.locator('#sweep').evaluate('(e)=>{e.value=-55;e.dispatchEvent(new Event("input"))}');f.wait_for_timeout(800);after=f.locator('#portrait .viewport').screenshot();assert before!=after;assert f.evaluate('studioExperiment.configuration().inputs["feather-x"]')=='12'
 f.get_by_role('button',name='Combined',exact=True).click();f.get_by_role('button',name='Top',exact=True).click();camera=f.evaluate('studioExperiment.snapshot().camera');f.locator('#top-pad').scroll_into_view_if_needed();rect=f.locator('#top-pad').bounding_box();position=f.evaluate('studioExperiment.snapshot().position');p.touchscreen.tap(rect['x']+rect['width']*.75,rect['y']+rect['height']*.5);assert f.evaluate('studioExperiment.snapshot().position')!=position;assert f.evaluate('studioExperiment.snapshot().camera')==camera
 f.get_by_role('button',name='Portrait',exact=True).click();f.wait_for_timeout(800);base=f.locator('#portrait .viewport').screenshot()
 for visibility in ['normal','translucent','outline']:
  f.locator('#equipment').select_option(visibility);f.wait_for_timeout(650);assert base==f.locator('#portrait .viewport').screenshot()
 stable=f.evaluate('studioExperiment.configuration()')
 for _ in range(4):
  p.get_by_role('button',name='Posing',exact=True).click();p.get_by_role('heading',name='Posing companion',exact=True).wait_for();p.get_by_role('button',name='Virtual Studio',exact=True).click();p.wait_for_function('!document.querySelector("#studio-host").hidden');assert p.locator('iframe').count()==1;assert f.locator('#views canvas').count()==1;assert f.evaluate('studioExperiment.configuration()')==stable
 f.locator('[data-mode=learn]').click();f.get_by_role('button',name='Combined',exact=True).click();p.screenshot(path=str(out/'learn.png'),full_page=True)
 f.locator('[data-mode=experiment]').click();f.locator('details').evaluate_all('(nodes)=>nodes.forEach(n=>n.open=true)');f.locator('#diag').check();f.locator('#benchmark').click();f.wait_for_function('!document.querySelector("#benchmark").disabled',timeout=90000);(out/'performance.txt').write_text(f.locator('#diagnostics').inner_text());b.close()
server.shutdown();print('PASS: eight live/reference associations, rendered change, feathering, emulated touch, camera independence, portrait-neutral equipment visibility, bounded repeated navigation')
