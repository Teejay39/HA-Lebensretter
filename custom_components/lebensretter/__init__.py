"""Lebensretter: Alarme aus den Benachrichtigungen der App (inoffiziell)."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .manager import LebensretterManager

PLATFORMS = [Platform.BINARY_SENSOR, Platform.BUTTON, Platform.EVENT, Platform.SENSOR]

type LebensretterConfigEntry = ConfigEntry[LebensretterManager]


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
