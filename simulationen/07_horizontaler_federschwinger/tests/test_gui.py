# GUI-Prüfprogramm (Linux/X11, Tkinter, NumPy, Matplotlib, Pillow).
# Aus dem Ordner tests ausführen; erzeugt lokale Testausgaben.
import os,sys,time,json
from pathlib import Path
import importlib.util
import tkinter as tk
import _tkinter
from types import SimpleNamespace
from PIL import ImageGrab
here=Path(__file__).parent
spec=importlib.util.spec_from_file_location('sim07',here/'../horizontaler_federschwinger.py')
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
checks=[]
def check(name,condition,detail=""):
    checks.append((name,bool(condition),str(detail)))
    print("OK" if condition else "FAIL",name,detail,flush=True)
def flush(root):
    root.update_idletasks();root.update()
def screen(root,name):
    flush(root);x=root.winfo_rootx();y=root.winfo_rooty();w=root.winfo_width();h=root.winfo_height()
    ImageGrab.grab(bbox=(x,y,x+w,y+h)).save(here/name)
    print("SCREEN",name,w,h,flush=True)
root=tk.Tk();a=m.App(root);errors=[]
root.report_callback_exception=lambda *args:errors.append(str(args))
flush(root)
check("Standardzustand und vollständig initialisierte GUI",a.p==m.DEFAULT and a.clock.t==0 and a.plots is not None)
check("Theorie beim Start verborgen",not a.theory_label.winfo_ismapped() and not a.plots.flaw.get_visible())
check("Mathematiklabels als transparente MathText-Grafiken",isinstance(a.mark_label,m.MathLabel) and isinstance(a.readout_label,m.MathLabel) and isinstance(a.theory_label,m.MathLabel) and bool(a.mark_label["image"]) and bool(a.readout_label["image"]))
check("Typografie konsistente Schriftfamilie und aufrechte Einheiten",a.readout.get().startswith(r"$x_{\mathrm{Gl}}$") and " cm" in a.readout.get() and m._mpl.rcParams["mathtext.rm"]==m.UI_FONT)
screen(root,"Simulation07_Start_1366x768.png")
# Test user-facing direct entry with real Return event, not internal parameter call.
def inputval(key,val):
    e=a.entries[key];e.focus_force();e.delete(0,tk.END);e.insert(0,str(val));e.event_generate("<Return>");flush(root)
inputval("D1","24,0")
check("Direkteingabe deutsches Dezimalkomma und Regler",abs(a.p.D1-24)<1e-10 and abs(a.scales["D1"].get()-24)<1e-10)
a.scales["D2"].set(5);flush(root)
check("Regler synchronisiert Zahleneingabe",a.p.D2==5 and a.vars["D2"].get()=="5,00")
check("Asymmetrische Ruhelage entspricht Kräftebilanz",abs(float(m.force(a.p,0)[2]))<1e-10 and a.p.xeq<.5)
inputval("A","15")
check("Ungültig große Amplitude begrenzt",a.p.A==a.p.Amax and float(a.vars["A"].get().replace(",",".").replace("−","-"))==a.p.Amax)
inputval("m","NaN")
check("Nicht-endliche Nutzereingabe abgewiesen",a.p.m==m.DEFAULT.m)
# Show laws / theory toggles.
a.checks[2].invoke();a.checks[3].invoke();flush(root)
check("Kraftgesetz und vollständige gestrichelte Hilfslinien",a.plots.flaw.get_visible() and a.plots.fguides["F1"].get_visible() and a.plots.fguides["Fres"].get_visible())
check("Theorie wird ausschließlich nach Auswahl angezeigt",a.theory_label.winfo_ismapped() and "rad/s" in a.theory_text.get())
inputval("t",f"{a.p.T*.48:.3f}".replace(".",","))
check("Direkte Zeiteingabe steuert progressive Kurve",abs(a.plots.time_line.get_xdata()[-1]-a.clock.t)<1e-10 and a.clock.t>0)
a.mark1.invoke();flush(root)
check("Erste Zeitmarke gesetzt",a.marks[0] is not None and a.plots.marker_lines[0].get_visible())
inputval("t",f"{a.p.T*1.48:.3f}".replace(".",","))
a.mark2.invoke();flush(root)
check("Zweite Zeitmarke und gemessene Zeitdifferenz",a.marks[1] is not None and r"$\Delta t$" in a.mark_text.get() and abs(abs(a.marks[1]-a.marks[0])-a.p.T)<.002)
screen(root,"Simulation07_Asymmetrisch_1366x768.png")
a.checks[0].invoke();flush(root)
check("Einzelkräfte in Zeichnung und Diagramm unabhängig ausblendbar",not a.plots.arrows["F1"].get_visible() and not a.plots.fplots["F1"].get_visible() and a.plots.fplots["Fres"].get_visible())
a.checks[1].invoke();flush(root)
check("Resultierende ausblendbar",not a.plots.fplots["Fres"].get_visible() and not a.plots.flaw.get_visible())
a.checks[0].invoke();a.checks[1].invoke();flush(root)
# Generate actual matplotlib mouse event in Tk canvas.
ax=a.plots.time_ax
xx,yy=ax.transData.transform((.32*a.p.T,0))
widget=a.canvas.get_tk_widget();widget.event_generate("<ButtonPress-1>",x=int(xx),y=int(widget.winfo_height()-yy));widget.event_generate("<ButtonRelease-1>",x=int(xx),y=int(widget.winfo_height()-yy));flush(root)
check("Zeitsprung per echtem Mausereignis verkürzt Zeitkurve",abs(a.clock.t-.32*a.p.T)<.03 and abs(a.plots.time_line.get_xdata()[-1]-a.clock.t)<1e-10,a.clock.t)
a.markclear.invoke();flush(root)
check("Zeitmarken getrennt von Parametern gelöscht",a.marks==[None,None] and not any(l.get_visible() for l in a.plots.marker_lines))
a.phase.set("sin");a.change_phase();flush(root)
check("Sinusstart: Anfangsauslenkung Null und Geschwindigkeit positiv",a.p.phase=="sin" and a.clock.t==0 and abs(float(m.model(a.p,0)["s"]))<1e-12 and float(m.model(a.p,0)["v"])>0)
a.phase.set("cos");a.change_phase();flush(root)
check("Cosinusstart: positive Amplitude, Geschwindigkeit Null",a.p.phase=="cos" and abs(float(m.model(a.p,0)["s"])-a.p.A/100)<1e-12)
a.reset_btn.invoke();flush(root)
check("Vollständiger Startwerte-Reset",a.p==m.DEFAULT and a.clock.t==0 and a.marks==[None,None] and a.individual.get() and a.resultant.get() and not a.law.get() and not a.theory.get())
# Real time in GUI loop (no controlled timestamps); process a single real Tk event.
inputval("m","0,6");inputval("D1","5");inputval("D2","5");inputval("N","6")
for rate in (.25,1,2):
    a.rewind_btn.invoke();inputval("speed",str(rate).replace(".",","))
    a.play_btn.invoke();start=a.clock.last
    while time.monotonic()-start<.38:
        root.tk.dooneevent(_tkinter.ALL_EVENTS | _tkinter.DONT_WAIT);time.sleep(.006)
    if a.clock.running:
        a.play_btn.invoke()
    endtime=a.clock.last;expected=min(a.p.duration,(endtime-start)*rate)
    flush(root)
    check(f"Echte GUI-Wiedergabe Tempo {rate}",not a.clock.running and abs(a.clock.t-expected)<.025 and a.clock.t>0,(a.clock.t,expected))
    old=a.clock.t;time.sleep(.08);flush(root)
    check(f"Pause hält Zeit Tempo {rate}",abs(a.clock.t-old)<1e-12)
a.reset_btn.invoke();inputval("N","2")
check("Zeitfenster folgt Zahl der Perioden",a.p.N==2 and abs(a.plots.time_ax.get_xlim()[1]-2*a.p.T)<1e-10)
inputval("t","100");a.play_btn.invoke()
check("Start am Ende beginnt neue Bewegung",a.clock.running and a.clock.t<a.p.duration*.2)
a.play_btn.invoke();a.rewind_btn.invoke();flush(root)
check("Anfang setzt Zeit und Kurven zurück",a.clock.t==0 and a.plots.time_line.get_xdata()[-1]==0)
root.geometry("1000x660+10+10");flush(root);a.checks[3].invoke();flush(root)
def visible(w):
    x=w.winfo_rootx()-root.winfo_rootx();y=w.winfo_rooty()-root.winfo_rooty()
    return w.winfo_ismapped() and x>=0 and y>=0 and x+w.winfo_width()<=root.winfo_width() and y+w.winfo_height()<=root.winfo_height()
check("Kleines 1000x660-Fenster: Bedienelemente sichtbar",all(visible(w) for w in [*a.entries.values(),a.play_btn,a.reset_btn,a.markclear,*a.checks,a.theory_label,a.readout_label,a.mark_label]))
screen(root,"Simulation07_Kleines_Fenster_1000x660.png")
check("Keine unbehandelten Tk-Callbackfehler",not errors,errors)
a.close()
(here/"gui-results.json").write_text(json.dumps(checks,ensure_ascii=False,indent=2))
print(f"FINAL {sum(x[1] for x in checks)}/{len(checks)}",flush=True)
assert all(x[1] for x in checks)
