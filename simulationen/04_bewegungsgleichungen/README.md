# 04 – Bewegungsgleichungen harmonischer Schwingungen

## Python-Prototyp (Praxistest offen)
[Python-Datei](bewegungsgleichungen.py)

`pip install numpy matplotlib`  
`python bewegungsgleichungen.py`

- Ideale horizontale harmonische Schwingung, Auslenkung von der Ruhelage sowie optional Geschwindigkeits- und Beschleunigungsvektoren (getrennt skaliert).
- Synchrone Zeitdiagramme für s(t), v(t) und a(t), jeweils mit physikalischen Einheiten; die Kurven werden nur bis zum aktuellen Zeitpunkt aufgebaut (beim Zurückspulen entsprechend verkürzt).
- Schieberegler und direkte Eingaben für Amplitude, Frequenz, Anfangsphase und Zeit; Zeitmarke auch per Klick ins Diagramm.
- Direktwahl der Startform (sin, −sin, cos, −cos) über Anfangsphasen 0, π, π/2 und −π/2; beliebige Anfangsphase weiterhin einstellbar.
- Tangenten und Steigungsdreiecke zu s(t) und v(t), aktueller Wert der jeweiligen Ableitung.
- Optionaler Phasenvergleich durch markierte Maxima.
- Zwei Perioden; Frequenzänderung erhält die durchlaufene Phase. Animation mit Start/Pause, Anfang, Reset und einstellbarem Wiedergabetempo.
- Render- und Logiktest mit Agg erfolgreich; interaktiver Praxistest offen.

HTML-Version und Portalaktualisierung folgen nach Freigabe.
