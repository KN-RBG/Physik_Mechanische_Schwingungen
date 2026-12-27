# Projektplan: Mechanische Schwingungen

## Aktueller Bestands- und Prüfstand – 27.12.2026

12 Angebote im öffentlichen Portal, davon 11 mit HTML. Technische Veröffentlichung, persönliche Freigabe und Unterrichtspraxistest sind getrennte Informationen. Die Beta-Hinweise gelten weiterhin; native Windows- und Unterrichtspraxistests wurden am 27.12. nicht durchgeführt. Offene Praxistests sind kein Nachweis eines Funktionsfehlers. Die Verbesserungspakete (18 HTML-DPR-Fassungen, Induktionsübersicht, Dokumentation) wurden am 27.12.2026 um 11:09 Uhr persönlich zur Veröffentlichung freigegeben. Die folgenden neuen Versionsstände werden mit diesem Release bereitgestellt; deren Live-Abnahme ist separat nach dem Deployment erforderlich.

Einzelne Versionen, HTML- und Python-Ziele, persönliche Freigaben, bekannte Probleme und tatsächliche Tests: [ENTWICKLUNGSSTAND.md](ENTWICKLUNGSSTAND.md).

---

**Frühere Entwicklungsdokumentation (historischer Stand; aktuelle Abweichungen siehe oben):**

Abgestimmt auf Unterrichtsskript Kapitel 4, Kursstufe JG1/JG2.

| Nr. | Simulation | Inhalt | Status |
|---|---|---|---|
| 01 | Federschwerependel – Grundlagen | Unbelastete Feder, Ruhelage, Auslenkung, Einzelkräfte, Rückstellkraft und lineares Kraftgesetz. Zeitdiagramm und Kraft-Auslenkungs-Diagramm. | Python freigegeben, HTML verfügbar; HTML-Praxistest offen |
| 02 | Sinus- und Cosinusfunktionen | Bogenmaß, Parameter, Amplitude, Phase, Frequenz und Periodendauer. Vorhandene Simulation überarbeiten. | Python freigegeben, HTML verfügbar; HTML-Praxistest offen |
| 03 | Zeigerdiagramm | Kreisbewegung, Projektion auf die Schwingungsachse, Phasenwinkel. Vorhandene Simulation erweitern. | Python freigegeben, HTML verfügbar; HTML-Praxistest offen |
| 04 | Bewegungsgleichungen harmonischer Schwingungen | Zusammenhang s(t), v(t), a(t); Tangenten und Phasenverschiebungen. | Python-Prototyp verfügbar; HTML verfügbar und vom Nutzer am 22.12.2026 fachlich, technisch und gestalterisch freigegeben |
| 05 | Periodendauer und Richtgröße | Einfluss von Masse, Richtgröße und Amplitude; geeignete Linearisierungen; virtuelle Messwertaufnahme und grafische Auswertung. | Python und HTML persönlich freigegeben; veröffentlicht am 23.12.2026 |
| 06 | Fadenpendel | Kräftezerlegung, Rückstellkraft, exakte Bewegung bei Winkelamplituden 0°–15°, Periodendauer und virtuelle Stoppuhr. | Python und HTML freigegeben; veröffentlicht am 23.12.2026 |
| 07 | Horizontaler Federschwinger | Wagen zwischen zwei Federn, Gleichgewicht, resultierende Richtgröße D1 + D2. | Python und HTML freigegeben; veröffentlicht am 23.12.2026 |
| 08 | Energie bei harmonischen Schwingungen | Potenzielle und kinetische Energie, Energieerhaltung, Energie-Zeit- und Energie-Ort-Diagramme. | Python und HTML freigegeben; veröffentlicht am 23.12.2026 |
| 09 | Gedämpfte Schwingungen | Konstante und geschwindigkeitsproportionale Reibung, Vergleich der Amplitudenabnahme. | Python und HTML freigegeben; veröffentlicht am 23.12.2026 |
| 10 | Erzwungene Schwingungen und Resonanz | Erregerbewegung, Resonanzkurven, Phasenverschiebung und Dämpfung. | Python und HTML freigegeben; veröffentlicht am 23.12.2026 |

Die schwingende Flüssigkeitssäule und das schwingende Reagenzglas entfallen. Fourier-Simulationen bleiben als Vertiefungen separat. Elektromagnetische Schwingungen und mechanische Wellen gehören in eigenständige Kapitel.

## Standards und Ablauf

Python-Prototyp → Praxistest → HTML-Version → Portal (HTML-, Python- und QR-Links) sowie zentrales Handbuch (PDF/LaTeX) ergänzen. Dezimalkomma, kursiv gesetzte Größen und normale Einheiten, mathematische Indizes, Amplitude mechanischer Schwingungen und Wellen stets als $\hat{s}$ (nicht $A$), kleine TeX-Abstände zwischen Faktoren, direkte Eingabefelder und Schieberegler. Auslenkungen nach oben bzw. rechts positiv. Zeitdiagramme in animierten Simulationen stets erst bis zur aktuellen Zeit aufbauen, nicht bereits zu Beginn vollständig anzeigen; beim Zurückspulen die Kurven entsprechend verkürzen. CSV-Export nur bei Bedarf. Virtuelle Experimente bleiben zurückgestellt.
