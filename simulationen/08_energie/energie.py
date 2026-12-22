#!/usr/bin/env python3
"""Kursstufe – 08 Energie bei harmonischen Schwingungen.
Python 3, NumPy, Matplotlib, Tkinter. --test: Modelltests ohne GUI.
Idealer horizontaler Federschwinger, E_pot = 0 in Ruhelage.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import math
import time
import sys
import unittest
import tkinter as tk
from tkinter import ttk
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle, FancyArrowPatch
from matplotlib.ticker import FuncFormatter, MaxNLocator
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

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


INK="#253946"; BLUE="#246da3"; RED="#ba3b42"; GREEN="#21815e"; PURPLE="#805ca4"; GREY="#7a8791"; GRID="#e0e6ea"; BG="#f2f6f9"; WHITE="#ffffff"; NAVY="#193c58"
POT=GREEN; KIN=BLUE; TOTAL=INK
@dataclass(frozen=True)
class Params:
    m: float=.25
    D: float=12.
    amp: float=8.   # cm; display ŝ
    N: int=2
    speed: float=1.
    def __post_init__(self):
        if not all(math.isfinite(x) for x in (self.m,self.D,self.amp,self.N,self.speed)): raise ValueError("Nur endliche Zahlen erlaubt.")
        if not .1<=self.m<=.6 or not 5<=self.D<=30 or not 0<=self.amp<=15 or self.N not in (1,2,3,4) or not .1<=self.speed<=2:
            raise ValueError("Wert außerhalb des zulässigen Bereichs.")
    @property
    def omega(self): return math.sqrt(self.D/self.m)
    @property
    def T(self): return 2*math.pi/self.omega
    @property
    def E(self): return .5*self.D*(self.amp/100.)**2

def model(p,t):
    theta=p.omega*np.asarray(t,dtype=float)
    s=p.amp/100*np.cos(theta)
    v=-p.amp/100*p.omega*np.sin(theta)
    ep=.5*p.D*s*s
    ek=.5*p.m*v*v
    return dict(s=s,v=v,ep=ep,ek=ek,eg=ep+ek)

def energy_position(p,s):
    s=np.asarray(s,dtype=float)
    if np.any(np.abs(s)>p.amp/100+1e-12): raise ValueError("Ort liegt außerhalb der Schwingung.")
    ep=.5*p.D*s*s
    return ep,np.maximum(0.,p.E-ep)

def fmt(x,d=3):
    x=float(x)
    if x==0 or abs(x)<1e-12:return "0"
    if abs(x)<10**(-d) or abs(x)>=1e5:
        e=math.floor(math.log10(abs(x)))
        sup=str(e).translate(str.maketrans("-0123456789","⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
        return fmt(x/10**e,d)+" · 10"+sup
    return f"{x:.{d}f}".rstrip("0").rstrip(".").replace(".",",") if d else f"{x:.0f}"

def fmt_math(x,d=3):
    """Decimal comma, upright numerical text, real superscript for powers of ten."""
    x=float(x)
    if x==0 or abs(x)<1e-12:return "0"
    if abs(x)<10**(-d) or abs(x)>=1e5:
        e=math.floor(math.log10(abs(x)))
        return fmt(x/10**e,d).replace("-", "−")+r" $\cdot 10^{"+str(e)+"}$"
    return fmt(x,d).replace("-", "−")

def parse(s):
    v=float(s.replace("−","-").replace(",",".").strip())
    if not math.isfinite(v):raise ValueError("Nur endliche Zahlen erlaubt.")
    return v

class App:
    specs=(("m",r"Masse $m$ / kg",.1,.6,.01,2),("D",r"Richtgröße $D$ / N/m",5,30,.5,1),("amp",r"Amplitude $\hat{s}$ / cm",0,15,.1,1),("N","Zeitraum / Perioden",1,4,1,0),("speed","Tempo ×",.1,2,.1,1))
    def __init__(self,root):
        setup_math_typography(root)
        self.root=root; self.p=Params();self.t=0.;self.running=False;self.last=time.monotonic();self.sync=False
        root.title("08 – Energie bei harmonischen Schwingungen")
        root.geometry("1320x716");root.minsize(1000,645);root.configure(bg=BG)
        sty=ttk.Style(root);sty.theme_use("clam");sty.configure("TFrame",background=BG);sty.configure("TLabel",background=BG,foreground=INK,font=(UI_FONT,10));sty.configure("TButton",font=(UI_FONT,10));sty.configure("TCheckbutton",background=BG,foreground=INK,font=(UI_FONT,10));sty.configure("TEntry",font=(UI_FONT,10))
        head=tk.Frame(root,bg="#f5f7fa");head.pack(fill="x")
        tk.Label(head,text="08  Energie bei harmonischen Schwingungen",fg="#203248",bg="#f5f7fa",font=(UI_FONT,19,"bold"),padx=12,pady=8,anchor="w").pack(side="left")
        tk.Label(head,text="Kursstufe JG1/JG2",fg="#536477",bg="#f5f7fa",font=(UI_FONT,10),padx=12).pack(side="right")
        self.figure=Figure(figsize=(12,5.3),dpi=100,facecolor=WHITE)
        gs=self.figure.add_gridspec(2,2,width_ratios=(1.,1.24),height_ratios=(1.,1.16),left=.075,right=.95,top=.95,bottom=.135,wspace=.31,hspace=.46)
        self.motion=self.figure.add_subplot(gs[0,0]);self.et=self.figure.add_subplot(gs[0,1]);self.es=self.figure.add_subplot(gs[1,0]);self.st=self.figure.add_subplot(gs[1,1])
        self.canvas=FigureCanvasTkAgg(self.figure,master=root)
        controls=ttk.Frame(root,padding=(10,3))
        self.entries={};self.scales={};self.vars={}
        for i,(key,label,lo,hi,step,d) in enumerate(self.specs):
            controls.columnconfigure(i,weight=1)
            f=ttk.Frame(controls,padding=(4,0));f.grid(row=0,column=i,sticky="ew")
            MathLabel(f,text=label,size=10,color=INK).grid(row=0,column=0,columnspan=2,sticky="w")
            v=tk.DoubleVar(value=getattr(self.p,key));self.vars[key]=v
            sc=ttk.Scale(f,from_=lo,to=hi,variable=v,command=lambda val,k=key:self.slider(k,val));sc.grid(row=1,column=0,sticky="ew",pady=4)
            e=ttk.Entry(f,width=7,justify="right",font=(UI_FONT,10));e.insert(0,fmt(getattr(self.p,key),d));e.grid(row=1,column=1,padx=(5,0))
            f.columnconfigure(0,weight=1)
            e.bind("<Return>",lambda ev,k=key:self.commit(k));e.bind("<FocusOut>",lambda ev,k=key:self.commit(k))
            self.entries[key]=e;self.scales[key]=sc
        bar=ttk.Frame(root,padding=(10,2))
        self.play=ttk.Button(bar,text="Start",command=self.toggle,width=11);self.play.pack(side="left",padx=(4,5))
        self.begin=ttk.Button(bar,text="Anfang",command=self.rewind,width=10);self.begin.pack(side="left",padx=5)
        self.resetbut=ttk.Button(bar,text="Zurücksetzen",command=self.reset,width=15);self.resetbut.pack(side="left",padx=5)
        self.timevar=tk.DoubleVar(value=0.);self.timescale=ttk.Scale(bar,from_=0,to=self.end,variable=self.timevar,command=self.scrub);self.timescale.pack(side="left",fill="x",expand=True,padx=8)
        self.time_text=tk.StringVar(value=r"$t$ = 0 s");time_box=ttk.Frame(bar,width=145,height=24);time_box.pack(side="right",fill="y");time_box.pack_propagate(False);self.lbltime=MathLabel(time_box,textvariable=self.time_text,size=10,color=INK);self.lbltime.pack(side="left")
        row=ttk.Frame(root,padding=(10,3))
        self.visible={};self.checks={}
        for label,key in [("Potenzielle Energie","ep"),("Kinetische Energie","ek"),("Gesamtenergie","eg")]:
            v=tk.BooleanVar(value=True);self.visible[key]=v;c=ttk.Checkbutton(row,text=label,variable=v,command=self.vis_changed);c.pack(side="left",padx=5);self.checks[key]=c
        self.status=ttk.Label(row,text="",foreground=RED);self.status.pack(side="right",padx=4)
        row.pack(side="bottom",fill="x");bar.pack(side="bottom",fill="x");controls.pack(side="bottom",fill="x");self.canvas.get_tk_widget().pack(side="top",fill="both",expand=True,padx=8,pady=(5,2))
        self.build_plots();self.update();root.after(35,self.tick)
    @property
    def end(self):return self.p.N*self.p.T
    def axes(self,ax,title,xlabel,ylabel):
        ax.set_title(title,loc="left",fontweight="bold",fontsize=12,color=INK,pad=7);ax.set_xlabel(xlabel,fontsize=10,color=INK);ax.set_ylabel(ylabel,fontsize=10,color=INK)
        ax.spines[["top","right"]].set_visible(False);ax.grid(color=GRID,linewidth=.7);ax.tick_params(labelsize=10)
        ax.xaxis.set_major_locator(MaxNLocator(6));ax.yaxis.set_major_locator(MaxNLocator(5))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt_math(x,2)))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda y,pos:fmt_math(y,3)))
    def build_plots(self):
        for ax in (self.motion,self.et,self.es,self.st):ax.clear()
        ax=self.motion;ax.set(xlim=(0,1),ylim=(0,1));ax.axis("off");ax.set_title("Horizontaler Federschwinger",loc="left",fontsize=12,fontweight="bold",color=INK)
        # Horizontal motion on fixed rail. Scale consistent across all amplitudes.
        ax.plot([.08,.94],[.30,.30],color=GREY,lw=2)
        ax.plot([.1,.1],[.30,.56],color=INK,lw=3)
        for y in np.linspace(.31,.54,8):ax.plot([.075,.1],[y-.015,y],color=GREY,lw=.8)
        ax.axvline(.55,color=GREY,ls="--",ymin=.19,ymax=.70,lw=1)
        ax.text(.55,.17,"Ruhelage",ha="center",color=GREY,fontsize=10)
        ax.annotate(r"$s>0$",xy=(.92,.17),xytext=(.77,.17),arrowprops=dict(arrowstyle="->",color=PURPLE),color=PURPLE,va="center",fontsize=10)
        self.spring,=ax.plot([],[],color=INK,lw=1.5)
        self.block=Rectangle((.48,.31),.14,.20,facecolor="#68a38b",edgecolor=INK,lw=1.5,zorder=3);ax.add_patch(self.block)
        self.sarrow=FancyArrowPatch((.55,.53),(.55,.53),color=PURPLE,arrowstyle="-|>",mutation_scale=12,lw=1.8);ax.add_patch(self.sarrow)
        self.slabel=ax.text(.55,.65,"",ha="center",color=PURPLE,fontsize=10)
        self.readout=ax.text(.03,.99,"",fontsize=10,color=INK,va="top")
        self.epbar=Rectangle((.03,.04),0,.07,fc=POT);self.ekbar=Rectangle((.03,.04),0,.07,fc=KIN);ax.add_patch(self.epbar);ax.add_patch(self.ekbar)
        ax.text(.99,.075,r"$E_\mathrm{pot}+E_\mathrm{kin}=E_\mathrm{ges}$",ha="right",va="center",fontsize=10,color=INK)
        self.axes(self.et,"Energie im Zeitverlauf",r"$t$ / s",r"$E$ / J")
        self.axes(self.es,"Energie und Auslenkung",r"$s$ / cm",r"$E$ / J")
        self.axes(self.st,"Auslenkung im Zeitverlauf",r"$t$ / s",r"$s$ / cm")
        self.lines={};self.dots={};self.poslines={};self.posdots={}
        labs={"ep":r"$E_\mathrm{pot}$","ek":r"$E_\mathrm{kin}$","eg":r"$E_\mathrm{ges}$"}
        cols={"ep":POT,"ek":KIN,"eg":TOTAL}
        for key in ("ep","ek","eg"):
            color=cols[key];ls="--" if key=="eg" else "-"
            self.lines[key],=self.et.plot([],[],color=color,lw=2,ls=ls,label={"ep":r"$E_\mathrm{pot}=\frac{1}{2}\,D\,s^2$","ek":r"$E_\mathrm{kin}=\frac{1}{2}\,m\,v^2$","eg":labs["eg"]}[key])
            self.dots[key],=self.et.plot([],[],"o",color=color,ms=5)
            self.poslines[key],=self.es.plot([],[],color=color,lw=2,ls=ls,label=labs[key])
            self.posdots[key],=self.es.plot([],[],"o",color=color,ms=5)
        self.et.legend(loc="upper right",fontsize=10,ncol=3,framealpha=.9,handletextpad=.4,columnspacing=.8)
        self.es.legend(loc="upper center",fontsize=10,ncol=3,framealpha=.9)
        self.time_marker=self.et.axvline(0,color=GREY,ls=":",lw=1)
        self.spos_marker=self.es.axvline(0,color=GREY,ls=":",lw=1)
        self.st_line,=self.st.plot([],[],color=PURPLE,lw=2)
        self.st_dot,=self.st.plot([],[],"o",color=PURPLE,ms=5)
        self.st_marker=self.st.axvline(0,color=GREY,ls=":",lw=1)
        self.st.text(.98,.95,r"$T_\mathrm{E}=\frac{T}{2}$  ·  $f_\mathrm{E}=2\,f$ für $\hat{s}>0$",transform=self.st.transAxes,ha="right",va="top",color=INK,fontsize=10)
        self.configure_axes()
    def configure_axes(self):
        Emax=max(self.p.E,.001)*1.58;amax=max(self.p.amp,1)*1.2
        self.et.set(xlim=(0,self.end),ylim=(0,Emax))
        self.es.set(xlim=(-amax,amax),ylim=(0,Emax))
        self.st.set(xlim=(0,self.end),ylim=(-amax,amax))
        xs=np.linspace(-self.p.amp/100,self.p.amp/100,241)
        ep,ek=energy_position(self.p,xs)
        for k,ys in [("ep",ep),("ek",ek),("eg",np.full_like(xs,self.p.E))]:
            self.poslines[k].set_data(xs*100,ys)
        self.timescale.configure(to=self.end)
        self.vis_changed()
    def vis_changed(self):
        for k,v in self.visible.items():
            for d in (self.lines,self.dots,self.poslines,self.posdots):d[k].set_visible(v.get())
        self.canvas.draw_idle()
    def update(self,draw=True):
        p=self.p;now=model(p,self.t)
        ts=np.linspace(0,self.t,max(2,int(440*self.t/self.end)+2))
        q=model(p,ts)
        for k in ("ep","ek","eg"):
            self.lines[k].set_data(ts,q[k]);self.dots[k].set_data([self.t],[now[k]])
            self.posdots[k].set_data([now["s"]*100],[now[k]])
        self.time_marker.set_xdata([self.t,self.t]);self.spos_marker.set_xdata([now["s"]*100]*2)
        self.st_marker.set_xdata([self.t,self.t]);self.st_line.set_data(ts,q["s"]*100);self.st_dot.set_data([self.t],[now["s"]*100])
        x=.55+float(now["s"])*1.5
        self.block.set_x(x-.07)
        start=.1;end=x-.07;u=np.linspace(0,1,280)
        xx=start+(end-start)*u
        yy=.41+.042*np.sin(2*np.pi*14*u)*np.sin(np.pi*u)**.25
        self.spring.set_data(xx,yy)
        self.sarrow.set_positions((.55,.53),(x,.53));self.sarrow.set_visible(abs(x-.55)>1e-6)
        self.slabel.set_position(((x+.55)/2,.55));self.slabel.set_text(r"$s$")
        # Reference zero E_pot at equilibrium.
        self.readout.set_text(r"$s$ = "+fmt_math(now["s"]*100,2)+" cm    "+r"$v$ = "+fmt_math(now["v"],3)+" m/s\n"+
             r"$E_\mathrm{pot}$ = "+fmt_math(now["ep"],4)+" J    "+r"$E_\mathrm{kin}$ = "+fmt_math(now["ek"],4)+" J\n"+
             r"$E_\mathrm{ges}$ = "+fmt_math(p.E,4)+" J    "+r"$T$ = "+fmt_math(p.T,3)+" s")
        frac=float(now["ep"])/p.E if p.E else 0
        self.epbar.set_width(.46*frac if p.E else 0)
        self.ekbar.set_x(.03+.46*frac);self.ekbar.set_width(.46*(1-frac) if p.E else 0)
        self.sync=True;self.timevar.set(self.t);self.time_text.set(r"$t$ = "+fmt_math(self.t,3)+" s");self.sync=False
        if draw:self.canvas.draw_idle()
    def change(self,key,val):
        if key=="N":val=int(val)
        old=self.p;new=replace(old,**{key:val})
        if new==old:return
        # Parameter changes stop and restart motion; playback speed alone preserves the phase.
        if key!="speed":self.stop();self.t=0
        self.p=new;self.sync=True;self.vars[key].set(getattr(new,key));self.sync=False
        self.fill_entry(key);self.configure_axes();self.update()
    def fill_entry(self,key):
        d=next(i[-1] for i in self.specs if i[0]==key)
        e=self.entries[key];e.delete(0,tk.END);e.insert(0,fmt(getattr(self.p,key),d))
    def slider(self,key,val):
        if self.sync:return
        _,_,lo,hi,step,d=next(i for i in self.specs if i[0]==key)
        x=min(hi,max(lo,round(round((float(val)-lo)/step)*step+lo,5)))
        self.change(key,x);self.fill_entry(key);self.status.configure(text="")
    def commit(self,key):
        try:
            v=parse(self.entries[key].get())
            if key=="N" and v!=int(v):raise ValueError("Ganze Periodenzahl erforderlich.")
            _,_,lo,hi,step,d=next(i for i in self.specs if i[0]==key)
            if not lo<=v<=hi:raise ValueError("Außerhalb des Bereichs.")
            v=round(round((v-lo)/step)*step+lo,5)
            self.change(key,v);self.status.configure(text="")
        except (ValueError,TypeError):
            self.status.configure(text="Ungültiger Wert – vorheriger Wert bleibt.")
        self.fill_entry(key)
    def scrub(self,val):
        if self.sync:return
        self.stop();self.t=min(self.end,max(0.,float(val)));self.update()
    def toggle(self):
        if self.running:self.stop();return
        if self.t>=self.end-1e-9:self.t=0.
        self.last=time.monotonic();self.running=True;self.play.configure(text="Pause")
    def stop(self):
        self.running=False;self.play.configure(text="Start")
    def rewind(self):
        self.stop();self.t=0.;self.update()
    def reset(self):
        self.stop();self.p=Params();self.t=0.;self.sync=True
        for key,*_ in self.specs:self.vars[key].set(getattr(self.p,key));self.fill_entry(key)
        for v in self.visible.values():v.set(True)
        self.sync=False;self.status.configure(text="");self.configure_axes();self.update()
    def tick(self):
        now=time.monotonic();dt=max(0.,now-self.last);self.last=now
        if self.running:
            self.t=min(self.end,self.t+dt*self.p.speed)
            if self.t>=self.end:self.stop()
            self.update(draw=False);self.canvas.draw()
        self.root.after(40,self.tick)

class ModelTests(unittest.TestCase):
    def test_initial(self):
        p=Params();q=model(p,0)
        self.assertAlmostEqual(q["s"],.08);self.assertAlmostEqual(q["v"],0);self.assertAlmostEqual(q["ep"],.0384);self.assertEqual(q["ek"],0)
    def test_quarter(self):
        p=Params();q=model(p,p.T/4)
        self.assertAlmostEqual(q["s"],0);self.assertAlmostEqual(q["ek"],p.E);self.assertAlmostEqual(q["ep"],0)
    def test_half_and_full(self):
        p=Params();self.assertAlmostEqual(model(p,p.T/2)["s"],-.08);self.assertAlmostEqual(model(p,p.T)["s"],.08)
        self.assertAlmostEqual(model(p,p.T/2)["ep"],p.E)
    def test_conservation(self):
        for m in (.1,.25,.6):
            for D in (5,12,30):
                for a in (0,8,15):
                    p=Params(m,D,a);q=model(p,np.linspace(0,4*p.T,1001))
                    np.testing.assert_allclose(q["eg"],p.E,rtol=1e-13,atol=1e-14)
                    self.assertTrue(np.all(q["ek"]>=0));self.assertTrue(np.all(q["ep"]>=0))
    def test_mass(self):
        p=Params();p2=replace(p,m=.5)
        self.assertAlmostEqual(p2.T/p.T,math.sqrt(2));self.assertEqual(p.E,p2.E)
    def test_stiffness_amplitude(self):
        p=Params();q=replace(p,D=24);r=replace(p,amp=4)
        self.assertAlmostEqual(q.T/p.T,1/math.sqrt(2));self.assertAlmostEqual(q.E/p.E,2)
        self.assertEqual(r.T,p.T);self.assertAlmostEqual(r.E/p.E,.25)
    def test_frequency_double(self):
        p=Params();q=model(p,np.linspace(.11,.37,50));r=model(p,np.linspace(.11,.37,50)+p.T/2)
        np.testing.assert_allclose(q["ep"],r["ep"],atol=1e-14);np.testing.assert_allclose(q["ek"],r["ek"],atol=1e-14)
    def test_position(self):
        p=Params();ts=np.linspace(0,p.T,300);q=model(p,ts);ep,ek=energy_position(p,q["s"])
        np.testing.assert_allclose(ep,q["ep"]);np.testing.assert_allclose(ek,q["ek"],atol=1e-14)
        with self.assertRaises(ValueError):energy_position(p,.081)
    def test_zero(self):
        p=Params(amp=0);q=model(p,np.arange(7.))
        for x in q.values():self.assertTrue(np.all(x==0))
    def test_validation(self):
        for kw in (dict(m=0),dict(D=-1),dict(amp=16),dict(N=1.5),dict(speed=3),dict(m=float("nan"))):
            with self.assertRaises(ValueError):Params(**kw)
        self.assertEqual(parse("0,25"),.25);self.assertNotIn("e",fmt(1e-7))
        with self.assertRaises(ValueError):parse("nan")

def main():
    if "--test" in sys.argv:
        unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        root=tk.Tk();App(root);root.mainloop()
if __name__=="__main__":main()
