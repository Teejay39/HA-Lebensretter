from datetime import datetime

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import LebensretterConfigEntry
from .const import STATUSES
from .entity import LebensretterEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: LebensretterConfigEntry, add: AddConfigEntryEntitiesCallback
) -> None:
    add([StatusSensor(entry, "status"), LastAlarmSensor(entry, "last_alarm"), CountSensor(entry, "count")])


class StatusSensor(LebensretterEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = STATUSES

    @property
    def native_value(self) -> str:
        return self.manager.status


class LastAlarmSensor(LebensretterEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.TIMESTAMP

    @property
    def native_value(self) -> datetime | None:
        return self.manager.last_alarm


class CountSensor(LebensretterEntity, SensorEntity):
    _attr_state_class = SensorStateClass.TOTAL_INCREASING

    @property
    def native_value(self) -> int:
        return self.manager.count
