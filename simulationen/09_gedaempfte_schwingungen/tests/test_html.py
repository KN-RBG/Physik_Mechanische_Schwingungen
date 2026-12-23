"""Offline regression: browser test of standalone HTML09 and approved Python model.
Run with Python, NumPy, Matplotlib, Tkinter, Pillow, Playwright and Chromium.
CHROMIUM_PATH may override the installed Chromium executable."""
import importlib.util,sys,pathlib,random,math,json,os,hashlib
import numpy as np
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).parent.resolve()
html=root/'simulation.html'
if not html.exists(): html=root.parent/'simulation.html'
source=root.parent/'gedaempfte_schwingungen.py'
if not source.exists(): source=root.parent/'kapitel-schwingungen/09/09_Gedaempfte_Schwingungen.py'
spec=importlib.util.spec_from_file_location('reference09',source);ref=importlib.util.module_from_spec(spec);sys.modules['reference09']=ref;spec.loader.exec_module(ref)
results=[];errors=[];requests=[];console=[]
def check(name,condition,detail=''):
    r={'name':name,'passed':bool(condition),'detail':str(detail)};results.append(r);print(('OK' if condition else 'FAIL'),name,detail,flush=True)
def near(a,b,tol=1e-10):return bool(np.allclose(a,b,rtol=tol,atol=tol))
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 ctx=b.new_context(viewport={'width':1366,'height':768},offline=True)
 pg=ctx.new_page();pg.on('pageerror',lambda e: errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.on('console',lambda m:console.append([m.type,m.text]) if m.type in ('warning','error') else None)
 pg.goto(html.as_uri());pg.wait_for_timeout(170)
 def state():return pg.evaluate('({p,t,running,vis,win})')
 def val(k,x):pg.locator('#'+k+'-field').fill(str(x));pg.locator('#'+k+'-field').press('Enter')
 def slid(k,x):pg.locator('#'+k+'-range').evaluate('(e,v)=>{e.value=String(v);e.dispatchEvent(new Event("input",{bubbles:true}))}',x)
 def advance(x):pg.evaluate('x=>{stop();t=x;draw()}',x)
 def shot(name):pg.screenshot(path=str(root/name),full_page=True)
 def curves(svg,k):return pg.locator('#'+svg+' [data-curve="'+k+'"]').count()
 def point(svg,k):return pg.locator('#'+svg+' [data-point="'+k+'"]').count()
 def text(id):return pg.locator('#'+id).inner_text()
 def checkplot(k,var):return pg.locator('#'+k+' [data-curve="'+var+'"]').count()
 check('Offline-Start und drei Grafiken',pg.url.startswith('file:') and pg.locator('svg').count()==3 and pg.locator('#motion [data-cart]').count()==2)
 check('Defaultparameter, Beginn und Checkboxen',state()=={'p':{'m':.25,'D':12,'amp':8,'F':.075,'k':.35,'speed':1},'t':0,'running':False,'vis':{'dry':True,'visc':True,'ideal':True,'forces':True,'hulls':True},'win':6})
 check('Keine Zukunftskurven am Anfang',all(curves(i,k)==0 for i in ('st','et') for k in ('dry','visc','ideal')) and all(point('st',k)==1 for k in ('dry','visc','ideal')))
 check('Anfangswerte, Dezimalkomma und echte Indizes','0,0384 J' in text('live') and pg.locator('#info sub').count()>=3 and pg.locator('#live sub').count()==2)
 shot('HTML09_Start_1366x768.png')
 # Numeric parity on parameter grid; exact half periods and stop boundaries, near critical, random.
 cases=[]
 for m in [.1,.25,.6]:
  for D in [5,12,30]:
   for amp in [0,8,15]:
    for F in [0,.075,1.5]:
     for k in [0,.35,2*math.sqrt(m*D),10]:
      q=ref.Params(m,D,amp,F,k)
      times=[0,.123,q.T0/2,q.T0,1.4*q.T0,4*q.T0,20]
      if q.q>0:
       n=max(0,math.ceil((q.x0-q.q)/(2*q.q)-1e-12));stop=n*q.T0/2
       if stop>0 and stop<=20:times += [stop-1e-9,stop,stop+1e-9]
      cases.extend([[m,D,amp,F,k,x] for x in times])
 rng=random.Random(909)
 for i in range(250):
  m=rng.uniform(.1,.6);D=rng.uniform(5,30);amp=rng.uniform(0,15);F=rng.uniform(0,1.5);k=rng.uniform(0,10);cases.append([m,D,amp,F,k,rng.uniform(0,20)])
 for eps in [-1e-7,-1e-12,0,1e-12,1e-7]:
  for t1 in [0,.05,.1,.5,2,20]:cases.append([.25,12,8,.075,2*math.sqrt(3)+eps,t1])
 for F in [1e-18,1e-9,1e-6]:
  for t1 in [0,.5,2,20]:cases.append([.25,12,8,F,.35,t1])
 js=pg.evaluate('cs=>cs.map(([m,D,amp,F,k,t])=>{let q={m,D,amp,F,k},d=dry(q,t),v=viscous(q,t),u=undamped(q,t);return [d.s,d.v,v.s,v.v,u.s,u.v,energy(q,d.s,d.v),energy(q,v.s,v.v),dryContact(q,d.s,d.v,t),T0(q),delta(q),kcrit(q),qR(q),E0(q),linearEnvelope(q,t),Number(dryStopped(q,t)),regime(q),viscEnvelope(q,t),dryTurns(q,t)]})',cases)
 py=[]
 for m,D,a,F,k,t in cases:
  q=ref.Params(m,D,a,F,k);d=ref.dry(q,t);v=ref.viscous(q,t);u=ref.undamped(q,t);turn=ref.dry_turns(q,t)
  py.append([*map(float,(*d,*v,*u)),float(ref.energy(q,*d)),float(ref.energy(q,*v)),float(ref.dry_contact_force(q,*d,t)),q.T0,q.delta,q.kcrit,q.q,q.E0,float(ref.dry_linear_envelope(q,t)),int(ref.dry_stopped(q,t)),q.regime,None if q.k>=q.kcrit else float(ref.visc_envelope(q,t)),np.column_stack(turn).tolist()])
 d=float(np.max(np.abs(np.asarray([x[:16] for x in js])-np.asarray([x[:16] for x in py]))));check(f'Python-Parität: {len(cases)} Fälle / 16 skalare Werte',near([x[:16] for x in js],[x[:16] for x in py]),f'max. absolute Abweichung {d:.3g}')
 check('Python-Parität Regimeklassifikation',all(a[16]==z[16] for a,z in zip(js,py)))
 check('Python-Parität exponentielle Hüllen',all((a[17] is None and z[17] is None) or (a[17] is not None and z[17] is not None and near(a[17],z[17])) for a,z in zip(js,py)))
 check('Python-Parität vollständige Umkehrpunktfolgen',all(len(a[18])==len(z[18]) and near(a[18],z[18]) for a,z in zip(js,py)))
 check('Nichtnegative mechanische Energie und Energieabnahme',all(0<=a[6]<=a[13]+1e-12 and 0<=a[7]<=a[13]+1e-12 for a in js))
 check('Trockene Haftreibung balanciert Federkraft',all(not a[15] or near(a[8],c[1]*a[0]) for a,c in zip(js,cases)))
 check('Viskose Energie monotone Abnahme in allen drei Regimen',pg.evaluate('()=>[.35,kcrit(p),10].every(k=>{let q={...p,k},old=E0(q);for(let i=0;i<2000;i++){let z=viscous(q,i/100),e=energy(q,z.s,z.v);if(e>old+1e-12)return false;old=e}return true})'))
 for k,x,expected in [('m','0,41',.41),('D','20,1',20.1),('amp','12,35',12.35),('F','0,1234',.1234),('k','0,8345',.8345),('speed','0,53',.53)]:
  val(k,x);check('Direkte Eingabe '+k,near(state()['p'][k],expected) and near(float(pg.locator('#'+k+'-range').input_value()),expected),state()['p'][k])
 for k,x,expected in [('m',.18,.18),('D',25.5,25.5),('amp',5.5,5.5),('F',.225,.225),('k',6.525,6.525),('speed',1.8,1.8)]:
  slid(k,x);check('Regler synchronisiert '+k,near(state()['p'][k],expected) and near(float(pg.locator('#'+k+'-field').input_value().replace(',','.')),expected),state()['p'][k])
 before=state()['p']['m'];pg.locator('#m-range').press('ArrowRight');check('Regler mit Tastatur bedienbar',near(state()['p']['m'],before+.01))
 pg.locator('#m-range').press('Home');check('Regler-Tastatur Home erreicht Grenze',near(state()['p']['m'],.1))
 for k,x in [('m','0'),('D','NaN'),('amp','15,1'),('F','−1'),('k','Infinity'),('speed','0')]:
  before=state()['p'][k];val(k,x);check('Ungültige Eingabe '+k,state()['p'][k]==before and 'Ungültiger Wert' in text('status'))
 pg.locator('#reset').click();pg.locator('#critical').click()
 check('Grenzfall direkt und exakt einstellbar',near(state()['p']['k'],ref.DEFAULT.kcrit,1e-13) and 'Aperiodischer Grenzfall' in text('info'))
 pg.locator('#k-field').focus();pg.locator('#reset').focus()
 check('Rundung der Anzeige ändert den exakten Grenzfall nicht',near(state()['p']['k'],ref.DEFAULT.kcrit,1e-13))
 advance(3);shot('HTML09_Grenzfall_1366x768.png');val('k','8');check('Überkritischer Kriechfall', 'Kriechfall' in text('info') and not curves('st','exponential'))
 advance(3);shot('HTML09_Kriechfall_1366x768.png')
 pg.locator('#reset').click();advance(3.2)
 check('Fortschreitende Zeitkurven',curves('st','dry')==curves('st','visc')==curves('et','dry')==curves('et','visc')==1 and pg.evaluate("()=>document.querySelector('#st [data-curve=dry]').getAttribute('points').split(' ').length")>20)
 check('Zeitkurve endet bei aktueller Zeit, nicht Fensterende',pg.evaluate("()=>{let e=document.querySelector('#st [data-curve=dry]'),x=e.points.getItem(e.points.numberOfItems-1).x,clip=document.querySelector('#st-clip rect');return Math.abs(x-(Number(clip.getAttribute('x'))+Number(clip.getAttribute('width'))*t/win))<.002}"))
 baseline=pg.evaluate("()=>({en:document.querySelector('#et').innerHTML,motion:document.querySelector('#motion').innerHTML,t})")
 pg.locator('#dry').uncheck()
 check('Konstante Kurve unabhängig verborgen',not curves('st','dry') and curves('st','visc')==1 and not curves('st','linear') and not point('st','turn'))
 check('Konstante Legenden folgen Ausblenden',not any(x in text('sLegend') for x in ('Konstante Reibung','Umkehrpunkte','Linearer Trend')) and 'Exponentielle Hülle' in text('sLegend'))
 check('Konstant aus: Energie und Wagen unverändert', baseline==pg.evaluate("()=>({en:document.querySelector('#et').innerHTML,motion:document.querySelector('#motion').innerHTML,t})"))
 shot('HTML09_Einzelkurve_viskos_1366x768.png')
 pg.locator('#dry').check();pg.locator('#visc').uncheck()
 check('Viskose Kurve und Hüllen unabhängig verborgen',curves('st','dry')==1 and not curves('st','visc') and not curves('st','exponential') and 'Viskose Reibung' not in text('sLegend'))
 check('Viskos aus: Energie und Wagen unverändert',baseline==pg.evaluate("()=>({en:document.querySelector('#et').innerHTML,motion:document.querySelector('#motion').innerHTML,t})"))
 pg.locator('#dry').uncheck()
 check('Beide Dämpfungen ausgeblendet: Referenz bleibt',curves('st','ideal')==1 and not curves('st','dry') and not curves('st','visc') and text('sLegend')=='Ungedämpft')
 pg.locator('#ideal').uncheck()
 check('Alle Auslenkungen aus: keine leere Legende, beide Energien weiter vorhanden',pg.locator('#sLegend').is_hidden() and pg.locator('#st [data-curve],#st [data-point]').count()==0 and curves('et','dry')==curves('et','visc')==1)
 pg.locator('#visc').check()
 check('Wiedereinblenden stellt zurückliegenden Verlauf wieder her',curves('st','visc')==1 and state()['t']==3.2 and pg.evaluate("()=>document.querySelector('#st [data-curve=visc]').points.numberOfItems>500"))
 pg.locator('#hulls').uncheck();check('Hüllen und Punkte separat ausblendbar',not curves('st','exponential') and not point('st','turn') and curves('st','visc')==1)
 pg.locator('#forces').uncheck();check('Kraftpfeile separat ausblendbar',pg.locator('#motion [data-force]').count()==0 and pg.locator('#forceLegend').is_hidden())
 pg.locator('#reset').click();advance(3.2);shot('HTML09_Verlaeufe_1366x768.png')
 # Real browser playback, controls and parameter changes.
 pg.locator('#reset').click();pg.locator('#play').click();pg.wait_for_timeout(300)
 before=state()['t'];pg.locator('#dry').uncheck();q=state()
 check('Checkbox während laufender Animation pausiert/rewindet nicht',q['running'] and q['t']>=before and not q['vis']['dry'])
 pg.wait_for_timeout(150);check('Animation nach Checkboxwechsel läuft weiter',state()['t']>q['t'] and curves('et','dry')==1 and not curves('st','dry'))
 pg.locator('#play').click();at=state()['t'];pg.wait_for_timeout(150);check('Pause hält Zeit konstant',not state()['running'] and near(state()['t'],at))
 pg.locator('#play').click();pg.wait_for_timeout(100);val('speed','0,5');q=state();check('Tempoänderung während Bewegung ohne Phasensprung',q['running'] and q['t']>=at)
 val('D','24');check('Parameteränderung stoppt und startet bei 0',state()['t']==0 and not state()['running'] and not state()['vis']['dry'])
 pg.locator('#window').select_option('3');check('Zeitfenster synchron',state()['win']==3 and state()['t']==0)
 advance(2.98);val('speed','2');pg.locator('#play').click();pg.wait_for_timeout(200)
 check('Automatisches Ende der Animation exakt am Zeitfenster',not state()['running'] and near(state()['t'],3) and text('play')=='Neu starten')
 pg.locator('#play').click();pg.wait_for_timeout(70);check('Start nach Ende beginnt neu',state()['running'] and state()['t']<2.8)
 pg.locator('#rewind').click();check('Anfang stoppt und setzt Uhr zurück, behält Parameter und Checkboxen',state()['t']==0 and not state()['running'] and state()['p']['D']==24 and not state()['vis']['dry'])
 pg.locator('#reset').click();check('Startwerte setzen alle Parameter und Checkboxen zurück',state()=={'p':{'m':.25,'D':12,'amp':8,'F':.075,'k':.35,'speed':1},'t':0,'running':False,'vis':{'dry':True,'visc':True,'ideal':True,'forces':True,'hulls':True},'win':6})
 val('amp','0');advance(2);check('Nullamplitude, ruhende Wagen und keine Energie',pg.evaluate('()=>[dry(p,t),viscous(p,t)].every(z=>z.s===0&&z.v===0&&energy(p,z.s,z.v)===0)'))
 shot('HTML09_Nullamplitude_1366x768.png')
 pg.locator('#reset').click();val('F','0');val('k','0');advance(3);check('Nullreibung: identische ungedämpfte Kurven',pg.evaluate('()=>["dry","visc","ideal"].map(k=>document.querySelector("#st [data-curve="+k+"]").getAttribute("points")).every((x,i,a)=>x===a[0])'))
 pg.locator('#reset').click()
 for w,h in [(1920,1080),(1366,768),(1000,690),(390,844)]:
  pg.set_viewport_size({'width':w,'height':h});pg.wait_for_timeout(100);advance(3.2);pg.wait_for_timeout(80)
  bounds=pg.evaluate('''()=>({page:[document.documentElement.scrollWidth,innerWidth,document.documentElement.scrollHeight,innerHeight],body:document.querySelector("main").getBoundingClientRect().bottom,svgs:[...document.querySelectorAll("svg")].map(s=>({w:s.clientWidth,h:s.clientHeight,overflow:[...s.querySelectorAll("text")].filter(e=>{let b=e.getBBox(),m=e.getCTM(),a=[new DOMPoint(b.x,b.y).matrixTransform(m),new DOMPoint(b.x+b.width,b.y+b.height).matrixTransform(m),new DOMPoint(b.x,b.y+b.height).matrixTransform(m),new DOMPoint(b.x+b.width,b.y).matrixTransform(m)];return a.some(p=>p.x< -1.5||p.x>s.clientWidth+1.5||p.y< -1.5||p.y>s.clientHeight+1.5)}).map(e=>e.textContent)}))})''')
  check(f'{w}x{h}: Grafikbeschriftungen und horizontale Seitenbreite',bounds['page'][0]<=w and all(not i['overflow'] for i in bounds['svgs']) and (w<881 or bounds['body']<=h and bounds['page'][2]<=h),bounds)
  shot(f'HTML09_Verlaeufe_{w}x{h}.png')
  edge=pg.evaluate('''()=>{let saved={...p},savedT=t,out=[];for(let m of [.1,.6])for(let D of [5,30])for(let amp of [0,.1,15]){p={m,D,amp,F:1.5,k:10,speed:1};t=5.5;draw();let overflow=[...document.querySelectorAll("svg")].flatMap(s=>[...s.querySelectorAll("text")].filter(e=>{let b=e.getBBox(),m=e.getCTM(),a=[new DOMPoint(b.x,b.y).matrixTransform(m),new DOMPoint(b.x+b.width,b.y+b.height).matrixTransform(m),new DOMPoint(b.x,b.y+b.height).matrixTransform(m),new DOMPoint(b.x+b.width,b.y).matrixTransform(m)];return a.some(p=>p.x< -1.5||p.x>s.clientWidth+1.5||p.y< -1.5||p.y>s.clientHeight+1.5)}).map(e=>e.textContent));out.push({m,D,amp,overflow})}p=saved;t=savedT;draw();return out}''')
  check(f'{w}x{h}: 12 Randfälle ohne abgeschnittene Beschriftungen',all(not x['overflow'] for x in edge),[x for x in edge if x['overflow']])
 check('Keine externen Ressourcenabrufe',all(x.startswith('file:') for x in requests),requests)
 check('Keine JS-Fehler, Konsolenwarnungen oder -fehler',not errors and not console,(errors,console))
 b.close()
(root/'html-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));print('FINAL',sum(a['passed'] for a in results),'/',len(results))
assert all(a['passed'] for a in results)
