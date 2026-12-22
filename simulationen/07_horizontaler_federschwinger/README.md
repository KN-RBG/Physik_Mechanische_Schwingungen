# 07 – Horizontaler Federschwinger

**Entwicklungsstand: Python getestet; persönliche Python-Freigabe ausstehend. Nicht offiziell veröffentlicht.**

Wagen zwischen zwei Zugfedern; Gleichgewicht, Einzelkräfte, Rückstellkraft und resultierende Richtgröße D* = D₁ + D₂. Zeitmarken und progressive Diagramme.

- [Python-Prototyp](horizontaler_federschwinger.py)
- [Testbericht](tests/Simulation07_Testbericht.pdf)
- [Screenshot Simulation07_Asymmetrisch_1366x768.png](tests/Simulation07_Asymmetrisch_1366x768.png)
- [Screenshot Simulation07_Kleines_Fenster_1000x660.png](tests/Simulation07_Kleines_Fenster_1000x660.png)

Testergebnis: 9/9 Modelltests, 30/30 GUI-Prüfgruppen. Tatsächliche grafische Prüfungen erfolgten auf einem virtuellen Linux-Desktop. Windows-Praxistest und HTML-Version stehen noch aus.

Python 3 mit NumPy und Matplotlib; Tkinter gemäß Testbericht. Lokaler Selbsttest: `python horizontaler_federschwinger.py --test`.
