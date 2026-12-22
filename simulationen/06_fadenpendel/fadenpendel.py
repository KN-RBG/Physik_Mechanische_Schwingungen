#!/usr/bin/env python3
"""06 – Fadenpendel | Physik Kursstufe JG1/JG2.
Python 3, NumPy, Matplotlib, Tkinter.
Installation: python -m pip install numpy matplotlib
Start: python 06_Fadenpendel.py
Numerische Selbsttests ohne GUI: python 06_Fadenpendel.py --test

Ideales mathematisches Pendel. Positive Auslenkung als Bogenlänge s = l φ
nach rechts, φ im Bogenmaß. Exakte DGL φ'' = −g/l sin φ; die Lösung wird
mit RK4 über eine vollständige Periode berechnet und periodisch interpoliert.
Die Periodendauer folgt aus dem vollständigen elliptischen Integral (AGM).
"""
from __future__ import annotations
import math
import sys
import time
import unittest
from dataclasses import dataclass, replace
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Circle, FancyArrowPatch
from matplotlib.ticker import FuncFormatter, MaxNLocator

# Embedded in each standalone simulation. Tk's Unicode mathematical alphabet
# falls back to another font on Windows, so draw math labels with MathText.
import tkinter as _tk
import tkinter.ttk as _ttk
import tkinter.font as _tkfont
import matplotlib as _mpl
from matplotlib import font_manager as _font_manager
from matplotlib.mathtext import MathTextParser as _MathTextParser
from PIL import Image as _Image, ImageTk as _ImageTk, ImageColor as _ImageColor
from functools import lru_cache as _lru_cache
import numpy as _np

UI_FONT = "DejaVu Sans"
_math_parser = _MathTextParser("agg")

def setup_math_typography(root):
    """Select a sans font available to both Tk and Matplotlib."""
    global UI_FONT
    available = {x.casefold():x for x in _tkfont.families(root)}
    for preferred in (UI_FONT,"DejaVu Sans","Liberation Sans"):
        if preferred.casefold() not in available: continue
        try:
            _font_manager.findfont(_font_manager.FontProperties(family=[preferred]),fallback_to_default=False)
        except ValueError: continue
        UI_FONT = preferred
        break
    _mpl.rcParams.update({"font.family":"sans-serif","font.sans-serif":[UI_FONT,"DejaVu Sans"],
        "mathtext.fontset":"custom","mathtext.rm":UI_FONT,
        "mathtext.it":UI_FONT+":italic","mathtext.bf":UI_FONT+":bold",
        "mathtext.sf":UI_FONT,"mathtext.cal":UI_FONT+":italic",
        "mathtext.tt":UI_FONT,"mathtext.fallback":"stixsans","mathtext.default":"it"})
    _math_rgba.cache_clear()
    return UI_FONT

@_lru_cache(maxsize=256)
def _math_rgba(line, size, dpi, color, family):
    prop=_font_manager.FontProperties(family=[family],size=size,weight="normal")
    parsed=_math_parser.parse(line,dpi=dpi,prop=prop)
    alpha=_np.asarray(parsed.image,dtype=_np.uint8)
    rgba=_np.empty((alpha.shape[0],alpha.shape[1],4),dtype=_np.uint8)
    rgba[:,:,:3]=_ImageColor.getrgb(color)[:3];rgba[:,:,3]=alpha
    return _Image.fromarray(rgba,"RGBA")

def math_photo(master, text, size=10, color="#253946"):
    """Rendered, transparent mixed math/text; multiline values align left."""
    dpi=round(float(master.winfo_fpixels("1i")))
    content=str(text).splitlines() or [" "]
    imgs=[_math_rgba(line or " ",float(size),dpi,color,UI_FONT) for line in content]
    # Stable label height, enough space for descenders and subscripts.
    lineheight=max(round(size*dpi/72*1.35),max(im.height+3 for im in imgs))
    canvas=_Image.new("RGBA",(max(im.width for im in imgs)+3,lineheight*len(imgs)))
    for i,im in enumerate(imgs):canvas.alpha_composite(im,(1,i*lineheight+(lineheight-im.height)//2))
    return _ImageTk.PhotoImage(canvas,master=master)

class MathLabel(_ttk.Label):
    """MathText label with an optional StringVar; native Tk controls stay native."""
    def __init__(self,master,text="",textvariable=None,size=10,color="#253946",**kw):
        self._math_var=textvariable;self._math_text=text;self._math_size=size;self._math_color=color;self._math_last=None
        kw.pop("font",None);kw.pop("foreground",None)
        super().__init__(master,**kw)
        self._math_trace=None
        if textvariable is not None:self._math_trace=textvariable.trace_add("write",self._redraw_math)
        self._redraw_math()
        self.bind("<Destroy>",self._remove_math_trace,add="+")
    def _redraw_math(self,*_):
        new=str(self._math_var.get() if self._math_var is not None else self._math_text)
        if new==self._math_last:return
        self._math_last=new
        self._math_image=math_photo(self,new,self._math_size,self._math_color)
        self.configure(image=self._math_image)
    def _remove_math_trace(self,event):
        if event.widget is self and self._math_trace is not None:
            try:self._math_var.trace_remove("write",self._math_trace)
            except _tk.TclError:pass
            self._math_trace=None



G=9.81
NAVY="#193c58"; BLUE="#1759a7"; GREEN="#16805d"; RED="#b6383d"; PURPLE="#805ca4"
INK="#253946"; MUTED="#536477"; GRID="#dce4ec"; BG="#f2f6f9"; WHITE="#ffffff"; BORDER="#d4dfe8"
SUPERS=str.maketrans("-+0123456789","⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹")
LIMITS={"length":(.2,2.,.01),"mass":(.1,.6,.01),"theta":(0.,85.,1.),"tempo":(.1,2.,.05)}

def fmt(x,digits=3,scientific=True):
    x=float(x)
    if not math.isfinite(x):return "—"
    if scientific and x!=0 and (abs(x)<10**(-digits) or abs(x)>=1e5):
        e=int(math.floor(math.log10(abs(x))))
        return fmt(x/10**e,digits,False)+" · 10"+str(e).translate(SUPERS)
    if abs(x)<.5*10**(-digits):x=0.
    s=f"{x:.{digits}f}"
    if digits:s=s.rstrip("0").rstrip(".")
    return s.replace(".",",").replace("-","−")

def fmt_plot(x,digits=3):
    x=float(x)
    if math.isfinite(x) and x!=0 and (abs(x)<10**(-digits) or abs(x)>=1e5):
        e=int(math.floor(math.log10(abs(x))))
        coefficient=fmt(x/10**e,digits,False).replace(",",r"{,}").replace("−","-")
        return rf"${coefficient}\,\cdot\,10^{{{e}}}$"
    return fmt(x,digits,False)

def parse(v):
    x=float(str(v).strip().replace(",",".").replace("−","-"))
    if not math.isfinite(x):raise ValueError("Keine endliche Zahl.")
    return x

@dataclass(frozen=True)
class Params:
    length:float=1.
    mass:float=.25
    theta:float=45. # maximaler Winkel in Grad
    def __post_init__(self):
        for k in ("length","mass","theta"):
            lo,hi,_=LIMITS[k];v=getattr(self,k)
            if not math.isfinite(v) or not lo<=v<=hi:raise ValueError("Ungültiger Parameterbereich.")
    @property
    def phi0(self):return math.radians(self.theta)
    @property
    def amplitude(self):return self.length*self.phi0
    @property
    def omega0(self):return math.sqrt(G/self.length)
    @property
    def period0(self):return 2*math.pi/self.omega0
    @property
    def D(self):return self.mass*G/self.length
    @property
    def period(self):
        # K(k) = pi / (2 AGM(1,sqrt(1-k^2))); k=sin(phi0/2).
        a,b=1.,math.cos(self.phi0/2)
        while abs(a-b)>2e-15:a,b=(a+b)/2,math.sqrt(a*b)
        return self.period0/((a+b)/2)

DEFAULT=Params()

class Exact:
    """RK4 im dimensionslosen Zeitmaß τ=t√(g/l), ein Umlauf, periodisch."""
    def __init__(self,p,n=8192):
        self.p=p;self.n=n
        duration=p.period*p.omega0
        self.tau=np.linspace(0,duration,n+1)
        self.phi=np.empty(n+1);self.speed=np.empty(n+1)
        a,b=p.phi0,0.;self.phi[0]=a;self.speed[0]=b;h=duration/n
        for i in range(1,n+1):
            k1a,k1b=b,-math.sin(a)
            k2a,k2b=b+h*k1b/2,-math.sin(a+h*k1a/2)
            k3a,k3b=b+h*k2b/2,-math.sin(a+h*k2a/2)
            k4a,k4b=b+h*k3b,-math.sin(a+h*k3a)
            a+=h*(k1a+2*k2a+2*k3a+k4a)/6
            b+=h*(k1b+2*k2b+2*k3b+k4b)/6
            self.phi[i]=a;self.speed[i]=b
        self.closure_error=max(abs(a-p.phi0),abs(b))
        self.phi[-1]=p.phi0;self.speed[-1]=0.
    def state(self,t):
        p=self.p;t=np.asarray(t,dtype=float);tau=np.remainder(t*p.omega0,self.tau[-1])
        phi=np.interp(tau,self.tau,self.phi);phidot=np.interp(tau,self.tau,self.speed)*p.omega0
        s=p.length*phi;v=p.length*phidot
        force=-p.mass*G*np.sin(phi)
        return {"phi":phi,"phidot":phidot,"s":s,"v":v,"a":-G*np.sin(phi),
                "force":force,"radial_g":p.mass*G*np.cos(phi),
                "tension":p.mass*(G*np.cos(phi)+p.length*phidot**2),
                "s_h":p.amplitude*np.cos(p.omega0*t),
                "phi_h":p.phi0*np.cos(p.omega0*t),
                "Ekin":.5*p.mass*v*v,"Epot":p.mass*G*p.length*(1-np.cos(phi))}
    def force(self,s):
        return -self.p.mass*G*np.sin(np.asarray(s)/self.p.length)

class Stopwatch:
    def __init__(self):self.current=0.;self.elapsed=0.;self.running=False
    def synchronize(self,t):
        if self.running:self.elapsed+=max(0.,t-self.current)
        self.current=t
    def start(self,t):
        self.synchronize(t);self.running=True
    def stop(self,t):
        self.synchronize(t);self.running=False
    def reset(self,t=0.):
        self.elapsed=0.;self.running=False;self.current=t

def axes_style(ax):
    ax.spines[["top","right"]].set_visible(False)
    ax.grid(color=GRID,lw=.8);ax.set_axisbelow(True)
    ax.axhline(0,color="#acb8c2",lw=.8);ax.axvline(0,color="#acb8c2",lw=.8)
    ax.tick_params(labelsize=10);ax.xaxis.set_major_locator(MaxNLocator(7));ax.yaxis.set_major_locator(MaxNLocator(5))
    form=FuncFormatter(lambda x,pos:fmt_plot(x,2));ax.xaxis.set_major_formatter(form);ax.yaxis.set_major_formatter(form)

class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.tk,self.ttk,self.root=tk,ttk,root
        setup_math_typography(root)
        self.params=DEFAULT;self.model=Exact(self.params);self.tempo=1.;self.t=0.;self.running=False
        self.last=time.monotonic();self.watch=Stopwatch();self.job=None;self.closing=False;self.syncing=False
        self.vars={};self.scales={};self.entries={};self._chart_key=None
        self.status=tk.StringVar(value="Start bei maximaler positiver Auslenkung, ruhend. Parameteränderung beginnt einen neuen Versuch.")
        self.run_label=tk.StringVar(value="Start");self.watch_value=tk.StringVar(value="0,000 s")
        self.watch_n=tk.StringVar(value="5");self.meas_value=tk.StringVar(value="—")
        self.compare=tk.BooleanVar(value=True);self.forces=tk.BooleanVar(value=True)
        self.tension=tk.BooleanVar(value=False);self.theory=tk.BooleanVar(value=True)
        self.window=tk.StringVar(value="10")
        self.now_label=tk.StringVar();self.theory_label=tk.StringVar()
        root.title("06 – Fadenpendel | Physik Kursstufe JG1/JG2")
        sw,sh=root.winfo_screenwidth(),root.winfo_screenheight()
        root.geometry(f"{min(1330,sw-32)}x{min(722,sh-40)}+10+10")
        root.minsize(min(1000,sw-25),min(645,sh-40));root.configure(bg=BG);root.columnconfigure(0,weight=1);root.rowconfigure(1,weight=1)
        self.style()
        header=tk.Frame(root,bg="#f5f7fa",padx=12,pady=8);header.grid(row=0,column=0,sticky="ew")
        tk.Label(header,text="06 – Fadenpendel",font=(UI_FONT,19,"bold"),bg="#f5f7fa",fg="#203248",anchor="w").pack(fill="x")
        tk.Label(header,text="Kursstufe JG1/JG2 · Mathematisches Pendel und Kleinwinkelnäherung",font=(UI_FONT,10),bg="#f5f7fa",fg="#536477",anchor="w").pack(fill="x")
        body=ttk.Frame(root,padding=(7,5));body.grid(row=1,column=0,sticky="nsew")
        body.columnconfigure(0,weight=4,minsize=360);body.columnconfigure(1,weight=6,minsize=485);body.rowconfigure(0,weight=1)
        left=ttk.Frame(body);left.grid(row=0,column=0,sticky="nsew",padx=(0,5));left.columnconfigure(0,weight=1);left.rowconfigure(0,weight=1)
        right=ttk.Frame(body);right.grid(row=0,column=1,sticky="nsew");right.columnconfigure(0,weight=1);right.rowconfigure(0,weight=1)
        lfig=ttk.LabelFrame(left,text="Bewegung · gleicher Kraftmaßstab",padding=3);lfig.grid(row=0,column=0,sticky="nsew")
        lfig.columnconfigure(0,weight=1);lfig.rowconfigure(0,weight=1)
        self.fig_l=Figure(figsize=(4.7,3.8),dpi=100,facecolor=WHITE);self.ax_l=self.fig_l.add_axes([.02,.04,.96,.93])
        self.canvas_l=FigureCanvasTkAgg(self.fig_l,master=lfig);self.canvas_l.get_tk_widget().grid(row=0,column=0,sticky="nsew")
        self.controls=ttk.LabelFrame(left,text="Versuchsparameter",padding=6);self.controls.grid(row=1,column=0,sticky="ew",pady=(5,0))
        self.controls.columnconfigure(1,weight=1)
        for i,(k,label) in enumerate([("length",r"Pendellänge $l$ / m"),("mass",r"Masse $m$ / kg"),("theta",r"Max. Winkel $\hat{\varphi}$ / °"),("tempo","Wiedergabetempo ×")]):
            lo,hi,step=LIMITS[k];val=getattr(self.params,k) if k!="tempo" else self.tempo
            MathLabel(self.controls,text=label,style="Card.TLabel").grid(row=i,column=0,sticky="w",padx=(0,6),pady=1)
            self.vars[k]=tk.StringVar(value=fmt(val,2,False))
            self.scales[k]=ttk.Scale(self.controls,from_=lo,to=hi,value=val,command=lambda x,q=k:self.slider(q,x))
            self.scales[k].grid(row=i,column=1,sticky="ew",pady=1,padx=(0,4))
            entry=ttk.Entry(self.controls,width=8,justify="right",textvariable=self.vars[k]);self.entries[k]=entry;entry.grid(row=i,column=2,pady=1)
            entry.bind("<Return>",lambda e,q=k:self.entry(q));entry.bind("<FocusOut>",lambda e,q=k:self.entry(q))
        row=ttk.Frame(self.controls,style="Card.TFrame");row.grid(row=4,column=0,columnspan=3,sticky="ew",pady=(5,0))
        for i in range(3):row.columnconfigure(i,weight=1)
        self.btn_run=ttk.Button(row,textvariable=self.run_label,command=self.toggle_running,style="Primary.TButton");self.btn_run.grid(row=0,column=0,sticky="ew",padx=(0,2))
        self.btn_rewind=ttk.Button(row,text="Zum Anfang",command=self.rewind);self.btn_rewind.grid(row=0,column=1,sticky="ew",padx=2)
        self.btn_reset=ttk.Button(row,text="Startwerte",command=self.reset);self.btn_reset.grid(row=0,column=2,sticky="ew",padx=(2,0))
        checks=ttk.Frame(self.controls,style="Card.TFrame");checks.grid(row=5,column=0,columnspan=3,sticky="ew",pady=(5,0))
        self.check_forces=ttk.Checkbutton(checks,text="Kräftezerlegung",variable=self.forces,command=self.draw,style="Card.TCheckbutton")
        self.check_forces.grid(row=0,column=0,sticky="w",padx=(0,5))
        self.check_tension=ttk.Checkbutton(checks,text="Fadenspannung separat",variable=self.tension,command=self.draw,style="Card.TCheckbutton")
        self.check_tension.grid(row=0,column=1,sticky="w")
        self.check_compare=ttk.Checkbutton(checks,text="Kleinwinkelnäherung",variable=self.compare,command=self.draw,style="Card.TCheckbutton")
        self.check_compare.grid(row=1,column=0,sticky="w")
        self.check_theory=ttk.Checkbutton(checks,text="Theorie anzeigen",variable=self.theory,command=self.draw,style="Card.TCheckbutton")
        self.check_theory.grid(row=1,column=1,sticky="w")
        rfig=ttk.LabelFrame(right,text="Zeitverlauf und Rückstellkraft",padding=3);rfig.grid(row=0,column=0,sticky="nsew");rfig.columnconfigure(0,weight=1);rfig.rowconfigure(0,weight=1)
        self.fig_r=Figure(figsize=(7.1,4.4),dpi=100,facecolor=WHITE)
        self.ax_t=self.fig_r.add_subplot(211);self.ax_f=self.fig_r.add_subplot(212)
        self.fig_r.subplots_adjust(left=.12,right=.96,top=.91,bottom=.18,hspace=.80)
        self.canvas_r=FigureCanvasTkAgg(self.fig_r,master=rfig);self.canvas_r.get_tk_widget().grid(row=0,column=0,sticky="nsew")
        times=ttk.Frame(rfig,style="Card.TFrame");times.grid(row=1,column=0,sticky="ew")
        MathLabel(times,textvariable=self.now_label,style="Card.TLabel").pack(side="left")
        self.cbox=ttk.Combobox(times,textvariable=self.window,values=("5","10","20","40","60"),width=5,state="readonly");self.cbox.pack(side="right",padx=3);ttk.Label(times,text="Zeitfenster / s",style="Card.TLabel").pack(side="right",padx=3)
        self.cbox.bind("<<ComboboxSelected>>",lambda e:self.draw())
        theory_frame=ttk.Frame(rfig,style="Card.TFrame");theory_frame.grid(row=2,column=0,sticky="ew",pady=(5,1))
        MathLabel(theory_frame,textvariable=self.theory_label,style="Green.TLabel",color=GREEN).pack(anchor="w")
        watch=ttk.LabelFrame(right,text="Virtuelle Stoppuhr – Periodendauer selbst messen",padding=5);watch.grid(row=1,column=0,sticky="ew",pady=(5,0))
        for i in range(6):watch.columnconfigure(i,weight=1)
        MathLabel(watch,text=r"$\Delta t$ =",style="Card.TLabel").grid(row=0,column=0,sticky="w")
        MathLabel(watch,textvariable=self.watch_value,style="Card.TLabel",color=BLUE).grid(row=0,column=1,sticky="w")
        self.btn_watch_start=ttk.Button(watch,text="Start",command=self.watch_start,style="Primary.TButton");self.btn_watch_start.grid(row=0,column=2,sticky="ew",padx=2)
        self.btn_watch_stop=ttk.Button(watch,text="Stopp",command=self.watch_stop);self.btn_watch_stop.grid(row=0,column=3,sticky="ew",padx=2)
        self.btn_watch_reset=ttk.Button(watch,text="Null",command=self.watch_reset);self.btn_watch_reset.grid(row=0,column=4,sticky="ew",padx=2)
        MathLabel(watch,text=r"Schwingungen $N$",style="Card.TLabel").grid(row=1,column=0,sticky="w",pady=2)
        entr=ttk.Entry(watch,textvariable=self.watch_n,width=6,justify="right");entr.grid(row=1,column=1,sticky="w");self.n_entry=entr
        entr.bind("<Return>",lambda e:self.update_watch());entr.bind("<FocusOut>",lambda e:self.update_watch())
        MathLabel(watch,text=r"$T_\mathrm{mess}=\Delta t/N=$",style="Card.TLabel").grid(row=1,column=2,columnspan=2,sticky="e")
        MathLabel(watch,textvariable=self.meas_value,style="Card.TLabel",color=BLUE).grid(row=1,column=4,columnspan=2,sticky="w")
        ttk.Label(watch,text="Stoppuhr zählt nur Simulationszeit bei laufender Bewegung.",style="Muted.TLabel").grid(row=2,column=0,columnspan=6,sticky="w")
        ttk.Label(root,textvariable=self.status,style="Status.TLabel",padding=(10,4)).grid(row=2,column=0,sticky="ew")
        self.root.protocol("WM_DELETE_WINDOW",self.close);self.draw();self.update_watch();self.schedule()

    def style(self):
        style=self.ttk.Style(self.root);style.theme_use("clam")
        style.configure(".",font=(UI_FONT,10),background=BG,foreground=INK)
        style.configure("TFrame",background=BG);style.configure("Card.TFrame",background=WHITE)
        style.configure("Card.TLabel",background=WHITE,foreground=INK)
        style.configure("Muted.TLabel",background=WHITE,foreground=MUTED,font=(UI_FONT,10))
        style.configure("Green.TLabel",background=WHITE,foreground=GREEN)
        style.configure("Readout.TLabel",background=WHITE,foreground=BLUE,font=(UI_FONT,10))
        style.configure("Status.TLabel",background="#e6eef4",foreground=MUTED,font=(UI_FONT,10))
        style.configure("TLabelframe",background=WHITE,bordercolor=BORDER,relief="solid",borderwidth=1)
        style.configure("TLabelframe.Label",background=WHITE,foreground=NAVY,font=(UI_FONT,12,"bold"))
        style.configure("TButton",padding=(7,4),background="#eef4f8",foreground=INK,bordercolor="#afc2d0")
        style.configure("Primary.TButton",background=BLUE,foreground=WHITE);style.map("Primary.TButton",background=[("active","#124a8b")])
        style.configure("Card.TCheckbutton",background=WHITE,foreground=INK)
    def slider(self,k,v):
        if self.syncing:return
        lo,hi,step=LIMITS[k];v=max(lo,min(hi,round(float(v)/step)*step))
        self.set_parameter(k,v)
    def entry(self,k):
        if self.syncing:return
        try:
            v=parse(self.vars[k].get());lo,hi,step=LIMITS[k]
            if not lo<=v<=hi:raise ValueError("außerhalb des Bereichs")
            v=max(lo,min(hi,round(v/step)*step));self.set_parameter(k,v)
        except (ValueError,TypeError):
            self.status.set(f"Ungültige Eingabe. Zulässig: {fmt(LIMITS[k][0])} bis {fmt(LIMITS[k][1])}.");self.sync_controls()
    def sync_controls(self):
        self.syncing=True
        for k in LIMITS:
            v=getattr(self.params,k) if k!="tempo" else self.tempo
            self.vars[k].set(fmt(v,2,False));self.scales[k].set(v)
        self.syncing=False
    def set_parameter(self,k,v):
        if k=="tempo":
            self.advance();self.tempo=v;self.sync_controls();return
        if abs(getattr(self.params,k)-v)<1e-12:
            self.sync_controls();return
        self.params=replace(self.params,**{k:v});self.model=Exact(self.params)
        self.rewind();self.sync_controls()
        self.status.set("Parameter geändert: neuer Versuch am Startpunkt; Stoppuhr zurückgesetzt.")
    def advance(self):
        now=time.monotonic()
        if self.running:self.t+=max(0.,now-self.last)*self.tempo
        self.last=now;self.watch.synchronize(self.t)
    def schedule(self):
        if not self.closing:self.job=self.root.after(55,self.tick)
    def tick(self):
        if self.closing:return
        self.advance()
        if self.running:self.draw();self.update_watch()
        # Start the next interval only once idle-rendering is complete.
        self.job=self.root.after_idle(self.schedule)
    def toggle_running(self):
        self.advance();self.running=not self.running;self.run_label.set("Pause" if self.running else "Weiter")
        self.status.set("Simulation läuft." if self.running else "Simulation pausiert. Die Stoppuhr steht ebenfalls.")
        self.draw();self.update_watch()
    def rewind(self):
        self.t=0.;self.running=False;self.last=time.monotonic();self.watch.reset(0.)
        self.run_label.set("Start");self.status.set("Zurück auf Anfang; Stoppuhr auf null.")
        self.draw();self.update_watch()
    def reset(self):
        self.params=DEFAULT;self.model=Exact(DEFAULT);self.tempo=1.;self.compare.set(True)
        self.forces.set(True);self.tension.set(False);self.theory.set(True);self.window.set("10");self.watch_n.set("5")
        self.sync_controls();self.rewind();self.status.set("Alle Startwerte wiederhergestellt.")
    def watch_start(self):
        if self.params.theta==0:self.status.set("Keine Schwingung bei Amplitude null.");return
        self.advance();self.watch.start(self.t);self.update_watch()
        self.status.set("Stoppuhr aktiv. Schwingungen zählen und Stopp drücken.")
    def watch_stop(self):
        self.advance();self.watch.stop(self.t);self.draw();self.update_watch()
        self.status.set("Stoppuhr gestoppt. Anzahl vollständig gezählter Schwingungen eingeben.")
    def watch_reset(self):
        self.advance();self.watch.reset(self.t);self.update_watch()
    def update_watch(self):
        self.watch_value.set(fmt(self.watch.elapsed,3,False)+" s")
        try:
            n=parse(self.watch_n.get())
            if not n.is_integer() or not 1<=n<=1000:raise ValueError
            self.meas_value.set(fmt(self.watch.elapsed/n,4,False)+" s" if self.watch.elapsed>0 else "—")
        except (ValueError,TypeError):self.meas_value.set(r"ungültiges $N$")
    def draw(self):
        p=self.params;m=self.model.state(self.t);phi=float(m["phi"])
        self.draw_pendulum(p,m)
        end=float(self.window.get());start=max(0.,self.t-end);stop=start+end
        ts=np.linspace(start,self.t,max(2,min(1100,int((self.t-start)/p.period*180)+2)))
        states=self.model.state(ts)
        # Rebuild axes only after changed parameters, display options, or time-window length.
        # This keeps the animation smooth even on slower classroom PCs.
        key=(p,self.compare.get(),end)
        ax=self.ax_t
        if key!=self._chart_key:
            ax.clear();axes_style(ax);ax.set_title("Auslenkung im Zeitverlauf",loc="left",fontweight="bold",fontsize=12,color=INK,pad=4)
            ylim=max(1.,p.amplitude*100*1.16);ax.set(ylim=(-ylim,ylim),xlabel=r"$t$ / s",ylabel=r"$s$ / cm");ax.xaxis.labelpad=1
            self.time_line,=ax.plot([],[],color=BLUE,lw=2,label="Exakte DGL")
            self.time_approx,=ax.plot([],[],color=PURPLE,lw=1.6,ls="--",label="Kleinwinkelnäherung" if self.compare.get() else "_nolegend_")
            self.time_point,=ax.plot([],[],"o",color=BLUE,ms=5);ax.legend(loc="upper right",fontsize=9,framealpha=.95)
            axf=self.ax_f;axf.clear();axes_style(axf);axf.set_title("Tangentiale Rückstellkraft",loc="left",fontweight="bold",fontsize=12,color=INK,pad=4)
            span=max(p.amplitude,p.length*math.radians(15));ss=np.linspace(-span,span,301)
            # Entire constitutive curve, not a time diagram. Marker is instantaneous.
            axf.plot(ss*100,self.model.force(ss),color=GREEN,lw=2,label=r"$F_\mathrm{rück}=-m\,g\,\sin(s/l)$")
            if self.compare.get():axf.plot(ss*100,-p.D*ss,color=PURPLE,ls="--",lw=1.5,label=r"$F_\mathrm{rück}\approx -m\,g\,s/l$")
            self.force_point,=axf.plot([],[],"o",color=GREEN,ms=6);axf.set(xlabel=r"$s$ / cm",ylabel=r"$F_\mathrm{rück}$ / N",xlim=(-span*105,span*105));axf.xaxis.labelpad=1
            fmax=max(.05,p.D*span*1.15);axf.set_ylim(-fmax,fmax);axf.legend(loc="upper right",fontsize=9,framealpha=.95)
            self._chart_key=key
        if ax.get_xlim()!=(start,stop):ax.set_xlim(start,stop)
        self.time_line.set_data(ts,states["s"]*100)
        self.time_approx.set_data(ts,states["s_h"]*100) if self.compare.get() else self.time_approx.set_data([],[])
        self.time_point.set_data([self.t],[float(m["s"])*100])
        self.force_point.set_data([float(m["s"])*100],[float(m["force"])])
        self.now_label.set(rf"$t$ = {fmt(self.t,2,False)} s   $\varphi$ = {fmt(math.degrees(phi),1,False)}°   $s$ = {fmt(float(m['s'])*100,1,False)} cm   $\hat s$ = {fmt(p.amplitude*100,1,False)} cm")
        if self.theory.get():
            err=100*(p.period/p.period0-1)
            self.theory_label.set(rf"$T_\mathrm{{exakt}}$ = {fmt(p.period,4,False)} s    $T_0=2\pi\sqrt{{l/g}}$ = {fmt(p.period0,4,False)} s    $\Delta T/T_0$ = {fmt(err,2,False)} %"+"\n"+
                                  rf"$D_0=m\,g/l$ = {fmt(p.D,3)} N/m    •    Grenzfall: $\sin\varphi\approx\varphi$ (Bogenmaß)")
        else:self.theory_label.set("Theorie ausgeblendet. Periodendauer mit der Stoppuhr bestimmen.\n"+r"$s=l\,\varphi$ (Bogenmaß)")
        self.canvas_l.draw_idle();self.canvas_r.draw_idle()
    def draw_pendulum(self,p,m):
        ax=self.ax_l;ax.clear();ax.set_aspect("equal",adjustable="box");ax.set_xlim(-1.28,1.28);ax.set_ylim(-1.50,.20);ax.axis("off")
        phi=float(m["phi"]);r=.79
        # pivot at origin, schematic scale l on diagram explicitly labelled
        b=np.array([r*math.sin(phi),-r*math.cos(phi)]);tangent=np.array([math.cos(phi),math.sin(phi)]);out=np.array([math.sin(phi),-math.cos(phi)])
        ax.plot([-.26,.26],[0,0],color=INK,lw=3)
        for z in np.linspace(-.24,.23,8):ax.plot([z,z+.07],[.01,.07],color=MUTED,lw=.8)
        ax.plot([0,0],[0,-r],color=MUTED,ls=":",lw=1.3);ax.text(.085,-r+.10,"Ruhelage",fontsize=10,color=MUTED)
        aa=np.linspace(-p.phi0,p.phi0,121)
        ax.plot(r*np.sin(aa),-r*np.cos(aa),color=MUTED,ls="--",lw=.9)
        arc=np.linspace(0,phi,61)
        ax.plot(.23*np.sin(arc),-.23*np.cos(arc),color=PURPLE,lw=1.7)
        if abs(phi)>.08:ax.text(.28*math.sin(phi/2),-.28*math.cos(phi/2),r"$\varphi$",color=PURPLE,fontsize=11)
        if abs(phi)>.05:ax.plot((r+.06)*np.sin(arc),-(r+.06)*np.cos(arc),color=PURPLE,lw=2);ax.text((r+.12)*math.sin(phi/2),-(r+.12)*math.cos(phi/2),r"$s$",color=PURPLE,fontsize=10)
        if self.compare.get():
            ph=float(m["phi_h"]);bh=[r*math.sin(ph),-r*math.cos(ph)]
            ax.plot([0,bh[0]],[0,bh[1]],color=PURPLE,ls="--",lw=1.4,zorder=1)
            ax.add_patch(Circle(bh,.055,edgecolor=PURPLE,facecolor="none",ls="--",lw=1.4,zorder=2))
        ax.plot([0,b[0]],[0,b[1]],color=INK,lw=2.2);ax.text(b[0]*.52-.07,b[1]*.52,r"$l$",color=INK,fontsize=11)
        ax.add_patch(Circle((0,0),.017,fc=INK,ec=INK,zorder=5))
        ax.add_patch(Circle(b,.052,fc="#68a38b",ec=INK,lw=1.4,zorder=5))
        ax.text(-1.19,.15,r"Schematisch · $s>0$ nach rechts",fontsize=10,color=MUTED,va="top")
        # same visual force scale for ALL force vectors, normalized to worst possible tension at max release angle
        maxT=p.mass*G*(3-2*math.cos(p.phi0));fs=.37/max(maxT,p.mass*G)
        g=np.array([0.,-p.mass*G]);ft=tangent*float(m["force"]);frad=out*float(m["radial_g"]);tens=-out*float(m["tension"])
        def arrow(d,c,lw=2,ls="-"):
            if np.linalg.norm(d)>1e-8:
                ax.add_patch(FancyArrowPatch(b,b+fs*d,arrowstyle="-|>",mutation_scale=12,color=c,lw=lw,ls=ls,shrinkA=0,shrinkB=0,zorder=6))
        if self.forces.get():
            arrow(g,RED);arrow(ft,GREEN);arrow(frad,MUTED,1.6)
            a1=b+fs*ft;a2=b+fs*frad;a3=b+fs*g
            ax.plot([a1[0],a3[0]],[a1[1],a3[1]],color=MUTED,lw=.8,ls=":",zorder=4)
            ax.plot([a2[0],a3[0]],[a2[1],a3[1]],color=MUTED,lw=.8,ls=":",zorder=4)
            ax.text(-1.20,-1.23,r"$F_\mathrm{G}=$"+fmt_plot(p.mass*G,2)+" N (Gewicht)",color=RED,fontsize=10,va="top")
            ax.text(.08,-1.23,r"$F_\mathrm{rück}=$"+fmt_plot(float(m["force"]),2)+" N (tang.)",color=GREEN,fontsize=10,va="top")
            ax.text(-1.20,-1.35,r"$F_\mathrm{G,r}=$"+fmt_plot(float(m["radial_g"]),2)+" N (radial)",color=MUTED,fontsize=10,va="top")
        if self.tension.get():
            arrow(tens,BLUE,2.1,ls="--")
            ax.text(.08,-1.35,r"$F_\mathrm{F}=$"+fmt_plot(float(m["tension"]),2)+" N (Faden)",color=BLUE,fontsize=10,va="top")
    def close(self):
        self.closing=True
        if self.job is not None:
            try:self.root.after_cancel(self.job)
            except Exception:pass
        self.root.destroy()

class Tests(unittest.TestCase):
    def test_limit_period(self):
        for l in (.2,1.,2.):
            p=Params(l,.25,0)
            self.assertAlmostEqual(p.period,2*math.pi*math.sqrt(l/G),places=12)
            self.assertAlmostEqual(p.D,p.mass*G/l,places=12)
    def test_amplitude_period(self):
        vals=[Params(1,.25,a).period for a in (0,5,20,45,85)]
        self.assertTrue(all(b>a for a,b in zip(vals,vals[1:])))
        self.assertAlmostEqual(Params(1,.25,60).period/Params(1,.25,0).period,1.0731820071493644,places=10)
    def test_length_mass_scaling(self):
        self.assertAlmostEqual(Params(2,.1,45).period/Params(.5,.6,45).period,2.,places=12)
        self.assertAlmostEqual(Params(1,.1,45).period,Params(1,.6,45).period,places=12)
    def test_initial_and_turning(self):
        for l,a in ((.2,0),(1,5),(2,45),(.2,85)):
            p=Params(l,.25,a);model=Exact(p);z=model.state(np.linspace(0,p.period,5))
            np.testing.assert_allclose(z["phi"],[p.phi0,0,-p.phi0,0,p.phi0],atol=2e-10)
            self.assertAlmostEqual(float(z["v"][0]),0,places=12)
            self.assertLess(model.closure_error,1e-10)
    def test_forces_energy(self):
        for p in (Params(.2,.6,85),DEFAULT,Params(2,.1,10)):
            mod=Exact(p);z=mod.state(np.linspace(0,5.123*p.period,12000))
            np.testing.assert_allclose(z["force"],p.mass*z["a"],atol=1e-12)
            np.testing.assert_allclose(z["force"],mod.force(z["s"]),atol=1e-12)
            np.testing.assert_allclose(z["Ekin"]+z["Epot"],p.mass*G*p.length*(1-math.cos(p.phi0)),rtol=4e-6,atol=1e-8)
            self.assertTrue(np.all(z["tension"]>0))
            np.testing.assert_allclose(z["tension"]-z["radial_g"],p.mass*p.length*z["phidot"]**2,atol=1e-12)
    def test_small_angle(self):
        p=Params(1,.25,1);z=Exact(p).state(np.linspace(0,5*p.period,1000))
        self.assertLess(np.max(np.abs(z["s"]-z["s_h"]))/p.amplitude,.001)
    def test_force_slope_and_sign(self):
        p=DEFAULT;model=Exact(p)
        d=1e-5;self.assertAlmostEqual(float((model.force(d)-model.force(-d))/(2*d)),-p.D,places=8)
        self.assertLess(float(model.force(.3)),0)
        self.assertGreater(float(model.force(-.3)),0)
    def test_stopwatch(self):
        w=Stopwatch();w.start(1);w.synchronize(3.2);w.stop(4);w.synchronize(8)
        self.assertAlmostEqual(w.elapsed,3);w.start(8);w.stop(9.4);self.assertAlmostEqual(w.elapsed,4.4)
        w.reset(9.4);self.assertEqual(w.elapsed,0)
    def test_invalid_params(self):
        for args in ((.19,.25,45),(1,.61,45),(1,.25,90),(math.nan,.25,1)):
            with self.assertRaises(ValueError):Params(*args)
        self.assertEqual(parse("1,20"),1.2)
        with self.assertRaises(ValueError):parse("nan")
        self.assertEqual(fmt(1.25,2),"1,25")
        self.assertEqual(fmt(1e-5),"1 · 10⁻⁵")

def main():
    if "--test" in sys.argv:
        suite=unittest.defaultTestLoader.loadTestsFromTestCase(Tests)
        result=unittest.TextTestRunner(verbosity=2).run(suite)
        raise SystemExit(0 if result.wasSuccessful() else 1)
    import tkinter as tk
    root=tk.Tk();App(root);root.mainloop()
if __name__=="__main__":main()
