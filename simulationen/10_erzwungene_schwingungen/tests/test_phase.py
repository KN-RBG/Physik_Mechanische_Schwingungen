import os,sys,math,pathlib,importlib.util,time
import tkinter as tk
import numpy as np
from PIL import ImageGrab
d=pathlib.Path(__file__).parent.resolve()
source=d/'10_Erzwungene_Schwingungen_Resonanz.py'
if not source.exists():source=d.parent/'erzwungene_schwingungen.py'
spec=importlib.util.spec_from_file_location('sim10',source)
m=importlib.util.module_from_spec(spec);sys.modules['sim10']=m;spec.loader.exec_module(m)
root=tk.Tk(); errors=[]; root.report_callback_exception=lambda t,v,tb:errors.append(str(v))
a=m.App(root);root.geometry('1326x722+10+10')
def flush():root.update_idletasks();root.update();root.update_idletasks()
def shot(name):
    flush();time.sleep(.12);root.update_idletasks()
    im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']);x,y=root.winfo_rootx(),root.winfo_rooty();w,h=root.winfo_width(),root.winfo_height()
    im.crop((x,y,x+w,y+h)).save(d/name)
out=[]
def check(name,good,details=''):
    print(('PASS' if good else 'FAIL')+' '+name+': '+str(details),flush=True);out.append(bool(good))
flush();a.presets[1].invoke();flush()
p=a.p;T=1/p.f0
check('Physikalisch exaktes Preset',p.fe==p.f0,(p.fe,p.f0,a.vars['fe'].get(),T))
# Focuswechsel bewahrt exakten internen Wert trotz gerundetem Bildschirmwert.
a.entries['fe'].focus_force();a.entries['m'].focus_force();flush()
check('Exaktheit bei Fokuswechsel',a.p.fe==a.p.f0 and a.p.fe==p.fe,a.p.fe)
amp,phase=m.transfer(p,p.fe)
check('Transferfunktion bei Resonanz',abs(float(phase)-math.pi/2)<1e-14,(float(phase),float(amp)))
a.win.set('6 s');a.win.event_generate('<<ComboboxSelected>>');flush()
# Actual Tk user control: switch to steady starting condition.
a.steady_check.invoke();flush()
check('Eingeschwungen starten aktiviert',a.stationary.get(),a.readout.get())
# Deterministic simulated time snapshot with actual GUI rendering; numerical phase
# checks compare the real plotted arrays, rather than only theoretical formulas.
a.clock.t=4*T;a.draw_time(True);flush()
t=np.asarray(a.l_s.get_xdata());exc=np.asarray(a.l_ex.get_ydata());osc=np.asarray(a.l_s.get_ydata())
errE=float(np.max(np.abs(exc-p.se*np.cos(p.w0*t))));errS=float(np.max(np.abs(osc-float(amp)*100*np.sin(p.w0*t))))
check('GUI-Kurven stationär: cos vs. sin exakt',errE<1e-11 and errS<1e-11,(errE,errS))
q=np.arange(5)*T/4;ex,s=m.response(p,q,True)
check('Viertelperiode: Erreger zuerst am Maximum, Schwinger T/4 später',np.allclose(ex*100,[p.se,0,-p.se,0,p.se],atol=1e-10) and np.allclose(s*100,[0,float(amp)*100,0,-float(amp)*100,0],atol=1e-10),(q.tolist(),(ex*100).tolist(),(s*100).tolist()))
shot('Simulation10_Phase_Resonanz_Eingeschwungen.png')
# Same GUI state except steady checkbox off; start in rest, t still 4T.
a.steady_check.invoke();flush();a.clock.t=4*T;a.draw_time(True);flush()
t=np.asarray(a.l_s.get_xdata());ex=np.asarray(a.l_ex.get_ydata());s=np.asarray(a.l_s.get_ydata())
deviation=float(np.max(np.abs(s-float(amp)*100*np.sin(p.w0*t))))
exq,sq=m.response(p,q,False)
check('Einschwingen aus Ruhelage ist nicht rein stationär',deviation>1 and abs(float(s[0]))<1e-12,(deviation,(sq*100).tolist()))
shot('Simulation10_Phase_Resonanz_Einschwingvorgang.png')
# Exact undamped resonant limit, no fixed-amplitude stationary state; same carrier phase.
a.damping_check.invoke();flush();a.presets[1].invoke();flush()
p0=a.p;a.clock.t=4*T;a.draw_time(True);flush()
t=np.asarray(a.l_s.get_xdata());s=np.asarray(a.l_s.get_ydata());exp=p0.a/(2*p0.w0)*t*np.sin(p0.w0*t)*100
check('Ungedämpfte Resonanz: t·sin gegenüber cos, stationär gesperrt',np.max(np.abs(s-exp))<1e-11 and not a.stationary.get() and a.steady_check.instate(['disabled']) and np.isinf(m.transfer(p0,p0.f0)[0]) and np.isnan(m.transfer(p0,p0.f0)[1]),(float(np.max(np.abs(s-exp))),a.readout.get()))
shot('Simulation10_Phase_Resonanz_Ungedaempft.png')
check('Keine GUI-Fehler',not errors,errors)
a.close();print(f'FINAL {sum(out)}/{len(out)}',flush=True);sys.exit(0 if all(out) else 1)
