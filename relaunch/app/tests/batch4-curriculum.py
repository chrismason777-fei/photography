import functools,threading,json
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
out=Path('/workspace/batch4-evidence');out.mkdir(exist_ok=True)
s=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(SimpleHTTPRequestHandler,directory='/workspace/photography/relaunch/app/dist'));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);c=b.new_context(viewport={'width':1180,'height':820});p=c.new_page();p.goto(f'http://127.0.0.1:{s.server_port}/');p.wait_for_selector('.learning-workspace');p.screenshot(path=str(out/'my-plan-after.png'))
 p.get_by_role('button',name='Next month',exact=True).click();assert p.locator('#month').input_value()=='2027-02';p.get_by_role('button',name='Previous month',exact=True).click()
 p.get_by_role('button',name='Develop',exact=True).click();p.get_by_role('button',name='Explore module',exact=True).first.click();programmes=p.locator('#programme option').evaluate_all('(xs)=>xs.map(x=>x.value)');assert len(programmes)==6;count=0
 for pr in programmes:
  p.locator('#programme').select_option(pr);p.locator('#learning-module').select_option('');count+=p.locator('.activity-choice').count();assert p.get_by_role('heading',name='What to observe',exact=True).count()==1;assert p.get_by_role('heading',name='Troubleshooting',exact=True).count()==1;p.screenshot(path=str(out/(pr+'-learning.png')),full_page=True)
 assert count==48
 p.locator('#programme').select_option('P01');p.screenshot(path=str(out/'develop-after.png'));p.locator('#learning-module').select_option('P01-M02');assert p.locator('.activity-choice').count()>0;p.locator('#learning-module').select_option('');title=p.locator('.learning-panel h2').inner_text();p.get_by_role('button',name='Record your practice',exact=True).click();assert p.locator('[name=objective]').input_value();assert p.locator('[name=activities] option:checked').count()==1;p.locator('[name=observations]').fill('Synthetic batch two notes');p.locator('[name=confidence]').select_option('low');p.get_by_role('button',name='Save',exact=True).click();assert p.locator('.learning-panel h2').inner_text()==title;assert 'Synthetic batch two notes' not in p.locator('.learning-panel').inner_text() # previous attempt opens for details
 p.get_by_role('button',name='Review practice',exact=True).click();assert p.locator('[name=observations]').input_value()=='Synthetic batch two notes';p.get_by_role('button',name='Close',exact=True).click()
 p.get_by_role('button',name='Posing Companion',exact=True).click();p.get_by_role('button',name='Return to activity',exact=True).click();assert p.locator('.learning-panel h2').inner_text()==title
 p.get_by_role('button',name='Schedule and assess',exact=True).click();p.locator('[name=month]').fill('2027-03');p.locator('[name=status]').select_option('in_progress');p.get_by_role('button',name='Save',exact=True).click();p.get_by_role('button',name='View My Plan',exact=True).click();p.locator('#month').fill('2027-03');p.locator('#month').dispatch_event('change');assert p.locator('.plan-summary').inner_text().find('1 in progress')>=0
 p.screenshot(path=str(out/'learning-after.png'));p.set_viewport_size({'width':820,'height':1180});assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');p.screenshot(path=str(out/'portrait-after.png'));p.evaluate('navigator.serviceWorker.ready');p.wait_for_timeout(2500);c.set_offline(True);p.reload();p.wait_for_selector('.learning-workspace');c.set_offline(False)
 (out/'results.txt').write_text('PASS: six programmes, 48 activities, modules, month navigation, scheduling/status, practice prefill/save/edit, return context, portrait overflow and offline reload. Synthetic browser only.');b.close()
s.shutdown()
