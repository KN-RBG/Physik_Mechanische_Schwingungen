# 04 – Bewegungsgleichungen harmonischer Schwingungen

## Verfügbare Versionen (Stand: 22.12.2026)

- [HTML-Simulation starten](https://kn-rbg.github.io/Physik_Mechanische_Schwingungen/simulationen/04_bewegungsgleichungen/simulation.html) – eigenständig lauffähig, auch lokal ohne Internet.
- [Python-Prototyp herunterladen](https://kn-rbg.github.io/Physik_Mechanische_Schwingungen/simulationen/04_bewegungsgleichungen/bewegungsgleichungen.py) – Modell- und Agg-Interaktionstests erfolgreich; separater Python-Praxistest offen.
- [Zentrales Simulationsportal](https://kn-rbg.github.io/Physik_Simulationen/) – HTML, Python und QR-Code.

### Python starten

`pip install numpy matplotlib`  
`python bewegungsgleichungen.py`

- Ideale horizontale harmonische Schwingung, Auslenkung von der Ruhelage sowie optional Geschwindigkeits- und Beschleunigungsvektoren (getrennt skaliert).
- Synchrone Zeitdiagramme für s(t), v(t) und a(t), jeweils mit physikalischen Einheiten; die Kurven werden nur bis zum aktuellen Zeitpunkt aufgebaut (beim Zurückspulen entsprechend verkürzt).
- Schieberegler und direkte Eingaben für Amplitude, Frequenz, Anfangsphase und Zeit; Zeitmarke auch per Klick ins Diagramm.
- Direktwahl der Startform (sin, −sin, cos, −cos) über Anfangsphasen 0, π, π/2 und −π/2; beliebige Anfangsphase weiterhin einstellbar.
- Tangenten und Steigungsdreiecke zu s(t) und v(t), aktueller Wert der jeweiligen Ableitung.
- Optionaler Phasenvergleich durch markierte Maxima.
- Zwei Perioden; Frequenzänderung erhält die durchlaufene Phase. Animation mit Start/Pause, Anfang, Reset und einstellbarem Wiedergabetempo.
- Render- und Logiktest mit Agg erfolgreich.

## Qualitätsprüfung und Freigabe

22.12.2026: 77 Browser-Prüfgruppen bestanden (darunter 316 numerische Python/JavaScript-Vergleichsfälle und 216 Ableitungsvergleiche); lokale Ausführung ohne Netzwerk und grafische Prüfung bei fünf Bildschirmgrößen. Vier Startformen, Phasenerhalt bei Frequenzänderung, Tangenten, synchroner Kurvenaufbau und vollständiger Reset geprüft.

Die HTML-Version wurde vom Nutzer persönlich erprobt und fachlich, technisch sowie gestalterisch freigegeben. Die veröffentlichte Datei entspricht der zuvor freigegebenen lokalen Testversion.
