#!/usr/bin/env python3
"""Two blinded paired repetitions of the original reader test; no app changes."""
import hashlib, json, os, random, socket, subprocess, sys, tempfile, time, shutil
from pathlib import Path

ROOT=Path.cwd()
OUT=ROOT/'editor140-paired-results'
OUT.mkdir(exist_ok=True)
refs=['2312b4145971b73c77d5e920e9cef95484a2401d','f341b42edacddd016ef4f47b34aa7c043a6f0e34']
random.SystemRandom().shuffle(refs)
mapping=dict(zip(('A','B'),refs))
results=[]
HOOK=r"""
(() => {
 const selector='#eventList .event-item[data-eid="1580S-E002"]';
 const entry='.major-story-enter[data-story-open="munster-desmond-1579-1586"]';
 const records=[];
 const element=e=>e?{tag:e.tagName,id:e.id,cls:typeof e.className==='string'?e.className:e.getAttribute('class'),eid:e.closest('[data-eid]')?.dataset.eid||null,text:e.textContent?.trim().slice(0,100)}:null;
 let target=null, observer=null;
 function state(phase, ev){
   const node=target||document.querySelector(selector),r=node?.getBoundingClientRect();
   const x=r?Math.floor((Math.max(0,r.left)+Math.min(innerWidth,r.right))/2):null;
   const y=r?Math.floor((Math.max(0,r.top)+Math.min(innerHeight,r.bottom))/2):null;
   return {phase,t:performance.now(),year:document.querySelector('#bigYear')?.textContent,
      ready:document.getElementById('workspace')?.dataset.atlasReady,
      targetConnected:node?.isConnected, sameNode:node===document.querySelector(selector),
      rect:r?{x:r.x,y:r.y,w:r.width,h:r.height}:null, center:{x,y},
      hit:r?element(document.elementFromPoint(x,y)):null,
      event:ev?{type:ev.type,trusted:ev.isTrusted,detail:ev.detail,x:ev.clientX,y:ev.clientY,target:element(ev.target)}:null,
      selected:window.atlasStoryBridge?.selectedEventId?.(),selectedRow:document.querySelector('#eventList .selected')?.dataset.eid,
      dossier:document.querySelector('#dossierBody h2')?.textContent||null,
      dossierText:document.getElementById('dossierBody')?.innerText?.slice(0,250),
      entry:!!document.querySelector(entry),url:location.href,
      panel:document.getElementById('workspace')?.className,
      pending:typeof eventListClickTimer!=='undefined'&&eventListClickTimer!==null};
 }
 function record(phase,ev){if(records.length<160)records.push(state(phase,ev));}
 window.__pilotTrace={records,record,arm(n){
   target=n;record('before-native-click');
   observer=new MutationObserver(ms=>{
     if(ms.some(m=>m.target.id==='eventList'||m.target.id==='dossierBody'||m.target.id==='workspace'))record('list/dossier/panel-mutation');
   });
   for(const id of ['eventList','dossierBody','workspace']){
     const el=document.getElementById(id);if(el)observer.observe(el,{childList:id!=='workspace',attributes:id==='workspace',attributeFilter:id==='workspace'?['class','data-atlas-ready']:undefined});
   }
 },stop(){record('entry-wait-finished');observer?.disconnect();}};
 for(const type of ['pointerdown','pointerup','click','dblclick']){
   document.addEventListener(type,e=>{
     if(!target)return;
     record('capture',e);
     if(type==='click'){
       queueMicrotask(()=>record('click-microtask'));
       setTimeout(()=>record('click+350ms'),350);
       setTimeout(()=>record('click+900ms'),900);
     }
   },true);
 }
})()
"""
def run_case(label,number,worktree):
    case=OUT/f'{number}-{label}'
    case.mkdir()
    original=worktree/'scripts/browser_major_story_pilot.py'
    raw=original.read_text()
    def insert(a,b):
        nonlocal raw
        assert raw.count(a)==1,a
        raw=raw.replace(a,b)
    insert('    driver.get("http://127.0.0.1:8765/?year=1580")',
           '    driver.get("http://127.0.0.1:8765/?year=1580")\n    driver.execute_script('+repr(HOOK)+')')
    insert('    item.click()\n    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR,story_entry))',
           '    driver.execute_script("window.__pilotTrace.arm(arguments[0])",item)\n    item.click()\n    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR,story_entry))\n    driver.execute_script("window.__pilotTrace.stop()")')
    insert('finally:\n    driver.quit()',
           'except Exception:\n    driver.save_screenshot(str(OUT/"paired-failure.png"))\n    print("PAIRED CONSOLE",driver.get_log("browser"),flush=True)\n    raise\nfinally:\n    try:\n        import json,os\n        trace=driver.execute_script("return window.__pilotTrace?.records||[]")\n        Path(os.environ["PILOT_TRACE"]).write_text(json.dumps(trace,ensure_ascii=False,indent=2))\n        print("PILOT_TRACE",json.dumps(trace,ensure_ascii=False),flush=True)\n    finally:\n        driver.quit()')
    instrumented=original.with_name('_editor140_instrumented_pilot.py')
    instrumented.write_text(raw)
    shutil.rmtree(worktree/'story-pilot-browser-results',ignore_errors=True)
    with (case/'http.log').open('w') as http:
        server=subprocess.Popen([sys.executable,'-m','http.server','8765','--bind','127.0.0.1'],cwd=worktree,stdout=http,stderr=subprocess.STDOUT)
        try:
            for _ in range(100):
                if server.poll() is not None:raise RuntimeError('HTTP server exited')
                try:
                    with socket.create_connection(('127.0.0.1',8765),timeout=.2):break
                except OSError:time.sleep(.1)
            else:raise RuntimeError('HTTP server not ready')
            env={**os.environ,'PILOT_TRACE':str(case/'trace.json')}
            print(f'BLIND_CASE {number}-{label}',flush=True)
            with (case/'test.log').open('w') as log:
                try:
                    p=subprocess.run([sys.executable,str(instrumented)],cwd=worktree,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=240)
                    code=p.returncode
                except subprocess.TimeoutExpired:code=124
            print((case/'test.log').read_text(errors='replace'),flush=True)
            results.append({'pair':number,'label':label,'returncode':code})
            (OUT/'results.json').write_text(json.dumps(results,indent=2))
        finally:
            server.terminate()
            try:server.wait(timeout=5)
            except subprocess.TimeoutExpired:server.kill();server.wait()
            instrumented.unlink(missing_ok=True)
            if (worktree/'story-pilot-browser-results').exists():
                shutil.copytree(worktree/'story-pilot-browser-results',case/'screenshots',dirs_exist_ok=True)
with tempfile.TemporaryDirectory(prefix='editor140-pair-') as tmp:
    trees={}
    try:
        for label,ref in mapping.items():
            path=Path(tmp)/label
            subprocess.run(['git','worktree','add','--detach',str(path),ref],check=True,stdout=subprocess.DEVNULL)
            trees[label]=path
        assert (trees['A']/'scripts/browser_major_story_pilot.py').read_bytes()==(trees['B']/'scripts/browser_major_story_pilot.py').read_bytes()
        for number,order in [(1,'AB'),(2,'BA')]:
            for label in order:run_case(label,number,trees[label])
    finally:
        (OUT/'unblinded.json').write_text(json.dumps({'mapping':mapping,'results':results},indent=2))
        print('UNBLINDED',json.dumps({'mapping':mapping,'results':results}),flush=True)
        for path in trees.values():subprocess.run(['git','worktree','remove','--force',str(path)],check=False)
if len(results)!=4 or any(x['returncode'] for x in results):sys.exit(1)
