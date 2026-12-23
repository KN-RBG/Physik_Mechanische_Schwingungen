#!/usr/bin/env python3
"""Offline- und Paritätstest für 06. python -m pip install playwright numpy matplotlib; 
playwright install chromium (oder CHROMIUM_EXECUTABLE setzen). 
Argumente: --html, --python, --output (optional).
"""
from pathlib import Path
import argparse,importlib.util,sys,math,json,os
import numpy as np
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument("--html",type=Path,default=next((x for x in (here/"simulation.html",here.parent/"simulation.html") if x.exists()),here/"simulation.html"))
ap.add_argument("--python",type=Path,default=next((x for x in (here/"06_Fadenpendel.py",here.parent/"06_Fadenpendel.py",here/"fadenpendel.py",here.parent/"fadenpendel.py") if x.exists()),here.parent/"06_Fadenpendel.py"))
ap.add_argument("--output",type=Path,default=here)
args=ap.parse_args();args.output.mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location("approved06",args.python);py=importlib.util.module_from_spec(spec);sys.modules[spec.name]=py;spec.loader.exec_module(py)
checks=[]
def check(name,condition):
    if not condition:raise AssertionError(name)
    checks.append(name);print("OK",name,flush=True)
def near(a,b,tol=1e-8):return abs(a-b)<=tol
with sync_playwright() as pw:
    launch={"headless":True,"args":["--no-sandbox","--disable-dev-shm-usage","--disable-gpu","--no-zygote"]}
    if os.environ.get("CHROMIUM_EXECUTABLE"):launch["executable_path"]=os.environ["CHROMIUM_EXECUTABLE"]
    browser=pw.chromium.launch(**launch)
    context=browser.new_context(viewport={"width":1366,"height":768},device_scale_factor=1,locale="de-DE",offline=True)
    page=context.new_page();errors=[];remote=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("request",lambda req:remote.append(req.url) if req.url.startswith(("http:","https:")) else None)
    page.goto(args.html.resolve().as_uri(),wait_until="load")
    page.wait_for_function("window.sim06 !== undefined")
    page.wait_for_timeout(150)
    check("Start aus lokaler HTML-Datei bei offline Browser",page.url.startswith("file:") and page.title().startswith("06") and not remote)
    def state():return page.evaluate("sim06.snapshot()")
    def field(name,v):
        page.locator("#"+name+"-field").fill(v);page.locator("#"+name+"-field").press("Enter");page.wait_for_timeout(40)
    def click(name):page.locator("#"+name).click();page.wait_for_timeout(40)
    def shot(name,full=False):page.screenshot(path=str(args.output/name),full_page=full,animations="disabled")
    def fit_view(w,h,scroll=False):
        page.set_viewport_size({"width":w,"height":h});page.wait_for_timeout(160)
        rect=page.evaluate("""()=>({w:document.documentElement.scrollWidth,h:document.documentElement.scrollHeight,vw:innerWidth,vh:innerHeight,
         controls:[...document.querySelectorAll('button,input,select')].map(x=>{let b=x.getBoundingClientRect();return [x.id,b.left,b.right,b.top,b.bottom]}),
         svgs:[...document.querySelectorAll('svg')].map(x=>[x.id,x.clientWidth,x.clientHeight]),footer:document.querySelector('footer').getBoundingClientRect().bottom})""")
        check(f"Layout {w}×{h}: keine horizontale Überbreite, Bedienelemente und SVGs mit positiver Fläche",
              rect["w"]<=w+1 and all(r[1]>=-1 and r[2]<=w+1 and r[4]>r[3] for r in rect["controls"]) and all(r[1]>100 and r[2]>=110 for r in rect["svgs"]))
        if not scroll:check(f"Layout {w}×{h}: alle Bedienelemente ohne Scrollen",all(r[3]>=0 and r[4]<=h+1 for r in rect["controls"]) and rect["footer"]<=h+3)
    s=state()
    check("Startwerte und Anfangsbedingungen",s["p"]=={"length":1,"mass":.25,"theta":10} and s["speed"]==1 and s["t"]==0 and near(s["state"]["phi"],math.radians(10)) and near(s["state"]["phidot"],0))
    check("Einzelmodell und keine Näherungsauswahl",page.get_by_text("Kleinwinkelnäherung").count()==0 and page.locator("#theta-range").get_attribute("max")=="15" and page.locator("#theta-range").get_attribute("min")=="0")
    check("Deutsche Anzeige, Dezimalkomma und echte Subskripte","," in page.locator("#mass-field").input_value() and page.locator("#theoryRead sub").all_text_contents()==["theo","0"] and page.locator("#measRead sub").text_content()=="mess" and page.locator("#theta-field").input_value()=="10")
    check("Anfangsdiagramm nur bis t=0",float(page.locator("#timePlot").get_attribute("data-last-time"))==0 and float(page.locator("#timePlot").get_attribute("data-first-time"))==0)
    fit_view(1366,768);shot("Simulation06_HTML_Start_1366x768.png")
    # Full parity across length, mass, amplitude, periods, and all state outputs.
    cases=[];refs=[];nref=0;keys=["phi","phidot","s","v","a","force","radial_g","tension","Ekin","Epot"]
    for l in (.2,1.,2.):
      for mass in (.1,.25,.6):
        for theta in (0.,1.,3.,5.,8.,10.,15.):
          p=py.Params(l,mass,theta);ts=np.linspace(0,3.17*p.period,301);z=py.Exact(p).state(ts)
          cases.append({"p":{"length":l,"mass":mass,"theta":theta},"ts":ts.tolist()})
          refs.append((p.period,np.column_stack([z[k] for k in keys])));nref+=len(ts)
    results=page.evaluate("""({cases,keys})=>cases.map(c=>{const m=new sim06.Exact(c.p);return [m.T,c.ts.map(t=>{let z=m.state(t);return keys.map(k=>z[k])}),m.closure_error]})""",{"cases":cases,"keys":keys})
    maxerr=np.zeros(len(keys));maxT=0.;maxClosure=0.
    for ref,actual in zip(refs,results):
        maxT=max(maxT,abs(ref[0]-actual[0]));maxerr=np.maximum(maxerr,np.max(np.abs(ref[1]-np.array(actual[1])),axis=0));maxClosure=max(maxClosure,actual[2])
    check("Python-Parität: 63 Parameterkombinationen × 301 Zeitpunkte, 10 Zustandsgrößen",maxT<1e-12 and max(maxerr)<1e-8 and maxClosure<1e-10)
    print("PARITÄT",json.dumps({"cases":len(cases),"points":nref,"period_error_s":maxT,"errors":dict(zip(keys,maxerr.tolist())),"max_closure":maxClosure}),flush=True)
    check("Grenzfälle: 15°, Nullamplitude, Vorzeichen und Energie",page.evaluate("""()=>{let p={length:1,mass:.25,theta:15},a=new sim06.Exact(p),z=a.state(0),q=a.state(a.T/4),zero=new sim06.Exact({...p,theta:0}),E=z.Ekin+z.Epot;return Math.abs(a.T/sim06.period0(p)-1.0043005791734652)<1e-12&&z.force<0&&Math.abs(q.s)<1e-9&&Math.abs(q.Ekin+q.Epot-E)<1e-8&&zero.state(12).s===0&&Math.abs(z.tension-z.radial_g)<1e-10&&a.state(a.T/2).force>0}"""))
    check("Numerische Winkelgrenzen, Formatierung, Parse",page.evaluate("""()=>{for(const t of [-1,15.01,Infinity]){try{sim06.validate({length:1,mass:.25,theta:t});return false}catch{}}return sim06.parse("0,25")===.25&&sim06.fmt(1.25,2)==="1,25"&&sim06.fmt(1.125,2)==="1,12"&&sim06.fmtH(1e-5)==="1 · 10<sup>−5</sup>"}"""))
    check("Zeitbasis bei Tempoänderung, Pause und Stoppuhr",page.evaluate("""()=>{let c=new sim06.Clock(0);c.watchStart(0);c.setRunning(true,1);c.advance(3);c.setSpeed(.5,3);c.advance(5);c.setRunning(false,5);c.advance(9);c.watchStop(9);c.setRunning(true,9);c.advance(11);return c.t===4&&c.watch===3&&!c.watchRunning}"""))
    # Actual UI interactions.
    field("length","1,50");check("Länge: Dezimalkomma und Regler synchron",state()["p"]["length"]==1.5 and near(float(page.locator("#length-range").input_value()),1.5))
    field("mass","0,40");check("Masse synchron",state()["p"]["mass"]==.4)
    page.locator("#theta-range").focus();page.locator("#theta-range").press("End");check("Winkelregler maximal 15°",state()["p"]["theta"]==15 and page.locator("#theta-field").input_value()=="15")
    field("theta","16");check("Winkel > 15° abgewiesen",state()["p"]["theta"]==15 and page.locator("#theta-field").input_value()=="15" and "Ungültige" in page.locator("#status").text_content())
    field("theta","-1");check("Negative Winkelamplitude abgewiesen",state()["p"]["theta"]==15)
    field("theta","12");check("Winkeleingabe im erlaubten Bereich",state()["p"]["theta"]==12 and page.locator("#theta-range").input_value()=="12")
    field("theta","15");field("length","abc");check("Ungültige Zahl abgewiesen",state()["p"]["length"]==1.5 and page.locator("#length-field").input_value()=="1,5")
    click("forces");check("Kräftezerlegung ausgeblendet",not page.locator("#forces").is_checked() and page.locator("#fg").text_content()=="" and page.locator("#fr").text_content()=="")
    click("forces");check("Kräftezerlegung wieder sichtbar",page.locator("#forces").is_checked() and "Gewicht" in page.locator("#fg").text_content())
    click("tension");check("Fadenspannung separat dargestellt",page.locator("#tension").is_checked() and "Faden" in page.locator("#ff").text_content())
    click("theory");check("Theorie ausblendbar","ausgeblendet" in page.locator("#theoryRead").text_content() and page.locator("#theoryRead sub").count()==0)
    click("theory");check("Theorie exakt gekennzeichnet","exakten Bewegungsgleichung" in page.locator("#theoryRead").text_content())
    page.locator("#window").select_option("5");check("Zeitfenster geändert",near(float(page.locator("#timePlot").get_attribute("data-xmax")),5))
    field("tempo","2");check("Wiedergabetempo synchron",state()["speed"]==2 and page.locator("#tempo-field").input_value()=="2")
    click("watchStart");page.wait_for_timeout(150);check("Stoppuhr zählt bei ruhender Bewegung nicht",state()["watchRunning"] and state()["watch"]==0 and state()["t"]==0)
    click("play");page.wait_for_timeout(2800);click("play")
    s=state();check("Zeitdiagramm schreitet fort und scrollt erst nach Zeitfenster",s["t"]>5 and near(float(page.locator("#timePlot").get_attribute("data-last-time")),s["t"]) and near(float(page.locator("#timePlot").get_attribute("data-first-time")),s["t"]-5))
    check("Stoppuhr misst nur physikalische Simulationszeit",near(s["watch"],s["t"]))
    page.wait_for_timeout(350);s2=state();check("Pause friert Zeit und Stoppuhr ein",s2["t"]==s["t"] and s2["watch"]==s["watch"])
    click("watchStop");click("play");page.wait_for_timeout(300);click("play");s3=state();check("Stoppuhr unabhängig gestoppt",s3["t"]>s["t"] and s3["watch"]==s["watch"] and not s3["watchRunning"])
    page.locator("#count").fill("0");check("Ungültige Schwingungszahl erkannt","ungültiges" in page.locator("#measRead").text_content())
    page.locator("#count").fill("2");expected=page.evaluate("(v)=>sim06.fmt(v,4)",s3["watch"]/2)
    check("Gemessene Zeit durch N",expected+" s" in page.locator("#measRead").text_content())
    click("watchReset");check("Stoppuhr Null",state()["watch"]==0 and "—" in page.locator("#measRead").text_content())
    page.locator("#window").select_option("10")
    shot("Simulation06_HTML_15Grad_1366x768.png")
    fit_view(1920,1080);shot("Simulation06_HTML_1920x1080.png")
    fit_view(1000,660);shot("Simulation06_HTML_1000x660.png")
    fit_view(390,844,True);shot("Simulation06_HTML_390x844.png",True)
    fit_view(1366,768)
    field("length","1,2");check("Parameteränderung setzt Versuch und Stoppuhr zurück",state()["t"]==0 and state()["watch"]==0 and not state()["running"])
    click("play");page.wait_for_timeout(180);click("rewind");check("Zurückspulen",state()["t"]==0 and not state()["running"] and float(page.locator("#timePlot").get_attribute("data-last-time"))==0)
    field("theta","0");click("watchStart");check("Nullamplitude ohne Stoppuhr und als Grenzwert gekennzeichnet",not state()["watchRunning"] and "Keine Schwingung" in page.locator("#status").text_content() and "Grenzwert" in page.locator("#theoryRead").text_content())
    click("reset");s=state();check("Vollständiger Reset",s["p"]=={"length":1,"mass":.25,"theta":10} and s["t"]==0 and s["speed"]==1 and page.locator("#forces").is_checked() and page.locator("#theory").is_checked() and not page.locator("#tension").is_checked() and page.locator("#window").input_value()=="10" and page.locator("#count").input_value()=="5")
    check("Keine externen Ressourcen oder JavaScript-Fehler",not remote and not errors)
    print(f"RESULT {len(checks)}/{len(checks)}",flush=True)
    context.close();browser.close()
