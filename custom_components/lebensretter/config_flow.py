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
        schema = vol.Schema(
            {
                vol.Required(CONF_SOURCE): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor", integration="mobile_app")
                )
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)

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
