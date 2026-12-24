"""Crop only the approved sheet. No resampling, regeneration or retouching."""
from PIL import Image
from pathlib import Path
import json,sys,hashlib
source=Path(sys.argv[1]); im=Image.open(source);assert im.size==(1536,1024),f'Unexpected source size {im.size}; inspect crop coordinates before proceeding.'
root=Path(__file__).parent; assets=root/'src/assets';items=[]
lighting=['rembrandt','loop','butterfly','split','short','broad','soft-frontal','low-key'];cols=[(2,382),(387,766),(773,1151),(1158,1534)]
for i,name in enumerate(lighting):
 x1,x2=cols[i%4];y1,y2=(2,281) if i<4 else (367,633);items.append(('lighting',name,(x1,y1,x2,y2)))
for name,(x1,x2) in zip(['standing','stool','chair','wall','table','close-up'],[(2,254),(261,512),(520,766),(774,1023),(1031,1279),(1288,1534)]):items.append(('posing',name,(x1,728,x2,978)))
report=[]
for family,name,box in items:
 target=assets/family/(name+'.webp');target.parent.mkdir(parents=True,exist_ok=True);crop=im.crop(box);crop.save(target,'WEBP',lossless=True,method=6);report.append({'id':family+'/'+name,'file':'assets/'+family+'/'+name+'.webp','crop':list(box),'width':crop.width,'height':crop.height,'bytes':target.stat().st_size})
(root/'reference-assets.json').write_text(json.dumps({'source_filename':source.name,'source_dimensions':list(im.size),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source':'Product Owner-supplied AI-generated photographic reference sheet','generation_source':'ChatGPT image generation','subject':'Fictional adult Asian female model','approval':'Granted by Product Owner','intended_use':'Educational visual references','technical_validation':'Illustrative only, not experimental lighting evidence','processing':'Caption/divider exclusion by cropping original pixels; lossless WebP; no resizing or retouching','assets':report},indent=2)+'\n')
for a in report:print(a['id'],str(a['width'])+'×'+str(a['height']),a['bytes'])
