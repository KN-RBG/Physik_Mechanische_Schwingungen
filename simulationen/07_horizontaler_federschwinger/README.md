# 07 – Horizontaler Federschwinger

**Entwicklungsstand: Python persönlich freigegeben (23.12.2026); HTML getestet, wartet auf persönliche Freigabe. Nicht offiziell veröffentlicht.**

Wagen zwischen zwei Zugfedern; Gleichgewicht, Einzelkräfte, Rückstellkraft und resultierende Richtgröße $D^*=D_1+D_2$. Zeitmarken und progressive Diagramme.

- [Python-Prototyp](horizontaler_federschwinger.py) – freigegeben
- [Eigenständig lauffähige HTML-Testfassung](simulation.html) – persönliche HTML-Freigabe ausstehend
- [Python-Testbericht](tests/Simulation07_Testbericht.pdf)
- [HTML-Testbericht und mögliche Abweichungen](HTML_TESTBERICHT.md)
- [HTML-Screenshot Start](tests/HTML07_Start_1366x768.png)
- [HTML-Screenshot asymmetrische Anordnung](tests/HTML07_Asymmetrisch_1366x768.png)
- [HTML-Screenshot kleines PC-Fenster](tests/HTML07_Layout_1000x690.png)

Python nach typografischer Überarbeitung: 9/9 Modelltests, 32/32 GUI-Prüfgruppen bestanden. Grafische Prüfungen erfolgten auf einem virtuellen Linux-Desktop. Der Python-Prototyp ist persönlich freigegeben.

HTML: 41/41 vollständige Browser-Prüfgruppen, 6/6 ergänzende Typografie- und Layout-Prüfgruppen bestanden. 340 physikalische Modellfälle mit je 14 Vergleichsgrößen direkt gegen Python geprüft (maximale absolute Abweichung 0 im durchgeführten Testlauf), Offline-Start und reale Bedienung im Browser überprüft. Persönlicher HTML-Test unter Windows noch ausstehend.

Python: Python 3 mit NumPy und Matplotlib; Tkinter gemäß Testbericht. Lokaler Selbsttest: `python horizontaler_federschwinger.py --test`. HTML: Datei speichern und im Browser öffnen; keine Zusatzpakete oder Internetverbindung erforderlich.

Typografie-Nachprüfung: [Kapitelbericht](../../TYPOGRAFIE_NACHPRUEFUNG.md). Die freigegebene Python-Fassung verwendet einheitliche Sans-Schrift und echte MathText-Größen/Indizes; HTML verwendet durchgängig Sans-Schrift sowie semantische Kursiv-, Index- und Hochstellungen.

Eine Integration ins zentrale Portal oder offizielle didaktische Veröffentlichung erfolgt erst nach entsprechender ausdrücklicher Freigabe.
