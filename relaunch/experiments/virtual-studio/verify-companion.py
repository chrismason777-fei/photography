import functools,threading,json,io,time,tempfile,shutil,subprocess,hashlib
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image,ImageStat,ImageChops
root=Path(__file__).resolve().parent;out=root/'reports/phase-0.2';out.mkdir(exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
 def translate_path(self,path):return super().translate_path(path.removeprefix('/studio'))
 def log_message(self,*a):pass
site=Path(tempfile.mkdtemp(prefix='studio-companion-upgrade-',dir='/workspace/scratch'));shutil.copytree(root/'dist',site,dirs_exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(site)));threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']);context=browser.new_context(viewport={'width':1180,'height':820},has_touch=True);page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/studio/');page.wait_for_function('Boolean(window.studioRecipes)');print('Loaded companion',flush=True)
 def setvalue(id,value):page.locator('#'+id).evaluate('(e,v)=>{e.value=v;e.dispatchEvent(new Event("input",{bubbles:true}))}',str(value))
 def config():return page.evaluate('studioExperiment.configuration()')
 initial=config()
 for mode in ['shoot','experiment','learn']:
  page.locator('[data-mode='+mode+']').click();assert config()==initial
 assert page.locator('.primary-controls input[type=range]').count()==4;assert not page.locator('#width').is_visible();assert not page.locator('#yaw').is_visible()
 page.locator('[data-mode=experiment]').click();page.locator('#background-group summary').first.click();page.locator('#adaptive').evaluate('(e)=>{e.checked=false;e.dispatchEvent(new Event("change"))}')
 results={}
 def capture(name):
  page.wait_for_timeout(650);page.locator('#portrait .viewport').screenshot(path=str(out/(name+'.png')));results[name]=config()
 for color,name in [('#080808','black'),('#696969','grey'),('#ffffff','white')]:
  page.locator('#background-preset').select_option(color);capture(name)
 for distance in [.4,2]:setvalue('background-distance',distance);capture('background-'+str(distance))
 assert results['black']['inputs']['exposure']==results['white']['inputs']['exposure']
 # Exercise every configuration field prior to saving.
 setvalue('sweep',-38);setvalue('raise',42);setvalue('reach',1.25);setvalue('power',.8);setvalue('head-turn',-12);setvalue('head-tilt',3);setvalue('feather-x',9);setvalue('camera-distance',1.2);setvalue('camera-fov',21);setvalue('ambient',.025);setvalue('exposure',.9)
 page.locator('#target').evaluate('(e)=>e.closest("details").open=true');page.locator('#target').select_option('manual');setvalue('target-x',.06);setvalue('target-y',1.4);setvalue('width',.52);setvalue('height',.72)
 original=config();capture('before-save');page.locator('#recipe-save').click();page.locator('[name=name]').fill('Home test');page.locator('[name=description]').fill('A private recipe');page.get_by_role('button',name='Save recipe',exact=True).click();page.wait_for_function('studioRecipes.count()===1');saved=page.evaluate('studioRecipes.export().recipes[0]');assert saved['configuration']==original;assert saved['thumbnail'].startswith('data:image/jpeg');thumb=Image.open(io.BytesIO(__import__('base64').b64decode(saved['thumbnail'].split(',')[1])));assert sum(ImageStat.Stat(thumb).var)>50;assert not saved['practice']['home']['practised'];assert not saved['practice']['studio']['practised']
 # Temporary changes never write to the saved recipe.
 setvalue('power',1.4);assert page.evaluate('studioRecipes.export().recipes[0].configuration.inputs.power')=='.8' or page.evaluate('studioRecipes.export().recipes[0].configuration.inputs.power')=='0.8'
 page.locator('#recipe-reset').click();assert config()==original;capture('after-recall');assert ImageChops.difference(Image.open(out/'before-save.png').convert('RGB'),Image.open(out/'after-recall.png').convert('RGB')).getbbox() is None
 page.locator('#recipe-library').click();page.get_by_role('button',name='Edit notes / name / photos').click();page.locator('[name=name]').fill('Renamed home');page.locator('[name=favourite]').check();page.locator('[name=shortlisted]').check();page.locator('[name=home-practised]').check();page.locator('[name=home-power]').fill('1/16 recorded at home');page.locator('[name=studio-practised]').check();page.locator('[name=studio-power]').fill('Separate strobe scale');page.locator('[name=home-confidence]').select_option('moderate');page.locator('[name=photos]').set_input_files(str(root/'reports/phase-0.1/frontal.png'));page.get_by_role('button',name='Save details').click();page.get_by_role('button',name='Duplicate',exact=True).first.wait_for();assert page.evaluate('studioRecipes.export().recipes[0].photos.length')==1
 page.get_by_role('button',name='Duplicate',exact=True).first.click();page.wait_for_function('studioRecipes.count()===2');page.get_by_role('button',name='Close',exact=True).click();page.locator('[data-mode=shoot]').click();assert page.locator('#recipe-select option').count()==3;page.locator('#recipe-next').click();assert config()==original
 setvalue('power',1);page.locator('#recipe-update').click();page.wait_for_function('studioRecipes.export().recipes.some(r=>r.id===document.querySelector("#recipe-select").value&&Number(r.configuration.inputs.power)===1)');setvalue('power',.8);page.locator('#recipe-update').click();page.wait_for_function('studioRecipes.export().recipes.some(r=>r.id===document.querySelector("#recipe-select").value&&Number(r.configuration.inputs.power)===.8)')
 # Complete export, duplicate-aware validated import, persistence and explicit delete.
 page.locator('#recipe-library').click()
 with page.expect_download() as downloaded:page.locator('#export-recipes').click()
 backup_path=out/'test-backup.json';downloaded.value.save_as(str(backup_path));backup=json.loads(backup_path.read_text());assert len(backup['recipes'])==2
 invalid_path=out/'invalid-test.json';invalid_path.write_text('{"format":"invalid"}');page.locator('#import-recipes').set_input_files(str(invalid_path));page.get_by_text('Unsupported recipe backup',exact=True).wait_for();assert page.evaluate('studioRecipes.count()')==2;invalid_path.unlink();page.locator('#import-recipes').set_input_files(str(backup_path));page.get_by_role('heading',name='Import preview').wait_for();page.locator('#duplicate-policy').select_option('skip');page.locator('#confirm-import').check();page.locator('#apply-import').click();page.get_by_role('heading',name='Personal lighting recipes').wait_for();assert page.evaluate('studioRecipes.count()')==2
 page.locator('#import-recipes').set_input_files(str(backup_path));page.get_by_role('heading',name='Import preview').wait_for();page.locator('#duplicate-policy').select_option('copy');page.locator('#confirm-import').check();page.locator('#apply-import').click();page.wait_for_function('studioRecipes.count()===4')
 page.get_by_role('button',name='Delete',exact=True).last.click();page.get_by_role('heading',name='Delete recipe').wait_for();assert page.evaluate('studioRecipes.count()')==4;page.locator('#confirm-delete').click();page.wait_for_function('studioRecipes.count()===3');page.get_by_role('button',name='Close',exact=True).click()
 page.reload();page.wait_for_function('Boolean(window.studioRecipes)');assert page.evaluate('studioRecipes.count()')==3;assert page.evaluate('studioRecipes.export().recipes.every(r=>r.photos.length===1)')
 page.locator('[data-mode=shoot]').click();page.locator('#recipe-next').click();assert config()==original;page.screenshot(path=str(out/'shoot-mode.png'),full_page=True)
 assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
 page.evaluate('navigator.serviceWorker.ready');context.set_offline(True);page.reload();page.wait_for_function('Boolean(window.studioRecipes)');assert page.evaluate('studioRecipes.count()')==3
 context.set_offline(False)
 before_upgrade=page.evaluate('studioRecipes.export().recipes')
 test_app=Path(tempfile.mkdtemp(prefix='studio-companion-build-',dir='/workspace/scratch'));shutil.copytree(root/'src',test_app/'src');shutil.copy2(root/'build.py',test_app/'build.py');shutil.copy2(root/'package.json',test_app/'package.json');(test_app/'node_modules').symlink_to(root/'node_modules',target_is_directory=True)
 with (test_app/'src/studio.js').open('a') as f:f.write('\n// Test release changes build content without changing photographic behaviour.\n')
 subprocess.run(['python3','build.py'],cwd=test_app,check=True,capture_output=True);shutil.copytree(test_app/'dist',site,dirs_exist_ok=True)
 page.get_by_role('button',name='Check for updates',exact=True).click();page.get_by_role('link',name='Open version 0.2.0').wait_for();page.get_by_role('link',name='Open version 0.2.0').click();page.wait_for_function('Boolean(window.studioRecipes)');assert page.evaluate('studioRecipes.export().recipes')==before_upgrade
 assert not errors,errors;backup_path.unlink();(out/'measurements.json').write_text(json.dumps({'background_states':results,'saved_configuration':original,'checks':'actual two-build same-origin update preserved exact recipe/photo records; modes, full recall, unchanged temporary state, rendered thumbnail, rename, duplicate, update, independent physical status, local photo, shortlist, skip/copy import, explicit delete, persistence and offline passed'},indent=2));browser.close()
server.shutdown();print('PASS: photographer companion and persistence scenarios',flush=True)
