from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import LebensretterConfigEntry
from .const import STATUS_IDLE, STATUS_ON_SCENE
from .entity import LebensretterEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: LebensretterConfigEntry, add: AddConfigEntryEntitiesCallback
) -> None:
    add([AlarmSensor(entry, "alarm")])


class AlarmSensor(LebensretterEntity, BinarySensorEntity):
    @property
    def is_on(self) -> bool:
        return self.manager.status != STATUS_IDLE

    @property
    def extra_state_attributes(self) -> dict:
        return {
            "probealarm": self.manager.probe,
            "seit": self.manager.started_at,
            "endet_um": self.manager.ends_at,
            "unterwegs": self.manager.left_at is not None,
            "vor_ort": self.manager.status == STATUS_ON_SCENE,
            "name": self.manager.name,
            "user_id": self.manager.user_id,
        }
