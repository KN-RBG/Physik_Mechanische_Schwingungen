"""04 – Bewegungsgleichungen harmonischer Schwingungen.
Python 3, numpy, matplotlib: pip install numpy matplotlib
Start: python bewegungsgleichungen.py
"""
import math
import re
import time
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, TextBox, Button, CheckButtons
from matplotlib.patches import Rectangle, FancyArrowPatch
from matplotlib.ticker import FuncFormatter, MultipleLocator

BLUE="#1759a7"
GREEN="#16805d"
RED="#b6383d"
DARK="#203248"
MUTED="#536477"
GRID="#dce4ec"
DEFAULT={"A":.2,"f":.5,"phi0":0.0,"t":0.0}
COLORS=[BLUE,GREEN,RED]
NAMES=["s","v","a"]
UNITS=["m","m/s",r"m/s^2"]

def de(v,d=3):
    if abs(v)<.5*10**(-d):v=0
    return f"{v:.{d}f}".rstrip("0").rstrip(".").replace(".",",")

def dm(v,d=3):
    return de(v,d).replace(",","{,}")

def parse(text):
    raw=text.strip().replace(",",".").replace(" ","").replace("π","pi").lower()
    if "pi" not in raw:return float(raw)
    m=re.fullmatch(r"([+-]?)([0-9]*(?:\.[0-9]+)?)\*?pi(?:/([0-9]+(?:\.[0-9]+)?))?",raw)
    if not m or float(m[3] or 1)==0:raise ValueError
    return (-1 if m[1]=="-" else 1)*float(m[2] or 1)*np.pi/float(m[3] or 1)

def model(A,f,phi0,t):
    w=2*np.pi*f
    phi=w*t+phi0
    return A*np.sin(phi), A*w*np.cos(phi), -A*w*w*np.sin(phi)

class Simulation:
    def __init__(self):
        self.p=DEFAULT.copy()
        self.running=False;self.syncing=False;self.last=0.0
        self.show_tangent=True;self.show_phase=False;self.show_arrows=True
        self.fig=plt.figure(figsize=(15,9),facecolor="#f5f7fa")
        self.fig.canvas.manager.set_window_title("04 – Bewegungsgleichungen harmonischer Schwingungen")
        self.fig.text(.045,.963,"04 – Bewegungsgleichungen harmonischer Schwingungen",fontsize=19,weight="bold",color=DARK)
        self.fig.text(.045,.906,r"$s(t)=\hat{s}\,\sin\,(\omega\,t+\varphi_0)$"
            r"     $v(t)=\hat{s}\,\omega\,\cos\,(\omega\,t+\varphi_0)$"
            r"     $a(t)=-\hat{s}\,\omega^2\,\sin\,(\omega\,t+\varphi_0)$",
            color=DARK,fontsize=15)
        self.fig.text(.035,.858,"Schwingungsbewegung",fontsize=12,weight="bold",color=DARK)
        self.fig.text(.47,.858,"Zeitdiagramme",fontsize=12,weight="bold",color=DARK)
        self.move_ax=self.fig.add_axes([.035,.59,.395,.235],facecolor="white")
        self.axes=[self.fig.add_axes([.49,.62-i*.248,.47,.205],facecolor="white") for i in range(3)]
        self.fig.text(.035,.545,"Einstellungen",fontsize=12,weight="bold",color=DARK)
        self.sliders={};self.fields={}
        specs=[("A",r"$\hat{s}$ / m",.05,.5,.005,.2),("f",r"$f$ / Hz",.2,2,.05,.5),
                ("phi0",r"$\varphi_0$ / rad",-np.pi,np.pi,None,0),
                ("t",r"$t$ / s",0,self.end(),None,0)]
        for i,(k,label,low,high,step,init) in enumerate(specs):
            y=.505-i*.043
            slider_ax=self.fig.add_axes([.115,y,.215,.024])
            field_ax=self.fig.add_axes([.35,y-.005,.077,.034])
            sl=Slider(slider_ax,label,low,high,valinit=init,valstep=step,color=BLUE)
            sl.valtext.set_visible(False);sl.label.set_fontsize(11)
            tb=TextBox(field_ax,"",initial=de(init),color="white",hovercolor="#edf4fc")
            tb.text_disp.set_fontsize(10)
            sl.on_changed(lambda v,key=k:self.change(key,v,False))
            tb.on_submit(lambda value,key=k:self.submit(key,value))
            self.sliders[k]=sl;self.fields[k]=tb
        self.fig.text(.035,.348,"Startform",fontsize=10,color=MUTED,va="center")
        self.presets=[]
        for i,(label,phase) in enumerate([(r"$\sin$",0.0),(r"$-\sin$",np.pi),
                                         (r"$\cos$",np.pi/2),(r"$-\cos$",-np.pi/2)]):
            button=Button(self.fig.add_axes([.115+i*.079,.334,.074,.029]),label,
                          color="#e2e8f0",hovercolor="#c8d7e9")
            button.label.set_fontsize(11)
            button.on_clicked(lambda _event,ph=phase:self.change("phi0",ph,False))
            self.presets.append((phase,button))
        ca=self.fig.add_axes([.035,.235,.395,.092],facecolor="#f5f7fa")
        self.checks=CheckButtons(ca,["Tangenten mit Steigungsdreiecken","Phasenvergleich","Vektoren am Schwinger"],[True,False,True])
        self.checks.on_clicked(self.toggle)
        for sp in ca.spines.values():sp.set_visible(False)
        sa=self.fig.add_axes([.115,.211,.215,.022])
        self.speed=Slider(sa,"Tempo",.25,2,valinit=1,valstep=.25,color=MUTED)
        self.speed.valtext.set_visible(False)
        self.speed_text=self.fig.text(.35,.222,"1 ×",va="center",fontsize=10,color=MUTED)
        self.speed.on_changed(lambda v:self.speed_text.set_text(de(v,2)+" ×"))
        self.play=Button(self.fig.add_axes([.035,.151,.117,.045]),"Start",color="#e2e8f0",hovercolor="#c8d7e9")
        self.play.on_clicked(self.toggle_play)
        self.rewind=Button(self.fig.add_axes([.165,.151,.117,.045]),"Anfang",color="#e2e8f0",hovercolor="#c8d7e9")
        self.rewind.on_clicked(self.rewind_time)
        self.reset_button=Button(self.fig.add_axes([.295,.151,.135,.045]),"Zurücksetzen",color="#e2e8f0",hovercolor="#c8d7e9")
        self.reset_button.on_clicked(self.reset)
        self.fig.text(.035,.124,"Momentanwerte",fontsize=11,weight="bold",color=DARK)
        self.info=self.fig.text(.035,.104,"",fontsize=10.4,color=DARK,va="top",linespacing=1.38)
        self.footer=self.fig.text(.49,.029,"",fontsize=10.5,color=MUTED,va="bottom")
        self.timer=self.fig.canvas.new_timer(interval=30);self.timer.add_callback(self.tick)
        self.fig.canvas.mpl_connect("button_press_event",self.pick_time)
        self.draw()

    def end(self):return 2/self.p["f"]
    def sync(self,k):
        sl=self.sliders[k]
        if k=="t":sl.valmax=self.end();sl.ax.set_xlim(0,self.end())
        sl.set_val(self.p[k]);self.fields[k].set_val(de(self.p[k]))

    def stop(self):
        self.running=False;self.timer.stop();self.play.label.set_text("Start")
    def submit(self,k,text):
        if self.syncing:return
        try:v=parse(text)
        except (ValueError,OverflowError):v=float("nan")
        self.change(k,v,True)
    def change(self,k,v,typed):
        if self.syncing:return
        self.stop()
        sl=self.sliders[k]
        if typed and math.isfinite(v):
            if v<sl.valmin and de(v)==de(sl.valmin):v=sl.valmin
            if v>sl.valmax and de(v)==de(sl.valmax):v=sl.valmax
        if not math.isfinite(v) or not sl.valmin<=v<=sl.valmax:v=self.p[k]
        if k=="f":
            turns=self.p["f"]*self.p["t"];self.p[k]=v;self.p["t"]=min(self.end(),turns/v)
        else:self.p[k]=v
        self.syncing=True
        try:
            self.sync(k)
            if k=="f":self.sync("t")
        finally:self.syncing=False
        self.draw()
    def rewind_time(self,_event):self.change("t",0,False)
    def toggle_play(self,_event):
        if self.running:self.stop()
        else:
            if self.p["t"]>=self.end()-1e-9:
                self.p["t"]=0
                self.syncing=True
                try:self.sync("t")
                finally:self.syncing=False
            self.running=True;self.last=time.monotonic();self.play.label.set_text("Pause");self.timer.start()
        self.draw()
    def tick(self):
        if not self.running:return
        now=time.monotonic();self.p["t"]=min(self.end(),self.p["t"]+max(0,now-self.last)*self.speed.val);self.last=now
        self.syncing=True
        try:self.sync("t")
        finally:self.syncing=False
        if self.p["t"]>=self.end()-1e-9:self.stop()
        self.draw()
    def toggle(self,_name):
        self.show_tangent,self.show_phase,self.show_arrows=self.checks.get_status()
        self.draw()
    def reset(self,_event):
        self.stop();self.p=DEFAULT.copy()
        self.syncing=True
        try:
            for k in self.sliders:self.sync(k)
            self.speed.set_val(1)
        finally:self.syncing=False
        for i,v in enumerate((True,False,True)):
            if self.checks.get_status()[i]!=v:self.checks.set_active(i)
        self.draw()
    def pick_time(self,event):
        if event.inaxes in self.axes and event.button==1 and event.xdata is not None:
            self.change("t",min(max(event.xdata,0),self.end()),False)

    def motion(self,s,v,a,maxima):
        ax=self.move_ax;ax.clear();ax.set_xlim(-.77,.77);ax.set_ylim(-.12,1.02);ax.axis("off")
        # Abstrakter horizontaler Schwinger; die Vektoren werden getrennt skaliert.
        ax.plot([-.68,.68],[.73,.73],color=MUTED,lw=2)
        ax.plot([0,0],[.52,.94],ls="--",color=MUTED,lw=1)
        ax.text(0,.96,"Ruhelage",ha="center",va="center",fontsize=9,color=MUTED)
        ax.add_patch(Rectangle((s-.058,.673),.116,.114,facecolor="#87a9c5",edgecolor=DARK,lw=1.2,zorder=6))
        ax.plot([s,s],[.62,.82],color=DARK,lw=.6)
        for pos in (-.5,0,.5):
            ax.plot([pos,pos],[.70,.765],color=MUTED,lw=1)
            ax.text(pos,.61,de(pos,1),ha="center",va="top",fontsize=9,color=MUTED)
        ax.text(.69,.61,r"$s$ / m",ha="right",va="top",fontsize=10,color=MUTED)
        if self.show_arrows:
            for i,(val,mx,col,name) in enumerate(zip((s,v,a),maxima,COLORS,NAMES)):
                y=.39-i*.19;start=0 if i==0 else s;end=s if i==0 else s+.22*val/mx
                ax.plot([s,s],[y,.672],ls=":",color=MUTED,lw=.7)
                if abs(val)>1e-10:
                    ax.add_patch(FancyArrowPatch((start,y),(end,y),arrowstyle="-|>",mutation_scale=12,
                                                 shrinkA=0,shrinkB=0,color=col,lw=2))
                else:ax.plot([start],[y],"o",color=col,ms=4)
                ax.text(-.72,y,rf"${name}$",color=col,fontsize=12,va="center",weight="bold")
            ax.text(.0,-.078,"Auslenkung maßstäblich; Geschwindigkeit und Beschleunigung separat skaliert.",fontsize=8.2,ha="center",color=MUTED)

    def draw(self):
        A,f,phi0,t=(self.p[k] for k in ("A","f","phi0","t"))
        for phase,button in self.presets:
            active=abs((phi0-phase+np.pi)%(2*np.pi)-np.pi)<.0005
            button.color="#c1d9f3" if active else "#e2e8f0"
            button.hovercolor="#a8c9ec" if active else "#c8d7e9"
            button.ax.set_facecolor(button.color)
        w=2*np.pi*f;T=1/f;duration=self.end()
        s,v,a=model(A,f,phi0,t)
        maxima=(A,A*w,A*w*w)
        self.motion(s,v,a,maxima)
        ts=np.linspace(0,t,max(2,int(1200*t/duration)+1));ys=model(A,f,phi0,ts)
        tick_times=np.arange(9)*T/4
        phi_peaks=[np.pi/2,0,3*np.pi/2]
        pmax=[((z-phi0)%(2*np.pi))/w for z in phi_peaks]
        for i,(ax,y,now,mx,col,name,unit) in enumerate(zip(self.axes,ys,(s,v,a),maxima,COLORS,NAMES,UNITS)):
            ax.clear()
            ax.set_xlim(0,duration);ax.set_ylim(-1.48*mx,1.48*mx)
            ax.set_xticks(tick_times)
            ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_:de(x,2)))
            ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_:de(x,3)))
            ax.grid(True,color=GRID,lw=.7);ax.axhline(0,color=MUTED,lw=.8)
            ax.axvline(t,color=MUTED,lw=1,ls="--")
            ax.plot(ts,y,color=col,lw=2.2)
            ax.plot([t],[now],"o",color=col,ms=6,zorder=8)
            ax.set_ylabel(rf"${name}$ / $\mathrm{{{unit}}}$",fontsize=11,color=col)
            if i<2:ax.tick_params(labelbottom=False)
            else:ax.set_xlabel(r"$t$ / s",fontsize=11,labelpad=2)
            ax.tick_params(labelsize=9)
            for spine in ax.spines.values():spine.set_color("#bac8d5")
            if self.show_phase:
                for j,tp in enumerate(pmax):
                    for k in (0,1):
                        pos=tp+k*T
                        if pos<=t+1e-10:
                            ax.axvline(pos,color=COLORS[j],alpha=.3,ls=":",lw=1)
                if pmax[i]<=t+1e-10:
                    ax.plot([pmax[i]],[mx],marker="o",mfc="white",mec=col,ms=6)
                    ax.text(pmax[i],1.29*mx,(r"$\hat{s}$" if i==0 else rf"${name}_{{\max}}$"),ha="left" if pmax[i]<.04*T else "center",va="center",fontsize=9,color=col)
            if self.show_tangent and i<2:
                slope=(v,a)[i]
                # Rechtwinkliges Dreieck liegt an der Tangente; Schrittweite begrenzt
                # den vertikalen Ausschlag und bleibt auch an Diagrammrändern sichtbar.
                dt=min(.08*T,.27*mx/max(abs(slope),1e-14))
                if t+dt>duration:dt=-dt
                t2=t+dt;y2=now+slope*dt
                half=min(.16*T,.42*mx/max(abs(slope),1e-14))
                left=max(0,t-half);right=min(duration,t+half)
                ax.plot([left,right],[now+slope*(left-t),now+slope*(right-t)],
                        color=col,lw=1.3,ls="--",alpha=.92,zorder=7)
                ax.plot([t,t2,t2],[now,now,y2],color=col,lw=1.25,zorder=7)
                off=-7 if y2>=now else 6
                ax.annotate(r"$\Delta t$",((t+t2)/2,now),xytext=(0,off),
                            textcoords="offset points",va="top" if off<0 else "bottom",ha="center",fontsize=8,color=col,
                            bbox=dict(fc="white",ec="none",alpha=.85,pad=.5))
                if abs(slope*dt)>.035*mx:
                    ax.annotate(r"$\Delta s_{\mathrm{tan}}$" if i==0 else r"$\Delta v_{\mathrm{tan}}$",
                                (t2,(now+y2)/2),xytext=(5 if dt>0 else -5,0),
                                textcoords="offset points",va="center",ha="left" if dt>0 else "right",fontsize=8,color=col,
                                bbox=dict(fc="white",ec="none",alpha=.85,pad=.5))
                ax.text(.99,.92, rf"$v(t)={dm(v)}\,\mathrm{{m/s}}$" if i==0 else rf"$a(t)={dm(a)}\,\mathrm{{m/s^2}}$",
                        transform=ax.transAxes,ha="right",va="top",color=col,fontsize=10,
                        bbox=dict(boxstyle="round,pad=.2",fc="white",ec="none",alpha=.87))
        self.info.set_text(
            rf"$t={dm(t)}\,\mathrm{{s}}$     $T={dm(T)}\,\mathrm{{s}}$     $\omega={dm(w)}\,\mathrm{{rad/s}}$"+"\n"+
            rf"$s={dm(s)}\,\mathrm{{m}}$     $v={dm(v)}\,\mathrm{{m/s}}$"+"\n"+
            rf"$a={dm(a)}\,\mathrm{{m/s^2}}$")
        self.footer.set_text(r"$v(t)=\frac{\mathrm{d}s}{\mathrm{d}t}$    "
            r"$a(t)=\frac{\mathrm{d}v}{\mathrm{d}t}=-\omega^2\,s(t)$"
            r"    |    $v$ eilt $s$ um $\pi/2$ voraus; $a$ und $s$ sind gegenphasig."
            if self.show_phase else r"$v(t)=\frac{\mathrm{d}s}{\mathrm{d}t}$    "
            r"$a(t)=\frac{\mathrm{d}v}{\mathrm{d}t}=-\omega^2\,s(t)$"
            r"    |    Zeitmarke durch Klick in ein Diagramm einstellen.")
        self.fig.canvas.draw_idle()

if __name__=="__main__":
    app=Simulation()
    plt.show()
