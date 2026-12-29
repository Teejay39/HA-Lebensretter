"""Wertet die Benachrichtigungen aus und hält den Einsatzstatus."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, Event, EventStateChangedData, HomeAssistant, State, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import (
    async_call_later,
    async_track_point_in_utc_time,
    async_track_state_change_event,
    async_track_time_interval,
)
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    ACTION_DISMISS,
    ACTION_END,
    ALARM_TEXT,
    ALARM_TITLE,
    CALENDAR_SUMMARY,
    CONF_CALENDAR,
    CONF_DURATION,
    CONF_NAME,
    CONF_NOTIFY,
    CONF_NOTIFY_ALARM,
    CONF_NOTIFY_RETURN,
    CONF_NOTIFY_SELF,
    CONF_PACKAGE,
    CONF_PERSON,
    CONF_SOURCE,
    DEFAULT_DURATION,
    DOMAIN,
    END_DISMISSED,
    END_HOME,
    END_MANUAL,
    END_TIMEOUT,
    EVENT_ALARM,
    EVENT_END,
    EVENT_ON_SCENE,
    EVENT_PROBE,
    MAX_AGE_SECONDS,
    MAX_INCIDENT_HOURS,
    MIN_AWAY_SECONDS,
    MSG_ALARM,
    MSG_DISMISSED,
    MSG_PROBE,
    MSG_REMINDER,
    MSG_RETURN,
    MSG_SELF,
    MSG_TITLE,
    ON_SCENE_TITLE,
    PROBE_WINDOW_SECONDS,
    REMINDER_MINUTES,
    SOURCE_CHECK_INTERVAL,
    SOURCE_GRACE_SECONDS,
    STATUS_ALARM,
    STATUS_IDLE,
    STATUS_ON_SCENE,
)

_LOGGER = logging.getLogger(__name__)


class LebensretterManager:
    """Zustand eines Lebensretter-Handys."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.status = STATUS_IDLE
        self.probe = False
        self.ends_at: datetime | None = None
        self.last_alarm: datetime | None = None
        self.count = 0
        self.started_at: datetime | None = None
        self.left_at: datetime | None = None
        self.away_at_alarm = False
        self.end_reason: str | None = None
        self.last_seen: datetime | None = None
        self.last_seen_kind: str | None = None
        self._cancel_source_check: CALLBACK_TYPE | None = None
        self._probe_until: datetime | None = None
        self._reminded = False
        self._cancel_reminder: CALLBACK_TYPE | None = None
        self._app: str | None = None
        self._last_key: str | None = None
        self._cancel_end: CALLBACK_TYPE | None = None
        self._listeners: list[Callable[[str | None], None]] = []
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")

    async def async_start(self) -> None:
        data = await self._store.async_load() or {}
        self.status = data.get("status", STATUS_IDLE)
        self.probe = data.get("probe", False)
        self.count = data.get("count", 0)
        self._last_key = data.get("last_key")
        self.last_alarm = _parse(data.get("last_alarm"))
        self.ends_at = _parse(data.get("ends_at"))
        self.started_at = _parse(data.get("started_at"))
        self.left_at = _parse(data.get("left_at"))
        self.away_at_alarm = data.get("away_at_alarm", False)
        self._probe_until = _parse(data.get("probe_until"))
        self._app = data.get("app")
        self.last_seen = _parse(data.get("last_seen"))
        self.last_seen_kind = data.get("last_seen_kind")
        self._reminded = data.get("reminded", False)
        self.entry.async_on_unload(
            async_track_state_change_event(
                self.hass, [self.entry.data[CONF_SOURCE]], self._handle_notification
            )
        )
        if person := self.entry.options.get(CONF_PERSON):
            self.entry.async_on_unload(
                async_track_state_change_event(self.hass, [person], self._handle_person)
            )
        self.entry.async_on_unload(
            self.hass.bus.async_listen("mobile_app_notification_action", self._handle_action)
        )
        self.entry.async_on_unload(self._cancel_timer)
        self.entry.async_on_unload(self._cancel_reminder_timer)
        # Fehlt der Quellsensor, soll das nicht erst beim Alarm auffallen.
        self.entry.async_on_unload(async_at_started(self.hass, self._check_source))
        self.entry.async_on_unload(
            async_track_time_interval(self.hass, self._check_source, SOURCE_CHECK_INTERVAL)
        )
        self.entry.async_on_unload(self._forget_source_issue)

    async def async_save(self) -> None:
        """Stand sofort sichern, etwa beim Neuladen nach geänderten Optionen."""
        await self._store.async_save(self._data())

    @callback
    def async_catch_up(self, _hass: HomeAssistant | None = None) -> None:
        """Nachholen, was während eines Neustarts passiert ist. Erst aufrufen, wenn alles geladen ist.

        Danach erst laufen die Fristen an: Sonst beendete eine abgelaufene Zeit den Einsatz als Zeitablauf,
        bevor bekannt ist, ob die Person schon zu Hause oder noch unterwegs ist.
        """
        if state := self.hass.states.get(self.entry.data[CONF_SOURCE]):
            self._process(state, late=True)
        self._check_presence()
        if self.status != STATUS_IDLE:
            if not self._cancel_end:
                # Eine abgelaufene Zeit löst sofort aus, so landet der Einsatz noch im Kalender.
                self._schedule_end(self.ends_at or dt_util.utcnow())
            if not self._cancel_reminder:
                self._schedule_reminder()

    @callback
    def async_add_listener(self, listener: Callable[[str | None], None]) -> CALLBACK_TYPE:
        self._listeners.append(listener)
        return lambda: self._listeners.remove(listener)

    @callback
    def _handle_notification(self, event: Event[EventStateChangedData]) -> None:
        old, state = event.data["old_state"], event.data["new_state"]
        self._check_source()
        if state is not None:
            # Taucht der Sensor erst (wieder) auf, kann darin eine längst erledigte Meldung stehen.
            self._process(state, late=old is None or old.state == "unavailable")

    @callback
    def _process(self, state: State, late: bool) -> None:
        """Meldung auswerten. „late“: nicht live gesehen, dann zählt nur eine nachweislich frische."""
        attrs = state.attributes
        package = self.entry.options.get(CONF_PACKAGE, "").strip()
        if package and attrs.get("package") != package:
            return
        title = str(attrs.get("android.title", ""))
        text = str(attrs.get("android.text", ""))
        if ALARM_TITLE in title and ALARM_TEXT in text:
            kind = EVENT_ALARM
        elif ON_SCENE_TITLE in title:
            kind = EVENT_ON_SCENE
        else:
            return

        # post_time kommt in Millisekunden. Alte oder doppelte Meldungen ignorieren.
        now = dt_util.utcnow()
        posted = now
        post_time = attrs.get("post_time")
        if post_time is None:
            if late:
                return
        else:
            try:
                age = now.timestamp() - float(post_time) / 1000
            except (TypeError, ValueError):
                return
            key = f"{kind}:{post_time}"
            if age > MAX_AGE_SECONDS or key == self._last_key:
                return
            self._last_key = key
            posted = now - timedelta(seconds=max(age, 0))

        self.last_seen = now
        probe = bool(self._probe_until and posted < self._probe_until)
        self.last_seen_kind = EVENT_PROBE if kind == EVENT_ALARM and probe else kind
        self._publish(None)

        if kind == EVENT_ALARM:
            self._app = attrs.get("package")
            self.async_alarm(probe, since=posted if late else None)
        elif self.status == STATUS_ALARM:
            self.status = STATUS_ON_SCENE
            self._publish(EVENT_ON_SCENE)

    @property
    def _source_issue_id(self) -> str:
        return f"source_missing_{self.entry.entry_id}"

    @property
    def _source_ok(self) -> bool:
        """„unknown“ ist normal (noch keine Meldung), fehlend oder „unavailable“ nicht."""
        state = self.hass.states.get(self.entry.data[CONF_SOURCE])
        return state is not None and state.state != "unavailable"

    @callback
    def _check_source(self, _arg: Any = None) -> None:
        if not self.hass.is_running:
            return
        if self._source_ok:
            self._cancel_source_timer()
            ir.async_delete_issue(self.hass, DOMAIN, self._source_issue_id)
        elif not self._cancel_source_check:
            # Kurze Aussetzer, etwa beim Neuladen der Companion-Integration, nicht melden.
            self._cancel_source_check = async_call_later(self.hass, SOURCE_GRACE_SECONDS, self._report_source)

    @callback
    def _report_source(self, _now: datetime) -> None:
        self._cancel_source_check = None
        if self._source_ok:
            return
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            self._source_issue_id,
            is_fixable=False,
            severity=ir.IssueSeverity.ERROR,
            translation_key="source_missing",
            translation_placeholders={"sensor": self.entry.data[CONF_SOURCE]},
        )

    @callback
    def _cancel_source_timer(self) -> None:
        if self._cancel_source_check:
            self._cancel_source_check()
            self._cancel_source_check = None

    @callback
    def _forget_source_issue(self) -> None:
        self._cancel_source_timer()
        ir.async_delete_issue(self.hass, DOMAIN, self._source_issue_id)

    @callback
    def _handle_action(self, event: Event) -> None:
        action = event.data.get("action")
        if action == f"{ACTION_DISMISS}_{self.entry.entry_id}":
            self.async_dismiss()
        elif action == f"{ACTION_END}_{self.entry.entry_id}":
            self.async_end()

    @property
    def away(self) -> bool:
        """Ist die hinterlegte Person nachweislich nicht zu Hause?"""
        person = self.entry.options.get(CONF_PERSON)
        state = self.hass.states.get(person) if person else None
        return state is not None and state.state not in ("home", "unknown", "unavailable")

    @property
    def user_id(self) -> str | None:
        """Home-Assistant-Benutzer der alarmierten Person, nur er sieht die Buttons der Karte."""
        person = self.entry.options.get(CONF_PERSON)
        state = self.hass.states.get(person) if person else None
        return state.attributes.get("user_id") if state else None

    @property
    def name(self) -> str:
        if name := self.entry.options.get(CONF_NAME, "").strip():
            return name
        person = self.entry.options.get(CONF_PERSON)
        state = self.hass.states.get(person) if person else None
        return state.name if state else "Dein Lebensretter"

    @callback
    def async_alarm(self, probe: bool, since: datetime | None = None) -> None:
        """„since“: Zeitpunkt eines nachgeholten Alarms."""
        now = dt_util.utcnow()
        if self.status != STATUS_IDLE and not self.probe:
            # Ein Probealarm darf einen echten Einsatz nicht überschreiben.
            if probe:
                return
            self._count_incident()
            self._log_incident(now, END_TIMEOUT)
        self.status = STATUS_ALARM
        self.probe = probe
        self._probe_until = None
        self.started_at = since or now
        self.left_at = None
        self.away_at_alarm = self.away
        if since and self.away:
            # Nachgeholt: Die Person kann erst nach dem Alarm losgegangen sein, die Heimkehr soll trotzdem zählen.
            self.left_at, self.away_at_alarm = since, False
        self.end_reason = None
        minutes = self.entry.options.get(CONF_DURATION, DEFAULT_DURATION)
        self._schedule_end(self.started_at + timedelta(minutes=minutes))
        if self.entry.options.get(CONF_NOTIFY_ALARM, False):
            self._notify(MSG_PROBE if probe else MSG_ALARM)
        self._notify_self()
        self._reminded = False
        self._schedule_reminder()
        self._publish(EVENT_PROBE if probe else EVENT_ALARM)

    @callback
    def async_announce_probe(self) -> None:
        self._probe_until = dt_util.utcnow() + timedelta(seconds=PROBE_WINDOW_SECONDS)
        self._store.async_delay_save(self._data, 1)

    @callback
    def _handle_person(self, event: Event[EventStateChangedData]) -> None:
        old, new = event.data["old_state"], event.data["new_state"]
        if self.status == STATUS_IDLE or new is None:
            return
        if old is None or old.state in ("unknown", "unavailable"):
            self._check_presence()
            return
        if new.state in ("unknown", "unavailable") or new.state == old.state:
            return
        now = dt_util.utcnow()
        if new.state != "home":
            if old.state == "home":
                self.left_at = now
                self._publish(None)
            return
        self._came_home()

    @callback
    def _check_presence(self) -> None:
        """Stand der Person übernehmen, wenn der Wechsel selbst nicht zu sehen war (etwa beim Neustart)."""
        person = self.entry.options.get(CONF_PERSON)
        state = self.hass.states.get(person) if person else None
        if self.status == STATUS_IDLE or state is None or state.state in ("unknown", "unavailable"):
            return
        if state.state == "home":
            self._came_home()
        elif not self.left_at and not self.away_at_alarm:
            self.left_at = dt_util.utcnow()
            self._publish(None)

    @callback
    def _came_home(self) -> None:
        went_out = self.left_at and (dt_util.utcnow() - self.left_at).total_seconds() >= MIN_AWAY_SECONDS
        if went_out or (self.away_at_alarm and self.status == STATUS_ON_SCENE):
            self.async_end(reason=END_HOME)
        elif self.left_at:
            self.left_at = None
            self._publish(None)

    @callback
    def _handle_timeout(self, _now: datetime) -> None:
        self._cancel_end = None
        now = dt_util.utcnow()
        if self.left_at and self.away and self.started_at:
            latest = self.started_at + timedelta(hours=MAX_INCIDENT_HOURS)
            if latest > now:
                self._schedule_end(latest)
                self._publish(None)
                return
        self.async_end(reason=END_TIMEOUT)

    @callback
    def async_end(self, reason: str = END_MANUAL) -> None:
        self._cancel_timer()
        if self.status == STATUS_IDLE:
            return
        if not self.probe:
            self._count_incident()
            self._log_incident(dt_util.utcnow(), reason)
            if reason == END_HOME and self.entry.options.get(CONF_NOTIFY_RETURN, True):
                self._notify(MSG_RETURN)
        self._finish(reason)

    @callback
    def async_dismiss(self) -> None:
        """Alarm nicht angenommen: zählt nicht, kein Logbuch, keine Heimkehr-Nachricht."""
        self._cancel_timer()
        if self.status == STATUS_IDLE:
            return
        # Wer vom Alarm erfahren hat, bekommt auch die Entwarnung.
        if not self.probe and self.entry.options.get(CONF_NOTIFY_ALARM, False):
            self._notify(MSG_DISMISSED)
        self._finish(END_DISMISSED)

    @callback
    def _finish(self, reason: str) -> None:
        self.status, self.probe, self.ends_at = STATUS_IDLE, False, None
        self.started_at = self.left_at = None
        self.away_at_alarm = False
        self.end_reason = reason
        self._cancel_reminder_timer()
        self._clear_self()
        self._clear_self(tag="erinnerung")
        self._publish(EVENT_END)

    @callback
    def _notify_self(self) -> None:
        # Leiser Kanal, damit nichts den Alarm der App überdeckt.
        self._send_buttons(MSG_SELF, "Lebensretter Buttons", "low")

    @callback
    def _schedule_reminder(self) -> None:
        self._cancel_reminder_timer()
        if self._reminded or not self.started_at:
            return
        self._cancel_reminder = async_track_point_in_utc_time(
            self.hass, self._handle_reminder, self.started_at + timedelta(minutes=REMINDER_MINUTES)
        )

    @callback
    def _handle_reminder(self, _now: datetime) -> None:
        self._cancel_reminder = None
        if self.status == STATUS_IDLE:
            return
        self._reminded = True
        self._clear_self()
        self._send_buttons(MSG_REMINDER, "Lebensretter Erinnerung", "default", tag="erinnerung")
        self._publish(None)

    @callback
    def _cancel_reminder_timer(self) -> None:
        if self._cancel_reminder:
            self._cancel_reminder()
            self._cancel_reminder = None

    @callback
    def _send_buttons(self, message: str, channel: str, importance: str, tag: str = "") -> None:
        def build() -> dict[str, Any]:
            actions = []
            if self._app and not self.probe:
                actions.append({"action": "URI", "title": "App öffnen", "uri": f"app://{self._app}"})
            actions += [
                {"action": f"{ACTION_DISMISS}_{self.entry.entry_id}", "title": "Nicht angenommen"},
                {"action": f"{ACTION_END}_{self.entry.entry_id}", "title": "Einsatz beenden"},
            ]
            data = {
                "tag": self._tag(tag),
                "channel": channel,
                "importance": importance,
                "sticky": "true",
                "actions": actions,
            }
            if self._app and not self.probe:
                data["clickAction"] = f"app://{self._app}"
            title = f"{MSG_TITLE} Probealarm" if self.probe else MSG_TITLE
            return {"title": title, "message": message, "data": data}

        self._send(self.entry.options.get(CONF_NOTIFY_SELF), build)

    @callback
    def _clear_self(self, tag: str = "") -> None:
        self._send(
            self.entry.options.get(CONF_NOTIFY_SELF),
            lambda: {"message": "clear_notification", "data": {"tag": self._tag(tag)}},
        )

    def _tag(self, tag: str) -> str:
        return "_".join(filter(None, (DOMAIN, self.entry.entry_id, tag)))

    @callback
    def _notify(self, text: str) -> None:
        """Nachricht an alle Angehörigen. {name} wird erst beim Bauen eingesetzt, damit ein Fehler dabei nichts aufhält."""
        for service in self.entry.options.get(CONF_NOTIFY, []):
            self._send(service, lambda: {"title": MSG_TITLE, "message": text.format(name=self.name)})

    @callback
    def _send(self, service: str | None, build: Callable[[], dict[str, Any]]) -> None:
        if service:
            self._call("notify", str(service).removeprefix("notify."), build)

    @callback
    def _count_incident(self) -> None:
        """Erst ein abgeschlossener, nicht abgelehnter Einsatz zählt."""
        self.last_alarm = self.started_at
        self.count += 1

    @callback
    def _log_incident(self, end: datetime, reason: str) -> None:
        calendar = self.entry.options.get(CONF_CALENDAR)
        if not calendar or not self.started_at:
            return
        # Bewusst nur Zeiten, keine Angaben zu Ort oder Patient.
        started_at = self.started_at
        self._call(
            "calendar",
            "create_event",
            lambda: {
                "entity_id": calendar,
                "summary": CALENDAR_SUMMARY,
                "description": f"Ende: {reason}",
                "start_date_time": dt_util.as_local(started_at),
                "end_date_time": dt_util.as_local(max(end, started_at + timedelta(minutes=1))),
            },
        )

    @callback
    def _call(self, domain: str, service: str, build: Callable[[], dict[str, Any]]) -> None:
        """Aktion ausführen. Weder ein Fehler beim Bauen noch beim Senden darf den Einsatz oder andere Meldungen stören."""
        try:
            data = build()
        except Exception:
            _LOGGER.exception("Meldung für %s.%s konnte nicht erstellt werden", domain, service)
            return

        async def run() -> None:
            try:
                await self.hass.services.async_call(domain, service, data, blocking=True)
            except HomeAssistantError as err:
                _LOGGER.warning("Aktion %s.%s fehlgeschlagen: %s", domain, service, err)
            except Exception:
                _LOGGER.exception("Aktion %s.%s fehlgeschlagen", domain, service)

        self.entry.async_create_task(self.hass, run())

    def _schedule_end(self, when: datetime) -> None:
        self._cancel_timer()
        self.ends_at = when
        self._cancel_end = async_track_point_in_utc_time(self.hass, self._handle_timeout, when)

    @callback
    def _cancel_timer(self) -> None:
        if self._cancel_end:
            self._cancel_end()
            self._cancel_end = None

    @callback
    def _publish(self, event_type: str | None) -> None:
        for listener in list(self._listeners):
            listener(event_type)
        self._store.async_delay_save(self._data, 1)

    def _data(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "probe": self.probe,
            "count": self.count,
            "last_key": self._last_key,
            "last_alarm": self.last_alarm.isoformat() if self.last_alarm else None,
            "ends_at": self.ends_at.isoformat() if self.ends_at else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "left_at": self.left_at.isoformat() if self.left_at else None,
            "away_at_alarm": self.away_at_alarm,
            "probe_until": self._probe_until.isoformat() if self._probe_until else None,
            "app": self._app,
            "last_seen": self.last_seen.isoformat() if self.last_seen else None,
            "last_seen_kind": self.last_seen_kind,
            "reminded": self._reminded,
        }


def _parse(value: str | None) -> datetime | None:
    return dt_util.parse_datetime(value) if value else None
