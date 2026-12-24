"""Einrichtung und Einstellungsmenü."""

import json
from pathlib import Path

import pytest
from homeassistant.config_entries import ConfigEntryState
from pytest_homeassistant_custom_component.common import MockConfigEntry

import custom_components.lebensretter as integration
from custom_components.lebensretter.const import DOMAIN

SRC, NEW = "sensor.phone_last_notification", "sensor.new_phone"
CATEGORIES = ["general", "notifications", "detection", "incident"]
MENU = [*CATEGORIES, "finish"]
OPTIONS = {
    "person": "person.alex",
    "person_name": "Alex",
    "notify_self": "mobile_app_me",
    "notify_services": ["mobile_app_partner", "mobile_app_kind"],
    "notify_on_alarm": True,
    "notify_on_return": False,
    "package": "app.test",
    "duration_minutes": 45,
    "calendar": "calendar.log",
}


@pytest.fixture(autouse=True)
def auto(enable_custom_integrations):
    yield


@pytest.fixture
async def entry(hass):
    hass.states.async_set(SRC, "unknown")
    hass.states.async_set(NEW, "unknown")
    entry = MockConfigEntry(
        domain=DOMAIN, title="Lebensretter", unique_id=SRC, data={"source_entity": SRC}, options=OPTIONS
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def open_step(hass, entry, step):
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] == "menu"
    assert result["menu_options"] == MENU
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": step})
    assert result["type"] == "form"
    return result


async def save(hass, result, values):
    result = await hass.config_entries.options.async_configure(result["flow_id"], values)
    await hass.async_block_till_done()
    return result


def shown(result):
    """Vorbelegte Werte des Formulars."""
    return {
        str(key): key.description["suggested_value"] if key.description else key.default()
        for key in result["data_schema"].schema
    }


async def test_setup_only_asks_for_the_sensor(hass):
    hass.states.async_set(SRC, "unknown")
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert [str(key) for key in result["data_schema"].schema] == ["source_entity"]
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"source_entity": SRC})
    await hass.async_block_till_done()
    assert result["type"] == "create_entry"
    assert result["data"] == {"source_entity": SRC} and result["options"] == {}
    assert hass.states.get("binary_sensor.lebensretter_alarm").state == "off"

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"source_entity": SRC})
    assert result["reason"] == "already_configured"


@pytest.mark.parametrize("step", CATEGORIES)
async def test_saving_unchanged_keeps_every_setting(hass, entry, step):
    """Auch bestehende Installationen: jede Kategorie zeigt die gespeicherten Werte und verliert keine anderen."""
    result = await open_step(hass, entry, step)
    result = await save(hass, result, shown(result))
    assert result["type"] == "menu"
    assert dict(entry.options) == OPTIONS
    assert dict(entry.data) == {"source_entity": SRC}


@pytest.mark.parametrize(
    ("step", "values", "cleared"),
    [
        ("general", {}, {"person", "person_name"}),
        ("notifications", {"notify_on_alarm": True, "notify_on_return": False, "notify_services": []}, {"notify_self"}),
        ("detection", {"source_entity": SRC}, {"package"}),
        ("incident", {"duration_minutes": 45}, {"calendar"}),
    ],
)
async def test_optional_fields_can_be_cleared(hass, entry, step, values, cleared):
    await save(hass, await open_step(hass, entry, step), values)
    assert set(OPTIONS) - set(entry.options) == cleared


async def test_several_relatives(hass, entry):
    values = {"notify_on_alarm": True, "notify_on_return": True, "notify_services": ["mobile_app_a", "mobile_app_b"]}
    await save(hass, await open_step(hass, entry, "notifications"), values)
    assert entry.options["notify_services"] == ["mobile_app_a", "mobile_app_b"]


@pytest.mark.parametrize("package", ["app.test", "app.other"])
async def test_changing_the_sensor_reloads_once(hass, entry, package):
    manager, reloads = entry.runtime_data, []
    entry.async_on_unload(lambda: reloads.append(1))
    await save(hass, await open_step(hass, entry, "detection"), {"source_entity": NEW, "package": package})
    assert entry.data["source_entity"] == entry.unique_id == NEW
    assert dict(entry.options) == {**OPTIONS, "package": package}
    assert reloads == [1] and entry.runtime_data is not manager


async def test_sensor_of_another_entry_is_refused(hass, entry):
    MockConfigEntry(domain=DOMAIN, unique_id=NEW, data={"source_entity": NEW}).add_to_hass(hass)
    result = await save(hass, await open_step(hass, entry, "detection"), {"source_entity": NEW})
    assert result["errors"] == {"source_entity": "already_configured"}
    assert entry.data["source_entity"] == SRC and dict(entry.options) == OPTIONS


@pytest.mark.parametrize("file", ["strings.json", "translations/de.json", "translations/en.json"])
async def test_every_field_has_a_text(hass, entry, file):
    texts = json.loads((Path(integration.__file__).parent / file).read_text(encoding="utf-8"))["options"]
    assert list(texts["step"]["init"]["menu_options"]) == MENU
    assert "already_configured" in texts["error"]
    for step in CATEGORIES:
        assert set(shown(await open_step(hass, entry, step))) == set(texts["step"][step]["data"])


async def test_several_categories_in_one_dialog(hass, entry):
    """Nach jeder Kategorie zurück ins Menü. Ein laufender Einsatz übersteht das Neuladen dabei."""
    alarm = "binary_sensor.lebensretter_alarm"
    await hass.services.async_call("button", "press", {"entity_id": "button.lebensretter_trigger_test"}, blocking=True)
    await hass.async_block_till_done()
    before = hass.states.get(alarm)
    assert before.state == "on"
    manager = entry.runtime_data

    result = await save(hass, await open_step(hass, entry, "general"), {"person_name": "Lex"})
    assert result["type"] == "menu" and result["menu_options"] == MENU
    expected = {key: value for key, value in OPTIONS.items() if key != "person"} | {"person_name": "Lex"}
    # Schon gespeichert und übernommen, auch wenn der Dialog jetzt mit dem X geschlossen wird
    assert dict(entry.options) == expected
    assert entry.state is ConfigEntryState.LOADED and entry.runtime_data is not manager
    after = hass.states.get(alarm)
    assert after.state == "on" and after.attributes["seit"] == before.attributes["seit"]

    await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": "incident"})
    result = await save(hass, result, {"duration_minutes": 30})
    assert result["type"] == "menu"
    result = await save(hass, result, {"next_step_id": "finish"})
    assert result["type"] == "create_entry"
    del expected["calendar"]
    assert dict(entry.options) == {**expected, "duration_minutes": 30}
    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get(alarm).state == "on"
