# 05 – Periodendauer und Richtgröße

**Entwicklungsstand: Python persönlich freigegeben (22.12.2026); HTML getestet, wartet auf persönliche Freigabe. Nicht offiziell veröffentlicht.**

Virtuelles Federschwerependel, unabhängige Stoppuhr und Zeitmarken, Messwerttabelle, CSV-Export, freie Achsenwahl und Anpassung.

- [Python-Prototyp](periodendauer_richtgroesse.py) – freigegeben
- [Eigenständig lauffähige HTML-Testfassung](simulation.html) – persönliche HTML-Freigabe ausstehend
- [Python-Testbericht](tests/Simulation05_Testbericht.pdf)
- [HTML-Testbericht und mögliche Abweichungen](HTML_TESTBERICHT.md)
- [HTML-Screenshot Experiment](tests/HTML05_Experiment_1366x768.png)
- [HTML-Screenshot Messwertauswertung](tests/HTML05_Auswertung_1366x768.png)
- [HTML-Screenshot Demonstrationsmodus](tests/HTML05_Demo_1366x768.png)

Python nach typografischer Überarbeitung: 8/8 Modelltestgruppen, 44/44 GUI-Prüfgruppen bestanden. Grafische Prüfungen auf einem virtuellen Linux-Desktop; persönlich durch Mario Klein freigegeben.

HTML: 65/65 vollständige Browser-Prüfgruppen und anschließend 7/7 ergänzende Randfall-/Modell-Prüfgruppen bestanden. 240 Modellfälle gegen die freigegebene Python-Version, 64 Achsenkombinationen, 108 zusätzliche Skalen-Randfälle. Offline-Start und vier Exportformate tatsächlich geprüft. Persönliche Prüfung unter Windows noch ausstehend.

Python: Python 3 mit NumPy und Matplotlib; Tkinter gemäß Testbericht. Lokaler Selbsttest: `python periodendauer_richtgroesse.py --test`. HTML: Datei speichern und per Doppelklick im Browser öffnen; keine Zusatzpakete oder Internetverbindung erforderlich.

Typografie-Nachprüfung: [Kapitelbericht](../../TYPOGRAFIE_NACHPRUEFUNG.md). Die freigegebene Python-Fassung verwendet einheitliche Sans-Schrift und echte MathText-Größen/Indizes; HTML verwendet dieselbe durchgängige Sans-Notation mit semantischen Kursiv- und Indexformatierungen.

Eine Integration ins zentrale Portal oder offizielle didaktische Veröffentlichung erfolgt erst nach entsprechender ausdrücklicher Freigabe.
