from pathlib import Path
from workspace_helpers import navigate
import json
from PIL import Image
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1];registry=json.loads((root/'reference-assets.json').read_text());assert len(registry['assets'])==14
for a in registry['assets']:
 image=Image.open(root/'src'/a['file']);assert image.size==(a['width'],a['height']);assert (root/'src'/a['file']).stat().st_size==a['bytes']
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);ctx=browser.new_context(viewport={'width':1180,'height':820});page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto('http://127.0.0.1:3000/');page.wait_for_selector('h1');page.evaluate('navigator.serviceWorker.ready');page.reload();page.wait_for_selector('h1');navigate(page,'Lighting Lab');assert page.locator('#lab-style option').count()==8
 for value in page.locator('#lab-style option').evaluate_all('(xs)=>xs.map(x=>x.value)'):
  page.locator('#lab-style').select_option(value);page.locator('.lab-target .reference-photo img').evaluate('(im)=>im.decode()')
 page.locator('.lab-full-guide>summary').click();assert page.locator('.lab-full-guide svg').count()==4;page.locator('.lab-target .photo-open').click();assert page.locator('#photo-viewer').is_visible();assert page.locator('#photo-viewer').evaluate('(e)=>Math.abs(e.getBoundingClientRect().width-innerWidth)<2');page.get_by_role('button',name='Return to instructions').click();assert page.locator('#photo-viewer').is_hidden();page.screenshot(path=str(root/'tests/lighting-illustration.png'),full_page=True)
 navigate(page,'Posing');poses=json.loads((root/'src/seed.json').read_text())['poses']['poses'];images=set()
 for pose in poses:
  page.locator('[data-action=poseFamily][data-id="'+pose['base_pose_family']+'"]').click();page.locator('[data-action=pose][data-id="'+pose['id']+'"]').first.click();page.locator('.individual-pose img').evaluate('(im)=>im.decode()');images.add(page.locator('.individual-pose img').get_attribute('src'))
 assert len(images)==17
 page.locator('[data-action=poseFamily]').first.click();assert page.get_by_text('Angled standing base — individual pose reference',exact=True).is_visible();assert page.locator('.cue').is_visible()
 # Verify approved bundled assets do not replace an existing personal photo.
 page.evaluate('''async()=>{let db=await new Promise(r=>{let q=indexedDB.open('portrait-relaunch',1);q.onsuccess=()=>r(q.result)});let s=await new Promise(r=>{let q=db.transaction('state').objectStore('state').get('main');q.onsuccess=()=>r(q.result)});s.poses[0].image='data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a0u0AAAAASUVORK5CYII=';await new Promise(r=>{let t=db.transaction('state','readwrite');t.objectStore('state').put(s,'main');t.oncomplete=r});db.close()}''');page.reload();page.wait_for_selector('h1');page.get_by_role('button',name='Posing',exact=True).click();assert page.locator('img.evidence').count()==1;assert page.locator('.reference-photo img').count()==1;page.locator('img.evidence').click();assert page.locator('#photo-viewer').is_visible();page.get_by_role('button',name='Return to instructions').click()
 ctx.set_offline(True);page.reload();page.wait_for_selector('h1');navigate(page,'Lighting Lab');page.locator('.reference-photo img').first.wait_for();base=page.locator('.reference-photo img').first.get_attribute('src').split('/assets/')[0];paths=[a['file'] for a in registry['assets']];assert page.evaluate('async ({base,paths})=>{for(const p of paths){let r=await fetch(base+"/"+p);if(!r.ok)return false;}return true}',{'base':base,'paths':paths});assert not errors,errors;browser.close()
print('PASS: 14 exact crops, eight lighting images, six families across 17 variations, full-screen viewer, local-photo preservation and all assets offline')
