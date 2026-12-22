"""03 – Zeigerdiagramm und harmonische Schwingung.
Voraussetzungen: Python 3, numpy, matplotlib.
Installation: pip install numpy matplotlib
Start: python zeigerdiagramm.py
"""
import math
import time
import re
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, TextBox, Button, CheckButtons
from matplotlib.patches import Circle, FancyArrowPatch, Arc, ConnectionPatch
from matplotlib.ticker import FuncFormatter, MultipleLocator

BLUE="#1759a7"
RED="#b6383d"
DARK="#203248"
MUTED="#536477"
GRID="#dce4ec"
DEFAULT={"A":.35,"f":.5,"phi0":0.0}

def de(v, digits=3):
    if abs(v)<.5*10**(-digits):
        v=0
    return f"{v:.{digits}f}".rstrip("0").rstrip(".").replace(".", ",")

def dm(v, digits=3):
    return de(v,digits).replace(",", "{,}")

def parse(text):
    raw=text.strip().replace(",",".").replace(" ","").replace("π","pi").lower()
    if "pi" not in raw:
        return float(raw)
    m=re.fullmatch(r"([+-]?)([0-9]*(?:\.[0-9]+)?)\*?pi(?:/([0-9]+(?:\.[0-9]+)?))?",raw)
    if not m or float(m[3] or 1)==0:
        raise ValueError
    return (-1 if m[1]=="-" else 1)*float(m[2] or 1)*np.pi/float(m[3] or 1)

def pi_label(n):
    if n==0:
        return "$0$"
    if n%2==0:
        c="" if n==2 else str(n//2)+r"\,"
        return rf"${c}\pi$"
    c="" if n==1 else str(n)+r"\,"
    return rf"$\frac{{{c}\pi}}{{2}}$"

def model(A,f,phi0,t):
    omega=2*np.pi*f
    phi=omega*t+phi0
    return omega,1/f,phi,A*np.cos(phi),A*np.sin(phi)

class Zeigerdiagramm:
    def __init__(self):
        self.p=DEFAULT.copy()
        self.t=0.0
        self.running=False
        self.syncing=False
        self.last=0.0
        self.show_full=False
        self.show_projection=True
        self.fig=plt.figure(figsize=(15,9),facecolor="#f5f7fa")
        self.fig.canvas.manager.set_window_title("03 – Zeigerdiagramm")
        self.fig.text(.045,.963,"03 – Zeigerdiagramm und harmonische Schwingung",
                      fontsize=19,weight="bold",color=DARK)
        self.fig.text(.045,.913,r"$s(t)=\hat{s}\,\sin\,\left(\omega\,t+\varphi_0\right)$"
                      r"     $\varphi=\omega\,t+\varphi_0$"
                      r"     $\omega=2\,\pi\,f$",
                      fontsize=16,color=DARK)
        # Beide Diagramme nutzen exakt denselben vertikalen Maßstab.
        self.circle_ax=self.fig.add_axes([.055,.365,.30,.50],facecolor="white")
        self.graph_ax=self.fig.add_axes([.395,.365,.57,.50],facecolor="white")
        self.circle_ax.set_aspect("equal",adjustable="box")
        self.fig.text(.055,.878,"Kreisbewegung und Projektion",fontsize=12,weight="bold",color=DARK)
        self.fig.text(.395,.878,"Zeit-Auslenkungs-Diagramm",fontsize=12,weight="bold",color=DARK)
        self.fig.text(.055,.239,"Einstellungen",fontsize=12,weight="bold",color=DARK)
        self.fig.text(.67,.239,"Aktuelle Größen",fontsize=12,weight="bold",color=DARK)
        self.info=self.fig.text(.67,.213,"",fontsize=10.5,color=DARK,va="top",linespacing=1.32)
        self.sliders={};self.fields={}
        specs=[("A",r"$\hat{s}$ / m",.05,.5,.005,.35),("f",r"$f$ / Hz",.2,2,.05,.5),
               ("phi0",r"$\varphi_0$ / rad",-np.pi,np.pi,None,0),
               ("t",r"$t$ / s",0,2/self.p["f"],None,0)]
        for i,(k,label,low,high,step,init) in enumerate(specs):
            y=.192-i*.039
            slider_ax=self.fig.add_axes([.16,y,.34,.023])
            field_ax=self.fig.add_axes([.52,y-.005,.085,.033])
            slider=Slider(slider_ax,label,low,high,valinit=init,valstep=step,color=BLUE)
            slider.valtext.set_visible(False);slider.label.set_fontsize(11)
            field=TextBox(field_ax,"",initial=de(init),color="white",hovercolor="#edf4fc")
            field.text_disp.set_fontsize(10)
            slider.on_changed(lambda v,key=k:self.set_value(key,v,False))
            field.on_submit(lambda text,key=k:self.submit(key,text))
            self.sliders[k]=slider;self.fields[k]=field
        checks_ax=self.fig.add_axes([.055,.009,.29,.041],facecolor="#f5f7fa")
        self.checks=CheckButtons(checks_ax,["Projektion","Vollständige Kurve"],[True,False])
        for frame in checks_ax.spines.values():frame.set_visible(False)
        self.checks.on_clicked(self.toggle)
        self.speed_ax=self.fig.add_axes([.36,.017,.15,.022])
        self.speed=Slider(self.speed_ax,"Tempo",.25,2,valinit=1,valstep=.25,color=MUTED)
        self.speed.valtext.set_visible(False)
        self.speed_display=self.fig.text(.515,.028,"1 ×",va="center",fontsize=9,color=MUTED)
        self.speed.on_changed(lambda v:self.speed_display.set_text(de(v,2)+" ×"))
        self.play=Button(self.fig.add_axes([.67,.022,.09,.04]),"Start",color="#e2e8f0",hovercolor="#c8d7e9")
        self.play.on_clicked(self.toggle_play)
        self.rewind=Button(self.fig.add_axes([.77,.022,.09,.04]),"Anfang",color="#e2e8f0",hovercolor="#c8d7e9")
        self.rewind.on_clicked(self.rewind_time)
        self.reset_button=Button(self.fig.add_axes([.87,.022,.095,.04]),"Reset",color="#e2e8f0",hovercolor="#c8d7e9")
        self.reset_button.on_clicked(self.reset)
        self.timer=self.fig.canvas.new_timer(interval=30)
        self.timer.add_callback(self.tick)
        self.connection=None
        self.draw()

    def current(self,k):
        return self.t if k=="t" else self.p[k]

    def end(self):
        return 2/self.p["f"]

    def sync(self,k):
        # Bei Änderung der Frequenz muss sich der Zeitbereich ebenfalls ändern.
        if k=="t":
            self.sliders[k].valmax=self.end()
            self.sliders[k].ax.set_xlim(0,self.end())
        self.sliders[k].set_val(self.current(k))
        self.fields[k].set_val(de(self.current(k)))

    def submit(self,k,text):
        if self.syncing:return
        try:v=parse(text)
        except (ValueError,OverflowError):v=float("nan")
        self.set_value(k,v,True)

    def set_value(self,k,v,typed):
        if self.syncing:return
        sl=self.sliders[k];old=self.current(k)
        if typed and math.isfinite(v):
            if v<sl.valmin and de(v)==de(sl.valmin):v=sl.valmin
            if v>sl.valmax and de(v)==de(sl.valmax):v=sl.valmax
        if not math.isfinite(v) or not sl.valmin<=v<=sl.valmax:v=old
        self.stop()
        if k=="t":self.t=v
        elif k=="f":
            turns=self.p["f"]*self.t
            self.p[k]=v
            self.t=min(self.end(),turns/v)
        else:self.p[k]=v
        self.syncing=True
        try:
            self.sync(k)
            if k=="f":self.sync("t")
        finally:self.syncing=False
        self.draw()

    def toggle(self,name):
        self.show_projection,self.show_full=self.checks.get_status()
        self.draw()

    def stop(self):
        self.running=False
        self.timer.stop()
        self.play.label.set_text("Start")

    def toggle_play(self,_event):
        if self.running:self.stop()
        else:
            if self.t>=self.end()-1e-9:self.t=0
            self.running=True
            self.last=time.monotonic()
            self.play.label.set_text("Pause")
            self.timer.start()
        self.draw()

    def tick(self):
        if not self.running:return
        now=time.monotonic()
        dt=max(0,now-self.last)*self.speed.val
        self.last=now
        self.t=min(self.end(),self.t+dt)
        self.syncing=True
        try:self.sync("t")
        finally:self.syncing=False
        if self.t>=self.end()-1e-9:self.stop()
        self.draw()

    def rewind_time(self,_event):
        self.set_value("t",0,False)

    def reset(self,_event):
        self.stop();self.p=DEFAULT.copy();self.t=0
        self.syncing=True
        try:
            for k in self.sliders:self.sync(k)
            self.speed.set_val(1)
        finally:self.syncing=False
        for i,state in enumerate((True,False)):
            if self.checks.get_status()[i]!=state:self.checks.set_active(i)
        self.draw()

    def draw(self):
        A,f,phi0=(self.p[k] for k in ("A","f","phi0"))
        omega,T,phi,x,s=model(A,f,phi0,self.t)
        c,g=self.circle_ax,self.graph_ax
        if self.connection is not None:
            self.connection.remove();self.connection=None
        c.clear();g.clear()
        lim=.62
        for ax in (c,g):
            ax.set_ylim(-lim,lim)
            ax.yaxis.set_major_locator(MultipleLocator(.2))
            ax.yaxis.set_major_formatter(FuncFormatter(lambda y,_:de(y,2)))
            ax.grid(True,color=GRID,linewidth=.7)
            ax.axhline(0,color=MUTED,lw=1)
            for spine in ax.spines.values():spine.set_color("#bac8d5")
        c.set_xlim(-lim,lim);c.set_aspect("equal",adjustable="box")
        c.xaxis.set_major_locator(MultipleLocator(.2))
        c.xaxis.set_major_formatter(FuncFormatter(lambda x,_:de(x,2)))
        c.tick_params(labelbottom=False)
        c.axvline(0,color=MUTED,lw=1)
        c.set_ylabel(r"$s$ / m",fontsize=11)
        c.text(.96,.04,r"$x$ / m",transform=c.transAxes,ha="right",color=MUTED,fontsize=11)
        c.add_patch(Circle((0,0),A,fill=False,color=RED,lw=1.8,zorder=3))
        c.add_patch(FancyArrowPatch((0,0),(x,s),arrowstyle="-|>",mutation_scale=17,shrinkA=0,shrinkB=0,color=RED,lw=2.3,zorder=6))
        c.plot([x],[s],"o",color=RED,ms=5,zorder=7)
        c.text(.55*x-.038*np.sin(phi),.55*s+.038*np.cos(phi),r"$\hat{s}$",color=RED,fontsize=11,ha="center",va="center",zorder=8)
        ang=(np.degrees(phi)%360) if phi>=0 else -(abs(np.degrees(phi))%360)
        ar=.47*A
        if abs(ang)>1e-6:
            c.add_patch(Arc((0,0),2*ar,2*ar,theta1=min(0,ang),theta2=max(0,ang),color=DARK,lw=1.2,zorder=4))
            mid=np.radians(ang/2)
            c.text((ar+.043)*np.cos(mid),(ar+.043)*np.sin(mid),r"$\varphi$",fontsize=11,ha="center",va="center",color=DARK)
        # Drehsinn; für jede Frequenz ist omega positiv.
        ra=min(A+.065,.56)
        th=np.radians(np.linspace(73,132,35))
        c.plot(ra*np.cos(th),ra*np.sin(th),color=MUTED,lw=1.5)
        c.annotate("",(ra*np.cos(th[-1]),ra*np.sin(th[-1])),
                   (ra*np.cos(th[-3]),ra*np.sin(th[-3])),
                   arrowprops=dict(arrowstyle="->",color=MUTED,lw=1.5))
        c.text(0,ra+.025,r"$\omega$",ha="center",fontsize=11,color=MUTED)
        g.set_xlim(0,self.end())
        ticks=np.arange(9)*T/4
        g.set_xticks(ticks)
        g.set_xticklabels([de(v,2) for v in ticks])
        g.yaxis.tick_right()
        g.text(.99,.96,r"$s$ / m",transform=g.transAxes,ha="right",fontsize=10,color=MUTED)
        # Drei korrespondierende Skalen: Zeit, durchlaufener Winkel im Bogen- und Gradmaß.
        g.text(-.025,-.033,r"$t$ / s",transform=g.transAxes,ha="right",va="center",fontsize=10,color=MUTED)
        g.text(-.025,-.13,r"$\omega\,t$ / rad",transform=g.transAxes,ha="right",va="center",fontsize=10,color=MUTED)
        g.text(-.025,-.198,r"$\omega\,t$ / °",transform=g.transAxes,ha="right",va="center",fontsize=10,color=MUTED)
        for i in range(9):
            g.text(i/8,-.13,pi_label(i),transform=g.transAxes,ha="center",va="center",fontsize=10,color=MUTED)
            g.text(i/8,-.198,str(90*i),transform=g.transAxes,ha="center",va="center",fontsize=10,color=MUTED)
        for val in (-A,A):g.axhline(val,color=BLUE,lw=.9,ls=":",alpha=.7)
        if self.show_full:
            tt=np.linspace(0,self.end(),1200)
            g.plot(tt,A*np.sin(omega*tt+phi0),color=BLUE,lw=1.5,alpha=.27)
        tt=np.linspace(0,self.t,max(2,int(1200*self.t/self.end())))
        g.plot(tt,A*np.sin(omega*tt+phi0),color=BLUE,lw=2.5,zorder=5)
        g.plot([self.t],[s],"o",color=RED,ms=6,zorder=8)
        g.plot([self.t,self.t],[0,s],ls=":",color=MUTED,lw=1.2)
        if self.show_projection:
            c.plot([x,0],[s,s],ls="--",color=BLUE,lw=1.3,zorder=4)
            c.plot([0,0],[0,s],color=BLUE,lw=2.5,zorder=5)
            c.plot([0],[s],"o",color=BLUE,ms=5,zorder=6)
            self.connection=ConnectionPatch(xyA=(x,s),coordsA=c.transData,
                xyB=(self.t,s),coordsB=g.transData,color=BLUE,ls=":",lw=1.05,alpha=.8,zorder=3,clip_on=False)
            self.fig.add_artist(self.connection)
        self.info.set_text(
            rf"$t={dm(self.t)}\,\mathrm{{s}}$     $s={dm(s)}\,\mathrm{{m}}$"+"\n"+
            rf"$T={dm(T)}\,\mathrm{{s}}$     $\omega={dm(omega)}\,\mathrm{{rad/s}}$"+"\n"+
            rf"$\varphi={dm(phi)}\,\mathrm{{rad}}={dm(np.degrees(phi),1)}^\circ$"+"\n"+
            r"$\omega\,t$ = durchlaufener Winkel; $\varphi$ = Phase."+"\n"+
            "Kreisbogen: Phase modulo 360°.")
        self.fig.canvas.draw_idle()

if __name__=="__main__":
    app=Zeigerdiagramm()
    plt.show()
