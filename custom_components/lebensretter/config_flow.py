"""Einrichtung über die Oberfläche."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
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
)


def _source_field(default: Any = vol.UNDEFINED) -> dict[vol.Marker, Any]:
    return {
        vol.Required(CONF_SOURCE, default=default): selector.EntitySelector(
            selector.EntitySelectorConfig(domain="sensor", integration="mobile_app")
        )
    }


class LebensretterConfigFlow(ConfigFlow, domain=DOMAIN):
    """Fragt nur den Sensor ab. Alles andere ist freiwillig und steht unter „Konfigurieren“."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            await self.async_set_unique_id(user_input[CONF_SOURCE])
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title="Lebensretter", data=user_input)
        return self.async_show_form(step_id="user", data_schema=vol.Schema(_source_field()))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> LebensretterOptionsFlow:
        return LebensretterOptionsFlow()


class LebensretterOptionsFlow(OptionsFlow):
    """Menü mit Kategorien: erst Allgemein und Benachrichtigungen (wie bei allen Integrationen), dann das Eigene."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return self.async_show_menu(
            step_id="init", menu_options=["general", "notifications", "detection", "incident", "finish"]
        )

    def _show(self, step_id: str, schema: vol.Schema, errors: dict[str, str] | None = None) -> ConfigFlowResult:
        return self.async_show_form(
            step_id=step_id,
            data_schema=self.add_suggested_values_to_schema(schema, self.config_entry.options),
            errors=errors,
        )

    async def _save(self, schema: vol.Schema, user_input: dict[str, Any], **changes: Any) -> ConfigFlowResult:
        """Sofort speichern und zurück ins Menü. Das Neuladen übernimmt der Update-Listener in __init__.py.

        Nur die Werte dieser Kategorie ändern sich. Geleerte Felder schickt Home Assistant nicht mit, sie entfallen.
        """
        others = {key: value for key, value in self.config_entry.options.items() if key not in schema.schema}
        self.hass.config_entries.async_update_entry(self.config_entry, options={**others, **user_input}, **changes)
        return await self.async_step_init()

    async def async_step_finish(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Dialog schließen. Gespeichert ist schon alles, auch wenn man ihn stattdessen mit dem X schließt."""
        return self.async_create_entry(data=dict(self.config_entry.options))

    async def async_step_general(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        schema = vol.Schema(
            {
                vol.Optional(CONF_PERSON): selector.EntitySelector(selector.EntitySelectorConfig(domain="person")),
                vol.Optional(CONF_NAME): selector.TextSelector(),
            }
        )
        if user_input is not None:
            return await self._save(schema, user_input)
        return self._show("general", schema)

    async def async_step_notifications(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        services = self.hass.services.async_services_for_domain("notify")
        phones = sorted(name for name in services if name.startswith("mobile_app_"))
        schema = vol.Schema(
            {
                vol.Optional(CONF_NOTIFY_SELF): selector.SelectSelector(
                    selector.SelectSelectorConfig(options=phones, custom_value=True)
                ),
                vol.Optional(CONF_NOTIFY, default=[]): selector.SelectSelector(
                    selector.SelectSelectorConfig(options=phones, multiple=True, custom_value=True)
                ),
                vol.Required(CONF_NOTIFY_ALARM, default=False): selector.BooleanSelector(),
                vol.Required(CONF_NOTIFY_RETURN, default=True): selector.BooleanSelector(),
            }
        )
        if user_input is not None:
            return await self._save(schema, user_input)
        return self._show("notifications", schema)

    async def async_step_detection(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        entry = self.config_entry
        schema = vol.Schema(
            {**_source_field(entry.data[CONF_SOURCE]), vol.Optional(CONF_PACKAGE): selector.TextSelector()}
        )
        errors: dict[str, str] = {}
        if user_input is not None:
            source = user_input.pop(CONF_SOURCE)
            others = (e for e in self.hass.config_entries.async_entries(DOMAIN) if e.entry_id != entry.entry_id)
            if any(other.data[CONF_SOURCE] == source for other in others):
                errors[CONF_SOURCE] = "already_configured"
            else:
                data = {**entry.data, CONF_SOURCE: source}
                return await self._save(schema, user_input, data=data, unique_id=source)
        return self._show("detection", schema, errors)

    async def async_step_incident(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        schema = vol.Schema(
            {
                vol.Required(CONF_DURATION, default=DEFAULT_DURATION): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=5, max=240, step=5, unit_of_measurement="min", mode=selector.NumberSelectorMode.BOX
                    )
                ),
                vol.Optional(CONF_CALENDAR): selector.EntitySelector(selector.EntitySelectorConfig(domain="calendar")),
            }
        )
        if user_input is not None:
            changes = {**user_input, CONF_DURATION: int(user_input[CONF_DURATION])}
            return await self._save(schema, changes)
        return self._show("incident", schema)
