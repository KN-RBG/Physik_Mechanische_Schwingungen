# GUI-Prüfprogramm (Linux/X11, Tkinter, NumPy, Matplotlib, Pillow).
# Aus dem Ordner tests ausführen; erzeugt lokale Testausgaben.
import os,sys,time,pathlib,importlib.util,math
from PIL import ImageGrab
import tkinter as tk
import numpy as np
base=pathlib.Path(__file__).parent.resolve()
spec=importlib.util.spec_from_file_location('sim09',base/'../gedaempfte_schwingungen.py')
m=importlib.util.module_from_spec(spec);sys.modules['sim09']=m;spec.loader.exec_module(m)
results=[]
def check(name,condition,detail=''):
    passed=bool(condition);results.append((name,passed,str(detail))); print('OK' if passed else 'FAIL',name,detail,flush=True)
def flush():root.update_idletasks();root.update();root.update_idletasks()
def change(key,value):
    e=app.entries[key];e.focus_force();e.delete(0,'end');e.insert(0,value);e.event_generate('<Return>');flush()
def shot(name):
    flush();time.sleep(.12);root.update_idletasks()
    x,y=root.winfo_rootx(),root.winfo_rooty();w,h=root.winfo_width(),root.winfo_height()
    ImageGrab.grab(xdisplay=os.environ['DISPLAY']).crop((x,y,x+w,y+h)).save(base/name)
    print("SCREEN",name,w,h,flush=True)
def advance(t):
    app.t=t;app.render();flush()
root=tk.Tk(); errors=[]; root.report_callback_exception=lambda t,v,tb:errors.append(str(v))
app=m.App(root);flush();root.geometry('1326x722+10+10');flush()
check("Startwerte und Anfangszeit",app.p==m.DEFAULT and app.t==0)
check("Kurven am Start nur bis t=0",all(np.max(x.get_xdata())==0 for x in app.ax.lines))
for key,value,expected in [('m','0,3',.3),('D','15,5',15.5),('amp','10',10),('F','0,2',.2),('k','0,8',.8)]:
    change(key,value);check(f"{key}: Eingabe und Regler synchron",math.isclose(getattr(app.p,key),expected) and math.isclose(app.scales[key].get(),expected) and app.t==0)
for key,value in [('m','NaN'),('D','0'),('amp','999'),('F','-1'),('k','inf')]:
    prev=app.p;change(key,value);check(f"{key}: ungültige Eingabe verworfen",app.p==prev)
app.scales['amp'].set(9.5);flush();check('Regler aktualisiert Eingabefeld',app.p.amp==9.5 and app.vars['amp'].get()=="9,5")
app.critical.invoke();flush();check('Exakter Grenzfall per Knopf',app.p.regime=="Aperiodischer Grenzfall" and math.isclose(app.p.k,app.p.kcrit))
advance(3);shot('Simulation09_Grenzfall_1366x768.png')
change('k','8');check("Kriechfall auswählbar",app.p.regime=="Kriechfall");advance(3);shot('Simulation09_Kriechfall_1366x768.png')
app.reset_btn.invoke();flush();check("Vollständige Rücksetzung",app.p==m.DEFAULT and app.win==6 and app.tempo==1 and app.show_hulls.get() and app.show_ideal.get() and app.show_forces.get())
app.play.invoke();start=time.monotonic()
while time.monotonic()-start<6 and app.t<.25:root.update();time.sleep(.008)
if app.running:app.play.invoke()
flush();check('Realer Animationsablauf und Pause',app.t>.2 and not app.running,app.t)
old=app.t;time.sleep(.15);flush();check('Zeit steht in Pause',app.t==old)
check("Fortschreitender Auslenkungsgraph",all(np.max(x.get_xdata())<=app.t+1e-10 for x in app.ax.lines))
check("Fortschreitender Energiegraph",all(abs(np.max(x.get_xdata())-app.t)<1e-10 for x in app.en.lines))
app.play.invoke();start=time.monotonic()
while time.monotonic()-start<6 and app.t<=old:root.update();time.sleep(.008)
if app.running:app.play.invoke()
flush();check("Fortsetzen",app.t>old)
app.rewind_btn.invoke();flush();check("Anfang setzt Uhr und Kurven zurück",app.t==0 and all(np.max(x.get_xdata())==0 for x in app.en.lines))
app.tempon.set("0,5");app.committempo();flush();check('Tempo mit Dezimalkomma',app.tempo==.5 and app.speed.get()==.5)
app.window_text.set('3');app.windowchange();flush();check('Zeitfenster synchron',app.win==3 and app.ax.get_xlim()==(0,3))
app.show_ideal.set(False);app.render();flush();check('Referenz ausblendbar',not any(x.get_label()=='Ungedämpft' for x in app.ax.lines))
app.show_hulls.set(False);app.render();flush();check('Hüllen und Punkte ausblendbar',len(app.ax.collections)==0 and len(app.ax.lines)==2)
app.show_forces.set(False);app.render();flush();check('Kraftpfeile ausblendbar',not any(x.__class__.__name__=='FancyArrowPatch' and x.get_visible() for x in app.track.patches))
app.reset_btn.invoke();advance(3.2);shot('Simulation09_Vergleich_1366x768.png')
check("Achsenbeschriftung mit Einheiten",all('/' in a.get_xlabel() and '/' in a.get_ylabel() for a in (app.ax,app.en)))
check("Legenden vorhanden",app.ax.get_legend() is not None and app.en.get_legend() is not None)
check("Alle Eingabefelder sichtbar",all(e.winfo_ismapped() for e in app.entries.values()))
root.geometry('1000x690+10+10');flush();shot('Simulation09_Vergleich_1000x690.png')
check('Kleinere Fenstergröße, alle Steuerelemente innerhalb Fenster',all(w.winfo_ismapped() and w.winfo_rooty()+w.winfo_height()<=root.winfo_rooty()+root.winfo_height() for w in [*app.entries.values(),app.reset_btn,app.play,app.critical,app.live_label]))
check("Mathematische Live- und Modellgrößen als MathText",isinstance(app.info_label,m.MathLabel) and isinstance(app.live_label,m.MathLabel) and r"\mathrm{krit}" in app.info.get() and r"\mathrm{konst}" in app.live.get() and "$t$" in app.live.get())
check("Einheitliche Schriftfamilie in Tk-Controls und Matplotlib",m.UI_FONT==m._mpl.rcParams["mathtext.rm"] and m.UI_FONT in app.ttk.Style(root).lookup(".", "font"),m.UI_FONT)
check("Kleine Ansicht: beide vollständigen Datenblöcke oberhalb der Statuszeile",all(w.winfo_rooty()+w.winfo_height()<root.winfo_rooty()+root.winfo_height()-24 for w in [app.info_label,app.live_label]))
check("Keine unbehandelten Tk-Callbackfehler",not errors,errors)
app.close();print(f"SUMME: {sum(p for _,p,_ in results)}/{len(results)} bestanden",flush=True)
if not all(p for _,p,_ in results):sys.exit(1)
