# 06 – Fadenpendel

**Status:** Korrigierter und getesteter Python-Prototyp; persönliche Freigabe ausstehend. Die HTML-Umsetzung hat nicht begonnen.

Grundlage: Unterrichtsskript Kapitel 4, S. 4-32, 4-36. Die Simulation untersucht die Kräfte am mathematischen Pendel und den Einfluss der Pendellänge und der Masse auf die Periodendauer. Gemäß Nutzerkorrektur ist die maximale Winkelamplitude auf **0°–15°** beschränkt; der Startwert beträgt 10°. Es gibt kein separates Modell für die Kleinwinkelnäherung, keinen Auswahlhaken dafür und keine Vergleichskurven.

## Physikalisches Modell

Massenloser Faden, punktförmiger Pendelkörper, keine Reibung; positive Bogenlänge rechts von der Ruhelage. Es gilt $s=l\varphi$, $F_\mathrm{rück}=-mg\sin\varphi$, $\ddot\varphi=-(g/l)\sin\varphi$. Integration mit RK4 (8192 Zeitabschnitte pro Periode), periodische Interpolation; theoretische Periodendauer aus dem vollständigen elliptischen Integral über AGM. Die angezeigte Periodendauer $T_\mathrm{theo}$ stammt somit aus der exakten Bewegungsgleichung, nicht aus der Unterrichtsnäherung $2\pi\sqrt{l/g}$ (bei 15° Abweichung rund 0,43 %). Die Richtgröße $D_0=mg/l$ gilt lokal an der Ruhelage. Bei Amplitude null wird theoretisch der Grenzwert angezeigt; Schwingungszeit kann dann nicht gemessen werden.

## Bedienung

Synchronisierte Schieberegler und direkte Zahleneingaben für Länge, Masse, Winkelamplitude und Wiedergabetempo; separate Kräftezerlegung, Fadenspannung, ein-/ausblendbare Theorie; Start/Pause, Zurückspulen, Startwerte, Zeitfenster; unabhängige virtuelle Stoppuhr mit anwenderseitiger Eingabe der Schwingungszahl. Diagramme werden bis zur aktuellen Simulationszeit aufgebaut.

## Tests

- 9/9 numerische Modelltests bestanden.
- Unabhängiger SciPy-Referenzvergleich: 21 Parameterkombinationen zu je 4.001 Zeitpunkten innerhalb der zulässigen Winkel, maximale Abweichungen 8,88 · 10⁻¹⁶ s (Periodendauer), 1,92 · 10⁻⁸ rad (Winkel), 1,36 · 10⁻⁷ rad/s (Winkelgeschwindigkeit).
- 38/38 GUI-Prüfgruppen bestanden; 1366 × 768 und kompaktes Fenster 1000 × 660 optisch überprüft. Kein persönlicher Windows-Praxistest.

Start: Python 3 mit NumPy, Matplotlib, Tkinter; Selbsttest per `--test`. Keine externe Datenversorgung.

Aktuelle Screenshots: [Start](tests/Simulation06_Start_1366x768.png), [15°](tests/Simulation06_15Grad_1366x768.png), [Kompakt](tests/Simulation06_Kompakt_1000x660.png). Der frühere Screenshot „Simulation06_Vergleich_1366x768.png“ dokumentiert ausschließlich den überholten Entwicklungsstand vor dieser Korrektur.
