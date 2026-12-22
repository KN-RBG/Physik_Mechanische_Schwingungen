#!/usr/bin/env python3
"""07 – Horizontaler Federschwinger | Physik Kursstufe JG1/JG2.
Python 3, NumPy, Matplotlib, Tkinter. Start: python 07_Horizontaler_Federschwinger.py
Selbsttest ohne grafische Oberfläche: python 07_Horizontaler_Federschwinger.py --test

Idealer Wagen zwischen zwei stets gespannten Federn; s nach rechts positiv.
Die beiden Federn haben gleiche unbelastete Längen, aber frei wählbare Richtgrößen.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import math
import sys
import time
import unittest
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch
from matplotlib.ticker import FuncFormatter, MaxNLocator

INK="#253946"; NAVY="#193c58"; BLUE="#1759a7"; GREEN="#16805d"; RED="#b6383d"; PURPLE="#805ca4"; MUTED="#536477"; GRID="#dce4ec"; BG="#f2f6f9"; WHITE="#ffffff"; BORDER="#d4dfe8"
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


ANCHOR_DISTANCE=1.00; WAGON_WIDTH=.12; NATURAL_LENGTH=.26
TOTAL_EXTENSION=ANCHOR_DISTANCE-WAGON_WIDTH-2*NATURAL_LENGTH
LIMITS={"m":(.10,.60,.01), "D1":(5.,30.,.5), "D2":(5.,30.,.5), "A":(0.,15.,.1), "N":(1.,6.,1.), "speed":(.1,2.,.05)}

def fmt(value,digits=3,*,fixed=False):
    """Deutschsprachige Dezimaldarstellung, bei Kleinwerten in Zehnerpotenzform."""
    v=float(value)
    if not math.isfinite(v):return "—"
    if abs(v)<1e-12:v=0.
    if v!=0. and (abs(v)<10**(-digits) or abs(v)>=100000) and not fixed:
        e=int(math.floor(math.log10(abs(v))))
        exponent=str(e).translate(str.maketrans("-0123456789","⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
        return fmt(v/10**e,digits)+" · 10"+exponent
    s=f"{v:.{digits}f}"
    if not fixed and digits:s=s.rstrip("0").rstrip(".")
    return s.replace(".",",").replace("-","−")

def fmt_ui(value,digits=3):
    """Darstellungswert mit echter Mathematik-Hochstellung statt Unicode-Ersatzzeichen."""
    v=float(value)
    if math.isfinite(v) and abs(v)>=1e-12 and (abs(v)<10**(-digits) or abs(v)>=100000):
        e=int(math.floor(math.log10(abs(v))))
        return fmt(v/10**e,digits)+r" $\cdot 10^{"+str(e)+r"}$"
    return fmt(v,digits)

def parse_number(s):
    v=float(str(s).strip().replace(",",".").replace("−","-"))
    if not math.isfinite(v):raise ValueError("Bitte eine endliche Zahl eingeben.")
    return v

def balance(D1,D2):
    k=D1+D2
    e1=TOTAL_EXTENSION*D2/k
    e2=TOTAL_EXTENSION*D1/k
    xeq=NATURAL_LENGTH+e1+WAGON_WIDTH/2
    return e1,e2,xeq,D1*e1

def max_amplitude(D1,D2):
    e1,e2,_,_=balance(D1,D2)
    # Zentimeter-Raster: nie größer als die schwächere Dehnungsreserve.
    return min(15.,math.floor(1000*min(e1,e2)+1e-10)/10)

@dataclass(frozen=True)
class Parameters:
    m:float=.25
    D1:float=12.
    D2:float=12.
    A:float=8.
    N:int=4
    speed:float=1.
    phase:str="cos"
    def __post_init__(self):
        for k in ("m","D1","D2","A","N","speed"):
            lo,hi,_=LIMITS[k]
            v=getattr(self,k)
            if not math.isfinite(v) or not lo<=v<=hi:raise ValueError("Ungültiger Parameter: "+k)
        if int(self.N)!=self.N:raise ValueError("Anzahl der Perioden muss ganzzahlig sein.")
        if self.phase not in ("cos","sin"):raise ValueError("Unbekannte Startfunktion.")
        if self.A>max_amplitude(self.D1,self.D2)+1e-10:raise ValueError("Amplitude zu groß: Feder würde entspannt.")
    @property
    def D(self):return self.D1+self.D2
    @property
    def omega(self):return math.sqrt(self.D/self.m)
    @property
    def T(self):return 2*math.pi/self.omega
    @property
    def f(self):return 1/self.T
    @property
    def xeq(self):return balance(self.D1,self.D2)[2]
    @property
    def Amax(self):return max_amplitude(self.D1,self.D2)
    @property
    def duration(self):return self.N*self.T

DEFAULT=Parameters()

def update_parameter(p,k,v):
    """Begrenze endliche Nutzereingaben und erhalte die Spannungsbedingung."""
    lo,hi,step=LIMITS[k]
    v=float(v)
    if not math.isfinite(v):raise ValueError("Bitte eine endliche Zahl eingeben.")
    v=min(hi,max(lo,v))
    if k=="N":v=int(round(v))
    q={k:v}
    d1=q.get("D1",p.D1);d2=q.get("D2",p.D2)
    q["A"]=min(q.get("A",p.A),max_amplitude(d1,d2))
    return replace(p,**q)

def force(p,s):
    e1,e2,_,_=balance(p.D1,p.D2)
    s=np.asarray(s,dtype=float)
    F1=-p.D1*(e1+s); F2=p.D2*(e2-s)
    return F1,F2,F1+F2

def model(p,t):
    theta=p.omega*np.asarray(t,dtype=float)
    a=p.A/100
    if p.phase=="cos":s=a*np.cos(theta);v=-a*p.omega*np.sin(theta)
    else:s=a*np.sin(theta);v=a*p.omega*np.cos(theta)
    acc=-p.omega**2*s
    f1,f2,fr=force(p,s)
    e1,e2,xeq,F0=balance(p.D1,p.D2)
    return dict(s=s,v=v,a=acc,F1=f1,F2=f2,Fres=fr,x=xeq+s,L1=NATURAL_LENGTH+e1+s,L2=NATURAL_LENGTH+e2-s,F0=F0,
                D=p.D,T=p.T,f=p.f,omega=p.omega)

def trace(p,t):
    t=float(np.clip(t,0,p.duration))
    ts=np.linspace(0,t,max(2,int(500*t/p.duration)+2))
    return ts,model(p,ts)["s"]

def spring_data(a,b,y):
    length=b-a;lead=min(.025,length*.10)
    u=np.linspace(0,1,190)
    return np.r_[a,a+lead,a+lead+(length-2*lead)*u,b-lead,b],np.r_[y,y,y+.07*np.sin(2*np.pi*12*u)*np.sin(np.pi*u)**.2,y,y]

def style_axis(ax,xlabel,ylabel):
    ax.set_xlabel(xlabel,fontsize=10,labelpad=3,color=INK)
    ax.set_ylabel(ylabel,fontsize=10,labelpad=4,color=INK)
    ax.spines[["top","right"]].set_visible(False)
    ax.spines[["bottom","left"]].set_color(BORDER)
    ax.grid(color=GRID,linewidth=.7)
    ax.axhline(0,color="#aab9c4",lw=.8);ax.axvline(0,color="#aab9c4",lw=.8)
    ax.xaxis.set_major_locator(MaxNLocator(7));ax.yaxis.set_major_locator(MaxNLocator(5))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt_ui(x,2)))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt_ui(x,2)))
    ax.tick_params(labelsize=10,colors=INK)

class Clock:
    def __init__(self):
        self.t=0.;self.running=False;self.last=None
    def advance(self,p,now=None):
        now=time.monotonic() if now is None else now
        if self.running and self.last is not None:
            self.t=min(p.duration,self.t+max(0.,now-self.last)*p.speed)
            if self.t>=p.duration:self.running=False
        self.last=now
        return self.t
    def seek(self,p,t):
        self.t=float(np.clip(t,0,p.duration));self.running=False;self.last=None

class Plots:
    """Matplotlib-Darstellung mit wiederverwendeten Artists."""
    def __init__(self,fig):
        self.fig=fig;fig.set_facecolor(WHITE)
        gs=fig.add_gridspec(2,2,left=.085,right=.958,top=.94,bottom=.125,wspace=.35,hspace=.40,height_ratios=[.95,1])
        self.ax=fig.add_subplot(gs[0,:]);self.time_ax=fig.add_subplot(gs[1,0]);self.force_ax=fig.add_subplot(gs[1,1])
        self.reset(DEFAULT)
    def reset(self,p):
        ax=self.ax;ax.clear();ax.set_xlim(-.09,1.09);ax.set_ylim(-.91,1.02);ax.axis("off")
        ax.set_title("Versuchsaufbau: Wagen zwischen zwei Zugfedern",loc="left",fontsize=12,fontweight="bold",color=INK,pad=3)
        ax.plot([0,1],[.28,.28],color=MUTED,lw=2.2)
        for anchor in (0.,1.):
            ax.plot([anchor,anchor],[.30,.84],c=INK,lw=3)
            for y in np.linspace(.31,.82,8):
                out=-.023 if anchor==0 else .023
                ax.plot([anchor,anchor+out],[y,y+.04],color=MUTED,lw=.7)
        ax.text(.005,.91,"links",ha="left",fontsize=10,color=MUTED)
        ax.text(.995,.91,"rechts",ha="right",fontsize=10,color=MUTED)
        self.eq=ax.axvline(p.xeq,ymin=.43,ymax=.84,color=MUTED,linestyle="--",lw=1.4)
        self.eqlabel=ax.text(p.xeq,.89,r"Ruhelage  $x_{\mathrm{Gl}}$",ha="center",va="bottom",fontsize=10,color=MUTED)
        self.sp1,=ax.plot([],[],color=BLUE,lw=1.6);self.sp2,=ax.plot([],[],color=RED,lw=1.6)
        self.sp1label=ax.text(.25,.79,r"$D_1$",color=BLUE,ha="center",fontsize=11)
        self.sp2label=ax.text(.75,.79,r"$D_2$",color=RED,ha="center",fontsize=11)
        self.wagon=Rectangle((0,.38),WAGON_WIDTH,.31,facecolor="#b6d7ce",edgecolor=INK,lw=1.5,zorder=3);ax.add_patch(self.wagon)
        self.wh1=Circle((0,.33),.024,fc=MUTED,ec=INK,lw=1,zorder=3);self.wh2=Circle((0,.33),.024,fc=MUTED,ec=INK,lw=1,zorder=3)
        ax.add_patch(self.wh1);ax.add_patch(self.wh2)
        self.mass=ax.text(.5,.53,r"$m$",fontsize=12,ha="center",va="center",zorder=4,color=INK)
        self.displ=FancyArrowPatch((p.xeq,.12),(p.xeq,.12),arrowstyle="-|>",mutation_scale=12,color=PURPLE,lw=2)
        ax.add_patch(self.displ);self.displtxt=ax.text(.5,.17,r"$s$",color=PURPLE,ha="center",fontsize=10)
        ax.text(.93,.12,r"$s>0$ →",ha="center",va="center",fontsize=10,color=PURPLE)
        # Drei Kraftpfeile mit festem, gemeinsamem Maßstab und getrennten Reihen.
        self.arrows={};self.row_labels={};self.values={};self.zeros={}
        for key,y,label,c in [("F1",-.13,r"$F_{1,x}$",BLUE),("F2",-.39,r"$F_{2,x}$",RED),("Fres",-.65,r"$F_{\mathrm{res}}$",GREEN)]:
            obj=FancyArrowPatch((.5,y),(.5,y),arrowstyle="-|>",mutation_scale=12,color=c,lw=2.5,shrinkA=0,shrinkB=0);ax.add_patch(obj);self.arrows[key]=obj
            self.row_labels[key]=ax.text(-.06,y,label,color=c,va="center",fontsize=11)
            self.values[key]=ax.text(1.065,y,"",ha="right",va="center",fontsize=10,color=c)
            self.zeros[key],=ax.plot([],[],"o",ms=5,color=c)
        ax.text(-.065,-.87,"Kraftpfeile: gleicher Maßstab; zur besseren Lesbarkeit nach unten versetzt.",color=MUTED,fontsize=10)
        self.time_ax.clear();self.force_ax.clear()
        ta=self.time_ax;fa=self.force_ax
        ta.set_title("Auslenkung im Zeitverlauf",loc="left",fontsize=12,color=INK,fontweight="bold",pad=5)
        style_axis(ta,r"$t$ / s",r"$s$ / cm")
        amp=max(p.A,1.);ta.set_xlim(0,p.duration);ta.set_ylim(-1.22*amp,1.22*amp)
        ta.axhline(p.A,ls=":",color=PURPLE,lw=.8);ta.axhline(-p.A,ls=":",color=PURPLE,lw=.8)
        self.time_line,=ta.plot([],[],color=PURPLE,lw=2.1,label=r"$s(t)$")
        self.time_dot,=ta.plot([],[],"o",color=PURPLE,ms=5)
        self.cursor=ta.axvline(0,color=MUTED,lw=1,ls="--")
        self.marker_lines=[ta.axvline(0,ls=":",lw=1.6,color=c,visible=False) for c in (BLUE,GREEN)]
        self.marker_dots=[ta.plot([],[],"o",color=c,ms=5,visible=False)[0] for c in (BLUE,GREEN)]
        ta.legend(loc="upper right",fontsize=10,framealpha=.95)
        fa.set_title("Kraft und Auslenkung",loc="left",fontsize=12,color=INK,fontweight="bold",pad=5)
        style_axis(fa,r"$s$ / cm",r"$F$ / N")
        lim=max(1.,p.A*1.14)
        fa.set_xlim(-lim,lim)
        fr=force(p,np.array([-.01*lim,.01*lim]))
        bound=max(.1,max(abs(float(z)) for row in fr for z in row))
        fa.set_ylim(-1.19*bound,1.19*bound)
        self.fplots={};self.fpoints={};self.fguides={};self.labels={}
        for key,label,c in [("F1",r"$F_{1,x}$",BLUE),("F2",r"$F_{2,x}$",RED),("Fres",r"$F_{\mathrm{res}}$",GREEN)]:
            self.fplots[key],=fa.plot([],[],lw=2.1,color=c,label=label)
            self.fpoints[key],=fa.plot([],[],"o",ms=5,color=c)
            self.fguides[key],=fa.plot([],[],ls="--",lw=1,color=c,alpha=.5)
        self.flaw=fa.text(.04,.04,r"$F_{\mathrm{res}}=-D^*\,s,\quad D^*=D_1+D_2$",transform=fa.transAxes,fontsize=10,color=GREEN,va="bottom",bbox=dict(fc=WHITE,ec="none",alpha=.85))
        self.legend=fa.legend(loc="upper right",fontsize=10,framealpha=.95,ncol=1);self._legend_vis=(True,True,True)
    def update(self,p,t,individual,resultant,showlaw,markers=(None,None)):
        d=model(p,t);sx=float(d["s"]);x=float(d["x"])
        self.sp1.set_data(*spring_data(0.,x-WAGON_WIDTH/2,.53));self.sp2.set_data(*spring_data(x+WAGON_WIDTH/2,1.,.53))
        self.sp1label.set_x((x-WAGON_WIDTH/2)/2);self.sp2label.set_x((1+x+WAGON_WIDTH/2)/2)
        self.wagon.set_x(x-WAGON_WIDTH/2);self.wh1.center=(x-.033,.33);self.wh2.center=(x+.033,.33);self.mass.set_x(x)
        self.displ.set_positions((p.xeq,.11),(x,.11));self.displ.set_visible(abs(sx)>1e-7)
        self.displtxt.set_x((p.xeq+x)/2);self.displtxt.set_text(r"$s$" if abs(sx)>1e-7 else r"$s=0$")
        # Reference force includes extremes of the actual oscillation, constant within a run.
        e1,e2,_,F0=balance(p.D1,p.D2)
        ref=max(F0+p.D1*p.A/100,F0+p.D2*p.A/100,p.D*p.A/100,.01);scale=.20/ref
        for key,y in [("F1",-.13),("F2",-.39),("Fres",-.65)]:
            val=float(d[key]);visible=individual if key!="Fres" else resultant
            self.row_labels[key].set_visible(visible);self.values[key].set_visible(visible)
            self.arrows[key].set_positions((x,y),(x+scale*val,y))
            self.arrows[key].set_visible(visible and abs(val)>1e-10)
            self.zeros[key].set_data([x],[y]);self.zeros[key].set_visible(visible and abs(val)<=1e-10)
            self.values[key].set_text(fmt_ui(val,3)+" N")
        ts,ss=trace(p,t);self.time_line.set_data(ts,ss*100);self.time_dot.set_data([t],[sx*100]);self.cursor.set_xdata([t,t])
        for mark,line,dot in zip(markers,self.marker_lines,self.marker_dots):
            visible=mark is not None and 0<=mark<=t+1e-9
            line.set_visible(visible);dot.set_visible(visible)
            if visible:
                line.set_xdata([mark,mark]);dot.set_data([mark],[float(model(p,mark)["s"]*100)])
        # Only the traversed interval is drawn in the measured force graph.
        # Include exact turning points (avoids undersampling at large t).
        phase=0 if p.phase=="cos" else -math.pi/2
        kmax=math.floor((p.omega*t+phase)/math.pi+1e-10)
        kmin=math.ceil(phase/math.pi-1e-10)
        ext=[float(ss[0]),sx]
        for k in range(kmin,kmax+1):
            ext.append(p.A/100*(1 if k%2==0 else -1))
        xs=np.array([min(ext),max(ext)])
        guide=np.array(self.force_ax.get_xlim())/100;fvals=force(p,xs);gvals=force(p,guide)
        vis=(individual,individual,resultant)
        for i,key in enumerate(("F1","F2","Fres")):
            self.fplots[key].set_data(xs*100,fvals[i]);self.fplots[key].set_visible(vis[i])
            self.fpoints[key].set_data([sx*100],[float(d[key])]);self.fpoints[key].set_visible(vis[i])
            self.fguides[key].set_data(guide*100,gvals[i]);self.fguides[key].set_visible(showlaw and vis[i])
        self.flaw.set_visible(showlaw and resultant)
        if vis!=self._legend_vis:
            self.legend.remove()
            handles=[self.fplots[k] for k,v in zip(("F1","F2","Fres"),vis) if v]
            self.legend=self.force_ax.legend(handles=handles,loc="upper right",fontsize=10,framealpha=.95) if handles else self.force_ax.legend([],[],frameon=False)
            self._legend_vis=vis
        return d

class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.root=root;self.p=DEFAULT;self.clock=Clock();self.marks=[None,None];self.updating=False;self.pending=None;self.closing=False
        self.vars={};self.scales={};self.entries={};self._last_visible=None
        setup_math_typography(root)
        root.title("07 – Horizontaler Federschwinger | Physik Kursstufe JG1/JG2")
        sw,sh=root.winfo_screenwidth(),root.winfo_screenheight()
        root.geometry(f"{min(1326,sw-32)}x{min(722,sh-40)}+10+10");root.minsize(min(1000,sw-20),min(645,sh-20));root.configure(bg=BG)
        root.rowconfigure(1,weight=1);root.columnconfigure(0,weight=1)
        style=ttk.Style(root);style.theme_use("clam");style.configure(".",font=(UI_FONT,10),background=BG,foreground=INK);style.configure("TFrame",background=BG);style.configure("TLabel",background=BG,foreground=INK)
        style.configure("TLabelframe",background=BG,bordercolor=BORDER);style.configure("TLabelframe.Label",background=BG,foreground=NAVY,font=(UI_FONT,12,"bold"))
        style.configure("TCheckbutton",background=BG,foreground=INK,padding=0);style.configure("TEntry",padding=(2,0));style.configure("TCombobox",padding=(2,0));style.configure("TButton",padding=(3,1));style.configure("Primary.TButton",foreground=WHITE,background=BLUE);style.map("Primary.TButton",background=[("active","#236bae")])
        head=tk.Frame(root,bg="#f5f7fa",padx=12,pady=2);head.grid(row=0,column=0,sticky="ew")
        tk.Label(head,text="07 – Horizontaler Federschwinger",bg="#f5f7fa",fg="#203248",font=(UI_FONT,19,"bold"),anchor="w").pack(anchor="w")
        tk.Label(head,text="Kursstufe JG1/JG2 · Gleichgewicht, Rückstellkraft und Richtgröße zweier Federn",bg="#f5f7fa",fg="#536477",font=(UI_FONT,10)).pack(anchor="w")
        body=ttk.Frame(root,padding=(8,2,8,1));body.grid(row=1,column=0,sticky="nsew");body.grid_columnconfigure(1,weight=1);body.grid_rowconfigure(0,weight=1)
        side=ttk.Frame(body);side.grid(row=0,column=0,sticky="nsew",padx=(0,7));side.grid_columnconfigure(0,weight=1,minsize=322)
        params=ttk.LabelFrame(side,text="Versuchsparameter",padding=(4,1));params.grid(row=0,column=0,sticky="ew")
        params.columnconfigure(1,weight=1)
        # One compact row per parameter: mathematical label, direct entry and slider.
        for i,(k,label) in enumerate([("m",r"$m$ / kg"),("D1",r"$D_1$ / N/m"),("D2",r"$D_2$ / N/m"),("A",r"$\hat{s}$ / cm"),("N","Perioden"),("speed","Tempo")]):
            self.control(params,i,k,label)
        self.amp_note=tk.StringVar()
        MathLabel(params,textvariable=self.amp_note,size=10,color=MUTED).grid(row=6,column=0,columnspan=3,sticky="w")
        ttk.Label(params,text="Startfunktion:",font=(UI_FONT,10)).grid(row=7,column=0,sticky="w",pady=0)
        self.phase=tk.StringVar(value=self.p.phase);choice=ttk.Combobox(params,textvariable=self.phase,values=("cos","sin"),state="readonly",width=8);choice.grid(row=7,column=1,columnspan=2,sticky="e");choice.bind("<<ComboboxSelected>>",self.change_phase)
        playback=ttk.LabelFrame(side,text="Wiedergabe und Zeitmessung",padding=(4,1));playback.grid(row=1,column=0,sticky="ew",pady=(2,0));playback.columnconfigure(1,weight=1)
        self.control(playback,0,"t",r"$t$ / s")
        row=ttk.Frame(playback);row.grid(row=1,column=0,columnspan=3,sticky="ew",pady=(1,1));row.columnconfigure((0,1,2),weight=1)
        self.play_btn=ttk.Button(row,text="Start",command=self.toggle_play,style="Primary.TButton");self.play_btn.grid(row=0,column=0,sticky="ew",padx=(0,2))
        self.rewind_btn=ttk.Button(row,text="Anfang",command=self.rewind);self.rewind_btn.grid(row=0,column=1,sticky="ew",padx=2)
        self.reset_btn=ttk.Button(row,text="Startwerte",command=self.reset);self.reset_btn.grid(row=0,column=2,sticky="ew",padx=(2,0))
        markrow=ttk.Frame(playback);markrow.grid(row=2,column=0,columnspan=3,sticky="ew");markrow.columnconfigure((0,1,2),weight=1)
        self.mark_images=[math_photo(markrow,r"$t_1$ setzen",10,INK),math_photo(markrow,r"$t_2$ setzen",10,INK)]
        self.mark1=ttk.Button(markrow,image=self.mark_images[0],command=lambda:self.set_marker(0));self.mark1.grid(row=0,column=0,sticky="ew",padx=(0,2))
        self.mark2=ttk.Button(markrow,image=self.mark_images[1],command=lambda:self.set_marker(1));self.mark2.grid(row=0,column=1,sticky="ew",padx=2)
        self.markclear=ttk.Button(markrow,text="Löschen",command=self.clear_markers);self.markclear.grid(row=0,column=2,sticky="ew",padx=(2,0))
        self.mark_text=tk.StringVar(value=r"$t_1$: —   $t_2$: —   $\Delta t$: —");self.mark_label=MathLabel(playback,textvariable=self.mark_text,size=10);self.mark_label.grid(row=3,column=0,columnspan=3,sticky="w")
        view=ttk.LabelFrame(side,text="Darstellung",padding=(4,1));view.grid(row=2,column=0,sticky="ew",pady=(2,0))
        self.individual=tk.BooleanVar(value=True);self.resultant=tk.BooleanVar(value=True);self.law=tk.BooleanVar(value=False);self.theory=tk.BooleanVar(value=False)
        self.checks=[]
        for i,(v,label) in enumerate([(self.individual,"Einzelkräfte"),(self.resultant,"Rückstellkraft"),(self.law,"Kraftgesetz"),(self.theory,"Theoriewerte")]):
            cb=ttk.Checkbutton(view,text=label,variable=v,command=self.render);cb.grid(row=i//2,column=i%2,sticky="w",padx=(0,4));self.checks.append(cb)
        info=ttk.LabelFrame(side,text="Gleichgewicht und Momentanwerte",padding=(4,1));info.grid(row=3,column=0,sticky="ew",pady=(2,0))
        self.readout=tk.StringVar();self.readout_label=MathLabel(info,textvariable=self.readout,size=10);self.readout_label.grid(sticky="w")
        self.theory_text=tk.StringVar();self.theory_label=MathLabel(info,textvariable=self.theory_text,size=10,color=GREEN);self.theory_label.grid(sticky="w")
        self.status=tk.StringVar(value=r"Setze $t_1$ und $t_2$ beim Durchlaufen gleicher Schwingungszustände.")
        style.configure("Status.TLabel",background="#e6eef4",foreground=MUTED)
        self.status_label=MathLabel(root,textvariable=self.status,size=10,color=MUTED,style="Status.TLabel",padding=(6,1));self.status_label.grid(row=2,column=0,sticky="ew")
        self.fig=Figure(figsize=(10.0,6.0),dpi=100)
        self.plots=Plots(self.fig);self.canvas=FigureCanvasTkAgg(self.fig,master=body);self.canvas.get_tk_widget().configure(width=680,height=470);self.canvas.get_tk_widget().grid(row=0,column=1,sticky="nsew")
        self.canvas.mpl_connect("button_press_event",self.chart_seek)
        self.sync();self.render();root.protocol("WM_DELETE_WINDOW",self.close)
    def control(self,parent,i,k,label):
        from tkinter import ttk,StringVar
        if "$" in label:MathLabel(parent,text=label,size=10).grid(row=i,column=0,sticky="w",pady=0)
        else:ttk.Label(parent,text=label).grid(row=i,column=0,sticky="w",pady=0)
        var=StringVar();self.vars[k]=var
        lo,hi=self.limits(k);scale=ttk.Scale(parent,from_=lo,to=hi,length=100,orient="horizontal",command=lambda val,key=k:self.change_scale(key,val));scale.grid(row=i,column=1,sticky="ew",padx=3,pady=0);self.scales[k]=scale
        e=ttk.Entry(parent,width=7,justify="right",textvariable=var);e.grid(row=i,column=2,sticky="e",pady=0)
        e.bind("<Return>",lambda ev,key=k:self.commit(key));e.bind("<FocusOut>",lambda ev,key=k:self.commit(key));self.entries[k]=e
    def limits(self,k):
        if k=="t":return 0.,self.p.duration
        if k=="A":return 0.,self.p.Amax
        return LIMITS[k][:2]
    def sync(self,keys=None):
        self.updating=True
        try:
            for k in self.scales if keys is None else keys:
                v=self.clock.t if k=="t" else getattr(self.p,k)
                lo,hi=self.limits(k);self.scales[k].configure(from_=lo,to=hi);self.scales[k].set(v)
                self.vars[k].set(fmt(v,3 if k=="t" else (0 if k=="N" else 2),fixed=True).replace("−","-"))
            self.amp_note.set(r"$\hat{s}_{\mathrm{max}}$ = "+fmt_ui(self.p.Amax,1)+" cm; Zugfedern.")
            self.phase.set(self.p.phase)
        finally:self.updating=False
    def change_scale(self,k,val):
        if self.updating:return
        try:
            v=float(val)
            step=.001 if k=="t" else LIMITS[k][2]
            self.change(k,round(v/step)*step)
        except ValueError:self.sync((k,))
    def commit(self,k):
        if self.updating:return
        try:
            v=parse_number(self.vars[k].get())
            # Unveränderte Zeitanzeige beim Fokusverlust stoppt die Wiedergabe nicht.
            if k=="t" and abs(v-self.clock.t)<.00051:return
            self.change(k,v)
        except ValueError:
            self.status.set("Ungültige Eingabe; letzter gültiger Wert wiederhergestellt.");self.sync((k,))
    def stop(self):
        self.clock.advance(self.p);self.clock.running=False
        if self.pending is not None:
            self.root.after_cancel(self.pending);self.pending=None
        self.play_btn.configure(text="Start")
    def change(self,k,v):
        if self.updating:return
        if k=="t":
            self.stop();self.clock.seek(self.p,v);self.sync(("t",));self.render();return
        if k=="speed":
            self.clock.advance(self.p);self.p=update_parameter(self.p,k,v);self.sync((k,"t"));self.render();return
        q=update_parameter(self.p,k,v)
        if q==self.p:self.sync((k,));return
        self.stop();old=self.p;self.p=q;self.clock.seek(q,0);self.marks=[None,None]
        self.plots.reset(q);self.sync();self.render()
        if q.A<old.A and k!="A":self.status.set("Amplitude wurde auf die zulässige Dehnung begrenzt.")
        else:self.status.set("Parameter geändert: Schwingung und Zeitmarken zurückgesetzt.")
    def change_phase(self,_=None):
        if self.phase.get() not in ("sin","cos"):self.phase.set(self.p.phase);return
        if self.phase.get()==self.p.phase:return
        self.stop();self.p=replace(self.p,phase=self.phase.get());self.clock.seek(self.p,0);self.clear_markers();self.sync();self.render()
    def rewind(self):
        self.stop();self.clock.seek(self.p,0);self.marks=[None,None];self.sync();self.render();self.status.set("Zurück zum Anfang; Zeitmarken gelöscht.")
    def reset(self):
        self.stop();self.p=DEFAULT;self.clock.seek(self.p,0);self.marks=[None,None]
        self.individual.set(True);self.resultant.set(True);self.law.set(False);self.theory.set(False);self.plots.reset(self.p);self.sync();self.render();self.status.set("Startwerte wiederhergestellt.")
    def toggle_play(self):
        if self.clock.running:self.stop();self.sync(("t",));self.render();return
        if self.clock.t>=self.p.duration-1e-9:self.rewind()
        self.clock.running=True;self.clock.last=time.monotonic();self.play_btn.configure(text="Pause");self.tick()
    def tick(self):
        self.pending=None
        if self.closing:return
        self.clock.advance(self.p);self.sync(("t",));self.render()
        if self.clock.running:self.pending=self.root.after(75,self.tick)
        else:self.play_btn.configure(text="Start")
    def set_marker(self,k):
        self.clock.advance(self.p);self.marks[k]=self.clock.t;self.render()
    def clear_markers(self):
        self.marks=[None,None];self.render()
    def chart_seek(self,event):
        if event.inaxes is self.plots.time_ax and event.xdata is not None:
            self.change("t",event.xdata)
    def render(self):
        if self.closing:return
        p=self.p;t=self.clock.t;d=self.plots.update(p,t,self.individual.get(),self.resultant.get(),self.law.get(),self.marks)
        e1,e2,x,F0=balance(p.D1,p.D2)
        self.readout.set(r"$x_{\mathrm{Gl}}$ = "+fmt_ui(x*100,2)+" cm    "+r"$F_0$ = "+fmt_ui(F0,2)+" N\n"+
            r"$\hat{s}$ = "+fmt_ui(p.A,2)+" cm    "+r"$D^*$ = "+fmt_ui(p.D,2)+" N/m\n"+
            r"$s$ = "+fmt_ui(float(d["s"])*100,2)+" cm    "+r"$v$ = "+fmt_ui(float(d["v"]),2)+" m/s")
        if self.theory.get():
            self.theory_text.set(r"$T$ = "+fmt_ui(p.T,4)+" s  ·  "+r"$f$ = "+fmt_ui(p.f,4)+" Hz\n"+
                r"$\omega$ = "+fmt_ui(p.omega,4)+" rad/s    "+r"$T=2\pi\sqrt{m/D^*}$")
            self.theory_label.grid()
        else:self.theory_label.grid_remove()
        m1,m2=self.marks;delt=None if m1 is None or m2 is None else abs(m2-m1)
        self.mark_text.set(r"$t_1$: "+("—" if m1 is None else fmt_ui(m1,3)+" s")+"   "+r"$t_2$: "+("—" if m2 is None else fmt_ui(m2,3)+" s")+"   "+r"$\Delta t$: "+("—" if delt is None else fmt_ui(delt,3)+" s"))
        self.canvas.draw_idle()
    def close(self):
        self.closing=True;self.stop();self.root.destroy()

def launch():
    import tkinter as tk
    root=tk.Tk();App(root);root.mainloop()

class ModelTests(unittest.TestCase):
    def test_equilibrium_asymmetric(self):
        for D1,D2 in [(5,30),(30,5),(12,12),(5,5),(30,30)]:
            p=Parameters(D1=D1,D2=D2,A=0)
            e1,e2,x,F0=balance(D1,D2)
            self.assertAlmostEqual(e1+e2,TOTAL_EXTENSION)
            self.assertAlmostEqual(D1*e1,D2*e2)
            self.assertAlmostEqual(-sum(force(p,0)[:2]),0)
            self.assertAlmostEqual(x,NATURAL_LENGTH+e1+WAGON_WIDTH/2)
            self.assertGreater(F0,0.)
    def test_lengths_and_force_at_extremes(self):
        for D1 in (5,12,30):
            for D2 in (5,12,30):
                p=Parameters(D1=D1,D2=D2,A=max_amplitude(D1,D2))
                a=np.array([-.01*p.A,0,p.A*.01])
                F1,F2,Fr=force(p,a)
                np.testing.assert_allclose(Fr,-p.D*a,atol=1e-12)
                self.assertTrue(np.all(F1<=1e-10));self.assertTrue(np.all(F2>=-1e-10))
                t=np.linspace(0,p.T,300)
                d=model(p,t)
                self.assertTrue(np.all(d["L1"]>=NATURAL_LENGTH-1e-12))
                self.assertTrue(np.all(d["L2"]>=NATURAL_LENGTH-1e-12))
                np.testing.assert_allclose(d["L1"]+d["L2"]+WAGON_WIDTH,ANCHOR_DISTANCE,atol=1e-12)
    def test_analytical_dynamics(self):
        for phase in ("cos","sin"):
            p=replace(DEFAULT,phase=phase)
            ts=np.linspace(0,6*p.T,501)
            d=model(p,ts)
            np.testing.assert_allclose(p.m*d["a"],d["Fres"],atol=1e-12)
            np.testing.assert_allclose(.5*p.D*d["s"]**2+.5*p.m*d["v"]**2,.5*p.D*(p.A/100)**2,atol=1e-12)
            np.testing.assert_allclose(model(p,ts+p.T)["s"],d["s"],atol=1e-12)
            if phase=="cos":self.assertAlmostEqual(d["s"][0],p.A/100);self.assertAlmostEqual(d["v"][0],0)
            else:self.assertAlmostEqual(d["s"][0],0);self.assertAlmostEqual(d["v"][0],p.A/100*p.omega)
    def test_period_scaling(self):
        p=DEFAULT;self.assertAlmostEqual(replace(p,m=.5).T/p.T,math.sqrt(2));self.assertAlmostEqual(replace(p,D1=24.,D2=24.).T/p.T,1/math.sqrt(2));self.assertAlmostEqual(replace(p,A=0.).T,p.T)
    def test_signed_force_changes(self):
        p=Parameters(D1=10,D2=25,A=6)
        f10,f20,r0=force(p,0);f1,f2,r=force(p,.05)
        self.assertAlmostEqual(f1-f10,-p.D1*.05);self.assertAlmostEqual(f2-f20,-p.D2*.05)
        self.assertAlmostEqual(r-r0,-(p.D1+p.D2)*.05)
    def test_bound_and_invalid_inputs(self):
        p=replace(DEFAULT,A=15)
        q=update_parameter(update_parameter(p,"D1",30),"D2",5)
        self.assertEqual(q.A,max_amplitude(q.D1,q.D2))
        self.assertEqual(update_parameter(p,"A",99).A,15)
        self.assertEqual(update_parameter(p,"m",-1).m,.10)
        self.assertRaises(ValueError,update_parameter,p,"m",float("nan"))
        self.assertRaises(ValueError,parse_number,"NaN")
        self.assertRaises(ValueError,Parameters,D1=0)
        self.assertEqual(parse_number("0,25"),.25);self.assertEqual(fmt(2.5,2),"2,5")
    def test_progressive_trace_and_rewind(self):
        p=DEFAULT
        for t in (0,.12,p.T,2*p.T,.01,p.duration):
            ts,ss=trace(p,t)
            self.assertAlmostEqual(ts[0],0);self.assertAlmostEqual(ts[-1],t);self.assertAlmostEqual(ss[-1],float(model(p,t)["s"]))
    def test_clock_multiple_rates(self):
        for speed in (.1,.25,1.,2.):
            p=replace(DEFAULT,speed=speed);c=Clock();c.running=True;c.last=100.;c.advance(p,100.2);self.assertAlmostEqual(c.t,.2*speed)
            c.running=False;c.advance(p,104);self.assertAlmostEqual(c.t,.2*speed)
            c.running=True;c.advance(p,1000);self.assertAlmostEqual(c.t,p.duration);self.assertFalse(c.running)
            c.seek(p,0);self.assertEqual(c.t,0)
    def test_plot_structure_and_progressive_force(self):
        p=DEFAULT;fig=Figure();plots=Plots(fig);plots.update(p,0,True,True,False)
        self.assertTrue(np.allclose(plots.fplots["Fres"].get_xdata(),[p.A,p.A]))
        plots.update(p,p.T/2,True,True,True)
        np.testing.assert_allclose(plots.fplots["Fres"].get_xdata(),[-p.A,p.A],atol=1e-9)
        self.assertTrue(plots.flaw.get_visible());self.assertTrue(plots.fguides["F1"].get_visible())
        plots.update(p,0,False,False,False)
        self.assertFalse(plots.fplots["F1"].get_visible());self.assertFalse(plots.fplots["Fres"].get_visible())
        self.assertEqual(plots.time_ax.get_xlabel(),r"$t$ / s");self.assertEqual(plots.force_ax.get_ylabel(),r"$F$ / N")
if __name__=="__main__":
    if "--test" in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:launch()
