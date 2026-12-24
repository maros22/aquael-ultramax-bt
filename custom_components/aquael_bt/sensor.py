"""Read-only measurements and settings for Flow Heater BT."""

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import UnitOfPower, UnitOfTemperature, UnitOfTime

from . import HEATER_CONTROL
from .entity import AquaEntity
from .heater import SENSORS


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(HeaterSensor(entry.runtime_data, key) for key in SENSORS)


class HeaterSensor(AquaEntity, SensorEntity):
    def __init__(self, coordinator, key):
        super().__init__(coordinator, key)
        if key in (
            "water_temperature",
            "heater_day",
            "heater_night",
            "heater_calibration",
        ):
            self._attr_device_class = (
                SensorDeviceClass.TEMPERATURE_DELTA
                if key == "heater_calibration"
                else SensorDeviceClass.TEMPERATURE
            )
            self._attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
            self._attr_suggested_display_precision = (
                2 if key == "water_temperature" else 1
            )
            if key == "water_temperature":
                self._attr_state_class = SensorStateClass.MEASUREMENT
        elif key == "heater_limit":
            self._attr_device_class = SensorDeviceClass.POWER
            self._attr_native_unit_of_measurement = UnitOfPower.WATT
        elif key == "heater_transition":
            self._attr_device_class = SensorDeviceClass.DURATION
            self._attr_native_unit_of_measurement = UnitOfTime.MINUTES
        elif key == "heater_mode":
            self._attr_device_class = SensorDeviceClass.ENUM
            self._attr_options = ["fixed", "day_night"]
        elif key in ("heater_start", "heater_end"):
            self._attr_icon = "mdi:clock-outline"
        else:
            self._attr_icon = "mdi:thermometer"

    @property
    def native_value(self):
        return self.coordinator.data[self.key]

    @property
    def extra_state_attributes(self):
        if self.key == "heater_mode":
            return {
                "heater_control": self.coordinator.config_entry.options.get(
                    HEATER_CONTROL
                )
                is True
            }
        return None
