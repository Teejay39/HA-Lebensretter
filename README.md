# Lebensretter für Home Assistant (inoffiziell)

Macht aus den Benachrichtigungen der App „Region der Lebensretter“ Entitäten und Ereignisse.
Kein Angebot des Vereins, kein Zugriff auf dessen Server.

**Die Integration ersetzt nie die Alarmierung durch die App.** Sie steuert nur dein Zuhause.

## Voraussetzungen
- Android mit Home Assistant Companion App
- Sensor „Letzte Benachrichtigung“ aktiv, Positivliste auf die Lebensretter-App

## Installation (HACS)
1. HACS → ⋮ → Benutzerdefinierte Repositories → `Teejay39/HA-Lebensretter`, Typ „Integration“.
2. „Lebensretter“ herunterladen und Home Assistant neu starten.
3. Einstellungen → Geräte & Dienste → Integration hinzufügen → „Lebensretter“.

## Einstellungen (alle optional)
| Einstellung | Wirkung |
|---|---|
| Person | erkennt die Heimkehr und beendet den Einsatz |
| Name in Nachrichten | sonst Name der Person |
| Angehörige benachrichtigen | Handys, die Nachrichten bekommen |
| Nachricht beim Alarm | standardmäßig aus |
| Nachricht bei Heimkehr | standardmäßig an |
| Kalender | Einsatzlogbuch: nur Zeiten, kein Ort, keine Patientendaten |
| Automatisches Ende | Standard 60 Minuten |

## Entitäten
| Entität | Zweck |
|---|---|
| Alarm | an, solange der Einsatz läuft (`probealarm`, `unterwegs`) |
| Status | Ruhe, Alarmiert, Vor Ort |
| Einsatz (Event) | `alarm`, `probealarm`, `einsatzstelle`, `beendet` (mit `grund`) |
| Letzter Alarm, Anzahl Alarme | ohne Probealarme |
| Probealarm ankündigen | nächster Alarm innerhalb von 5 Minuten gilt als Probe |
| Test auslösen | simuliert einen Probealarm ohne App |
| Einsatz beenden | setzt sofort zurück |

## Wann endet ein Einsatz?
- Du kommst wieder nach Hause (mindestens 5 Minuten weg), oder
- nach der eingestellten Zeit; bist du dann noch unterwegs, spätestens nach 4 Stunden, oder
- per Knopf.

„Einsatz abgeschlossen“ wird bewusst ignoriert: Die Meldung kommt automatisch,
auch wenn die Reanimation noch läuft.

## Beispiel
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

Ändert die App ihre Texte, `custom_components/lebensretter/const.py` anpassen.
