# HTML-Testbericht – Simulation 10

Stand: 23.12.2026. **HTML-Version getestet, ausdrücklich freigegeben und veröffentlicht am 23.12.2026.**

## Grundlage

Die am 23.12.2026 persönlich freigegebene Python-Fassung wurde unverändert als numerische Referenz verwendet (SHA-256 `cb206e33f7da6eb11334829c2ae8870a3a201509f1c21fed48237dda3300f6ed`). Die HTML-Datei läuft allein, ohne externe JavaScript-Bibliotheken, Server oder Netzwerkzugriffe.

Die beiden gleichen Federn besitzen jeweils die Richtgröße \(D/2\). Die Anregung des rechten Federendes ist \(s_\mathrm{E}(t)=\hat{s}_\mathrm{E}\cos(\Omega t)\); die Bewegungsgleichung lautet
\[
 m\ddot{s}+k\dot{s}+Ds=(D/2)s_\mathrm{E}.
\]
Damit gilt \(\omega_0=\sqrt{D/m}\). Die stationäre Phasendifferenz für \(k>0\) beträgt \(\Delta\varphi=\operatorname{atan2}(k\Omega/m,\omega_0^2-\Omega^2)\); bei \(\Omega=\omega_0\) exakt \(\pi/2\). Das Maximum der stationären Amplitude liegt bei positiver Dämpfung gegebenenfalls unterhalb der Eigenfrequenz; bei starker Dämpfung bei \(f=0\). Die analytische transiente Lösung aus Ruhe wird einschließlich kritischer Dämpfung und Kriechfall numerisch stabil berechnet.

Ohne Dämpfung wird der mathematische Pol bei exakter Resonanz als ∞ gekennzeichnet. Die zeitabhängige Antwort ist \(s(t)=a\,t\sin(\omega_0t)/(2\omega_0)\), wobei \(a=D\hat{s}_\mathrm{E}/(2m)\). Die linearen Hüllkurven sind im fortschreitenden Zeitdiagramm sichtbar; außerhalb der Resonanz ergibt die stabile Cosinusdifferenz die vollständige Lösung mit freiem Anteil. Für die exakt resonante ungedämpfte Bewegung existiert keine endliche stationäre Lösung. Der im Diagramm dargestellte Achsenausschnitt ist endlich; es wird kein endliches Resonanzmaximum vorgespiegelt.

## Ergänzende Phasenprüfung der Python-Version

Vor der HTML-Umsetzung wurde die aktuelle Python-Anwendung gezielt auf die Frage nach der Phasenverschiebung im Resonanzfall geprüft: **9/9 tatsächliche GUI-/Numerikgruppen bestanden**; keine Änderung am Python-Prototyp erforderlich.

Startparameter \(m=0{,}25\,\mathrm{kg}\), \(D=12\,\mathrm{N/m}\), \(k=0{,}4\,\mathrm{kg/s}\), \(\hat{s}_\mathrm{E}=3\,\mathrm{cm}\): exakte Resonanzvorwahl \(f_\mathrm{E}=f_0=1{,}1026577908435842\,\mathrm{Hz}\), \(T=0{,}9068996821\,\mathrm{s}\). Stationäre Amplitude \(\hat{s}=6{,}495190528\,\mathrm{cm}\).

- Nach \(T/4=0{,}2267249205\,\mathrm{s}\) ist die Erregerauslenkung null, der eingeschwungene Schwinger hat sein positives Maximum bei \(6{,}495\,\mathrm{cm}\).
- Ohne eingeschwungenen Start beträgt die Auslenkung zur gleichen Zeit erst \(1{,}041\,\mathrm{cm}\); der freie Anteil überlagert den stationären Anteil, daher entsteht die typische Einschwingkurve.
- Die tatsächlich auf der GUI gezeichneten stationären Kurven stimmen mit Cosinus und Sinus auf besser als \(1{,}3\cdot10^{-14}\,\mathrm{cm}\) überein. Die ungedämpfte Resonanzbewegung hat den gleichen Sinusträger mit wachsender Hüllkurve; eine stationäre Phase ist nicht definiert.
- Das exakte Frequenzpreset bleibt beim Fokuswechsel erhalten (gerundete Anzeige 1,1027 Hz ist nur Darstellung).

Nachvollziehbar in [Phasen-Prüfprogramm](tests/test_phase.py), [Prüfprotokoll](tests/phase-test.log), den drei Python-Screenshots [eingeschwungen](tests/Simulation10_Phase_Resonanz_Eingeschwungen.png), [Einschwingvorgang](tests/Simulation10_Phase_Resonanz_Einschwingvorgang.png) und [ungedämpft](tests/Simulation10_Phase_Resonanz_Ungedaempft.png). Die gezielten stationären und ungedämpften Referenzfälle wurden anschließend auch für die HTML-Fassung unabhängig geprüft.

## Tatsächlich durchgeführte HTML-Tests

**76/76 Prüfgruppen im realen Offline-Chromium-Browser bestanden.**

- 10.290 Vergleichsfälle mit der freigegebenen Python-Version: Masse und Richtgröße über Parametergrenzen, Dämpfung null/tiny/normal/kritisch/knapp unter bzw. über kritisch/stark, Nullanregung, genaue und sehr nahe Resonanz, niedrige/hohe Frequenz, Beginn, Zwischenzeiten und bis 120 s. Je Fall: Erreger- und Schwingerposition, Eigen- und Maximalfrequenz, Frequenzamplitude und Phase, exakte Resonanzklassifikation sowie Pol- bzw. Phase-Undefiniertheit.
- Maximale absolute Positionsabweichung \(1{,}49\cdot10^{-8}\,\mathrm{m}\) bei extremen theoretischen stationären Amplituden; skaliert auf \(1+|s|\) maximal \(1{,}09\cdot10^{-13}\). Endliche Frequenzamplituden: maximale relative Abweichung \(4{,}34\cdot10^{-16}\); maximale absolute Phasenabweichung 0 rad. Positive Unendlichkeit am Pol und NaN bei undefinierter Phase separat überprüft.
- Unabhängige Referenzen aus analytischer Lösung: stationärer Phasenrückstand \(\pi/2\) und Viertelperiodenbezug, ungedämpfter Resonanzgrenzfall, nichtresonante Cosinusdifferenz. Sechs unabhängige RK4-Integrationen der ursprünglichen Bewegungsgleichung (Zeitschritt 0,001 s, Dauer 4 s; exakte und knapp verstimmte Resonanz, ungedämpft / gedämpft / kritisch / überkritisch); maximale Positionsabweichung zum HTML-Modell \(4{,}17\cdot10^{-11}\,\mathrm{m}\).
- Alle direkten Eingaben und Regler (Dezimalkomma, wissenschaftliche Potenzanzeige, Tastatur, ungültige Eingaben), Vorwahltasten, Fokuswechsel, Klicks in beide Frequenzdiagramme. Dämpfung ausschalten und letzten Wert wiederherstellen, stationären Start sperren, Vergleichskurven separat ausblenden, Resonanzhüllen und Pol, Nullanregung.
- Reale Browserwiedergabe mit Start/Pause, Tempoänderung, rollierendem Zeitfenster und progressiven Kurven bis zur aktuellen Zeit, Anfang/Startwerte und Unverändertheit beim Vergleichsschalter.
- Layout bei 1366×768, 1000×690, 1920×1080 und 390×844; alle PC-Hauptbedienelemente erreichbar, keine horizontale Überbreite. Die Screenshots wurden visuell kontrolliert. Erste kleine Überschneidungen der Ruhelage-/Federbeschriftung bei engem Fenster wurden korrigiert. Ungefähr null liegende Rundungsrestwerte im Live-Readout werden sinnvoll als 0 dargestellt. Danach erneuter Gesamttest.
- Kein JavaScript-Fehler, keine Browser-Konsolenwarnung, keine externe Ressourcenanforderung beim Öffnen der Datei im Offline-Kontext.

## Gestaltung und Abweichungen

HTML verwendet die bestehende helle Panel-/dunkle Kopfzeilen-Gestaltung der übrigen Kapitelversionen. Beschriftungen enthalten echte HTML-/SVG-Indizes, kursiv gesetzte Größen, aufrechte Einheiten und Dezimalkommas. Das Bewegungsmodell, die Standardwerte, die laufenden Kurven und Bedienfunktionen entsprechen der freigegebenen Python-Version. SVG statt Matplotlib erzeugt die Grafiken; browserabhängige Rundung der Achsenticks und leichte Layout-/Schriftunterschiede sind möglich. Null-Rundungsrestwerte unter \(10^{-12}\,\mathrm{cm}\) werden im Live-Readout als 0 formatiert, ohne Modellwerte zu ändern. Kein funktionaler Verlust festgestellt.

**Einschränkungen:** Die automatisierten Tests liefen in der virtuellen Linux-Umgebung; die ausdrückliche Veröffentlichungsfreigabe wurde am 23.12.2026 erteilt. Die offiziell veröffentlichte HTML-Datei ist bytegleich mit der getesteten Fassung. Das lineare Modell vernachlässigt mechanische Anschläge, Sättigung, Feder- und Motorträgheit sowie reale Verluste bei abgeschalteter Dämpfung.

## Reproduktion

- `python erzwungene_schwingungen.py --test` – Modell-Selbsttest der Python-Referenz.
- `python tests/test_html.py` – Offline-Browser- und Referenztests (Python mit NumPy, Matplotlib, Playwright, Chromium; Browserpfad über `CHROMIUM_PATH`).
- [Testlog HTML](tests/html-tests.log) und [maschinenlesbares Ergebnis](tests/html-results.json).
- Screenshots: [Start](tests/HTML10_Start_1366x768.png), [stationäre Resonanz](tests/HTML10_Resonanz_Eingeschwungen_1366x768.png), [Einschwingvorgang](tests/HTML10_Resonanz_Einschwingvorgang_1366x768.png), [Resonanzkatastrophe 1366×768](tests/HTML10_Resonanzkatastrophe_1366x768.png), [1000×690](tests/HTML10_Resonanzkatastrophe_1000x690.png), [1920×1080](tests/HTML10_Resonanzkatastrophe_1920x1080.png), [390×844](tests/HTML10_Resonanzkatastrophe_390x844.png).
