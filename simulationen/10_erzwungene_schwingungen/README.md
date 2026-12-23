# 10 – Erzwungene Schwingungen und Resonanz

**Entwicklungsstand: Python und HTML persönlich freigegeben; veröffentlicht am 23.12.2026.**

Gefederter horizontaler Schwinger mit motorischem, sinusförmig bewegtem rechten Federende. Veränderliche Masse, Richtgröße, Dämpfung, Erregeramplitude und Erregerfrequenz; progressive Bewegung und Zeitdiagramm, Frequenzantwort mit Resonanzkurve und Phasenrückstand.

- [Python herunterladen](https://kn-rbg.github.io/Physik_Mechanische_Schwingungen/simulationen/10_erzwungene_schwingungen/erzwungene_schwingungen.py) – freigegeben
- [HTML-Simulation starten](https://kn-rbg.github.io/Physik_Mechanische_Schwingungen/simulationen/10_erzwungene_schwingungen/simulation.html) – freigegeben und eigenständig lauffähig
- [Zentrales Simulationsportal](https://kn-rbg.github.io/Physik_Simulationen/) – HTML, Python und QR-Code
- [Python-Testbericht](tests/Simulation10_Testbericht.pdf)
- [HTML-Testbericht und mögliche Abweichungen](HTML_TESTBERICHT.md)
- [HTML-Screenshot Start](tests/HTML10_Start_1366x768.png)
- [HTML-Screenshot stationäre Resonanz](tests/HTML10_Resonanz_Eingeschwungen_1366x768.png)
- [HTML-Screenshot Einschwingvorgang](tests/HTML10_Resonanz_Einschwingvorgang_1366x768.png)
- [HTML-Screenshot Resonanzkatastrophe](tests/HTML10_Resonanzkatastrophe_1366x768.png)

## Bedienung

Die drei Vorwahltasten stellen die Erregerfrequenz unterhalb, exakt auf oder oberhalb der Eigenfrequenz ein. Beim Klick in ein Frequenzdiagramm lässt sich die Frequenz direkt wählen. Die exakte Eigenfrequenz bleibt intern erhalten, auch wenn der Eingabewert gerundet angezeigt wird.

Bei eingeschalteter Dämpfung und **Eingeschwungen starten** zeigt die Antwort im Fall \(f_\mathrm{E}=f_0\) exakt den stationären Phasenrückstand \(\pi/2\) (eine Viertelperiode). Ohne diesen Haken startet der Schwinger aus der Ruhelage; im Einschwingvorgang überlagert sich die freie Bewegung, sodass die momentane Kurvenverschiebung noch nicht exakt einer Viertelperiode entspricht.

**Dämpfung aktiv** lässt sich vollständig abschalten. Der letzte positive Dämpfungswert wird beim erneuten Einschalten wiederhergestellt. Ohne Dämpfung ist ein eingeschwungener Start gesperrt. Wähle die mittlere Frequenzvorwahltaste und starte: Die Amplitude wächst bei exakter Resonanz unbegrenzt, gestrichelte lineare Hüllkurven erscheinen im Zeitdiagramm, und der Pol wird im Frequenzdiagramm mit ∞ gekennzeichnet (kein erfundenes endliches Maximum).

## Qualitätskontrolle

Python: 15/15 Modell- und 41/41 GUI-Prüfgruppen bestanden. Ergänzende gezielte Phasenprüfung: 9/9 Gruppen bestanden. Tatsächlicher GUI-Test unter Linux/Tk/X11; persönliche Python-Freigabe liegt vor.

HTML: **76/76 Browser-Prüfgruppen bestanden**; 10.290 numerische Python-Vergleichsfälle (Positionen, Frequenzen, Frequenzamplituden, Phasen sowie Grenzfallklassifikation), sechs unabhängig integrierte RK4-Referenzfälle, vier Fenstergrößen, tatsächlicher Offline-Browserstart.

Python 3 benötigt NumPy und Matplotlib sowie Tkinter. Selbsttest: `python erzwungene_schwingungen.py --test`. HTML: Datei speichern und per Doppelklick im Browser öffnen; keine Zusatzpakete oder Internetverbindung erforderlich.

Die freigegebene HTML- und Python-Fassung sind im zentralen Portal veröffentlicht; die HTML-Datei bleibt gegenüber der freigegebenen Testfassung unverändert.
