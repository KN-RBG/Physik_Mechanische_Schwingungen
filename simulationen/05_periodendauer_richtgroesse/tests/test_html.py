"""Offline Playwright tests against approved Python reference and actual HTML entry point."""
import pathlib,sys,os,importlib.util,math,random,json,time
import numpy as np
from playwright.sync_api import sync_playwright
from PIL import Image
root=pathlib.Path(__file__).parent.resolve()
reference=root/'reference.py'
if not reference.exists():reference=root.parent/'periodendauer_richtgroesse.py'
spec=importlib.util.spec_from_file_location('reference05',reference);ref=importlib.util.module_from_spec(spec);sys.modules['reference05']=ref;spec.loader.exec_module(ref)
results=[];errors=[];console=[];requests=[]
def check(group,name,ok,details=''):
    r=dict(group=group,name=name,passed=bool(ok),details=str(details));results.append(r);print(('OK' if ok else 'FAIL'),group,name,details,flush=True)
def near(a,b,tol=1e-10):return bool(np.allclose(a,b,rtol=tol,atol=tol))
def state(page):return page.evaluate('({p,clock:{...clock},marks,rows,nextNumber,selected,tab,fit:activeFit?{a:activeFit.a,b:activeFit.b}:null})')
def field(page,k,s):
    e=page.locator('#'+k+'-field');e.fill(str(s));e.press('Enter')
def slider(page,k,value):
    page.locator('#'+k+'-range').evaluate('(e,v)=>{e.value=String(v);e.dispatchEvent(new Event("input",{bubbles:true}))}',value)
def setclock(page,t,watch=0,marks=None):
    page.evaluate('''([t,w,m])=>{clock.setRunning(false,now());clock.t=t;clock.watch=w;if(m)marks=m;syncMarks();refreshWatch();drawExperiment()}''',[t,watch,marks])
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/tmp/sim05-chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
    ctx=b.new_context(viewport={'width':1366,'height':768},offline=True,accept_downloads=True);p=ctx.new_page();p.set_default_timeout(10000)
    p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:requests.append(r.url));p.on('console',lambda m:console.append([m.type,m.text]) if m.type in ('warning','error') else None)
    p.goto((root/'simulation.html' if (root/'simulation.html').exists() else root.parent/'simulation.html').as_uri());p.wait_for_timeout(200)
    check('Technik','Lokale HTML-Datei startet offline',p.url.startswith('file:') and p.locator('#motion polyline').count()==2)
    s=state(p);check('Bedienung','Startwerte und Experimentiermodus ohne Theorie',s['p']=={'m':.25,'D':12,'A':8} and s['clock']['t']==0 and p.locator('#theory').is_hidden() and p.locator('#theoryOption').is_hidden())
    check('Kurven','Keine Zukunftsspur, Startpunkt vorhanden',p.locator('[data-curve]').count()==0 and p.locator('[data-current]').count()==1)
    rng=random.Random(505)
    params=[]
    for m in [.1,.25,.6]:
      for D in [5,12,30]:
        for A in [0,ref.amplitude_limit(m,D)]:
          q=ref.Params(m,D,A)
          for t in [0,q.period/4,q.period/2,q.period,5*q.period]:params.append([m,D,A,t])
    for i in range(150):
      m=rng.uniform(.1,.6);D=rng.uniform(5,30);A=rng.uniform(0,ref.amplitude_limit(m,D));params.append([m,D,A,rng.uniform(0,120)])
    js=p.evaluate('cs=>cs.map(([m,D,A,t])=>{let q={m,D,A},z=model(q,t);return [period(q),ampLimit(m,D),z.s,z.v,z.a,z.extension,z.L,z.Fres]})',params)
    py=[]
    for m,D,A,t in params:
      q=ref.Params(m,D,A);z=ref.model(q,t);py.append([q.period,ref.amplitude_limit(m,D),*[float(z[k]) for k in ('s','v','a','extension','L','Fres')]])
    err=float(np.max(np.abs(np.asarray(js)-np.asarray(py))));check('Physik',f'Python-Parität: {len(params)} Parameter- und Randfälle',near(js,py),f'max. absolute Abweichung {err:.3g}')
    check('Physik','Feder stets ungestaucht, Rückstellkraft = ma',all(z[5]>=-1e-12 and near(z[-1],c[0]*z[4]) for z,c in zip(js,params)))
    vals=p.evaluate('()=>[period({m:.3,D:10,A:3})/period({m:.15,D:10,A:3}),period({m:.6,D:10,A:3})/period({m:.15,D:10,A:3}),period({m:.3,D:20,A:3})/period({m:.3,D:5,A:3}),period({m:.25,D:12,A:0})/period({m:.25,D:12,A:15})]')
    check('Physik','Quadratwurzelgesetze und Amplitudenunabhängigkeit',near(vals,[math.sqrt(2),2,.5,1]),vals)
    expected=p.evaluate('''()=>[.1,.25,.5,1,2].map(speed=>{let c=new Clock(0);c.setSpeed(speed,0);c.watchStart(0);c.advance(2);let a=c.watch;c.setRunning(true,2);c.advance(5);let b=c.watch;c.setRunning(false,6);c.advance(9);let d=c.watch;c.watchStop(9);c.setRunning(true,9);c.advance(11);let e=c.watch;c.watchStart(11);c.advance(12);return [a,b,d,e,c.watch]})''')
    check('Modell','Virtuelle Uhr inkl. Pause, Start und Ende bei fünf Tempi',near(expected,[[0,3*x,4*x,4*x,5*x] for x in [.1,.25,.5,1,2]]),expected)
    check('Modell','Rundung der Messzeit wie Python (einschl. binär exakter Halbwerte)',p.evaluate('[1.0625,1.1875,4.3274,.0005].map(round3)')==[round(x,3) for x in [1.0625,1.1875,4.3274,.0005]])
    x=[.1,.2,.3,.4,.5]
    for k,y in [(1,[3*v+2 for v in x]),(2,[4*v for v in x]),(3,[2.3]*5),(4,[2*math.sqrt(v) for v in x]),(5,[5/math.sqrt(v) for v in x])]:
      j=p.evaluate('([k,x,y])=>{let f=calcFit(k,x,y);return [f.a,f.b,x.map(f.predict)]}',[k,x,y]);f=ref.calculate_fit(ref.FIT_NAMES[k],x,y);check('Modell','Ausgleich '+ref.FIT_NAMES[k],near(j[:2],[f.a,f.b]) and near(j[2],f.predict(x)),j[:2])
    check('Modell','Unzulässige Eingaben/Fits abgewiesen',p.evaluate('''()=>[()=>parse('NaN'),()=>parse('1/2'),()=>count('1,5'),()=>validate({m:.1,D:30,A:15}),()=>measurement(1,{...DEFAULT,A:0},1,1),()=>measurement(1,DEFAULT,1,0),()=>calcFit(1,[1,1],[1,2]),()=>calcFit(5,[0,1],[1,2])].every(f=>{try{f();return false}catch{return true}})'''))
    # GUI via actual input events.
    field(p,'m','0,3');check('Bedienung','Masse direkt und Regler synchron',near(state(p)['p']['m'],.3) and near(float(p.locator('#m-range').input_value()),.3))
    p.locator('#m-range').focus();p.keyboard.press('ArrowRight');check('Bedienung','Tastaturregler exakt im Schritt von 0,01 kg',near(state(p)['p']['m'],.31));slider(p,'D',20);check('Bedienung','Richtgrößenregler synchron',state(p)['p']['D']==20 and p.locator('#D-field').input_value()=='20')
    field(p,'A','5,5');check('Bedienung','Direkte Amplitude',state(p)['p']['A']==5.5)
    field(p,'D','30');field(p,'m','0,1');check('Bedienung','Amplitude automatisch begrenzt',state(p)['p']['A']==3.2 and p.locator('#A-field').input_value()=='3,2')
    field(p,'m','NaN');check('Bedienung','Ungültiger Wert abgewiesen',state(p)['p']['m']==.1 and 'Zahl' in p.locator('#status').inner_text())
    p.click('#reset');check('Bedienung','Startwerte, Tempo, N, Fenster, Uhr zurückgesetzt',state(p)['p']=={'m':.25,'D':12,'A':8} and state(p)['clock']['t']==0 and p.locator('#count').input_value()=='5' and p.locator('#window').input_value()=='10 s')
    p.click('#watchStart');p.wait_for_timeout(200);check('Bedienung','Stoppuhr zählt bei Pause nicht',state(p)['clock']['watch']==0 and p.locator('#watchState').inner_text()=='wartet auf Bewegung')
    for tempo in [.25,1,2]:
      p.click('#reset');field(p,'speed',str(tempo));p.click('#watchStart')
      p.evaluate("""()=>{window.clickTimes={};for(const id of ['play','watchStop']){$(id).addEventListener('click',()=>clickTimes[id+'Before']=now(),{capture:true,once:true});$(id).addEventListener('click',()=>clickTimes[id+'After']=now(),{once:true})}}""")
      p.click('#play');p.wait_for_timeout(380);p.click('#watchStop');times=p.evaluate('clickTimes');p.click('#play');s=state(p);w=s['clock']['watch'];lower=tempo*max(0,times['watchStopBefore']-times['playAfter']);upper=tempo*(times['watchStopAfter']-times['playBefore']);check('Bedienung',f'Echte Browserwiedergabe Tempo {tempo}: Uhr in Simulationszeit',w>0 and lower-.015<=w<=upper+.015 and s['clock']['t']>=w and not s['clock']['running'],[w,lower,upper])
    p.locator('#count').fill('3');p.click('#recordWatch');r=state(p)['rows'][0];check('Bedienung','Stoppuhrmessung ist tatsächlich gemessene Zeit / N',near(r['T'],r['dt']/3) and abs(r['T']-ref.DEFAULT.period)>.05,r)
    setclock(p,5.1)
    g=p.evaluate('({l:timeGeometry.l,r:timeGeometry.r,t:timeGeometry.t,b:timeGeometry.b,W:timeGeometry.W,H:timeGeometry.H})');bb=p.locator('#timePlot').bounding_box();Y=bb['y']+(g['t']+g['b'])/2
    p.mouse.move(bb['x']+g['l']+.11*(g['r']-g['l']),Y);p.mouse.down();p.mouse.move(bb['x']+g['l']+.345*(g['r']-g['l']),Y,steps=6);p.mouse.up();check('Kurven','Zeitmarke per Maus gezogen',3.3<max(state(p)['marks'])<3.6,state(p)['marks'])
    field(p,'t1','1,2');field(p,'t2','3,4');check('Kurven','Zeitmarken direkt, Δt = 2,200 s',near(state(p)['marks'],[1.2,3.4]) and '2,200' in p.locator('#deltaRead').inner_text())
    field(p,'t2','8');check('Kurven','Zeitmarke jenseits simulierter Zeit verworfen',near(state(p)['marks'],[1.2,3.4]))
    p.locator('#count').fill('2');p.click('#recordMarks');r=state(p)['rows'][1];check('Bedienung','Zeitmarkenmessung übernommen',r['dt']==2.2 and r['T']==1.1,r)
    check('Kurven','Fortschreitender Aufbau endet exakt bei aktueller Zeit',near(float(p.locator('[data-curve]').get_attribute('data-end')),5.1))
    p.locator('#window').select_option('5 s');check('Kurven','Zeitfenster folgt Simulationszeit',near(p.evaluate('[timeGeometry.start,timeGeometry.stop]'),[.1,5.1]))
    old=state(p)['rows'];field(p,'m','0,4');check('Bedienung','Parameteränderung setzt Versuch zurück, Daten bleiben',state(p)['rows']==old and state(p)['clock']['t']==0)
    p.click('#analysisTab');p.locator('#rows tr').first.dblclick();check('Bedienung','Doppelklick öffnet Bearbeitung',p.locator('#editDialog').is_visible());p.locator('#edit-N').fill('4');p.locator('#edit-dt').fill('3,7');p.locator('#editForm button[type=submit]').click();r=state(p)['rows'][0];check('Bedienung','Bearbeitung berechnet T erneut',r['N']==4 and r['dt']==3.7 and r['T']==.925,r)
    p.locator('#rows tr').last.click();p.click('#delete');check('Bedienung','Einzelne Messung löschen',len(state(p)['rows'])==1)
    p.on('dialog',lambda d:d.accept());p.click('#clear');check('Bedienung','Tabellenreset inkl. Nummerierung',not state(p)['rows'] and state(p)['nextNumber']==1)
    # Representative test dataset injected solely for graph verification (not preloaded by app).
    p.evaluate('''()=>{rows=[[.1,2.88],[.2,4.12],[.3,5.02],[.4,5.79],[.5,6.52],[.6,7]].map(([m,dt],i)=>measurement(i+1,{m,D:12,A:3},5,dt));nextNumber=7;refreshTable();drawAnalysis()}''')
    p.locator('#ykey').select_option('4');check('Bedienung','Experimentiermodus nur gemessene Punkte, keine automatische Anpassung',p.locator('[data-measured]').count()==6 and p.locator('[data-fit]').count()==0 and p.locator('[data-theory]').count()==0)
    for k in range(1,6):
      p.locator('#fitname').select_option(str(k));check('Bedienung','Ausgleich im Browser: '+ref.FIT_NAMES[k],p.locator('[data-fit]').count()==1 and state(p)['fit'] is not None)
    p.locator('#fitname').select_option('0');ok=True
    for i in range(8):
      p.locator('#xkey').select_option(str(i))
      for j in range(8):
       p.locator('#ykey').select_option(str(j));ok=ok and p.locator('[data-measured]').count()==6 and p.locator('#analysisPlot text').count()>4
    check('Kurven','Alle 64 Achsenkombinationen aufgebaut',ok)
    # Fit expected from actual Python for same rows.
    p.locator('#xkey').select_option('0');p.locator('#ykey').select_option('4');p.locator('#fitname').select_option('2');rp=[ref.Measurement(r['number'],r['m'],r['D'],r['A'],r['N'],r['dt']) for r in state(p)['rows']];x,y=ref.xy(rp,ref.AXIS_KEYS[0],ref.AXIS_KEYS[4]);f=ref.calculate_fit(ref.FIT_NAMES[2],x,y);check('Physik','Linearisierung T²(m) numerisch gleich Python',near(state(p)['fit']['a'],f.a),state(p)['fit'])
    for k in ['CSV','PNG','SVG','PDF']:
      if k!='CSV':p.locator('#imageFormat').select_option(k)
      with p.expect_download() as di:p.click('#csv' if k=='CSV' else '#image')
      d=di.value;fp=root/('html-export.'+k.lower());d.save_as(fp)
      ok=fp.stat().st_size>100
      if k=='CSV':ok=ok and ';0,1;12;3;5;2,88;0,576' in fp.read_text(encoding='utf-8-sig')
      if k=='PNG':ok=ok and Image.open(fp).width>100
      if k=='SVG':ok=ok and '<svg xmlns=' in fp.read_text() and 'data-fit' in fp.read_text()
      if k=='PDF':ok=ok and fp.read_bytes().startswith(b'%PDF')
      check('Export',k+' tatsächlicher Browserdownload',ok,fp.stat().st_size)
    p.locator('#mode').select_option('Demonstrationsmodus');p.locator('#theoryCompare').check();check('Bedienung','Demo-Vergleich optional und getrennt',p.locator('[data-theory]').count()==6 and p.locator('[data-measured]').count()==6)
    p.screenshot(path=str(root/'HTML05_Demo_Auswertung_1366x768.png'),full_page=True);p.click('#expTab');check('Bedienung','Demo-Zahlen und Formel sichtbar',p.locator('#theory').is_visible() and '2π' in p.locator('#theory').inner_text());p.locator('#mode').select_option('Experimentiermodus');check('Bedienung','Experimentiermodus blendet Theorie aus',p.locator('#theory').is_hidden() and not p.locator('#theoryCompare').is_checked())
    p.click('#play');p.wait_for_timeout(80);p.click('#analysisTab');s=state(p);p.wait_for_timeout(150);check('Bedienung','Auswertung pausiert laufende Bewegung',not s['clock']['running'] and near(state(p)['clock']['t'],s['clock']['t']))
    p.click('#expTab');p.click('#reset');field(p,'A','0');setclock(p,3,2,[.2,2.2]);check('Bedienung','Nullamplitude blockiert Messwertaufnahme',p.locator('#recordWatch').is_disabled() and p.locator('#recordMarks').is_disabled())
    p.click('#reset');setclock(p,3.41,2.86,[.82,2.78]);p.locator('#count').fill('3')
    layout=[]
    for w,h in [(1920,1080),(1366,768),(1000,690),(390,844)]:
      for mode in ['Experiment','Auswertung']:
       p.set_viewport_size({'width':w,'height':h});p.click('#expTab' if mode=='Experiment' else '#analysisTab');p.wait_for_timeout(150);p.evaluate('window.scrollTo(0,0)')
       ids=['play','reset','watchStart','recordWatch','recordMarks','count'] if mode=='Experiment' else ['csv','clear','edit','image','fitname','xkey','ykey']
       dim=p.evaluate('ids=>({scrollW:document.documentElement.scrollWidth,scrollH:document.documentElement.scrollHeight,boxes:ids.map(id=>({id,...$(id).getBoundingClientRect().toJSON()}))})',ids);ok=dim['scrollW']<=w+1 and (w<881 or dim['scrollH']<=h+1) and all(z['left']>=-1 and z['right']<=w+1 and (w<881 or z['bottom']<=h+1) for z in dim['boxes']);check('Darstellung',f'{w}×{h} {mode}: kein horizontaler Überlauf, PC-Hauptsteuerung sichtbar',ok,[(z['id'],round(z['bottom'])) for z in dim['boxes']]);layout.append([w,h,mode,dim]);p.screenshot(path=str(root/f'HTML05_{mode}_{w}x{h}.png'),full_page=True)
    p.set_viewport_size({'width':1366,'height':768});p.click('#expTab');p.locator('#mode').select_option('Demonstrationsmodus');p.wait_for_timeout(150);p.screenshot(path=str(root/'HTML05_Demo_1366x768.png'),full_page=True)
    check('Technik','Keine unbehandelten JavaScript-Fehler',not errors,errors);check('Technik','Keine Konsolenwarnungen/-fehler',not console,console);check('Technik','Keine externen Ressourcen im Offlinebetrieb',all(v.startswith(('file:','blob:','data:')) for v in requests),requests)
    ctx.close();b.close()
(root/'html-results.json').write_text(json.dumps({'tests':results,'parity_cases':len(params),'max_error':err,'layout':layout,'console':console,'errors':errors,'requests':requests},ensure_ascii=False,indent=2));print('FINAL',sum(r['passed'] for r in results),'/',len(results),flush=True)

if not all(r['passed'] for r in results):sys.exit(1)
