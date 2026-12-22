# 10 – Erzwungene Schwingungen und Resonanz

**Entwicklungsstand: Python getestet; persönliche Python-Freigabe ausstehend. Nicht offiziell veröffentlicht.**

Erregerbewegung über Exzenter und zwei Federn; stationäre Amplituden- und Phasendiagramme, gedämpfte und ungedämpfte Grenzfälle.

- [Python-Prototyp](erzwungene_schwingungen.py)
- [Testbericht](tests/Simulation10_Testbericht.pdf)
- [Screenshot Simulation10_Start_1366x768.png](tests/Simulation10_Start_1366x768.png)
- [Screenshot Simulation10_Ungedaempfte_Resonanz_1366x768.png](tests/Simulation10_Ungedaempfte_Resonanz_1366x768.png)

Testergebnis: 13/13 Modelltestgruppen, 31/31 GUI-Prüfgruppen; unabhängiger RK4-Vergleich. Tatsächliche grafische Prüfungen erfolgten auf einem virtuellen Linux-Desktop. Windows-Praxistest und HTML-Version stehen noch aus.

Python 3 mit NumPy und Matplotlib; Tkinter gemäß Testbericht. Lokaler Selbsttest: `python erzwungene_schwingungen.py --test`.
