# Entitäten, Ereignisse und Automationen

[← Zurück zur README](https://github.com/Teejay39/HA-Lebensretter/blob/main/README.md)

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

<p align="center"><a href="images/geraet.png"><img src="images/geraet.png" alt="Die Entitäten während eines Einsatzes" width="360"></a></p>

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
