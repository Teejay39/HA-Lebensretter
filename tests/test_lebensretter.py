import json
import re
from datetime import timedelta
from pathlib import Path
from urllib.parse import unquote
from unittest.mock import AsyncMock, MagicMock

import pytest
from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed, async_mock_service

import custom_components.lebensretter as integration
from custom_components.lebensretter import const, manager
from custom_components.lebensretter.const import CARD_URL, DOMAIN, FRONTEND_VERSION, LOADER_URL

SRC = "sensor.phone_last_notification"


@pytest.fixture(autouse=True)
def auto(enable_custom_integrations):
    yield


async def setup(hass, options=None):
    hass.states.async_set(SRC, "unknown")
    entry = MockConfigEntry(domain=DOMAIN, title="Lebensretter", data={"source_entity": SRC}, options=options or {})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def notify(hass, title, text, age=0):
    post = int((dt_util.utcnow().timestamp() - age) * 1000)
    hass.states.async_set(SRC, text, {"android.title": title, "android.text": text, "post_time": post})
    await hass.async_block_till_done()


def get(hass, entity):
    return hass.states.get(entity).state


ALARM = ("Alarm! Notfall in Deiner Nähe 🚨", "Neuer Alarm, bitte reagiere schnellstmöglich!")


async def test_alarm_flow(hass):
    entry = await setup(hass)
    print(sorted(s.entity_id for s in hass.states.async_all() if "lebensretter" in s.entity_id))
    events = []
    hass.bus.async_listen("state_changed", lambda e: events.append(e.data["new_state"].attributes.get("event_type"))
                          if e.data["entity_id"].startswith("event.") else None)
    await notify(hass, "News", "Neuer Alarm in der App lesen")
    assert get(hass, "binary_sensor.lebensretter_alarm") == "off"
    await notify(hass, *ALARM, age=900)
    assert get(hass, "binary_sensor.lebensretter_alarm") == "off"
    await notify(hass, *ALARM)
    assert get(hass, "binary_sensor.lebensretter_alarm") == "on"
    assert get(hass, "sensor.lebensretter_status") == "alarmiert"
    assert get(hass, "sensor.lebensretter_alarm_count") == "0"  # zählt erst nach Abschluss
    await notify(hass, "Einsatzstelle erreicht 📌", "Bitte Ankunft bestätigen.")
    assert get(hass, "sensor.lebensretter_status") == "vor_ort"
    await notify(hass, "Einsatz abgeschlossen ✅", "Der Alarm wurde automatisch beendet.")
    assert get(hass, "sensor.lebensretter_status") == "vor_ort"
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(minutes=61))
    await hass.async_block_till_done()
    assert get(hass, "sensor.lebensretter_status") == "ruhe"
    assert [e for e in events if e] == ["alarm", "einsatzstelle", "beendet"]

    # Gespeicherter Stand übersteht das Neuladen
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(minutes=62))
    await hass.async_block_till_done()
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert get(hass, "sensor.lebensretter_alarm_count") == "1"


async def press(hass, entity):
    await hass.services.async_call("button", "press", {"entity_id": entity}, blocking=True)
    await hass.async_block_till_done()


async def test_probe_and_buttons(hass):
    await setup(hass)
    await press(hass, "button.lebensretter_announce_test_alarm")
    await notify(hass, *ALARM)
    state = hass.states.get("binary_sensor.lebensretter_alarm")
    assert state.state == "on" and state.attributes["probealarm"] is True
    assert get(hass, "sensor.lebensretter_alarm_count") == "0"
    assert get(hass, "sensor.lebensretter_last_alarm") == "unknown"
    await press(hass, "button.lebensretter_end_incident")
    assert get(hass, "binary_sensor.lebensretter_alarm") == "off"
    await press(hass, "button.lebensretter_trigger_test")
    assert get(hass, "binary_sensor.lebensretter_alarm") == "on"
    assert get(hass, "sensor.lebensretter_alarm_count") == "0"


OPTIONS = {
    "person": "person.alex",
    "notify_services": ["mobile_app_partner"],
    "calendar": "calendar.log",
    "duration_minutes": 60,
}


async def setup_full(hass):
    hass.states.async_set("person.alex", "home", {"friendly_name": "Alex"})
    messages = async_mock_service(hass, "notify", "mobile_app_partner")
    log = async_mock_service(hass, "calendar", "create_event")
    await setup(hass, OPTIONS)
    return messages, log


async def move(hass, freezer, state, minutes):
    freezer.tick(timedelta(minutes=minutes))
    async_fire_time_changed(hass)
    hass.states.async_set("person.alex", state, {"friendly_name": "Alex"})
    await hass.async_block_till_done()


async def test_return_home(hass, freezer):
    messages, log = await setup_full(hass)
    await notify(hass, *ALARM)
    assert messages == []
    await move(hass, freezer, "not_home", 2)
    await move(hass, freezer, "home", 20)
    assert get(hass, "binary_sensor.lebensretter_alarm") == "off"
    assert [c.data["message"] for c in messages] == ["Alex ist wieder zu Hause."]
    assert len(log) == 1 and log[0].data["description"] == "Ende: heimkehr"
    assert log[0].data["end_date_time"] - log[0].data["start_date_time"] == timedelta(minutes=22)


async def test_gps_jump_is_ignored(hass, freezer):
    messages, log = await setup_full(hass)
    await notify(hass, *ALARM)
    await move(hass, freezer, "not_home", 1)
    await move(hass, freezer, "home", 1)
    assert get(hass, "binary_sensor.lebensretter_alarm") == "on"
    assert messages == [] and log == []


async def test_long_incident_waits_for_return(hass, freezer):
    messages, log = await setup_full(hass)
    await notify(hass, *ALARM)
    await move(hass, freezer, "not_home", 2)
    freezer.tick(timedelta(minutes=90))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert get(hass, "binary_sensor.lebensretter_alarm") == "on"
    await move(hass, freezer, "home", 5)
    assert len(messages) == 1 and len(log) == 1


async def test_probe_sends_nothing(hass, freezer):
    messages, log = await setup_full(hass)
    await press(hass, "button.lebensretter_trigger_test")
    await move(hass, freezer, "not_home", 2)
    await move(hass, freezer, "home", 20)
    assert messages == [] and log == []


async def test_timeout_logs_without_message(hass, freezer):
    messages, log = await setup_full(hass)
    await notify(hass, *ALARM)
    freezer.tick(timedelta(minutes=61))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert messages == [] and log[0].data["description"] == "Ende: zeitablauf"


async def test_own_notification_and_dismiss(hass):
    own = async_mock_service(hass, "notify", "mobile_app_me")
    family = async_mock_service(hass, "notify", "mobile_app_family")
    log = async_mock_service(hass, "calendar", "create_event")
    entry = await setup(hass, {"notify_self": "mobile_app_me", "notify_services": ["mobile_app_family"],
                               "notify_on_alarm": True, "calendar": "calendar.log"})
    post = int(dt_util.utcnow().timestamp() * 1000)
    hass.states.async_set(SRC, "x", {"android.title": ALARM[0], "android.text": ALARM[1], "post_time": post,
                                     "package": "app.test"})
    await hass.async_block_till_done()
    actions = own[-1].data["data"]["actions"]
    assert [a["title"] for a in actions] == ["App öffnen", "Nicht angenommen", "Einsatz beenden"]
    assert actions[0]["uri"] == "app://app.test"
    hass.bus.async_fire("mobile_app_notification_action", {"action": "LEBENSRETTER_ABLEHNEN_fremd"})
    await hass.async_block_till_done()
    assert get(hass, "binary_sensor.lebensretter_alarm") == "on"
    hass.bus.async_fire("mobile_app_notification_action", {"action": actions[1]["action"]})
    await hass.async_block_till_done()
    assert get(hass, "binary_sensor.lebensretter_alarm") == "off"
    assert own[-1].data["message"] == "clear_notification"
    assert family[-1].data["message"].endswith("hat den Einsatz nicht angenommen.")
    assert not log


async def test_probe_notification_and_dismiss_button(hass):
    own = async_mock_service(hass, "notify", "mobile_app_me")
    await setup(hass, {"notify_self": "mobile_app_me"})
    await press(hass, "button.lebensretter_trigger_test")
    assert own[-1].data["title"] == "Lebensretter Probealarm"
    assert len(own[-1].data["data"]["actions"]) == 2
    await press(hass, "button.lebensretter_not_accepted")
    assert get(hass, "binary_sensor.lebensretter_alarm") == "off"


async def test_alarm_exposes_user_of_person(hass):
    hass.states.async_set("person.alex", "home", {"user_id": "abc", "friendly_name": "Alex"})
    await setup(hass, {"person": "person.alex"})
    await press(hass, "button.lebensretter_trigger_test")
    assert hass.states.get("binary_sensor.lebensretter_alarm").attributes["user_id"] == "abc"


async def test_card_is_registered(hass, monkeypatch):
    add = MagicMock()
    command = MagicMock()
    monkeypatch.setattr(integration, "add_extra_js_url", add)
    monkeypatch.setattr(integration.websocket_api, "async_register_command", command)
    hass.http = MagicMock(async_register_static_paths=AsyncMock())
    hass.config.components.add("frontend")
    assert await integration.async_setup(hass, {})
    path = hass.http.async_register_static_paths.call_args[0][0][0]
    assert path.url_path == CARD_URL and path.path.endswith("lebensretter-card.js")
    # In der (zwischengespeicherten) Startseite steht nur die feste Adresse, nie eine Version
    loader = unquote(add.call_args[0][1])
    assert loader.startswith("data:text/javascript,") and LOADER_URL in loader and FRONTEND_VERSION not in loader
    assert "setTimeout(load, 5000" in loader
    command.assert_called_once_with(hass, integration.ws_version)
    view = hass.http.register_view.call_args[0][0]
    response = await view.get(None)
    assert response.headers["Cache-Control"] == "no-store"
    assert response.content_type == "text/javascript"
    assert response.text.startswith(f'import "{CARD_URL}?v={FRONTEND_VERSION}-')


def test_version_command_and_versions_match(hass):
    """manifest.json, Python-Konstante und Notfallwert der Karte müssen dieselbe Version nennen."""
    connection = MagicMock()
    integration.ws_version(hass, connection, {"id": 1})
    connection.send_result.assert_called_once_with(1, {"version": FRONTEND_VERSION})
    component = Path(integration.__file__).parent
    card = (component / "frontend" / "lebensretter-card.js").read_text(encoding="utf-8")
    assert "new URL(import.meta.url)" in card
    assert re.search(r'const FALLBACK_VERSION = "([^"]+)"', card)[1] == FRONTEND_VERSION
    # Neu geladen wird nur, wenn jemand auf den Knopf tippt
    assert card.count("location.reload()") == 1
    assert '"[data-reload]")?.addEventListener("click", () => location.reload())' in card
    assert json.loads((component / "manifest.json").read_text(encoding="utf-8"))["version"] == FRONTEND_VERSION


async def test_missing_source_raises_issue(hass, freezer):
    entry = await setup(hass)
    registry = ir.async_get(hass)
    issue = f"source_missing_{entry.entry_id}"
    hass.states.async_remove(SRC)
    await hass.async_block_till_done()
    assert registry.async_get_issue(DOMAIN, issue) is None  # Schonfrist
    freezer.tick(timedelta(seconds=601))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert registry.async_get_issue(DOMAIN, issue)
    hass.states.async_set(SRC, "unknown")
    await hass.async_block_till_done()
    assert registry.async_get_issue(DOMAIN, issue) is None


async def test_last_seen_only_for_recognized_notifications(hass):
    await setup(hass)
    entity = "sensor.lebensretter_last_recognized_notification"
    await notify(hass, "News", "Neuigkeiten")
    assert get(hass, entity) == "unknown"
    await press(hass, "button.lebensretter_announce_test_alarm")
    await notify(hass, *ALARM)
    assert get(hass, entity) != "unknown"
    assert hass.states.get(entity).attributes["art"] == "probealarm"


async def test_only_accepted_incidents_count(hass):
    await setup(hass)
    count, last = "sensor.lebensretter_alarm_count", "sensor.lebensretter_last_alarm"
    await notify(hass, *ALARM)
    await press(hass, "button.lebensretter_not_accepted")
    assert get(hass, count) == "0" and get(hass, last) == "unknown"
    await notify(hass, *ALARM, age=1)
    await press(hass, "button.lebensretter_end_incident")
    assert get(hass, count) == "1" and get(hass, last) != "unknown"


async def test_reminder_after_15_minutes(hass, freezer):
    own = async_mock_service(hass, "notify", "mobile_app_me")
    await setup(hass, {"notify_self": "mobile_app_me"})

    async def wait(seconds):
        freezer.tick(timedelta(seconds=seconds))
        async_fire_time_changed(hass)
        await hass.async_block_till_done()

    def reminders():
        return [c for c in own if c.data["data"].get("channel") == "Lebensretter Erinnerung"]

    await notify(hass, *ALARM)
    await wait(14 * 60)
    assert not reminders()
    await wait(61)
    assert len(reminders()) == 1
    assert [a["title"] for a in reminders()[0].data["data"]["actions"]] == ["Nicht angenommen", "Einsatz beenden"]
    await wait(15 * 60)
    assert len(reminders()) == 1  # nur einmal
    await press(hass, "button.lebensretter_end_incident")
    await notify(hass, *ALARM, age=1)
    await press(hass, "button.lebensretter_not_accepted")
    await wait(16 * 60)
    assert len(reminders()) == 1  # nach Reaktion keine Erinnerung


async def restart(hass, entry, source=None, person=None):
    """Integration anhalten, die Welt ändern, wieder starten."""
    assert await hass.config_entries.async_unload(entry.entry_id)
    if source:
        await notify(hass, *source[0], age=source[1])
    if person:
        hass.states.async_set("person.alex", person, {"friendly_name": "Alex"})
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_alarm_during_restart_is_caught_up(hass):
    entry = await setup(hass)
    await restart(hass, entry, source=(ALARM, 120))
    state = hass.states.get("binary_sensor.lebensretter_alarm")
    assert state.state == "on"
    assert 110 < (dt_util.utcnow() - state.attributes["seit"]).total_seconds() < 130


async def test_old_or_handled_alarm_stays_quiet_after_restart(hass):
    entry = await setup(hass)
    await restart(hass, entry, source=(ALARM, 900))
    assert get(hass, "binary_sensor.lebensretter_alarm") == "off"
    await notify(hass, *ALARM)
    await press(hass, "button.lebensretter_not_accepted")
    await restart(hass, entry)
    assert get(hass, "binary_sensor.lebensretter_alarm") == "off"


async def test_reappearing_sensor_without_time_is_ignored(hass):
    await setup(hass)
    attrs = {"android.title": ALARM[0], "android.text": ALARM[1]}
    for gone in (lambda: hass.states.async_remove(SRC), lambda: hass.states.async_set(SRC, "unavailable")):
        gone()
        hass.states.async_set(SRC, "x", attrs)
        await hass.async_block_till_done()
        assert get(hass, "binary_sensor.lebensretter_alarm") == "off"


async def test_return_home_during_restart(hass, freezer):
    messages, log = await setup_full(hass)
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    await notify(hass, *ALARM)
    await move(hass, freezer, "not_home", 2)
    freezer.tick(timedelta(minutes=90))  # die normale Dauer ist inzwischen abgelaufen
    await restart(hass, entry, person="home")
    assert get(hass, "binary_sensor.lebensretter_alarm") == "off"
    assert [c.data["message"] for c in messages] == ["Alex ist wieder zu Hause."]
    assert [c.data["description"] for c in log] == ["Ende: heimkehr"]


async def test_leaving_during_restart_still_ends_on_return(hass, freezer):
    messages, log = await setup_full(hass)
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    await notify(hass, *ALARM)
    await restart(hass, entry, person="not_home")
    assert hass.states.get("binary_sensor.lebensretter_alarm").attributes["unterwegs"]
    await move(hass, freezer, "home", 10)
    assert len(messages) == 1 and len(log) == 1


async def test_announced_probe_survives_restart(hass):
    entry = await setup(hass)
    await press(hass, "button.lebensretter_announce_test_alarm")
    await restart(hass, entry, source=(ALARM, 0))
    assert hass.states.get("binary_sensor.lebensretter_alarm").attributes["probealarm"]


async def test_broken_message_does_not_stop_the_incident(hass, monkeypatch, caplog):
    """Scheitert der Text an die Angehörigen, laufen Einsatz, eigene Buttons und Erinnerung trotzdem."""
    own = async_mock_service(hass, "notify", "mobile_app_me")
    family = async_mock_service(hass, "notify", "mobile_app_family")
    monkeypatch.setattr(manager, "MSG_ALARM", "{gibt_es_nicht}")
    await setup(hass, {"notify_self": "mobile_app_me", "notify_services": ["mobile_app_family"], "notify_on_alarm": True})
    await notify(hass, *ALARM)
    assert get(hass, "binary_sensor.lebensretter_alarm") == "on"
    assert not family and len(own) == 1
    assert "konnte nicht erstellt werden" in caplog.text


async def test_broken_phone_does_not_stop_the_others(hass, caplog):
    async def broken(call):
        raise ValueError("kaputt")

    hass.services.async_register("notify", "mobile_app_kaputt", broken)
    family = async_mock_service(hass, "notify", "mobile_app_family")
    phones = [None, "mobile_app_fehlt", "mobile_app_kaputt", "notify.mobile_app_family"]
    await setup(hass, {"notify_services": phones, "notify_on_alarm": True, "person_name": "Alex"})
    await notify(hass, *ALARM)
    assert [c.data["message"] for c in family] == ["Alex wurde zu einer Reanimation alarmiert."]
    assert "mobile_app_kaputt fehlgeschlagen" in caplog.text


def test_message_texts_only_use_known_placeholders():
    texts = {key: value for key, value in vars(const).items() if key.startswith("MSG_")}
    assert len(texts) == 7
    for text in texts.values():
        assert text.strip() and "{" not in text.format(name="Alex")


@pytest.mark.parametrize("lang", ["de", "en"])
def test_every_option_has_a_text(lang):
    """Alles Auswählbare braucht einen Text, in beiden Sprachen der Einstellungen."""
    component = Path(integration.__file__).parent
    texts = json.loads((component / "translations" / f"{lang}.json").read_text(encoding="utf-8"))
    base = json.loads((component / "strings.json").read_text(encoding="utf-8"))

    def keys(node, path=()):
        if isinstance(node, dict):
            return {k for name, child in node.items() for k in keys(child, (*path, name))}
        assert node.strip(), path
        return {path}

    assert keys(texts) == keys(base)
    options = {value for key, value in vars(const).items() if key.startswith("CONF_")}
    steps = texts["options"]["step"]
    assert {field for step in steps.values() for field in step.get("data", {})} == options
    entity = texts["entity"]
    assert set(entity["sensor"]["status"]["state"]) == set(const.STATUSES)
    assert set(entity["event"]["einsatz"]["state_attributes"]["event_type"]["state"]) == set(const.EVENT_TYPES)
