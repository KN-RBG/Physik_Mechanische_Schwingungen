# HTML-Testbericht – Simulation 09: Gedämpfte Schwingungen

**Stand:** 23.12.2026 · Python persönlich freigegeben; HTML entwickelt und getestet, ausdrücklich freigegeben und veröffentlicht am 23.12.2026.

## Referenz und Umsetzung

Die verbindliche Python-Version `gedaempfte_schwingungen.py` aus dem Main-Branch wurde am 23.12.2026 aus GitHub gelesen und bytegleich mit der lokalen Referenz abgeglichen (Blob `f9117aafb3a4e9a269d10f8f124f8251c5661d7d`, SHA-256 `ca7e8903f32f4cb59ad7c17f9db45080d7180e1f0f940893c23e1f9df8ee1b18`). Die HTML-Datei nutzt ausschließlich eingebettetes HTML, CSS, JavaScript und SVG. Sie lässt sich per Doppelklick offline starten. Modell, Standardwerte, Parameterräume, Diagramme und Bedienelemente entsprechen der freigegebenen Python-Version. Farbgestaltung und Titelbereich folgen der Webgestaltung der vorhandenen Simulationen.

Zwei horizontale Federschwinger werden aus gleicher positiver Startauslenkung und Ruhe freigegeben. Bei konstanter Gleitreibung gilt $F_\mathrm{R}=-F_0\,\mathrm{sgn}(v)$; die Umkehrpunktamplituden nehmen je bewegter Halbperiode um $2F_0/D$ ab, solange die Umkehrpunkte alternieren. Ist die Rückstellkraft am Umkehrpunkt nicht größer als die Haftgrenze, ruht der Wagen. Die statische Reibungsgrenze wurde wie in Python gleich $F_0$ gesetzt; eine Restabweichung mit Restspannenergie ist möglich. Bei viskoser Dämpfung gilt $F_\mathrm{R}=-kv$, $\delta=k/(2m)$, $\omega_0=\sqrt{D/m}$ und $\omega_\mathrm{d}=\sqrt{\omega_0^2-\delta^2}$ im Schwingfall. Der kritische und überkritische Fall werden analytisch gesondert berechnet. Die mechanische Energie ist $E_\mathrm{mech}=Ds^2/2+mv^2/2$.

- Synchron animierte Federn und Wagen mit Ruhelage, aktuellen Auslenkungen und optionalen Kraftpfeilen.
- Fortschreitende Auslenkungs- und Energiediagramme ohne Zukunftskurven. Ungedämpfte Referenz, trockene Umkehrpunkte/linearer Trend und mathematische exponentielle Hülle separat steuerbar.
- Die Checkboxen „Konstant“ und „Viskos“ betreffen jeweils die entsprechende Auslenkungskurve mit Hüllen, Umkehrpunkten und Legenden. Wagenbewegungen und Energiegraphen bleiben unverändert sichtbar. Bei Wiederanzeige erscheint der gesamte bisherige Verlauf. Die ungedämpfte Referenz bleibt separat schaltbar.
- Masse, Richtgröße, Startamplitude, Gleitreibungsbetrag, viskoser Koeffizient und Tempo als synchronisierte Schieberegler und direkte Zahleneingaben; ungültige Werte werden abgewiesen. Der exakt berechnete aperiodische Grenzfall ist direkt anwählbar. Off-grid-Eingaben und die exakte Grenzfallgröße bleiben erhalten; die Schieberegler besitzen zusätzlich definierte Tastaturschritte.
- Zeitfenster 3, 6, 10, 20 s; Start/Pause/Fortsetzen, Anfang, Startwerte und automatischer Stopp. Parameter- und Zeitfensteränderungen beginnen bei null; Tempoänderungen bewahren Zeit und Laufzustand. 
- Dezimalkomma, wissenschaftliche Zehnerpotenzschreibweise statt e-Notation, kursive physikalische Größen sowie aufrechte Einheiten und beschreibende Indizes.

## Tatsächlich durchgeführte Prüfungen

**68/68 Prüfgruppen bestanden.** Ausgeführt in Chromium mit Playwright in virtueller Linux-Umgebung; echte HTML-Datei per `file://`, Netzwerk deaktiviert. Ergebnisse: `tests/html-tests.log` und `tests/html-results.json`.

- **Physikmodell:** 2884 deterministische Gitter-, Rand- und Zufallsfälle gegen die tatsächlich ausgeführte Python-Referenz, je 16 skalare Werte (Auslenkung und Geschwindigkeit aller drei Modelle, Energien, trockene Reibungskraft, Eigenperiode, Dämpfungskonstante, kritischer Reibungskoeffizient, Rückstellweg, Anfangsenergie, lineare Amplitudenhülle, Haftstatus). Maximale absolute Zahlenabweichung 3,2 · 10⁻¹⁴. Zusätzlich alle Regimeklassifikationen, exponentiellen Hüllen und vollständigen Umkehrpunktfolgen abgeglichen. Exakte Umkehr- und Haftgrenzzeiten, kritische Umgebung, sehr kleine Reibung, Nullamplitude, Nullreibung, Nichtnegativität und monotone Energieabnahme geprüft.
- **Bedienung:** reale Browserinteraktionen für alle sechs Eingabefelder und Regler, Tastatursteuerung, Grenzen, ungültige Zahlen, Grenzfall-Knopf, Start/Pause/Fortsetzen, automatischen Stopp und Neustart nach Ende, Parameter- und Tempoänderungen, Anfang, Fensterwahl, Reset.
- **Diagramme:** keine Zukunftsspuren am Start; fortschreitender Kurvenaufbau mit Ende bei aktueller Zeit. Beide neuen Sichtbarkeitsschalter sind unabhängig; zugehörige Hüllen, Punkte und Legendeneinträge folgen. Alle Kurven ausblendbar ohne leere Legende; Wiederanzeige des bisherigen Verlaufs. Unveränderte Energiegraphen, Wagenpositionen und Zeit beim Umschalten. Tatsächlicher Checkboxwechsel während laufender Animation, deren Fortschritt weiterläuft.
- **Grafik:** tatsächliche Browser-Screenshots bei 1920 × 1080, 1366 × 768, 1000 × 690 und 390 × 844; Start, fortgeschrittener Verlauf, viskose Einzelkurve, Grenz- und Kriechfall, Nullamplitude. Alle Bildschirmformate visuell geprüft. Keine horizontale Seitenüberbreite, Desktop ohne vertikales Scrollen; Smartphone in vertikaler Anordnung. Weitere 48 Kombinationen aus Randparametern und Auflösungen auf abgeschnittene SVG-Beschriftungen geprüft.
- **Technik:** keine externen Ressourcenabrufe und keine unbehandelten JavaScript-Fehler, Konsolenwarnungen oder -fehler.

## Mögliche Abweichungen zur Python-Version

- HTML nutzt SVG statt Matplotlib und native Browserregler statt Tkinter. Teilstrichabstände, Diagrammabmessungen und navyfarbener Titelbereich folgen der Webgestaltung. Bei schmalen Bildschirmen wird vertikal umgebrochen. Die mechanische Energieachse beginnt bei null, da negative Energiewerte nicht auftreten.
- Sehr kleine Werte erscheinen im HTML bewusst in wissenschaftlicher Zehnerpotenzschreibweise (anstelle bloßer Rundung auf null); direkte Eingaben bleiben dezimal editierbar. Der Grenzfall wird intern exakt gespeichert.
- Bei wechselnder Browser-/CPU-Auslastung kann sich die Bildwiederholrate ändern. Die Simulationszeit orientiert sich an der Browserzeit, die analytischen Modelle bleiben davon unabhängig.
- Keine festgestellten funktionalen Abweichungen im Modell, in den Anfangswerten, im Bedienkonzept oder Rücksetzverhalten.

Die HTML-Datei benötigt im Betrieb weder Bibliotheken noch Internet. Die automatisierten Tests liefen in der virtuellen Linux-Umgebung; die ausdrückliche Veröffentlichungsfreigabe wurde am 23.12.2026 erteilt. Die veröffentlichte Fassung ist bytegleich mit der getesteten HTML-Datei.

## Nachvollziehbarkeit

- `tests/test_html.py` – automatisiertes Prüfprogramm; mit Python, NumPy, Matplotlib, Tkinter, Pillow, Playwright und Chromium, bei Bedarf `CHROMIUM_PATH` auf das vorhandene Chromium-Programm setzen. Ausführung: `python tests/test_html.py`.
- `tests/html-tests.log`, `tests/html-results.json` – tatsächlich ausgeführte Endprüfung.
- `tests/HTML09_Start_1366x768.png`, `tests/HTML09_Einzelkurve_viskos_1366x768.png`, `tests/HTML09_Grenzfall_1366x768.png`, `tests/HTML09_Kriechfall_1366x768.png`, `tests/HTML09_Nullamplitude_1366x768.png`, `tests/HTML09_Verlaeufe_*.png` – Browseransichten.
