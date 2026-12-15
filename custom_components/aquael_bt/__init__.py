"""AquaEL UltraMax BT local integration."""

DOMAIN = "aquael_bt"
CONTROL = "allow_control"
PLATFORMS = ("switch", "select", "number", "time")


async def async_setup_entry(hass, entry):
    from .coordinator import AquaCoordinator

    coordinator = AquaCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    if await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        await entry.runtime_data.device.close()
        return True
    return False
