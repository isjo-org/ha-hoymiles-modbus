from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import HotHoymilesCoordinator
@dataclass(frozen=True)
class RegisterDescription:
    key: str
    name: str
    unit: str | None
    description: str | None
    address: int


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: HotHoymilesCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities: list[HotHoymilesRegisterSensor] = []
    for reg in coordinator.registers:
        entities.append(
            HotHoymilesRegisterSensor(
                coordinator,
                entry,
                RegisterDescription(
                    key=reg["key"],
                    name=reg["name"],
                    unit=reg.get("unit"),
                    description=reg.get("description"),
                    address=reg["address"],
                ),
            )
        )

    async_add_entities(entities)


class HotHoymilesRegisterSensor(CoordinatorEntity[HotHoymilesCoordinator], SensorEntity):
    _attr_should_poll = False

    def __init__(
        self,
        coordinator: HotHoymilesCoordinator,
        entry: ConfigEntry,
        description: RegisterDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entry = entry
        self.entity_description = description
        self._attr_name = f"{entry.title} {description.name}"
        self._attr_unique_id = f"{entry.entry_id}_{description.address}_{description.key}"
        self._attr_native_unit_of_measurement = _map_unit(description.unit)

    @property
    def native_value(self) -> Any:
        return self.coordinator.data.get(self.entity_description.key)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        attrs: dict[str, Any] = {}
        if self.entity_description.description:
            attrs["description"] = self.entity_description.description
        attrs["register_address"] = self.entity_description.address
        return attrs

    @property
    def device_info(self) -> dict[str, Any]:
        return {
            "identifiers": {(DOMAIN, self.entry.entry_id)},
            "name": self.entry.title,
            "manufacturer": "Hoymiles",
            "model": self.entry.data.get("model") or self.entry.options.get("model") or "Energy Storage",
        }


def _map_unit(unit: str | None) -> str | None:
    if unit is None:
        return None
    unit_map = {
        "V": "V",
        "A": "A",
        "W": "W",
        "kW": "kW",
        "VA": "VA",
        "Var": "var",
        "kVar": "kvar",
        "Hz": "Hz",
        "%": "%",
        "kWh": "kWh",
        "min": "min",
        "h": "h",
        "s": "s",
        "r/min": "rpm",
    }
    return unit_map.get(unit, unit)
