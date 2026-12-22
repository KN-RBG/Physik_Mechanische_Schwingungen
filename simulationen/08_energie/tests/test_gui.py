# GUI-Prüfprogramm (Linux/X11, Tkinter, NumPy, Matplotlib, Pillow).
# Aus dem Ordner tests ausführen; erzeugt lokale Testausgaben.
import os,sys,time,traceback,importlib.util,math
from pathlib import Path
import tkinter as tk
import numpy as np
from PIL import ImageGrab
here=Path(__file__).parent
spec=importlib.util.spec_from_file_location('sim08',here/'../energie.py')
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
root=tk.Tk(); errors=[]
root.report_callback_exception=lambda exc,val,tb:errors.append(str(val))
app=m.App(root);root.update()
count=0
def check(name, cond):
    global count
    assert cond, name
    count+=1;print("PASS",name)
def pump(sec=.08):
    stop=time.monotonic()+sec
    while time.monotonic()<stop:
        root.update();time.sleep(.01)
    root.update()
def screenshot(name):
    pump(.12); im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']);x=root.winfo_rootx();y=root.winfo_rooty();w=root.winfo_width();h=root.winfo_height();im.crop((x,y,x+w,y+h)).save(here/name)
def entry(k,value):
    e=app.entries[k];e.focus_force();e.delete(0,tk.END);e.insert(0,value);root.update();e.event_generate('<Return>');root.update()
check('GUI gestartet, Standardwerte', app.p==m.Params() and app.t==0)
check('Zeitkurve anfangs nur Zeitpunkt 0',np.all(app.lines['ep'].get_xdata()==0))
def descendants(widget):
    for w in widget.winfo_children():
        yield w
        yield from descendants(w)
labels=[w for w in descendants(root) if isinstance(w,m.MathLabel)]
check("Mathematiklabels durch MathText gerendert",len(labels)==6 and all(w._math_image.width()>0 and w._math_image.height()>0 for w in labels))
check("Physikalische Reglergrößen in MathText",set(w._math_text for w in labels)>= {r"Masse $m$ / kg",r"Richtgröße $D$ / N/m",r"Amplitude $\hat{s}$ / cm"})
check("Gemeinsame Schriftfamilie für Einträge und MathText",all(m.UI_FONT in str(w.cget('font')) for w in app.entries.values()) and m._mpl.rcParams["mathtext.rm"]==m.UI_FONT)
check("Mathematische Indizes im Plot und wissenschaftliche Schreibweise",r"E_\mathrm{pot}" in app.readout.get_text() and r"10^{-6}" in m.fmt_math(.000001,3))

app.play.invoke();pump(.20);check('Start und realer Zeitfortschritt',app.running and app.t>0)
check('Zeitkurve nur bis aktuelle Zeit',math.isclose(app.lines['ep'].get_xdata()[-1],app.t));check('Dynamisches MathText-Zeitlabel synchron',app.time_text.get()==r'$t$ = '+m.fmt_math(app.t,3)+' s')
app.play.invoke();t=app.t;pump(.12);check('Pause hält Zeit',not app.running and app.t==t)
app.timescale.set(app.p.T/4);pump();check('Zeitregler und Momentanwerte',abs(app.t-app.p.T/4)<.005 and abs(m.model(app.p,app.t)['ek']-app.p.E)<1e-5)
check('Ortsdiagramm aktiver Punkt synchron',abs(app.posdots['ep'].get_xdata()[0])<.2)
app.checks['ep'].invoke();pump();check('Epot ausblendbar in beiden Diagrammen',not app.lines['ep'].get_visible() and not app.poslines['ep'].get_visible())
app.checks['ep'].invoke();app.checks['ek'].invoke();check('Ekin ausblendbar',not app.lines['ek'].get_visible())
app.checks['ek'].invoke();app.checks['eg'].invoke();check('Eges ausblendbar',not app.lines['eg'].get_visible());app.checks['eg'].invoke()
entry('m','0,4');check('Direkteingabe Masse',app.p.m==.4 and abs(app.vars['m'].get()-.4)<1e-9 and app.t==0)
app.scales['D'].set(20);pump();check('Richtgrößenregler',abs(app.p.D-20)<1e-9 and app.entries['D'].get()=='20')
entry('amp','12,5');check('Amplitude Regler und Eingabe',app.p.amp==12.5 and app.vars['amp'].get()==12.5)
entry('amp','20');check('Ungültige Eingabe verworfen', app.p.amp==12.5 and bool(app.status.cget('text')))
entry('N','3');check('Zeitfenster geändert',app.p.N==3 and abs(app.end-3*app.p.T)<1e-9)
entry('N','2,5');check('Nicht ganze Periodenzahl verworfen',app.p.N==3)
entry('speed','0,5');check('Tempo 0,5',app.p.speed==.5)
app.timescale.set(.1);pump();check('Zeitregler nach Parameterwechsel',abs(app.t-.1)<.01)
entry('speed','2');check('Tempoänderung erhält Phase',abs(app.t-.1)<.01 and app.p.speed==2)
app.begin.invoke();check('Anfang setzt Zeit auf 0',app.t==0)
entry('amp','0');check('Amp 0 läuft ohne NaN',app.p.amp==0 and np.all(app.lines['eg'].get_ydata()==0))
app.resetbut.invoke();pump();check('Reset alle Standardwerte und Sichtbarkeit',app.p==m.Params() and app.t==0 and all(v.get() for v in app.visible.values()))
app.timescale.set(1.4*app.p.T);pump();screenshot('Simulation08_1366x768.png')
root.geometry("1000x645");pump(.25);screenshot('Simulation08_1000x645.png')
check('kleineres Fenster enthält Bedienelemente',all(w.winfo_viewable() for w in app.entries.values()) and app.resetbut.winfo_viewable())
check('keine GUI-Callback-Fehler',not errors)
root.destroy();print('GUI-Prüfgruppen bestanden:',count)
