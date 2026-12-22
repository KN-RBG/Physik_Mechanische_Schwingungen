#!/usr/bin/env python3
"""05 – Periodendauer und Richtgröße | Physik Kursstufe JG1/JG2.

Python 3, NumPy, Matplotlib, Tkinter (unter Windows normalerweise enthalten).
Installation: python -m pip install numpy matplotlib
Start: python 05_Periodendauer_Richtgroesse.py
Selbsttest ohne grafische Oberfläche: python 05_Periodendauer_Richtgroesse.py --test

Ideales Federschwerependel, s positiv nach oben. Messzeiten stammen ausschließlich
von der virtuellen Stoppuhr bzw. den vom Nutzer gesetzten Zeitmarken, nicht von T_theo.
"""
from __future__ import annotations
import csv
import math
import re
import sys
import time
import unittest
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Optional
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle, FancyArrowPatch
from matplotlib.ticker import FuncFormatter, MaxNLocator, MultipleLocator

G=9.81; L0=.30
INK="#253946"; NAVY="#193c58"; BLUE="#1759a7"; GREEN="#16805d"; RED="#b6383d"; PURPLE="#805ca4"; MUTED="#536477"; GRID="#dce4ec"; BG="#f5f7fa"; WHITE="#ffffff"; BORDER="#d4dfe8"
PARAM_LIMITS={"m":(.10,.60,.01),"D":(5.,30.,.5),"A":(0.,15.,.1)}
SUPERS=str.maketrans("-+0123456789","⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹")

def fmt(value, digits=3, scientific=True):
    """German display formatting, no scientific e-notation."""
    v=float(value)
    if not math.isfinite(v):return "—"
    if scientific and v!=0 and (abs(v)<10**(-digits) or abs(v)>=1e5):
        exponent=int(math.floor(math.log10(abs(v))))
        return fmt(v/10**exponent,digits,False)+" · 10"+str(exponent).translate(SUPERS)
    if abs(v)<.5*10**(-digits):v=0.
    raw=f"{v:.{digits}f}"
    if digits:raw=raw.rstrip("0").rstrip(".")
    return raw.replace(".",",").replace("-","−")

def csv_number(v, digits=9):
    """Locale-independent CSV encoding, decimal comma and no e-notation."""
    s=f"{float(v):.{digits}f}".rstrip("0").rstrip(".")
    return ('0' if s in ('','-0') else s).replace('.',',')

def parse(value):
    s=str(value).strip().replace('−','-').replace(',','.')
    if not re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?",s):raise ValueError("Bitte eine Zahl eingeben.")
    n=float(s)
    if not math.isfinite(n):raise ValueError("Bitte eine endliche Zahl eingeben.")
    return n

def parse_count(value):
    v=parse(value)
    if not v.is_integer() or not 1<=v<=1000:raise ValueError("N muss eine ganze Zahl zwischen 1 und 1000 sein.")
    return int(v)

def amplitude_limit(m,D):
    # As in simulation 01: a multiple of 0.1 cm; extension never negative.
    return min(15.,math.floor(1000*m*G/D+1e-10)/10.)

@dataclass(frozen=True)
class Params:
    m:float=.25
    D:float=12.
    A:float=8.  # in cm
    def __post_init__(self):
        if not all(math.isfinite(v) for v in (self.m,self.D,self.A)):raise ValueError("Parameter müssen endlich sein.")
        if not .10<=self.m<=.60 or not 5<=self.D<=30:raise ValueError("m muss zwischen 0,10 und 0,60 kg, D zwischen 5 und 30 N/m liegen.")
        if not 0<=self.A<=amplitude_limit(self.m,self.D)+1e-10:raise ValueError("Amplitude außerhalb der zulässigen Grenze: 0 bis "+fmt(amplitude_limit(self.m,self.D),1)+" cm.")
    @property
    def omega(self):return math.sqrt(self.D/self.m)
    @property
    def period(self):return 2*math.pi/self.omega
    @property
    def frequency(self):return 1/self.period
    @property
    def extension(self):return self.m*G/self.D
    def changed(self,key,value):
        v=float(value)
        if not math.isfinite(v) or key not in PARAM_LIMITS:raise ValueError("Ungültiger Parameter.")
        lo,hi,_=PARAM_LIMITS[key]
        if key=='A':hi=amplitude_limit(self.m,self.D)
        if not lo<=v<=hi:raise ValueError(f"Erlaubter Bereich: {fmt(lo)} bis {fmt(hi)}.")
        d={'m':self.m,'D':self.D,'A':self.A};d[key]=v
        # When m or D changes, reduce amplitude only if the resulting spring would be compressed.
        d['A']=min(d['A'],amplitude_limit(d['m'],d['D']))
        return Params(**d)

DEFAULT=Params()

def model(p:Params,t):
    t=np.asarray(t,dtype=float);w=p.omega;A=p.A/100.;theta=w*t
    s=A*np.cos(theta);v=-A*w*np.sin(theta);a=-(w*w)*s
    return {'s':s,'v':v,'a':a,'extension':p.extension-s,'L':L0+p.extension-s,'Fres':-p.D*s}

class Clock:
    """One simulation time; the stopwatch accumulates simulated, not wall-clock seconds."""
    def __init__(self,now=None):
        self.t=0.;self.running=False;self.speed=1.;self.watch=0.;self.watch_running=False;self.last=time.monotonic() if now is None else float(now)
    def advance(self,now=None):
        now=time.monotonic() if now is None else float(now)
        if not math.isfinite(now):raise ValueError("Ungültige Zeit.")
        # Never roll a monotonic timestamp backwards.
        dt=max(0.,now-self.last);self.last=max(now,self.last)
        if self.running:
            ds=dt*self.speed;self.t+=ds
            if self.watch_running:self.watch+=ds
        return self.t
    def set_running(self,on,now=None):self.advance(now);self.running=bool(on)
    def set_speed(self,speed,now=None):
        if not math.isfinite(speed) or not .1<=speed<=2:raise ValueError("Tempo: 0,1 bis 2 ×.")
        self.advance(now);self.speed=float(speed)
    def watch_start(self,now=None):self.advance(now);self.watch_running=True
    def watch_stop(self,now=None):self.advance(now);self.watch_running=False
    def watch_reset(self,now=None):self.advance(now);self.watch_running=False;self.watch=0.
    def rewind(self,now=None):self.advance(now);self.t=0.;self.running=False;self.watch=0.;self.watch_running=False

@dataclass(frozen=True)
class Measurement:
    number:int;m:float;D:float;A:float;N:int;dt:float
    def __post_init__(self):
        Params(self.m,self.D,self.A)
        if self.A<=0:raise ValueError("Bei einer Amplitude von null ist keine Schwingung messbar. Wähle eine positive Amplitude.")
        if not isinstance(self.N,int) or not 1<=self.N<=1000:raise ValueError("N muss eine ganze Zahl zwischen 1 und 1000 sein.")
        if not math.isfinite(self.dt) or self.dt<.001:raise ValueError("Die gemessene Gesamtzeit muss mindestens 0,001 s betragen.")
    @property
    def T(self):return self.dt/self.N
    @property
    def T_theory(self):return Params(self.m,self.D,self.A).period

class Measurements:
    def __init__(self):self.rows=[];self.next_number=1
    def add(self,p,N,elapsed):
        # Stoppuhr/Marker zeigen Millisekunden. Store exactly that observed resolution.
        dt=round(float(elapsed),3);r=Measurement(self.next_number,p.m,p.D,p.A,N,dt)
        self.rows.append(r);self.next_number+=1;return r
    def edit(self,number,p,N,dt):
        r=Measurement(number,p.m,p.D,p.A,N,round(float(dt),3));i=next((i for i,x in enumerate(self.rows) if x.number==number),None)
        if i is None:raise ValueError("Messung nicht gefunden.")
        self.rows[i]=r;return r
    def delete(self,number):
        i=next((i for i,x in enumerate(self.rows) if x.number==number),None)
        if i is None:raise ValueError("Messung nicht gefunden.")
        del self.rows[i]
    def clear(self):self.rows.clear();self.next_number=1
    def get(self,n):return next(r for r in self.rows if r.number==n)
    def export(self,filename):
        with open(filename,'w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f,delimiter=';');w.writerow(['Messungsnummer','m / kg','D / (N/m)','ŝ / cm','N','Δt / s','T / s'])
            for r in self.rows:w.writerow([r.number,csv_number(r.m),csv_number(r.D),csv_number(r.A),r.N,csv_number(r.dt),csv_number(r.T)])

# Analysis variables are independent selectors; there is deliberately no automatic theory-based fit.
AXES={
 'Masse':(r'$m$ / kg',lambda r,T:r.m),
 'Richtgröße':(r'$D$ / N/m',lambda r,T:r.D),
 'Amplitude':(r'$\hat{s}$ / cm',lambda r,T:r.A),
 'Periodendauer':(r'$T$ / s',lambda r,T:T),
 'Periode quadriert':(r'$T^2$ / s$^2$',lambda r,T:T*T),
 'Wurzel Masse':(r'$\sqrt{m}$ / $\sqrt{\mathrm{kg}}$',lambda r,T:math.sqrt(r.m)),
 'Kehrwert Richtgröße':(r'$1/D$ / m/N',lambda r,T:1/r.D),
 'Kehrwert Wurzel Richtgröße':(r'$1/\sqrt{D}$ / $\sqrt{\mathrm{m/N}}$',lambda r,T:1/math.sqrt(r.D))}
AXIS_KEYS=list(AXES)
FIT_NAMES=['Keine','Lineare Ausgleichsgerade','Ursprungsgerade','Konstante Funktion','Wurzelfunktion','Umgekehrt proportionale Wurzelfunktion']

def xy(rows,x_key,y_key,theory=False):
    vals=[r.T_theory if theory else r.T for r in rows]
    return np.array([AXES[x_key][1](r,T) for r,T in zip(rows,vals)],float),np.array([AXES[y_key][1](r,T) for r,T in zip(rows,vals)],float)

@dataclass(frozen=True)
class Fit:
    name:str;a:float;b:float=0.
    def predict(self,x):
        x=np.asarray(x,float)
        if self.name==FIT_NAMES[1]:return self.a*x+self.b
        if self.name==FIT_NAMES[2]:return self.a*x
        if self.name==FIT_NAMES[3]:return np.full_like(x,self.a)
        if self.name==FIT_NAMES[4]:return self.a*np.sqrt(x)
        if self.name==FIT_NAMES[5]:return self.a/np.sqrt(x)
        raise ValueError('Keine Ausgleichsfunktion.')
    @property
    def formula(self):
        if self.name==FIT_NAMES[1]:return f'$y=a\\,x+b$     $a$ = {fmt(self.a,4)}, $b$ = {fmt(self.b,4)}'
        if self.name==FIT_NAMES[2]:return f'$y=a\\,x$     $a$ = {fmt(self.a,4)}'
        if self.name==FIT_NAMES[3]:return f'$y=c$     $c$ = {fmt(self.a,4)}'
        if self.name==FIT_NAMES[4]:return f'$y=a\\,\\sqrt{{x}}$     $a$ = {fmt(self.a,4)}'
        return f'$y=a/\\sqrt{{x}}$     $a$ = {fmt(self.a,4)}'

def calculate_fit(name,x,y):
    x=np.asarray(x,float);y=np.asarray(y,float)
    if name==FIT_NAMES[0]:return None
    if x.shape!=y.shape or x.ndim!=1 or len(x)<2 or not (np.all(np.isfinite(x)) and np.all(np.isfinite(y))):raise ValueError('Mindestens zwei gültige Messpunkte erforderlich.')
    if name==FIT_NAMES[1]:
        xc=x-x.mean();den=float(xc@xc)
        if den<=max(1.,float(np.max(np.abs(x))))**2*1e-24:raise ValueError('Die x-Werte müssen sich unterscheiden.')
        a=float(xc@(y-y.mean())/den);b=float(y.mean()-a*x.mean());return Fit(name,a,b)
    if name==FIT_NAMES[3]:return Fit(name,float(np.mean(y)))
    if name==FIT_NAMES[2]:z=x
    elif name==FIT_NAMES[4]:
        if np.any(x<0):raise ValueError('Wurzelfunktion: x muss ≥ 0 sein.')
        z=np.sqrt(x)
    elif name==FIT_NAMES[5]:
        if np.any(x<=0):raise ValueError('Umgekehrt proportionale Wurzelfunktion: x muss > 0 sein.')
        z=1/np.sqrt(x)
    else:raise ValueError('Unbekannte Ausgleichsfunktion.')
    den=float(z@z)
    if not math.isfinite(den) or den<1e-24:raise ValueError('Die x-Werte erlauben keine Bestimmung des Parameters.')
    a=float(z@y/den)
    if not math.isfinite(a):raise ValueError('Ausgleichsfunktion nicht bestimmbar.')
    return Fit(name,a)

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


# MathText renders every mathematical Tk label without Unicode font fallback.
class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk, filedialog, messagebox
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.tk,self.ttk,self.dialog,self.message=tk,ttk,filedialog,messagebox;self.root=root;self.Canvas=FigureCanvasTkAgg
        self.p=DEFAULT;self.clock=Clock();self.measurements=Measurements();self.mark=[0.,0.];self.drag=None;self.updating=False;self.last_plot_t=-1.;self.after_id=None;self.closed=False
        root.title('05 – Periodendauer und Richtgröße | Physik Kursstufe JG1/JG2');sw,sh=root.winfo_screenwidth(),root.winfo_screenheight();root.geometry(f'{min(1340,sw-32)}x{min(790,sh-46)}+10+10');root.minsize(min(980,sw-20),min(620,sh-20));root.configure(bg=BG);root.columnconfigure(0,weight=1);root.rowconfigure(1,weight=1)
        setup_math_typography(root);self.setup_style();self.status=tk.StringVar(value='Experimentiermodus: Miss die Periodendauer selbst mit Stoppuhr oder Zeitmarken.');self.mode=tk.StringVar(value='Experimentiermodus');self.nvar=tk.StringVar(value='5');self.window=tk.StringVar(value='10 s');self.xkey=tk.StringVar(value=AXIS_KEYS[0]);self.ykey=tk.StringVar(value=AXIS_KEYS[3]);self.fitname=tk.StringVar(value=FIT_NAMES[0]);self.theory_compare=tk.BooleanVar(value=False);self.paramvars={};self.scales={};self.entries={};self.markvars=[tk.StringVar(value='0,000'),tk.StringVar(value='0,000')];self.markscales=[]
        header=tk.Frame(root,bg=BG,padx=12,pady=6);header.grid(row=0,column=0,sticky='ew');header.columnconfigure(0,weight=1)
        tk.Label(header,text='05 – Periodendauer und Richtgröße',font=(UI_FONT,19,'bold'),bg=BG,fg='#203248',anchor='w').grid(row=0,column=0,sticky='w');tk.Label(header,text='Kursstufe JG1/JG2 · Virtuelles Federschwerependel',font=(UI_FONT,10),bg=BG,fg=MUTED,anchor='w').grid(row=1,column=0,sticky='w')
        box=ttk.Combobox(header,textvariable=self.mode,values=['Experimentiermodus','Demonstrationsmodus'],state='readonly',width=22,font=(UI_FONT,10));box.grid(row=0,column=1,rowspan=2,sticky='e');box.bind('<<ComboboxSelected>>',lambda _:self.mode_changed());self.mode_box=box
        self.tabs=ttk.Notebook(root);self.tabs.grid(row=1,column=0,sticky='nsew',padx=8,pady=(5,3));self.exp=ttk.Frame(self.tabs,padding=6);self.analysis=ttk.Frame(self.tabs,padding=6);self.tabs.add(self.exp,text='Experiment');self.tabs.add(self.analysis,text='Messwertauswertung');self.tabs.bind('<<NotebookTabChanged>>',self.tab_changed)
        ttk.Label(root,textvariable=self.status,style='Status.TLabel',padding=(10,4),anchor='w').grid(row=2,column=0,sticky='ew')
        self.build_experiment();self.build_analysis();self.sync_params();self.sync_marker();self.refresh_watch();self.update_theory();self.refresh_table();self.draw_experiment();self.draw_analysis();root.protocol('WM_DELETE_WINDOW',self.close);self.after_id=root.after(33,self.tick)
    def setup_style(self):
        ttk=self.ttk;style=ttk.Style(self.root);style.theme_use('clam');style.configure('.',font=(UI_FONT,10),background=BG,foreground=INK);style.configure('TFrame',background=BG);style.configure('Card.TFrame',background=WHITE);style.configure('TLabel',background=BG,foreground=INK);style.configure('Card.TLabel',background=WHITE,foreground=INK);style.configure('Muted.TLabel',background=WHITE,foreground=MUTED,font=(UI_FONT,9));style.configure('Strong.TLabel',background=WHITE,foreground=INK,font=(UI_FONT,10,'normal'));style.configure('Readout.TLabel',background=WHITE,foreground=BLUE,font=(UI_FONT,10,'normal'));style.configure('Status.TLabel',background='#e6eef4',foreground=MUTED,font=(UI_FONT,9));style.configure('TLabelframe',background=WHITE,bordercolor=BORDER,relief='solid',borderwidth=1);style.configure('TLabelframe.Label',background=WHITE,foreground=NAVY,font=(UI_FONT,12,'bold'));style.configure('TButton',padding=(7,5),background='#eef4f8',foreground=INK,bordercolor='#afc2d0');style.map('TButton',background=[('active','#dcebf4'),('disabled','#edf1f4')]);style.configure('Primary.TButton',background=BLUE,foreground=WHITE);style.map('Primary.TButton',background=[('active','#124a8b'),('disabled','#9db4ca')],foreground=[('disabled',WHITE)]);style.configure('TNotebook',background=BG,borderwidth=0);style.configure('TNotebook.Tab',padding=(15,5),background='#dce6ee',foreground=INK);style.map('TNotebook.Tab',background=[('selected',WHITE)],foreground=[('selected',NAVY)]);style.configure('Treeview',background=WHITE,fieldbackground=WHITE,rowheight=25,font=(UI_FONT,10),borderwidth=1);style.configure('Treeview.Heading',font=(UI_FONT,10,'normal'),background='#e8f0f7',foreground=INK);style.map('Treeview',background=[('selected','#c1d9f3')],foreground=[('selected',INK)]);style.configure('Card.TCheckbutton',background=WHITE,foreground=INK)
    def panel(self,parent,title,pad=8):return self.ttk.LabelFrame(parent,text=title,padding=pad)
    def button(self,parent,text,command,primary=False):return self.ttk.Button(parent,text=text,command=command,style='Primary.TButton' if primary else 'TButton')
    def label(self,parent,text='',variable=None,style='Card.TLabel',math_label=False,**kw):
        if math_label or '$' in text:
            color=kw.pop('foreground',BLUE if style=='Readout.TLabel' else MUTED if style=='Muted.TLabel' else INK)
            return MathLabel(parent,text=text,textvariable=variable,size=10,color=color,style=style,**kw)
        return self.ttk.Label(parent,text=text,textvariable=variable,style=style,**kw) if variable is not None else self.ttk.Label(parent,text=text,style=style,**kw)
    def build_experiment(self):
        tk,ttk=self.tk,self.ttk;f=self.exp;f.columnconfigure(0,weight=4,minsize=340);f.columnconfigure(1,weight=7,minsize=520);f.rowconfigure(0,weight=1)
        left=ttk.Frame(f);left.grid(row=0,column=0,sticky='nsew',padx=(0,5));left.columnconfigure(0,weight=1);left.rowconfigure(0,weight=1,minsize=200)
        motion=self.panel(left,'Federschwerependel',5);motion.grid(row=0,column=0,sticky='nsew',pady=(0,6));motion.rowconfigure(0,weight=1);motion.columnconfigure(0,weight=1)
        self.motion_fig=Figure(figsize=(3.9,2.4),dpi=100,facecolor=WHITE);self.motion_ax=self.motion_fig.add_axes([.012,.025,.975,.955]);self.motion_canvas=self.Canvas(self.motion_fig,master=motion);self.motion_canvas.get_tk_widget().grid(row=0,column=0,sticky='nsew');self.s_read=tk.StringVar();self.label(motion,variable=self.s_read,math_label=True,style='Muted.TLabel',anchor='center').grid(row=1,column=0,sticky='ew')
        par=self.panel(left,'Versuchsparameter',7);par.grid(row=1,column=0,sticky='ew');par.columnconfigure(1,weight=1)
        for i,(k,name,unit) in enumerate([('m','$m$ / kg','Masse'),('D','$D$ / N/m','Richtgröße'),('A','$\\hat{s}$ / cm','Amplitude')]):
            self.label(par,name).grid(row=i,column=0,sticky='w',padx=(0,7),pady=2);v=tk.StringVar();self.paramvars[k]=v;lo,hi,step=PARAM_LIMITS[k];s=ttk.Scale(par,from_=lo,to=hi,orient='horizontal',command=lambda x,key=k:self.slider_changed(key,x));s.grid(row=i,column=1,sticky='ew',padx=3,pady=4);self.scales[k]=s;e=ttk.Entry(par,width=8,textvariable=v,justify='right');e.grid(row=i,column=2,padx=(5,0),pady=2);self.entries[k]=e;e.bind('<Return>',lambda ev,key=k:self.commit_param(key));e.bind('<FocusOut>',lambda ev,key=k:self.commit_param(key));e.bind('<Escape>',lambda ev,key=k:self.sync_params())
        self.amp_hint=tk.StringVar();self.label(par,variable=self.amp_hint,style='Muted.TLabel').grid(row=3,column=0,columnspan=3,sticky='w',pady=(3,0))
        self.label(par,'Tempo').grid(row=4,column=0,sticky='w',pady=3);self.speedvar=tk.StringVar(value='1');self.speed_scale=ttk.Scale(par,from_=.1,to=2,orient='horizontal',command=self.speed_changed);self.speed_scale.grid(row=4,column=1,sticky='ew',padx=3,pady=4);self.speed_entry=ttk.Entry(par,width=8,textvariable=self.speedvar,justify='right');self.speed_entry.grid(row=4,column=2,padx=(5,0),pady=2);self.speed_entry.bind('<Return>',lambda _:self.commit_speed());self.speed_entry.bind('<FocusOut>',lambda _:self.commit_speed());self.label(par,'Wiedergabetempo × (physikalische Simulationszeit)',style='Muted.TLabel').grid(row=5,column=0,columnspan=3,sticky='w')
        action=ttk.Frame(par,style='Card.TFrame');action.grid(row=6,column=0,columnspan=3,sticky='ew',pady=(5,0));[action.columnconfigure(i,weight=1) for i in range(3)];self.play_btn=self.button(action,'Start',self.toggle,True);self.play_btn.grid(row=0,column=0,sticky='ew',padx=(0,3));self.rewind_btn=self.button(action,'Anfang',self.rewind);self.rewind_btn.grid(row=0,column=1,sticky='ew',padx=3);self.reset_btn=self.button(action,'Startwerte',self.reset_params);self.reset_btn.grid(row=0,column=2,sticky='ew',padx=(3,0))
        right=ttk.Frame(f);right.grid(row=0,column=1,sticky='nsew',padx=(5,0));right.columnconfigure(0,weight=1);right.rowconfigure(0,weight=1,minsize=215)
        chart=self.panel(right,'Zeitdiagramm',5);chart.grid(row=0,column=0,sticky='nsew',pady=(0,6));chart.columnconfigure(0,weight=1);chart.rowconfigure(1,weight=1)
        top=ttk.Frame(chart,style='Card.TFrame');top.grid(row=0,column=0,sticky='ew');top.columnconfigure(1,weight=1);self.label(top,'Zeitfenster:').grid(row=0,column=0,sticky='w',padx=(2,4));win=ttk.Combobox(top,textvariable=self.window,values=['5 s','10 s','20 s','40 s','60 s','120 s'],state='readonly',width=8);win.grid(row=0,column=1,sticky='w');win.bind('<<ComboboxSelected>>',lambda _:self.draw_experiment());self.t_read=tk.StringVar();self.label(top,variable=self.t_read,math_label=True,style='Strong.TLabel').grid(row=0,column=2,sticky='e',padx=4)
        self.time_fig=Figure(figsize=(7,3.0),dpi=100,facecolor=WHITE);self.time_ax=self.time_fig.add_axes([.10,.25,.87,.71]);self.time_canvas=self.Canvas(self.time_fig,master=chart);self.time_canvas.get_tk_widget().grid(row=1,column=0,sticky='nsew');self.time_canvas.get_tk_widget().bind('<Configure>',self.resize_time_plot,add='+');self.time_canvas.mpl_connect('button_press_event',self.chart_press);self.time_canvas.mpl_connect('motion_notify_event',self.chart_motion);self.time_canvas.mpl_connect('button_release_event',lambda _:setattr(self,'drag',None));
        markframe=ttk.Frame(chart,style='Card.TFrame');markframe.grid(row=2,column=0,sticky='ew',padx=2,pady=(0,1));markframe.columnconfigure(1,weight=1);markframe.columnconfigure(4,weight=1)
        for j in range(2):
            col=j*3;self.label(markframe,['$t_1$ / s','$t_2$ / s'][j],foreground=[PURPLE,GREEN][j]).grid(row=0,column=col,sticky='w',padx=(0,3));s=ttk.Scale(markframe,from_=0,to=0,orient='horizontal',command=lambda v,k=j:self.marker_changed(k,v));s.grid(row=0,column=col+1,sticky='ew',padx=3);self.markscales.append(s);e=ttk.Entry(markframe,textvariable=self.markvars[j],width=9,justify='right');e.grid(row=0,column=col+2,padx=(2,8));e.bind('<Return>',lambda ev,k=j:self.commit_marker(k));e.bind('<FocusOut>',lambda ev,k=j:self.commit_marker(k))
        self.delta_read=tk.StringVar();self.label(markframe,variable=self.delta_read,math_label=True,style='Strong.TLabel').grid(row=1,column=0,columnspan=6,sticky='w',pady=(3,0));self.marker_hint=tk.StringVar(value='Zeitmarken mit der Maus ziehen oder über Regler/Eingabefeld setzen.');self.label(markframe,variable=self.marker_hint,style='Muted.TLabel',wraplength=640).grid(row=2,column=0,columnspan=6,sticky='w')
        watch=self.panel(right,'Virtuelle Stoppuhr und Messwertaufnahme',8);watch.grid(row=1,column=0,sticky='ew');watch.columnconfigure(1,weight=1);watch.columnconfigure(3,weight=1);self.watch_read=tk.StringVar();self.label(watch,variable=self.watch_read,math_label=True,style='Readout.TLabel').grid(row=0,column=0,columnspan=2,sticky='w');self.watch_state=tk.StringVar();self.label(watch,variable=self.watch_state,style='Muted.TLabel').grid(row=0,column=2,columnspan=2,sticky='e')
        wactions=ttk.Frame(watch,style='Card.TFrame');wactions.grid(row=1,column=0,columnspan=4,sticky='ew',pady=(4,4));[wactions.columnconfigure(i,weight=1) for i in range(3)];self.watch_start_btn=self.button(wactions,'Stoppuhr Start',self.watch_start,True);self.watch_start_btn.grid(row=0,column=0,sticky='ew',padx=(0,3));self.watch_stop_btn=self.button(wactions,'Stopp',self.watch_stop);self.watch_stop_btn.grid(row=0,column=1,sticky='ew',padx=3);self.watch_reset_btn=self.button(wactions,'Null',self.watch_reset);self.watch_reset_btn.grid(row=0,column=2,sticky='ew',padx=(3,0))
        self.label(watch,'Schwingungen $N$:').grid(row=2,column=0,sticky='w',padx=(0,5));self.n_entry=ttk.Entry(watch,textvariable=self.nvar,width=7,justify='right');self.n_entry.grid(row=2,column=1,sticky='w');self.n_entry.bind('<Return>',lambda _:self.refresh_watch());self.n_entry.bind('<FocusOut>',lambda _:self.refresh_watch());self.meas_read=tk.StringVar();self.label(watch,variable=self.meas_read,math_label=True,style='Strong.TLabel').grid(row=2,column=2,columnspan=2,sticky='e')
        rec=ttk.Frame(watch,style='Card.TFrame');rec.grid(row=3,column=0,columnspan=4,sticky='ew',pady=(5,0));rec.columnconfigure(0,weight=1);rec.columnconfigure(1,weight=1);self.record_btn=self.button(rec,'Stoppuhrmessung übernehmen',lambda:self.record('watch'),True);self.record_btn.grid(row=0,column=0,sticky='ew',padx=(0,3));self.marks_btn=self.button(rec,'Messung aus Zeitmarken übernehmen',lambda:self.record('marks'));self.marks_btn.grid(row=0,column=1,sticky='ew',padx=(3,0));self.label(watch,'Die Stoppuhr misst Simulationszeit; bei Pause der Bewegung läuft sie nicht weiter.',style='Muted.TLabel',wraplength=680).grid(row=4,column=0,columnspan=4,sticky='w',pady=(4,0));self.theory_text=tk.StringVar();self.theory_label=self.label(watch,variable=self.theory_text,math_label=True,style='Strong.TLabel',foreground=GREEN,wraplength=630);self.theory_label.grid(row=5,column=0,columnspan=4,sticky='w',pady=(3,0));self.theory_label.grid_remove()
        self.make_motion_artists();self.make_time_artists()
    def build_analysis(self):
        tk,ttk=self.tk,self.ttk;f=self.analysis;f.columnconfigure(0,weight=6,minsize=505);f.columnconfigure(1,weight=5,minsize=360);f.rowconfigure(0,weight=1)
        table=self.panel(f,'Messwerttabelle',7);table.grid(row=0,column=0,sticky='nsew',padx=(0,5));table.columnconfigure(0,weight=1);table.rowconfigure(1,weight=1);self.count_text=tk.StringVar();self.label(table,variable=self.count_text,style='Muted.TLabel').grid(row=0,column=0,columnspan=2,sticky='w',pady=(0,5));cols=('nr','m','D','A','N','dt','T');self.tree=ttk.Treeview(table,columns=cols,show='headings',selectmode='browse');heading=['Nr.','$m$ / kg','$D$ / N/m','$\\hat{s}$ / cm','$N$','$\\Delta t$ / s','$T$ / s'];widths=[46,78,88,72,48,93,95];
        self.heading_images={}
        for k,title,w in zip(cols,heading,widths):
            self.heading_images[k]=math_photo(self.tree,title,size=10,color=INK)
            self.tree.heading(k,image=self.heading_images[k],text='',anchor='center')
            self.tree.column(k,width=w,minwidth=max(42,w-20),anchor='e',stretch=True)
        self.tree.grid(row=1,column=0,sticky='nsew');ys=ttk.Scrollbar(table,orient='vertical',command=self.tree.yview);ys.grid(row=1,column=1,sticky='ns');self.tree.configure(yscrollcommand=ys.set);xs=ttk.Scrollbar(table,orient='horizontal',command=self.tree.xview);xs.grid(row=2,column=0,sticky='ew');self.tree.configure(xscrollcommand=xs.set);self.tree.bind('<Double-1>',lambda _:self.edit_selected());self.tree.bind('<<TreeviewSelect>>',lambda _:self.refresh_selection())
        a=ttk.Frame(table,style='Card.TFrame');a.grid(row=3,column=0,columnspan=2,sticky='ew',pady=(7,0));[a.columnconfigure(i,weight=1) for i in range(2)];self.edit_btn=self.button(a,'Ausgewählte Messung bearbeiten',self.edit_selected);self.edit_btn.grid(row=0,column=0,sticky='ew',padx=(0,3),pady=2);self.delete_btn=self.button(a,'Ausgewählte Messung löschen',self.delete_selected);self.delete_btn.grid(row=0,column=1,sticky='ew',padx=(3,0),pady=2);self.clear_btn=self.button(a,'Alle Messwerte löschen',self.clear_table);self.clear_btn.grid(row=1,column=0,sticky='ew',padx=(0,3),pady=2);self.csv_btn=self.button(a,'CSV exportieren',self.export_csv,True);self.csv_btn.grid(row=1,column=1,sticky='ew',padx=(3,0),pady=2);self.label(table,'Die Periodendauer wird aus Gesamtzeit und Schwingungszahl berechnet. Änderungen am Versuch verändern die Tabelle nicht.',style='Muted.TLabel',wraplength=500).grid(row=4,column=0,columnspan=2,sticky='w',pady=(5,0))
        graph=self.panel(f,'Grafische Auswertung',7);graph.grid(row=0,column=1,sticky='nsew',padx=(5,0));graph.columnconfigure(0,weight=1);graph.rowconfigure(3,weight=1)
        opt=ttk.Frame(graph,style='Card.TFrame');opt.grid(row=0,column=0,sticky='ew');opt.columnconfigure(1,weight=1);opt.columnconfigure(3,weight=1);self.label(opt,'$x$-Achse:').grid(row=0,column=0,sticky='w',padx=(0,3));self.x_box=ttk.Combobox(opt,values=AXIS_KEYS,textvariable=self.xkey,state='readonly',width=24);self.x_box.grid(row=0,column=1,columnspan=3,sticky='ew');self.label(opt,'$y$-Achse:').grid(row=1,column=0,sticky='w',padx=(0,3));self.y_box=ttk.Combobox(opt,values=AXIS_KEYS,textvariable=self.ykey,state='readonly',width=24);self.y_box.grid(row=1,column=1,columnspan=3,sticky='ew');self.x_box.bind('<<ComboboxSelected>>',lambda _:self.draw_analysis());self.y_box.bind('<<ComboboxSelected>>',lambda _:self.draw_analysis());self.label(opt,'Ausgleich:').grid(row=2,column=0,sticky='w',pady=(6,0));self.fit_box=ttk.Combobox(opt,values=FIT_NAMES,textvariable=self.fitname,state='readonly',width=28);self.fit_box.grid(row=2,column=1,columnspan=3,sticky='ew',pady=(6,0));self.fit_box.bind('<<ComboboxSelected>>',lambda _:self.draw_analysis());self.theory_cb=ttk.Checkbutton(graph,text='Theoretische Vergleichspunkte anzeigen',variable=self.theory_compare,style='Card.TCheckbutton',command=self.draw_analysis);self.theory_cb.grid(row=1,column=0,sticky='w',pady=(5,1));self.theory_cb.grid_remove();self.fit_read=tk.StringVar();self.label(graph,variable=self.fit_read,math_label=True,style='Muted.TLabel',wraplength=440).grid(row=2,column=0,sticky='ew',pady=(5,1));self.analysis_fig=Figure(figsize=(5.4,4.2),dpi=100,facecolor=WHITE);self.analysis_ax=self.analysis_fig.add_axes([.15,.16,.80,.79]);self.analysis_canvas=self.Canvas(self.analysis_fig,master=graph);self.analysis_canvas.get_tk_widget().grid(row=3,column=0,sticky='nsew');self.label(graph,'Achsen und Ausgleichsfunktion frei wählen. Es werden nur aufgenommene Messpunkte verwendet.',style='Muted.TLabel',wraplength=450).grid(row=4,column=0,sticky='w',pady=(3,3));self.image_btn=self.button(graph,'Auswertungsdiagramm als Bild speichern',self.export_image,True);self.image_btn.grid(row=5,column=0,sticky='ew',pady=(1,0))
    def make_motion_artists(self):
        ax=self.motion_ax;ax.axis('off');ax.set(xlim=(0,1.30));self.support=[]
        for x in [.24,.70]:
            ax.plot([x-.12,x+.12],[0,0],color=INK,lw=2);ax.text(x,-5,'unbelastet' if x==.24 else 'Bewegung',ha='center',va='bottom',fontsize=9,color=MUTED)
        self.spring0,=ax.plot([],[],color=MUTED,lw=1.35);self.spring1,=ax.plot([],[],color=INK,lw=1.6);self.mass=Rectangle((.63,0),.14,8,fc='#78aa93',ec=INK,lw=1.35,zorder=3);ax.add_patch(self.mass);self.label_mass=ax.text(.70,0,r'$m$',color=INK,ha='center',va='center',fontsize=10,zorder=4);self.free_line,=ax.plot([],[],color=MUTED,ls=':',lw=.9);self.eq_line,=ax.plot([],[],color=BLUE,ls='--',lw=1);self.free_text=ax.text(.025,0,r'$l_0$',color=MUTED,fontsize=9,va='bottom');self.eq_text=ax.text(.36,0,'Ruhelage',color=BLUE,fontsize=9,ha='right',va='center');self.s_arrow=FancyArrowPatch((.83,0),(.83,1),arrowstyle='-|>',mutation_scale=12,color=PURPLE,lw=1.7);ax.add_patch(self.s_arrow);self.s_text=ax.text(.855,0,r'$s$',color=PURPLE,fontsize=11,va='center');self.ruler=[];self.ruler_key=None
    def resize_time_plot(self,event):
        bottom=max(.10,min(.34,46/max(event.height,1)))
        self.time_ax.set_position([.10,bottom,.87,.96-bottom]);self.time_canvas.draw_idle()
    def make_time_artists(self):
        ax=self.time_ax;ax.set_xlabel(r'$t$ / s',labelpad=4);ax.set_ylabel(r'$s$ / cm');ax.grid(True,color=GRID,lw=.8);ax.axhline(0,color=MUTED,lw=.8);ax.tick_params(labelsize=9);ax.xaxis.set_major_locator(MaxNLocator(8));ax.yaxis.set_major_locator(MaxNLocator(5));formatter=FuncFormatter(lambda v,_:fmt(v,2,False));ax.xaxis.set_major_formatter(formatter);ax.yaxis.set_major_formatter(formatter);[sp.set_color(BORDER) for sp in ax.spines.values()];self.trace,=ax.plot([],[],color=BLUE,lw=2.1);self.point,=ax.plot([],[],'o',color=BLUE,ms=5);self.vlines=[ax.axvline(0,color=c,lw=1.45,ls='--') for c in (PURPLE,GREEN)];self.vlabels=[ax.annotate(r'$t_'+str(i+1)+'$',xy=(0,1),xycoords=('data','axes fraction'),xytext=(4,-5),textcoords='offset points',ha='left',va='top',color=c,fontsize=10,bbox=dict(facecolor='white',edgecolor='none',alpha=.9,pad=1)) for i,c in enumerate((PURPLE,GREEN))]
    def sync_params(self):
        self.updating=True
        try:
            for k in ('m','D','A'):
                val=getattr(self.p,k);hi=amplitude_limit(self.p.m,self.p.D) if k=='A' else PARAM_LIMITS[k][1];self.scales[k].configure(to=hi);self.scales[k].set(val);self.paramvars[k].set(fmt(val,3,False).replace('−','-'))
            self.amp_hint.set('Zulässige Amplitude: 0 bis '+fmt(amplitude_limit(self.p.m,self.p.D),1)+' cm (Feder wird nicht gestaucht).');self.speed_scale.set(self.clock.speed);self.speedvar.set(fmt(self.clock.speed,2,False))
        finally:self.updating=False
    def slider_changed(self,k,v):
        if self.updating:return
        lo,hi,step=PARAM_LIMITS[k];v=max(lo,min(hi,round((float(v)-lo)/step)*step+lo));v=round(v,8)
        if k=='A':v=min(v,amplitude_limit(self.p.m,self.p.D))
        if abs(v-getattr(self.p,k))<1e-10:return
        self.change_param(k,v)
    def commit_param(self,k):
        if self.updating:return
        try:v=parse(self.paramvars[k].get())
        except ValueError as e:self.status.set(str(e));self.sync_params();return
        if abs(v-getattr(self.p,k))<1e-12:self.sync_params();return
        self.change_param(k,v)
    def change_param(self,k,v):
        try:p=self.p.changed(k,v)
        except ValueError as e:self.status.set(str(e));self.sync_params();return
        if p==self.p:self.sync_params();return
        clamped=p.A<self.p.A-1e-10 and k in ('m','D');self.p=p;self.clock.rewind();self.mark=[0.,0.];self.sync_params();self.sync_marker();self.refresh_watch();self.update_theory();self.update_play();self.draw_experiment();self.status.set(('Amplitude an zulässige Grenze angepasst; ' if clamped else '')+'neuer Versuch: Zeit und Stoppuhr auf null. Gespeicherte Messwerte bleiben erhalten.')
    def speed_changed(self,v):
        if self.updating:return
        speed=round(max(.1,min(2,round(float(v)*20)/20)),2)
        self.clock.set_speed(speed);self.updating=True;self.speed_scale.set(speed);self.speedvar.set(fmt(speed,2,False));self.updating=False;self.refresh_watch()
    def commit_speed(self):
        if self.updating:return
        try:self.clock.set_speed(parse(self.speedvar.get()));self.sync_params();self.refresh_watch()
        except ValueError as e:self.status.set(str(e));self.sync_params()
    def toggle(self):self.clock.set_running(not self.clock.running);self.update_play();self.refresh_watch();self.draw_experiment()
    def update_play(self):self.play_btn.configure(text='Pause' if self.clock.running else 'Start')
    def rewind(self):self.clock.rewind();self.mark=[0.,0.];self.sync_marker();self.refresh_watch();self.update_play();self.draw_experiment();self.status.set('Bewegung und Stoppuhr am Anfang; Messwerttabelle unverändert.')
    def reset_params(self):self.p=DEFAULT;self.clock.rewind();self.clock.set_speed(1.);self.mark=[0.,0.];self.nvar.set('5');self.window.set('10 s');self.sync_params();self.sync_marker();self.refresh_watch();self.update_theory();self.update_play();self.draw_experiment();self.status.set('Startwerte wiederhergestellt; gespeicherte Messwerte bleiben erhalten.')
    def watch_start(self):self.clock.watch_start();self.refresh_watch();self.status.set('Stoppuhr gestartet. Die Bewegung kann unabhängig gestartet oder pausiert werden.')
    def watch_stop(self):self.clock.watch_stop();self.refresh_watch();self.status.set('Stoppuhr gestoppt. Gib die gezählte Schwingungsanzahl ein und übernimm die Messung.')
    def watch_reset(self):self.clock.watch_reset();self.refresh_watch();self.status.set('Stoppuhr zurückgesetzt; gespeicherte Messungen bleiben erhalten.')
    def refresh_watch(self):
        self.watch_read.set('$\\Delta t$ = '+f'{self.clock.watch:.3f}'.replace('.',',')+' s');self.watch_state.set(('läuft in Simulationszeit' if self.clock.running else 'wartet auf Bewegung') if self.clock.watch_running else 'gestoppt')
        self.watch_start_btn.configure(state='disabled' if self.clock.watch_running else 'normal');self.watch_stop_btn.configure(state='normal' if self.clock.watch_running else 'disabled')
        try:n=parse_count(self.nvar.get());dt=round(self.clock.watch,3);T=dt/n;valid=True
        except ValueError:n=0;dt=0.;T=0.;valid=False
        self.meas_read.set('$T_{\\mathrm{mess}}$ = '+fmt(T,4)+' s' if valid and not self.clock.watch_running and dt>=.001 else '$T_{\\mathrm{mess}}$ = —')
        self.record_btn.configure(state='normal' if valid and not self.clock.watch_running and dt>=.001 and self.p.A>0 else 'disabled');self.marks_btn.configure(state='normal' if valid and round(abs(self.mark[1]-self.mark[0]),3)>=.001 and self.p.A>0 else 'disabled')
    def sync_marker(self):
        was=self.updating;self.updating=True
        try:
            for i,s in enumerate(self.markscales):s.configure(to=max(self.clock.t,0.001));s.set(self.mark[i]);self.markvars[i].set(f'{self.mark[i]:.3f}'.replace('.',','))
        finally:self.updating=was
        self.delta_read.set('$\\Delta t = |t_2-t_1|$ = '+f'{abs(self.mark[1]-self.mark[0]):.3f}'.replace('.',',')+' s')
    def update_marker_ranges(self):
        was=self.updating;self.updating=True
        try:
            for i,s in enumerate(self.markscales):s.configure(to=max(self.clock.t,.001));s.set(self.mark[i])
        finally:self.updating=was
    def marker_changed(self,i,v):
        if self.updating:return
        self.mark[i]=min(self.clock.t,max(0.,float(v)));self.sync_marker();self.refresh_watch();self.draw_experiment()
    def commit_marker(self,i):
        if self.updating:return
        try:v=parse(self.markvars[i].get());
        except ValueError as e:self.status.set(str(e));self.sync_marker();return
        if v<0 or v>self.clock.t+.0005:self.status.set('Zeitmarken müssen zwischen 0 und bereits erreichter Simulationszeit liegen.');self.sync_marker();return
        self.mark[i]=min(self.clock.t,v);self.sync_marker();self.refresh_watch();self.draw_experiment()
    def chart_press(self,event):
        if event.inaxes!=self.time_ax or event.xdata is None or event.button!=1:return
        x=max(0.,min(self.clock.t,event.xdata));self.drag=min(range(2),key=lambda i:(abs(self.mark[i]-x),-i if self.mark[0]==self.mark[1] else i));self.mark[self.drag]=x;self.sync_marker();self.refresh_watch();self.draw_experiment()
    def chart_motion(self,event):
        if self.drag is None or event.inaxes!=self.time_ax or event.xdata is None:return
        self.mark[self.drag]=max(0.,min(self.clock.t,event.xdata));self.sync_marker();self.refresh_watch();self.draw_experiment()
    def record(self,source):
        try:
            if source=='watch' and self.clock.watch_running:raise ValueError('Stoppuhr zuerst stoppen.')
            N=parse_count(self.nvar.get());elapsed=self.clock.watch if source=='watch' else abs(self.mark[1]-self.mark[0]);r=self.measurements.add(self.p,N,elapsed)
        except ValueError as e:self.status.set(str(e));return
        self.nvar.set(str(N));self.refresh_table();self.draw_analysis();self.status.set(f'Messung {r.number} übernommen: Messzeit {fmt(r.dt)} s, Periodendauer {fmt(r.T,4)} s. Weitere Messwerte in der Auswertung.');return r
    def refresh_table(self):
        selected=self.tree.selection();sel=selected[0] if selected else None;self.tree.delete(*self.tree.get_children());
        for r in self.measurements.rows:self.tree.insert('', 'end',iid=str(r.number),values=(r.number,fmt(r.m,3,False),fmt(r.D,3,False),fmt(r.A,3,False),r.N,fmt(r.dt,3,False),fmt(r.T,5)))
        if sel and self.tree.exists(sel):self.tree.selection_set(sel)
        self.count_text.set(f'{len(self.measurements.rows)} gespeicherte Messungen · Auswahl durch Klick; Doppelklick zum Bearbeiten.');self.refresh_selection()
    def refresh_selection(self):
        yes=bool(self.tree.selection());self.edit_btn.configure(state='normal' if yes else 'disabled');self.delete_btn.configure(state='normal' if yes else 'disabled');state='normal' if self.measurements.rows else 'disabled';self.csv_btn.configure(state=state);self.clear_btn.configure(state=state)
    def selected_number(self):
        s=self.tree.selection();return int(s[0]) if s else None
    def edit_selected(self):
        n=self.selected_number();
        if n is None:return None
        r=self.measurements.get(n);tk,ttk=self.tk,self.ttk;d=tk.Toplevel(self.root);d.title('Messung '+str(n)+' bearbeiten');d.transient(self.root);d.resizable(False,False);d.grab_set();pane=ttk.Frame(d,padding=14);pane.grid();fields={}
        for i,(key,label,val) in enumerate([('m','$m$ / kg',r.m),('D','$D$ / N/m',r.D),('A','$\\hat{s}$ / cm',r.A),('N','$N$',r.N),('dt','$\\Delta t$ / s',r.dt)]):
            MathLabel(pane,text=label,size=10,color=INK).grid(row=i,column=0,sticky='w',padx=(0,12),pady=4);v=tk.StringVar(value=fmt(val,3,False).replace('−','-'));e=ttk.Entry(pane,textvariable=v,width=15,justify='right');e.grid(row=i,column=1,sticky='ew',pady=4);fields[key]=v
        err=tk.StringVar();MathLabel(pane,text='$T$ wird aus $\\Delta t$ und $N$ berechnet.',size=10,color=MUTED).grid(row=5,column=0,columnspan=2,sticky='w',pady=3);ttk.Label(pane,textvariable=err,foreground=RED,wraplength=285).grid(row=6,column=0,columnspan=2,sticky='w')
        def save():
            try:p=Params(parse(fields['m'].get()),parse(fields['D'].get()),parse(fields['A'].get()));self.measurements.edit(n,p,parse_count(fields['N'].get()),parse(fields['dt'].get()))
            except ValueError as e:err.set(str(e));return
            d.destroy();self.refresh_table();self.draw_analysis();self.status.set(f'Messung {n} bearbeitet; Periodendauer aus Messzeit und Schwingungszahl neu berechnet.')
        btn=ttk.Button(pane,text='Speichern',command=save,style='Primary.TButton');btn.grid(row=7,column=0,sticky='ew',pady=(5,0),padx=(0,4));ttk.Button(pane,text='Abbrechen',command=d.destroy).grid(row=7,column=1,sticky='ew',pady=(5,0));d.bind('<Return>',lambda _:save());d.bind('<Escape>',lambda _:d.destroy());self.edit_dialog=d;self.edit_fields=fields;self.edit_save=save;return d
    def delete_selected(self):
        n=self.selected_number()
        if n is None:return
        self.measurements.delete(n);self.refresh_table();self.draw_analysis();self.status.set(f'Messung {n} gelöscht.')
    def clear_table(self):
        if self.measurements.rows and self.message.askyesno('Messwerte löschen','Alle gespeicherten Messwerte löschen?',parent=self.root):self.measurements.clear();self.refresh_table();self.draw_analysis();self.status.set('Messwerttabelle zurückgesetzt.')
    def export_csv(self,path=None):
        if not self.measurements.rows:self.status.set('Keine Messwerte zum Exportieren vorhanden.');return
        path=path or self.dialog.asksaveasfilename(parent=self.root,title='Messwerte exportieren',defaultextension='.csv',initialfile='Periodendauer_Messwerte.csv',filetypes=[('CSV (Excel-kompatibel)','*.csv'),('Alle Dateien','*.*')]);
        if not path:return
        try:self.measurements.export(path);self.status.set('CSV exportiert: '+Path(path).name)
        except (OSError,ValueError) as e:self.message.showerror('CSV-Export',str(e),parent=self.root)
    def export_image(self,path=None):
        path=path or self.dialog.asksaveasfilename(parent=self.root,title='Auswertungsdiagramm speichern',defaultextension='.png',initialfile='Periodendauer_Auswertung.png',filetypes=[('PNG-Bild','*.png'),('SVG-Vektorgrafik','*.svg'),('PDF','*.pdf')]);
        if not path:return
        try:
            if self.active_fit is not None:self.analysis_ax.set_title(self.active_fit.formula,fontsize=9,loc='left',pad=8)
            self.analysis_fig.savefig(path,dpi=180,bbox_inches='tight',facecolor=WHITE);self.status.set('Diagramm exportiert: '+Path(path).name)
        except (OSError,ValueError) as e:self.message.showerror('Diagrammexport',str(e),parent=self.root)
        finally:self.analysis_ax.set_title('',loc='left');self.analysis_canvas.draw_idle()
    def mode_changed(self):self.update_theory();self.draw_analysis();self.status.set('Demonstrationsmodus: theoretische Werte und optionale Vergleichspunkte.' if self.mode.get()=='Demonstrationsmodus' else 'Experimentiermodus: nur Messwerte, keine theoretische Funktionsvorgabe.')
    def update_theory(self):
        demo=self.mode.get()=='Demonstrationsmodus'
        if demo:
            self.theory_text.set(f'$T_{{\\mathrm{{th}}}}$ = {fmt(self.p.period,4)} s   ·   $f$ = {fmt(self.p.frequency,4)} Hz   ·   $\\omega$ = {fmt(self.p.omega,4)} rad/s\n$T = 2\\pi\\sqrt{{m/D}}$');self.theory_label.grid();self.theory_cb.grid()
        else:self.theory_compare.set(False);self.theory_label.grid_remove();self.theory_cb.grid_remove()
    def tab_changed(self,_=None):
        if not hasattr(self,'analysis_ax'):return
        if self.tabs.select()==str(self.analysis):
            if self.clock.running:self.clock.set_running(False);self.update_play();self.refresh_watch();self.status.set('Bewegung für die Messwertauswertung pausiert. Die Stoppuhr misst weiter, sobald die Bewegung fortgesetzt wird.')
            self.refresh_table();self.draw_analysis()
        else:self.draw_experiment();self.refresh_watch()
    def draw_motion(self,z):
        ax=self.motion_ax;p=self.p;s=float(z['s'])*100;len0=L0*100;eq=(L0+p.extension)*100;cur=float(z['L'])*100;bodyh=max(5.,min(10.,.08*(eq+p.A+10)));bottom=eq+p.A+bodyh+12.;ax.set_ylim(bottom,-12.)
        def spring_data(x,length):
            lead=min(3.,length*.11);u=np.linspace(0,1,300);xs=x+.034*np.sin(2*np.pi*14*u)*np.sin(np.pi*u)**.25;ys=lead+(length-2*lead)*u;return np.r_[x,x,xs,x,x],np.r_[0,lead,ys,length-lead,length]
        self.spring0.set_data(*spring_data(.24,len0));self.spring1.set_data(*spring_data(.70,cur));self.mass.set_xy((.63,cur));self.mass.set_height(bodyh);yc=cur+bodyh/2;ye=eq+bodyh/2;self.label_mass.set_position((.70,yc));self.free_line.set_data([.07,1.13],[len0,len0]);self.free_text.set_position((.05,len0));self.eq_line.set_data([.37,1.23],[ye,ye]);self.eq_text.set_position((.50,ye-2));self.s_arrow.set_positions((.83,ye),(.83,yc));self.s_arrow.set_visible(abs(s)>.001);self.s_text.set_position((.85,(yc+ye)/2));self.s_text.set_text(r'$s$' if abs(s)>.001 else r'$s=0$')
        key=(p,round(bodyh,3));
        if key!=self.ruler_key:
            for artist in self.ruler:artist.remove()
            self.ruler=[];self.ruler_key=key;top=max(5,p.A*1.18);step=2 if top<=7 else 5;extent=math.ceil(top/step)*step;vals=np.arange(-extent,extent+step,step)
            line,=ax.plot([1.06,1.06],[ye-extent,ye+extent],color=MUTED,lw=.9);self.ruler.append(line)
            for v in vals:
                line,=ax.plot([1.045,1.075],[ye-v,ye-v],color=MUTED,lw=.9);self.ruler.append(line);self.ruler.append(ax.text(1.085,ye-v,fmt(v,0,False),fontsize=8,color=MUTED,va='center',ha='left'))
            self.ruler.append(ax.text(1.06,ye-extent-3,r'$s$ / cm',ha='center',fontsize=8.5,color=MUTED,va='bottom'));self.ruler.append(ax.text(.02,bottom-3,'Unbelastete Länge: 30 cm',color=MUTED,fontsize=8.3,va='bottom'));self.ruler.append(ax.text(.72,bottom-3,r'$s>0$ nach oben',color=PURPLE,fontsize=8.3,va='bottom',ha='center'))
        self.s_read.set('$s$ = '+fmt(s,2,False)+' cm · Ruhelage: Federverlängerung '+fmt(p.extension*100,2,False)+' cm');self.motion_canvas.draw_idle()
    def draw_experiment(self):
        if self.closed:return
        p=self.p;t=self.clock.t;z=model(p,t);self.draw_motion(z);ax=self.time_ax;window=float(self.window.get().split()[0]);start=max(0.,t-window);stop=start+window;self.trace.set_data([],[]) if t<=0 else None
        if t>=start:
            n=max(2,min(16000,int((t-start)/p.period*48)+2));ts=np.linspace(start,t,n);ys=model(p,ts)['s']*100.;self.trace.set_data(ts,ys)
        self.point.set_data([t],[float(z['s'])*100]);ax.set_xlim(start,stop);limit=max(1.,p.A*1.2);ax.set_ylim(-limit,limit)
        for i,v in enumerate(self.mark):
            visible=start<=v<=t+1e-10;self.vlines[i].set_xdata([v,v]);self.vlines[i].set_visible(visible);self.vlabels[i].xy=(v,1);self.vlabels[i].set_visible(visible)
        # If both marks coincide, distinguish their labels by opposite sides.
        self.vlabels[0].set_ha('right' if abs(self.mark[0]-self.mark[1])<window*0.035 or self.mark[0]>stop-window*.07 else 'left');self.vlabels[0].set_position((-4,-5) if self.vlabels[0].get_ha()=='right' else (4,-5));self.vlabels[1].set_ha('right' if self.mark[1]>stop-window*.07 else 'left');self.vlabels[1].set_position((-4,-19) if abs(self.mark[0]-self.mark[1])<window*.035 and self.vlabels[1].get_ha()=='right' else ((-4,-5) if self.vlabels[1].get_ha()=='right' else (4,-5)))
        self.marker_hint.set('Zeitmarke außerhalb des Zeitfensters: größeres Fenster wählen oder Zeitmarke verschieben.' if any(v<start-1e-8 for v in self.mark) else 'Zeitmarken mit der Maus ziehen oder über Regler/Eingabefeld setzen.');self.t_read.set('Simulationszeit  $t$ = '+f'{t:.3f}'.replace('.',',')+' s');self.time_canvas.draw_idle()
    def draw_analysis(self):
        ax=self.analysis_ax;ax.clear();xk=self.xkey.get();yk=self.ykey.get();x,y=xy(self.measurements.rows,xk,yk);ax.set_xlabel(AXES[xk][0]);ax.set_ylabel(AXES[yk][0]);ax.grid(True,color=GRID,lw=.8);ax.set_axisbelow(True);ax.tick_params(labelsize=9);ax.xaxis.set_major_locator(MaxNLocator(6));ax.yaxis.set_major_locator(MaxNLocator(6));formatter=FuncFormatter(lambda v,_:fmt(v,4));ax.xaxis.set_major_formatter(formatter);ax.yaxis.set_major_formatter(formatter);[s.set_color(BORDER) for s in ax.spines.values()]
        self.fit_read.set('Keine Ausgleichsfunktion ausgewählt.');self.active_fit=None
        if len(x):
            ax.scatter(x,y,color=BLUE,s=36,label='Messwerte',zorder=3)
            if self.fitname.get()!=FIT_NAMES[0]:
                try:
                    fit=calculate_fit(self.fitname.get(),x,y);self.active_fit=fit;lo=float(np.min(x));hi=float(np.max(x));
                    if fit.name in (FIT_NAMES[2],FIT_NAMES[4]) and lo>=0:lo=0.
                    if hi<=lo:lo=max(lo*.9,1e-8) if fit.name==FIT_NAMES[5] else lo-max(.1,abs(lo)*.1);hi=hi+max(.1,abs(hi)*.1)
                    if fit.name==FIT_NAMES[4]:lo=max(0.,lo)
                    if fit.name==FIT_NAMES[5]:lo=max(lo,1e-10)
                    xx=np.linspace(lo,hi,300);ax.plot(xx,fit.predict(xx),color=GREEN,lw=2,label='Ausgleichsfunktion');self.fit_read.set(fit.formula)
                except ValueError as e:self.fit_read.set(str(e))
            if self.mode.get()=='Demonstrationsmodus' and self.theory_compare.get():
                tx,ty=xy(self.measurements.rows,xk,yk,True);ax.scatter(tx,ty,facecolors='none',edgecolors=RED,s=60,label='Theoretische Werte',linewidths=1.5,zorder=4)
            ax.legend(loc='best',fontsize=9,frameon=False);ax.margins(.12,.15)
        else:
            ax.text(.5,.52,'Noch keine Messwerte vorhanden.\nNimm Messwerte im Experimentierbereich auf.',transform=ax.transAxes,ha='center',va='center',color=MUTED,fontsize=11);ax.set(xlim=(0,1),ylim=(0,1))
            if self.fitname.get()!=FIT_NAMES[0]:self.fit_read.set('Mindestens zwei gültige Messpunkte erforderlich.')
        self.analysis_canvas.draw_idle()
    def tick(self):
        if self.closed:return
        t0=self.clock.t;self.clock.advance()
        if self.clock.t!=t0:
            self.update_marker_ranges();self.refresh_watch();self.draw_experiment()
        self.after_id=self.root.after(36,self.tick)
    def close(self):
        self.closed=True
        if self.after_id is not None:
            try:self.root.after_cancel(self.after_id)
            except self.tk.TclError:pass
        self.root.destroy()

def launch():
    import tkinter as tk
    root=tk.Tk();App(root);root.mainloop()

def run_tests():
    import tempfile
    class Test(unittest.TestCase):
        def test_formula(self):
            self.assertAlmostEqual(DEFAULT.period,2*math.pi*math.sqrt(.25/12));self.assertAlmostEqual(model(DEFAULT,0)['s'],.08);self.assertAlmostEqual(model(DEFAULT,DEFAULT.period/4)['s'],0.,places=10);self.assertAlmostEqual(model(DEFAULT,DEFAULT.period/2)['s'],-.08)
        def test_scaling(self):
            a=Params(.15,10,5);b=Params(.30,10,5);c=Params(.60,10,5);self.assertAlmostEqual(b.period/a.period,math.sqrt(2));self.assertAlmostEqual(c.period/a.period,2)
            a=Params(.30,5,3);b=Params(.30,10,3);c=Params(.30,20,3);self.assertAlmostEqual(b.period/a.period,1/math.sqrt(2));self.assertAlmostEqual(c.period/a.period,.5)
        def test_amplitude_extension(self):
            self.assertAlmostEqual(Params(.25,12,0).period,Params(.25,12,15).period);self.assertAlmostEqual(Params(.50,12,5).extension,2*DEFAULT.extension);self.assertAlmostEqual(Params(.25,24,5).extension,DEFAULT.extension/2)
            for m in (.1,.25,.6):
                for D in (5,12,30):
                    p=Params(m,D,amplitude_limit(m,D));z=model(p,np.linspace(0,4*p.period,101));self.assertTrue(np.all(z['extension']>=-1e-12));self.assertTrue(np.allclose(z['Fres'],p.m*z['a']))
            q=DEFAULT.changed('m',.1).changed('D',30);self.assertLessEqual(q.A,3.2)
        def test_clock(self):
            for speed in (.1,.25,.5,1,2):
                c=Clock(0);c.set_speed(speed,0);c.watch_start(0);c.advance(2);self.assertEqual(c.watch,0);c.set_running(True,2);c.advance(5);self.assertAlmostEqual(c.watch,3*speed);c.set_running(False,6);c.advance(9);self.assertAlmostEqual(c.watch,4*speed);c.watch_stop(9);c.set_running(True,9);c.advance(11);self.assertAlmostEqual(c.watch,4*speed);c.watch_start(11);c.advance(12);self.assertAlmostEqual(c.watch,5*speed);c.watch_reset(12);self.assertEqual(c.watch,0)
            c=Clock(0);c.set_running(True,0);c.watch_start(0);c.set_speed(.5,2);c.advance(6);self.assertAlmostEqual(c.watch,4);self.assertAlmostEqual(c.t,4);c.rewind(6);self.assertEqual(c.t,0);self.assertEqual(c.watch,0);self.assertFalse(c.watch_running);self.assertFalse(c.running)
        def test_measurements(self):
            d=Measurements();a=d.add(DEFAULT,5,4.3274);self.assertEqual(a.dt,4.327);self.assertAlmostEqual(a.T,4.327/5);self.assertNotAlmostEqual(a.T,DEFAULT.period);q=DEFAULT.changed('m',.4);b=d.add(q,3,4.1);self.assertEqual(a.m,.25);self.assertEqual(d.rows[0],a);c=d.edit(b.number,Params(.3,10,4),2,3.6);self.assertEqual(c.T,1.8);d.delete(a.number);self.assertEqual(d.rows,[c]);
            with tempfile.TemporaryDirectory() as path:
                pp=Path(path)/'m.csv';d.export(pp);text=pp.read_text(encoding='utf-8-sig');self.assertIn(';0,3;10;4;2;3,6;1,8',text);self.assertIn('Δt / s',text)
            d.clear();self.assertEqual(d.rows,[]);self.assertEqual(d.next_number,1)
        def test_fit(self):
            x=np.array([.1,.2,.3,.4,.5]);
            for name,y,expected in [(FIT_NAMES[1],3*x+2,(3,2)),(FIT_NAMES[2],4*x,(4,0)),(FIT_NAMES[3],np.full(5,2.3),(2.3,0)),(FIT_NAMES[4],2*np.sqrt(x),(2,0)),(FIT_NAMES[5],5/np.sqrt(x),(5,0))]:
                f=calculate_fit(name,x,y);self.assertTrue(np.allclose([f.a,f.b],expected));self.assertTrue(np.allclose(f.predict(x),y))
            with self.assertRaises(ValueError):calculate_fit(FIT_NAMES[1],[1,1],[1,2])
            with self.assertRaises(ValueError):calculate_fit(FIT_NAMES[5],[0,1],[1,2])
        def test_linearizations(self):
            d=Measurements();D=12.
            for m in (.1,.2,.3,.4,.5,.6):p=Params(m,D,3);d.add(p,100,100*p.period)
            x,y=xy(d.rows,AXIS_KEYS[0],AXIS_KEYS[4]);f=calculate_fit(FIT_NAMES[2],x,y);self.assertAlmostEqual(f.a,4*math.pi**2/D,places=3)
            d.clear();m=.3
            for D in (5,10,15,20,25,30):p=Params(m,D,3);d.add(p,100,100*p.period)
            x,y=xy(d.rows,AXIS_KEYS[6],AXIS_KEYS[4]);f=calculate_fit(FIT_NAMES[2],x,y);self.assertAlmostEqual(f.a,4*math.pi**2*m,places=3)
        def test_validation(self):
            self.assertEqual(parse('0,35'),.35);self.assertEqual(parse_count('5'),5)
            for s in ('', 'NaN','inf','0x1','1/2'):
                with self.assertRaises(ValueError):parse(s)
            for s in ('0','1,5','1001'):
                with self.assertRaises(ValueError):parse_count(s)
            with self.assertRaises(ValueError):Params(.1,30,15)
            with self.assertRaises(ValueError):Measurements().add(Params(.25,12,0),1,1.)
            with self.assertRaises(ValueError):Measurements().add(DEFAULT,1,0.)
            self.assertNotIn('e-',fmt(1e-5));self.assertIn('10',fmt(1e-5))
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Test);result=unittest.TextTestRunner(verbosity=2).run(suite);return 0 if result.wasSuccessful() else 1

if __name__=='__main__':
    if '--test' in sys.argv:sys.exit(run_tests())
    launch()
