"""Lebensretter: Alarme aus den Benachrichtigungen der App (inoffiziell)."""

from __future__ import annotations

import hashlib
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import CARD_URL, DOMAIN
from .manager import LebensretterManager

PLATFORMS = [Platform.BINARY_SENSOR, Platform.BUTTON, Platform.EVENT, Platform.SENSOR]

type LebensretterConfigEntry = ConfigEntry[LebensretterManager]


CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Die Karte ausliefern und in jedes Dashboard laden."""
    # Ohne Oberfläche (etwa in Tests) gibt es nichts auszuliefern.
    if "frontend" not in hass.config.components or hass.http is None:
        return True
    card = Path(__file__).parent / "frontend" / "lebensretter-card.js"
    await hass.http.async_register_static_paths([StaticPathConfig(CARD_URL, str(card), False)])
    # Der Datei-Hash sorgt dafür, dass Updates ankommen.
    digest = await hass.async_add_executor_job(lambda: hashlib.md5(card.read_bytes()).hexdigest()[:8])
    add_extra_js_url(hass, f"{CARD_URL}?v={digest}")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: LebensretterConfigEntry) -> bool:
    manager = LebensretterManager(hass, entry)
    entry.runtime_data = manager
    # Erst den gespeicherten Stand laden, dann die Entitäten anlegen.
    await manager.async_start()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: LebensretterConfigEntry) -> bool:
    await entry.runtime_data.async_save()
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
