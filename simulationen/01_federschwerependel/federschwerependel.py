#!/usr/bin/env python3
"""Kursstufe – 01 Federschwerependel: Grundlagen.
Python 3, NumPy, Matplotlib, Pillow, Tkinter. --test: Modell- und Zeichentests.
"""
import math
import sys
import time
import unittest
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle, FancyArrowPatch
from matplotlib.ticker import FuncFormatter, MaxNLocator

INK="#253946"; BLUE="#246da3"; RED="#ba3b42"; GREEN="#21815e"; PURPLE="#805ca4"; GREY="#7a8791"
G=9.81; L0=.30
DEFAULT=dict(m=.25,D=12.,A=8.,N=2.,t=0.)
PARAMS=[("m",r"$m$","kg","Masse",.10,.60,.01,2),
        ("D",r"$D$","N/m","Federhärte",5.,30.,.5,1),
        ("A",r"$\hat s$","cm","Amplitude",0.,15.,.1,1),
        ("N",r"$N$","","Anzahl der Perioden",1.,4.,1.,0)]
def num(x,d=2):
    if abs(x)<1e-10:return "0"
    return f"{x:.{d}f}".rstrip("0").rstrip(".").replace(".",",") if d else f"{x:.0f}"
def fmt(x,d):return f"{x:.{d}f}".replace(".",",")
def amplitude_max(p):return min(15.,math.floor(1000*p["m"]*G/p["D"]+1e-10)/10)
def omega(p):return math.sqrt(p["D"]/p["m"])
def period(p):return 2*math.pi/omega(p)
def model(p,t):
    w=omega(p);A=p["A"]/100;theta=w*np.asarray(t,dtype=float)
    s=A*np.cos(theta);v=-A*w*np.sin(theta);a=-w*w*s
    extension=p["m"]*G/p["D"]-s
    fg=-p["m"]*G;ff=p["D"]*extension;fr=ff+fg
    return dict(s=s,v=v,a=a,extension=extension,L=L0+extension,Fg=fg,Ff=ff,Fr=fr,omega=w,T=period(p),f=1/period(p),theta=theta)
def title(ax,s):ax.set_title(s,loc="left",fontweight="bold",fontsize=12,color=INK,pad=8)
def line(ax,a,b,c=INK,lw=1.6,**kw):
    ax.plot([a[0],b[0]],[a[1],b[1]],color=c,lw=lw,solid_capstyle="round",**kw)
def arrow(ax,a,b,c=RED,lw=2,style="-|>",**kw):
    if math.hypot(b[0]-a[0],b[1]-a[1])<1e-9:return
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle=style,mutation_scale=12,color=c,lw=lw,shrinkA=0,shrinkB=0,**kw))
def spring(ax,x,y0,y1,color=INK):
    lead=min(.025,(y0-y1)*.12);t=np.linspace(0,1,420)
    xs=x+.023*np.sin(2*np.pi*14*t)*np.sin(np.pi*t)**.25
    line(ax,(x,y0),(x,y0-lead),color,1.3);ax.plot(xs,y0-lead+(y1-y0+2*lead)*t,color=color,lw=1.2)
    line(ax,(x,y1+lead),(x,y1),color,1.3)
def schematic(ax,p,m,individual,resultant):
    title(ax,"Federschwerependel");ax.set(xlim=(0,1.42),ylim=(0,1));ax.axis("off")
    top=.88;eq=L0+p["m"]*G/p["D"];maxlen=eq+p["A"]/100
    scl=.58/max(maxlen,.42);length0=L0*scl;leq=eq*scl;cur=float(m["L"])*scl;bodyh=.075;bodyw=.145
    y0=top-length0;yeq=top-leq-bodyh/2;y=top-cur-bodyh/2
    for x,label in [(.15,"unbelastet"),(.47,"Ruhelage"),(.80,"Bewegung")]:
        ax.text(x,.98,label,ha="center",va="top",fontsize=9,color=GREY)
        line(ax,(x-.12,top),(x+.12,top),INK,2.1)
        for k in range(7):
            xx=x-.11+k*.034;line(ax,(xx,top),(xx+.024,top+.025),GREY,.8)
    spring(ax,.15,top,y0,GREY);spring(ax,.47,top,yeq+bodyh/2,GREY);spring(ax,.80,top,y+bodyh/2)
    ax.add_patch(Rectangle((.47-bodyw/2,yeq-bodyh/2),bodyw,bodyh,fc="#e3e9ee",ec=GREY,lw=1.4))
    ax.add_patch(Rectangle((.80-bodyw/2,y-bodyh/2),bodyw,bodyh,fc="#68a38b",ec=INK,lw=1.5,zorder=3))
    line(ax,(.32,yeq),(1.39,yeq),BLUE,.9,ls="--",zorder=0)
    ax.text(.34,yeq-.025,"NN",color=BLUE,fontsize=8,va="top",ha="left")
    # Positive displacement points upward from equilibrium, as in the script.
    ax.text(.80,.075,r"$s>0$ nach oben",ha="center",fontsize=9,color=PURPLE)
    arrow(ax,(.80,.105),(.80,.168),PURPLE,1.3)
    if abs(m["s"])>1e-7:
        arrow(ax,(.95,yeq),(.95,y),PURPLE,1.7)
        ax.text(.97,(yeq+y)/2,r"$s$",color=PURPLE,ha="left",va="center",fontsize=10)
    else:ax.text(.95,yeq+.018,r"$s=0$",color=PURPLE,fontsize=9)
    # All force arrows use the same instantaneous display scale, fixed as s varies.
    force_ref=max(p["m"]*G+p["D"]*p["A"]/100,.01);fs=.15/force_ref
    if individual:
        for xx,key,lab,col in [(1.09,"Fg",r"$F_\mathrm{G}$",RED),(1.20,"Ff",r"$F_\mathrm{F}$",BLUE)]:
            v=float(m[key]);arrow(ax,(xx,y),(xx,y+fs*v),col,2)
            ax.text(xx, y+fs*v+(.019 if v>=0 else -.019),lab,fontsize=9,ha="center",va="bottom" if v>=0 else "top",color=col)
    if resultant:
        v=float(m["Fr"]);xx=1.33
        if abs(v)>1e-9:arrow(ax,(xx,y),(xx,y+fs*v),GREEN,2.5)
        else:ax.plot(xx,y,"o",color=GREEN,ms=4)
        ax.text(xx,y+fs*v+(.019 if v>=0 else -.019),r"$F_\mathrm{res}$",fontsize=9,ha="center",va="bottom" if v>=0 else "top",color=GREEN)
    ax.text(.02,.015,"Kraftpfeile: gemeinsamer Maßstab, seitlich versetzt.",fontsize=8.5,color=GREY)
def axes_style(ax):
    ax.spines[["top","right"]].set_visible(False);ax.grid(color="#e0e6ea",lw=.8);ax.axhline(0,color="#aab9c4",lw=.9);ax.axvline(0,color="#aab9c4",lw=.9)
    ax.tick_params(labelsize=9);ax.xaxis.set_major_locator(MaxNLocator(7));ax.yaxis.set_major_locator(MaxNLocator(5))
    form=FuncFormatter(lambda x,pos:num(x));ax.xaxis.set_major_formatter(form);ax.yaxis.set_major_formatter(form)
def timeplot(ax,p,m):
    title(ax,"Auslenkung im Zeitverlauf");end=p["N"]*m["T"];amp=max(p["A"],1.);t=p["t"]
    ts=np.linspace(0,t,max(2,int(650*t/end)+2));ss=model(p,ts)["s"]*100
    ax.set(xlim=(0,end),ylim=(-1.25*amp,1.25*amp),xlabel=r"$t$ / s",ylabel=r"$s$ / cm");axes_style(ax)
    ax.axhline(p["A"],color=PURPLE,ls=":",lw=1);ax.axhline(-p["A"],color=PURPLE,ls=":",lw=1)
    ax.plot(ts,ss,color=PURPLE,lw=2.3);ax.axvline(t,color=GREY,ls=":",lw=1);ax.plot(t,m["s"]*100,"o",c=PURPLE,ms=5)
def forceplot(ax,p,m,show):
    title(ax,"Rückstellkraft und Auslenkung");amp=max(p["A"],1.);maxf=p["D"]*amp/100;lim=1.35*amp
    ax.set(xlim=(-lim,lim),ylim=(-1.35*maxf,1.35*maxf),xlabel=r"$s$ / cm",ylabel=r"$F_\mathrm{res}$ / N");axes_style(ax)
    if show:
        x=np.linspace(-lim,lim,200);ax.plot(x,-p["D"]*x/100,color=GREY,ls="--",lw=1.5)
        ax.text(.97,.94,r"$F_\mathrm{res}=-D\,s$",ha="right",va="top",transform=ax.transAxes,color=GREEN,fontsize=11)
    # The sampled line grows as the pendulum crosses the displacement interval.
    minimum=-p["A"] if p["t"]>=m["T"]/2 else m["s"]*100
    ax.plot([minimum,p["A"]],[-p["D"]*minimum/100,-p["D"]*p["A"]/100],color=GREEN,lw=2.3)
    ax.plot(m["s"]*100,m["Fr"],"o",c=GREEN,ms=6);ax.plot([m["s"]*100,m["s"]*100],[0,m["Fr"]],color=GREY,ls=":",lw=1);ax.plot([0,m["s"]*100],[m["Fr"],m["Fr"]],color=GREY,ls=":",lw=1)
def readouts(ax,p,m,show):
    title(ax,"Momentanwerte");ax.axis("off")
    rows=[(r"$s$",num(100*m["s"])+" cm",PURPLE),(r"$F_\mathrm{G}$",num(m["Fg"])+" N",RED),(r"$F_\mathrm{F}$",num(m["Ff"])+" N",BLUE),(r"$F_\mathrm{res}$",num(m["Fr"])+" N",GREEN),(r"$T$",num(m["T"],3)+" s",INK),(r"$f$",num(m["f"],3)+" Hz",INK),(r"$\omega$",num(m["omega"],3)+" rad/s",INK)]
    for i,(l,v,c) in enumerate(rows):
        yy=.96-i*.107
        ax.text(.02,yy,l,fontsize=11,color=c,va="center");ax.text(.98,yy,v,fontsize=11,color=c,ha="right",va="center")
        ax.axhline(yy-.054,xmin=.02,xmax=.98,color="#e1e7eb",lw=.8)
    if show:ax.text(.02,.08,r"$F_\mathrm{res}=F_\mathrm{F}+F_\mathrm{G}=-D\,s$",fontsize=11,color=GREEN,va="center")
def draw(fig,p,individual=True,resultant=True,show=False):
    fig.clear();fig.set_facecolor("white");m=model(p,p["t"])
    gs=fig.add_gridspec(2,2,left=.035,right=.955,bottom=.115,top=.93,wspace=.31,hspace=.48,width_ratios=[1.05,1.45],height_ratios=[1.12,1])
    schematic(fig.add_subplot(gs[0,0]),p,m,individual,resultant);readouts(fig.add_subplot(gs[1,0]),p,m,show)
    a=fig.add_subplot(gs[0,1]);timeplot(a,p,m);forceplot(fig.add_subplot(gs[1,1]),p,m,show)
    fig.text(.035,.015,"Ideale, masselose Feder; keine Dämpfung. Auslenkung aus der Ruhelage; Amplitude begrenzt, damit die Feder nicht gestaucht wird.",fontsize=8.5,color=GREY)
    return a
def launch():
    import tkinter as tk
    from tkinter import ttk
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from PIL import Image,ImageTk
    root=tk.Tk();root.title("Physik · Federschwerependel");root.geometry("1450x900");root.minsize(1000,700)
    root.columnconfigure(1,weight=1);root.rowconfigure(1,weight=1)
    header=ttk.Frame(root,padding=(14,6));header.grid(row=0,column=0,columnspan=2,sticky="ew")
    ttk.Label(header,text="Federschwerependel – Grundlagen",font=("Arial",19,"bold")).pack(anchor="w")
    side=ttk.Frame(root);side.grid(row=1,column=0,sticky="nsew");side.rowconfigure(0,weight=1)
    bg=ttk.Style().lookup("TFrame","background") or "#f0f0f0";sc=tk.Canvas(side,width=286,highlightthickness=0,background=bg);sc.grid(row=0,column=0,sticky="nsew")
    bar=ttk.Scrollbar(side,orient="vertical",command=sc.yview);bar.grid(row=0,column=1,sticky="ns");sc.configure(yscrollcommand=bar.set)
    panel=ttk.Frame(sc,padding=(12,3));wid=sc.create_window((0,0),window=panel,anchor="nw")
    panel.bind("<Configure>",lambda e:sc.configure(scrollregion=sc.bbox("all")));sc.bind("<Configure>",lambda e:sc.itemconfigure(wid,width=e.width))
    side.bind("<Enter>",lambda e:root.bind_all("<MouseWheel>",lambda e:sc.yview_scroll(-1 if e.delta>0 else 1,"units")))
    side.bind("<Leave>",lambda e:root.unbind_all("<MouseWheel>"))
    fig=Figure(figsize=(11,7.8),dpi=100);canvas=FigureCanvasTkAgg(fig,master=root);canvas.get_tk_widget().grid(row=1,column=1,sticky="nsew",padx=(0,8))
    p=DEFAULT.copy();individual=tk.BooleanVar(value=True);resultant=tk.BooleanVar(value=True);show=tk.BooleanVar(value=False);speed=tk.StringVar(value="1,0")
    cs={};pending=None;playing=False;last=0.;timer=None;updating=False;ax=None;drag=False
    def refresh():
        nonlocal pending,ax
        pending=None;ax=draw(fig,p,individual.get(),resultant.get(),show.get());canvas.draw_idle()
    def schedule():
        nonlocal pending
        if pending is None:pending=root.after(25,refresh)
    def end():return p["N"]*period(p)
    def limits(k):
        if k=="t":return (0.,end())
        if k=="A":return (0.,amplitude_max(p))
        return next((d[4],d[5]) for d in PARAMS if d[0]==k)
    def digits(k):return 3 if k=="t" else next(d[7] for d in PARAMS if d[0]==k)
    def sync(keys):
        nonlocal updating
        updating=True
        for k in keys:
            scale,sv=cs[k];lo,hi=limits(k);scale.configure(from_=lo,to=hi);scale.set(p[k]);sv.set(fmt(p[k],digits(k)))
        updating=False
    def set_time(v):
        p["t"]=min(end(),max(0.,v));sync(("t",));schedule()
    def change(k,v,from_scale=False):
        if updating:return
        stop()
        if k=="t":set_time(v);return
        d=next(x for x in PARAMS if x[0]==k);lo,hi=limits(k)
        if from_scale or k=="N":v=round(v/d[6])*d[6]
        v=min(hi,max(lo,v))
        if v!=p[k]:p[k]=v;p["t"]=0.
        p["A"]=min(p["A"],amplitude_max(p));sync(tuple(cs));schedule()
    def section(s):
        ttk.Separator(panel).pack(fill="x",pady=6);ttk.Label(panel,text=s,font=("Arial",11,"bold")).pack(anchor="w",pady=(0,3))
    bg_rgb=tuple(c/65535 for c in root.winfo_rgb(bg));keep=[]
    def mathlabel(parent,tex):
        f=Figure(figsize=(.33,.27),dpi=100);f.patch.set_facecolor(bg_rgb);f.text(.06,.45,tex,fontsize=11,va="center")
        a=FigureCanvasAgg(f);a.draw();img=ImageTk.PhotoImage(Image.fromarray(np.asarray(a.buffer_rgba()).copy()));keep.append(img)
        ttk.Label(parent,image=img).pack(side="left")
    def control(k,label,unit,desc):
        ttk.Label(panel,text=desc).pack(anchor="w");frame=ttk.Frame(panel);frame.pack(fill="x",pady=(1,3));top=ttk.Frame(frame);top.pack(fill="x")
        mathlabel(top,label)
        if unit:ttk.Label(top,text=" / "+unit).pack(side="left")
        sv=tk.StringVar(value=fmt(p[k],digits(k)));e=ttk.Entry(top,textvariable=sv,width=9,justify="right");e.pack(side="right")
        lo,hi=limits(k);scale=ttk.Scale(frame,from_=lo,to=hi,orient="horizontal");scale.pack(fill="x",pady=(2,0));cs[k]=(scale,sv);scale.set(p[k]);scale.configure(command=lambda x:change(k,float(x),True))
        def confirm(ev=None):
            try:v=float(sv.get().strip().replace(",","."));assert math.isfinite(v)
            except (ValueError,AssertionError):sync((k,));return
            if abs(p[k]-v)>10**(-digits(k))/2:change(k,v)
            else:sync((k,))
        e.bind("<Return>",confirm);e.bind("<FocusOut>",confirm)
    def stop():
        nonlocal playing,timer
        playing=False
        if timer is not None:root.after_cancel(timer);timer=None
        play.configure(text="Start")
    def step():
        nonlocal last,timer
        timer=None
        if not playing:return
        now=time.monotonic();dt=min(.25,now-last);last=now;set_time(p["t"]+dt*float(speed.get().replace(",",".")))
        if p["t"]>=end():stop()
        else:timer=root.after(65,step)
    def toggle():
        nonlocal playing,last
        if playing:stop();return
        if p["t"]>=end():set_time(0.)
        playing=True;last=time.monotonic();play.configure(text="Pause");step()
    def rewind():stop();set_time(0.)
    def reset():
        stop();p.update(DEFAULT);individual.set(True);resultant.set(True);show.set(False);speed.set("1,0");sync(tuple(cs));schedule()
    section("Messung und Wiedergabe");row=ttk.Frame(panel);row.pack(fill="x")
    play=ttk.Button(row,text="Start",command=toggle);play.pack(side="left",fill="x",expand=True)
    ttk.Button(row,text="Anfang",command=rewind).pack(side="left",fill="x",expand=True)
    control("t",r"$t$","s","Zeit")
    ttk.Label(panel,text="Wiedergabegeschwindigkeit").pack(anchor="w")
    ttk.Combobox(panel,textvariable=speed,values=("0,1","0,25","0,5","1,0","2,0"),state="readonly").pack(fill="x")
    section("Darstellung")
    for label,v in [("Einzelkräfte",individual),("Resultierende Kraft",resultant),("Kraftgesetz einblenden",show)]:
        ttk.Checkbutton(panel,text=label,variable=v,command=schedule).pack(anchor="w")
    section("Versuchsparameter")
    for k,label,unit,desc,*_ in PARAMS:control(k,label,unit,desc)
    ttk.Label(panel,text="Amplitude höchstens bis zur unbelasteten Federlänge.",wraplength=248,foreground=GREY).pack(anchor="w",pady=4)
    ttk.Button(panel,text="Zurücksetzen",command=reset).pack(fill="x",pady=8)
    def press(e):
        nonlocal drag
        if e.button==1 and e.inaxes==ax and e.xdata is not None:stop();drag=True;set_time(e.xdata)
    def motion(e):
        if drag and e.inaxes==ax and e.xdata is not None:set_time(e.xdata)
    def release(e):
        nonlocal drag
        drag=False
    canvas.mpl_connect("button_press_event",press);canvas.mpl_connect("motion_notify_event",motion);canvas.mpl_connect("button_release_event",release)
    root.protocol("WM_DELETE_WINDOW",lambda:(stop(),root.destroy()));refresh();root.mainloop()
class Tests(unittest.TestCase):
    def test_model(self):
        for m in (.10,.25,.60):
            for D in (5.,12.,30.):
                p=dict(DEFAULT,m=m,D=D);p["A"]=amplitude_max(p);t=np.linspace(0,period(p),201);z=model(p,t)
                np.testing.assert_allclose(z["Fr"],-D*z["s"],atol=1e-12);np.testing.assert_allclose(z["Fr"],m*z["a"],atol=1e-12)
                self.assertGreaterEqual(float(np.min(z["extension"])),-1e-12)
                self.assertAlmostEqual(float(z["s"][0]),float(z["s"][-1]));self.assertAlmostEqual(float(z["Fr"][50]),0)
    def test_render(self):
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        fig=Figure(figsize=(11,8),dpi=100);c=FigureCanvasAgg(fig)
        for p in (DEFAULT.copy(),dict(DEFAULT,m=.1,D=30.,A=0.),dict(DEFAULT,m=.6,D=5.,A=15.)):
            for q in (0.,.25,.5,1.):
                p["t"]=q*period(p);draw(fig,p,True,True,True);c.draw()
if __name__=="__main__":
    if "--test" in sys.argv:unittest.main(argv=[sys.argv[0]])
    else:
        try:launch()
        except Exception:
            import traceback
            details=traceback.format_exc();print(details,file=sys.stderr)
            try:
                import tkinter as tk
                from tkinter import messagebox
                w=tk._default_root or tk.Tk();w.withdraw();messagebox.showerror("Simulation konnte nicht gestartet werden",details,parent=w);w.destroy()
            except Exception:pass
            sys.exit(1)
