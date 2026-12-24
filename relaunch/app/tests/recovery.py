import json
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1180,'height':820});page.goto('http://127.0.0.1:3000/');page.wait_for_selector('h1')
 page.get_by_role('button',name='New activity',exact=True).click();page.locator('[name=title]').fill('Custom direction');page.get_by_role('button',name='Save',exact=True).click();page.get_by_role('button',name='Unscheduled',exact=True).click();page.get_by_text('Custom direction',exact=True).wait_for()
 page.get_by_role('button',name='Portfolio',exact=True).click();page.get_by_role('button',name='Edit portfolio review').click();page.locator('[name=readiness]').select_option('not_ready');page.locator('[name=rationale]').fill('Need consistent set');page.locator('[name=decision_date]').fill('2027-01-04');page.get_by_role('button',name='Save',exact=True).click()
 page.get_by_role('button',name='Business',exact=True).click();page.get_by_role('button',name='Commercial readiness').click();page.locator('[name=readiness]').select_option('not_ready');page.locator('[name=rationale]').fill('Demand untested');page.locator('[name=decision_date]').fill('2027-01-04');page.get_by_role('button',name='Save',exact=True).click()
 page.get_by_role('button',name='Backup',exact=True).click()
 with page.expect_download() as dl:page.get_by_role('button',name='Export complete backup').click()
 dl.value.save_as('tests/test-backup.json');data=json.loads(Path('tests/test-backup.json').read_text());assert len(data['state']['activities'])==49;assert data['state']['commercial']['readiness']=='not_ready';assert data['state']['portfolio']['readiness']=='not_ready'
 page.locator('#restore').set_input_files('tests/test-backup.json');page.get_by_role('heading',name='Restore preview').wait_for()
 with page.expect_download():page.get_by_role('button',name='Export safety copy').click()
 page.locator('#confirmRestore').check();page.locator('#restoreNow').click();page.wait_for_timeout(300);page.reload();page.wait_for_selector('h1')
 # A nested URL routes to the same static build, testing relative asset resolution.
 def nested(route):
  rel=route.request.url.split('/photography/')[1] or 'index.html';f=Path('dist')/rel
  if f.is_file():route.fulfill(path=str(f))
  else:route.fulfill(status=404,body='Not found')
 page=b.new_page(service_workers='block');page.route('**/photography/**',nested);page.goto('http://127.0.0.1:3000/photography/');page.wait_for_selector('h1');assert page.locator('h1').inner_text()=='My Plan'
 print('Browser: custom activity, independent manual readiness, backup export/preview/safety/restore, reload and nested asset paths passed');b.close();Path('tests/test-backup.json').unlink()
