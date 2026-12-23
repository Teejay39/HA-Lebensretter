"""Konstanten. Ändert die App ihre Texte, muss nur diese Datei angepasst werden."""

from datetime import timedelta

DOMAIN = "lebensretter"

CONF_SOURCE = "source_entity"
CONF_DURATION = "duration_minutes"
CONF_PACKAGE = "package"
CONF_PERSON = "person"
CONF_NAME = "person_name"
CONF_NOTIFY = "notify_services"
CONF_NOTIFY_ALARM = "notify_on_alarm"
CONF_NOTIFY_RETURN = "notify_on_return"
CONF_CALENDAR = "calendar"
CONF_NOTIFY_SELF = "notify_self"

# Buttons in der Benachrichtigung an die alarmierte Person
ACTION_DISMISS = "LEBENSRETTER_ABLEHNEN"
ACTION_END = "LEBENSRETTER_ENDE"

# Muss zu manifest.json und zum Notfallwert in der Karte passen (ein Test prüft das).
FRONTEND_VERSION = "0.4.1"
CARD_URL = "/lebensretter_static/lebensretter-card.js"
# Unter /api/, weil der Service Worker von Home Assistant dort nie etwas zwischenspeichert
LOADER_URL = "/api/lebensretter/card.js"

DEFAULT_DURATION = 60
# Erinnerung an die alarmierte Person. Bewusst spät: vorher wird das Handy zum Navigieren gebraucht.
REMINDER_MINUTES = 15
PROBE_WINDOW_SECONDS = 300
MAX_AGE_SECONDS = 300
# Kürzere Abwesenheit gilt nicht als Einsatz (GPS-Sprung).
MIN_AWAY_SECONDS = 300
# Solange die Person unterwegs ist, läuft der Einsatz höchstens so lange.
MAX_INCIDENT_HOURS = 4
# So oft wird nach dem Quellsensor gesehen, und so lange darf er fehlen, bevor gewarnt wird.
SOURCE_CHECK_INTERVAL = timedelta(minutes=15)
SOURCE_GRACE_SECONDS = 600

END_HOME = "heimkehr"
END_MANUAL = "manuell"
END_TIMEOUT = "zeitablauf"
END_DISMISSED = "nicht_angenommen"

ALARM_TITLE = "Alarm! Notfall"
ALARM_TEXT = "Neuer Alarm"
ON_SCENE_TITLE = "Einsatzstelle erreicht"

STATUS_IDLE = "ruhe"
STATUS_ALARM = "alarmiert"
STATUS_ON_SCENE = "vor_ort"
STATUSES = [STATUS_IDLE, STATUS_ALARM, STATUS_ON_SCENE]

EVENT_ALARM = "alarm"
EVENT_PROBE = "probealarm"
EVENT_ON_SCENE = "einsatzstelle"
EVENT_END = "beendet"
EVENT_TYPES = [EVENT_ALARM, EVENT_PROBE, EVENT_ON_SCENE, EVENT_END]

MSG_TITLE = "Lebensretter"
MSG_ALARM = "{name} wurde zu einer Reanimation alarmiert."
MSG_PROBE = "Probealarm: nur ein Test, kein echter Einsatz."
MSG_RETURN = "{name} ist wieder zu Hause."
MSG_DISMISSED = "{name} hat den Einsatz nicht angenommen."
MSG_SELF = "Die Buttons gelten nur für dein Zuhause. Annehmen oder ablehnen musst du in der Lebensretter-App."
MSG_REMINDER = "Läuft der Einsatz noch? Falls du ihn nicht angenommen hast oder er vorbei ist, tippe unten."
CALENDAR_SUMMARY = "Lebensretter-Einsatz"
