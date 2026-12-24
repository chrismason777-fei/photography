import functools,threading
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path(__file__).parent.resolve()
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root/'dist')));threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']);p=b.new_page(viewport={'width':1180,'height':820},has_touch=True);p.goto(f'http://127.0.0.1:{server.server_port}/');p.wait_for_function('Boolean(window.studioExperiment)');p.get_by_text('Move the light by touch',exact=True).click();pad=p.locator('#top-pad');pad.scroll_into_view_if_needed();rect=pad.bounding_box();before=p.evaluate('studioExperiment.snapshot()');p.touchscreen.tap(rect['x']+rect['width']*.75,rect['y']+rect['height']*.5);after=p.evaluate('studioExperiment.snapshot()');assert before['position']!=after['position'];assert before['camera']==after['camera'];assert abs(after['position'][0]-1)<.05
 for style in ['loop','butterfly','low-key']:
  p.locator('#preset').select_option(style);p.wait_for_timeout(600);p.locator('#portrait .viewport').screenshot(path=str(root/f'reports/phase-0.1/{style}.png'))
 assert p.locator('#preset option').count()==8
 p.locator('#head-chin').evaluate('(e)=>{e.value=5;e.dispatchEvent(new Event("input"))}');p.locator('#head-tilt').evaluate('(e)=>{e.value=4;e.dispatchEvent(new Event("input"))}');after=p.evaluate('studioExperiment.snapshot()');assert abs(after['head'][0])>.05 and abs(after['head'][2])>.05
 assert p.evaluate('document.documentElement.scrollWidth <= innerWidth');b.close()
server.shutdown();print('PASS: emulated touch pad changes light without moving portrait camera; eight presets; chin and tilt geometry; landscape')
