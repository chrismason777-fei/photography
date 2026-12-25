"""User-facing smoke regression, using the consolidated navigation."""
from playwright.sync_api import sync_playwright
from workspace_helpers import navigate
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1180,'height':820});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:3000/');page.wait_for_selector('h1');navigate(page,'Develop');page.get_by_role('button',name='Explore module',exact=True).first.click();assert page.locator('#programme option').count()==6
 count=0
 for value in page.locator('#programme option').evaluate_all('(xs)=>xs.map(x=>x.value)'):
  page.locator('#programme').select_option(value);page.locator('#learning-module').select_option('');count+=page.locator('.activity-choice').count()
 assert count==48
 navigate(page,'My Plan');page.locator('.activity-choice').first.click();page.get_by_role('button',name='Schedule and assess',exact=True).click();page.locator('[name=month]').fill('2027-02');page.get_by_role('button',name='Save',exact=True).click();page.locator('#modal').wait_for(state='hidden');page.locator('#month').fill('2027-02');page.locator('#month').dispatch_event('change');assert page.locator('.activity-choice').count()==1
 page.reload();page.wait_for_selector('h1');navigate(page,'Posing');assert page.locator('.pose-family-choice').count()==6;name=page.locator('.reference-detail h2').inner_text();page.get_by_role('button',name='Next pose',exact=True).click();assert page.locator('.reference-detail h2').inner_text()!=name;assert page.locator('.cue').is_visible()
 navigate(page,'Lighting Lab');page.get_by_role('button',name='Record configuration',exact=True).click();page.locator('[name=title]').fill('Repeatable baseline');page.get_by_role('button',name='Save',exact=True).click();page.locator('#modal').wait_for(state='hidden');assert page.get_by_text('Repeatable baseline',exact=True).is_visible()
 navigate(page,'Practice');page.get_by_role('button',name='Record your practice',exact=True).click();page.locator('[name=objective]').fill('Test direction');page.get_by_role('button',name='Save',exact=True).click();page.locator('#modal').wait_for(state='hidden');page.reload();page.wait_for_selector('h1');navigate(page,'Practice');assert page.get_by_text('Test direction',exact=True).first.is_visible()
 navigate(page,'Business');page.get_by_role('button',name='Pricing and costs',exact=True).click();page.locator('[data-cost=price]').fill('300');page.locator('[data-cost=price]').dispatch_event('change');page.locator('[data-cost=hours]').fill('5');page.locator('[data-cost=hours]').dispatch_event('change');assert '60.00' in page.locator('#economics').inner_text()
 navigate(page,'My Plan');page.screenshot(path='tests/ipad-landscape.png',full_page=True);assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');page.evaluate('navigator.serviceWorker.ready');page.wait_for_timeout(1200);page.context.set_offline(True);page.reload();page.wait_for_selector('h1');assert page.locator('#nav').get_by_role('button',name='Develop',exact=True).is_visible();assert not errors,errors
 print('PASS browser: six programmes/48 activities, scheduling, persistence, pose transitions, lighting, practice, economics and offline');b.close()
