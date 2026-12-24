# Fehlersuche

[← Zurück zur README](https://github.com/Teejay39/HA-Lebensretter/blob/main/README.md)

**Beim Alarm passiert nichts.** Sieh dir nach einem Alarm den Zustand deines Sensors *Letzte Benachrichtigung* an. Bleibt er auf `unknown`,
prüfe in der Companion App den Benachrichtigungszugriff und die Zulassungsliste.

**Warnung „bekommt keine Meldungen“.** Der gewählte Sensor fehlt oder ist nicht verfügbar. Unter **Einstellungen → Geräte & Dienste → Lebensretter → Konfigurieren → Alarm-Erkennung** kannst du einen anderen wählen. Einen entzogenen Benachrichtigungszugriff am Handy erkennt die Integration nicht sicher.

**Die App hat ihre Texte geändert.** Die erwarteten Texte stehen in [`const.py`](https://github.com/Teejay39/HA-Lebensretter/blob/main/custom_components/lebensretter/const.py). Bitte eröffne ein Issue.
