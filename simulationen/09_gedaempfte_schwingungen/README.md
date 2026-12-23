# 09 – Gedämpfte Schwingungen

**Entwicklungsstand: Python getestet; persönliche Python-Freigabe ausstehend. Nicht offiziell veröffentlicht.**

Konstante Gleitreibung mit Haftgrenze und geschwindigkeitsproportionale Dämpfung; Schwingfall, Grenzfall, Kriechfall; progressive Diagramme.

Die Checkboxen **Konstant** und **Viskos** unter „s-t-Kurven“ blenden unabhängig voneinander die jeweilige Auslenkungskurve ein und aus. Zugehörige Umkehrpunkte und lineare bzw. exponentielle Hüllen sowie Legendeneinträge werden mit ausgeblendet. Die ungedämpfte Referenz bleibt separat schaltbar. Wagenbewegungen und Energie-Zeit-Diagramm bleiben unverändert sichtbar; beim Wiedereinblenden erscheint der gesamte bisherige Kurvenverlauf. „Startwerte“ aktiviert beide Kurven wieder.

- [Python-Prototyp](gedaempfte_schwingungen.py)
- [Testbericht](tests/Simulation09_Testbericht.pdf)
- [Screenshot Simulation09_Vergleich_1366x768.png](tests/Simulation09_Vergleich_1366x768.png)
- [Screenshot Einzelkurve viskos](tests/Simulation09_Einzelkurve_viskos_1366x768.png)
- [Screenshot Simulation09_Grenzfall_1366x768.png](tests/Simulation09_Grenzfall_1366x768.png)

Testergebnis nach Ergänzung der Kurven-Checkboxen (23.12.2026): 15/15 Modelltests, 49/49 GUI-Prüfgruppen. Tatsächliche grafische Prüfungen erfolgten auf einem virtuellen Linux-Desktop. Windows-Praxistest und HTML-Version stehen noch aus.

Python 3 mit NumPy und Matplotlib; Tkinter gemäß Testbericht. Lokaler Selbsttest: `python gedaempfte_schwingungen.py --test`.

Typografie-Nachprüfung: [Kapitelbericht](../../TYPOGRAFIE_NACHPRUEFUNG.md). Die neue Fassung verwendet einheitliche Sans-Schrift und echte MathText-Größen/Indizes; Screenshots und Testprotokolle zeigen die überarbeitete Fassung.
