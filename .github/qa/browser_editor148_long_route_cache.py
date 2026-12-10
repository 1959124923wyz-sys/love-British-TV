#!/usr/bin/env python3
"""Real desktop reader with a controlled old-URL cache; all JSON and JS are actual Git files."""
import functools,json,os,subprocess,threading
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

ROOT=Path.cwd()
OLD='4defe7a947ceb0b5ae084f51d1f950e4aaefe708'
BROKEN='575dd5a145ef28ddde756ed7234847a946cd63d8'
CAT='data/long-running-routes.json'
JS='js/long-route-contract.js'
OLD_URL='/'+JS+'?v=editor94-20261207-v1-corridor-v2'
def git(rev,path):
    return subprocess.check_output(['git','show',rev+':'+path])
old_html=git(OLD,'index.html')
broken_html=git(BROKEN,'index.html')
old_js=git(OLD,JS)
old_catalog=git(OLD,CAT)
new_catalog=(ROOT/CAT).read_bytes()
new_html=(ROOT/'index.html').read_bytes()
new_js=(ROOT/JS).read_bytes()
# Cache emulation is at the HTTP origin only; never intercept Playwright requests,
# disable browser caching or inject route data into the application.
assert old_html==broken_html and old_js!=new_js
assert len(json.loads(old_catalog)['routes'])==75
catalog=json.loads(new_catalog)
assert len(catalog['routes'])==76
expected={r['id'] for r in catalog['routes']}
assert old_html.replace(OLD_URL[1:].encode(),b'js/long-route-contract.js?v=blob-0c254e80886f53c5da79bddeb8f4a690c718eba2')==new_html
state={'phase':'before','requests':[]}

class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        path=urlsplit(self.path).path
        data=None
        kind='application/json'
        cache='no-store'
        if path in ('/','/index.html'):
            data={'before':old_html,'mixed':broken_html,'fixed':new_html}[state['phase']]
            kind='text/html; charset=utf-8'
        elif path=='/'+CAT:
            data=old_catalog if state['phase']=='before' else new_catalog
        elif path=='/'+JS:
            # An old URL may still return the old cached response even after deployment.
            data=old_js if self.path==OLD_URL else new_js
            kind='application/javascript; charset=utf-8'
            cache='public, max-age=86400, immutable'
            state['requests'].append((state['phase'],self.path))
        if data is None:return super().do_GET()
        self.send_response(200)
        self.send_header('Content-Type',kind)
        self.send_header('Cache-Control',cache)
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def log_message(self,*args):pass

server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(ROOT)))
thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
url=f'http://127.0.0.1:{server.server_port}/'
out=ROOT/'browser-smoke-results';out.mkdir(exist_ok=True)
device=os.environ.get('ATLAS_DEVICE','mouse')
logwood='LR147-BRITISH-HONDURAS-UK-LOGWOOD'
bushire='LR123-BUSHIRE-BOMBAY'
checks=[(1871,logwood),(1886,logwood),(1863,bushire)]
def load(p,base,y,tag=''):
    p.goto(base+'?year='+str(y)+tag,wait_until='domcontentloaded',timeout=90000)
    p.wait_for_function("y=>document.getElementById('workspace').dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=y,timeout=90000)
def ids(p):
    return set(p.evaluate("atlasStoryBridge.publicRouteAuditCatalog().filter(x=>x.route.route_scope==='long-running').map(x=>x.route.id)"))
def visible(p,rid,yes):
    for attr in ('data-route-id','data-route-visual-id'):
        assert p.locator(f'#map [{attr}="{rid}"]').count()==int(yes),(rid,attr,yes)
    assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2*int(yes)
def snapshot(p,stage,y):
    p.screenshot(path=str(out/f'long-route-cache-{device}-{stage}-{y}.png'))

try:
    with sync_playwright() as pw:
        b=pw.chromium.launch(headless=True,args=['--no-sandbox'])
        ctx=b.new_context(viewport={'width':1780,'height':1020},has_touch=device=='touch',is_mobile=False)
        p=ctx.new_page()
        warnings=[]
        p.on('console',lambda m:warnings.append(m.text) if 'Long-running routes withheld' in m.text else None)
        load(p,url,1863,'&cache_case=before')
        assert ids(p)=={r['id'] for r in json.loads(old_catalog)['routes']}
        visible(p,bushire,True)
        assert ('before',OLD_URL) in state['requests']
        snapshot(p,'before',1863)
        print('PASS old HTML/old contract/old data: 75, visible Bushire',flush=True)
        state['phase']='mixed'
        for y,rid in checks:
            load(p,url,y,'&cache_case=mixed')
            assert not ids(p),(y,'mixed catalog must fail closed')
            visible(p,rid,False)
            snapshot(p,'mixed',y)
        assert len(warnings)==3 and all('positive directional annual measure' in w and logwood in w for w in warnings),warnings
        print('PASS old URL with new no-store data: all long routes withheld in 1871/1886/1863',flush=True)
        state['phase']='fixed'
        for y,rid in checks:
            load(p,url,y,'&cache_case=fixed')
            assert ids(p)==expected,(y,'complete production catalog')
            visible(p,rid,True)
            snapshot(p,'fixed',y)
        assert len(warnings)==3,warnings
        assert any(phase=='fixed' and path.startswith('/'+JS+'?v=blob-') for phase,path in state['requests']),state
        p.reload(wait_until='domcontentloaded',timeout=90000)
        p.wait_for_function("()=>document.getElementById('workspace').dataset.atlasReady==='true'",timeout=90000)
        assert ids(p)==expected
        visible(p,bushire,True)
        print('PASS same reader profile after new URL: all 76, three exact years, reload',flush=True)
        ctx.close()
        # Public observation is diagnostic, not a release dependency: the live
        # site remains the pre-fix deployment and may be updated independently.
        if os.environ.get('ATLAS_CACHE_PUBLIC_PROBE')=='1':
            visitor=b.new_context(viewport={'width':1780,'height':1020},has_touch=device=='touch',is_mobile=False)
            q=visitor.new_page()
            public_warnings=[]
            q.on('console',lambda m:public_warnings.append(m.text) if 'Long-running routes withheld' in m.text else None)
            for y,rid in checks:
                try:
                    load(q,'https://1959124923wyz-sys.github.io/love-British-TV/',y)
                    print('PUBLIC VISITOR',y,'long_routes',len(ids(q)),'stroke',q.locator(f'#map [data-route-id="{rid}"]').count(),'script',q.locator('script[src*="long-route-contract.js"]').get_attribute('src'),'warnings',public_warnings,flush=True)
                    snapshot(q,'public',y)
                except Exception as e:print('PUBLIC VISITOR UNVERIFIED',y,str(e),flush=True)
            visitor.close()
        b.close()
finally:
    server.shutdown();server.server_close();thread.join()
    (out/f'long-route-cache-{device}-requests.json').write_text(json.dumps(state['requests'],indent=2))
