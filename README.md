# Lebensretter

![Lebensretter](custom_components/lebensretter/brand/logo.png)

Eine Integration für Home Assistant, die aus den Benachrichtigungen der Ersthelfer-App **Region der Lebensretter**
Entitäten und Ereignisse macht. Wirst du zu einer Reanimation alarmiert, kann dein Zuhause reagieren:
Musik pausieren, das Licht auf dem Weg nach draußen einschalten, deine Familie informieren und ein Logbuch führen.

<p align="center">
  <img src="docs/images/benachrichtigungen.png" alt="Benachrichtigungen an Angehörige: alarmiert, wieder zu Hause, Probealarm" width="360">
  <img src="docs/images/geraet.png" alt="Die Entitäten der Integration während eines Einsatzes" width="360">
  <img src="docs/images/karte.gif" alt="Die rot pulsierende Lebensretter-Karte während eines Einsatzes" width="360">
</p>

<sub>Die Bilder sind Beispieldarstellungen mit Beispieldaten.</sub>

> [!IMPORTANT]
> Dies ist ein **inoffizielles** Projekt. Es stammt nicht vom Region der Lebensretter e.V., wird von ihm nicht unterstützt und spricht nicht mit dessen Servern.
> Es **ersetzt niemals den Alarm der App**, sondern steuert nur dein Zuhause. Lass die App so eingerichtet, wie der Verein es beschreibt.

## Funktionen

- Binärsensor **Alarm** und Sensor **Status** (Ruhe, alarmiert, vor Ort)
- **Einsatz-Ereignis** als Auslöser für Automationen: Alarm, Probealarm, Einsatzstelle erreicht, beendet
- Nur der echte Alarm zählt: News und andere Meldungen der App werden ignoriert
- **Erkennt deine Heimkehr:** Wähle deine `person`, und der Einsatz endet, wenn du zurück bist
- **Benachrichtigung mit Buttons** auf deinem Handy: *Nicht angenommen*, *Einsatz beenden*, *App öffnen*
- **Erinnerung nach 15 Minuten**, falls der Einsatz dann noch läuft
- **Dashboard-Karte**, die rot pulsiert, solange ein Einsatz läuft
- **Nachrichten an Angehörige:** „wieder zu Hause“ (standardmäßig an) und auf Wunsch „wurde alarmiert“
- **Einsatzlogbuch** in einem beliebigen Home-Assistant-Kalender: nur Zeiten, kein Ort, keine Patientendaten
- **Probealarme** werden als solche gekennzeichnet und weder gezählt noch protokolliert
- **Anzahl** und **Zeitpunkt des letzten Alarms**
- **Warnung unter Reparaturen**, wenn der Benachrichtigungssensor fehlt, und ein Sensor für die letzte erkannte Meldung
- Komplett über die Oberfläche einzurichten, alles ist optional

## Voraussetzungen

- Ein **Android**-Handy mit der Home Assistant Companion App (iOS bietet keine Benachrichtigungssensoren)
- In der Companion App ist der Sensor **Letzte Benachrichtigung** aktiv und seine Zulassungsliste auf die Lebensretter-App beschränkt

## Installation

### HACS (benutzerdefiniertes Repository)

1. HACS → drei Punkte (oben rechts) → **Benutzerdefinierte Repositories**
2. `https://github.com/Teejay39/HA-Lebensretter` mit der Kategorie **Integration** hinzufügen
3. **Lebensretter** installieren und Home Assistant neu starten

### Manuell

1. `custom_components/lebensretter` nach `/config/custom_components/lebensretter` kopieren
2. Home Assistant neu starten

## Einrichtung

1. In der Companion App: **Einstellungen → Companion App → Sensoren verwalten → Letzte Benachrichtigung**. Aktivieren und die Zulassungsliste auf die Lebensretter-App setzen.
2. **Einstellungen → Geräte & Dienste → Integration hinzufügen → Lebensretter**
3. Den Benachrichtigungssensor wählen, danach die optionalen Einstellungen.

## Einstellungen

**Einstellungen → Geräte & Dienste → Lebensretter → Konfigurieren**

| Einstellung | Standard | Bedeutung |
| --- | --- | --- |
| Person (für Heimkehr-Erkennung) | keine | Erkennt, wann du wieder zu Hause bist |
| Mein Handy (Benachrichtigung mit Buttons) | keines | Leise Benachrichtigung an dich beim Alarm |
| Name in Nachrichten | Name der Person | Zum Beispiel dein Vorname |
| Angehörige benachrichtigen | keine | `notify.mobile_app_*`-Aktionen |
| Nachricht beim Alarm | aus | Informiert sie, wenn du alarmiert wirst |
| Nachricht bei Heimkehr | an | Informiert sie, wenn du zurück bist |
| Kalender für das Einsatzlogbuch | keiner | Ein Eintrag pro echtem Alarm |
| Einsatz endet automatisch nach | 60 min | |
| App-Paketname (optional) | leer | Kann leer bleiben. Sonst zählen nur Benachrichtigungen der Android-App mit dieser internen Kennung |

## Entitäten

| Entität | Bedeutung |
| --- | --- |
| Alarm | An, solange ein Einsatz läuft. Attribute `probealarm`, `endet_um`, `unterwegs` |
| Status | `ruhe`, `alarmiert`, `vor_ort` |
| Einsatz (Ereignis) | `alarm`, `probealarm`, `einsatzstelle`, `beendet` (mit `grund`: `heimkehr`, `manuell`, `zeitablauf`, `nicht_angenommen`) |
| Letzter Alarm, Anzahl Alarme | Gesetzt, wenn ein Einsatz endet. Ohne Probealarme und nicht angenommene Einsätze |
| Letzte erkannte Meldung | Diagnose: wann zuletzt eine Alarm- oder Einsatzstellen-Meldung ankam, Attribut `art` |
| Taste: Probealarm ankündigen | Der nächste Alarm innerhalb von 5 Minuten zählt als Probealarm |
| Taste: Test auslösen | Simuliert einen Probealarm ohne die App |
| Taste: Einsatz beenden | Beendet den Einsatz sofort |
| Taste: Nicht angenommen | Bricht ab: zählt nicht, kein Logbucheintrag, keine Heimkehr-Nachricht |

## Buttons und Karte

> [!IMPORTANT]
> Die Buttons wirken **nur in Home Assistant**. Annehmen oder ablehnen musst du den Alarm weiterhin **in der Lebensretter-App**.

Wurden Angehörige über den Alarm informiert, erfahren sie bei *Nicht angenommen* auch, dass du den Einsatz nicht angenommen hast.

Läuft der Einsatz 15 Minuten nach dem Alarm noch, kommt einmal eine Erinnerung mit denselben Buttons (nur wenn **Mein Handy** eingestellt ist). Ohne Reaktion zählt der Einsatz.

Die Karte ist nach dem Neustart verfügbar: **Dashboard bearbeiten → Karte hinzufügen → Lebensretter**. Ohne Einsatz ist sie für alle unsichtbar.

Eine Karte reicht für alle: Die Buttons sieht nur die alarmierte Person (der Benutzer, der mit der eingestellten `person` verknüpft ist). Alle anderen lesen nur mit.

Nach einem Update lädt sich ein offenes Dashboard mit der Karte selbst neu.

```yaml
type: custom:lebensretter-card
show_idle: false     # true: auch ohne Einsatz anzeigen
show_buttons: true   # false: auch für dich ohne Buttons
```

## Wann endet ein Einsatz?

- Du kommst nach Hause, nachdem du mindestens 5 Minuten weg warst, oder
- nach der eingestellten Zeit. Bist du dann noch unterwegs, spätestens nach 4 Stunden, oder
- per Taste.

Die Meldung „Einsatz abgeschlossen“ der App wird absichtlich ignoriert: Sie kommt automatisch, auch wenn die Reanimation noch läuft.

## Automationen

```yaml
triggers:
  - trigger: state
    entity_id: event.lebensretter_einsatz
conditions:
  - condition: template
    value_template: "{{ trigger.to_state.attributes.event_type in ['alarm', 'probealarm'] }}"
actions:
  - action: light.turn_on
    target:
      entity_id: light.flur
```

Die Entitäts-IDs hängen von der Sprache deines Home Assistant ab. Du findest sie unter **Einstellungen → Geräte & Dienste → Lebensretter**.

## Fehlersuche

**Beim Alarm passiert nichts.** Sieh dir nach einem Alarm den Zustand deines Sensors *Letzte Benachrichtigung* an. Bleibt er auf `unknown`,
prüfe in der Companion App den Benachrichtigungszugriff und die Zulassungsliste.

**Warnung „bekommt keine Meldungen“.** Der gewählte Sensor fehlt oder ist nicht verfügbar. Unter **Einstellungen → Geräte & Dienste → Lebensretter → Neu konfigurieren** kannst du einen anderen wählen. Einen entzogenen Benachrichtigungszugriff am Handy erkennt die Integration nicht sicher.

**Die App hat ihre Texte geändert.** Die erwarteten Texte stehen in [`const.py`](custom_components/lebensretter/const.py). Bitte eröffne ein Issue.

## Mitmachen

Siehe [CONTRIBUTING](CONTRIBUTING.md). Ideen und Fehlermeldungen sind willkommen.

## Lizenz

[MIT](LICENSE)

---

*Diese Integration wurde mit Hilfe von [Claude](https://claude.ai) von Anthropic gebaut.*
