"""Targeted live-preview rendering and local photograph removal checks."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1180,'height':820},has_touch=True);p.goto('http://127.0.0.1:3000/');p.wait_for_function('Boolean(window.studioRecipes)')
 p.locator('[data-mode=experiment]').click();p.locator('details').evaluate_all('(nodes)=>nodes.forEach(n=>n.open=true)');p.locator('#adaptive').uncheck()
 p.locator('#top-pad').scroll_into_view_if_needed();rect=p.locator('#top-pad').bounding_box();before=p.evaluate('studioExperiment.snapshot()');p.touchscreen.tap(rect['x']+rect['width']*.75,rect['y']+rect['height']*.5);after=p.evaluate('studioExperiment.snapshot()');assert before['position']!=after['position'];assert before['camera']==after['camera']
 p.locator('#preset').select_option('rembrandt');p.wait_for_timeout(800);p.locator('#portrait .viewport').screenshot(path=str(root/'reports/phase-0.2/rembrandt-target.png'))
 for view in ['Top','Side','Perspective']:
  old=p.evaluate('studioExperiment.snapshot().camera');p.get_by_role('button',name=view,exact=True).click();assert old==p.evaluate('studioExperiment.snapshot().camera')
 p.locator('#recipe-save').click();p.locator('[name=name]').fill('Photo removal test');p.get_by_role('button',name='Save recipe',exact=True).click();p.wait_for_function('studioRecipes.count()===1');p.locator('#recipe-library').click();p.get_by_role('button',name='Edit notes / name / photos').click();p.locator('[name=photos]').set_input_files(str(root/'reports/phase-0.2/white.png'));p.get_by_role('button',name='Save details').click();p.get_by_role('button',name='Edit notes / name / photos').wait_for();assert p.evaluate('studioRecipes.export().recipes[0].photos.length')==1
 p.get_by_role('button',name='Edit notes / name / photos').click();p.locator('[name=remove-photo]').check();p.get_by_role('button',name='Save details').click();p.get_by_role('button',name='Edit notes / name / photos').wait_for();assert p.evaluate('studioRecipes.export().recipes[0].photos.length')==0;p.get_by_role('button',name='Close',exact=True).click()
 p.get_by_role('button',name='Combined',exact=True).click();p.locator('#preset').select_option('frontal');p.locator('details').evaluate_all('(nodes)=>nodes.forEach(n=>n.open=true)');p.locator('#diag').check();p.locator('#benchmark').click();p.wait_for_function('!document.querySelector("#benchmark").disabled',timeout=90000);(root/'reports/phase-0.2/performance.txt').write_text(p.locator('#diagnostics').inner_text())
 b.close()
print('PASS: photo removal, independent cameras and live-preview benchmark')
