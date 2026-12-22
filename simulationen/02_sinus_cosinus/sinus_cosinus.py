"""Simulation 02 – Sinus- und Cosinusfunktionen (Kursstufe).
Voraussetzungen: Python 3, numpy, matplotlib (pip install numpy matplotlib).
Start: python sinus_cosinus.py
"""
import math
import re
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, TextBox, RadioButtons, CheckButtons, Button
from matplotlib.ticker import FuncFormatter, MultipleLocator

BLUE = "#1759a7"
ORANGE = "#c06a15"
DARK = "#203248"
MUTED = "#536477"

def de(value, digits=2):
    if abs(value) < 0.5 * 10**(-digits):
        value = 0.0
    return f"{value:.{digits}f}".rstrip("0").rstrip(".").replace(".", ",") if digits else str(round(value))

def parse(value):
    raw = value.strip().replace(",", ".").replace(" ", "").replace("π", "pi")
    # Außer Dezimalwerten auch Bogenmaß wie pi, -pi/2 oder 3*pi/2.
    if "pi" in raw.lower():
        match = re.fullmatch(r"([+-]?)([0-9]*(?:\.[0-9]+)?)\*?pi(?:/([0-9]+(?:\.[0-9]+)?))?", raw.lower())
        if not match:
            raise ValueError
        sign, factor, divisor = match.groups()
        denominator = float(divisor or 1)
        if denominator == 0:
            raise ValueError
        return (-1 if sign == "-" else 1) * float(factor or 1) * np.pi / denominator
    return float(raw)

class GermanSlider(Slider):
    def _format(self, val):
        return de(val, 3)

def pi_label(x, _pos):
    n = round(x / (np.pi/2))
    if n == 0:
        return "$0$"
    sign = "-" if n < 0 else ""
    n = abs(n)
    if n % 2 == 0:
        coeff = "" if n == 2 else str(n//2) + r"\,"
        return rf"${sign}{coeff}\pi$"
    coeff = "" if n == 1 else str(n) + r"\,"
    return rf"${sign}\frac{{{coeff}\pi}}{{2}}$"

# Parameter: Schlüssel, Beschriftung, Minimum, Maximum, Schritt, Standard
SPECS = {
    "Mathematik": [
        ("a", r"$a$", -3, 3, 0.1, 1),
        ("b", r"$b$", 0.1, 4, 0.1, 1),
        ("c", r"$c$", -2*np.pi, 2*np.pi, None, 0),
        ("d", r"$d$", -3, 3, 0.1, 0),
    ],
    "Physik": [
        ("A", r"$\hat{s}$ / m", 0, 0.5, 0.01, 0.2),
        ("f", r"$f$ / Hz", 0.2, 3, 0.05, 0.5),
        ("phi", r"$\varphi_0$ / rad", -np.pi, np.pi, None, 0),
    ],
}

class Simulation:
    def __init__(self):
        self.mode = "Mathematik"
        self.values = {mode: {key: init for key, _, _, _, _, init in specs}
                       for mode, specs in SPECS.items()}
        self.curves = {"Sinus": True, "Cosinus": False}
        self.show_marks = True
        self.busy = False
        self.fig = plt.figure(figsize=(14, 8), facecolor="#f5f7fa")
        self.fig.canvas.manager.set_window_title("02 – Sinus- und Cosinusfunktionen")
        self.fig.text(.06, .95, "02 – Sinus- und Cosinusfunktionen", fontsize=19,
                      weight="bold", color=DARK)
        self.formula = self.fig.text(.06, .893, "", fontsize=16, color=DARK)
        self.ax = self.fig.add_axes([.075, .35, .625, .49], facecolor="white")
        self.right = self.fig.add_axes([.735, .35, .235, .49], facecolor="white")
        self.right.set_xticks([]); self.right.set_yticks([])
        for spine in self.right.spines.values():
            spine.set_color("#d3dce6")
        self.fig.text(.075, .282, "Parameter verändern", weight="bold", color=DARK, fontsize=11)
        self.fig.text(.735, .282, "Darstellung", weight="bold", color=DARK, fontsize=11)
        radio_ax = self.fig.add_axes([.735, .195, .23, .075], facecolor="#f5f7fa")
        self.mode_radio = RadioButtons(radio_ax, list(SPECS), active=0, activecolor=BLUE)
        self.mode_radio.on_clicked(self.change_mode)
        check_ax = self.fig.add_axes([.735, .078, .23, .101], facecolor="#f5f7fa")
        self.checks = CheckButtons(check_ax, ["Sinus", "Cosinus", "Amplitude / Periode"], [True, False, True])
        self.checks.on_clicked(self.toggle)
        self.checks.labels[0].set_color(BLUE)
        self.checks.labels[1].set_color(ORANGE)
        for a in (radio_ax, check_ax):
            for spine in a.spines.values():
                spine.set_visible(False)
        self.reset = Button(self.fig.add_axes([.785, .023, .16, .038]), "Zurücksetzen",
                            color="#e2e8f0", hovercolor="#c8d7e9")
        self.reset.on_clicked(self.reset_mode)
        self.controls = []
        self.sliders = {}
        self.inputs = {}
        self.build_controls()
        self.draw()

    def build_controls(self):
        for widget, ax in self.controls:
            widget.disconnect_events()
            ax.remove()
        self.controls.clear()
        self.sliders.clear()
        self.inputs.clear()
        for i, (key, label, lo, hi, step, _) in enumerate(SPECS[self.mode]):
            y = .225 - i * .052
            sa = self.fig.add_axes([.22, y, .36, .024], facecolor="#eef2f6")
            ta = self.fig.add_axes([.60, y-.005, .081, .034])
            sl = GermanSlider(sa, label, lo, hi, valinit=self.values[self.mode][key],
                              valstep=step, color=BLUE)
            sl.valtext.set_visible(False)
            sl.label.set_fontsize(12)
            tb = TextBox(ta, "", initial=de(self.values[self.mode][key], 3),
                         color="white", hovercolor="#edf4fc")
            tb.text_disp.set_fontsize(10)
            sl.on_changed(lambda value, k=key: self.slider_changed(k, value))
            tb.on_submit(lambda value, k=key: self.text_changed(k, value))
            self.controls.extend([(sl, sa), (tb, ta)])
            self.sliders[key] = sl
            self.inputs[key] = tb

    def slider_changed(self, key, value):
        if self.busy:
            return
        self.values[self.mode][key] = float(value)
        self.busy = True
        try:
            self.inputs[key].set_val(de(value, 3))
        finally:
            self.busy = False
        self.draw()

    def text_changed(self, key, text):
        if self.busy:
            return
        old = self.values[self.mode][key]
        sl = self.sliders[key]
        try:
            value = parse(text)
            if math.isfinite(value):
                if value < sl.valmin and text.strip() == de(sl.valmin, 3):
                    value = sl.valmin
                if value > sl.valmax and text.strip() == de(sl.valmax, 3):
                    value = sl.valmax
            if not math.isfinite(value) or not sl.valmin <= value <= sl.valmax:
                raise ValueError
        except ValueError:
            value = old
        # Direkte Eingaben dürfen feiner als die Schieberegler-Schritte sein.
        self.busy = True
        try:
            self.values[self.mode][key] = value
            sl.set_val(value)
            self.inputs[key].set_val(de(value, 3))
        finally:
            self.busy = False
        self.draw()

    def change_mode(self, mode):
        if mode != self.mode:
            self.mode = mode
            self.build_controls()
            self.draw()

    def toggle(self, name):
        if name == "Amplitude / Periode":
            self.show_marks = not self.show_marks
        else:
            self.curves[name] = not self.curves[name]
        self.draw()

    def reset_mode(self, _event):
        self.busy = True
        try:
            for key, _, _, _, _, init in SPECS[self.mode]:
                self.values[self.mode][key] = init
                self.sliders[key].set_val(init)
                self.inputs[key].set_val(de(init, 3))
        finally:
            self.busy = False
        desired = (True, False, True)
        for i, state in enumerate(desired):
            if self.checks.get_status()[i] != state:
                self.checks.set_active(i)
        self.draw()

    def draw(self):
        ax, right = self.ax, self.right
        ax.clear()
        right.clear()
        right.set_xticks([]); right.set_yticks([])
        for spine in right.spines.values():
            spine.set_color("#d3dce6")
        v = self.values[self.mode]
        if self.mode == "Mathematik":
            a, b, c, d = (v[k] for k in ("a", "b", "c", "d"))
            x = np.linspace(-2*np.pi, 2*np.pi, 1800)
            phase = b*(x-c)
            ys, yc = a*np.sin(phase)+d, a*np.cos(phase)+d
            period = 2*np.pi/b
            amp, center = abs(a), d
            ax.set_xlabel(r"$x$ / rad", fontsize=12)
            ax.set_ylabel(r"$f(x)$", fontsize=12)
            self.formula.set_text(r"$f_{\mathrm{sin}}(x)=a\,\sin\,\left[b\,\left(x-c\right)\right]+d$"
                                  r"     $f_{\mathrm{cos}}(x)=a\,\cos\,\left[b\,\left(x-c\right)\right]+d$")
            ax.xaxis.set_major_locator(MultipleLocator(np.pi/2))
            ax.xaxis.set_major_formatter(FuncFormatter(pi_label))
            ylim = max(3.5, (abs(d)+amp)/0.75 + 0.2)
            ax.set_ylim(-ylim, ylim)
            period_text = f"{de(period,3)} rad" if amp else "nicht definiert"
            info = [
                (r"Amplitude $|a|$", de(amp)),
                (r"Periode $2\,\pi/b$", period_text),
                (r"Verschiebung $c$", f"{de(c,3)} rad"),
                (r"Mittellinie $d$", de(d)),
            ]
            explanation = "Bogenmaß: π rad = 180°\n\na: Streckung / Spiegelung\nb: horizontale Skalierung\nc: horizontale Verschiebung\nd: vertikale Verschiebung"
            first_peak = c + (np.pi/2 if self.curves["Sinus"] else 0)/b
            if a < 0:
                first_peak += period/2
        else:
            A, f, phi = (v[k] for k in ("A", "f", "phi"))
            omega = 2*np.pi*f
            period = 1/f
            x = np.linspace(0, 6, 1800)
            phase = omega*x+phi
            ys, yc = A*np.sin(phase), A*np.cos(phase)
            amp, center = A, 0
            ax.set_xlabel(r"$t$ / s", fontsize=12)
            ax.set_ylabel(r"$s$ / m", fontsize=12)
            self.formula.set_text(r"$s_{\mathrm{sin}}(t)=\hat{s}\,\sin\,\left(\omega\,t+\varphi_0\right)$"
                                  r"     $s_{\mathrm{cos}}(t)=\hat{s}\,\cos\,\left(\omega\,t+\varphi_0\right)$")
            ax.xaxis.set_major_locator(MultipleLocator(1))
            ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: de(x)))
            ax.set_ylim(-.68, .68)
            info = [
                (r"Amplitude $\hat{s}$", f"{de(A,3)} m"),
                (r"Frequenz $f$", f"{de(f,3)} Hz"),
                (r"Periodendauer $T=1/f$", f"{de(period,3)} s"),
                (r"Kreisfrequenz $\omega=2\,\pi\,f$", f"{de(omega,3)} rad/s"),
                (r"Anfangsphase $\varphi_0$", f"{de(phi,3)} rad = {de(np.degrees(phi),1)}°"),
            ]
            explanation = "Die Frequenz bestimmt, wie\nschnell die Schwingung verläuft.\nDie Anfangsphase legt den\nStartpunkt der Schwingung fest.\nZusammenhang: $\\varphi_0=-b\\,c$."
            first_peak = ((np.pi/2 if self.curves["Sinus"] else 0)-phi)/omega
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: de(x)))
        ax.set_xlim(x[0], x[-1])
        ax.grid(True, color="#dce4ec", linewidth=.7)
        ax.axhline(0, color="#718096", lw=.9)
        if x[0] < 0:
            ax.axvline(0, color="#718096", lw=.9)
        if self.curves["Sinus"]:
            ax.plot(x, ys, color=BLUE, lw=2.2, label="Sinus")
        if self.curves["Cosinus"]:
            ax.plot(x, yc, color=ORANGE, lw=2.2, label="Cosinus")
        if any(self.curves.values()):
            ax.legend(loc="upper right", framealpha=.93)
        if self.show_marks and any(self.curves.values()) and amp > 0:
            ax.axhline(center, color=MUTED, linestyle="--", lw=.9)
            ax.axhline(center+amp, color=MUTED, linestyle=":", lw=.9)
            ax.axhline(center-amp, color=MUTED, linestyle=":", lw=.9)
            peak = first_peak + math.ceil((x[0]-first_peak)/period)*period
            # Eine vollständige Periode markieren, falls innerhalb des sichtbaren Bereichs.
            color = BLUE if self.curves["Sinus"] else ORANGE
            if peak <= x[-1]:
                ax.annotate("", (peak,center+amp), (peak,center),
                            arrowprops=dict(arrowstyle="<->", lw=1.5, color=color))
                ax.text(peak + .012*(x[-1]-x[0]), center+amp/2,
                        r"$|a|$" if self.mode=="Mathematik" else r"$\hat{s}$",
                        color=color, va="center", fontsize=11)
            if peak+period <= x[-1]:
                y = center-amp - .045*(ax.get_ylim()[1]-ax.get_ylim()[0])
                ax.annotate("", (peak+period,y), (peak,y),
                            arrowprops=dict(arrowstyle="<->", lw=1.4, color=color))
                ax.annotate(r"$T$" if self.mode=="Physik" else r"$2\,\pi/b$",
                            xy=(peak+period/2, y), xytext=(0, -7),
                            textcoords="offset points", color=color,
                            ha="center", va="top", fontsize=11)
                ax.axvline(peak, color=color, alpha=.28, ls="--", lw=.8)
                ax.axvline(peak+period, color=color, alpha=.28, ls="--", lw=.8)
        right.text(.06,.94,"Aktuelle Größen", transform=right.transAxes,
                   color=DARK, fontsize=12, weight="bold", va="top")
        for i,(label,value) in enumerate(info):
            y=.84-i*.105
            right.text(.06,y,label, transform=right.transAxes, fontsize=10, color=MUTED, va="top")
            right.text(.06,y-.045,value, transform=right.transAxes, fontsize=12, color=DARK, weight="bold", va="top")
        right.text(.06, .35 if self.mode=="Mathematik" else .29, explanation,
                   transform=right.transAxes, fontsize=10, color=MUTED, va="top", linespacing=1.35)
        self.fig.canvas.draw_idle()

if __name__ == "__main__":
    app = Simulation()
    plt.show()
