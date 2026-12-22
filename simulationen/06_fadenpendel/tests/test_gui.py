# GUI-Prüfprogramm (Linux/X11, Tkinter, NumPy, Matplotlib, Pillow).
# Aus dem Ordner tests ausführen; erzeugt lokale Testausgaben.
import os,math,time,importlib.util,sys
from pathlib import Path
import tkinter as tk
import numpy as np
from PIL import ImageGrab
here=Path(__file__).parent
spec=importlib.util.spec_from_file_location('sim06',here/'../fadenpendel.py');m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
root=tk.Tk(); errors=[]
root.report_callback_exception=lambda t,v,tb:errors.append(str(v))
a=m.App(root)
def flush(n=4):
    for _ in range(n):root.update();time.sleep(.03)
def shot(name):
    flush(); x,y=root.winfo_rootx(),root.winfo_rooty();w,h=root.winfo_width(),root.winfo_height()
    ImageGrab.grab(bbox=(x,y,x+w,y+h)).save(here/name)
def pump(seconds):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        root.update();time.sleep(.005)
checks=[]
def check(name,cond):
    if not cond: raise AssertionError(name)
    checks.append(name);print("OK",name,flush=True)
def enter(k,value):
    a.entries[k].focus_force();a.entries[k].delete(0,'end');a.entries[k].insert(0,value)
    a.entries[k].event_generate('<Return>');flush()
flush()
check("Startfenster", root.winfo_width()>=1300 and root.winfo_height()>=700)
check("Anfangslage exakt",float(a.model.state(0)["s"])==a.params.amplitude)
check("Zeitdiagramm startet bei 0",a.ax_t.lines[2].get_xdata()[-1]==0)
shot("Simulation06_Start_1366x768.png")
enter("length","1,50")
check("Längeneingabe und synchroner Regler",abs(a.params.length-1.5)<1e-8 and abs(a.scales['length'].get()-1.5)<1e-8)
enter("mass","0,40")
check("Masseneingabe",abs(a.params.mass-.4)<1e-8)
a.scales["theta"].set(15);flush()
check("Winkelregler synchron",abs(a.params.theta-15)<1e-8 and a.vars['theta'].get()=="15")
enter("theta","16")
check("Grenzwert abgefangen",a.params.theta==15 and "Ungültige" in a.status.get())
enter("theta","-1")
check("Negative Winkelamplitude abgefangen",a.params.theta==15 and "Ungültige" in a.status.get())
enter("theta","12")
check("Winkeleingabe im erlaubten Bereich",a.params.theta==12 and a.scales["theta"].get()==12)
a.scales["theta"].set(15);flush()
enter("length","abc")
check("Ungültige Zahl abgefangen",a.params.length==1.5)
check("Keine Näherungsauswahl und ein Modell in beiden Diagrammen",not hasattr(a,"check_compare") and not hasattr(a,"compare") and len(a.ax_t.get_legend().texts)==1 and len(a.ax_f.get_legend().texts)==1)
check("Winkelregler auf 15 Grad begrenzt",float(a.scales["theta"].cget("from"))==0. and float(a.scales["theta"].cget("to"))==15.)
a.check_forces.invoke();flush()
check("Kräftezerlegung aus",not a.forces.get() and not any("tang." in x.get_text() for x in a.ax_l.texts))
a.check_forces.invoke();flush()
check("Kräftezerlegung an",a.forces.get() and any("tang." in x.get_text() for x in a.ax_l.texts))
a.check_tension.invoke();flush()
check("Fadenspannung separat",a.tension.get() and any("(Faden)" in x.get_text() for x in a.ax_l.texts))
a.check_theory.invoke();flush()
check("Theorie aus",not a.theory.get() and "ausgeblendet" in a.theory_label.get())
a.check_theory.invoke();flush()
check("Theorie an",a.theory.get() and r"$T_\mathrm{theo}$" in a.theory_label.get() and "exakten Bewegungsgleichung" in a.theory_label.get())
a.cbox.set("20");a.cbox.event_generate("<<ComboboxSelected>>");flush()
def descendants(w):
    yield w
    for ch in w.winfo_children():yield from descendants(ch)
ml=[w for w in descendants(root) if isinstance(w,m.MathLabel)]
check("Mathematiklabels als MathText gerendert",len(ml)>=9 and all(w._math_image.width()>0 and w._math_image.height()>0 for w in ml))
check("Physikalische Indizes und Variablen als echte MathText-Zeichen",any(r"$T_\mathrm{mess}=\Delta t/N=$" in w._math_text for w in ml) and r"$D_0=m\,g/l$" in a.theory_label.get() and r"$\hat s$" in a.now_label.get() and all(not any(0x1D400<=ord(c)<=0x1D7FF for c in str(w._math_text)) for w in ml))
check("Einheitliche Schriftfamilie",a.ttk.Style().lookup(".","font").split()[0] in (m.UI_FONT.split()[0],"{"+m.UI_FONT.split()[0]) and m.UI_FONT in m._mpl.rcParams["font.sans-serif"])
check("Zeitfenster geändert",a.ax_t.get_xlim()==(0,20))
enter("tempo","2")
check("Wiedergabetempo synchron",a.tempo==2. and abs(a.scales["tempo"].get()-2.)<1e-8)
a.btn_watch_start.invoke();a.btn_run.invoke();pump(.7);a.btn_run.invoke();flush()
check("Zeitdiagramm schreitet fort",a.t>.5 and a.ax_t.lines[2].get_xdata()[-1]==a.t)
check("Stoppuhr zählt Simulationszeit",abs(a.watch.elapsed-a.t)<1e-8)
t=a.t;w=a.watch.elapsed;pump(.4)
check("Pause friert Zeit und Stoppuhr ein",a.t==t and a.watch.elapsed==w)
a.btn_watch_stop.invoke();a.btn_run.invoke();pump(.5);a.btn_run.invoke();flush()
check("Unabhängige Stoppuhr stoppt",a.watch.elapsed==w and a.t>t)
a.n_entry.focus_force();a.n_entry.delete(0,'end');a.n_entry.insert(0,"2");a.n_entry.event_generate('<Return>');flush()
check("Gemessene Zeit durch N",a.meas_value.get()==m.fmt(w/2,4,False)+" s")
a.btn_watch_reset.invoke();flush()
check("Stoppuhr Null",a.watch.elapsed==0 and a.meas_value.get()=="—")
# Show long simulation trace from actual animated simulation time; manual test snapshot from model at t=7.6
a.t=7.6;a.draw();flush()
shot("Simulation06_15Grad_1366x768.png")
root.geometry("1000x660+10+10");flush()
check("Kompaktes Fenster",a.canvas_l.get_tk_widget().winfo_height()>120 and a.canvas_r.get_tk_widget().winfo_height()>200)
check("Alle Bedienelemente sichtbar",all(w.winfo_ismapped() and w.winfo_rooty()+w.winfo_height()<=root.winfo_rooty()+root.winfo_height() for w in [a.btn_run,a.btn_reset,a.btn_watch_start,a.btn_watch_stop,a.btn_watch_reset,a.check_theory,a.cbox,a.n_entry]))
# Check actual content bounds as well as native control visibility.
renderer=a.canvas_l.get_renderer()
bounds=a.fig_l.bbox
force_texts=[x for x in a.ax_l.texts if x.get_text().startswith("$F_")]
check("Kraftbeschriftungen passen horizontal",all(x.get_window_extent(renderer).x0>=bounds.x0-1 and x.get_window_extent(renderer).x1<=bounds.x1+1 for x in force_texts))
from tkinter import font as tkfont
plain=tkfont.Font(font=a.ttk.Style().lookup("TButton","font"))
check("Schaltflächenbeschriftungen passen",all(plain.measure(w.cget("text"))<=w.winfo_width()-12 for w in [a.btn_rewind,a.btn_reset,a.btn_watch_start,a.btn_watch_stop,a.btn_watch_reset]))
heading=tkfont.Font(font=a.ttk.Style().lookup("TLabelframe.Label","font"))
check("Abschnittstitel passen",all(heading.measure(w.cget("text"))<=w.winfo_width()-8 for w in descendants(root) if isinstance(w,a.ttk.LabelFrame)))
shot("Simulation06_Kompakt_1000x660.png")
a.btn_rewind.invoke();flush()
check("Zurückspulen",a.t==0 and a.watch.elapsed==0 and not a.running and a.ax_t.lines[2].get_xdata()[-1]==0)
enter("theta","0")
a.btn_watch_start.invoke();flush()
check("Amplitude null ohne Messung",not a.watch.running and "Keine Schwingung" in a.status.get())
check("Theorie bei null als Grenzwert gekennzeichnet","Grenzwert" in a.theory_label.get())
a.btn_reset.invoke();flush()
check("Vollständiger Reset",a.params==m.DEFAULT and a.tempo==1 and a.window.get()=="10" and a.theory.get() and not a.tension.get() and a.watch_n.get()=="5")
check("Keine GUI Callback-Ausnahmen",not errors)
a.close();print(f"RESULT {len(checks)}/{len(checks)}",flush=True)
