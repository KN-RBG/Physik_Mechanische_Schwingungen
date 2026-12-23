#!/usr/bin/env python3
"""Simulation 10 – Erzwungene Schwingungen und Resonanz (JG1/JG2).
Python 3, NumPy, Matplotlib, Tkinter. Fehlende Pakete: python -m pip install numpy matplotlib
Start: python 10_Erzwungene_Schwingungen_Resonanz.py
Modell-Selbsttests: python 10_Erzwungene_Schwingungen_Resonanz.py --test

Idealisiertes lineares Zweifedersystem nach Skript 4-56: links fester Aufhängepunkt,
rechts horizontal geführter sinusförmiger Erreger. D_1=D_2=D/2. Die Federung ist in
beiden Richtungen wirksam; Reibung gegenüber einem ruhenden Bezugssystem ist
geschwindigkeitsproportional. Federmassen, Führungsreibung und Motorträgheit vernachlässigt.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import math
import sys
import time
import unittest
import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, MaxNLocator, FixedLocator
import re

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
PURPLE="#805ca4"; MUTED="#536477"; GRID="#dce4ec"; BG="#f2f6f9"; WHITE="#ffffff"; BORDER="#d4dfe8"
SUPERS=str.maketrans("-+0123456789","⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹")
PI=math.pi
def fmt(x,digits=3,scientific=True):
    x=float(x)
    if math.isnan(x): return "—"
    if math.isinf(x): return "∞" if x>0 else "−∞"
    if scientific and x and (abs(x)<10**(-digits) or abs(x)>=1e5):
        e=math.floor(math.log10(abs(x)))
        return fmt(x/10**e,digits,False)+" · 10"+str(e).translate(SUPERS)
    if abs(x)<.5*10**(-digits):x=0.
    return f"{x:.{digits}f}".rstrip("0").rstrip(".").replace(".",",").replace("-","−") if digits else str(round(x)).replace("-","−")

def parse_entry(text):
    text=text.strip().replace(",",".").replace("−","-").replace(" ","")
    if "·10" in text:
        mant,exponent=text.split("·10",1)
        normal=str.maketrans("⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹","-+0123456789")
        e=int(exponent.translate(normal))
        if abs(e)>300:raise ValueError('Exponent außerhalb des zulässigen Bereichs.')
        return float(mant)*10.**e
    return float(text)

def mathnum(x,digits=3):
    text=fmt(x,digits)
    if " · 10" in text:
        mant,e=text.split(" · 10",1)
        e=e.translate(str.maketrans("⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹","-+0123456789"))
        mant=mant.replace(",", "{,}").replace("−","-")
        return r"$"+mant+r"\cdot 10^{"+e+"}$"
    return text

def math_wrap(text, max_chars):
    """Wrap plain words while preserving each complete MathText span."""
    chunks=re.findall(r"\$[^$]*\$|[^$\s]+|\s+",text)
    lines=[];line="";width=0
    for part in chunks:
        estimate=(len(re.sub(r"\\(?:mathrm|varphi|pi|Delta|hat|zeta)|[{}_^\$]","",part))+1
                  if part.startswith("$") else len(part))
        if not part.isspace() and width+estimate>max_chars and line.strip():
            lines.append(line.rstrip());line="";width=0
        if not line and part.isspace():continue
        line+=part;width+=estimate
    if line:lines.append(line.rstrip())
    return "\n".join(lines)

def entryfmt(value):
    return fmt(value,4,True)

LIMITS={"m":(.10,.60,.01), "D":(5.,30.,.5), "k":(0.,6.,.05), "se":(0.,5.,.1), "fe":(.02,8.,.01)}
@dataclass(frozen=True)
class Params:
    m:float=.25
    D:float=12.
    k:float=.4
    se:float=3.
    fe:float=1.1
    def __post_init__(self):
        for key,(lo,hi,_) in LIMITS.items():
            value=getattr(self,key)
            if not math.isfinite(value) or not lo<=value<=hi:
                raise ValueError(f"{key}: zulässig {fmt(lo)} bis {fmt(hi)}.")
    @property
    def w0(self):return math.sqrt(self.D/self.m)
    @property
    def f0(self):return self.w0/(2*PI)
    @property
    def delta(self):return self.k/(2*self.m)
    @property
    def zeta(self):return self.delta/self.w0
    @property
    def Om(self):return 2*PI*self.fe
    @property
    def a(self):return self.se/100*self.D/(2*self.m)
    @property
    def fmax(self):
        if self.k==0:return self.f0 # unbounded rather than finite maximum
        return math.sqrt(max(0.,self.w0**2-2*self.delta**2))/(2*PI)

def transfer(p,f):
    """Amplitude (m), lag (rad), steady response. NaN at drive-free resonance."""
    f=np.asarray(f,float); omega=2*PI*f
    # Factoring real part avoids roundoff near resonance.
    r=(p.w0-omega)*(p.w0+omega); b=2*p.delta*omega
    den=np.hypot(r,b)
    # Only mark exact singularity to within machine-level floating roundoff.
    singular=(p.k==0)&(np.abs(f-p.f0)<=np.spacing(p.f0)*4)
    den=np.where(singular,0.,den)
    with np.errstate(divide="ignore",invalid="ignore"):
        amp=np.divide(p.a,den)
    phi=np.arctan2(b,r)
    phi=np.where(singular| (p.se==0),np.nan,phi)
    if p.se==0:amp=np.zeros_like(f)
    return amp,phi

def _I(r,w,t):
    """Integral of exp((r-iw) u) times exp(iwt), safe near r=iw."""
    z=(r-1j*w)*t
    with np.errstate(divide="ignore",invalid="ignore"):
        phi=np.where(np.abs(z)<1e-5,1+z/2+z*z/6+z*z*z/24,np.expm1(z)/z)
    return np.exp(1j*w*t)*t*phi

def _dI(r,w,t):
    """Derivative of I with respect to r, used at repeated root."""
    z=(r-1j*w)*t
    with np.errstate(divide="ignore",invalid="ignore"):
        phi=np.where(np.abs(z)<1e-3,.5+z/3+z*z/8+z*z*z/30+z**4/144,((z-1)*np.exp(z)+1)/(z*z))
    return np.exp(1j*w*t)*t*t*phi

def is_undamped_resonance(p):
    """Match the exact preset, not nearby frequencies or a zero-amplitude drive."""
    return p.k==0 and p.se>0 and abs(p.fe-p.f0)<=np.spacing(p.f0)*4

def response(p,t,stationary=False):
    """Displacements exciter/oscillator in m; from rest or exact steady state.
    Stable analytic convolution across oscillatory, critical, creeping and resonance regimes.
    """
    t=np.asarray(t,dtype=float); ex=p.se/100*np.cos(p.Om*t)
    if p.se==0:return ex,np.zeros_like(t)
    if stationary and p.k>0:
        a,phi=transfer(p,p.fe);return ex,a*np.cos(p.Om*t-phi)
    if is_undamped_resonance(p):
        # Exact resonant limit, no stationary solution.
        return ex,p.a/(2*p.w0)*t*np.sin(p.w0*t)
    if p.k==0:
        # Difference of cosines, factored to avoid cancellation near resonance.
        # This is the full response from rest, including the free oscillation.
        return ex,p.a*t/(p.w0+p.Om)*np.sin((p.w0+p.Om)*t/2)*np.sinc((p.Om-p.w0)*t/(2*PI))
    d=np.sqrt(complex(p.delta*p.delta-p.w0*p.w0))
    r1=-p.delta+d;r2=-p.delta-d
    # Critical damping limit, continuous; only tiny root spacing falls into this branch.
    if abs(r1-r2)<1e-6*max(1.,p.w0):
        s=p.a*np.real(_dI(complex(-p.delta),p.Om,t))
    else:s=p.a*np.real((_I(r1,p.Om,t)-_I(r2,p.Om,t))/(r1-r2))
    return ex,s

def comparison(p,zeta):
    # Reference curves depend on damping ratio, same m, D, driving amplitude.
    # Their k values may exceed chosen UI range for extreme m,D, so keep ratios modest.
    return replace(p,k=min(6.,2*p.m*p.w0*zeta))

class Clock:
    def __init__(self):self.t=0.;self.running=False;self.speed=1.;self.last=time.monotonic()
    def advance(self,now=None):
        now=time.monotonic() if now is None else now
        dt=max(0.,now-self.last);self.last=max(now,self.last)
        if self.running:self.t+=dt*self.speed
        return self.t
    def set_running(self,on):self.advance();self.running=bool(on)
    def rewind(self):self.advance();self.running=False;self.t=0.
    def set_speed(self,n):
        if not math.isfinite(n) or not .1<=n<=2:raise ValueError("Tempo: 0,1 bis 2 ×.")
        self.advance();self.speed=n

class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        setup_math_typography(root);self._canvas_math={};self._preset_images=[];self._note_raw="";self.tk,self.ttk=tk,ttk;self.root=root;self.p=Params();self.clock=Clock();self.updating=False
        self.stationary=tk.BooleanVar(value=False);self.damping_on=tk.BooleanVar(value=True);self.last_positive_k=self.p.k;self.refs=tk.BooleanVar(value=True);self.window=tk.StringVar(value="12 s")
        self.vars={};self.scales={};self.entries={};self.status=tk.StringVar(value="Erregung ab dem Start aus der Ruhelage. Frequenz und Dämpfung variieren.")
        self.readout=tk.StringVar();self.note=tk.StringVar();self.live=tk.StringVar();self.after_id=None;self.closed=False;self.last_draw=-1.
        root.title("10 – Erzwungene Schwingungen und Resonanz | Physik Kursstufe JG1/JG2")
        sw,sh=root.winfo_screenwidth(),root.winfo_screenheight()
        root.geometry(f"{min(1340,sw-32)}x{min(790,sh-46)}+10+10")
        root.minsize(min(980,sw-20),min(620,sh-20));root.configure(bg=BG);root.columnconfigure(0,weight=1);root.rowconfigure(1,weight=1)
        self.style()
        header=tk.Frame(root,bg="#f5f7fa",padx=12,pady=8);header.grid(row=0,column=0,sticky='ew')
        tk.Label(header,text="10 – Erzwungene Schwingungen und Resonanz",font=(UI_FONT,19,'bold'),bg='#f5f7fa',fg='#203248',anchor='w').pack(fill='x')
        tk.Label(header,text="Kursstufe JG1/JG2 · Federgekoppelter Erreger und Schwinger",font=(UI_FONT,10),bg='#f5f7fa',fg='#536477',anchor='w').pack(fill='x')
        body=ttk.Frame(root,padding=(8,5));body.grid(row=1,column=0,sticky='nsew');body.rowconfigure(0,weight=1);body.columnconfigure(1,weight=1)
        left=ttk.Frame(body);left.grid(row=0,column=0,sticky='nsew',padx=(0,7));left.columnconfigure(0,weight=1);left.rowconfigure(0,weight=1,minsize=155)
        mech=ttk.LabelFrame(left,text="Mechanischer Versuch",padding=5);mech.grid(row=0,column=0,sticky='nsew',pady=(0,6));mech.columnconfigure(0,weight=1);mech.rowconfigure(0,weight=1)
        self.c=tk.Canvas(mech,bg=WHITE,highlightthickness=0,width=380,height=184);self.c.grid(row=0,column=0,sticky='nsew');self.c.bind('<Configure>',lambda _e:self.draw_mech())
        MathLabel(mech,textvariable=self.live,style='Small.TLabel',anchor='center',color=MUTED).grid(row=1,column=0,sticky='ew')
        MathLabel(mech,text=r"Schema: geführter Exzenter, $D = D_1 + D_2$",style='Small.TLabel',anchor='center',color=MUTED).grid(row=2,column=0,sticky='ew')
        par=ttk.LabelFrame(left,text="Versuchsparameter",padding=7);par.grid(row=1,column=0,sticky='ew');par.columnconfigure(1,weight=1)
        fields=[('m',r'$m$ / kg'),('D',r'$D$ / N/m'),('k',r'$k$ / kg/s'),('se',r'$\hat{s}_\mathrm{E}$ / cm'),('fe',r'$f_\mathrm{E}$ / Hz')]
        for i,(key,label) in enumerate(fields):
            MathLabel(par,text=label,style='Card.TLabel').grid(row=i,column=0,sticky='w',padx=(0,8),pady=1)
            v=tk.StringVar();self.vars[key]=v;lo,hi,_=LIMITS[key]
            slider=ttk.Scale(par,from_=lo,to=hi,length=142,command=lambda x,k=key:self.slider(k,x));slider.grid(row=i,column=1,sticky='ew',padx=3,pady=3);self.scales[key]=slider
            entry=ttk.Entry(par,width=9,textvariable=v,justify='right');entry.grid(row=i,column=2,padx=(4,0));self.entries[key]=entry
            entry.bind('<Return>',lambda _e,k=key:self.commit(k));entry.bind('<FocusOut>',lambda _e,k=key:self.commit(k));entry.bind('<Escape>',lambda _e:self.sync())
        ttk.Label(par,text="Tempo",style='Card.TLabel').grid(row=5,column=0,sticky='w',pady=2)
        self.speedvar=tk.StringVar();self.speedscale=ttk.Scale(par,from_=.1,to=2,command=self.change_speed)
        self.speedscale.grid(row=5,column=1,sticky='ew',padx=3);self.speedentry=ttk.Entry(par,width=9,textvariable=self.speedvar,justify='right');self.speedentry.grid(row=5,column=2,padx=(4,0));self.speedentry.bind('<Return>',lambda _e:self.commit_speed());self.speedentry.bind('<FocusOut>',lambda _e:self.commit_speed())
        presets=ttk.Frame(par,style="Card.TFrame");presets.grid(row=6,column=0,columnspan=3,sticky='ew',pady=(4,3))
        self.presets=[]
        for i,(label,ratio,caption) in enumerate([(r"$f_\mathrm{E} \ll f_0$",.25,"Unterhalb der Eigenfrequenz"),(r"$f_\mathrm{E} = f_0$",1.,"Eigenfrequenz"),(r"$f_\mathrm{E} \gg f_0$",3.,"Oberhalb der Eigenfrequenz")]):
            presets.columnconfigure(i,weight=1);im=math_photo(presets,label,10,INK);self._preset_images.append(im)
            b=ttk.Button(presets,text=caption,image=im,compound='none',command=lambda ratio=ratio:self.preset(ratio));b.grid(row=0,column=i,sticky='ew',padx=2);self.presets.append(b)
        actions=ttk.Frame(par,style='Card.TFrame');actions.grid(row=7,column=0,columnspan=3,sticky='ew',pady=(0,4))
        for i in range(3):actions.columnconfigure(i,weight=1)
        self.play=ttk.Button(actions,text="Start",command=self.toggle,style="Primary.TButton");self.play.grid(row=0,column=0,sticky='ew',padx=2)
        self.begin=ttk.Button(actions,text="Anfang",command=self.rewind);self.begin.grid(row=0,column=1,sticky='ew',padx=2)
        self.reset_button=ttk.Button(actions,text="Startwerte",command=self.reset);self.reset_button.grid(row=0,column=2,sticky='ew',padx=2)
        modes=ttk.Frame(par,style="Card.TFrame");modes.grid(row=8,column=0,columnspan=3,sticky='ew',pady=(2,0))
        self.damping_check=ttk.Checkbutton(modes,text="Dämpfung aktiv",variable=self.damping_on,command=self.toggle_damping,style='Card.TCheckbutton');self.damping_check.pack(side='left',padx=(0,8))
        self.steady_check=ttk.Checkbutton(modes,text="Eingeschwungen starten",variable=self.stationary,command=self.change_mode,style='Card.TCheckbutton');self.steady_check.pack(side='left')
        MathLabel(par,text=r"Nur bei Dämpfung: stationäre Bewegung ab $t=0$.",style='Small.TLabel',color=MUTED).grid(row=9,column=0,columnspan=3,sticky='w')
        MathLabel(par,text=r'$m\ddot{s} + k\dot{s} + Ds = D_2 s_\mathrm{E}$',style='Card.TLabel',color=NAVY).grid(row=10,column=0,columnspan=3,sticky='w',pady=(3,0))
        right=ttk.LabelFrame(body,text="Zeitverlauf und theoretische stationäre Frequenzantwort",padding=5);right.grid(row=0,column=1,sticky='nsew');right.columnconfigure(0,weight=1);right.rowconfigure(2,weight=1)
        top=ttk.Frame(right,style='Card.TFrame');top.grid(row=0,column=0,sticky='ew')
        ttk.Label(top,text="Zeitfenster:",style="Card.TLabel").pack(side='left',padx=(3,4))
        self.win=ttk.Combobox(top,state='readonly',values=["6 s","12 s","24 s","60 s"],textvariable=self.window,width=8);self.win.pack(side='left');self.win.bind('<<ComboboxSelected>>',lambda _e:self.draw_time(True))
        self.comparison=ttk.Checkbutton(top,text="Vergleich mehrerer Dämpfungen",variable=self.refs,style='Card.TCheckbutton',command=self.draw_theory);self.comparison.pack(side='right',padx=3)
        MathLabel(right,textvariable=self.readout,style="Card.TLabel",anchor='w').grid(row=1,column=0,sticky='ew',padx=3,pady=(4,1))
        self.theory_legend=None;self.fig=Figure(figsize=(8,5.4),dpi=100,facecolor=WHITE);gs=self.fig.add_gridspec(2,2,left=.13,right=.92,bottom=.25,top=.92,wspace=.35,hspace=.50,height_ratios=[1.06,1])
        self.ax_time=self.fig.add_subplot(gs[0,:]);self.ax_amp=self.fig.add_subplot(gs[1,0]);self.ax_phase=self.fig.add_subplot(gs[1,1]);self.g=FigureCanvasTkAgg(self.fig,master=right);self.g.get_tk_widget().grid(row=2,column=0,sticky='nsew')
        self.g.mpl_connect('button_press_event',self.chart_click)
        self.note_label=MathLabel(right,textvariable=self.note,style='Small.TLabel',color=MUTED,anchor='w');self.note_label.grid(row=3,column=0,sticky='ew',padx=3,pady=(1,3))
        self.right=right;right.bind('<Configure>',lambda ev:self.wrap_note())
        ttk.Label(root,textvariable=self.status,style='Status.TLabel',padding=(10,4),anchor='w').grid(row=2,column=0,sticky='ew')
        self.make_time();self.sync();self.draw_theory();self.draw_time(True);root.protocol("WM_DELETE_WINDOW",self.close);self.after_id=root.after(35,self.tick)

    def style(self):
        s=self.ttk.Style(self.root);s.theme_use('clam')
        s.configure('.',font=(UI_FONT,10),background=BG,foreground=INK)
        s.configure('TFrame',background=BG);s.configure('Card.TFrame',background=WHITE);s.configure('Card.TLabel',background=WHITE,foreground=INK)
        s.configure('Small.TLabel',background=WHITE,foreground=MUTED,font=(UI_FONT,10));s.configure("Status.TLabel",background="#e6eef4",foreground=MUTED,font=(UI_FONT,10))
        s.configure('TLabelframe',background=WHITE,bordercolor=BORDER,relief='solid',borderwidth=1)
        s.configure('TLabelframe.Label',background=WHITE,foreground=NAVY,font=(UI_FONT,12))
        s.configure('TButton',padding=(5,3),background='#eef4f8',foreground=INK,bordercolor='#afc2d0');s.map('TButton',background=[('active','#dcebf4')])
        s.configure('Primary.TButton',background=BLUE,foreground=WHITE);s.map('Primary.TButton',background=[('active','#124a8b')])
        s.configure('Card.TCheckbutton',background=WHITE,foreground=INK)

    def sync(self):
        self.updating=True
        try:
            # ttk.Scale.set does not move a disabled scale. Temporarily enable
            # the damping controls before updating, then apply their final state.
            self.entries['k'].state(['!disabled']);self.scales['k'].state(['!disabled'])
            for key in LIMITS:
                value=getattr(self.p,key);self.vars[key].set(entryfmt(value));self.scales[key].set(value)
            self.speedvar.set(fmt(self.clock.speed,3,False));self.speedscale.set(self.clock.speed)
            self.damping_on.set(self.p.k>0)
            if self.p.k==0:
                self.stationary.set(False);self.steady_check.state(['disabled'])
                self.entries['k'].state(['disabled']);self.scales['k'].state(['disabled'])
            else:
                self.steady_check.state(['!disabled'])
                self.entries['k'].state(['!disabled']);self.scales['k'].state(['!disabled'])
        finally:self.updating=False

    def change(self,key,v):
        try:p=replace(self.p,**{key:v})
        except (ValueError,TypeError) as e:
            self.status.set(str(e));self.sync();return
        if p==self.p:self.sync();return
        if key=='k' and p.k>0:self.last_positive_k=p.k
        self.p=p;self.clock.rewind();self.sync();self.update_play();self.draw_theory();self.draw_time(True)
        self.status.set("Parameter geändert: neuer Versuch ab Beginn. Frequenzdiagramme zeigen die theoretische Frequenzantwort.")

    def toggle_damping(self):
        if self.updating:return
        enabled=self.damping_on.get()
        self.change('k',self.last_positive_k if enabled else 0.)
        self.status.set("Dämpfung eingeschaltet; letzter Dämpfungswert wiederhergestellt." if enabled else "Dämpfung ausgeschaltet. Für die Resonanzkatastrophe die Eigenfrequenz-Taste wählen und starten.")
    def slider(self,key,x):
        if self.updating:return
        lo,hi,step=LIMITS[key];v=min(hi,max(lo,round((float(x)-lo)/step)*step+lo))
        self.change(key,round(v,9))
    def commit(self,key):
        if self.updating:return
        if self.vars[key].get()==entryfmt(getattr(self.p,key)):return
        try:v=parse_entry(self.vars[key].get())
        except (ValueError,OverflowError):
            self.status.set("Bitte eine gültige Zahl eingeben.");self.sync();return
        self.change(key,v)
    def change_speed(self,x):
        if self.updating:return
        self.clock.set_speed(round(max(.1,min(2,round(float(x)*20)/20)),2));self.sync()
    def commit_speed(self):
        if self.updating:return
        try:self.clock.set_speed(float(self.speedvar.get().replace(',','.')))
        except ValueError:self.status.set("Tempo: gültige Zahl von 0,1 bis 2 eingeben.")
        self.sync()
    def preset(self,ratio):
        self.change("fe",min(8,max(.02,self.p.f0*ratio)))
    def chart_click(self,event):
        if event.inaxes in (self.ax_amp,self.ax_phase) and event.xdata is not None and 0<=event.xdata<=8 and event.button==1:
            self.change('fe',min(8,max(.02,round(event.xdata,3))))
    def change_mode(self):
        self.rewind();self.status.set("Eingeschwungene Lösung ab Beginn." if self.stationary.get() else "Erregung ab Beginn, Schwinger anfangs in Ruhe.")
    def update_play(self):self.play.configure(text="Pause" if self.clock.running else "Start")
    def toggle(self):
        self.clock.set_running(not self.clock.running);self.update_play();self.draw_time(True)
    def rewind(self):
        self.clock.rewind();self.update_play();self.draw_time(True);self.status.set("Anfangszustand mit aktuellen Parametern.")
    def reset(self):
        self.p=Params();self.last_positive_k=self.p.k;self.clock.rewind();self.clock.set_speed(1.);self.stationary.set(False);self.refs.set(True);self.window.set("12 s");self.sync();self.update_play();self.draw_theory();self.draw_time(True);self.status.set("Alle Startwerte wiederhergestellt.")

    def format_axes(self,ax,xlabel,ylabel):
        ax.set_xlabel(xlabel,labelpad=2,fontsize=10);ax.set_ylabel(ylabel,labelpad=3,fontsize=10);ax.tick_params(labelsize=10);ax.grid(True,color=GRID,lw=.8);ax.set_axisbelow(True)
        ax.xaxis.set_major_locator(MaxNLocator(6));ax.yaxis.set_major_locator(MaxNLocator(5))
        formatter=FuncFormatter(lambda v,_:mathnum(v,2));ax.xaxis.set_major_formatter(formatter);ax.yaxis.set_major_formatter(formatter)
        for sp in ax.spines.values():sp.set_color(BORDER)

    def make_time(self):
        ax=self.ax_time;self.format_axes(ax,r'$t$ / s',r'$s$ / cm');ax.set_title("Bewegung (bis zur aktuellen Zeit)",fontsize=12,color=NAVY,loc='left')
        ax.axhline(0,color=MUTED,lw=.8)
        self.l_ex,=ax.plot([],[],color=RED,lw=1.6,label=r'Erreger $s_\mathrm{E}$')
        self.l_s,=ax.plot([],[],color=BLUE,lw=2,label=r'Schwinger $s$')
        self.point_ex,=ax.plot([],[],'o',color=RED,ms=4);self.point_s,=ax.plot([],[],'o',color=BLUE,ms=4)
        self.l_env_pos,=ax.plot([],[],color=BLUE,ls='--',lw=1,alpha=.7,label='Hüllkurve')
        self.l_env_neg,=ax.plot([],[],color=BLUE,ls='--',lw=1,alpha=.7)
        self._env_visible=False
        ax.legend(handles=[self.l_ex,self.l_s],loc='upper right',fontsize=10,ncol=2,framealpha=.9)
    def draw_time(self,force=False):
        if self.closed:return
        t=self.clock.t;window=float(self.window.get().split()[0]);start=max(0.,t-window)
        n=max(1,int((t-start)*max(self.p.fe,self.p.f0)*42)+1)
        ts=np.linspace(start,t,min(20000,n));xe,s=response(self.p,ts,self.stationary.get());xe*=100;s*=100
        self.l_ex.set_data(ts,xe);self.l_s.set_data(ts,s);self.point_ex.set_data([t],[xe[-1]]);self.point_s.set_data([t],[s[-1]])
        resonant=is_undamped_resonance(self.p)
        env=self.p.a/(2*self.p.w0)*ts*100 if resonant else np.zeros_like(ts)
        if resonant:
            self.l_env_pos.set_data(ts,env);self.l_env_neg.set_data(ts,-env)
        else:
            self.l_env_pos.set_data([],[]);self.l_env_neg.set_data([],[])
        if resonant!=self._env_visible:
            self._env_visible=resonant
            self.ax_time.set_title("Resonanzkatastrophe: Amplitude wächst" if resonant else "Bewegung (bis zur aktuellen Zeit)",fontsize=12,color=NAVY,loc='left')
            self.ax_time.legend(handles=[self.l_ex,self.l_s,self.l_env_pos] if resonant else [self.l_ex,self.l_s],loc='upper right',fontsize=10,ncol=1 if resonant else 2,framealpha=.9)
        lim=max(1.,self.p.se*1.1,float(np.max(np.abs(s)))*1.13,float(np.max(env))*1.13)
        self.ax_time.set_xlim(start,start+window);self.ax_time.set_ylim(-lim,lim)
        self.live.set(r'$t$ = '+mathnum(t,2)+r' s  |  $s_\mathrm{E}$ = '+mathnum(xe[-1],2)+r' cm  |  $s$ = '+mathnum(s[-1],2)+' cm')
        self.draw_mech(float(xe[-1]),float(s[-1]));self.g.draw_idle();self.last_draw=t

    def draw_theory(self):
        p=self.p;aa=self.ax_amp;ap=self.ax_phase;aa.clear();ap.clear()
        self.format_axes(aa,r'$f_\mathrm{E}$ / Hz',r'$\hat{s}$ / cm');self.format_axes(ap,r'$f_\mathrm{E}$ / Hz',r'$\Delta\varphi$ / rad')
        aa.set_title("Resonanzkurve",fontsize=12,color=NAVY,loc='left');ap.set_title("Phasenrückstand",fontsize=12,color=NAVY,loc='left')
        xmax=min(8.2,max(3*p.f0,p.fe*1.06,1.))
        # Include exact f0 and fmax; use local points around the peak for narrow resonances.
        f=np.unique(np.r_[np.linspace(0,xmax,800),p.f0,p.fmax,p.fe,np.clip(p.f0+np.linspace(-5,5,121)*max(p.delta/(2*PI),1e-8),0,xmax)])
        y,phi=transfer(p,f);y=y*100
        # A visible finite chart cap is explicitly noted, not an invented physical maximum.
        reference=[]
        if self.refs.get():
            for z,c,label in ((.08,PURPLE,"schwach"),(.25,GREEN,"mittel"),(.8,MUTED,"stark")):
                q=comparison(p,z);a,b=transfer(q,f);reference.append((a*100,b,c,label+r" ($\zeta$ = "+mathnum(q.zeta,2)+")"))
        ay=100*float(transfer(p,p.fe)[0]);ph=float(transfer(p,p.fe)[1])
        finite_max=max([float(np.max(v[np.isfinite(v)])) if np.any(np.isfinite(v)) else 0 for v in [y]+[r[0] for r in reference]]+[1])
        cap=max(10.,p.se*38)
        ymax=min(cap,finite_max*1.13)
        ymax=max(ymax,1.)
        clipped=bool(p.se>0 and (finite_max>ymax or (p.k==0 and p.f0<=xmax)))
        for a,b,c,label in reference:
            aa.plot(f,np.where(a<=ymax,a,np.nan),ls='--',lw=1.05,color=c,label=label)
            ap.plot(f,b,ls='--',lw=1.05,color=c)
        aa.plot(f,np.where(y<=ymax,y,np.nan),color=BLUE,lw=2,label="aktuell")
        # No connecting segment over singular phase jump at zero damping.
        ap.plot(f,phi,color=BLUE,lw=2,label="aktuell")
        for ax in (aa,ap):
            ax.axvline(p.f0,color=MUTED,linestyle=':',lw=1.3,label=r'$f_0$')
            ax.axvline(p.fe,color=RED,linestyle='--',lw=1.1,label=r'$f_\mathrm{E}$')
            ax.set_xlim(0,xmax)
        if p.k>0 and p.se>0 and p.fmax>0:
            aa.axvline(p.fmax,color=GREEN,ls='-.',lw=1.1,label=r'$f_\mathrm{max}$')
        if p.k==0 and p.se>0:
            # At f0 there is a pole, not a finite maximum. Mark its asymptote
            # even if the currently selected drive frequency is elsewhere.
            aa.annotate(r'$\infty$',xy=(p.f0,.97),xycoords=('data','axes fraction'),xytext=(0,-17),textcoords='offset points',ha='center',va='top',color=BLUE,fontsize=12,arrowprops=dict(arrowstyle='->',color=BLUE,lw=1.2),annotation_clip=False)
        if math.isfinite(ay) and ay<=ymax:aa.plot(p.fe,ay,'o',color=RED,ms=5,zorder=6)
        elif p.se>0 and math.isfinite(ay):aa.annotate('↑',xy=(p.fe,ymax*.94),color=RED,fontsize=14,ha='center')
        if math.isfinite(ph):ap.plot(p.fe,ph,'o',color=RED,ms=5,zorder=6)
        aa.set_ylim(0,ymax);ap.set_ylim(-.12,PI+.12);ap.yaxis.set_major_locator(FixedLocator([0,PI/4,PI/2,3*PI/4,PI]))
        ap.yaxis.set_major_formatter(FuncFormatter(lambda v,_: {0:"0",1:r"$\pi/4$",2:r"$\pi/2$",3:r"$3\pi/4$",4:r"$\pi$"}.get(round(4*v/PI),"")))
        if self.theory_legend is not None:self.theory_legend.remove()
        handles,labels=aa.get_legend_handles_labels()
        self.theory_legend=self.fig.legend(handles,labels,loc="lower center",bbox_to_anchor=(.52,.012),fontsize=10,ncol=4,frameon=False,borderpad=.15,labelspacing=.25,columnspacing=.8,handletextpad=.35,handlelength=1.3)
        if p.se==0:
            maxstr="—";ampstr="0 cm";phstr="—"
        else:
            maxstr=("—" if p.k==0 else mathnum(p.fmax)+" Hz")
            ampstr=(mathnum(ay)+" cm" if math.isfinite(ay) else "unbeschränkt");phstr=mathnum(ph,3)+" rad" if math.isfinite(ph) else "—"
        self.readout.set(r"$f_0$ = "+mathnum(p.f0)+r" Hz   |   $f_\mathrm{max}$ = "+maxstr+r"   |   $\hat{s}$ = "+ampstr+r"   |   $\Delta\varphi$ = "+phstr)
        note=r"Klick in Frequenzdiagramm setzt $f_\mathrm{E}$. Stationär: Schwinger folgt $f_\mathrm{E}$; bei $f_0$ beträgt der Phasenrückstand $\pi/2$ ($k>0$)."
        if p.k==0:note=r"$k=0$: kein Einschwingen. Frequenzkurve: Partikulärlösung; bei $f_0$ Pol ($\hat{s}\to\infty$)."
        if is_undamped_resonance(p):note=r"Resonanzkatastrophe: keine stationäre Lösung, $\hat{s}\to\infty$. Hüllkurve wächst linear. Frequenzkurve: Pol, endlicher Achsenausschnitt."
        elif p.fmax==0 and p.se>0:note=r"Starke Dämpfung: kein Resonanzmaximum bei positiver Frequenz; größter Modellwert bei $f=0$."
        if p.se==0:note="Erregeramplitude null: keine Anregung; Phase und Amplitudenmaximum sind nicht definiert."
        if clipped and not is_undamped_resonance(p):note+=" Endlicher Achsenausschnitt, keine endliche Spitze."
        self._note_raw=note;self.wrap_note();self.g.draw_idle()
    def wrap_note(self):
        if not self._note_raw:return
        width=self.right.winfo_width()
        if width<=1:width=600
        chars=max(42,int((width-30)/(10*self.root.winfo_fpixels("1i")/72*.6)))
        wrapped=math_wrap(self._note_raw,chars)
        if self.note.get()!=wrapped:self.note.set(wrapped)
    def canvas_math(self,x,y,label,color=INK,anchor="center"):
        key=(label,color)
        if key not in self._canvas_math:self._canvas_math[key]=math_photo(self.c,label,10,color)
        self.c.create_image(x,y,image=self._canvas_math[key],anchor=anchor)
    def draw_mech(self,ex=None,s=None):
        c=self.c;w=max(20,c.winfo_width());h=max(20,c.winfo_height());c.delete('all')
        if ex is None or s is None:
            e,d=response(self.p,self.clock.t,self.stationary.get());ex=float(e)*100;s=float(d)*100
        # Common scale for both displacements; adaptive to ensure ideal springs remain visible.
        ext=max(12.,abs(s)*1.15,abs(ex)*1.35,self.p.se*1.7)
        scale=min(w/100.,w*.19/ext);cy=h*.50;left=w*.045;x0=w*.39;x=x0+scale*s;right0=w*.73;mount=right0+scale*ex;mw=max(22,w*.11);mh=max(19,h*.15)
        radius=max(8.,self.p.se*scale);centerx=right0;centery=cy+min(h*.28,42)
        angle=self.p.Om*self.clock.t
        # Horizontal motion obtained by projection of eccentric pin; motor sits below guide.
        c.create_rectangle(left-4,cy-27,left,cy+24,fill=MUTED,outline=INK)
        for i in range(6):c.create_line(left-13,cy-24+8*i,left-4,cy-20+8*i,fill=MUTED,width=1)
        c.create_line(left,cy+mh/2+9,w*.95,cy+mh/2+9,fill=INK,width=2)
        c.create_line(x0,cy-h*.20,x0,cy+mh/2+10,fill=BLUE,dash=(4,3))
        c.create_text(x0,cy-h*.21,text="Ruhelage",anchor='s',fill=BLUE,font=(UI_FONT,10))
        c.create_line(right0,cy-h*.23,right0,cy+mh/2+8,fill=RED,dash=(3,3))
        def spring(a,b,y,col):
            if b<=a: b=a+.1
            L=b-a;tail=L*.12;points=[a,y,a+tail,y];n=11
            for i in range(2*n):
                points.extend([a+tail+(L-2*tail)*(i+.5)/(2*n),y+(-1 if i%2==0 else 1)*min(6,h*.035)])
            points.extend([b-tail,y,b,y]);c.create_line(*points,fill=col,width=1.8)
        spring(left,x-mw/2,cy,INK);spring(x+mw/2,mount,cy,INK)
        c.create_rectangle(x-mw/2,cy-mh/2,x+mw/2,cy+mh/2,fill='#78aa93',outline=INK,width=1.5)
        self.canvas_math(x,cy,r'$m$')
        for dx in [-mw*.29,mw*.29]:c.create_oval(x+dx-4,cy+mh/2,x+dx+4,cy+mh/2+8,fill=INK,outline=INK)
        c.create_line(mount,cy-11,mount,cy+11,width=3,fill=RED)
        radius=max(3.,self.p.se*scale)
        c.create_oval(centerx-radius,centery-radius,centerx+radius,centery+radius,outline=MUTED,width=1.4)
        pinx=centerx+radius*math.cos(angle);piny=centery+radius*math.sin(angle)
        c.create_line(centerx,centery,pinx,piny,fill=RED,width=2)
        # Pin projection onto guide: identical horizontal offset to physical x_e (if se=0 pin at center).
        if self.p.se==0:pinx,piny=centerx,centery
        c.create_line(pinx,piny,mount,cy+11,fill=MUTED,dash=(2,2))
        c.create_oval(pinx-3,piny-3,pinx+3,piny+3,fill=RED,outline=WHITE)
        c.create_text(w*.97,min(h-12,centery+radius+2),text="Motor",fill=MUTED,font=(UI_FONT,10),anchor='e')
        self.canvas_math(max(50,(left+x-mw/2)/2),cy-17,r'$D_1 = D/2$',MUTED)
        self.canvas_math(min(w-50,(x+mw/2+mount)/2),cy-17,r'$D_2 = D/2$',MUTED)
        c.create_line(x0,cy+mh/2+16,x,cy+mh/2+16,arrow='last' if abs(x-x0)>2 else 'none',fill=BLUE,width=1.5)
        c.create_line(right0,cy-h*.15,mount,cy-h*.15,arrow='last' if abs(mount-right0)>2 else 'none',fill=RED,width=1.5)
        self.canvas_math(w*.96,cy-h*.23,r'$s_\mathrm{E}$',RED,'e')
        self.canvas_math(x0,cy+mh/2+19,r'$s$',BLUE,'n')
        self.canvas_math(w*.04,4,r'$s>0$ nach rechts; Maßstab passt sich an',MUTED,'nw')
    def tick(self):
        if self.closed:return
        t=self.clock.advance()
        if self.clock.running and (t-self.last_draw>=max(.035,self.clock.speed*.065)):
            self.draw_time()
        self.after_id=self.root.after_idle(self.schedule_tick)
    def schedule_tick(self):
        if not self.closed:self.after_id=self.root.after(45,self.tick)
    def close(self):
        self.closed=True
        if self.after_id:
            try:self.root.after_cancel(self.after_id)
            except Exception:pass
        self.root.destroy()

def run_tests():
    class Tests(unittest.TestCase):
        def test_initial(self):
            for k in (0,.4,2*math.sqrt(.25*12),6):
                p=Params(k=k);ex,s=response(p,np.array([0.,1e-6]))
                self.assertAlmostEqual(ex[0],.03);self.assertAlmostEqual(s[0],0.,places=12)
                self.assertLess(abs(s[1]),1e-10)
        def test_static(self):
            p=Params();a,phi=transfer(p,0)
            self.assertAlmostEqual(float(a),p.se/200);self.assertAlmostEqual(float(phi),0)
        def test_phase_at_natural(self):
            for k in (.001,.4,3,6):
                p=Params(k=k);a,phi=transfer(p,p.f0)
                self.assertAlmostEqual(float(phi),PI/2);self.assertAlmostEqual(float(a),p.a/(2*p.delta*p.w0))
        def test_peak(self):
            for k in (.1,.4,1.):
                p=Params(k=k);amp=float(transfer(p,p.fmax)[0])
                self.assertLess(p.fmax,p.f0);self.assertGreater(amp,float(transfer(p,p.fmax*.99)[0]))
                self.assertGreater(amp,float(transfer(p,p.fmax*1.01)[0]))
            p=Params(k=5.);self.assertEqual(p.fmax,0.)
        def test_phase_limits(self):
            p=Params();self.assertLess(float(transfer(p,.001)[1]),.01)
            self.assertGreater(float(transfer(p,100)[1]),PI-.01)
            self.assertLess(float(transfer(p,200)[0]),1e-6)
        def test_resonance_undamped(self):
            p=Params(k=0);p=replace(p,fe=p.f0);t=np.array([.1,1,7,30])
            ex,s=response(p,t);expect=p.a/(2*p.w0)*t*np.sin(p.w0*t)
            np.testing.assert_allclose(s,expect,rtol=1e-12,atol=1e-12)
            a,phi=transfer(p,p.f0);self.assertTrue(np.isinf(a));self.assertTrue(np.isnan(phi))
        def test_undamped_offres(self):
            p=Params(k=0,fe=.5);t=np.linspace(0,12,1000);_,s=response(p,t)
            expect=p.a/(p.w0*p.w0-p.Om*p.Om)*(np.cos(p.Om*t)-np.cos(p.w0*t))
            np.testing.assert_allclose(s,expect,rtol=1e-10,atol=1e-10)
        def test_resonance_envelope_and_growth(self):
            for m,D,se in ((.1,5,1.5),(.25,12,3.),(.6,30,5.)):
                p=Params(m=m,D=D,k=0,se=se);p=replace(p,fe=p.f0)
                # Positions at successive same-sign extrema of the sine factor.
                t=(PI/2+2*PI*np.arange(20))/p.w0
                _,s=response(p,t)
                np.testing.assert_allclose(s,p.a*t/(2*p.w0),rtol=2e-12,atol=2e-12)
                np.testing.assert_allclose(np.diff(s),p.a*PI/p.w0**2,rtol=2e-12,atol=2e-12)
                self.assertTrue(is_undamped_resonance(p))
                self.assertFalse(is_undamped_resonance(replace(p,fe=p.f0*1.001)))
                self.assertFalse(is_undamped_resonance(replace(p,se=0)))
        def test_near_resonance_no_cancellation(self):
            p=Params(k=0);p=replace(p,fe=p.f0*(1+1e-10))
            times=np.linspace(0,40,500);_,s=response(p,times)
            _,limit=response(replace(p,fe=p.f0),times)
            # Finite-time response converges continuously to its resonant limit.
            np.testing.assert_allclose(s,limit,rtol=0,atol=3e-7)
            a,phi=transfer(p,p.fe);self.assertTrue(np.isfinite(a));self.assertAlmostEqual(float(phi),PI)
        def test_steady(self):
            p=Params(k=.9,fe=.8);t=np.linspace(20,25,100);_,s=response(p,t);_,s2=response(p,t,True)
            np.testing.assert_allclose(s,s2,rtol=1e-7,atol=1e-9)
        def test_equation(self):
            t=np.linspace(.05,3,500);h=1e-4
            for k in (0.,1e-10,.4,2*math.sqrt(.25*12),6.):
                p=Params(k=k,fe=1.1);e,x=response(p,t);_,q=response(p,t+h);_,r=response(p,t-h)
                residual=p.m*(q-2*x+r)/h**2+p.k*(q-r)/(2*h)+p.D*x-p.D/2*e
                self.assertLess(np.max(np.abs(residual)),2e-6,k)
        def test_independent_rk4(self):
            # Independent numerical integration of the force equation.
            dt=.001;N=4000
            for k,ratio in ((0.,.5),(0.,1.),(0.,1.001),(.4,1.),(2*math.sqrt(.25*12),1.),(6.,1.)):
                p=Params(k=k);p=replace(p,fe=p.f0*ratio);t=0.;state=np.zeros(2)
                def rhs(t,u):
                    x,v=u
                    return np.array([v,p.a*math.cos(p.Om*t)-p.k/p.m*v-p.D/p.m*x])
                for i in range(N):
                    u1=rhs(t,state);u2=rhs(t+dt/2,state+dt*u1/2);u3=rhs(t+dt/2,state+dt*u2/2);u4=rhs(t+dt,state+dt*u3)
                    state+=dt/6*(u1+2*u2+2*u3+u4);t+=dt
                self.assertAlmostEqual(float(response(p,t)[1]),state[0],places=8)
        def test_boundary_and_critical(self):
            for m in (.1,.6):
                for D in (5.,30.):
                    p=Params(m=m,D=D,k=0);crit=2*math.sqrt(m*D)
                    for k in (0.,1e-12,.001,min(6.,crit*(1-1e-9)),min(6.,crit),min(6.,crit*(1+1e-9)),6.):
                        for fe in (.02,p.f0*(1-1e-10),p.f0,p.f0*(1+1e-10),8.):
                            p2=replace(p,k=k,fe=fe,se=5.)
                            e,x=response(p2,np.array([0,.001,4.,120.]));self.assertTrue(np.isfinite(x).all())
                            self.assertAlmostEqual(float(x[0]),0,places=10)
        def test_zero_drive(self):
            p=Params(se=0,k=0);a,b=response(p,np.array([0.,10.]));np.testing.assert_equal(a,0);np.testing.assert_equal(b,0)
            a,ph=transfer(p,p.f0);self.assertEqual(float(a),0);self.assertTrue(np.isnan(ph))
        def test_clock_format_validation(self):
            c=Clock();c.last=10.;c.running=True;c.speed=.5;c.advance(14.);self.assertEqual(c.t,2.)
            c.running=False;c.advance(20.);self.assertEqual(c.t,2.)
            self.assertEqual(fmt(1.25),'1,25');self.assertIn('10',fmt(.0000001));self.assertAlmostEqual(parse_entry(entryfmt(1e-12)),1e-12,places=20)
            for bad in (float('nan'),-1,9):
                with self.assertRaises(ValueError):Params(fe=bad)
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    return 0 if result.wasSuccessful() else 1

if __name__=="__main__":
    if "--test" in sys.argv:sys.exit(run_tests())
    import tkinter as tk
    root=tk.Tk();App(root);root.mainloop()
