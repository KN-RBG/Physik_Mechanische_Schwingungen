# HTML-Testbericht – Simulation 07: Horizontaler Federschwinger

**Stand:** 23.12.2026 · Python persönlich freigegeben; HTML-Fassung entwickelt und getestet. Ausdrücklich freigegeben und veröffentlicht am 23.12.2026.

## Referenz und physikalisches Modell

Die korrigierte, freigegebene Python-Datei `horizontaler_federschwinger.py` aus dem Main-Branch wurde vor der Umsetzung als verbindliche Referenz herangezogen. Der Git-Blob-Hash stimmt exakt mit der lokal getesteten Quelle überein: `a7421ac6a008c52c5f01ae14323a5fe2cb2b8f3d` (SHA-256 `7342b5380adef36239c03972a9100d0fd3e123abe6bffba7d645054d1b6cc72c`). Python blieb unverändert.

- Wagen zwischen zwei stets gespannten idealen Zugfedern mit gleicher unbelasteter Länge je 0,26 m, Abstand der Befestigungen 1,00 m, Wagenbreite 0,12 m. Positive Auslenkung nach rechts, relativ zur (bei ungleichen Richtgrößen verschobenen) Gleichgewichtslage.
- Gleichgewichtsdehnungen $e_1=0{,}36\,\mathrm{m}\,D_2/(D_1+D_2)$ und $e_2=0{,}36\,\mathrm{m}\,D_1/(D_1+D_2)$; $D_1e_1=D_2e_2$.
- $F_{1,x}=-D_1(e_1+s)$, $F_{2,x}=D_2(e_2-s)$; $F_{\mathrm{res}}=-D^*s$, $D^*=D_1+D_2$. $\omega=\sqrt{D^*/m}$, $T=2\pi\sqrt{m/D^*}$; exakte harmonische Modellgleichungen für beide Startfunktionen.
- Dynamische Amplitudenbegrenzung auf die kleinste Dehnungsreserve, im 0,1-cm-Raster und höchstens 15 cm; Zugfedern werden nicht gestaucht. Nullamplitude ist zulässig.

## Umsetzung und tatsächliche Tests

**41/41 vollständige Browser-Prüfgruppen, 6/6 ergänzende Prüfgruppen bestanden.** Ausgeführt in Chromium mit Playwright in virtueller Linux-Umgebung; echte HTML-Datei per `file://`, Netzwerk deaktiviert, keine externen Ressourcenabrufe. Die Ergebnisdateien dokumentieren alle Prüfschritte.

- **Physik:** 340 deterministische Rand- und Zufallsfälle gegen die tatsächlich ausgeführte Python-Referenz, je 14 Größen (Auslenkung, Geschwindigkeit, Beschleunigung, drei Kraftkomponenten, Wagenposition, beide Federlängen, Gleichgewichtskraft, Gesamtrichtgröße, Periodendauer, Frequenz und Kreisfrequenz). Maximale absolute Zahlenabweichung 0 im durchgeführten Vergleich. Zugfederspannung, Geometrie, Newtons zweites Gesetz, Kräftebilanz, Energieerhaltung und Abhängigkeiten der Periodendauer ausdrücklich geprüft.
- **Diagramme:** exakte durchlaufene Extrema bei cos und sin einschließlich Nullamplitude; nur bis zur aktuellen Zeit fortschreitende Zeitkurve und Kraftkurven im tatsächlich durchlaufenen Auslenkungsintervall; optional gestrichelte Kraftgesetz-Hilfslinien; sichtbarkeitsabhängige Legenden; markierte aktuelle Werte.
- **Bedienung:** reale Browserinteraktionen für synchronisierte Regler und direkte Zahleneingaben mit Dezimalkomma, ungültige Werte, dynamische Amplitudenbegrenzung, Tastatur-Schrittweite, Startfunktionen, beide Zeitmarken einschließlich Zeitdifferenz, Löschen, direkten Zeitsprung im Diagramm, unabhängig schaltbare Einzel-/Rückstellkraft und Theorie, Periodenzahl, Start am Ende, Anfang und vollständige Startwerte.
- **Wiedergabe:** Uhrlogik mit vier Tempi (0,1×, 0,25×, 1×, 2×) und Endbegrenzung; tatsächliche Browserwiedergabe und Pause bei drei Tempi (0,25×, 1×, 2×), mit tatsächlichen Klick-Zeitstempeln verglichen.
- **Darstellung:** echte Browser-Screenshots bei 1920 × 1080, 1366 × 768, 1000 × 690 und 390 × 844; Startzustand, asymmetrischer Versuch und sämtliche Darstellungsoptionen. Visuell überprüft: konsistente Schrift, Größen kursiv, Einheiten/deskriptive Indizes aufrecht, lesbare Diagramme, keine überlagerten Bedienelemente. PC-Oberfläche einschließlich Optionen, Legenden und Fußzeile ohne Scrollen. Mobil vertikale Anordnung.
- **Technik:** keine unbehandelten JavaScript/Konsolenfehler. Keine externen Abhängigkeiten. Standalone HTML mit eingebettetem CSS, JavaScript und SVG.

### Erkannte und korrigierte Probleme

Im ersten vollständigen Browserlauf konnten intrinsische SVG-Abmessungen nach einem Fenstergrößenwechsel die Diagrammpanels über ihre vorgesehene Höhe ausdehnen; bei 1000 × 690 wurden auch Statuszeile und Theorie überlagert. Explizite Grid-Zeilengrößen und kompakte PC-Steuerung sowie eine separate mobile Anordnung behoben dies. Danach war der vollständige Regressionslauf mit 41/41 Prüfgruppen erfolgreich. Anschließend wurden Legenden und die Hochstellung des Sterns am $D^*$ geprüft und die Screenshots nach der letzten Typografiekorrektur neu aufgenommen (6/6 zusätzliche Prüfgruppen). Layout-Containment von Diagrammen, Legenden und Fußzeile in allen vier Auflösungen geprüft.

## Abweichungen zur Python-Version

- HTML nutzt SVG statt Matplotlib und Browsersteuerelemente statt Tkinter. Teilstrichabstände, native Inputs, responsive Anordnung und Navy-Kopfzeile entsprechen der bestehenden Webgestaltung. Die Physik sowie Startwerte, Parameterbereiche, Zeitsteuerung und Rücksetzlogik sind unverändert.
- Die Legenden stehen unterhalb der Diagramme, damit die Messkurven auch in kompakten Fenstern frei bleiben. Die Kraftpfeile werden wie im Python-Prototyp nach unten versetzt, besitzen einen gemeinsamen Maßstab und die Vorzeichen der Momentanwerte. Subpixel-kleine Pfeile werden als Punkt dargestellt; der angezeigte Zahlenwert bleibt erhalten.
- Keine festgestellten funktionalen Abweichungen. Die Python-Fassung enthält keine Exportfunktion; eine solche wurde auch im HTML nicht neu hinzugefügt.

## Persönliche Freigabe und Veröffentlichung

Die ausdrückliche Veröffentlichungsfreigabe wurde am 23.12.2026 erteilt. Die veröffentlichte HTML-Datei ist bytegleich mit der getesteten Fassung. Die Portal-Kachel, Downloads und der QR-Code sind Bestandteil der Veröffentlichung.

## Nachvollziehbarkeit und Wiederholung

- `tests/test_html.py`, `tests/html-tests.log`, `tests/html-results.json`
- `tests/test_html_typography.py`, `tests/html-typography-tests.log`, `tests/html-typography-results.json`
- Screenshots `tests/HTML07_*.png`

Für eine Wiederholung Python mit NumPy, Matplotlib, Pillow, Playwright und Chromium installieren, Umgebungsvariable `CHROMIUM_PATH` auf das installierte Chromium-Programm setzen; aus dem Simulationsverzeichnis `python tests/test_html.py` und `python tests/test_html_typography.py` ausführen. Die Tests öffnen die HTML-Datei offline und laden die lokale Python-Referenz.
