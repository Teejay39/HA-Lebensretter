from homeassistant.components.button import ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import LebensretterConfigEntry
from .entity import LebensretterEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: LebensretterConfigEntry, add: AddConfigEntryEntitiesCallback
) -> None:
    add([AnnounceButton(entry, "announce_probe"), TestButton(entry, "test"), EndButton(entry, "end"), DismissButton(entry, "dismiss")])


class AnnounceButton(LebensretterEntity, ButtonEntity):
    async def async_press(self) -> None:
        self.manager.async_announce_probe()


class TestButton(LebensretterEntity, ButtonEntity):
    async def async_press(self) -> None:
        self.manager.async_alarm(probe=True)


class EndButton(LebensretterEntity, ButtonEntity):
    async def async_press(self) -> None:
        self.manager.async_end()


class DismissButton(LebensretterEntity, ButtonEntity):
    async def async_press(self) -> None:
        self.manager.async_dismiss()
