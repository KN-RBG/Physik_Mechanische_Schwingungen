# 08 – Energie bei harmonischen Schwingungen

**Entwicklungsstand: Python persönlich freigegeben (23.12.2026); HTML getestet, wartet auf persönliche Freigabe. Nicht offiziell veröffentlicht.**

Idealer horizontaler Federschwinger, Energie-Zeit- und Energie-Ort-Diagramm; Energieerhaltung.

- [Python-Prototyp](energie.py) – freigegeben
- [Eigenständig lauffähige HTML-Testfassung](simulation.html) – persönliche HTML-Freigabe ausstehend
- [Python-Testbericht](tests/Simulation08_Testbericht.pdf)
- [HTML-Testbericht und mögliche Abweichungen](HTML_TESTBERICHT.md)
- [Python-Screenshot 1366 × 768](tests/Simulation08_1366x768.png)
- [Python-Screenshot 1000 × 645](tests/Simulation08_1000x645.png)
- [HTML-Screenshot Start](tests/HTML08_Start_1366x768.png)
- [HTML-Screenshot Energieverläufe](tests/HTML08_Verlaeufe_1366x768.png)

Testergebnis Python nach typografischer Überarbeitung: 10/10 Modelltestgruppen, 29/29 GUI-Prüfgruppen bestanden. Grafische Prüfungen erfolgten auf einem virtuellen Linux-Desktop. Python persönlich freigegeben.

HTML: **53/53 Prüfgruppen bestanden**, 423 numerische Python-Vergleichsfälle mit je neun Werten, 48 zusätzliche Randfälle zur Layoutprüfung, vier Bildschirmauflösungen, tatsächlicher Offline-Browserstart. Persönliche Prüfung unter Windows im verwendeten Browser ausstehend.

Python: Python 3 mit NumPy und Matplotlib; Tkinter gemäß Testbericht. Lokaler Selbsttest: `python energie.py --test`. HTML: Datei speichern und per Doppelklick im Browser öffnen; keine Zusatzpakete oder Internetverbindung erforderlich.

Typografie-Nachprüfung: [Kapitelbericht](../../TYPOGRAFIE_NACHPRUEFUNG.md). Die freigegebene Python-Fassung verwendet einheitliche Sans-Schrift und echte MathText-Größen/Indizes; HTML verwendet durchgängig Sans-Schrift, echte Kursiv- und Tief-/Hochstellung sowie Dezimalkommazahlen.

Eine Integration ins zentrale Portal oder offizielle didaktische Veröffentlichung erfolgt erst nach entsprechender ausdrücklicher Freigabe.
