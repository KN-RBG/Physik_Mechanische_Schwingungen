# 06 – Fadenpendel

**Entwicklungsstand: Python getestet; persönliche Python-Freigabe ausstehend. Nicht offiziell veröffentlicht.**

Mathematisches Pendel, Kräftezerlegung, exakte Lösung und Kleinwinkelnäherung, progressive Diagramme und Zeitmessung.

- [Python-Prototyp](fadenpendel.py)
- [Testbericht](tests/Simulation06_Testbericht.pdf)
- [Screenshot Simulation06_Vergleich_1366x768.png](tests/Simulation06_Vergleich_1366x768.png)
- [Screenshot Simulation06_Kompakt_1000x660.png](tests/Simulation06_Kompakt_1000x660.png)

Testergebnis nach typografischer Überarbeitung: 9/9 Modelltests, 35/35 GUI-Prüfgruppen; 21 numerische Referenzfälle. Tatsächliche grafische Prüfungen erfolgten auf einem virtuellen Linux-Desktop. Windows-Praxistest und HTML-Version stehen noch aus.

Python 3 mit NumPy und Matplotlib; Tkinter gemäß Testbericht. Lokaler Selbsttest: `python fadenpendel.py --test`.

Typografie-Nachprüfung: [Kapitelbericht](../../TYPOGRAFIE_NACHPRUEFUNG.md). Die neue Fassung verwendet einheitliche Sans-Schrift und echte MathText-Größen/Indizes; Screenshots und Testprotokolle zeigen die überarbeitete Fassung.
