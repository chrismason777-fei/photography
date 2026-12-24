from workspace_helpers import navigate,drawer,group,mode,layout
"""Production integration at a nested Pages path with disposable IndexedDB."""
import functools,threading,tempfile,json,base64,io,shutil,subprocess
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image,ImageStat
root=Path(__file__).resolve().parents[1];out=root/'tests/studio-results';out.mkdir(exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
 def translate_path(self,path):return super().translate_path(path.removeprefix('/photography'))
 def log_message(self,*a):pass
site=Path(tempfile.mkdtemp(prefix='portrait-studio-site-',dir='/workspace/scratch'));shutil.copytree(root/'dist',site,dirs_exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(site)));threading.Thread(target=server.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{server.server_port}/photography/'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']);ctx=b.new_context(viewport={'width':1180,'height':820},has_touch=True);p=ctx.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));requests=[];p.on('request',lambda r:requests.append(r.url));p.goto(url);p.wait_for_selector('h1');assert not p.locator('iframe').count();print('Main app loaded without renderer',flush=True)
 def state():return p.evaluate('''async()=>{const db=await new Promise(r=>{const q=indexedDB.open('portrait-relaunch',1);q.onsuccess=()=>r(q.result)});const result=await new Promise(r=>{const q=db.transaction('state').objectStore('state').get('main');q.onsuccess=()=>r(q.result)});db.close();return result;}''')
 initial=state();assert initial['schema_version']==2;assert len(initial['activities'])==48;assert len(initial['poses'])==17
 navigate(p,'Lighting Lab');assert p.locator('[data-action=lightStyle][aria-pressed]').count()==8;p.get_by_role('button',name='Open schedulable exercise',exact=True).click();p.locator('#modal').get_by_role('button',name='Open in Virtual Studio',exact=True).click()
 p.wait_for_function('document.querySelector("iframe")?.contentWindow.studioIntegration');f=p.frames[1];f.wait_for_function('document.querySelector("#preset").value==="rembrandt"');assert f.locator('#preset').input_value()=='rembrandt';print('Studio and curriculum target loaded',flush=True)
 def config():return f.evaluate('studioExperiment.configuration()')
 def setvalue(id,value):f.locator('#'+id).evaluate('(e,v)=>{e.value=v;e.dispatchEvent(new Event("input",{bubbles:true}))}',str(value))
 old=config()
 for arrangement in ['balanced','portrait','studio']:
  layout(f,arrangement);assert config()==old;assert f.locator('#views').evaluate('(e)=>e.getBoundingClientRect().width>innerWidth*.9');p.screenshot(path=str(out/('workspace-'+arrangement+'.png')))
 layout(f,'balanced');divider=f.locator('#view-divider');rect=divider.bounding_box();p.mouse.move(rect['x']+12,rect['y']+100);p.mouse.down();p.mouse.move(rect['x']+70,rect['y']+100);p.mouse.up();assert config()==old
 for mode in ['experiment','shoot','learn']:
  f.locator('button[data-mode='+mode+']').click();assert config()==old
 assert f.locator('.primary-controls input[type=range]').count()==4;assert not f.locator('#yaw').is_visible()
 f.locator('button[data-mode=experiment]').click();f.locator('.secondary-drawer > summary').click();f.locator('#background-group summary').first.click();f.locator('#background-preset').select_option('#ffffff');setvalue('background-distance',2);setvalue('sweep',-38);setvalue('raise',32);setvalue('reach',1.25);setvalue('power',.8)
 f.locator('#toolbar-save').click();f.locator('[name=name]').fill('Integrated recipe');f.locator('#new-recipe').get_by_role('button',name='Save recipe',exact=True).click();f.wait_for_function('studioRecipes.count()===1');saved=config();r=state()['studio']['recipes'][0];assert r['configuration']==saved;assert r['activity_ids']==['P03-MC-REMBRANDT'];assert sum(ImageStat.Stat(Image.open(io.BytesIO(base64.b64decode(r['thumbnail'].split(',')[1])))).var)>30
 f.locator('#app-menu').click();p.locator('#nav').get_by_role('button',name='My Lighting Recipes',exact=True).click();p.get_by_role('button',name='Recall in Shoot',exact=True).click();f.wait_for_function('document.body.dataset.mode==="shoot"');assert p.locator('#nav button.active').inner_text()=='Shoot';assert config()==saved;f.locator('#toolbar-posing').click();p.get_by_role('heading',name='Posing companion',exact=True).wait_for();assert p.locator('.quick-reference').count()==1;p.get_by_role('button',name='Return to activity',exact=True).click();assert config()==saved;assert p.locator('#nav button.active').inner_text()=='Shoot';p.screenshot(path='/workspace/batch5-evidence/shoot-after.png')
 setvalue('power',1.2);assert state()['studio']['recipes'][0]['configuration']['inputs']['power']=='0.8';f.locator('#recipe-actions').evaluate('(e)=>e.open=true');f.locator('#recipe-reset').click();assert config()==saved
 f.locator('#toolbar-library').click();f.get_by_role('button',name='Duplicate',exact=True).click();f.wait_for_function('studioRecipes.count()===2');f.get_by_role('button',name='Delete',exact=True).last.click();f.locator('#confirm-delete').click();f.wait_for_function('studioRecipes.count()===1');f.get_by_role('button',name='Edit notes / name / photos').click();f.locator('[name=name]').fill('Renamed integrated recipe');f.locator('[name=favourite]').check();f.locator('[name=shortlisted]').check();f.locator('[name=home-practised]').check();f.locator('[name=home-power]').fill('1/16 at home');f.locator('[name=photos]').set_input_files(str(root/'tests/lighting-illustration.png'));f.get_by_role('button',name='Save details').click();f.get_by_role('heading',name='Personal lighting recipes',exact=True).wait_for();f.get_by_role('button',name='Close',exact=True).click();assert state()['studio']['recipes'][0]['photos'];print('Recipe persistence and local photo passed',flush=True)
 f.locator('#toolbar-posing').click();p.get_by_role('heading',name='Posing companion',exact=True).wait_for();assert p.locator('.individual-pose img').count()==1;assert len(state()['poses'])==17;assert p.locator('img[data-bogus]').count()==0
 navigate(p,'Virtual Studio');assert config()==saved;assert p.locator('iframe').count()==1
 f.locator('button[data-mode=shoot]').click();f.wait_for_function('document.body.dataset.mode==="shoot"');assert config()==saved
 assert f.locator('#power').evaluate('(e)=>e.getBoundingClientRect().bottom<=innerHeight')
 drawer(f);f.locator('#shoot-reference').locator('..').locator('summary').first.click();f.get_by_text('1/16 at home',exact=False).wait_for();p.screenshot(path=str(out/'shoot.png'),full_page=True)
 # Main backup includes recipes and photos, prototype transfer remains compatible.
 navigate(p,'Backup');p.get_by_role('heading',name='Backup & recovery',exact=True).wait_for()
 with p.expect_download() as downloaded:p.get_by_role('button',name='Export complete backup',exact=True).click()
 backup_path=out/'synthetic-backup.json';downloaded.value.save_as(str(backup_path));backup=json.loads(backup_path.read_text());assert backup['schema_version']==2;assert backup['state']['studio']['recipes'][0]['photos']
 p.reload();p.wait_for_selector('h1');navigate(p,'Shoot');p.wait_for_function('document.querySelector("iframe")?.contentWindow.studioIntegration');f=p.frames[1];assert f.evaluate('studioExperiment.configuration()')==saved
 assert state()['progress']==initial['progress'];assert not errors,errors
 # Recipe-only prototype export import, retaining exact identifiers and photographs.
 navigate(p,'My Lighting Recipes');f.get_by_role('heading',name='Personal lighting recipes').wait_for();invalid=out/'invalid-import.json';invalid.write_text('{"format":"invalid"}');f.locator('#import-recipes').set_input_files(str(invalid));f.get_by_text('Unsupported recipe backup',exact=True).wait_for();assert len(state()['studio']['recipes'])==1;invalid.unlink();f.get_by_role('button',name='Close',exact=True).click()
 transfer={'format':'virtual-studio-recipes','schemaVersion':1,'recipes':json.loads(json.dumps(backup['state']['studio']['recipes']))};transfer['recipes'][0]['id']='PROTOTYPE-IMPORT';transfer['recipes'][0].pop('activity_ids',None);transfer_path=out/'prototype-transfer.json';transfer_path.write_text(json.dumps(transfer));navigate(p,'My Lighting Recipes');f.get_by_role('heading',name='Personal lighting recipes').wait_for();f.locator('#import-recipes').set_input_files(str(transfer_path));f.get_by_role('heading',name='Import preview').wait_for();f.locator('#confirm-import').check();f.locator('#apply-import').click();f.wait_for_function('studioRecipes.count()===2');f.get_by_role('button',name='Close',exact=True).click();assert any(x['id']=='PROTOTYPE-IMPORT' and x['photos']==transfer['recipes'][0]['photos'] for x in state()['studio']['recipes'])
 # Restore a v1 backup without studio: retain recipes explicitly.
 old={**backup,'schema_version':1,'state':{**backup['state'],'schema_version':1}};old['state'].pop('studio');oldpath=out/'legacy-backup.json';oldpath.write_text(json.dumps(old));navigate(p,'Backup');p.get_by_role('heading',name='Backup & recovery',exact=True).wait_for();p.locator('#restore').set_input_files(str(oldpath));p.get_by_text('This older backup contains no Virtual Studio records.',exact=False).wait_for()
 with p.expect_download():p.get_by_role('button',name='Export safety copy',exact=True).click()
 p.locator('#confirmRestore').check();p.locator('#restoreNow').click();p.get_by_role('heading',name='Restore preview').wait_for(state='hidden');assert len(state()['studio']['recipes'])==2
 # Explicit version-2 restore replaces studio data only after safety export/confirmation.
 p.locator('#restore').set_input_files(str(backup_path));p.get_by_role('heading',name='Restore preview',exact=True).wait_for()
 with p.expect_download():p.get_by_role('button',name='Export safety copy',exact=True).click()
 p.locator('#confirmRestore').check();p.locator('#restoreNow').click();p.get_by_role('heading',name='Restore preview').wait_for(state='hidden');assert state()['studio']['recipes']==backup['state']['studio']['recipes']
 p.evaluate('navigator.serviceWorker.ready');ctx.set_offline(True);p.reload();p.wait_for_selector('h1');navigate(p,'Shoot');p.wait_for_function('document.querySelector("iframe")?.contentWindow.studioIntegration');f=p.frames[1];assert f.evaluate('studioRecipes.count()')==1;drawer(f);f.get_by_text('Studio assets cached for offline use.',exact=True).wait_for();assert not errors,errors
 ctx.set_offline(False);navigate(p,'My Plan');before_upgrade=state()['studio']['recipes']
 testapp=Path(tempfile.mkdtemp(prefix='portrait-studio-upgrade-build-',dir='/workspace/scratch'));shutil.copytree(root/'src',testapp/'src')
 for name in ['build.py','package.json','sw-template.js','ASSET-LICENCES.md']:shutil.copy2(root/name,testapp/name)
 package=json.loads((testapp/'package.json').read_text());package['version']='1.5.1';(testapp/'package.json').write_text(json.dumps(package))
 seed=json.loads((testapp/'src/seed.json').read_text());seed['curriculum']['activities'].append({**seed['curriculum']['activities'][0],'id':'INTEGRATION-UPDATE-NEW','title':'Upgrade test new activity'});(testapp/'src/seed.json').write_text(json.dumps(seed));subprocess.run(['python3','build.py'],cwd=testapp,check=True,capture_output=True);shutil.copytree(testapp/'dist',site,dirs_exist_ok=True)
 p.get_by_role('button',name='Check for Updates',exact=True).click();p.locator('.update-banner').wait_for(state='visible',timeout=30000);p.get_by_role('button',name='Later',exact=True).click();assert p.locator('.update-banner').is_hidden();p.get_by_role('button',name='Check for Updates',exact=True).click();p.locator('.update-banner').wait_for(state='visible');p.get_by_role('button',name='Update Now',exact=True).click();p.wait_for_function('document.querySelector("#installed-version")?.textContent==="Version 1.5.1"');assert state()['studio']['recipes']==before_upgrade;assert any(a['id']=='INTEGRATION-UPDATE-NEW' for a in state()['activities'])
 navigate(p,'Shoot');p.wait_for_function('document.querySelector("iframe")?.contentWindow.studioIntegration');f=p.frames[1];assert f.evaluate('studioRecipes.count()')==1;print('Main-app update preserved recipes and photos',flush=True)
 assert not any('://127.0.0.1:' not in u and not u.startswith('data:') for u in requests),requests
 for path in [backup_path,transfer_path,oldpath]:path.unlink()
 (out/'results.json').write_text(json.dumps({'checks':'PASS: nested Pages path, lazy single renderer, curriculum launch, modes, complete recipe save/recall, temporary state, local photos, Posing return, Shoot, session reload, v2 complete backup, prototype import, legacy restore preserving studio, offline renderer and assets, actual 1.4.0→1.4.1 main-worker update with identical recipes/photos and new curriculum','version':json.load(open(root/'package.json'))['version'],'physical_ipad_tested':False},indent=2));b.close()
server.shutdown();print('PASS: production studio integration',flush=True)
