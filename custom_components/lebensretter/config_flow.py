"""Einrichtung über die Oberfläche."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlowWithReload
from homeassistant.core import HomeAssistant, callback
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


def _settings_schema(hass: HomeAssistant) -> vol.Schema:
    phones = sorted(s for s in hass.services.async_services_for_domain("notify") if s.startswith("mobile_app_"))
    return vol.Schema(
        {
            vol.Optional(CONF_PERSON): selector.EntitySelector(selector.EntitySelectorConfig(domain="person")),
            vol.Optional(CONF_NAME): selector.TextSelector(),
            vol.Optional(CONF_NOTIFY_SELF): selector.SelectSelector(
                selector.SelectSelectorConfig(options=phones, custom_value=True)
            ),
            vol.Optional(CONF_NOTIFY, default=[]): selector.SelectSelector(
                selector.SelectSelectorConfig(options=phones, multiple=True, custom_value=True)
            ),
            vol.Required(CONF_NOTIFY_ALARM, default=False): selector.BooleanSelector(),
            vol.Required(CONF_NOTIFY_RETURN, default=True): selector.BooleanSelector(),
            vol.Optional(CONF_CALENDAR): selector.EntitySelector(selector.EntitySelectorConfig(domain="calendar")),
            vol.Required(CONF_DURATION, default=DEFAULT_DURATION): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=5, max=240, step=5, unit_of_measurement="min", mode=selector.NumberSelectorMode.BOX
                )
            ),
            vol.Optional(CONF_PACKAGE): selector.TextSelector(),
        }
    )


def _source_schema() -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(CONF_SOURCE): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="sensor", integration="mobile_app")
            )
        }
    )


def _clean(user_input: dict[str, Any]) -> dict[str, Any]:
    return {**user_input, CONF_DURATION: int(user_input[CONF_DURATION])}


class LebensretterConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1
    _source: str

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            await self.async_set_unique_id(user_input[CONF_SOURCE])
            self._abort_if_unique_id_configured()
            self._source = user_input[CONF_SOURCE]
            return await self.async_step_settings()
        return self.async_show_form(step_id="user", data_schema=_source_schema())

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Anderen Benachrichtigungssensor wählen, etwa nach einem Handywechsel."""
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            source = user_input[CONF_SOURCE]
            other = await self.async_set_unique_id(source)
            if other and other.entry_id != entry.entry_id:
                return self.async_abort(reason="already_configured")
            return self.async_update_reload_and_abort(entry, unique_id=source, data_updates={CONF_SOURCE: source})
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(_source_schema(), entry.data),
        )

    async def async_step_settings(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(
                title="Lebensretter", data={CONF_SOURCE: self._source}, options=_clean(user_input)
            )
        return self.async_show_form(step_id="settings", data_schema=_settings_schema(self.hass))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> LebensretterOptionsFlow:
        return LebensretterOptionsFlow()


class LebensretterOptionsFlow(OptionsFlowWithReload):
    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=_clean(user_input))
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                _settings_schema(self.hass), self.config_entry.options
            ),
        )
