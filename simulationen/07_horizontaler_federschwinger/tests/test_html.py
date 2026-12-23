"""Offline Chromium checks of simulation 07 against the approved Python reference.
Run from the simulation directory or tests. CHROMIUM_PATH selects browser executable.
"""
import json,math,os,sys,random,pathlib,importlib.util
import numpy as np
from playwright.sync_api import sync_playwright
from PIL import Image
root=pathlib.Path(__file__).resolve().parent
reference=root.parent/'horizontaler_federschwinger.py'
if not reference.exists():reference=root.parent.parent/'kapitel-schwingungen/07/07_Horizontaler_Federschwinger.py'
spec=importlib.util.spec_from_file_location('reference07',reference);ref=importlib.util.module_from_spec(spec);sys.modules[spec.name]=ref;spec.loader.exec_module(ref)
results=[];errors=[];console=[];requests=[]
def check(name,ok,details=''):
    r=dict(name=name,passed=bool(ok),details=str(details));results.append(r)
    print('OK' if ok else 'FAIL',name,details,flush=True)
def near(a,b,tol=1e-10):return bool(np.allclose(a,b,rtol=tol,atol=tol))
def state(page):return page.evaluate('({p,t:clock.t,running:clock.running,last:clock.last,marks,info:info(p),d:model(p,clock.t)})')
def field(page,k,s):
    e=page.locator('#'+k+'-field');e.fill(str(s));e.press('Enter')
def slider(page,k,value):
    page.locator('#'+k+'-range').evaluate('(e,v)=>{e.value=String(v);e.dispatchEvent(new Event("input",{bubbles:true}))}',value)
def screenshot(page,name):
    page.wait_for_timeout(120);page.screenshot(path=str(root/name),full_page=True)
with sync_playwright() as pw:
    executable=os.environ.get('CHROMIUM_PATH','/tmp/sim06-chromium')
    b=pw.chromium.launch(executable_path=executable,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
    ctx=b.new_context(viewport={'width':1366,'height':768},offline=True)
    page=ctx.new_page();page.set_default_timeout(10000)
    page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.on('console',lambda m:console.append([m.type,m.text]) if m.type in ('warning','error') else None)
    page.goto((root.parent/'simulation.html').as_uri());page.wait_for_timeout(200)
    s=state(page)
    check('Eigenständiger Offline-Start und Startwerte',s['p']=={'m':.25,'D1':12,'D2':12,'A':8,'N':4,'speed':1,'phase':'cos'} and s['t']==0 and page.locator('#motion rect').count()==1)
    check('Korrekte Startphase, keine Zukunftsspur, momentane Kraftpunkte',near(s['d']['s'],.08) and near(s['d']['v'],0) and page.locator('[data-trace]').count()==0 and page.locator('[data-force]').count()==3)
    check('Theorie und Kraftgesetz zunächst ausgeblendet',page.locator('#theoryRead').is_hidden() and page.locator('[data-guide]').count()==0)
    screenshot(page,'HTML07_Start_1366x768.png')
    r=random.Random(707)
    cases=[]
    for d1 in [5,12,30]:
        for d2 in [5,12,30]:
            for a in [0,ref.max_amplitude(d1,d2)]:
                for phase in ['cos','sin']:
                    q=ref.Parameters(D1=d1,D2=d2,A=a,phase=phase)
                    for t in (0,q.T/4,q.T/2,q.T,4*q.T): cases.append([q.m,d1,d2,a,phase,t])
    for i in range(160):
        d1,d2=r.uniform(5,30),r.uniform(5,30);a=r.uniform(0,ref.max_amplitude(d1,d2))
        cases.append([r.uniform(.1,.6),d1,d2,a,r.choice(['cos','sin']),r.uniform(0,8)])
    keys=['s','v','a','F1','F2','Fres','x','L1','L2','F0','D','T','f','omega']
    py=[]
    for m,d1,d2,a,ph,t in cases:
        q=ref.Parameters(m=m,D1=d1,D2=d2,A=a,phase=ph);z=ref.model(q,t);py.append([float(z[k]) for k in keys])
    js=page.evaluate('''([cases,keys])=>cases.map(([m,D1,D2,A,phase,t])=>{let z=model({...DEFAULT,m,D1,D2,A,phase},t);return keys.map(k=>z[k])})''',[cases,keys])
    err=float(np.max(np.abs(np.asarray(js)-np.asarray(py))))
    check(f'Numerische Python-Parität: {len(cases)} Fälle, 14 Größen',near(js,py),f'max. absolute Abweichung {err:.3g}')
    check('Zugfedern, Geometrie, Newton und Kräftebilanz',all(z[7]>=.26-1e-10 and z[8]>=.26-1e-10 and near(z[7]+z[8]+.12,1) and z[3]<=1e-10 and z[4]>=-1e-10 and near(z[5],c[0]*z[2]) and near(z[5],-z[10]*z[0]) for c,z in zip(cases,js)))
    check('Energieerhaltung und Periodenskalierung',all(near(.5*c[0]*z[1]**2+.5*z[10]*z[0]**2,.5*z[10]*(c[3]/100)**2) for c,z in zip(cases,js)) and near(page.evaluate('''()=>[info({...DEFAULT,m:.5}).T/info(DEFAULT).T,info({...DEFAULT,D1:24,D2:24}).T/info(DEFAULT).T,info({...DEFAULT,A:0}).T/info(DEFAULT).T]'''),[math.sqrt(2),1/math.sqrt(2),1]))
    check('Exakte durchlaufene Extrema cos/sin inkl. Nullamplitude',near(page.evaluate('''()=>["cos","sin"].flatMap(phase=>{let q={...DEFAULT,phase},T=info(q).T;return [traversed(q,0),traversed(q,T/4),traversed(q,T/2),traversed(q,T)]}).concat([traversed({...DEFAULT,A:0},1)])'''),[[.08,.08],[0,.08],[-.08,.08],[-.08,.08],[0,0],[0,.08],[0,.08],[-.08,.08],[0,0]]))
    clocks=page.evaluate('''()=>[.1,.25,1,2].map(speed=>{let q={...DEFAULT,speed},c=new Clock;c.running=true;c.last=100;let a=c.advance(q,100.2);c.running=false;let b=c.advance(q,104);c.running=true;let d=c.advance(q,1000),run=c.running;c.seek(q,0);return [a,b,d,run,c.t]})''')
    check('Zeitfortschritt und Endbegrenzung bei vier Tempi',all(near(z[:3],[.2*rate,.2*rate,ref.DEFAULT.duration]) and z[3] is False and z[4]==0 for rate,z in zip([.1,.25,1,2],clocks)))
    field(page,'D1','24,0');check('Direkteingabe deutsches Dezimalkomma und Regler',state(page)['p']['D1']==24 and float(page.locator('#D1-range').input_value())==24)
    slider(page,'D2',5);s=state(page);check('Regler synchronisiert Zahleneingabe; asymmetrische Ruhelage',s['p']['D2']==5 and page.locator('#D2-field').input_value()=='5,00' and s['info']['xeq']<.5)
    field(page,'A','15');s=state(page);check('Amplitude auf zulässige Zugfedernreserve begrenzt',near(s['p']['A'],s['info']['Amax']) and near(float(page.locator('#A-field').input_value().replace(',','.')),s['info']['Amax']))
    field(page,'m','NaN');check('Nicht-endliche Nutzereingabe abgewiesen',state(page)['p']['m']==.25 and 'Ungültige Eingabe' in page.locator('#status').inner_text())
    page.locator('#m-range').press('ArrowRight');check('Tastatur-Schrittweite',near(state(page)['p']['m'],.26))
    page.locator('#law').click();page.locator('#theory').click()
    check('Kraftgesetz: drei vollständige gestrichelte Hilfslinien und Theoriewerte',page.locator('[data-guide]').count()==3 and page.locator('#lawRead').inner_text() and page.locator('#theoryRead').is_visible() and 'rad/s' in page.locator('#theoryRead').inner_text())
    T=state(page)['info']['T'];field(page,'t',round(.48*T,3));s=state(page)
    check('Direkte Zeiteingabe, progressive Kurve',s['t']>0 and page.locator('[data-trace] polyline').count()==1 and near(page.evaluate('trace(p,clock.t).at(-1)'),[s['t'],100*s['d']['s']]))
    page.locator('#mark1').click();check('Erste Zeitmarke gesetzt',state(page)['marks'][0] is not None and page.locator('[data-marker="1"]').count()==1)
    field(page,'t',round(1.48*T,3));page.locator('#mark2').click();s=state(page)
    check('Zweite Zeitmarke und gemessene Zeitdifferenz',s['marks'][1] is not None and abs(abs(s['marks'][1]-s['marks'][0])-T)<.002 and 'Δt' in page.locator('#markRead').inner_text())
    screenshot(page,'HTML07_Asymmetrisch_1366x768.png')
    page.locator('#individual').click();check('Einzelkräfte unabhängig ausblendbar',page.locator('[data-force]').count()==1 and page.locator('[data-force="Fres"]').count()==1 and page.locator('#forceLegend').inner_text().count('F')==1)
    page.locator('#resultant').click();check('Rückstellkraft unabhängig ausblendbar und Legende passend',page.locator('[data-force]').count()==0 and not page.locator('#lawRead').inner_text() and not page.locator('#forceLegend').inner_text())
    page.locator('#individual').click();page.locator('#resultant').click()
    bnd=page.locator('#timePlot').bounding_box();g=page.evaluate('geometry')
    page.mouse.click(bnd['x']+g['left']+(g['right']-g['left'])*.32*T/g['duration'], bnd['y']+(g['top']+g['bottom'])/2)
    check('Zeitsprung per echtem Mausereignis verkürzt Zeitkurve',abs(state(page)['t']-.32*T)<.004 and not state(page)['running'])
    page.locator('#markClear').click();check('Zeitmarken löschen',state(page)['marks']==[None,None] and page.locator('[data-marker]').count()==0)
    page.locator('#phase').select_option('sin');s=state(page);check('Sinusstart: Anfangsauslenkung Null und Geschwindigkeit positiv',s['p']['phase']=='sin' and s['t']==0 and abs(s['d']['s'])<1e-12 and s['d']['v']>0)
    page.locator('#phase').select_option('cos');s=state(page);check('Cosinusstart: positive Amplitude, Geschwindigkeit Null',s['p']['phase']=='cos' and near(s['d']['s'],s['p']['A']/100))
    page.locator('#reset').click();s=state(page);check('Vollständiger Startwerte-Reset',s['p']=={'m':.25,'D1':12,'D2':12,'A':8,'N':4,'speed':1,'phase':'cos'} and s['t']==0 and s['marks']==[None,None] and page.locator('#individual').is_checked() and page.locator('#resultant').is_checked() and not page.locator('#law').is_checked() and not page.locator('#theory').is_checked())
    field(page,'m','0,6');field(page,'D1','5');field(page,'D2','5');field(page,'N','6')
    for rate in [.25,1,2]:
        page.locator('#rewind').click();field(page,'speed',rate)
        page.evaluate('''()=>{window.clicktimes=[];if(!window.testclock){document.getElementById("play").addEventListener("click",()=>window.clicktimes.push(performance.now()/1000),true);window.testclock=true}}''')
        page.locator('#play').click();page.wait_for_timeout(320);page.locator('#play').click();s=state(page);ts=page.evaluate('clicktimes')
        expected=(ts[-1]-ts[-2])*rate
        check(f'Echte Browserwiedergabe Tempo {rate}',not s['running'] and s['t']>0 and abs(s['t']-expected)<.025,(s['t'],expected))
        page.wait_for_timeout(100);check(f'Pause hält Zeit Tempo {rate}',near(state(page)['t'],s['t']))
    page.locator('#reset').click();field(page,'N',2);s=state(page)
    check('Zeitfenster folgt Zahl der Perioden',s['p']['N']==2 and near(page.evaluate('geometry.duration'),2*s['info']['T']))
    field(page,'t',100);check('Zeiteingabe oberhalb Dauer begrenzt',near(state(page)['t'],state(page)['info']['duration']))
    page.locator('#play').click();check('Start am Ende beginnt neue Bewegung',state(page)['running'] and state(page)['t']<state(page)['info']['duration']*.2)
    page.locator('#play').click();page.locator('#rewind').click();check('Anfang setzt Zeit und Kurven zurück',state(page)['t']==0 and page.locator('[data-trace]').count()==0)
    field(page,'A','0');slider(page,'t',.2);s=state(page);check('Nullamplitude bleibt in Gleichgewicht und Zugspannung',near(s['d']['s'],0) and near(s['d']['Fres'],0) and page.locator('[data-force]').count()==3)
    # Check every layout with the full controls and theory enabled.
    for w,h in [(1920,1080),(1366,768),(1000,690),(390,844)]:
        page.set_viewport_size({'width':w,'height':h});page.locator('#reset').click();field(page,'D1','30');field(page,'D2','5');field(page,'A','15');page.locator('#law').check();page.locator('#theory').check();field(page,'t',.5*state(page)['info']['T']);page.wait_for_timeout(200)
        layout=page.evaluate('''()=>({W:innerWidth,sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,controls:[...document.querySelectorAll("aside input, aside button, aside select, #theoryRead, #readout")].map(e=>{let r=e.getBoundingClientRect();return [e.id,r.x,r.y,r.right,r.bottom]}),plots:[...document.querySelectorAll("svg")].map(e=>[e.id,e.clientWidth,e.clientHeight])})''')
        horiz=layout['W']==layout['sw'] and all(z[1]>=0 and z[3]<=w+.8 for z in layout['controls'])
        vertical=w<881 or all(z[2]>=0 and z[4]<=h+.8 for z in layout['controls'])
        check(f'Layout {w} × {h}: Bedienelemente ohne horizontale Überläufe',horiz and vertical and (w<881 or layout['sh']<=h+1) and all(z[1]>200 and z[2]>135 for z in layout['plots']),layout)
        screenshot(page,f'HTML07_Layout_{w}x{h}.png')
    check('Keine unbehandelten JavaScript- oder Konsolenfehler',not errors and not console,(errors,console))
    check('Keine externen Ressourcenabrufe',all(r.startswith('file:') for r in requests),requests)
    b.close()
(root/'html-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
print('FINAL',sum(a['passed'] for a in results),'/',len(results),flush=True)
assert all(a['passed'] for a in results)
