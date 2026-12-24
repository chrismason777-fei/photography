"""Run existing regression scripts on an isolated local server, not the owner's preview."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import threading,functools
root=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'dist')));threading.Thread(target=server.serve_forever,daemon=True).start()
try:
 for name in ['browser.py','individual-poses.py','references.py','lighting.py']:
  path=root/'tests'/name;code=path.read_text().replace('http://127.0.0.1:3000/',f'http://127.0.0.1:{server.server_port}/');exec(compile(code,str(path),'exec'),{'__file__':str(path),'__name__':'__main__'})
finally:server.shutdown()
