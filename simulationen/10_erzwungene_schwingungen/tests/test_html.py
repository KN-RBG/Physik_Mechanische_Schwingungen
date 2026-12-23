"""Offline standalone HTML10/Python reference and real-browser interaction tests.
Run from tests/ or adjacent to simulation.html. CHROMIUM_PATH may override Chromium.
Dependencies for testing: Python, NumPy, Matplotlib, Playwright and Chromium.
"""
import importlib.util,sys,pathlib,random,math,json,os,hashlib,time
import numpy as np
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).parent.resolve()
html=root/'simulation.html'
if not html.exists(): html=root.parent/'simulation.html'
source=root.parent/'erzwungene_schwingungen.py'
if not source.exists(): source=root.parent/'kapitel-schwingungen/10/10_Erzwungene_Schwingungen_Resonanz.py'
spec=importlib.util.spec_from_file_location('reference10',source);ref=importlib.util.module_from_spec(spec);sys.modules['reference10']=ref;spec.loader.exec_module(ref)
results=[];errors=[];requests=[];console=[]
def check(name,condition,detail=''):
    r={'name':name,'passed':bool(condition),'detail':str(detail)};results.append(r);print(('OK' if condition else 'FAIL'),name,detail,flush=True)
def near(a,b,tol=1e-9,atol=None):return bool(np.allclose(a,b,rtol=tol,atol=tol if atol is None else atol))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 ctx=b.new_context(viewport={'width':1366,'height':768},offline=True)
 pg=ctx.new_page();pg.on('pageerror',lambda e: errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.on('console',lambda m:console.append([m.type,m.text]) if m.type in ('warning','error') else None)
 pg.goto(html.as_uri());pg.wait_for_timeout(200)
 def state():return pg.evaluate('({p,t,running,stationary,refs,win,lastPositiveK})')
 def val(k,x):pg.locator('#'+k+'-field').fill(str(x));pg.locator('#'+k+'-field').press('Enter')
 def slid(k,x):pg.locator('#'+k+'-range').evaluate('(e,v)=>{e.value=String(v);e.dispatchEvent(new Event("input",{bubbles:true}))}',x)
 def advance(x):pg.evaluate('x=>{stop();t=x;drawTime()}',x)
 def shot(name):pg.wait_for_timeout(120);pg.screenshot(path=str(root/name),full_page=True)
 def curves(svg,k):return pg.locator('#'+svg+' [data-curve="'+k+'"]').count()
 def point(svg,k):return pg.locator('#'+svg+' [data-point="'+k+'"]').count()
 def text(id):return pg.locator('#'+id).inner_text()
 def orient():return pg.evaluate('()=>({scroll:document.documentElement.scrollWidth,w:innerWidth,h:innerHeight,height:document.documentElement.scrollHeight,svgs:[...document.querySelectorAll("svg")].map(s=>{const r=s.getBoundingClientRect();return [r.width,r.height,r.left,r.right]})})')
 default={'p':{'m':.25,'D':12,'k':.4,'se':3,'fe':1.1,'speed':1},'t':0,'running':False,'stationary':False,'refs':True,'win':12,'lastPositiveK':.4}
 check('Offline-Start, vier Grafiken und Wagen',pg.url.startswith('file:') and pg.locator('svg').count()==4 and pg.locator('#motion [data-cart]').count()==1)
 check('Defaultparameter, Anfangszustand und Checkboxen',state()==default and pg.locator('#damping').is_checked() and not pg.locator('#stationary').is_checked())
 check('Keine Zukunftskurven am Anfang',not curves('st','exciter') and not curves('st','oscillator') and point('st','exciter')==1 and point('st','oscillator')==1)
 check('Anfangswerte, Dezimalkomma und echte Indizes','1,103 Hz' in text('info') and '6,509 cm' in text('info') and pg.locator('#info sub').count()>=2 and pg.locator('#live sub').count()==1)
 shot('HTML10_Start_1366x768.png')
 # Numeric parity on boundary grid, critical/near-critical, exact/near resonance,
 # damping-free, tiny damping, no drive and true stationary state.
 cases=[]
 for mass in [.1,.25,.6]:
  for D in [5,12,30]:
   f0=math.sqrt(D/mass)/(2*math.pi);crit=2*math.sqrt(mass*D)
   for se in [0,3,5]:
    for k in [0,1e-9,.4,min(6,crit*(1-1e-9)),min(6,crit),min(6,crit*(1+1e-9)),6]:
     for fe in [.02,f0*(1-1e-10),f0,f0*(1+1e-10),8]:
      for tt in [0,.001,.1,.25/f0,1/f0,3.2,60,120]:
       cases.append([mass,D,k,se,fe,tt,False])
       if k>0 and tt in (0,.25/f0,3.2):cases.append([mass,D,k,se,fe,tt,True])
 rng=random.Random(1010)
 for _ in range(300):
  mass=rng.uniform(.1,.6);D=rng.uniform(5,30);k=rng.uniform(.001,6);se=rng.uniform(0,5);fe=rng.uniform(.02,8);cases.append([mass,D,k,se,fe,rng.uniform(0,120),rng.choice([True,False])])
 # Query browser by manageable batches.
 js=[]
 for i in range(0,len(cases),500):
  js+=pg.evaluate('cs=>cs.map(([m,D,k,se,fe,t,stationary])=>{let q={m,D,k,se,fe},a=response(q,t,stationary),r=transfer(q,fe);return [a.ex,a.s,Number.isFinite(r.amp)?r.amp:null,Number.isFinite(r.phi)?r.phi:null,f0(q),fmax(q),resonant(q),r.amp===Infinity,Number.isNaN(r.phi)]})',cases[i:i+500])
 py=[]
 for mass,D,k,se,fe,tt,st in cases:
  q=ref.Params(mass,D,k,se,fe);ex,s=ref.response(q,tt,st);amp,ph=ref.transfer(q,fe)
  py.append([float(ex),float(s),float(amp) if math.isfinite(float(amp)) else None,float(ph) if math.isfinite(float(ph)) else None,q.f0,q.fmax,ref.is_undamped_resonance(q),math.isinf(float(amp)),math.isnan(float(ph))])
 dif=np.abs(np.asarray([x[:2] for x in js])-np.asarray([x[:2] for x in py]));maxabs=float(np.max(dif));maxscaled=float(np.max(dif/(1+np.abs(np.asarray([x[:2] for x in py])))))
 check(f'Python-Parität: {len(cases)} Fälle / zwei Positionen',near([x[:2] for x in js],[x[:2] for x in py],1e-8,3e-9),f'max. absolute Abweichung {maxabs:.3g} m; skaliert {maxscaled:.3g}')
 check('Python-Parität Eigen- und Maximalfrequenz',near([x[4:6] for x in js],[x[4:6] for x in py],1e-12))
 check('Python-Parität exakte ungedämpfte Resonanzklassifikation',all(a[6]==z[6] for a,z in zip(js,py)))
 amp_pairs=[(a[2],z[2]) for a,z in zip(js,py) if a[2] is not None and z[2] is not None]
 ph_pairs=[(a[3],z[3]) for a,z in zip(js,py) if a[3] is not None and z[3] is not None]
 check('Python-Parität Frequenzamplitude und undefinierte Polwerte',all((a[2] is None)==(z[2] is None) for a,z in zip(js,py)) and near([a for a,b in amp_pairs],[b for a,b in amp_pairs],1e-8,1e-9),f'{len(amp_pairs)} endliche Werte')
 check('Python-Parität Phasenrückstand und Undefiniertheit',all((a[3] is None)==(z[3] is None) for a,z in zip(js,py)) and near([a for a,b in ph_pairs],[b for a,b in ph_pairs],1e-8,2e-6),f'{len(ph_pairs)} definierte Werte')
 check('Python-Parität: Pol ist +∞, nicht NaN; undefinierte Phase ist NaN',all(a[7:9]==z[7:9] for a,z in zip(js,py)))
 amp_rel=max(abs(a-b)/max(abs(b),1e-300) for a,b in amp_pairs)
 phase_abs=max(abs(a-b) for a,b in ph_pairs)
 print(f"Frequenzantwort: maximale relative Amplitudenabweichung {amp_rel:.3g}; maximale absolute Phasenabweichung {phase_abs:.3g} rad",flush=True)
 # Independent analytical checks: at exact eigenfrequency steady lag quarter period,
 # undamped resonance growing envelope; off-resonant difference of cosines.
 q=ref.Params(fe=ref.Params().f0);T=1/q.f0;times=np.arange(5)*T/4
 y=pg.evaluate('([q,tt])=>tt.map(t=>response(q,t,true))',[dict(m=q.m,D=q.D,k=q.k,se=q.se,fe=q.fe),times.tolist()])
 A=q.a/(2*q.delta*q.w0)
 check('Unabhängige stationäre Resonanzreferenz: cos und sin um T/4',near([x['ex'] for x in y],q.se/100*np.cos(q.w0*times),1e-12) and near([x['s'] for x in y],A*np.sin(q.w0*times),1e-12))
 check('Unabhängige Phasenreferenz π/2',near(pg.evaluate('q=>transfer(q,q.fe).phi',dict(m=q.m,D=q.D,k=q.k,se=q.se,fe=q.fe)),math.pi/2,1e-12))
 q0=ref.Params(k=0,fe=q.f0);times=np.array([.123,.9,2,7,30,120]);x=pg.evaluate('([q,tt])=>tt.map(t=>response(q,t,false).s)',[dict(m=q0.m,D=q0.D,k=0,se=q0.se,fe=q0.fe),times.tolist()])
 check('Unabhängige ungedämpfte Resonanzreferenz t·sin',near(x,q0.a/(2*q0.w0)*times*np.sin(q0.w0*times),1e-12))
 qq=ref.Params(k=0,fe=.5);x=pg.evaluate('([q,tt])=>tt.map(t=>response(q,t,false).s)',[dict(m=qq.m,D=qq.D,k=0,se=qq.se,fe=qq.fe),times.tolist()])
 expect=qq.a/(qq.w0**2-qq.Om**2)*(np.cos(qq.Om*times)-np.cos(qq.w0*times))
 check('Unabhängige ungedämpfte Nichtresonanzreferenz (Cosinusdifferenz)',near(x,expect,1e-10))
 # Independent RK4 integration of the original DGL from rest, not the compiled Python formula.
 def rk4(q,T=4,dt=.001):
  x=np.zeros(2);t=0
  def rhs(t,u):return np.array([u[1],q.a*math.cos(q.Om*t)-q.k/q.m*u[1]-q.D/q.m*u[0]])
  for _ in range(round(T/dt)):
   r1=rhs(t,x);r2=rhs(t+dt/2,x+dt*r1/2);r3=rhs(t+dt/2,x+dt*r2/2);r4=rhs(t+dt,x+dt*r3);x+=dt/6*(r1+2*r2+2*r3+r4);t+=dt
  return x[0]
 qs=[ref.Params(k=k,fe=q.f0*r) for k,r in [(0,.25),(0,1),(0,1+1e-10),(.4,1),(2*math.sqrt(.25*12),1),(6,2)]]
 rk=[rk4(z) for z in qs];jx=pg.evaluate('qs=>qs.map(q=>response(q,4,false).s)',[dict(m=z.m,D=z.D,k=z.k,se=z.se,fe=z.fe) for z in qs])
 check('Unabhängiger RK4-Vergleich (6 Dämpfungs-/Resonanzfälle)',near(jx,rk,1e-8,1e-9),max(abs(a-b) for a,b in zip(jx,rk)))
 # Controls incl direct inputs and ranges, preservation of exact values.
 for k,x,expected in [('m','0,41',.41),('D','20,1',20.1),('k','0,8345',.8345),('se','4,35',4.35),('fe','1,53',1.53),('speed','0,53',.53)]:
  val(k,x);check('Direkte Eingabe '+k,near(state()['p'][k],expected) and near(float(pg.locator('#'+k+'-range').input_value()),expected),state()['p'][k])
 for k,x,expected in [('m',.18,.18),('D',25.5,25.5),('k',3.65,3.65),('se',4.7,4.7),('fe',2.52,2.52),('speed',1.8,1.8)]:
  slid(k,x);check('Regler synchronisiert '+k,near(state()['p'][k],expected) and near(float(pg.locator('#'+k+'-field').input_value().replace(',','.')),expected),state()['p'][k])
 old=state()['p']['m'];pg.locator('#m-range').press('ArrowRight');check('Regler-Tastatur Schritt',near(state()['p']['m'],old+.01))
 pg.locator('#m-range').press('Home');check('Regler-Tastatur Home',near(state()['p']['m'],.1))
 for k,x in [('m','0'),('D','NaN'),('k','−1'),('se','5,1'),('fe','Infinity'),('speed','0')]:
  before=state()['p'][k];val(k,x);check('Ungültige Eingabe '+k,state()['p'][k]==before and 'Ungültiger Wert' in text('status'))
 val('k','1e-9');check('Wissenschaftliche Anzeige als Zehnerpotenz','· 10' in pg.locator('#k-field').input_value() and state()['p']['k']==1e-9)
 pg.locator('#k-field').focus();pg.locator('#reset').focus();check('Wissenschaftlicher Eingabewert bleibt beim Fokuswechsel erhalten',state()['p']['k']==1e-9)
 pg.locator('#reset').click();pg.locator('#low').click();check('Vorwahl weit unter Eigenfrequenz',near(state()['p']['fe'],q.f0*.25))
 pg.locator('#resonance').click();check('Vorwahl exakt Eigenfrequenz',pg.evaluate('p.fe===f0(p)'))
 pg.locator('#fe-field').focus();pg.locator('#reset').focus();check('Rundung der Anzeige verändert exakte Vorwahl nicht',pg.evaluate('p.fe===f0(p)'))
 pg.locator('#high').click();check('Vorwahl oberhalb Eigenfrequenz',near(state()['p']['fe'],q.f0*3))
 # Frequency diagram real pointer (chart dimensions); selection must be rounded
 # and update both the control and the theoretical markers.
 pg.locator('#reset').click();pg.locator('#phase').click(position={'x':pg.evaluate('freqCharts.phase.X(.65)'),'y':pg.evaluate('freqCharts.phase.Y(Math.PI/2)')})
 check('Klick im Phasendiagramm setzt Erregerfrequenz',abs(state()['p']['fe']-.65)<.02,state()['p']['fe'])
 pg.locator('#amp').click(position={'x':pg.evaluate('freqCharts.amp.X(1.42)'),'y':pg.evaluate('freqCharts.amp.Y(freqCharts.amp.yhi/2)')})
 check('Klick im Amplitudendiagramm setzt Erregerfrequenz',abs(state()['p']['fe']-1.42)<.02,state()['p']['fe'])
 pg.locator('#reset').click();pg.locator('#resonance').click();pg.locator('#stationary').check()
 advance(4*T);check('Stationärer GUI-Start bei Resonanz mit π/2',state()['stationary'] and '1,571 rad' in text('info') and curves('st','oscillator')==1 and not curves('st','envelope-pos'))
 shot('HTML10_Resonanz_Eingeschwungen_1366x768.png')
 pg.locator('#stationary').uncheck();check('Wechsel aus stationärer Bewegung setzt auf Anfang zurück',not state()['stationary'] and state()['t']==0)
 advance(4*T);check('GUI-Einschwingbewegung aus Ruhelage',curves('st','oscillator')==1 and not curves('st','envelope-pos'))
 shot('HTML10_Resonanz_Einschwingvorgang_1366x768.png')
 # Check damping toggle, previous value preservation and stationarity lock.
 val('k','0,75');pg.locator('#stationary').check();pg.locator('#damping').uncheck()
 check('Dämpfungsschalter stellt k exakt auf null',state()['p']['k']==0 and not state()['stationary'] and pg.locator('#k-field').is_disabled() and pg.locator('#k-range').is_disabled() and pg.locator('#stationary').is_disabled())
 pg.locator('#damping').check();check('Dämpfungsschalter stellt vorherigen Wert und Regler wieder her',near(state()['p']['k'],.75) and near(float(pg.locator('#k-range').input_value()),.75) and not pg.locator('#k-field').is_disabled())
 val('k','0');check('Direkte Eingabe k=0 schaltet ebenfalls aus',state()['p']['k']==0 and not pg.locator('#damping').is_checked())
 pg.locator('#resonance').click();check('Ungedämpfte Frequenzkurve: Pol statt endlicher Spitze',pg.locator('#amp [data-pole]').count()==1 and not point('amp','current') and 'unbeschränkt' in text('info') and 'Resonanzkatastrophe' in text('note'))
 advance(6);check('Ungedämpfte Resonanz: progressiver Verlauf und beide Hüllkurven',curves('st','oscillator')==1 and curves('st','envelope-pos')==1 and curves('st','envelope-neg')==1 and 'Hüllkurve' in text('timeLegend'))
 check('Hüllkurve endet bei aktueller Zeit, nicht Fensterende',pg.evaluate('()=>{let e=document.querySelector("#st [data-curve=envelope-pos]"),x=e.points.getItem(e.points.numberOfItems-1).x,clip=document.querySelector("#st-clip rect");return Math.abs(x-(Number(clip.getAttribute("x"))+Number(clip.getAttribute("width"))*t/win))<.003}'))
 shot('HTML10_Resonanzkatastrophe_1366x768.png')
 pg.locator('#low').click();advance(3)
 check('Ungedämpft neben Resonanz: keine wachsende Hüllkurve, Pol bleibt',not curves('st','envelope-pos') and pg.locator('#amp [data-pole]').count()==1 and 'kein Einschwingen' in text('note'))
 pg.locator('#refs').uncheck();check('Dämpfungsvergleich unabhängig ausgeblendet',not curves('amp','ref-0') and not curves('phase','ref-0') and 'schwach' not in text('freqLegend'))
 pg.locator('#refs').check();check('Dämpfungsvergleich wieder eingeblendet',curves('amp','ref-0')>=1 and 'schwach' in text('freqLegend'))
 pg.locator('#damping').check();val('k','6');check('Starke Dämpfung: größter Wert bei Nullfrequenz','größter Modellwert' in text('note') and pg.evaluate('fmax(p)===0'))
 val('se','0');advance(3);check('Nullanregung: Schwinger und Erreger ruhen, Phase undefiniert',pg.evaluate('response(p,t,false).ex===0&&response(p,t,false).s===0') and 'nicht definiert' in text('note') and not point('phase','current'))
 shot('HTML10_Nullanregung_1366x768.png')
 pg.locator('#reset').click();pg.locator('#play').click();pg.wait_for_timeout(350);before=state()['t']
 check('Reale Browserwiedergabe schreitet fort',before>.15 and state()['running'] and curves('st','oscillator')==1,before)
 pg.locator('#refs').uncheck();pg.wait_for_timeout(120);check('Vergleichsschalter unterbricht Animation nicht',state()['running'] and state()['t']>before)
 pg.locator('#play').click();at=state()['t'];pg.wait_for_timeout(150);check('Pause hält Zeit konstant',not state()['running'] and state()['t']==at)
 pg.locator('#play').click();pg.wait_for_timeout(100);val('speed','2');q1=state();pg.wait_for_timeout(150);q2=state()
 check('Tempoänderung während Bewegung ohne Phasensprung',q1['running'] and q1['t']>=at and q2['t']>q1['t'])
 val('D','24');check('Parameteränderung stoppt und beginnt neu',not state()['running'] and state()['t']==0)
 advance(20);pg.locator('#window').select_option('6');check('Zeitfenster geändert, Zeit bleibt, Kurve rolliert',state()['win']==6 and state()['t']==20 and '20 s' in text('live'))
 check('Rollierendes Fenster zeigt keinen vorausberechneten Verlauf',pg.evaluate('()=>{let e=document.querySelector("#st [data-curve=oscillator]"),clip=document.querySelector("#st-clip rect");return Math.abs(e.points.getItem(e.points.numberOfItems-1).x-(Number(clip.getAttribute("x"))+Number(clip.getAttribute("width"))))<.003}'))
 pg.locator('#rewind').click();check('Anfang behält Parameter und Vergleichseinstellung',state()['t']==0 and state()['p']['D']==24 and not state()['refs'])
 pg.locator('#reset').click();check('Startwerte setzen alle Zustände zurück',state()==default)
 # Responsive pass in the approved design's desktop + compact + larger PC + mobile.
 for W,H in [(1366,768),(1000,690),(1920,1080),(390,844)]:
  pg.set_viewport_size({'width':W,'height':H});pg.wait_for_timeout(180)
  o=orient();check(f'Layout {W}×{H}: keine horizontale Überbreite, vier lesbare SVGs',o['scroll']<=W+1 and all(r[0]>=100 and r[1]>=65 and r[2]>=-1 and r[3]<=W+1 for r in o['svgs']),o)
  if W>880:check(f'PC-Layout {W}×{H}: Hauptsteuerung vollständig erreichbar',pg.locator('#reset').bounding_box()['y']+pg.locator('#reset').bounding_box()['height']<=H and pg.locator('#stationary').bounding_box()['y']+pg.locator('#stationary').bounding_box()['height']<=H)
  pg.locator('#damping').uncheck();pg.locator('#resonance').click();advance(6);shot(f'HTML10_Resonanzkatastrophe_{W}x{H}.png')
  pg.locator('#reset').click()
 check('Keine externen Ressourcen im Offline-Lauf',all(x.startswith('file:') for x in requests),requests)
 check('Keine JavaScript-Fehler',not errors,errors)
 check('Keine Browser-Konsolenwarnungen/-fehler',not console,console)
 b.close()
summary={'passed':sum(x['passed'] for x in results),'total':len(results),'numeric_cases':len(cases),'max_abs_position_m':maxabs,'max_scaled_position':maxscaled,'max_relative_amplitude':amp_rel,'max_abs_phase_rad':phase_abs,'python_sha256':sha(source),'html_sha256':sha(html),'results':results,'errors':errors,'console':console,'requests':requests}
(root/'html-results.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
print(f'FINAL {summary["passed"]} / {summary["total"]}',flush=True)
sys.exit(0 if summary['passed']==summary['total'] else 1)
