# Karte

[← Zurück zur README](https://github.com/Teejay39/HA-Lebensretter/blob/main/README.md)

Die Karte ist nach dem Neustart verfügbar: **Dashboard bearbeiten → Karte hinzufügen → Lebensretter**. Ohne Einsatz ist sie für alle unsichtbar.

Eine Karte reicht für alle: Die Buttons sieht nur die alarmierte Person (der Benutzer, der mit der eingestellten `person` verknüpft ist). Alle anderen lesen nur mit.

Nach einem Update zeigt die Karte auf offenen Seiten **Neue Version verfügbar** mit dem Knopf **Neu laden**. Dafür erscheint sie auch ohne Einsatz, bis du die Seite neu geladen hast. Von selbst lädt sie nie neu.

```yaml
type: custom:lebensretter-card
entity: binary_sensor.lebensretter_alarm   # weglassen: wird selbst gefunden
show_idle: false     # true: auch ohne Einsatz anzeigen
show_buttons: true   # false: auch für dich ohne Buttons
```

Auf breiten Karten stehen Titel und Einsatzdauer nebeneinander.

<p align="center"><a href="images/karte-breit.png"><img src="images/karte-breit.png" alt="Die Karte während eines Einsatzes, breit" width="720"></a></p>
