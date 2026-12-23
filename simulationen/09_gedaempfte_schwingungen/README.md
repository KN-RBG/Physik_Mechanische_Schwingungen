# 09 – Gedämpfte Schwingungen

**Entwicklungsstand: Python persönlich freigegeben (23.12.2026); HTML getestet, wartet auf persönliche Freigabe. Nicht offiziell veröffentlicht.**

Konstante Gleitreibung mit Haftgrenze und geschwindigkeitsproportionale Dämpfung; Schwingfall, Grenzfall, Kriechfall; progressive Diagramme.

Die Checkboxen **Konstant** und **Viskos** unter „s-t-Kurven“ blenden unabhängig voneinander die jeweilige Auslenkungskurve ein und aus. Zugehörige Umkehrpunkte und lineare bzw. exponentielle Hüllen sowie Legendeneinträge werden mit ausgeblendet. Die ungedämpfte Referenz bleibt separat schaltbar. Wagenbewegungen und Energie-Zeit-Diagramm bleiben unverändert sichtbar; beim Wiedereinblenden erscheint der gesamte bisherige Kurvenverlauf. „Startwerte“ aktiviert beide Kurven wieder.

- [Python-Prototyp](gedaempfte_schwingungen.py) – freigegeben
- [Eigenständig lauffähige HTML-Testfassung](simulation.html) – persönliche HTML-Freigabe ausstehend
- [Python-Testbericht](tests/Simulation09_Testbericht.pdf)
- [HTML-Testbericht und mögliche Abweichungen](HTML_TESTBERICHT.md)
- [Screenshot Simulation09_Vergleich_1366x768.png](tests/Simulation09_Vergleich_1366x768.png)
- [Screenshot Einzelkurve viskos](tests/Simulation09_Einzelkurve_viskos_1366x768.png)
- [Screenshot Simulation09_Grenzfall_1366x768.png](tests/Simulation09_Grenzfall_1366x768.png)
- [HTML-Screenshot Start](tests/HTML09_Start_1366x768.png)
- [HTML-Screenshot Auslenkungs- und Energieverläufe](tests/HTML09_Verlaeufe_1366x768.png)
- [HTML-Screenshot viskose Einzelkurve](tests/HTML09_Einzelkurve_viskos_1366x768.png)

Testergebnis nach Ergänzung der Kurven-Checkboxen (23.12.2026): 15/15 Modelltests, 49/49 GUI-Prüfgruppen. Tatsächliche grafische Prüfungen erfolgten auf einem virtuellen Linux-Desktop. Python persönlich freigegeben.

HTML: **68/68 Prüfgruppen bestanden**, 2884 numerische Python-Vergleichsfälle mit je 16 skalaren Werten sowie Regime, Hüllen und vollständige Umkehrpunktfolgen; 48 zusätzliche Randfälle zur Layoutprüfung, vier Bildschirmauflösungen, tatsächlicher Offline-Browserstart. Persönliche Prüfung im Windows-/Edge-/Chrome-Browser ausstehend.

Python 3 mit NumPy und Matplotlib; Tkinter gemäß Testbericht. Lokaler Selbsttest: `python gedaempfte_schwingungen.py --test`. HTML: Datei speichern und per Doppelklick im Browser öffnen; keine Zusatzpakete oder Internetverbindung erforderlich.

Typografie-Nachprüfung: [Kapitelbericht](../../TYPOGRAFIE_NACHPRUEFUNG.md). Die freigegebene Python-Fassung verwendet einheitliche Sans-Schrift und echte MathText-Größen/Indizes; Screenshots und Testprotokolle zeigen die überarbeitete Fassung.

Die Integration ins zentrale Portal oder offizielle didaktische Veröffentlichung erfolgt erst nach entsprechender ausdrücklicher Freigabe.
