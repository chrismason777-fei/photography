import functools,threading,json
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
out=Path('/workspace/batch1-validation');out.mkdir(exist_ok=True)
s=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(SimpleHTTPRequestHandler,directory='/workspace/photography/relaunch/app/dist'));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);c=b.new_context(viewport={'width':1180,'height':820});p=c.new_page();p.goto(f'http://127.0.0.1:{s.server_port}/');p.wait_for_selector('#nav button')
 p.get_by_role('button',name='Practice',exact=True).click();p.get_by_role('button',name='Record your practice',exact=True).click();p.screenshot(path=str(out/'practice-after.png'))
 assert p.locator('input[name=date]').count()==1
 p.locator('[name=objective]').fill('Synthetic batch one evidence');p.locator('[name=observations]').fill('Clear direction');p.locator('[name=competence]').select_option('satisfactory');p.locator('[name=confidence]').select_option('low');p.get_by_role('button',name='Save',exact=True).click();p.reload();p.get_by_role('button',name='Practice',exact=True).click();p.get_by_role('button',name='Open / edit',exact=True).click();assert p.locator('[name=objective]').input_value()=='Synthetic batch one evidence';assert p.locator('[name=confidence]').input_value()=='low';p.get_by_role('button',name='Close',exact=True).click()
 p.get_by_role('button',name='Posing',exact=True).click();imgs=p.locator('.individual-pose img');assert imgs.count()==17
 records=[]
 for i in range(17):
  img=imgs.nth(i);img.scroll_into_view_if_needed();img.evaluate('(im)=>im.decode()');assert img.evaluate('(im)=>im.complete && im.naturalWidth>0');records.append({'alt':img.get_attribute('alt'),'src':img.get_attribute('src')});p.screenshot(path=str(out/f'pose-{i+1:02}.png'))
 assert len(set(x['src'] for x in records))==17
 p.evaluate('navigator.serviceWorker.ready');p.wait_for_timeout(3000);c.set_offline(True);p.reload();p.wait_for_selector('#nav button');p.get_by_role('button',name='Posing',exact=True).click();p.locator('.individual-pose img').last.evaluate('(im)=>im.decode()');c.set_offline(False)
 p.set_viewport_size({'width':820,'height':1180});p.get_by_role('button',name='Practice',exact=True).click();p.get_by_role('button',name='Record your practice',exact=True).click();p.screenshot(path=str(out/'practice-portrait.png'))
 p.get_by_role('button',name='Close',exact=True).click();p.get_by_role('button',name='Backup',exact=True).click()
 with p.expect_download() as dl:p.get_by_role('button',name='Export complete backup',exact=True).click()
 backup=out/'synthetic-backup.json';dl.value.save_as(str(backup));p.locator('#restore').set_input_files(str(backup))
 with p.expect_download():p.get_by_role('button',name='Export safety copy',exact=True).click()
 p.locator('#confirmRestore').check();p.locator('#restoreNow').click();p.wait_for_timeout(500);p.get_by_role('button',name='Practice',exact=True).click();p.get_by_role('button',name='Open / edit',exact=True).click();assert p.locator('[name=objective]').input_value()=='Synthetic batch one evidence'
 (out/'results.json').write_text(json.dumps({'practice_create_edit_reload':'pass','independent_assessments':'pass','pose_decode_distinct':records,'offline_reload':'pass','physical_ipad':False},indent=2));b.close()
s.shutdown()
