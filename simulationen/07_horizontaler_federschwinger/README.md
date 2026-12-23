# 07 – Horizontaler Federschwinger

**Entwicklungsstand: Python und HTML persönlich freigegeben; veröffentlicht am 23.12.2026.**

Wagen zwischen zwei Zugfedern; Gleichgewicht, Einzelkräfte, Rückstellkraft und resultierende Richtgröße $D^*=D_1+D_2$. Zeitmarken und progressive Diagramme.

- [Python herunterladen](https://kn-rbg.github.io/Physik_Mechanische_Schwingungen/simulationen/07_horizontaler_federschwinger/horizontaler_federschwinger.py) – freigegeben
- [HTML-Simulation starten](https://kn-rbg.github.io/Physik_Mechanische_Schwingungen/simulationen/07_horizontaler_federschwinger/simulation.html) – freigegeben und eigenständig lauffähig
- [Zentrales Simulationsportal](https://kn-rbg.github.io/Physik_Simulationen/) – HTML, Python und QR-Code
- [Python-Testbericht](tests/Simulation07_Testbericht.pdf)
- [HTML-Testbericht und mögliche Abweichungen](HTML_TESTBERICHT.md)
- [HTML-Screenshot Start](tests/HTML07_Start_1366x768.png)
- [HTML-Screenshot asymmetrische Anordnung](tests/HTML07_Asymmetrisch_1366x768.png)
- [HTML-Screenshot kleines PC-Fenster](tests/HTML07_Layout_1000x690.png)

Python nach typografischer Überarbeitung: 9/9 Modelltests, 32/32 GUI-Prüfgruppen bestanden. Grafische Prüfungen erfolgten auf einem virtuellen Linux-Desktop. Der Python-Prototyp ist persönlich freigegeben.

HTML: 41/41 vollständige Browser-Prüfgruppen, 6/6 ergänzende Typografie- und Layout-Prüfgruppen bestanden. 340 physikalische Modellfälle mit je 14 Vergleichsgrößen direkt gegen Python geprüft (maximale absolute Abweichung 0 im durchgeführten Testlauf), Offline-Start und reale Bedienung im Browser überprüft. Die ausdrückliche Veröffentlichungsfreigabe ist am 23.12.2026 erteilt worden.

Python: Python 3 mit NumPy und Matplotlib; Tkinter gemäß Testbericht. Lokaler Selbsttest: `python horizontaler_federschwinger.py --test`. HTML: Datei speichern und im Browser öffnen; keine Zusatzpakete oder Internetverbindung erforderlich.

Typografie-Nachprüfung: [Kapitelbericht](../../TYPOGRAFIE_NACHPRUEFUNG.md). Die freigegebene Python-Fassung verwendet einheitliche Sans-Schrift und echte MathText-Größen/Indizes; HTML verwendet durchgängig Sans-Schrift sowie semantische Kursiv-, Index- und Hochstellungen.

Die freigegebene HTML- und Python-Fassung sind im zentralen Portal veröffentlicht; die HTML-Datei bleibt gegenüber der freigegebenen Testfassung unverändert.
