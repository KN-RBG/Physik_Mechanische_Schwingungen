"""Offline regression: standalone energy simulation 08 and approved Python model.
Run with Python, NumPy, Matplotlib, Tkinter, Pillow, Playwright and Chromium.
CHROMIUM_PATH may override the installed Chromium executable."""
import importlib.util,sys,pathlib,random,math,json,os
import numpy as np
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).parent.resolve()
html=root/'simulation.html'
if not html.exists(): html=root.parent/'simulation.html'
source=root.parent/'energie.py'
if not source.exists(): source=root.parent/'kapitel-schwingungen/08/08_Energie_harmonische_Schwingungen.py'
spec=importlib.util.spec_from_file_location('reference08',source);ref=importlib.util.module_from_spec(spec);sys.modules['reference08']=ref;spec.loader.exec_module(ref)
results=[];errors=[];requests=[];console=[]
def check(name,condition,detail=''):
    r={'name':name,'passed':bool(condition),'detail':str(detail)};results.append(r);print(('OK' if condition else 'FAIL'),name,detail,flush=True)
def near(a,b,tol=1e-10):return bool(np.allclose(a,b,rtol=tol,atol=tol))
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 ctx=b.new_context(viewport={'width':1366,'height':768},offline=True)
 pg=ctx.new_page();pg.on('pageerror',lambda e: errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.on('console',lambda m:console.append([m.type,m.text]) if m.type in ('warning','error') else None)
 pg.goto(html.as_uri());pg.wait_for_timeout(200)
 def state():return pg.evaluate('({p,t,running,vis,end:end()})')
 def val(k,x):pg.locator('#'+k+'-field').fill(str(x));pg.locator('#'+k+'-field').press('Enter')
 def slid(k,x):pg.locator('#'+k+'-range').evaluate('(e,v)=>{e.value=String(v);e.dispatchEvent(new Event("input",{bubbles:true}))}',x)
 def scrub(x):pg.locator('#time').evaluate('(e,v)=>{e.value=String(v);e.dispatchEvent(new Event("input",{bubbles:true}))}',x)
 def shot(name):pg.screenshot(path=str(root/name),full_page=True)
 def curves(svg,k):return pg.locator('#'+svg+' [data-curve="'+k+'"]').count()
 check('Offline-Start und vier Grafiken',pg.url.startswith('file:') and pg.locator('svg').count()==4 and pg.locator('#motion [data-block]').count()==1)
 check('Defaultparameter und Beginn',state()['p']=={'m':.25,'D':12,'amp':8,'N':2,'speed':1} and state()['t']==0 and not state()['running'])
 check('Keine Zukunftskurven, vollständige Ortskurven',curves('et','ep')==curves('st','s')==0 and all(curves('es',k)==1 for k in ('ep','ek','eg')))
 check('Anfangswerte in Anzeige (Dezimalkomma, echte Indizes)', '0,0384 J' in pg.locator('#readout').inner_text() and pg.locator('#readout sub').count()==3)
 # 27 grid combinations, 9 exact time fractions, 180 additional deterministic random samples
 cases=[]
 for m in [.1,.25,.6]:
  for D in [5,12,30]:
   for a in [0,8,15]:
    q=ref.Params(m,D,a)
    for fraction in [0,.125,.25,.375,.5,.75,1,2,4]:cases.append([m,D,a,fraction*q.T])
 rng=random.Random(808)
 for i in range(180):
  m=rng.uniform(.1,.6);D=rng.uniform(5,30);a=rng.uniform(0,15);q=ref.Params(m,D,a);cases.append([m,D,a,rng.uniform(0,4*q.T)])
 js=pg.evaluate('cs=>cs.map(([m,D,amp,t])=>{let q={m,D,amp},z=model(q,t),s=energyPosition(q,z.s);return [period(q),energy(q),z.s,z.v,z.ep,z.ek,z.eg,s.ep,s.ek]})',cases)
 py=[]
 for m,D,a,t in cases:
  q=ref.Params(m,D,a);z=ref.model(q,t);ep,ek=ref.energy_position(q,z['s']);py.append([q.T,q.E,*[float(z[k]) for k in ('s','v','ep','ek','eg')],float(ep),float(ek)])
 d=float(np.max(np.abs(np.asarray(js)-np.asarray(py))));check(f'Python-Parität: {len(cases)} Fälle / 9 Werte',near(js,py),f'max. absolute Abweichung {d:.3g}')
 check('Energieerhaltung und Nichtnegativität',all(near(r[1],r[6]) and r[4]>=0 and r[5]>=0 for r in js))
 check('Ortsenergie exakt gleich Zeitenergie',all(near([r[4],r[5]],[r[7],r[8]]) for r in js))
 check('Ortsbereich außerhalb Amplitude abgewiesen',pg.evaluate('()=>{try{energyPosition({m:.25,D:12,amp:8},.081);return false}catch{return true}}'))
 check('Viertelperiode vollständig kinetisch / Halbperiode potenziell',pg.evaluate('()=>{let q=defaults(),o=model(q,period(q)/4),h=model(q,period(q)/2);return Math.abs(o.ek-energy(q))<1e-14&&o.ep<1e-14&&Math.abs(h.ep-energy(q))<1e-14&&h.ek<1e-14}'))
 check('Doppelter Energiefrequenz',pg.evaluate('()=>{let q=defaults(),o=model(q,.123),a=model(q,.123+period(q)/2);return Math.abs(o.ep-a.ep)<1e-14&&Math.abs(o.ek-a.ek)<1e-14}'))
 shot('HTML08_Start_1366x768.png')
 for k,x,expected in [('m','0,4',.4),('D','20,1',20),('amp','12,35',12.3),('N','3',3),('speed','0,5',.5)]:
  val(k,x)
  check('Direkte Eingabe '+k,near(state()['p'][k],expected) and near(float(pg.locator('#'+k+'-range').input_value()),expected))
 for k,x,expected in [('m',.18,.18),('D',25.5,25.5),('amp',5.5,5.5),('N',4,4),('speed',1.8,1.8)]:
  slid(k,x)
  check('Regler synchronisiert '+k,near(state()['p'][k],expected) and near(float(pg.locator('#'+k+'-field').input_value().replace(',','.')),expected))
 for k,x in [('m','0'),('D','NaN'),('amp','15,1'),('N','1,5'),('speed','Infinity')]:
  before=state()['p'][k];val(k,x)
  check('Ungültige Eingabe '+k,state()['p'][k]==before and 'Ungültiger Wert' in pg.locator('#status').inner_text())
 pg.locator('#reset').click();T=state()['end']/2
 scrub(T/4);q=state()
 check('Zeitregler stoppt und setzt Zeitpunkt',near(q['t'],T/4) and not q['running'])
 check('Energieverteilung in Viertelperiode',float(pg.locator('#epbar').evaluate("e=>parseFloat(e.style.width)"))<1e-8 and near(float(pg.locator('#ekbar').evaluate("e=>parseFloat(e.style.width)")),100))
 check('Zeitdiagramme werden fortschreitend gezeichnet',curves('et','ep')==curves('st','s')==1 and pg.evaluate("()=>document.querySelector('#et [data-curve=ep]').getAttribute('points').split(' ').length")>20)
 before=pg.locator('#et [data-curve=ep]').get_attribute('points');scrub(T/2);after=pg.locator('#et [data-curve=ep]').get_attribute('points');check('Fortschreitender Kurvenaufbau mit Zeitschieber',len(after)>len(before))
 for k in ('ep','ek','eg'):
  pg.locator('#'+k).uncheck();check('Kurven/Punkte ausgeblendet '+k,all(pg.locator('#'+i+' [data-curve="'+k+'"],#'+i+' [data-point="'+k+'"]').count()==0 for i in ('et','es')))
 pg.locator('#ep').check();check('Einzeln wieder eingeblendet',curves('et','ep')==curves('es','ep')==1 and curves('et','ek')==0)
 pg.locator('#reset').click();T=state()['end']/2;scrub(1.4*T)
 shot('HTML08_Verlaeufe_1366x768.png')
 old=state()['t'];val('speed','0,5');check('Tempoänderung pausiert: Phase erhalten',near(state()['t'],old))
 val('D','24');check('Parameteränderung stoppt und startet bei 0',state()['t']==0 and not state()['running'])
 pg.locator('#reset').click();val('m','0,6');val('D','5');val('N','4')
 pg.evaluate('''()=>{window.clickTimes=[];document.querySelector("#play").addEventListener("click",()=>clickTimes.push(performance.now()),true)}''')
 pg.locator('#play').click();pg.wait_for_timeout(350);pg.locator('#play').click();at=state()['t'];times=pg.evaluate('clickTimes');expected=(times[-1]-times[-2])/1000
 check('Echte Browserwiedergabe und Pause',abs(at-expected)<.15 and not state()['running'],f'sim={at:.4f}, browser clicks={expected:.4f}')
 pg.wait_for_timeout(140);check('Pause hält Zeit konstant',near(state()['t'],at))
 pg.locator('#play').click();pg.wait_for_timeout(100);val('speed','0,5');q=state();check('Tempoänderung bei laufender Animation erhält Phase und Laufzustand',q['running'] and q['t']>=at,q)
 pg.locator('#rewind').click();check('Anfang stoppt und setzt Zeit 0',state()['t']==0 and not state()['running'] and state()['p']['speed']==.5)
 scrub(state()['end']);pg.locator('#play').click();pg.wait_for_timeout(70);q=state();check('Start nach Ende beginnt neu',q['running'] and q['t']<q['end']/2)
 scrub(state()['end']-.02);val('speed','2');pg.locator('#play').click();pg.wait_for_timeout(130);q=state();check('Automatisches Ende der Animation',not q['running'] and near(q['t'],q['end']))
 val('amp','0');check('Nullamplitude, keine Energie, Balken leer',pg.evaluate('()=>Object.values(model(p,1)).every(x=>x===0)') and pg.locator('#epbar').evaluate("e=>e.style.width")=='0%' and pg.locator('#ekbar').evaluate("e=>e.style.width")=='0%')
 shot('HTML08_Nullamplitude_1366x768.png')
 pg.locator('#eg').uncheck();val('m','0,6');val('N','4');pg.locator('#reset').click();check('Reset vollständig',state()['p']=={'m':.25,'D':12,'amp':8,'N':2,'speed':1} and state()['t']==0 and not state()['running'] and all(state()['vis'].values()) and pg.locator('#status').inner_text()=='')
 # 4 resolutions: confirm rendered chart labels are inside SVG and PC controls fit.
 for w,h in [(1920,1080),(1366,768),(1000,690),(390,844)]:
  pg.set_viewport_size({'width':w,'height':h});pg.wait_for_timeout(170);scrub(state()['end']*.70);pg.wait_for_timeout(100)
  bounds=pg.evaluate('''()=>({page:[document.documentElement.scrollWidth,innerWidth],control:document.querySelector(".checks").getBoundingClientRect().bottom,svgs:[...document.querySelectorAll("svg")].map(s=>({w:s.clientWidth,h:s.clientHeight,overflow:[...s.querySelectorAll("text")].filter(e=>{let b=e.getBBox(),m=e.getCTM(),a=[new DOMPoint(b.x,b.y).matrixTransform(m),new DOMPoint(b.x+b.width,b.y+b.height).matrixTransform(m),new DOMPoint(b.x,b.y+b.height).matrixTransform(m),new DOMPoint(b.x+b.width,b.y).matrixTransform(m)];return a.some(p=>p.x< -1.5||p.x>s.clientWidth+1.5||p.y< -1.5||p.y>s.clientHeight+1.5)}).map(e=>e.textContent)}))})''')
  check(f'{w}x{h}: Grafikbeschriftungen und horizontale Seitenbreite',bounds['page'][0]<=w and all(not i['overflow'] for i in bounds['svgs']) and (w<881 or bounds['control']<=h),bounds)
  shot(f'HTML08_Verlaeufe_{w}x{h}.png')
  edge=pg.evaluate('''()=>{let saved={...p},savedT=t,out=[];for(let m of [.1,.6])for(let D of [5,30])for(let amp of [0,.1,15]){p={m,D,amp,N:4,speed:1};t=end()*.875;draw();let overflow=[...document.querySelectorAll("svg")].flatMap(s=>[...s.querySelectorAll("text")].filter(e=>{let b=e.getBBox(),m=e.getCTM(),a=[new DOMPoint(b.x,b.y).matrixTransform(m),new DOMPoint(b.x+b.width,b.y+b.height).matrixTransform(m),new DOMPoint(b.x,b.y+b.height).matrixTransform(m),new DOMPoint(b.x+b.width,b.y).matrixTransform(m)];return a.some(p=>p.x< -1.5||p.x>s.clientWidth+1.5||p.y< -1.5||p.y>s.clientHeight+1.5)}).map(e=>e.textContent));out.push({m,D,amp,overflow})}p=saved;t=savedT;draw();return out}''')
  check(f'{w}x{h}: 12 Randfälle ohne abgeschnittene Beschriftungen',all(not x['overflow'] for x in edge),[x for x in edge if x['overflow']])
 check('Keine externen Ressourcenabrufe',all(x.startswith('file:') for x in requests),requests)
 check('Keine JS-Fehler, Konsolenwarnungen oder -fehler',not errors and not console,(errors,console))
 b.close()
(root/'html-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));print('FINAL',sum(a['passed'] for a in results),'/',len(results))
assert all(a['passed'] for a in results)
