#!/usr/bin/env python3
"""09 – Gedämpfte Schwingungen | Physik Kursstufe JG1/JG2.
Python 3, NumPy, Matplotlib, Tkinter. Start: python 09_Gedaempfte_Schwingungen.py
Selbsttest ohne Fenster: python 09_Gedaempfte_Schwingungen.py --test

Vergleich am horizontalen idealen Federschwinger. Start: s = ŝ > 0, v = 0.
Trockenreibung: ein konstanter Betrag beim Gleiten; Haftgrenze gleich Gleitreibungsbetrag.
Bei viskoser Dämpfung gilt F_R = -k v. Alle Modelle nutzen dieselbe Masse/Richtgröße.
Keine numerische Integration: abschnittsweise exakte Lösungen.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import math
import sys
import time
import unittest
import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, MaxNLocator
from matplotlib.patches import Rectangle, FancyArrowPatch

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
    for preferred in ("Arial","DejaVu Sans","Liberation Sans"):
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


INK="#253946"; NAVY="#193c58"; BLUE="#1759a7"; GREEN="#16805d"; RED="#b6383d"
PURPLE="#805ca4"; MUTED="#536477"; GRID="#dce4ec"; BG="#f2f6f9"; WHITE="#ffffff"
BORDER="#d4dfe8"; DRY="#b6383d"; VISC="#1759a7"; IDEAL="#7d8992"

def fmt(v, n=3):
    v=float(v)
    if not math.isfinite(v): return "—"
    if abs(v)<.5*10**(-n): v=0
    return (f"{v:.{n}f}".rstrip("0").rstrip(".") if n else f"{v:.0f}").replace(".",",").replace("-","−")

LIMITS={"m":(.10,.60,.01), "D":(5.,30.,.5), "amp":(0.,15.,.5), "F":(0.,1.5,.025),"k":(0.,10.,.025)}
@dataclass(frozen=True)
class Params:
    m:float=.25
    D:float=12.
    amp:float=8. # cm
    F:float=.075 # N
    k:float=.35 # kg/s
    def __post_init__(self):
        for key,(a,b,_) in LIMITS.items():
            value=getattr(self,key)
            if not math.isfinite(value) or not a<=value<=b:
                raise ValueError(f"{key}: {fmt(a)} bis {fmt(b)}")
    @property
    def x0(self): return self.amp/100.
    @property
    def w0(self): return math.sqrt(self.D/self.m)
    @property
    def T0(self): return 2*math.pi/self.w0
    @property
    def delta(self): return self.k/(2*self.m)
    @property
    def kcrit(self): return 2*math.sqrt(self.m*self.D)
    @property
    def q(self): return self.F/self.D
    @property
    def E0(self): return .5*self.D*self.x0**2
    @property
    def regime(self):
        if math.isclose(self.k,self.kcrit,rel_tol=1e-10): return "Aperiodischer Grenzfall"
        return "Schwingfall" if self.k<self.kcrit else "Kriechfall"

DEFAULT=Params()
def undamped(p,t):
    t=np.asarray(t,dtype=float);return p.x0*np.cos(p.w0*t), -p.x0*p.w0*np.sin(p.w0*t)

def viscous(p,t):
    t=np.asarray(t,dtype=float);d=p.delta; w=p.w0; x=p.x0
    diff=w*w-d*d
    if abs(diff)<1e-10*w*w:
        ex=np.exp(-d*t)
        return x*(1+d*t)*ex, -x*d*d*t*ex
    if diff>0:
        b=math.sqrt(diff); z=b*t
        ss=t*np.sinc(z/math.pi)
        ex=np.exp(-d*t)
        return x*ex*(np.cos(z)+d*ss), -x*w*w*ex*ss
    b=math.sqrt(-diff)
    # Avoid overflow/cancellation in cosh/sinh at long t and high damping.
    r1=-w*w/(d+b);r2=-d-b
    e1=np.exp(r1*t)
    shift=np.expm1((r2-r1)*t)
    ss=-e1*shift/(2*b)
    return x*(e1-r1*ss), -x*w*w*ss

def dry(p,t):
    """Piecewise solution, no accumulated integration error.
    Start at x0 >= 0; each half-period ends with x_{j+1}=2 q sign(x_j)-x_j.
    If |D x_j| <= F, static friction balances the spring and the cart stays there."""
    tt=np.asarray(t,dtype=float)
    if p.F==0 or p.q<1e-15:return undamped(p,tt)
    q=p.q; h=p.T0/2
    # Number of moving half-periods until |x_j| <= q:
    # amplitudes of alternating turns decrease by 2 q, final rest may have same sign.
    x0=p.x0
    if x0<=q+1e-14:return np.full_like(tt,x0),np.zeros_like(tt)
    nstop=max(1,int(math.ceil((x0-q)/(2*q)-1e-12)))
    duration=nstop*h
    jj=np.minimum(np.floor(tt/h).astype(np.int64),nstop-1)
    signs=np.where(jj%2==0,1.,-1.)
    xs=signs*(x0-2*q*jj)
    c=signs*q
    u=np.minimum(tt-jj*h,h)
    phase=p.w0*u
    pos=c+(xs-c)*np.cos(phase)
    vel=-p.w0*(xs-c)*np.sin(phase)
    rest=(-1. if nstop%2 else 1.)*(x0-2*q*nstop)
    return np.where(tt>=duration-1e-12,rest,pos), np.where(tt>=duration-1e-12,0.,vel)

def dry_stopped(p,t):
    if p.F==0 or p.q<1e-15:return p.x0==0
    n=max(0,int(math.ceil((p.x0-p.q)/(2*p.q)-1e-12)))
    return t>=n*p.T0/2-1e-12

def dry_contact_force(p,s,v,t):
    # At exact moving turns velocity is zero; acceleration sets the future direction.
    if dry_stopped(p,t):return p.D*s
    if abs(v)<1e-11:return math.copysign(p.F,s) if p.F else 0.
    return -math.copysign(p.F,v)

def energy(p,s,v):return .5*p.D*s*s+.5*p.m*v*v

def dry_turns(p,t):
    j=np.arange(int(t/(p.T0/2)+1e-10)+1)
    if p.F and p.q>=1e-15:
        n=max(0,int(math.ceil((p.x0-p.q)/(2*p.q)-1e-12)))
        j=j[j<=n]
    return j*p.T0/2, (-1.)**j*(p.x0-2*p.q*j)

def dry_linear_envelope(p,t):
    # Relation valid for alternating extreme points, not a strict curve bound.
    # Do not extend through the last non-alternating or stuck turn.
    return np.maximum(0,p.x0-4*p.q*np.asarray(t)/p.T0)

def visc_envelope(p,t):
    """Exact exponential bound (upper/lower amplitude for phase-shifted solution)."""
    if p.k>=p.kcrit:return None
    b=math.sqrt(p.w0*p.w0-p.delta*p.delta)
    return p.x0*p.w0/b*np.exp(-p.delta*np.asarray(t))

class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.tk,self.ttk=tk,ttk;self.root=root
        setup_math_typography(root)
        self.p=DEFAULT;self.t=0.;self.running=False;self.last=None;self.guard=False
        self.tempo=1.;self.win=6.;self.after_id=None;self.closed=False
        self.vars={};self.scales={};self.entries={}
        self.status=tk.StringVar(value="Startauslenkung positiv, Anfangsgeschwindigkeit null.")
        self.runtext=tk.StringVar(value="Start")
        self.show_ideal=tk.BooleanVar(value=True);self.show_hulls=tk.BooleanVar(value=True);self.show_forces=tk.BooleanVar(value=True)
        self.show_dry=tk.BooleanVar(value=True);self.show_visc=tk.BooleanVar(value=True)
        self.live=tk.StringVar();self.info=tk.StringVar();self.window_text=tk.StringVar(value="6")
        self.tempon=tk.StringVar(value="1"); self.launchstyle()
        sw,sh=root.winfo_screenwidth(),root.winfo_screenheight()
        root.title("09 – Gedämpfte Schwingungen | Physik Kursstufe JG1/JG2")
        root.geometry(f"{min(1326,sw-32)}x{min(722,sh-40)}")
        root.minsize(980,650);root.configure(bg=BG)
        root.columnconfigure(0,weight=1);root.rowconfigure(1,weight=1)
        header=tk.Frame(root,bg='#f5f7fa',padx=12,pady=4);header.grid(row=0,column=0,sticky='ew')
        tk.Label(header,text="09 – Gedämpfte Schwingungen",font=(UI_FONT,19,"bold"),bg='#f5f7fa',fg='#203248').pack(anchor='w')
        tk.Label(header,text="Kursstufe JG1/JG2 · Vergleich konstanter und geschwindigkeitsproportionaler Reibung",font=(UI_FONT,10),bg='#f5f7fa',fg='#536477').pack(anchor='w')
        body=ttk.Frame(root,padding=(7,3));body.grid(row=1,column=0,sticky='nsew');body.columnconfigure(1,weight=1);body.rowconfigure(0,weight=1)
        ctl=ttk.Frame(body);ctl.grid(row=0,column=0,sticky='nsw',padx=(0,7));ctl.columnconfigure(0,weight=1)
        pbox=ttk.LabelFrame(ctl,text="Versuchsparameter",padding=3);pbox.grid(row=0,column=0,sticky='ew',pady=(0,2));pbox.columnconfigure(1,weight=1,minsize=85)
        labels={"m":r"$m$ / kg","D":r"$D$ / N/m","amp":r"$\hat{s}$ / cm","F":r"$F_0$ / N","k":r"$k$ / kg/s"}
        for row,key in enumerate(LIMITS):
            a,b,step=LIMITS[key]
            MathLabel(pbox,text=labels[key],style='Card.TLabel',size=10).grid(row=row,column=0,sticky='w',pady=0)
            v=tk.StringVar(value=fmt(getattr(self.p,key)));self.vars[key]=v
            sc=ttk.Scale(pbox,from_=a,to=b,command=lambda x,q=key:self.slider(q,x));sc.grid(row=row,column=1,sticky='ew',padx=4,pady=0);self.scales[key]=sc
            e=ttk.Entry(pbox,textvariable=v,justify='right',width=9);e.grid(row=row,column=2,pady=0)
            self.entries[key]=e;e.bind("<Return>",lambda ev,q=key:self.commit(q));e.bind("<FocusOut>",lambda ev,q=key:self.commit(q))
        MathLabel(pbox,text=r"$F_0$: Gleit- und Haftreibungsgrenze"+"\n"+r"$F_{\mathrm{R}}=-F_0\,\mathrm{sgn}(v)$;  $F_{\mathrm{R}}=-kv$",style='Muted.TLabel',size=10,color=MUTED).grid(row=5,column=0,columnspan=3,sticky='w',pady=(2,2))
        self.critical=ttk.Button(pbox,text="Aperiodischer Grenzfall",command=self.setcritical);self.critical.grid(row=6,column=0,columnspan=3,sticky='ew')
        anim=ttk.LabelFrame(ctl,text="Zeit und Darstellung",padding=3);anim.grid(row=1,column=0,sticky='ew',pady=(0,2));anim.columnconfigure(1,weight=1)
        ttk.Label(anim,text="Tempo / ×",style='Card.TLabel').grid(row=0,column=0,sticky='w')
        self.speed=ttk.Scale(anim,from_=.1,to=2.,command=self.settempo);self.speed.grid(row=0,column=1,sticky='ew',padx=4)
        te=ttk.Entry(anim,textvariable=self.tempon,width=8,justify='right');te.grid(row=0,column=2);te.bind("<Return>",self.committempo);te.bind("<FocusOut>",self.committempo)
        ttk.Label(anim,text="Zeitfenster / s",style='Card.TLabel').grid(row=1,column=0,sticky='w',pady=1)
        wbox=ttk.Combobox(anim,state='readonly',values=["3","6","10","20"],textvariable=self.window_text,width=8)
        wbox.grid(row=1,column=1,columnspan=2,sticky='ew',pady=1);wbox.bind("<<ComboboxSelected>>",self.windowchange)
        # Paired controls fit one row; their scope is only the displacement plot.
        curves=ttk.Frame(anim,style='Card.TFrame');curves.grid(row=2,column=0,columnspan=3,sticky='w')
        MathLabel(curves,text=r"$s$-$t$-Kurven:",style='Card.TLabel',size=10).pack(side='left',padx=(0,5))
        self.dry_check=ttk.Checkbutton(curves,text="Konstant",variable=self.show_dry,command=self.render);self.dry_check.pack(side='left',padx=(0,5))
        self.visc_check=ttk.Checkbutton(curves,text="Viskos",variable=self.show_visc,command=self.render);self.visc_check.pack(side='left')
        opts=ttk.Frame(anim,style='Card.TFrame');opts.grid(row=3,column=0,columnspan=3,sticky='w')
        ttk.Checkbutton(opts,text="Ungedämpfte Referenz",variable=self.show_ideal,command=self.render).pack(side='left',padx=(0,5))
        ttk.Checkbutton(opts,text="Kraftpfeile",variable=self.show_forces,command=self.render).pack(side='left')
        ttk.Checkbutton(anim,text="Amplitudenverläufe / Umkehrpunkte",variable=self.show_hulls,command=self.render).grid(row=4,column=0,columnspan=3,sticky='w')
        btns=ttk.Frame(anim);btns.grid(row=5,column=0,columnspan=3,sticky='ew',pady=(3,0))
        for i in range(3):btns.columnconfigure(i,weight=1)
        self.play=ttk.Button(btns,textvariable=self.runtext,command=self.toggle,style='Primary.TButton');self.play.grid(row=0,column=0,sticky='ew',padx=(0,3))
        self.rewind_btn=ttk.Button(btns,text="Anfang",command=self.rewind);self.rewind_btn.grid(row=0,column=1,sticky='ew',padx=3)
        self.reset_btn=ttk.Button(btns,text="Startwerte",command=self.reset);self.reset_btn.grid(row=0,column=2,sticky='ew',padx=(3,0))
        result=ttk.LabelFrame(ctl,text="Physikalische Größen",padding=3);result.grid(row=2,column=0,sticky='ew')
        self.info_label=MathLabel(result,textvariable=self.info,style='Card.TLabel',size=10);self.info_label.grid(sticky='w')
        ttk.Separator(result).grid(sticky='ew',pady=2)
        self.live_label=MathLabel(result,textvariable=self.live,style='Card.TLabel',size=10);self.live_label.grid(sticky='w')
        plot=ttk.LabelFrame(body,text="Vergleich der Bewegungen",padding=3);plot.grid(row=0,column=1,sticky='nsew');plot.rowconfigure(0,weight=1);plot.columnconfigure(0,weight=1)
        self.fig=Figure(figsize=(9,6.2),dpi=100,facecolor=WHITE)
        gs=self.fig.add_gridspec(3,1,height_ratios=[.95,1.3,1.14],left=.135,right=.94,top=.965,bottom=.12,hspace=.48)
        self.track=self.fig.add_subplot(gs[0]);self.ax=self.fig.add_subplot(gs[1]);self.en=self.fig.add_subplot(gs[2])
        self.canvas=FigureCanvasTkAgg(self.fig,master=plot);self.canvas.get_tk_widget().grid(row=0,column=0,sticky='nsew')
        ttk.Label(root,textvariable=self.status,style='Status.TLabel',padding=(10,2)).grid(row=2,column=0,sticky='ew')
        self.sync();self.render();self.after_id=root.after(40,self.tick);root.protocol("WM_DELETE_WINDOW",self.close)
    def launchstyle(self):
        style=self.ttk.Style(self.root);style.theme_use('clam')
        style.configure('.',font=(UI_FONT,10),background=BG,foreground=INK)
        style.configure('Card.TFrame',background=WHITE);style.configure('Card.TLabel',background=WHITE);style.configure('Muted.TLabel',background=WHITE,foreground=MUTED,font=(UI_FONT,10))
        style.configure('TLabelframe',background=WHITE,bordercolor=BORDER,relief='solid',borderwidth=1)
        style.configure('TLabelframe.Label',background=WHITE,foreground=NAVY,font=(UI_FONT,12,'bold'))
        style.configure('TButton',padding=(5,2),background='#eef4f8');style.map('TButton',background=[('active','#dcebf4')])
        style.configure('Primary.TButton',background=NAVY,foreground=WHITE);style.map('Primary.TButton',background=[('active',BLUE)])
        style.configure('TCheckbutton',background=WHITE);style.configure('Status.TLabel',background='#e6eef4',foreground=MUTED,font=(UI_FONT,10))
    def sync(self):
        self.guard=True
        for key in LIMITS:
            value=getattr(self.p,key);self.vars[key].set(fmt(value,6));self.scales[key].set(value)
        self.tempon.set(fmt(self.tempo,2));self.speed.set(self.tempo);self.window_text.set(fmt(self.win,0))
        self.guard=False
    def change(self,key,value):
        if abs(getattr(self.p,key)-value)<1e-12:return
        try:new=replace(self.p,**{key:value})
        except (ValueError,TypeError):
            a,b,_=LIMITS[key];self.vars[key].set(fmt(getattr(self.p,key),6));self.status.set(f"Ungültiger Wert. Erlaubt: {fmt(a)} bis {fmt(b)}.");return
        self.p=new;self.rewind("Parameter geändert: Vergleich startet wieder am Anfang.");self.sync()
    def slider(self,key,value):
        if self.guard:return
        lo,hi,step=LIMITS[key];v=round((float(value)-lo)/step)*step+lo;self.change(key,min(hi,max(lo,round(v,8))))
    def commit(self,key):
        if self.guard:return
        try:
            v=float(self.vars[key].get().replace(",",".").replace("−","-"))
            # Preserve exact kcrit when the rounded visible representation is committed unchanged.
            if self.vars[key].get()==fmt(getattr(self.p,key),6):return
            self.change(key,v)
        except (ValueError,TypeError):
            self.vars[key].set(fmt(getattr(self.p,key),6));self.status.set("Bitte eine gültige Zahl eingeben.")
    def setcritical(self):self.change("k",self.p.kcrit)
    def settempo(self,v):
        if self.guard:return
        self.tempo=round(float(v)*20)/20;self.tempon.set(fmt(self.tempo,2));self.last=time.monotonic() if self.running else None
    def committempo(self,ev=None):
        if self.guard:return
        try:
            v=float(self.tempon.get().replace(",","."))
            if not math.isfinite(v) or not .1<=v<=2:raise ValueError
            self.tempo=v;self.sync();self.last=time.monotonic() if self.running else None
        except ValueError:self.tempon.set(fmt(self.tempo,2));self.status.set("Tempo: 0,1 bis 2.")
    def windowchange(self,ev=None):
        self.win=float(self.window_text.get());self.rewind("Zeitfenster geändert.")
    def rewind(self,notice="Zeit auf null gesetzt."):
        self.running=False;self.runtext.set("Start");self.t=0.;self.last=None;self.status.set(notice);self.render()
    def reset(self):
        self.p=DEFAULT;self.win=6.;self.tempo=1.;self.show_hulls.set(True);self.show_ideal.set(True);self.show_forces.set(True);self.show_dry.set(True);self.show_visc.set(True);self.sync();self.rewind("Startwerte wiederhergestellt.")
    def toggle(self):
        if self.running:
            self.running=False;self.runtext.set("Fortsetzen");self.last=None;self.status.set("Pause.")
        else:
            if self.t>=self.win-1e-12:self.t=0.
            self.running=True;self.last=time.monotonic();self.runtext.set("Pause");self.status.set("Bewegung läuft.")
            self.render()
    def tick(self):
        if self.closed:return
        if self.running:
            now=time.monotonic();self.t=min(self.win,self.t+(now-self.last)*self.tempo);self.last=now
            if self.t>=self.win-1e-12:
                self.running=False;self.runtext.set("Neu starten");self.status.set("Zeitfenster erreicht. Neu starten oder Zeitfenster ändern.")
            self.render(synchronous=True)
        if not self.closed:self.after_id=self.root.after(45,self.tick)
    def close(self):
        self.closed=True
        if self.after_id is not None:self.root.after_cancel(self.after_id)
        self.root.destroy()
    def draw_track(self,p,sd,vd,sv,vv):
        a=self.track
        if not hasattr(self,'tracks'):
            a.clear();a.set_xlim(-.60,.60);a.set_ylim(-.9,1.2);a.axis('off');self.tracks=[]
            for y,col,title in [(.59,DRY,"Konstante Reibung"),(-.43,VISC,"Viskose Reibung")]:
                a.text(-.58,y+.27,title,fontsize=10,color=col,fontweight='normal',ha='left')
                a.plot([-.47,.40],[y-.15,y-.15],color=INK,lw=.9)
                a.plot([-.47,-.47],[y-.13,y+.20],color=INK,lw=3)
                a.plot([0,0],[y-.22,y+.18],color=MUTED,linestyle='--',lw=.8)
                spring,=a.plot([],[],color=MUTED,lw=1.3)
                cart=Rectangle((-.037,y-.095),.074,.19,facecolor=col,edgecolor=INK,linewidth=.7,alpha=.84,zorder=3);a.add_patch(cart)
                arrows=[]
                for dy,c in [(.145,GREEN),(-.18,PURPLE)]:
                    arrow=FancyArrowPatch((0,y+dy),(.1,y+dy),arrowstyle='-|>',mutation_scale=9,color=c,lw=1.3);a.add_patch(arrow);arrows.append(arrow)
                reading=a.text(.58,y+.08,"",ha='right',va='center',fontsize=10,color=col)
                self.tracks.append((y,spring,cart,arrows,reading))
            a.text(.57,1.13,r"Ruhelage  $s=0$",fontsize=10,color=MUTED,ha='right',va='top')
            self.force_labels=[a.text(-.58,-.86,"Federkraft",color=GREEN,fontsize=10,ha='left'),a.text(-.37,-.86,"Reibungskraft",color=PURPLE,fontsize=10,ha='left')]
            a.text(.58,-.86,r"$s>0$ nach rechts",fontsize=10,color=MUTED,ha='right')
        for (y,spring,cart,arrows,reading), (s,v,fr) in zip(self.tracks,[(sd,vd,dry_contact_force(p,sd,vd,self.t)),(sv,vv,-p.k*vv)]):
            x=np.linspace(-.46,s-.037,170);zz=np.linspace(0,1,len(x))
            wig=.065*np.sin(zz*2*np.pi*12);wig[:3]=0;wig[-3:]=0
            spring.set_data(x,y+wig);cart.set_x(s-.037)
            fs=-p.D*s;scale=max(p.D*p.x0,p.F,p.k*p.x0*p.w0,.15)
            for arrow,(f,dy) in zip(arrows,[(fs,.145),(fr,-.18)]):
                anchor=(s,y+dy)
                arrow.set_positions(anchor,(s+.18*f/scale,y+dy))
                arrow.set_visible(self.show_forces.get() and abs(f)>1e-7)
            reading.set_text(f"$s$ = {fmt(s*100,2)} cm")
        for label in self.force_labels:label.set_visible(self.show_forces.get())
    def axisstyle(self,a,ylabel,ymax=None):
        a.set_xlim(0,self.win)
        a.grid(True,color=GRID,linewidth=.7);a.spines[['top','right']].set_visible(False)
        a.tick_params(labelsize=10,colors=INK,pad=2)
        a.xaxis.set_major_locator(MaxNLocator(7));a.yaxis.set_major_locator(MaxNLocator(5))
        a.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)))
        a.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,4)))
        a.set_ylabel(ylabel,fontsize=10,color=INK,labelpad=5)
        a.set_xlabel(r'$t$ / s',fontsize=10,color=INK,labelpad=2)
    def render(self,synchronous=False):
        if not hasattr(self,'fig') or self.closed:return
        p=self.p
        ts=np.linspace(0,self.t,max(2,int(self.t*170)+1))
        sd,vd=dry(p,ts);sv,vv=viscous(p,ts);si,vi=undamped(p,ts)
        self.draw_track(p,float(sd[-1]),float(vd[-1]),float(sv[-1]),float(vv[-1]))
        key=(p,self.win,self.show_ideal.get(),self.show_hulls.get(),self.show_dry.get(),self.show_visc.get())
        if key!=getattr(self,'plotkey',None):
            self.plotkey=key;self.ax.clear();self.en.clear();self.lines={};self.turnpoints=None
            def line(key,a,**kw):
                self.lines[key],=a.plot([],[],**kw)
            if self.show_ideal.get():
                line('si',self.ax,color=IDEAL,lw=1,ls=':',label="Ungedämpft")
                line('ei',self.en,color=IDEAL,lw=1,ls=':',label='Ungedämpft')
            if self.show_dry.get():line('sd',self.ax,color=DRY,lw=1.7,label='Konstante Reibung')
            if self.show_visc.get():line('sv',self.ax,color=VISC,lw=1.7,label='Viskose Reibung')
            line('ed',self.en,color=DRY,lw=1.7,label='Konstante Reibung')
            line('ev',self.en,color=VISC,lw=1.7,label='Viskose Reibung')
            if self.show_hulls.get():
                if self.show_dry.get():self.turnpoints=self.ax.scatter([],[],color=DRY,s=11,zorder=5,label='Umkehrpunkte')
                if self.show_dry.get() and p.F>0:
                    line('lo+',self.ax,color=DRY,ls='--',alpha=.6,lw=.9,label='Linearer Trend')
                    line('lo-',self.ax,color=DRY,ls='--',alpha=.6,lw=.9)
                if self.show_visc.get() and p.k>0 and p.regime=="Schwingfall":
                    line('hi+',self.ax,color=VISC,ls='--',alpha=.65,lw=.9,label='Exponentielle Hülle')
                    line('hi-',self.ax,color=VISC,ls='--',alpha=.65,lw=.9)
            self.axisstyle(self.ax,r'$s$ / cm');self.ax.set_ylim(-max(1,p.amp*1.17),max(1,p.amp*1.17))
            self.axisstyle(self.en,r'$E_{\mathrm{mech}}$ / J');self.en.set_ylim(-max(.00001,p.E0*.025),max(.01,p.E0*1.18))
            if self.ax.get_legend_handles_labels()[0]:self.ax.legend(loc='lower center',bbox_to_anchor=(.5,1.005),fontsize=9,framealpha=.86,ncol=3,borderpad=.25,columnspacing=.6,handlelength=1.3)
            self.en.legend(loc='upper right',fontsize=9,framealpha=.86,ncol=3,borderpad=.25,columnspacing=.65,handlelength=1.3)
        for k,y in [('si',si*100),('ei',np.full_like(ts,p.E0)),('sd',sd*100),('sv',sv*100),('ed',energy(p,sd,vd)),('ev',energy(p,sv,vv))]:
            if k in self.lines:self.lines[k].set_data(ts,y)
        if self.show_hulls.get():
            turns,xs=dry_turns(p,self.t)
            if self.turnpoints is not None:self.turnpoints.set_offsets(np.column_stack((turns,xs*100)))
            limited=ts[dry_linear_envelope(p,ts)>1e-12] if p.amp else np.array([])
            if p.q>=1e-15:
                stop=max(0,math.ceil((p.x0-p.q)/(2*p.q)-1e-12))*p.T0/2
                limited=limited[limited<=stop+1e-12]
            if 'lo+' in self.lines:
                ll=dry_linear_envelope(p,limited)*100
                # Empty series at zero amplitude kept at the origin for the progressive display.
                if not limited.size:limited=np.array([0.]);ll=np.array([0.])
                self.lines['lo+'].set_data(limited,ll);self.lines['lo-'].set_data(limited,-ll)
            if 'hi+' in self.lines:
                hh=visc_envelope(p,ts)*100
                self.lines['hi+'].set_data(ts,hh);self.lines['hi-'].set_data(ts,-hh)
        self.info.set(
            r"$T_0$ = "+fmt(p.T0)+" s  ·  "+r"$\delta$ = "+fmt(p.delta)+" 1/s\n"+
            r"$s_{\mathrm{R}}=F_0/D$ = "+fmt(p.q*100)+" cm  ·  "+r"$2s_{\mathrm{R}}$ = "+fmt(2*p.q*100)+" cm\n"+
            r"$k_{\mathrm{krit}}$ = "+fmt(p.kcrit)+" kg/s\n"+
            p.regime+
            (" · "+r"$T$ = "+fmt(2*math.pi/math.sqrt(p.w0**2-p.delta**2))+" s" if p.regime=="Schwingfall" else " · keine Periode"))
        self.live.set(f"$t$ = {fmt(self.t,2)} s  ·  "+
             ("Konstant: Haftung" if dry_stopped(p,self.t) else "Konstant: Gleiten / Umkehr")+"\n"+
             r"$E_{\mathrm{konst}}$ = "+fmt(energy(p,sd[-1],vd[-1]),4)+" J  ·  "+r"$E_{\mathrm{visk}}$ = "+fmt(energy(p,sv[-1],vv[-1]),4)+" J")
        if synchronous:self.canvas.draw()
        else:self.canvas.draw_idle()

def launch():
    import tkinter as tk
    root=tk.Tk();App(root);root.mainloop()

class ModelTests(unittest.TestCase):
    def test_initial(self):
        for fn in (dry,viscous,undamped):
            for p in (DEFAULT,replace(DEFAULT,F=1.5,k=10.),replace(DEFAULT,amp=0)):
                x,v=fn(p,np.array([0.])); self.assertAlmostEqual(float(x[0]),p.x0);self.assertAlmostEqual(float(v[0]),0.)
    def test_undamped_equivalence(self):
        p=replace(DEFAULT,F=0,k=0); t=np.linspace(0,20,1500)
        for actual in (dry(p,t),viscous(p,t)):
            np.testing.assert_allclose(actual,undamped(p,t),atol=1e-12)
    def test_dry_first_turns(self):
        p=DEFAULT; t=p.T0/2*np.arange(4);x,v=dry(p,t)
        np.testing.assert_allclose(x,(-1.)**np.arange(4)*(p.x0-2*p.q*np.arange(4)),atol=1e-12);np.testing.assert_allclose(v,0.,atol=1e-12)
    def test_dry_stiction(self):
        for p in (replace(DEFAULT,F=1.5),replace(DEFAULT,amp=1,F=.16),replace(DEFAULT,amp=6,F=.3),DEFAULT):
            s,v=dry(p,100.); self.assertLessEqual(abs(float(s))*p.D,p.F+1e-10);self.assertAlmostEqual(float(v),0);self.assertTrue(dry_stopped(p,100))
            self.assertAlmostEqual(dry_contact_force(p,s,v,100),p.D*s)
    def test_dry_transition_continuity(self):
        p=DEFAULT
        for n in range(1,8):
            t=n*p.T0/2;x,v=dry(p,np.array([t-1e-7,t,t+1e-7]))
            self.assertLess(np.ptp(x),1e-8);self.assertLess(np.ptp(v),1e-6)
    def test_dry_force_law(self):
        p=DEFAULT
        for t in (.1,.3,.6,1.4):
            h=1e-6;x,v=dry(p,t);aa=(dry(p,t+h)[1]-dry(p,t-h)[1])/(2*h)
            self.assertAlmostEqual(float(p.m*aa),float(-p.D*x-p.F*np.sign(v)),places=7)
    def test_viscous_force_law(self):
        for k in (0.,.35,DEFAULT.kcrit,4.,10.):
            p=replace(DEFAULT,k=k)
            for t in (.1,.5,2.):
                h=1e-6;x,v=viscous(p,t);aa=(viscous(p,t+h)[1]-viscous(p,t-h)[1])/(2*h)
                self.assertAlmostEqual(float(p.m*aa),float(-p.D*x-p.k*v),places=7)
    def test_critical(self):
        p=replace(DEFAULT,k=DEFAULT.kcrit);t=np.linspace(0,10,501);x,v=viscous(p,t)
        self.assertEqual(p.regime,"Aperiodischer Grenzfall"); np.testing.assert_allclose(x,p.x0*(1+p.w0*t)*np.exp(-p.w0*t),atol=1e-12);self.assertTrue(np.all(v<=1e-14))
    def test_near_critical(self):
        t=np.linspace(0,20,401);p=replace(DEFAULT,k=DEFAULT.kcrit);xc,vc=viscous(p,t)
        for off in (-1e-7,1e-7,-1e-12,1e-12):
            x,v=viscous(replace(p,k=p.k+off),t);np.testing.assert_allclose(x,xc,atol=5e-8);np.testing.assert_allclose(v,vc,atol=5e-8)
    def test_overdamped(self):
        p=replace(DEFAULT,k=10);t=np.linspace(0,500,2001);x,v=viscous(p,t);self.assertEqual(p.regime,"Kriechfall");self.assertTrue(np.all(x>=0));self.assertTrue(np.all(v<=1e-14));self.assertTrue(np.all(np.isfinite(x)))
    def test_energy_monotonic(self):
        t=np.linspace(0,20,10001)
        for p in (DEFAULT,replace(DEFAULT,F=0,k=0),replace(DEFAULT,k=10,F=1.5),replace(DEFAULT,k=DEFAULT.kcrit),replace(DEFAULT,F=.9)):
            for fn in (dry,viscous):
                e=energy(p,*fn(p,t));self.assertAlmostEqual(e[0],p.E0);self.assertTrue(np.all(np.diff(e)<=1e-12));self.assertTrue(np.all(e>=0))
    def test_viscous_period_and_hull(self):
        p=DEFAULT;tt=np.linspace(0,10,5000);x,v=viscous(p,tt);hull=visc_envelope(p,tt)
        self.assertTrue(np.all(np.abs(x)<=hull+1e-12));T=2*math.pi/math.sqrt(p.w0*p.w0-p.delta*p.delta)
        s,u=viscous(p,T/2);self.assertAlmostEqual(float(s),-p.x0*math.exp(-p.delta*T/2),places=10);self.assertAlmostEqual(float(u),0)
    def test_ranges(self):
        for key in LIMITS:
            a,b,_=LIMITS[key]
            for value in (a,b):
                p=replace(DEFAULT,**{key:value});t=np.linspace(0,20,1001)
                for fn in (dry,viscous):self.assertTrue(np.all(np.isfinite(fn(p,t))))
            for value in (a-1,b+1,float("nan"),float("inf")):
                with self.assertRaises(ValueError):replace(DEFAULT,**{key:value})
    def test_friction_sign(self):
        for t in np.linspace(.001,5,100):
            s,v=dry(DEFAULT,t);f=dry_contact_force(DEFAULT,s,v,t)
            self.assertLessEqual(f*v,1e-12)
    def test_near_zero_dry_friction(self):
        p=replace(DEFAULT,F=1e-9);t=np.linspace(0,20,1000);x,v=dry(p,t);u,w=undamped(p,t)
        np.testing.assert_allclose(x,u,atol=1e-8);np.testing.assert_allclose(v,w,atol=1e-7)
if __name__=="__main__":
    if "--test" in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:launch()
