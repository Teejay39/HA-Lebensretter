"""Lebensretter: Alarme aus den Benachrichtigungen der App (inoffiziell)."""

from __future__ import annotations

import hashlib
from pathlib import Path
from urllib.parse import quote

from aiohttp import web
import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import HomeAssistantView, StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.typing import ConfigType

from .const import CARD_URL, DOMAIN, FRONTEND_VERSION, LOADER_URL
from .manager import LebensretterManager

PLATFORMS = [Platform.BINARY_SENSOR, Platform.BUTTON, Platform.EVENT, Platform.SENSOR]

type LebensretterConfigEntry = ConfigEntry[LebensretterManager]


CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

# Steht direkt in der Startseite. Lädt jemand die Seite, während Home Assistant noch startet, gibt es den Lader noch
# nicht. Ein gescheiterter Import wird nicht wiederholt, also versuchen wir es selbst alle 5 s. Die neue Adresse je
# Versuch ist nötig, weil der Browser sich den Fehlschlag sonst merkt. Kodiert, damit die Startseite heil bleibt.
RETRY_LOADER = "data:text/javascript," + quote(
    f"const load = (n) => import(`${{location.origin}}{LOADER_URL}?n=${{n}}`)"
    ".catch(() => setTimeout(load, 5000, n + 1)); load(0);",
    safe="",
)


class CardLoaderView(HomeAssistantView):
    """Winziges Skript mit fester Adresse, das immer die aktuelle Karte lädt.

    Home Assistant merkt sich im Browser die Startseite samt der eingetragenen Skript-Adressen.
    Stünde dort die Karte mit Versionsstempel, käme nach einem Update erst einmal wieder die alte.
    """

    url = LOADER_URL
    name = "api:lebensretter:card"
    requires_auth = False  # Skripte lädt der Browser ohne Anmeldung (wie die Karte selbst)

    def __init__(self, card_url: str) -> None:
        self._body = f'import "{card_url}";\n'

    async def get(self, request: web.Request) -> web.Response:
        return web.Response(text=self._body, content_type="text/javascript", headers={"Cache-Control": "no-store"})


@websocket_api.websocket_command({vol.Required("type"): "lebensretter/version"})
@callback
def ws_version(hass: HomeAssistant, connection, msg) -> None:
    """Damit erkennt eine offene Seite nach einem Neustart, dass es eine neue Karte gibt."""
    connection.send_result(msg["id"], {"version": FRONTEND_VERSION})


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Die Karte ausliefern und in jedes Dashboard laden."""
    # Ohne Oberfläche (etwa in Tests) gibt es nichts auszuliefern.
    if "frontend" not in hass.config.components or hass.http is None:
        return True
    card = Path(__file__).parent / "frontend" / "lebensretter-card.js"
    await hass.http.async_register_static_paths([StaticPathConfig(CARD_URL, str(card), False)])
    # Eingetragen wird nur der Lader. Er verweist auf die Karte mit Datei-Hash, also immer auf die neue Datei.
    digest = await hass.async_add_executor_job(lambda: hashlib.md5(card.read_bytes(), usedforsecurity=False).hexdigest()[:8])
    hass.http.register_view(CardLoaderView(f"{CARD_URL}?v={FRONTEND_VERSION}-{digest}"))
    add_extra_js_url(hass, RETRY_LOADER)
    websocket_api.async_register_command(hass, ws_version)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: LebensretterConfigEntry) -> bool:
    manager = LebensretterManager(hass, entry)
    entry.runtime_data = manager
    # Erst den gespeicherten Stand laden, dann die Entitäten anlegen.
    await manager.async_start()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    # Nach den Entitäten und erst nach dem Start: Dann bekommen auch Automationen den nachgeholten Alarm mit.
    entry.async_on_unload(async_at_started(hass, manager.async_catch_up))
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: LebensretterConfigEntry) -> None:
    """Geänderte Einstellungen übernehmen. Ein laufender Einsatz wird beim Entladen gesichert."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: LebensretterConfigEntry) -> bool:
    await entry.runtime_data.async_save()
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
