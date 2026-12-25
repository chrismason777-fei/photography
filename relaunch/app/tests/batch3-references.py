import functools,threading,json
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
out=Path('/workspace/batch3-evidence');out.mkdir(exist_ok=True)
s=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(SimpleHTTPRequestHandler,directory='/workspace/photography/relaunch/app/dist'));threading.Thread(target=s.serve_forever,daemon=True).start()
seed=json.load(open('/workspace/photography/relaunch/app/src/seed.json'))
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']);c=b.new_context(viewport={'width':1180,'height':820});p=c.new_page();p.goto(f'http://127.0.0.1:{s.server_port}/');p.wait_for_selector('#nav button');p.get_by_role('button',name='Posing',exact=True).click()
 for mode in ['study','quick']:
  p.locator('[data-action=posePresentation][data-id='+mode+']').click()
  for pose in seed['poses']['poses']:
   p.locator('[data-action=poseFamily][data-id="'+pose['base_pose_family']+'"]').click();p.locator('[data-action=pose][data-id="'+pose['id']+'"]').first.click();p.locator('.individual-pose img').evaluate('(im)=>im.decode()');assert p.locator('.reference-detail h2').inner_text()==pose['name'];assert p.locator('.individual-pose img').evaluate('(im)=>im.naturalWidth>0')
  p.screenshot(path=str(out/('posing-'+mode+'.png')))
 p.get_by_role('button',name='Next pose',exact=True).click();assert p.locator('.reference-detail h2').inner_text()==seed['poses']['poses'][0]['name']
 p.locator('#nav').get_by_role('button',name='Studio',exact=True).click();p.locator('.studio-tabs:visible').get_by_role('button',name='Learn',exact=True).click();assert p.locator('#lab-style option').count()==8
 for style in seed['lighting_styles']:
  p.locator('#lab-style').select_option(style['id']);p.locator('.lab-target .reference-photo img').evaluate('(im)=>im.decode()')
  for mode in ['home','studio','comparison']:
   p.locator('.lab-toolbar [data-action=lightMode][data-id='+mode+']').click();assert p.locator('.setup-summary svg').count()>0
 p.screenshot(path=str(out/'lighting-compare.png'));p.get_by_role('button',name='Record your practice',exact=True).click();assert p.locator('[name=activities] option:checked').count()==1;p.get_by_role('button',name='Save',exact=True).click();p.get_by_role('button',name='Open in Virtual Studio',exact=True).click();p.get_by_role('button',name='Load lighting preset',exact=True).click();p.wait_for_function('document.querySelector("iframe")?.contentWindow.studioIntegration');f=p.frames[1];f.wait_for_function('document.querySelector("#preset").value==="low-key"');before=f.evaluate('studioExperiment.configuration()');p.locator('#nav').get_by_role('button',name='Studio',exact=True).click();p.locator('.studio-tabs:visible').get_by_role('button',name='Learn',exact=True).click();p.get_by_role('button',name='Open in Virtual Studio',exact=True).click();p.get_by_role('button',name='Keep current configuration',exact=True).click();assert f.evaluate('studioExperiment.configuration()')==before;p.locator('#nav').get_by_role('button',name='Studio',exact=True).click();p.locator('.studio-tabs:visible').get_by_role('button',name='Learn',exact=True).click()
 p.set_viewport_size({'width':820,'height':1180});assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');p.screenshot(path=str(out/'lighting-portrait.png'));p.evaluate('navigator.serviceWorker.ready');p.wait_for_timeout(2500);c.set_offline(True);p.reload();p.wait_for_selector('#nav button');p.get_by_role('button',name='Posing',exact=True).click()
 for pose in seed['poses']['poses']:
  p.locator('[data-action=poseFamily][data-id="'+pose['base_pose_family']+'"]').click();p.locator('[data-action=pose][data-id="'+pose['id']+'"]').first.click();p.locator('.individual-pose img').evaluate('(im)=>im.decode()')
 (out/'results.txt').write_text('PASS: 17 images in Study and Quick Reference; category and sequential navigation; eight lighting images and Home/Studio/Compare; practice prefill; portrait overflow; 17 offline images. Chromium only.');b.close()
s.shutdown()
