# 10 – Erzwungene Schwingungen und Resonanz

**Entwicklungsstand: Python getestet; persönliche Python-Freigabe ausstehend. Nicht offiziell veröffentlicht.**

Erregerbewegung über Exzenter und zwei Federn; stationäre Amplituden- und Phasendiagramme, gedämpfte und ungedämpfte Grenzfälle.

Der Schalter **Dämpfung aktiv** setzt den Reibungskoeffizienten exakt auf null und merkt den letzten positiven Wert. Im ungedämpften Fall ist der stationäre Start gesperrt. Bei Anregung mit Eigenfrequenz und nichtverschwindender Erregeramplitude zeigt das Zeitdiagramm die linear wachsende Hüllkurve; im Frequenzdiagramm wird der Pol als ∞ gekennzeichnet statt als künstlich endliche Spitze. Der ungedämpfte verstimmte Fall bleibt korrekt darstellbar. Mechanische Anschläge und reale Verluste sind nicht modelliert.

- [Python-Prototyp](erzwungene_schwingungen.py)
- [Testbericht](tests/Simulation10_Testbericht.pdf)
- [Screenshot Simulation10_Start_1366x768.png](tests/Simulation10_Start_1366x768.png)
- [Screenshot Simulation10_Ungedaempfte_Resonanz_1366x768.png](tests/Simulation10_Ungedaempfte_Resonanz_1366x768.png)

- [Screenshot Resonanzkatastrophe, kompaktes Fenster](tests/Simulation10_Resonanzkatastrophe_1000x690.png)

Testergebnis nach Ergänzung der Resonanzkatastrophe (23.12.2026): 15/15 Modelltestgruppen, 41/41 GUI-Prüfgruppen. Tatsächliche grafische Prüfungen erfolgten auf einem virtuellen Linux-Desktop. Windows-Praxistest und HTML-Version stehen noch aus.

Python 3 mit NumPy und Matplotlib; Tkinter gemäß Testbericht. Lokaler Selbsttest: `python erzwungene_schwingungen.py --test`.

Typografie-Nachprüfung: [Kapitelbericht](../../TYPOGRAFIE_NACHPRUEFUNG.md). Die neue Fassung verwendet einheitliche Sans-Schrift und echte MathText-Größen/Indizes; Screenshots und Testprotokolle zeigen die überarbeitete Fassung.
