# Typografie und Notation – Nachprüfung der Python-Prototypen 05–10

Stand 22.12.2026, Anlass: Windows-Praxistest Simulation 05. Die veröffentlichten Simulationen 01–04 dienen als Referenz. Keine Änderungen an ihnen, am Portal, an QR-Codes oder der Projektzentrale.

## Befund und Korrektur

In 05–10 wurden mathematische Unicode-Ersatzzeichen in Tk-Beschriftungen verwendet. Auf Windows können diese Zeichen eine andere Schriftfamilie und unterschiedliche Schriftstärken hervorrufen. Die physikalische Notation und Indizes waren dadurch nicht überall konsistent. Die überarbeiteten Entwicklungsfassungen verwenden stattdessen Matplotlib MathText für Formeln und Größen in Reglerbeschriftungen, dynamischen Werten, Achsen und Legenden; in 05 auch für Tabellenköpfe und Dialogfelder. Die Auswahl der gemeinsamen Sans-Schrift berücksichtigt die in Tk und Matplotlib verfügbare Schriftfamilie (Arial, DejaVu Sans oder Liberation Sans); für mathematische Größen werden echte kursiv gesetzte Zeichen und typografisch gesetzte Indizes verwendet. Beschreibende Indizes wie res, mess, pot, kin stehen aufrecht, variable Indizes kursiv. Zahlen, Einheiten und normale UI-Texte stehen aufrecht, Dezimalkomma bleibt erhalten. Titel dunkel auf hellem Hintergrund analog 01–04, Fett nur für Titel und Zwischenüberschriften, einheitliche normale Beschriftungen. 05 verwendet in der nativen Achsen-Auswahl ausgeschriebene Größenbezeichnungen und in den Diagrammen korrekt gesetzte mathematische Achsenbeschriftungen. Die physikalischen Modelle und vorhandenen Funktionen bleiben unverändert.

## Tatsächlich ausgeführte Nachprüfungen

| Nr. | Python-Datei | Modelltests | GUI-Prüfgruppen | Screenshot-Anwendungsfenster |
|---|---|---:|---:|---|
| 05 | [periodendauer_richtgroesse.py](simulationen/05_periodendauer_richtgroesse/periodendauer_richtgroesse.py) | 8/8 | 44/44 | 1000 × 690, 1326 × 722, 1880 × 960 |
| 06 | [fadenpendel.py](simulationen/06_fadenpendel/fadenpendel.py) | 9/9 | 35/35 | 1000 × 660, 1326 × 722 |
| 07 | [horizontaler_federschwinger.py](simulationen/07_horizontaler_federschwinger/horizontaler_federschwinger.py) | 9/9 | 32/32 | 1000 × 660, 1326 × 722 |
| 08 | [energie.py](simulationen/08_energie/energie.py) | 10/10 | 29/29 | 1000 × 645, 1320 × 716 |
| 09 | [gedaempfte_schwingungen.py](simulationen/09_gedaempfte_schwingungen/gedaempfte_schwingungen.py) | 15/15 | 35/35 | 1000 × 690, 1326 × 722 |
| 10 | [erzwungene_schwingungen.py](simulationen/10_erzwungene_schwingungen/erzwungene_schwingungen.py) | 13/13 | 31/31 | 1000 × 690, 1326 × 722 |

**Gesamt: 64/64 Modelltestgruppen, 206/206 GUI-Prüfgruppen.** Tatsächliche Tkinter-/Matplotlib-GUI unter virtuellem Linux-Desktop, visuelle Prüfung der Screenshots, korrigierte Überlappungsstellen, überprüfte Hauptbedienelemente und erneut ausgeführte Funktionsprüfungen. In 05 wurde zusätzlich ein nahezu vollbildgroßes Fenster (1880 × 960) geprüft, entsprechend der Größe des Nutzer-Screenshots. Die einzelnen Berichte, Screenshots und Logs sind in den jeweiligen Tests-Ordnern abgelegt. In 05 wurde die Zeitmessungsprüfung um die gemessene Start-/Stopp-Callback-Latenz präzisiert, damit CPU-Last nicht fälschlich als physikalischer Zeitfehler bewertet wird.

## Ausstehend

Die erneute persönliche Windows-Praxisprüfung einschließlich der dargestellten Schriftarten ist noch offen. Die Resultate zeigen die tatsächlichen Linux-Desktopprüfungen und begründen keine Behauptung über eine bereits ausgeführte Windows-Prüfung. Die veröffentlichten Referenzen 01–04 wurden auf Quellcode-Ebene gesichtet (MathText statt Unicode-Mathematikersatzzeichen); keine Änderungen. Die Entwicklungsfassungen sind nicht offiziell veröffentlicht.
