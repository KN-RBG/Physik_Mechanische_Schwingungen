# 09 – Gedämpfte Schwingungen

**Entwicklungsstand: Python getestet; persönliche Python-Freigabe ausstehend. Nicht offiziell veröffentlicht.**

Konstante Gleitreibung mit Haftgrenze und geschwindigkeitsproportionale Dämpfung; Schwingfall, Grenzfall, Kriechfall; progressive Diagramme.

- [Python-Prototyp](gedaempfte_schwingungen.py)
- [Testbericht](tests/Simulation09_Testbericht.pdf)
- [Screenshot Simulation09_Vergleich_1366x768.png](tests/Simulation09_Vergleich_1366x768.png)
- [Screenshot Simulation09_Grenzfall_1366x768.png](tests/Simulation09_Grenzfall_1366x768.png)

Testergebnis: 15/15 Modelltests, 32/32 GUI-Prüfgruppen. Tatsächliche grafische Prüfungen erfolgten auf einem virtuellen Linux-Desktop. Windows-Praxistest und HTML-Version stehen noch aus.

Python 3 mit NumPy und Matplotlib; Tkinter gemäß Testbericht. Lokaler Selbsttest: `python gedaempfte_schwingungen.py --test`.
