# 09 – Gedämpfte Schwingungen

**Entwicklungsstand: Python und HTML persönlich freigegeben; veröffentlicht am 23.12.2026.**

Konstante Gleitreibung mit Haftgrenze und geschwindigkeitsproportionale Dämpfung; Schwingfall, Grenzfall, Kriechfall; progressive Diagramme.

Die Checkboxen **Konstant** und **Viskos** unter „s-t-Kurven“ blenden unabhängig voneinander die jeweilige Auslenkungskurve ein und aus. Zugehörige Umkehrpunkte und lineare bzw. exponentielle Hüllen sowie Legendeneinträge werden mit ausgeblendet. Die ungedämpfte Referenz bleibt separat schaltbar. Wagenbewegungen und Energie-Zeit-Diagramm bleiben unverändert sichtbar; beim Wiedereinblenden erscheint der gesamte bisherige Kurvenverlauf. „Startwerte“ aktiviert beide Kurven wieder.

- [Python herunterladen](https://kn-rbg.github.io/Physik_Mechanische_Schwingungen/simulationen/09_gedaempfte_schwingungen/gedaempfte_schwingungen.py) – freigegeben
- [HTML-Simulation starten](https://kn-rbg.github.io/Physik_Mechanische_Schwingungen/simulationen/09_gedaempfte_schwingungen/simulation.html) – freigegeben und eigenständig lauffähig
- [Zentrales Simulationsportal](https://kn-rbg.github.io/Physik_Simulationen/) – HTML, Python und QR-Code
- [Python-Testbericht](tests/Simulation09_Testbericht.pdf)
- [HTML-Testbericht und mögliche Abweichungen](HTML_TESTBERICHT.md)
- [Screenshot Simulation09_Vergleich_1366x768.png](tests/Simulation09_Vergleich_1366x768.png)
- [Screenshot Einzelkurve viskos](tests/Simulation09_Einzelkurve_viskos_1366x768.png)
- [Screenshot Simulation09_Grenzfall_1366x768.png](tests/Simulation09_Grenzfall_1366x768.png)
- [HTML-Screenshot Start](tests/HTML09_Start_1366x768.png)
- [HTML-Screenshot Auslenkungs- und Energieverläufe](tests/HTML09_Verlaeufe_1366x768.png)
- [HTML-Screenshot viskose Einzelkurve](tests/HTML09_Einzelkurve_viskos_1366x768.png)

Testergebnis nach Ergänzung der Kurven-Checkboxen (23.12.2026): 15/15 Modelltests, 49/49 GUI-Prüfgruppen. Tatsächliche grafische Prüfungen erfolgten auf einem virtuellen Linux-Desktop. Python persönlich freigegeben.

HTML: **68/68 Prüfgruppen bestanden**, 2884 numerische Python-Vergleichsfälle mit je 16 skalaren Werten sowie Regime, Hüllen und vollständige Umkehrpunktfolgen; 48 zusätzliche Randfälle zur Layoutprüfung, vier Bildschirmauflösungen, tatsächlicher Offline-Browserstart. Die ausdrückliche Veröffentlichungsfreigabe wurde am 23.12.2026 erteilt.

Python 3 mit NumPy und Matplotlib; Tkinter gemäß Testbericht. Lokaler Selbsttest: `python gedaempfte_schwingungen.py --test`. HTML: Datei speichern und per Doppelklick im Browser öffnen; keine Zusatzpakete oder Internetverbindung erforderlich.

Typografie-Nachprüfung: [Kapitelbericht](../../TYPOGRAFIE_NACHPRUEFUNG.md). Die freigegebene Python-Fassung verwendet einheitliche Sans-Schrift und echte MathText-Größen/Indizes; Screenshots und Testprotokolle zeigen die überarbeitete Fassung.

Die freigegebene HTML- und Python-Fassung sind im zentralen Portal veröffentlicht; die HTML-Datei bleibt gegenüber der freigegebenen Testfassung unverändert.
