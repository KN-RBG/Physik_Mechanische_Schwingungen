"""Focused retest of responsive ruler and second linearization after full regression."""
import json,os,math,pathlib
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).parent.resolve()
results=[];errors=[]
def check(name,ok,details=''):
 results.append({'name':name,'passed':bool(ok),'details':str(details)});print('OK' if ok else 'FAIL',name,details,flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/tmp/sim05-chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 p=b.new_page(viewport={'width':1000,'height':690},offline=True);p.on('pageerror',lambda e:errors.append(str(e)));p.goto((root/'simulation.html' if (root/'simulation.html').exists() else root.parent/'simulation.html').as_uri())
 for w,h in [(1000,690),(1366,768),(1920,1080),(390,844)]:
  p.set_viewport_size({'width':w,'height':h});p.wait_for_timeout(100)
  r=p.evaluate('''()=>{let results=[];for(let m of [.1,.25,.6])for(let D of [5,12,30])for(let A of [0,.1,ampLimit(m,D)]){p={m,D,A};syncParams();clock.t=0;drawExperiment();let svg=$("motion"),ticks=[...svg.querySelectorAll("[data-ruler-tick]")].map(e=>e.getBBox()).sort((a,b)=>a.y-b.y);results.push({m,D,A,ok:ticks.length>=3&&ticks.every((v,i)=>!i||v.y>=ticks[i-1].y+ticks[i-1].height-1)&&ticks.every(v=>v.y>=0&&v.y+v.height<=svg.clientHeight)})}return results}''')
  check(f'{w}x{h}: 27 Randfälle ohne kollidierende Skalenwerte',all(x['ok'] for x in r),[x for x in r if not x['ok']])
  if w==1000:
   p.evaluate('p={m:.6,D:5,A:.1};syncParams();drawExperiment()')
   p.screenshot(path=str(root/'HTML05_Randfall_1000x690.png'),full_page=True)
 result=p.evaluate('''()=>{let m=.3,r=[5,10,15,20,25,30].map((D,i)=>measurement(i+1,{m,D,A:3},100,100*period({m,D,A:3}))),pts=xy(r,6,4),f=calcFit(2,pts.map(v=>v[0]),pts.map(v=>v[1]));return f.a}''')
 check('Physik: T²(1/D) Ursprungsgerade',abs(result-4*math.pi**2*.3)<.001,result)
 p.set_viewport_size({'width':1366,'height':768})
 p.evaluate("""()=>{rows=[[.1,2.88],[.2,4.12],[.3,5.02],[.4,5.79],[.5,6.52],[.6,7]].map(([m,dt],i)=>measurement(i+1,{m,D:12,A:3},5,dt));nextNumber=7;refreshTable()}""")
 p.locator('#mode').select_option('Demonstrationsmodus');p.locator('#analysisTab').click();p.locator('#ykey').select_option('4');p.locator('#fitname').select_option('2');p.locator('#theoryCompare').check();p.wait_for_timeout(150)
 check('Theoriepunkte ohne Füllung: decken Messpunkte nicht ab',p.locator('[data-theory]').count()==6 and p.locator('[data-measured]').count()==6 and p.locator('[data-theory]').evaluate_all("(els)=>els.every(el=>el.getAttribute('fill')==='none')"))
 p.screenshot(path=str(root/'HTML05_Demo_Auswertung_1366x768.png'),full_page=True)
 check('Keine unbehandelten JavaScript-Fehler',not errors,errors);b.close()
(root/'html-edge-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));print('FINAL',sum(a['passed'] for a in results),'/',len(results))
assert all(a['passed'] for a in results)
