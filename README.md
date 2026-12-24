# AquaEL BT for Home Assistant

Control an **UltraMax BT 2000** filter, a **Flow Heater BT**, or both over local Bluetooth. Use a Home Assistant Bluetooth adapter or an ESPHome Bluetooth proxy with an available active connection.

[Card 1.5.1](https://github.com/maros22/aquael-ultramax-bt/releases/tag/card-v1.5.1) · [Integration 0.5.0](https://github.com/maros22/aquael-ultramax-bt/releases/tag/v0.5.0) · [Slovenský návod](docs/INSTALL.sk.md) · [Screenshots](docs/screenshots.md)

| Filter and heater | Tap the temperature to expand |
| --- | --- |
| ![Combined dashboard with flow, temperature and feeding timers](docs/screenshots/combined.jpg) | ![Water temperature history, day and night targets and heating schedule](docs/screenshots/heater.jpg) |

- **Filter** — four flow patterns, day and night power, schedule and four feeding timers.
- **Heater** — water temperature, six-hour history, FIXED or D&N, power limit, schedule, alarm and sound.
- **Multiple devices** — choose the filter and heater in the card editor. Without a heater the card shows only the filter.

## Installation

1. Download [aquael-ultramax-bt-0.5.0-card-1.5.1.zip](https://github.com/maros22/aquael-ultramax-bt/releases/download/card-v1.5.1/aquael-ultramax-bt-0.5.0-card-1.5.1.zip). Merge its `custom_components` and `www` folders into the folder containing `configuration.yaml`. Keep your other files. Restart Home Assistant Core.
2. Close the AquaEL phone app. In **Settings → Devices & services**, accept discovery or choose **Add integration → AquaEL BT**. Add each device separately.
3. In **Settings → Dashboards → ⋮ → Resources**, register `/local/aquael-bt/aquael-card.js?v=1.5.1` as a **JavaScript module**. Enable advanced mode in your profile if Resources is missing. Refresh the browser.
4. Choose **Edit dashboard → Add card → Manual** and paste the YAML below.

```yaml
type: custom:aquael-ultramax-card
compact: true
```

**HACS alternative** — Add `https://github.com/maros22/aquael-ultramax-bt` as a custom **Integration** repository. Download the integration through HACS and unpack the [card ZIP](https://github.com/maros22/aquael-ultramax-bt/releases/download/card-v1.5.1/aquael-card-1.5.1.zip) into the configuration folder. Restart Core and follow steps 2–4.

**Updating from card 1.5.0** — With integration 0.5.0 installed, extract just the [card ZIP](https://github.com/maros22/aquael-ultramax-bt/releases/download/card-v1.5.1/aquael-card-1.5.1.zip) into the configuration folder. Edit the existing resource URL as in step 3 and refresh the browser. No Core restart or YAML changes are needed.

## Using controls

New devices start **read-only**. Check the readings, then select **Configure** for the device in **AquaEL BT** and allow changes. This also enables automations. Startup and polling never write settings.

Tap the temperature row, then **Heater controls**. Choose a setting, change its value and tap **Save**. The card shows **Saved** after reading the change back from the device. Check water flow before enabling heating. If a change cannot be verified, check the device before retrying.

[Heater settings](docs/entities.md#flow-heater-bt) · [Entity reference](docs/entities.md) · [Tests](docs/testing.md) · [MIT license](LICENSE)
