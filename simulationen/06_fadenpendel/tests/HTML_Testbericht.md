# Simulation 06 – Fadenpendel: HTML-Entwicklungs- und Testbericht
Stand: 23.12.2026. **HTML-Version getestet; ausdrücklich freigegeben und veröffentlicht am 23.12.2026.**

## Umfang und Referenz
Übertragung des persönlich freigegebenen Python-Prototyps (Git-Blob 10e5bd1f2c20b22bcf06461775a6a33541c7d750) in eine eigenständig lokal lauffähige HTML-Datei. Winkelamplitude strikt 0°–15°, Default 10°; ausschließlich exakte Sinus-Bewegungsgleichung, keine Vergleichskurve oder Näherungsauswahl. Periodendauer aus AGM/elliptischem Integral; Nullwinkel als Grenzwert. Richtgröße an der Ruhelage. Bedienelemente, Kräfte, SVG-Diagramme, Stoppuhr, Anfangsbedingungen, Zeitfenster und Modellparameter entsprechen der Python-Version.
Die HTML-Datei nutzt ausschließlich eingebettetes CSS und JavaScript; kein Server, keine Downloads, keine externen Abhängigkeiten. Gestaltung analog zur vorherigen HTML-Version 05.

## Tatsächlich ausgeführte Prüfungen
- Lokal als file:// geöffnet, Browser absichtlich offline. Chromium 158.0.8127.0 / Playwright; keine HTTP(S)-Anfragen beim Betrieb und keine JavaScript-Ausnahmen.
- 45/45 Prüfgruppen erfolgreich. Echte UI-Interaktionen: alle vier Zahlenfelder/Regler, unzulässige Eingaben einschließlich Winkelgrenzen, Kräfte und Fadenspannung, Theorie, Zeitfenster, Stoppen/Fortsetzen, Wiedergabetempo, Stoppuhr, Zählwert, Nullwinkel und Reset. Zeitdiagramm erscheint nur bis zur aktuellen Zeit und scrollt erst nach dem gewählten Zeitfenster.
- Parität mit dem freigegebenen Python-Modell: 63 Kombinationen aus Länge, Masse und Amplitude, je 301 Zeitpunkte, insgesamt 18.963 Zeitpunkte mit 10 Zustandsgrößen. Periodenabweichung 0 s, maximale Einzelabweichungen: Winkel 2,78·10⁻¹⁶ rad, Winkelgeschwindigkeit 2,11·10⁻¹⁵ rad/s, Bogenlänge 5,56·10⁻¹⁶ m, Geschwindigkeit 1,33·10⁻¹⁵ m/s, Beschleunigung 2,72·10⁻¹⁵ m/s², Rückstellkraft 1,67·10⁻¹⁵ N, Radialanteil 8,89·10⁻¹⁶ N, Fadenspannung 1,78·10⁻¹⁵ N, kinetische Energie 5,28·10⁻¹⁶ J und potenzielle Energie 1,34·10⁻¹⁵ J. Abweichungen entsprechen Rundungsfehlern. Integrationsschließfehler unter 4,46·10⁻¹⁵ im dimensionslosen Modell.
- Layout und echte Screenshots bei 1366×768, 1920×1080, 1000×660 und 390×844. Desktop/Kompakt ohne vertikales Scrollen; schmales Mobilfenster mit vertikalem Scrollen. Kein horizontaler Überstand. Echte Indizes und kursiv gesetzte Größen; Einheiten aufrecht, Dezimalkomma und wissenschaftliche Zehnerpotenzen.

## Korrekturen und Wiederholungsprüfung
Erster Durchlauf erkannte einen geringfügigen Überstand am 1920×1080-Fenster. Flexible Höhenverteilung korrigiert, Reglerbeschriftung „Tempo ×“ verkürzt, Tickskalierung und Rundung an Python angepasst. Vollständige Prüfgruppe wiederholt, 45/45 bestanden; alle aktuellen Screenshots kontrolliert.

## Reproduktion
`python -m pip install playwright numpy matplotlib` und `python -m playwright install chromium`; anschließend `python test_html_06.py` (im Testverzeichnis) bzw. Pfade per `--html`, `--python`, `--output` setzen. Bei vorhandenem Browser kann `CHROMIUM_EXECUTABLE` verwendet werden.

## Einschränkungen
Die automatisierten Tests liefen auf dem virtuellen Linux-Desktop; Firefox/Safari wurden nicht separat geprüft. Die Veröffentlichungsfreigabe wurde am 23.12.2026 erteilt. Die offiziell veröffentlichte HTML-Datei entspricht bytegenau der geprüften Fassung.
