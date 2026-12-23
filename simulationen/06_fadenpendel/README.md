# 06 – Fadenpendel

**Status:** Python und HTML persönlich freigegeben; veröffentlicht am 23.12.2026. HTML, Python und QR-Code im zentralen Simulationsportal.

Grundlage: Unterrichtsskript Kapitel 4, S. 4-32, 4-36. Die Simulation untersucht die Kräfte am mathematischen Pendel, den Einfluss der Pendellänge und die Unabhängigkeit der Periodendauer von der Masse. Gemäß Nutzerkorrektur ist die maximale Winkelamplitude auf **0°–15°** beschränkt; der Startwert beträgt 10°. Es gibt kein separates Modell für die Kleinwinkelnäherung, keinen Auswahlhaken dafür und keine Vergleichskurven.

## Physikalisches Modell

Massenloser Faden, punktförmiger Pendelkörper, keine Reibung; positive Bogenlänge rechts von der Ruhelage. Es gilt $s=l\varphi$, $F_\mathrm{rück}=-mg\sin\varphi$, $\ddot\varphi=-(g/l)\sin\varphi$. Integration mit RK4 (8192 Zeitabschnitte pro Periode), periodische Interpolation; theoretische Periodendauer aus dem vollständigen elliptischen Integral über AGM. Die angezeigte Periodendauer $T_\mathrm{theo}$ stammt somit aus der exakten Bewegungsgleichung, nicht aus der Unterrichtsnäherung $2\pi\sqrt{l/g}$ (bei 15° Abweichung rund 0,43 %). Die Richtgröße $D_0=mg/l$ gilt lokal an der Ruhelage. Bei Amplitude null wird theoretisch der Grenzwert angezeigt; Schwingungszeit kann dann nicht gemessen werden.

## Bedienung

Synchronisierte Schieberegler und direkte Zahleneingaben für Länge, Masse, Winkelamplitude und Wiedergabetempo; separate Kräftezerlegung, Fadenspannung, ein-/ausblendbare Theorie; Start/Pause, Zurückspulen, Startwerte, Zeitfenster; unabhängige virtuelle Stoppuhr mit anwenderseitiger Eingabe der Schwingungszahl. Diagramme werden bis zur aktuellen Simulationszeit aufgebaut.

## Tests

- 9/9 numerische Modelltests bestanden.
- Unabhängiger SciPy-Referenzvergleich: 21 Parameterkombinationen zu je 4.001 Zeitpunkten innerhalb der zulässigen Winkel, maximale Abweichungen 8,88 · 10⁻¹⁶ s (Periodendauer), 1,92 · 10⁻⁸ rad (Winkel), 1,36 · 10⁻⁷ rad/s (Winkelgeschwindigkeit).
- 38/38 GUI-Prüfgruppen bestanden; 1366 × 768 und kompaktes Fenster 1000 × 660 optisch überprüft. Kein persönlicher Windows-Praxistest.

Start: [Python herunterladen](https://kn-rbg.github.io/Physik_Mechanische_Schwingungen/simulationen/06_fadenpendel/fadenpendel.py) mit Python 3, NumPy, Matplotlib, Tkinter; Selbsttest per `python fadenpendel.py --test`. Keine externe Datenversorgung.

Aktuelle Python-Screenshots: [Start](tests/Simulation06_Start_1366x768.png), [15°](tests/Simulation06_15Grad_1366x768.png), [Kompakt](tests/Simulation06_Kompakt_1000x660.png). Der frühere Screenshot „Simulation06_Vergleich_1366x768.png“ dokumentiert ausschließlich den überholten Entwicklungsstand vor dieser Korrektur.

## Veröffentlichte HTML-Version

- [HTML-Simulation starten](https://kn-rbg.github.io/Physik_Mechanische_Schwingungen/simulationen/06_fadenpendel/simulation.html) – lokal im Browser öffnen; autonome Einzeldatei ohne externe Bibliotheken, Netzwerkzugriff oder Server.
- Dieselben physikalischen Modelle und Bedienelemente wie im persönlich freigegebenen Python-Prototyp. Umsetzung in JavaScript mit RK4/AGM und SVG-Diagrammen, keine Kleinwinkelnäherung, maximal 15°.
- 45/45 Prüfgruppen im Offline-Chromium/Playwright bestanden (inkl. Grenzfälle, tatsächliche Bedienelemente, Diagramme, Stoppuhr und responsive Layouts). Python-Parität bei 63 Parameterkombinationen zu je 301 Zeitpunkten (18.963 Zeitpunkte, 10 Zustandsgrößen); keine Periodenabweichung beim Test und übrige Abweichungen maximal 2,73 · 10⁻¹⁵ in jeweiliger SI-Einheit.
- [HTML-Testbericht](tests/Simulation06_HTML_Testbericht.pdf), [Prüfprotokoll](tests/html-tests.log), [Testprogramm](tests/test_html_06.py).
- Screenshots: [Start 1366×768](tests/Simulation06_HTML_Start_1366x768.png), [15° 1366×768](tests/Simulation06_HTML_15Grad_1366x768.png), [1920×1080](tests/Simulation06_HTML_1920x1080.png), [1000×660](tests/Simulation06_HTML_1000x660.png), [390×844 mit Scrollen](tests/Simulation06_HTML_390x844.png).
- Reproduktion: `python -m pip install playwright numpy matplotlib`, `python -m playwright install chromium`, anschließend `python tests/test_html_06.py` aus diesem Ordner. Alternativ vorhandenen Chromium-Pfad über `CHROMIUM_EXECUTABLE` angeben.
- Die ausdrückliche persönliche Veröffentlichungsfreigabe ist am 23.12.2026 erteilt worden. Die veröffentlichte HTML-Fassung ist unverändert. Firefox und Safari wurden nicht separat getestet.

[Zentrales Simulationsportal](https://kn-rbg.github.io/Physik_Simulationen/) – HTML, Python und QR-Code.
