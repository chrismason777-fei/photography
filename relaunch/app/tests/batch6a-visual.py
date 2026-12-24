import functools,threading,json,base64,sys
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1];out=Path('/workspace/batch6a-evidence');out.mkdir(exist_ok=True);stage=sys.argv[1] if len(sys.argv)>1 else 'after';site=Path('/workspace/batch6a-before-site') if stage=='before' else root/'dist'
s=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(SimpleHTTPRequestHandler,directory=str(site)));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']);c=b.new_context(viewport={'width':1180,'height':820});p=c.new_page();p.goto(f'http://127.0.0.1:{s.server_port}/');p.wait_for_selector('#nav button')
 def nav(x):
  if p.locator('body.studio-page').count() and not p.locator('body.studio-nav-open').count():p.frames[1].locator('#app-menu').click()
  p.locator('#nav').get_by_role('button',name=x,exact=True).click()
 def shot(n):p.screenshot(path=str(out/(stage+'-'+n+'.png')))
 fixture=Path('/workspace/batch6a-synthetic.json')
 if not fixture.exists():
  nav('Virtual Studio');p.wait_for_function('document.querySelector("iframe")?.contentWindow.studioIntegration');f=p.frames[1];f.locator('#toolbar-save').click();f.locator('[name=name]').fill('Softbox rehearsal');f.locator('#new-recipe').get_by_role('button',name='Save recipe',exact=True).click();f.wait_for_function('studioRecipes.count()===1');f.locator('#toolbar-library').click();f.get_by_role('button',name='Duplicate',exact=True).click();f.wait_for_function('studioRecipes.count()===2');f.get_by_role('button',name='Close',exact=True).click();nav('Backup')
  with p.expect_download() as dl:p.get_by_role('button',name='Export complete backup',exact=True).click()
  dl.value.save_as(str(fixture));data=json.loads(fixture.read_text());st=data['state'];photo='data:image/png;base64,'+base64.b64encode((root/'src/assets/pose-variations/01-angled-standing-base.png').read_bytes()).decode();st['candidates']=[{'id':'visual-candidate','title':'Portrait study','image_reference':'Synthetic approved portrait fixture','permission':'approved synthetic illustration','observations':'Review expression and coherent colour.','gaps':'Full-length example needed','image':photo}];st['attempts']=[{'id':'visual-practice','date':'2027-01-04','type':'familiar_subject','activities':['P01-A01'],'objective':'Direct one clear change at a time','observations':'Short directions retained a relaxed expression.','difficulties':'Hands became tense during a pause.','reflection':'Pause and demonstrate the hand movement.','next_steps':'Repeat the transition from the same base.','outcome':'Clearer direction sequence','assessment_criteria':[],'competence':'satisfactory','confidence':'moderate','evidence_references':[],'image':photo}];st['business']=[{'id':'visual-research','title':'Portrait customer questions','category':'customer_segment','hypothesis':'Explore portrait motivations without assuming demand.','evidence_supporting':'Synthetic exercise; no market claim.','evidence_contradicting':'No customer evidence gathered.','source_and_date':'Synthetic fixture','next_step':'Ask about intended use and alternatives.'}];fixture.write_text(json.dumps(data))
 nav('Backup');p.locator('#restore').set_input_files(str(fixture))
 with p.expect_download():p.get_by_role('button',name='Export safety copy',exact=True).click()
 p.locator('#confirmRestore').check();p.locator('#restoreNow').click();p.get_by_role('heading',name='Restore preview').wait_for(state='hidden')
 nav('Lighting Lab')
 for mode in ['Home','Studio','Compare']:
  p.get_by_role('button',name=mode,exact=True).click();shot('lighting-'+mode.lower())
 if stage=='after':
  assert p.locator('.lab-target img').is_visible();assert p.locator('.setup-summary').count()==2
  assert p.locator('.setup-difference').bounding_box()['y']<820
  for val in p.locator('#lab-style option').evaluate_all('(xs)=>xs.map(x=>x.value)'):
   p.locator('#lab-style').select_option(val);p.locator('.lab-target img').evaluate('(im)=>im.decode()')
 nav('Posing');pose_sizes=[]
 for mode in ['Study','Quick Reference']:
  p.get_by_role('button',name=mode,exact=True).click();shot('posing-'+mode.lower().replace(' ','-'));box=p.locator('.individual-pose img').bounding_box();pose_sizes.append(box['width']*box['height'])
 assert stage=='before' or pose_sizes[1]>pose_sizes[0]*1.2
 nav('Portfolio');p.locator('.learning-panel img').evaluate('(im)=>im.decode()');shot('portfolio');p.locator('.learning-panel img').click();p.locator('#photo-viewer').wait_for(state='visible');shot('portfolio-review');p.get_by_role('button',name='Return to instructions',exact=True).click()
 nav('My Lighting Recipes');shot('recipes');assert p.locator('.recipe-grid article').count()==2
 nav('Practice');shot('practice-photo'); # Existing image is preserved on editing; a second fresh record provides the no-image state.
 p.get_by_role('button',name='Record your practice',exact=True).click();p.locator('[name=objective]').fill('Rehearse spoken direction');p.locator('[name=observations]').fill('One short cue was easy to follow.');p.locator('[name=difficulties]').fill('I hesitated before the next variation.');p.locator('[name=reflection]').fill('Prepare two natural transitions.');p.locator('[name=next_steps]').fill('Repeat without reading the cue sheet.');p.get_by_role('button',name='Save',exact=True).click();p.locator('[data-action=journalSelect]').last.click();shot('practice-notes')
 nav('Business')
 if stage=='after':
  for name in ['Customer research','Service development','Pricing and costs','Enquiries and preparation']:
   p.get_by_role('button',name=name,exact=True).click();shot('business-'+name.split()[0].lower())
 else:shot('business')
 p.set_viewport_size({'width':820,'height':1180});nav('Lighting Lab');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');shot('portrait');p.set_viewport_size({'width':600,'height':900});assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');shot('narrow');b.close()
s.shutdown()
print(stage,'PASS visual capture, image decode and responsive assertions')
