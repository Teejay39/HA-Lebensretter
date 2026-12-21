# Lebensretter

![Lebensretter](custom_components/lebensretter/brand/logo.png)

An integration for Home Assistant that turns the notifications of the German first responder app
**Region der Lebensretter** into entities and events. When you are alerted to a resuscitation, your home can react:
pause the music, switch on the lights on your way out, tell your family, and keep a log.

> [!IMPORTANT]
> This is an **unofficial** project. It is not made or endorsed by Region der Lebensretter e.V. and does not talk to their servers.
> It **never replaces the alert of the app**. It only controls your home. Keep the app set up as the association describes.

## Features

- **Alarm** binary sensor and **status** (idle, alerted, on scene)
- **Incident event** to trigger automations: alarm, test alarm, on scene, ended
- Only the real alert counts: news and other messages of the app are ignored
- **Knows when you are back:** pick your `person` and the incident ends when you return home
- **Messages for your family:** "back home" (on by default) and, if you like, "was alerted"
- **Incident log** in any Home Assistant calendar: times only, no location, no patient data
- **Test alarms** are marked as such and are neither counted nor logged
- **Count** and **time of the last alarm**
- Set up completely in the user interface, everything is optional
- Settings in **English and German** (the messages sent to phones are German)

## Requirements

- An **Android** phone with the Home Assistant Companion app (iOS does not offer notification sensors)
- The sensor **Last notification** enabled in the Companion app, with its allow list limited to the Lebensretter app

## Installation

### HACS (custom repository)

1. HACS → three dots (top right) → **Custom repositories**
2. Add `https://github.com/Teejay39/HA-Lebensretter` with category **Integration**
3. Install **Lebensretter** and restart Home Assistant

### Manual

1. Copy `custom_components/lebensretter` to `/config/custom_components/lebensretter`
2. Restart Home Assistant

## Setup

1. In the Companion app: **Settings → Companion app → Manage sensors → Last notification**. Enable it and set the allow list to the Lebensretter app.
2. **Settings → Devices & services → Add integration → Lebensretter**
3. Pick the notification sensor, then the optional settings.

## Settings

**Settings → Devices & services → Lebensretter → Configure**

| Setting | Default | Meaning |
| --- | --- | --- |
| Person | none | Detects your return home |
| Name used in messages | name of the person | For example your first name |
| Phones of relatives to notify | none | `notify.mobile_app_*` services |
| Message on alarm | off | Tell them when you are alerted |
| Message on return home | on | Tell them when you are back |
| Calendar for the incident log | none | One entry per real alarm |
| End incident automatically after | 60 min | |
| App package name | empty | Only accept notifications of this app |

## Entities

| Entity | Meaning |
| --- | --- |
| Alarm | On while an incident is running. Attributes `probealarm`, `endet_um`, `unterwegs` |
| Status | `ruhe`, `alarmiert`, `vor_ort` |
| Incident (event) | `alarm`, `probealarm`, `einsatzstelle`, `beendet` (with `grund`: `heimkehr`, `manuell`, `zeitablauf`) |
| Last alarm, Alarm count | Without test alarms |
| Button: Announce test alarm | The next alarm within 5 minutes counts as a test |
| Button: Trigger test | Simulates a test alarm without the app |
| Button: End incident | Ends the incident now |

The entity IDs depend on your language; check **Settings → Devices & services → Lebensretter**.

## When does an incident end?

- You come back home after being away for at least 5 minutes, or
- after the configured time. If you are still away then, after 4 hours at the latest, or
- with the button.

The app's "incident completed" message is ignored on purpose: it is sent automatically, even while a resuscitation is still going on.

## Automations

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
      entity_id: light.hallway
```

## Troubleshooting

**Nothing happens on an alarm.** Look at the state of your *Last notification* sensor after an alarm. If it stays `unknown`,
check the notification access and the allow list in the Companion app.

**The app changed its texts.** The expected texts are in [`const.py`](custom_components/lebensretter/const.py). Please open an issue.

## Contributing

See [CONTRIBUTING](CONTRIBUTING.md). Translations, ideas and bug reports are welcome.

## License

[MIT](LICENSE)

---

*This integration was built with the help of [Claude](https://claude.ai) by Anthropic.*
