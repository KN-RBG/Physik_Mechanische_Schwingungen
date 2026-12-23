# HTML-Testbericht – Simulation 05: Periodendauer und Richtgröße

**Stand der Entwicklung und Tests:** 22.12.2026. **Freigabe/Veröffentlichung:** Python am 22.12.2026, HTML am 23.12.2026 ausdrücklich persönlich freigegeben; veröffentlicht am 23.12.2026.

## Referenz und Umsetzung

Die verbindliche Python-Datei `periodendauer_richtgroesse.py` aus dem Main-Branch wurde am 22.12.2026 neu heruntergeladen und byteweise mit der typografisch korrigierten lokalen Vorlage verglichen (SHA-256: `d460dbb505393991f16328c0a1a88bb3b559578a4b8923ecc02a75fa7de4b896`). Die HTML-Datei nutzt ausschließlich eingebettetes HTML, CSS, JavaScript und SVG. Sie lässt sich per Doppelklick offline starten. Oberfläche, Bedienstruktur, Standardwerte und Physik entsprechen der freigegebenen Python-Version, Farbgestaltung dem bestehenden HTML-Kapitel.

- Ideales Federschwerependel: positive Auslenkung nach oben, unbelastete Federlänge 30 cm; Gleichgewichtslage und maßstäbliche Federbewegung.
- Unabhängige virtuelle Stoppuhr zählt ausschließlich physikalische Simulationszeit. Messwerte werden aus Stoppuhr oder unabhängigen Zeitmarken und der vom Benutzer gezählten Schwingungszahl gebildet, nicht durch theoretische Sollwerte ersetzt.
- Experimentiermodus ohne theoretische Funktionsvorgabe; Demonstrationsmodus mit Theorie und optionalen Vergleichspunkten.
- Synchronisierte Slider/Zahleneingaben, Amplitudenbegrenzung gegen Federstauchung, progressive Kurve, sechs Zeitfenster, Zeitmarken per Maus, Regler und direkter Eingabe.
- Messwerte anlegen, bearbeiten, löschen, exportieren; acht Achsenvariablen unabhängig wählbar, fünf frei wählbare Ausgleichsfunktionen; Messwerttabelle bleibt beim Zurücksetzen des Versuchs erhalten.
- CSV mit Semikolon, Dezimalkomma und UTF-8-BOM; Diagramm als PNG, SVG oder PDF.

## Tatsächlich durchgeführte Prüfungen

**65/65 Prüfgruppen im vollständigen Offline-Browser-Regressionslauf bestanden. 7/7 zusätzlich nach der Skalenkorrektur und Transparenzanpassung durchgeführte Prüfgruppen bestanden.** Ausgeführt in Chromium mit Playwright in virtueller Linux-Umgebung; echte HTML-Datei per `file://`, Netzwerk deaktiviert, keine externen Ressourcenabrufe. Die Prüfergebnisse sind in den JSON- und Logdateien nachvollziehbar.

- **Physik:** 240 Rand- und deterministische Zufallsfälle gegen die tatsächlich ausgeführte Python-Referenz (Masse, Richtgröße, Amplitude, Zeit). Maximale absolute Zahlenabweichung 1,11 · 10⁻¹⁶ in den verglichenen Rohwerten. Auslenkung, Geschwindigkeit, Beschleunigung, Federverlängerung, Federlänge, Rückstellkraft und Periodendauer geprüft. Federstauchung ausgeschlossen, Rückstellkraft gleich Masse mal Beschleunigung. Quadratwurzelgesetze und Amplitudenunabhängigkeit geprüft.
- **Messzeit:** virtuelle Uhr bei fünf Tempi einschließlich Pause; tatsächliche Browserwiedergabe bei 0,25×, 1× und 2×, verglichen mit den erfassten Zeitstempeln der real ausgelösten Start-/Stopp-Klicks. Messzeiten wie Python auf Millisekunden gerundet, einschließlich binär exakter Halbwerte.
- **Modell und Datenauswertung:** alle fünf Ausgleichsfunktionen numerisch mit Python verglichen; Linearisierungen T²(m) und T²(1/D); unzulässige Eingaben, Nullamplitude, unzulässige Zeitmarken und degenerierte Fitfälle geprüft.
- **Bedienung:** reale Browserinteraktionen für Eingaben, Regler, Tastatur-Schrittweite, Start/Pause, Startwerte, Uhr, Zeitmarkendrag, Zeitfenster, Messwertübernahme, Bearbeitungsdialog per Doppelklick, Löschung, Tabellenreset, Moduswechsel und automatische Pause im Auswertungstab. Daten bleiben bei Parameteränderungen erhalten.
- **Diagramme:** progressive SVG-Kurve endet exakt beim aktuellen Zeitpunkt; alle 64 Kombinationen der beiden Achsenwahlschalter; Fitkurve getrennt von Messpunkten; theoretische Vergleichspunkte nur optional im Demo-Modus.
- **Exporte:** tatsächliche Downloads aller vier Formate (CSV, PNG, SVG und PDF). CSV-Inhalt, PNG-Bildbreite, SVG-Struktur mit Fitkurve und PDF-Dateisignatur geprüft. PDF zusätzlich mit `pdfinfo` geprüft (eine gültige Seite).
- **Darstellung:** echte Browser-Screenshots bei 1920 × 1080, 1366 × 768, 1000 × 690 und 390 × 844; Experiment und Auswertung, Demo sowie Demo-Auswertung. Keine horizontalen Seitenüberläufe und im PC-Arbeitsbereich alle Hauptbedienelemente ohne Scrollen. Kleinformatige Bildschirme nutzen die vertikale Anordnung. 108 zusätzliche Kombinationen von Bildschirmgröße, Masse, Richtgröße und Amplitude zur Prüfung der lesbaren maßstäblichen Bewegungsskala; keine kollidierenden Tick-Beschriftungen.
- **Technik:** keine unbehandelten JavaScript-Fehler, keine Konsolenfehler oder Warnungen. Standalone-Datei ohne externe Abhängigkeit.

### Erkannte und korrigierte Probleme

1. Im ersten Testlauf überschätzte die feste Wallclock-Toleranz die maximal zulässige Zeit für die vom Test gesteuerten Klickabfolgen unter Last. Die Prüfmethode wurde auf tatsächliche Klick-Zeitstempel korrigiert, wie im Python-GUI-Test; der vollständige Lauf bestand danach. Die Simulationszeit-Formel war unverändert korrekt.
2. Dicht beieinanderliegende Maßstabswerte bei großer statischer Federverlängerung und kleiner Amplitude konnten sich überlagern. Die Teilstrichabstände passen sich jetzt der tatsächlichen Grafikgröße an, ohne die physikalische Skalierung zu ändern. 108 betroffene Randfälle erneut geprüft; die Experiment-Screenshots wurden nach der Korrektur neu aufgenommen.

3. Theoretische Vergleichspunkte werden wie in Python als ungefüllte rote Kreise dargestellt, damit nahe Messpunkte sichtbar bleiben. Betroffene Darstellung erneut im Browser geprüft.

## Abweichungen zur Python-Version

- HTML nutzt SVG statt Matplotlib und Browsersteuerelemente statt Tkinter. Entsprechende Diagramme, Funktionen, Achsen und Beschriftungen sind umgesetzt; Teilstrichabstände, native Controls und der Navy-Header entsprechen der bisherigen Webgestaltung. Die gewählte Sans-Schrift ist durchgängig; Größen kursiv, Einheiten/deskriptive Indizes aufrecht.
- Export erfolgt über Browserdownloads statt des nativen Python-Dateiauswahldialogs. PNG ist hochauflösend (2× Bildschirmauflösung), SVG Vektorformat; PDF enthält ein hochauflösendes Rasterbild, während Matplotlib beim PDF Vektoren speichern kann. Für Vektorgrafiken steht der SVG-Export bereit.
- Die Theorieanzeige, Wertebereiche, Anfangsbedingungen, Zeitlogik, Rücksetzfunktionen, Messwertdaten und Fitmodelle weisen keine festgestellten funktionalen Abweichungen auf.
- Die Beispieldaten auf Prüfbildern dienen ausschließlich der Verifikation. Die HTML-Datei startet im Experimentiermodus ohne vorausgefüllte Tabelle.

## Persönliche Freigabe und Veröffentlichung

Die persönliche HTML-Freigabe wurde am 23.12.2026 erteilt. Die offiziell veröffentlichte HTML-Datei ist bytegleich mit der getesteten Fassung. Die Portal-Kachel, Downloads und der QR-Code stehen nach Veröffentlichung im zentralen Simulationsportal bereit. Die zuvor veröffentlichten Simulationen wurden nicht verändert.

## Nachvollziehbarkeit

- `tests/test_html.py` und `tests/html-tests.log`, `tests/html-results.json`
- `tests/test_html_edge.py` und `tests/html-edge-tests.log`, `tests/html-edge-results.json`
- Screenshots `tests/HTML05_*.png`
- Beispiel-Downloads `tests/html-export.csv`, `tests/html-export.png`, `tests/html-export.svg`, `tests/html-export.pdf`
- Zur Wiederholung: Python mit NumPy, Matplotlib, Pillow, Playwright und Chromium; `CHROMIUM_PATH` auf das installierte Chromium-Programm setzen, anschließend `python tests/test_html.py` und `python tests/test_html_edge.py`. Die Tests öffnen die HTML-Datei offline und laden die lokale Python-Referenz.
