import functools,threading,json,time
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image,ImageStat,ImageChops
root=Path(__file__).parent.resolve();out=root/'reports/phase-0.1';out.mkdir(exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
 def translate_path(self,path):return super().translate_path(path.removeprefix('/virtual-studio'))
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root/'dist')));threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']);ctx=browser.new_context(viewport={'width':1180,'height':820});p=ctx.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto(f'http://127.0.0.1:{server.server_port}/virtual-studio/');p.wait_for_function('Boolean(window.studioExperiment)');p.evaluate('navigator.serviceWorker.ready');print('Loaded',p.evaluate('studioExperiment.snapshot()'),flush=True)
 def setvalue(id,value):
  p.locator('#'+id).evaluate('(e,v)=>{e.value=v;e.dispatchEvent(new Event("input",{bubbles:true}))}',str(value))
 def settle():p.wait_for_timeout(650)
 def snapshot(name):
  settle();p.locator('#portrait .viewport').screenshot(path=str(out/(name+'.png')));return p.evaluate('studioExperiment.snapshot()')
 p.locator('details').evaluate_all('(nodes)=>nodes.forEach(n=>n.open=true)');p.locator('#adaptive').uncheck();p.get_by_role('button',name='Portrait',exact=True).click();observations={}
 for style in ['frontal','rembrandt','split','short','broad']:
  p.locator('#preset').select_option(style);observations[style]=snapshot(style)
 p.locator('#preset').select_option('rembrandt');setvalue('feather-x',12);setvalue('sweep',35);state=p.evaluate('studioExperiment.snapshot()');assert state['feather']['x']==12
 expected=p.evaluate('''()=>{let s=studioExperiment.snapshot(),d=s.face.map((v,i)=>v-s.position[i]);return Math.atan2(d[0],d[2])*180/Math.PI+12}''');assert abs(expected-state['aim'][0])<.001
 p.locator('#auto-aim').uncheck();aim=state['aim'];setvalue('sweep',50);assert p.evaluate('studioExperiment.snapshot().aim')==aim
 p.locator('#preset').select_option('rembrandt');setvalue('width',.15);setvalue('height',.2)
 for distance in [.75,1.5]:setvalue('reach',distance);observations['distance-'+str(distance)]=snapshot('distance-'+str(distance))
 setvalue('reach',1.1)
 for power in [.3,1.2]:setvalue('power',power);snapshot('power-'+str(power))
 setvalue('power',.9)
 for width in [.18,.55,1.1]:setvalue('width',width);setvalue('height',width*1.1);observations['size-'+str(width)]=snapshot('size-'+str(width))
 # Measure mean face luminance in a fixed crop. Compare the same camera and material.
 stats={}
 for f in out.glob('*.png'):
  im=Image.open(f).convert('RGB');w,h=im.size;crop=im.crop((int(w*.34),int(h*.25),int(w*.66),int(h*.67)));stats[f.stem]=sum(ImageStat.Stat(crop).mean)/3
 assert stats['distance-0.75']>stats['distance-1.5'];assert stats['power-1.2']>stats['power-0.3']
 # A second modifier comparison matches mean face brightness by changing relative output only.
 reference=stats['size-0.18']
 for width in [.55,1.1]:
  setvalue('width',width);setvalue('height',width*1.1);low,high=.05,2
  for _ in range(5):
   power=(low+high)/2;setvalue('power',power);settle();image=p.locator('#portrait .viewport').screenshot();import io;im=Image.open(io.BytesIO(image)).convert('RGB');w,h=im.size;mean=sum(ImageStat.Stat(im.crop((int(w*.34),int(h*.25),int(w*.66),int(h*.67)))).mean)/3
   if mean<reference:low=power
   else:high=power
  observations['matched-'+str(width)]=snapshot('matched-'+str(width));stats['matched-'+str(width)]=mean
 p.get_by_role('button',name='Combined',exact=True).click();p.locator('#preset').select_option('frontal');before=snapshot('visibility-before')
 base=p.locator('#portrait .viewport').screenshot()
 for mode in ['outline','normal','translucent']:
  p.locator('#equipment').select_option(mode);settle();assert base==p.locator('#portrait .viewport').screenshot()
 for view in ['Top','Side','Front','Perspective']:
  p.get_by_role('button',name=view,exact=True).click();settle();assert p.evaluate('studioExperiment.snapshot().camera')==before['camera'];assert base==p.locator('#portrait .viewport').screenshot()
 p.locator('#top-pad').evaluate('(e)=>e.closest("details").open=true');pad=p.locator('#top-pad');pad.scroll_into_view_if_needed();rect=pad.bounding_box();p.mouse.move(rect['x']+80,rect['y']+90);p.mouse.down();p.mouse.move(rect['x']+160,rect['y']+110,steps=4);p.mouse.up();assert p.evaluate('studioExperiment.snapshot().position')!=before['position']
 p.locator('#camera-distance').evaluate('(e)=>e.closest("details").open=true');setvalue('camera-distance',1.35);assert abs(p.evaluate('studioExperiment.snapshot().camera[2]')-1.35)<.001;p.locator('#reset-camera').click()
 p.get_by_role('button',name='Expand portrait',exact=True).click();assert p.locator('#studio').is_hidden();assert p.locator('#power').is_visible();p.get_by_role('button',name='Return to combined').click();p.locator('#preset').select_option('frontal');p.screenshot(path=str(out/'interface.png'),full_page=True)
 p.locator('#benchmark').evaluate('(e)=>e.closest("details").open=true');p.locator('#benchmark').click();p.wait_for_function('!document.querySelector("#benchmark").disabled',timeout=90000);(out/'performance.txt').write_text(p.locator('#diagnostics').inner_text())
 ctx.set_offline(True);p.reload();p.wait_for_function('Boolean(window.studioExperiment)');assert not errors,errors
 (out/'measurements.json').write_text(json.dumps({'states':observations,'mean_face_luminance':stats,'checks':'auto aim and feathering, manual aim, pad, independent cameras, pixel-identical equipment modes/viewpoints, physical camera distance, offline nested path passed'},indent=2));browser.close()
server.shutdown();print('PASS',stats,flush=True)
