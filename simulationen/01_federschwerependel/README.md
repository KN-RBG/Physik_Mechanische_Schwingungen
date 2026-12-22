# 01 – Federschwerependel: Grundlagen

Python freigegeben, HTML verfügbar; HTML-Praxistest offen.

[HTML-Version starten](https://kn-rbg.github.io/Physik_Mechanische_Schwingungen/simulationen/01_federschwerependel/simulation.html).

[Python-Datei herunterladen](federschwerependel.py). Start: `python federschwerependel.py`; benötigt Python 3, NumPy, Matplotlib, Pillow und Tkinter. Selbsttest: `python federschwerependel.py --test`.

## Untersuchungen

- Vergleich unbelasteter Feder, Ruhelage und momentaner Auslenkung. Nullniveau in der Ruhelage; positive Auslenkung nach oben.
- Einzelkräfte (Gewichtskraft und Federkraft) und resultierende Kraft separat sichtbar. Gemeinsamer Kraftmaßstab; seitlich versetzte Pfeile.
- Masse, Federhärte, Amplitude und Anzahl der Perioden mit Reglern oder Eingabefeldern. Start, Pause, Rücksetzen, Wiedergabetempo und freie Zeitwahl (auch durch Klick/Ziehen im Zeitdiagramm).
- Zeit-Auslenkungs-Diagramm und Kraft-Auslenkungs-Diagramm bauen sich während der Bewegung auf. Kraftgesetz und vollständige theoretische Gerade optional einblendbar.
- Ruhende Federdehnung mg/D; F_G = −mg, F_F = D(mg/D − s), F_res = −Ds; T = 2π√(m/D). Die Feder ist ideal, masselos und reibungsfrei. Amplitude soweit begrenzt, dass die Feder bei der höchsten Position nicht gestaucht wird.
- Die vertiefte Betrachtung der Zusammenhänge zwischen s(t), v(t) und a(t) erfolgt später in Simulation 04. Die separate systematische Untersuchung der Periodendauer folgt in Simulation 05.

## Arbeitsblattidee

Unbelastete Feder und Ruhelage vergleichen. Pendel oberhalb, unterhalb und in der Ruhelage betrachten und die Kräftebilanz erklären. Aus der Kraft-Auslenkungs-Geraden die Richtgröße bestimmen. Masse und Federhärte verändern und die Gleichgewichtslage vergleichen.
