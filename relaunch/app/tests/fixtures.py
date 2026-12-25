"""Disposable fixtures built from approved references; never written into deployment assets."""
import json,base64,subprocess
from PIL import Image

def photographic_fixture(root,directory):
 directory.mkdir(parents=True,exist_ok=True)
 Image.open(root/'src/assets/pose-variations/01-angled-standing-base.png').convert('RGB').save(directory/'portrait.jpg',quality=88)
 state=json.loads(subprocess.check_output(['node','--input-type=module','-e',"import fs from 'node:fs';import {fresh,mergeSeed} from './src/model.js';const seed=JSON.parse(fs.readFileSync('./src/seed.json'));console.log(JSON.stringify(mergeSeed(fresh(seed),seed)));"],cwd=root,text=True))
 state.pop('image_reviews',None)
 photo='data:image/jpeg;base64,'+base64.b64encode((directory/'portrait.jpg').read_bytes()).decode()
 state['candidates']=[{'id':'legacy-candidate','title':'Legacy portrait evidence','image':photo,'permission':'private','publication_permissions':'Original permission must be retained','notes':'Legacy notes retained','original_reference':'Original local reference','private_metadata':{'synthetic':True}}]
 state['portfolio'].update(readiness='not_ready',rationale='Legacy manual rationale',decision_date='2027-01-04',extra_preserved={'original':'unchanged'})
 state['attempts']=[{'id':'visual-practice','date':'2027-01-04','type':'familiar_subject','activities':['P01-A01'],'objective':'Direct one clear change at a time','observations':'Short directions retained a relaxed expression.','difficulties':'Hands became tense during a pause.','reflection':'Pause and demonstrate the hand movement.','next_steps':'Repeat the transition from the same base.','outcome':'Clearer direction sequence','competence':'satisfactory','confidence':'low','image':photo}]
 state['business']=[{'id':'research-fixture','title':'Portrait customer questions','category':'customer_segment','hypothesis':'Investigate the intended use of a portrait.','evidence_supporting':'Synthetic observation for interface testing only.','evidence_contradicting':'No market conclusion made.','source_and_date':'Isolated browser fixture','next_step':'Ask about intended use'}]
 (directory/'legacy-backup.json').write_text(json.dumps({'format':'portrait-backup','schema_version':2,'state':state}))
