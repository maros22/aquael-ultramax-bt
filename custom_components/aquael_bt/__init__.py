"""AquaEL BT local integration."""

DOMAIN = "aquael_bt"
CONTROL = "allow_control"
PLATFORMS = ("switch", "select", "number", "time")


HEATER_CONTROL = "allow_heater_control"
HEATER = "flow_heater"


def is_heater(entry):
    return entry.data.get("kind") == HEATER


def platforms(entry):
    if not is_heater(entry):
        return PLATFORMS
    return ("sensor", "binary_sensor") + (
        PLATFORMS if entry.options.get(HEATER_CONTROL) is True else ()
    )


async def async_setup_entry(hass, entry):
    from .coordinator import AquaCoordinator

    coordinator = AquaCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    coordinator.platforms = platforms(entry)
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, platforms(entry))
    return True


async def async_unload_entry(hass, entry):
    if await hass.config_entries.async_unload_platforms(
        entry, entry.runtime_data.platforms
    ):
        await entry.runtime_data.device.close()
        return True
    return False
