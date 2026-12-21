# Dokumentation Alexander Schernthaner

## Erste und frühere Dokumentationen

- Game Modus Implementierung
- Aufteilung des Codes auf unterschieldiche Datein
- Classen für Game und Units
- Erstellung des HQ + grafischer Oberfläche
- Erstellung des Soldier Buttons
- Erstellung von Unterklassen mehrere Units
- Erstellung eines Rasters, welches für die Aufstellung der Units notwendig ist

## Gegnerwellen und Kampfsystem mit KI-Unterstützung

Im Hauptmenü startet **Spiel starten** oder **Enter** die Runde. **Beenden** oder **Esc** schließt das Spiel. Das mit ImageGen erstellte Titelmotiv zeigt eine Roboterwelle in einer Industrieruine. Auf kleinen Fenstern erscheint das Bild abgedunkelt hinter dem Menü. Die Roboter im Titelbild sind unabhängig von den Einheitensprites im Spiel.

Nach dem Start bleiben acht Sekunden, um die ersten Verteidiger aufzustellen. Dazu eine Einheit in der unteren Leiste auswählen und auf ein freies Feld im Raster klicken. Mobile Einheiten und Artillerie rücken vom HQ aus vor. Scharfschützen werden direkt am gewählten Feld stationiert. Die Artillerie baut sich nach der Ankunft auf.

Das mit KI-Unterstützung erweiterte Aufstellungsraster deckt fast das gesamte Schlachtfeld ab und erscheint bei der Auswahl einer Einheit. Die Felder unter dem HQ, unter Einheiten und an reservierten Aufstellungszielen bleiben ausgeblendet. Beim eigenen Scharfschützen zuerst den Standort und danach die Richtung seines 15°-Kegels wählen. Bei der Artillerie legt der erste Klick den Standort fest und der zweite Klick den Mittelpunkt des Zielkreises. Der Zielkreis kann überall auf dem Schlachtfeld liegen und hat einen Radius von vier Rasterfeldern. Mit **Esc** oder Rechtsklick lässt sich die Auswahl abbrechen.

Gegner erscheinen in Wellen am rechten Bildschirmrand. Sie rücken zum HQ vor und beschießen es vorrangig, sobald es in Reichweite ist. Auf dem Anmarsch können sie Verteidiger bekämpfen. Die erste Welle besteht aus drei Gegnern. Spätere Wellen beginnen nach einer Aufbaupause von acht Sekunden und schicken zwischen zwei und zwölf Gegner.

Für die mit KI-Unterstützung abgestimmte Wellenstärke zählt der Kaufwert der eigenen Einheiten, gewichtet nach ihren verbleibenden Lebenspunkten. Ein beschädigtes HQ senkt die Gegnerzahl zusätzlich unterhalb von 70 % und 40 % seiner maximalen Lebenspunkte. Die Gegnerzahl wird erst am Ende der Aufbaupause festgelegt und bleibt dann für diese Welle konstant. Käufe während der Pause zählen deshalb bereits für die nächste Welle.

| Gegner | Lebenspunkte | Tempo (Rasterfelder/s) | Schaden pro Schuss | Reichweite (Rasterfelder) | Schussintervall |
|---|---:|---:|---:|---:|---:|
| Soldat | 44 | 3,35 | 9 | 5,0 | 1,05 s |
| MG-Schütze | 72 | 2,55 | 7 | 4,5 | 0,60 s |
| Scharfschütze | 52 | 2,35 | 22 | 11,5 im 45°-Kegel | 2,10 s |
| Panzer | 185 | 1,75 | 32 | 7,75 | 1,95 s |

Normale Schüsse ziehen sofort Lebenspunkte ab. Kleine messingfarbene Kugeln zeigen die Flugrichtung. Rote Lebensbalken kennzeichnen Gegner. Einheiten verschwinden bei null Lebenspunkten und geben ihre Rasterfelder frei. Das HQ startet mit 300 Lebenspunkten. Bei seiner Zerstörung endet die Runde. Mit **R** lässt sich eine neue Runde starten.

Die mit KI-Unterstützung ergänzten Abschnitte sind in `game/game.py` und `game/units.py` mit `KI-unterstützt` markiert. Dazu gehören die Gegnerprofile, der Wellenablauf, die Zielwahl, die Schuss- und Schadenslogik sowie die Kampfanzeige. Die Gegner verwenden die vorhandenen Einheitensprites.

## Explosivschüsse, Münzen und Spielbalance mit KI-Unterstützung

Panzer beider Seiten und die eigene Artillerie feuern sichtbare Geschosse. Beim Einschlag erhält das Hauptziel den vollen Schaden. Gegnerische Einheiten im Umkreis erhalten den halben Schaden, abgerundet. Der Radius beträgt 1,5 Rasterfelder beim Panzer und 2,5 bei der Artillerie. Eigene Einheiten im Explosionsradius bleiben unversehrt. Das HQ erleidet Schaden durch direkte Treffer.

Jede Runde beginnt mit 140 Münzen. Der Kontostand steht oben im Spiel. Die Preise stehen auf den Einheitenbuttons. Münzen werden erst bei bestätigter Platzierung abgebucht. Einheiten außerhalb des Budgets sind ausgegraut. Ausgeschaltete Gegner bringen einmalig 14 Münzen pro Soldat, 20 pro MG-Schütze, 22 pro Scharfschütze und 36 pro Panzer. Das gilt auch für mehrere Abschüsse durch eine Explosion. Jede abgeschlossene Welle bringt zusätzlich 25 Münzen.

| Eigene Einheit | Preis (Münzen) | Lebenspunkte | Direktschaden | Reichweite (Felder) | Schussintervall | Marsch (Felder/s) | Patrouille (Felder/s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Soldat | 30 | 100 | 17 | 6,75 | 1,0 s | 2,60 | 0,95 |
| MG-Schütze | 65 | 125 | 16 | 5,5 | 0,55 s | 2,00 | 0,75 |
| Scharfschütze | 75 | 80 | 58 | kartenweit im 15°-Kegel | 2,10 s | stationär | stationär |
| Artillerie | 105 | 105 | 62 | Zielkreis mit 4 Feldern Radius | 2,50 s | 1,30 (Transport) | stationär |
| Panzer | 110 | 250 | 58 | 8,0 | 1,85 s | 2,25 | 0,90 |

Reichweite, Lebenspunkte, Schaden und Feuerrate wurden mit KI-Unterstützung abgestimmt. Die Artillerie erfasst Gegner im festen Zielkreis und verursacht am Einschlagpunkt Flächenschaden. Der MG-Schütze sichert mit schnellen Feuerstößen den Nahbereich und der Panzer hält mit 250 Lebenspunkten am meisten aus. Der gegnerische Scharfschütze richtet seinen kürzeren Feuerkegel beim Vorrücken zum HQ aus.

Ab Welle 4 kommen je weiterer Welle 17 % der Basis-Lebenspunkte und 12 % des Basis-Schadens hinzu. Zudem sinkt der Abstand zwischen Gegnern innerhalb einer Welle von 2,0 bis auf 1,15 Sekunden. Die Gegnertabelle gibt die Basiswerte an.

### Bewegung unter Beschuss

Soldaten, MG-Schützen und Panzer laufen zuerst zum gewählten Wachpunkt. Danach wählen sie zufällige Ziele im Umkreis von zwei Rasterfeldern, beim Panzer im Umkreis von drei. Sie laufen direkt von einem freien Punkt zum nächsten, auch diagonal. Die ganze Strecke muss frei sein. Zum Verlegen des Patrouillenbereichs die Einheit und anschließend ein freies Ziel im Raster anklicken. Der neue Marschbefehl kostet keine Münzen.

Die Patrouille läuft deutlich langsamer als ein Marschbefehl. Am Wachpunkt und zwischen Patrouillenetappen pausiert die Einheit 0,6 Sekunden. Die Kampfregeln für Bewegung und Feuer gelten in beiden Fällen. Das Verhältnis von Patrouillen-, Marsch- und Gegnertempo wurde mit KI-Unterstützung abgestimmt.

- **Soldat:** Schießt beim Vorrücken und bewegt sich mit einem Gegner in Reichweite mit halbem Tempo.
- **MG-Schütze:** Hält für den Feuerstoß an und setzt zwischen den Feuerstößen seinen Marsch fort.
- **Panzer:** Dreht den Rumpf in Fahrtrichtung und feuert auch während der Fahrt. Mit einem Gegner in Reichweite fährt er mit 85 % seines normalen Tempos weiter.
- **Scharfschütze:** Bleibt dauerhaft an seinem gewählten Standort und feuert von dort.
- **Artillerie:** Fährt einmalig vom HQ zum gewählten Standort. Sie kann ab dem Ende der Aufbauanimation feuern und bleibt anschließend stationär.

Bei Richtungswechseln bremsen mobile Einheiten abhängig vom Winkel kurz ab und erreichen danach wieder ihr normales Tempo. Der Panzer dreht seinen Rumpf schrittweise in die neue Richtung. Die Laufanimation passt ihr Tempo in der Kurve an. Diese Animationen wurden mit KI-Unterstützung ergänzt.

Gegnerische Soldaten und Panzer können beim Anmarsch feuern. MG-Schützen und Scharfschützen bleiben zum Schießen stehen und setzen den Anmarsch in den Feuerpausen fort. Sobald das HQ in Reichweite ist, schießen Gegner vorrangig darauf. Die Fenstergröße beeinflusst nur die Darstellung der Kampfdistanzen. Patrouillen, Bewegungsregeln und Zielpriorität wurden mit KI-Unterstützung ergänzt.

Die Kampfwerte und Bewegungsregeln wurden mit KI-Unterstützung anhand automatisierter Partien in drei Fenstergrößen abgestimmt.
