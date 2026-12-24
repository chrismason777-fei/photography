"""Import the supplied manifest by exact existing pose name; no image transforms."""
from pathlib import Path
import zipfile,json,hashlib,io,sys
from PIL import Image
root=Path(__file__).parent
with zipfile.ZipFile(sys.argv[1]) as z:
 manifest=json.loads(z.read('manifest.json'));poses=json.loads((root/'src/seed.json').read_text())['poses']['poses'];names={p['name']:p['id'] for p in poses};assert len(manifest['poses'])==17
 out=root/'src/assets/pose-variations';out.mkdir(parents=True,exist_ok=True);records={};hashes=set()
 for a in manifest['poses']:
  assert a['pose'] in names,'Unresolved pose: '+a['pose'];filename=a['filename'];assert Path(filename).name==filename and filename.endswith('.png')
  data=z.read(filename);im=Image.open(io.BytesIO(data));im.verify();im=Image.open(io.BytesIO(data));assert im.size==(a['width'],a['height']);digest=hashlib.sha256(data).hexdigest();assert digest not in hashes,'Repeated file content';hashes.add(digest);id=names[a['pose']];assert id not in records
  (out/filename).write_bytes(data);records[id]={**a,'id':id,'file':'assets/pose-variations/'+filename,'bytes':len(data),'sha256':digest,'sequence_frames':2 if a['number']==16 else 1}
 assert set(records)=={p['id'] for p in poses};(out/'manifest.json').write_text(json.dumps({**manifest,'provenance':'Product Owner-supplied AI-generated fictional model references; educational illustration, not a verified posing experiment.','associations':records},ensure_ascii=False,indent=2)+'\n')
 (root/'src/pose-assets.js').write_text('export const poseAssets = '+json.dumps(records,ensure_ascii=False,indent=2)+';\n')
 print('Imported',len(records),'distinct original PNGs; unresolved associations: 0; bytes:',sum(a['bytes'] for a in records.values()))
