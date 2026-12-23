# Benutzung

[← Zurück zur README](https://github.com/Teejay39/HA-Lebensretter/blob/main/README.md)

## Buttons und Erinnerung

> [!IMPORTANT]
> Die Buttons wirken **nur in Home Assistant**. Annehmen oder ablehnen musst du den Alarm weiterhin **in der Lebensretter-App**.

Wurden Angehörige über den Alarm informiert, erfahren sie bei *Nicht angenommen* auch, dass du den Einsatz nicht angenommen hast.

Läuft der Einsatz 15 Minuten nach dem Alarm noch, kommt einmal eine Erinnerung mit denselben Buttons (nur wenn **Mein Handy** eingestellt ist). Ohne Reaktion zählt der Einsatz.

## Wann endet ein Einsatz?

- Du kommst nach Hause, nachdem du mindestens 5 Minuten weg warst, oder
- nach der eingestellten Zeit. Bist du dann noch unterwegs, spätestens nach 4 Stunden, oder
- per Taste.

Die Meldung „Einsatz abgeschlossen“ der App wird absichtlich ignoriert: Sie kommt automatisch, auch wenn die Reanimation noch läuft.

## Nachrichten an Angehörige

Angehörige erfahren, dass du wieder zu Hause bist (standardmäßig an), und auf Wunsch schon, dass du alarmiert wurdest.

<p align="center"><a href="images/benachrichtigungen.png"><img src="images/benachrichtigungen.png" alt="Beispiele: alarmiert, wieder zu Hause, Probealarm" width="360"></a></p>

## Probealarm und Logbuch

Probealarme werden gekennzeichnet und weder gezählt noch protokolliert. Das Einsatzlogbuch in einem Home-Assistant-Kalender enthält nur Zeiten, keinen Ort und keine Patientendaten.
