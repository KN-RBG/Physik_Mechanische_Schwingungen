# HTML-Testbericht – Simulation 08: Energie bei harmonischen Schwingungen

**Stand:** 23.12.2026 · Python persönlich freigegeben; HTML entwickelt und getestet, ausdrücklich freigegeben und veröffentlicht am 23.12.2026.

## Referenz und Umsetzung

Die verbindliche Python-Version `energie.py` aus dem Main-Branch wurde am 23.12.2026 mit der korrigierten lokalen Vorlage verglichen (identischer SHA-256: `57a1fb40309e7be010f5580dfd7e24fed96ca59b4b4fcc81ecd27b7c380d9b24`). Die HTML-Datei nutzt ausschließlich eingebettetes HTML, CSS, JavaScript und SVG. Sie lässt sich per Doppelklick offline starten. Modell, Standardwerte, Parameterräume, Diagramme und Bedienelemente entsprechen der freigegebenen Python-Version. Farbgestaltung und Titelbereich orientieren sich an den vorhandenen HTML-Simulationen 01–05.

Das ideale horizontale Federpendel ist reibungsfrei, mit positiver Auslenkung nach rechts aus der Ruhelage. Es gilt $\omega=\sqrt{D/m}$, $s=\hat{s}\cos(\omega t)$, $v=-\omega\hat{s}\sin(\omega t)$, $E_\mathrm{pot}=Ds^2/2$, $E_\mathrm{kin}=mv^2/2$, $E_\mathrm{ges}=D\hat{s}^2/2$. Für die beiden Energieformen gilt $T_\mathrm{E}=T/2$ bzw. $f_\mathrm{E}=2f$ bei nicht verschwindender Amplitude. Die Ortskurven beschränken sich auf den tatsächlich erreichbaren Bereich.

- Animation mit horizontaler Feder, beweglichem Körper, Ruhelage und Auslenkungsvektor; Energiebalken und aktuelle Werte.
- Fortschreitende Energie-Zeit- und Auslenkungs-Zeit-Kurven; vollständige Energie-Orts-Kurven, jeweils aktuelle Punkte und Marker.
- Masse, Richtgröße, Amplitude, Zeitraum in Perioden und Tempo mit synchronisierten Schiebereglern und direkten Texteingaben; ungültige Werte werden abgewiesen.
- Einzelne Energieformen in beiden Energiediagrammen ein-/ausblendbar; Start/Pause, Anfang, Zeitregler und vollständiger Reset. Parameteränderungen außer Tempo stoppen und beginnen bei null; Tempoänderungen erhalten Phase und Betriebszustand.
- Wissenschaftliche Schreibweise ohne e-Notation, Dezimalkomma, kursiv gesetzte Größen, aufrechte Einheiten und beschreibende Indizes.

## Tatsächlich durchgeführte Prüfungen

**53/53 Prüfgruppen bestanden.** Ausgeführt in Chromium mit Playwright in virtueller Linux-Umgebung; echte HTML-Datei per `file://`, Netzwerk deaktiviert. Ergebnisse: `tests/html-tests.log` und `tests/html-results.json`.

- **Physikmodell:** 423 deterministische Rand- und Zufallsfälle gegen die tatsächlich ausgeführte Python-Referenz, je neun Werte (Periodendauer, Gesamtenergie, Auslenkung, Geschwindigkeit, drei Zeitenergien, zwei Ortsenergien). Maximale absolute Zahlenabweichung 2,22 · 10⁻¹⁶ in den verglichenen Rohwerten. Energieerhaltung, Nichtnegativität, Viertel-/Halbperioden, doppelte Energiefrequenz, Nullamplitude und unzulässiger Ortsbereich geprüft.
- **Bedienung:** reale Browserinteraktionen für alle fünf Eingabefelder und Regler, Schrittweiten, ungültige Eingaben, Zeitregler, Start/Pause, automatischen Stopp und Neustart nach Ende, Parameter- und Tempoänderungen (laufend und pausiert), Anfang, drei Sichtbarkeitsschalter und vollständigen Reset.
- **Zeitmessung:** reale Browserwiedergabe gegen die beobachteten Klick-Zeitstempel. Unter hoher Auslastung benötigte die Klickabfolge des ersten Testlaufs länger als die ursprünglich angesetzte feste Testtoleranz; nach Korrektur der Testmethode bestanden sowohl Zeitprüfung als auch alle Bedienprüfungen. Finaler Test: Simulationszeit 1,0888 s, gemessener Abstand 1,0563 s (Differenz 0,0325 s innerhalb der Prüftoleranz).
- **Diagramme:** keine Zukunftsspuren am Start, fortschreitender Kurvenaufbau, unabhängige Sichtbarkeit der drei Energieformen, vollständige Ortskurven, korrekte Energieverteilung am Viertelperiodenpunkt, leerer Energiebalken bei Nullamplitude.
- **Grafik:** tatsächliche Browser-Screenshots bei 1920 × 1080, 1366 × 768, 1000 × 690 und 390 × 844; Start, fortgeschrittener Zeitverlauf und Nullamplitude. Alle Screenshots visuell geprüft. Keine horizontale Seitenüberbreite; sämtliche Hauptbedienelemente bei allen drei PC-Auflösungen sichtbar, bei Smartphone-Breite vertikale Anordnung. Weitere 48 Kombinationen aus Randparametern und Auflösungen auf abgeschnittene SVG-Beschriftungen geprüft.
- **Technik:** keine externen Ressourcenabrufe und keine unbehandelten JavaScript-Fehler, Konsolenwarnungen oder -fehler.

## Mögliche Abweichungen zur Python-Version

- HTML nutzt SVG statt Matplotlib und native Browserregler statt Tkinter. Teilstrichabstände, Diagrammabmessungen und navyfarbener Titelbereich folgen der Webgestaltung; bei schmalen Bildschirmen wird vertikal umgebrochen.
- Die Darstellung des Energiebalkens bei Nullamplitude hat einen neutralen Hintergrund, mathematisch sind beide Anteile null.
- Bei wechselnder Browser-/CPU-Auslastung kann die Bildwiederholrate variieren; Simulationszeit und Modell bleiben davon unabhängig.
- Keine festgestellten funktionalen Abweichungen im Modell, in den Anfangswerten, im Bedienkonzept oder Rücksetzverhalten. Die Darstellung sehr kleiner Werte erfolgt wie Python mit Zehnerpotenzen.

Die HTML-Datei benötigt im Betrieb weder Bibliotheken noch Internet. Die automatisierten Tests liefen in der virtuellen Linux-Umgebung; die ausdrückliche Veröffentlichungsfreigabe wurde am 23.12.2026 erteilt. Die veröffentlichte Fassung ist bytegleich mit der getesteten HTML-Datei.

## Nachvollziehbarkeit

- `tests/test_html.py` – automatisiertes Prüfprogramm; mit Python, NumPy, Matplotlib, Tkinter, Pillow, Playwright und Chromium, bei Bedarf `CHROMIUM_PATH` auf das vorhandene Chromium-Programm setzen. Ausführung: `python tests/test_html.py`.
- `tests/html-tests.log`, `tests/html-results.json` – tatsächlich ausgeführte Endprüfung.
- `tests/HTML08_Start_1366x768.png`, `tests/HTML08_Nullamplitude_1366x768.png`, `tests/HTML08_Verlaeufe_*.png` – Browseransichten.
