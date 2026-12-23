# GUI-Prüfprogramm (Linux/X11, Tkinter, NumPy, Matplotlib, Pillow).
# Aus dem Ordner tests ausführen; erzeugt lokale Testausgaben.
import os,sys,math,time,importlib.util,pathlib,json,traceback
import tkinter as tk
from PIL import ImageGrab
import numpy as np
from matplotlib.backend_bases import MouseEvent
d=pathlib.Path(__file__).parent.resolve()
spec=importlib.util.spec_from_file_location('sim10',d/'../erzwungene_schwingungen.py')
m=importlib.util.module_from_spec(spec);sys.modules['sim10']=m;spec.loader.exec_module(m)
out=[]
def check(name,good,details=''):
    out.append(dict(name=name,passed=bool(good),details=str(details)));print("OK" if good else "FAIL",name,details,flush=True)
def flush(r):r.update_idletasks();r.update();r.update_idletasks()
def shot(r,name):
    flush(r);time.sleep(.12);r.update_idletasks()
    im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']);x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height()
    im.crop((x,y,x+w,y+h)).save(d/name);print("SCREEN",name,w,h,flush=True)
def setentry(a,key,v):
    e=a.entries[key];e.focus_force();e.delete(0,'end');e.insert(0,str(v));e.event_generate('<Return>');flush(a.root)
def loop(r,duration):
    start=time.monotonic()
    while time.monotonic()-start<duration:
        flush(r);time.sleep(.02)
root=tk.Tk();errors=[];root.report_callback_exception=lambda t,v,tb:errors.append(str(v))
a=m.App(root);root.geometry('1326x722+10+10');flush(root)
check("Tkinter-Start mit Startwerten und Ruhemodus",a.p==m.Params() and not a.clock.running and not a.stationary.get() and a.damping_on.get())
check("Zeitdiagramm beginnt ohne vorausgezeichnete Bewegung",len(a.l_s.get_xdata())==1 and max(a.l_s.get_xdata())==0)
setentry(a,'m','0,3');check("Masse per Dezimalkomma",abs(a.p.m-.3)<1e-10 and a.vars['m'].get()=='0,3')
for key,v in [('D','18'),('k','0,8'),('se','4'),('fe','1,5')]:
    setentry(a,key,v);check("Direkteingabe "+key,abs(getattr(a.p,key)-float(v.replace(',','.')))<1e-10)
p0=a.p;setentry(a,'fe','NaN');check("Nicht endliche Eingabe zurückgewiesen",a.p==p0 and a.vars['fe'].get()=='1,5')
p0=a.p;setentry(a,'m','-0,1');check("Negative Masse zurückgewiesen",a.p==p0)
# Actual Scale event via clicked value simulated by Tk set plus callback (widget itself).
a.scales['D'].set(25.);flush(root)
check("Federrichtgröße per Regler synchron",abs(a.p.D-25)<1e-6 and a.vars['D'].get()=="25",a.vars['D'].get())
a.presets[0].invoke();flush(root);check("Preset unter Eigenfrequenz",abs(a.p.fe-a.p.f0*.25)<1e-12)
a.presets[1].invoke();flush(root);check("Preset exakt Eigenfrequenz",abs(a.p.fe-a.p.f0)<1e-12)
a.presets[2].invoke();flush(root);check("Preset oberhalb Eigenfrequenz",a.p.fe>a.p.f0)
a.comparison.invoke();flush(root);check("Vergleichskurven ausgeblendet",not a.refs.get() and not any(l.get_linestyle()=='--' and 'aktuell'!=l.get_label() and not l.get_label().startswith('$') for l in a.ax_amp.lines))
a.comparison.invoke();flush(root);check("Vergleichskurven eingeblendet",a.refs.get() and any('schwach' in l.get_label() for l in a.ax_amp.lines))
a.reset_button.invoke();flush(root);check("Startwerte vollständig zurück",a.p==m.Params() and a.window.get()=="12 s" and a.clock.speed==1 and a.refs.get())
x,y=a.ax_phase.transData.transform((.65,math.pi/2));event=MouseEvent('button_press_event',a.g,x,y,button=1);event._process();flush(root);check("Klick auf Frequenzdiagramm setzt Erregerfrequenz",abs(a.p.fe-.65)<.02,a.p.fe)
a.win.set('24 s');a.win.event_generate('<<ComboboxSelected>>');flush(root);check("Zeitfenster geändert",a.ax_time.get_xlim()[1]==24)
a.reset_button.invoke();flush(root)
a.play.invoke();loop(root,.55);a.play.invoke();flush(root)
t=a.clock.t;check("Start/Pause lässt echte Simulationszeit fortschreiten",t>.2 and not a.clock.running,t)
check("Progressiver Kurvenaufbau nur bis t",max(a.l_s.get_xdata())==t and len(a.l_s.get_xdata())>1)
loop(root,.2);check("Pause hält die Zeit fest",a.clock.t==t)
a.begin.invoke();flush(root);check("Anfang setzt Zeit und Kurve zurück",a.clock.t==0 and len(a.l_s.get_xdata())==1)
a.steady_check.invoke();flush(root);expect=float(m.response(a.p,0,True)[1])*100;check("Direkt eingeschwungener Start",a.stationary.get() and abs(float(a.l_s.get_ydata()[0])-expect)<1e-8)
a.play.invoke();loop(root,1.);a.play.invoke();flush(root);shot(root,"Simulation10_Eingeschwungen_1366x768.png")
setentry(a,'k','0,75');
if not a.stationary.get():a.steady_check.invoke()
flush(root);check('Eingeschwungener Modus vor Abwahl tatsächlich aktiv',a.stationary.get())
# Damping switch must preserve the previous positive value, but disallow
# stationarity and disable its own entry while switched off.
a.damping_check.invoke();flush(root)
check("Dämpfung über Checkbox vollständig ausgeschaltet",a.p.k==0 and not a.damping_on.get() and a.vars['k'].get()=='0' and a.entries['k'].instate(['disabled']) and a.scales['k'].instate(['disabled']))
check("Eingeschwungener Start bei abgeschalteter Dämpfung gesperrt",not a.stationary.get() and a.steady_check.instate(['disabled']))
a.damping_check.invoke();flush(root)
check("Dämpfungsschalter stellt letzten positiven Wert wieder her",abs(a.p.k-.75)<1e-12 and a.vars['k'].get()=='0,75' and a.damping_on.get() and a.entries['k'].instate(['!disabled']) and a.scales['k'].instate(['!disabled']) and abs(a.scales['k'].get()-.75)<1e-12,(a.p.k,a.scales['k'].get(),a.vars['k'].get()))
# The previous direct numerical k=0 entry continues to work.
setentry(a,'k','0');flush(root);check("Direkteingabe k=0 schaltet ebenfalls Dämpfung aus",a.p.k==0 and not a.damping_on.get())
a.presets[1].invoke();flush(root)
check("Ungedämpft bei Resonanz: keine endliche stationäre Spitze",a.steady_check.instate(['disabled']) and not a.stationary.get() and 'unbeschränkt' in a.readout.get())
check("Frequenzdiagramm markiert Pol statt endlichen Maximalpunkt",any('infty' in text.get_text() for text in a.ax_amp.texts) and not any(l.get_marker()=='o' for l in a.ax_amp.lines))
check("Zeitdiagramm kennzeichnet Resonanzkatastrophe",a._env_visible and 'Resonanzkatastrophe' in a.ax_time.get_title(loc='left'))
old=a.p.fe;a.entries['fe'].focus_force();a.entries['m'].focus_force();flush(root);check("Exakter Resonanzwert bleibt auch beim Fokuswechsel",a.p.fe==old)
a.speedscale.set(2.);flush(root)
a.play.invoke();loop(root,2.4);a.play.invoke();flush(root)
check("Ungedämpfte Resonanz: finite zeitliche Kurve",np.isfinite(a.l_s.get_ydata()).all() and len(a.l_s.get_ydata())>1)
ts=np.asarray(a.l_s.get_xdata())
env=np.asarray(a.l_env_pos.get_ydata())
check("Resonanzkatastrophe: Hüllkurve wächst linear und wird nicht abgeschnitten",len(env)>1 and env[-1]>env[0]+1. and np.allclose(env,a.p.a/(2*a.p.w0)*ts*100) and np.allclose(a.l_env_neg.get_ydata(),-env) and a.ax_time.get_ylim()[1]>=env[-1])
shot(root,"Simulation10_Ungedaempfte_Resonanz_1366x768.png")
# Verify no false growth envelope off-resonance; frequency pole remains.
a.presets[0].invoke();flush(root)
check("Ungedämpfte Bewegung außerhalb Resonanz: keine lineare Hüllkurve",not a._env_visible and len(a.l_env_pos.get_xdata())==0 and any('infty' in text.get_text() for text in a.ax_amp.texts))
a.damping_check.invoke();flush(root)
setentry(a,'k','6');check("Starke Dämpfung: größter Wert bei Frequenz null",a.p.fmax==0 and '$f=0$' in a.note.get())
setentry(a,'se','0');check("Erregeramplitude null: keine Anregung",np.all(a.l_s.get_ydata()==0) and "nicht definiert" in a.note.get())
a.reset_button.invoke();flush(root);shot(root,"Simulation10_Start_1366x768.png")
# Test playback speed physically with root event loop.
a.speedentry.focus_force();a.speedentry.delete(0,'end');a.speedentry.insert(0,'0,5');a.speedentry.event_generate('<Return>');flush(root)
wall=time.monotonic();a.play.invoke();loop(root,.55);a.play.invoke();expected=(time.monotonic()-wall)*.5;flush(root);check("Wiedergabetempo 0,5 eingetragen und angewandt",a.clock.speed==.5 and abs(a.clock.t-expected)<max(.1,expected*.12), (a.clock.t,expected))
a.reset_button.invoke();root.geometry('1000x690+10+10');flush(root)
widgets=[a.c,a.play,a.begin,a.reset_button,a.damping_check,a.steady_check,a.win,a.comparison,a.g.get_tk_widget(),*a.entries.values(),*a.presets]
ok=all(w.winfo_ismapped() and w.winfo_rootx()-root.winfo_rootx()+w.winfo_width()<=root.winfo_width() and w.winfo_rooty()-root.winfo_rooty()+w.winfo_height()<=root.winfo_height() for w in widgets)
check("Alle Hauptbedienelemente in 1000×690 sichtbar",ok)
shot(root,"Simulation10_Kompakt_1000x690.png")
# Compact capture of the actual undamped resonance.
a.damping_check.invoke();a.presets[1].invoke();flush(root)
a.clock.t=6.;a.draw_time(True);flush(root)
shot(root,"Simulation10_Resonanzkatastrophe_1000x690.png")
a.reset_button.invoke();flush(root);check("Startwerte setzen Dämpfung und letzten positiven Wert zurück",a.p==m.Params() and a.damping_on.get() and a.last_positive_k==m.Params().k)
check("Keine Tkinter-Callback-Ausnahmen",not errors,errors)
a.close();print(f"FINAL {sum(x['passed'] for x in out)} / {len(out)}",flush=True);(d/"gui-results.json").write_text(json.dumps(out,ensure_ascii=False,indent=2));sys.exit(0 if all(x['passed'] for x in out) else 1)
