from pathlib import Path
import shutil,json,zipfile,hashlib,datetime
from PIL import Image,ImageDraw
root=Path(__file__).parent
out=root/'dist';out.mkdir(exist_ok=True)
# Only this generated output directory is cleaned, never source or user records.
for p in list(out.iterdir()):
 if p.is_dir():shutil.rmtree(p)
 else:p.unlink()
version=json.loads((root/'package.json').read_text())['version']
build=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%f')
release=out/'releases'/build;release.mkdir(parents=True)
for p in (root/'src').iterdir():
 if p.name=='index.html':continue
 if p.is_dir():shutil.copytree(p,release/p.name)
 else:
  if p.suffix in ['.js','.css','.json']:(release/p.name).write_text(p.read_text().replace('__BUILD_ID__',build).replace('__APP_VERSION__',version))
  else:shutil.copy2(p,release/p.name)
# Nested renderer assets share the main release and update lifecycle.
for p in (release/'virtual-studio').rglob('*'):
 if p.is_file() and p.suffix in ['.js','.html','.css']:
  p.write_text(p.read_text().replace('__APP_VERSION__',version).replace('__BUILD_ID__',build))
shutil.copy2(root/'ASSET-LICENCES.md',release/'ASSET-LICENCES.md')
html=(root/'src/index.html').read_text().replace('./style.css',f'./releases/{build}/style.css').replace('./app.js',f'./releases/{build}/app.js')
(out/'index.html').write_text(html)
for n in [192,512]:
 im=Image.new('RGB',(n,n),'#233c38');d=ImageDraw.Draw(im);d.ellipse((n*.18,n*.18,n*.82,n*.82),outline='#e3d5b9',width=max(2,n//30));d.rectangle((n*.44,n*.32,n*.55,n*.68),fill='#e3d5b9');im.save(out/f'icon-{n}.png')
(out/'manifest.webmanifest').write_text(json.dumps({'id':'./','name':'Portrait Relaunch','short_name':'Portrait','start_url':'./','scope':'./','display':'standalone','background_color':'#233c38','theme_color':'#233c38','icons':[{'src':f'./icon-{n}.png','sizes':f'{n}x{n}','type':'image/png','purpose':'any maskable'} for n in [192,512]]}))
(out/'version.json').write_text(json.dumps({'version':version,'build':build}))
files=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png']+['./'+p.relative_to(out).as_posix() for p in release.rglob('*') if p.is_file()]
(out/'sw.js').write_text((root/'sw-template.js').read_text().replace('__BUILD__',json.dumps(build)).replace('__FILES__',json.dumps(files)))
(out/'.nojekyll').touch()
with zipfile.ZipFile(root/'portrait-relaunch-static.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in out.rglob('*'):
  if p.is_file():z.write(p,p.relative_to(out))
print('Built',version,build)
