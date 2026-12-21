from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import LebensretterConfigEntry
from .const import EVENT_END, EVENT_TYPES
from .entity import LebensretterEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: LebensretterConfigEntry, add: AddConfigEntryEntitiesCallback
) -> None:
    add([EinsatzEvent(entry, "einsatz")])


class EinsatzEvent(LebensretterEntity, EventEntity):
    _attr_event_types = EVENT_TYPES

    @callback
    def _handle_update(self, event_type: str | None) -> None:
        if event_type:
            self._trigger_event(
                event_type, {"grund": self.manager.end_reason} if event_type == EVENT_END else None
            )
            self.async_write_ha_state()
