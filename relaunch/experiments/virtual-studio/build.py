from pathlib import Path
import json
import shutil
import zipfile
import hashlib

root = Path(__file__).parent
output = root / 'dist'
if output.exists():
    shutil.rmtree(output)
shutil.copytree(root / 'src', output)
shutil.copy2(root / 'ASSET-LICENCES.md', output / 'ASSET-LICENCES.md')
vendor = output / 'vendor'
three = root / 'node_modules/three'
needed = [
    'build/three.module.js', 'build/three.core.js',
    'examples/jsm/controls/OrbitControls.js',
    'examples/jsm/controls/TransformControls.js',
    'examples/jsm/loaders/GLTFLoader.js',
    'examples/jsm/utils/BufferGeometryUtils.js',
    'examples/jsm/utils/SkeletonUtils.js', 'LICENSE',
]
for name in needed:
    destination = vendor / name
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(three / name, destination)
version = json.loads((root / 'package.json').read_text())['version']
source_files = sorted(path for path in output.rglob('*') if path.is_file())
build = hashlib.sha256(version.encode() + Path(__file__).read_bytes() + b''.join(path.read_bytes() for path in source_files)).hexdigest()[:12]
release = output / 'releases' / build
release.mkdir(parents=True)
for path in list(output.iterdir()):
    if path.name != 'releases':
        shutil.move(str(path), str(release / path.name))
for name in ['index.html', 'release.js']:
    path = release / name
    path.write_text(path.read_text().replace('__VERSION__', version).replace('__BUILD__', build))
# The entry point is outside the immutable module directory. The dedicated entry
# filename also bypasses the previous worker's cached root-document fallback.
html = (release / 'index.html').read_text()
for asset in ['studio.css', 'studio.js', 'vendor/']:
    html = html.replace('./' + asset, './releases/' + build + '/' + asset)
(release / 'index.html').unlink()
entry = 'launch-' + version + '-' + build + '.html'
(output / 'index.html').write_text(html)
(output / entry).write_text(html)
(output / 'version.json').write_text(json.dumps(dict(version=version, build=build, entry=entry)))
files = ['./' + path.relative_to(output).as_posix() for path in sorted(output.rglob('*')) if path.is_file()]
worker = """
const prefix = 'virtual-studio:' + self.registration.scope + ':';
const cacheName = prefix + '__BUILD__';
const files = __FILES__;
self.addEventListener('message', event => { if (event.data?.type === 'BUILD') event.ports[0]?.postMessage('__BUILD__'); });
self.addEventListener('install', event => event.waitUntil((async () => {
  const cache = await caches.open(cacheName);
  try {
    for (const file of files) {
      const response = await fetch(new URL(file, self.registration.scope), {cache:'reload'});
      if (!response.ok) throw new Error(file);
      await cache.put(new URL(file, self.registration.scope), response);
    }
  } catch (error) {
    await caches.delete(cacheName);
    throw error;
  }
  await self.skipWaiting();
})()));
// Older open windows may still execute their own immutable release modules.
self.addEventListener('activate', event => event.waitUntil(self.clients.claim()));
self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);
  if (event.request.method !== 'GET' || !url.href.startsWith(self.registration.scope)) return;
  if (url.pathname.endsWith('/version.json')) {
    event.respondWith(fetch(event.request, {cache:'no-store'}));
    return;
  }
  event.respondWith((async () => {
    const cache = await caches.open(cacheName);
    if (event.request.mode === 'navigate') {
      try {
        const response = await fetch(event.request, {cache:'no-store'});
        if (response.ok) return response;
      } catch {}
      return await cache.match(event.request) || await cache.match(new URL('index.html', self.registration.scope)) || new Response('Reconnect to open Virtual Portrait Studio.', {status:503});
    }
    return await cache.match(event.request) || await caches.match(event.request) || await fetch(event.request).catch(() => new Response('Resource unavailable offline.', {status:503}));
  })());
});
"""
(output / 'sw.js').write_text(worker.replace('__BUILD__', build).replace('__FILES__', json.dumps(files)))
(output / '.nojekyll').touch()
with zipfile.ZipFile(root / 'virtual-studio-static.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
    for path in sorted(output.rglob('*')):
        if path.is_file():
            archive.write(path, path.relative_to(output))
print(json.dumps(dict(version=version, build=build, entry=entry)))
