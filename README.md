# AquaEL UltraMax BT for Home Assistant

[Slovenský návod](docs/INSTALL.sk.md) · [Screenshots](docs/screenshots.md) · [Download ZIP](https://github.com/maros22/aquael-ultramax-bt/archive/refs/heads/main.zip)

Read and control an **UltraMax BT 2000** canister filter locally over Bluetooth. The custom integration exposes 21 entities. The optional dashboard card puts day and night power, flow patterns, schedules and four feeding timers on one screen. No AquaEL cloud account or permanent phone connection is needed.

**Read-only by default.** Setup, startup and polling only read the filter. Enable writes separately for each filter after checking the readings.

<table>
<tr><td width="48%" valign="top"><img src="docs/screenshots/overview.jpg" alt="Narrow dashboard card with day and night power, a schedule and four feeding timers"></td><td width="52%" valign="top"><img src="docs/screenshots/modes.jpg" alt="Four flow patterns"><br><img src="docs/screenshots/schedule.jpg" alt="Day and night schedule"></td></tr>
</table>

The screenshots are from a live Czech dashboard with an optional local photo. The download includes an original filter icon. [See the other six views](docs/screenshots.md).

## Installation

The integration runs inside Home Assistant Core. The card runs in the browser. Install the integration first. Neither component requires an add-on store.

### 1. Prepare Bluetooth

Set up [Home Assistant Bluetooth](https://www.home-assistant.io/integrations/bluetooth/). Use a local adapter or an [ESPHome Bluetooth proxy](https://esphome.io/components/bluetooth_proxy/) that supports active GATT connections and has a free connection slot. Close the AquaEL phone app during setup. It can hold the Bluetooth connection.

### 2. Install the integration

**With HACS** — Open HACS, choose **⋮ → Custom repositories**, paste the repository URL below and select **Integration**. Add the repository, find **AquaEL UltraMax BT** in HACS, download it and restart Home Assistant Core. [HACS custom repository instructions](https://www.hacs.xyz/docs/faq/custom_repositories/)

```text
https://github.com/maros22/aquael-ultramax-bt
```

**Manual installation** — Download [the repository ZIP](https://github.com/maros22/aquael-ultramax-bt/archive/refs/heads/main.zip) or use **Code → Download ZIP**. Extract it and open the outer folder. Copy just `custom_components/aquael_bt` into the configuration directory containing `configuration.yaml`. Keep the `brand` and `translations` subfolders. The final path should be `/config/custom_components/aquael_bt/manifest.json`. Restart Home Assistant Core once.

Choose one method. The HACS integration download manages the integration folder. Install the optional frontend module separately in step 4.

### 3. Add the filter

1. Open **Settings → Devices & services**. Accept the discovered filter or choose **Add integration → AquaEL UltraMax BT**.
2. Select the Bluetooth address of your filter. If discovery is delayed, you can enter its address manually. It must still be reachable by Home Assistant.
3. Check that the device has 21 available entities. Compare the power, schedule and timer states with your filter before enabling writes. Settings refresh approximately every two minutes.

### 4. Install the dashboard card

1. Download [aquael-card.js](https://raw.githubusercontent.com/maros22/aquael-ultramax-bt/main/www/aquael-bt/aquael-card.js) with **Save As**, or copy `www/aquael-bt/aquael-card.js` from the ZIP. Keep the file extension `.js`.
2. Save it as `/config/www/aquael-bt/aquael-card.js`. If this is your first `www` folder, create it before the Core restart above or restart once afterward. Only put public files here.
3. Open **Settings → Dashboards → ⋮ → Resources → Add resource**. Enable advanced mode in your profile if needed. Set the type to **JavaScript module** and enter `/local/aquael-bt/aquael-card.js?v=1.3.0`. Reload the browser. For YAML-managed resources use the [Home Assistant resource guide](https://developers.home-assistant.io/docs/frontend/custom-ui/registering-resources/).
4. Edit a dashboard and select **Add card → Manual**. Paste the following YAML and save.

```yaml
type: custom:aquael-ultramax-card
```

A single filter with standard entity IDs is detected automatically. Use a single narrow dashboard column for the mobile layout. The [example panel view](examples/view.yaml) is a complete view, separate from the [card-only example](examples/card.yaml).

### Multiple filters and custom names

Add each filter separately under **Settings → Devices & services**. Each Bluetooth address has its own device, 21 entities and control permission. Use one card per filter. Edit each card, select its device and save. Choose a grid or a dashboard with several cards if you want both on the same view. A panel view holds one card.

The picker saves the Home Assistant device ID. It replaces the card’s previous prefix and manual entity mapping. A card pinned to a missing device stays unavailable. It never falls back to another filter. On an existing installation, bind the first card before adding the second device.

As an administrator, tap the pencil below **UltraMax BT 2000** and enter a name such as **Left filter**. Save an empty field to restore the default. This changes the Home Assistant device name for everyone, including other dashboards. The model heading, entity IDs and Bluetooth settings stay the same. Read-only mode still allows an administrator to name a device in Home Assistant.

### Optional settings

Existing YAML configurations with a prefix continue to work. To configure one manually, use the common part of the actual entity IDs. For example, `switch.ultramax_bt_aa_bb_filtration` gives the prefix below. Replace sample IDs with your own. Only add an override for an entity you renamed.

```yaml
type: custom:aquael-ultramax-card
prefix: ultramax_bt_aa_bb
language: en
compact: true
image: /local/aquael-bt/my-filter.jpg
entities:
  filtration: switch.my_filter
```

- Omit `language` or use `auto` to follow the profile. Available languages are English, Slovak, Czech, German, French, Polish and Hungarian (`en`, `sk`, `cs`, `de`, `fr`, `pl`, `hu`). Existing registry names may retain their original language.
- Omit `image` for the built-in icon. For your own photo, use a local JPEG, PNG or WebP under `www` with a simple filename. Files under `/local/` are publicly accessible to anyone able to reach that URL.
- All entities must belong to one device. The card disables editing for incomplete or conflicting data. [All 21 override keys](docs/entities.md)

The dot next to **Bluetooth** is green when Home Assistant has a valid filtration switch state and red when that state or the Home Assistant connection is unavailable. The dot stays green when you stop the pump. It reflects the latest poll, so a Bluetooth outage can take about two minutes to appear.

## Using controls

Open the integration's **Configure** dialog and enable **Allow changes to filter settings** only when ready. This also permits entity actions and automations, including stopping filtration. The switch is off on new installations. Enabling it sends no settings to the filter.

Tap a reading or **Controls**, edit one setting and choose **Save**. The integration checks the current state before writing and reads back the result. If confirmation fails, check the device before retrying. A command can take effect even if the acknowledgement is lost. Stopping filtration on the card needs an extra confirmation. Automations and direct entity actions bypass that dialog. There is no automatic restart of filtration.

| Flow pattern | Automation value | Editable power | Wave period |
| --- | --- | --- | --- |
| Constant flow | `straight` | Day and night | Locked |
| Pulsed flow | `square` | Day and night minimum and maximum | 14–60 s |
| Smooth waves | `sine` | Locked | Locked |
| Intermittent flow | `dashed` | Locked | 14–60 s |

Power settings are percentages, not measured water flow. Power ranges from 50 to 100%. The filter rounds to its internal resolution. FIXED and D&N use the filter's own clock. The integration does not set it. Day and night transitions take 10–20 minutes. Feeding power is 30–50%. Set each feeding time and enable its timer separately. The feeding mode switch enables a setting. Starting an immediate feeding cycle has not been verified.

## Tested scope

This is an independent community project for the **UltraMax BT 2000**. Live checks covered discovery, reading the filter, reconnecting after restart and changing then restoring the time of a disabled feeding timer. The other write paths were exercised with a simulator. Other models, firmware versions and individual proxy setups need field testing. The integration uses Home Assistant's Bluetooth routing.

Two simulated filters with matching address suffixes were tested for independent naming and command routing. Only one physical filter was available. The public tests use synthetic data. They include a simulated Home Assistant environment tested on Core 2026.12.2 and 2026.12.0b7. The test suite also covers unsupported mode combinations, simultaneous timer edits, lost acknowledgements and read-only startup. [Test and build instructions](docs/testing.md)

## Updating and troubleshooting

- Back up your configuration first. Update the integration through the original installation method and restart Core. Replace the card file separately and edit the existing resource URL to change its version suffix. Keep one registered copy.
- If the filter is unavailable, close the phone app, check Bluetooth range and free proxy slots and wait for the next refresh. Avoid simultaneous commands from the phone and Home Assistant.
- If the card is missing, verify the resource URL, file extension and module type, then refresh the page. A dash means an entity is unavailable. Check your prefix and any renamed entities.
- To roll back, restore the previous integration and card files, restore the resource URL and restart Core. Removing the integration does not undo changes made to the filter.
- [Report an issue](https://github.com/maros22/aquael-ultramax-bt/issues) with your filter model, firmware, Core version, adapter or proxy and steps to reproduce. Remove Bluetooth addresses, tokens, private URLs and identifying screenshots.

## Credits and license

Independent project by [maros22](https://github.com/maros22), developed with AI assistance. Unaffiliated with AquaEL or Home Assistant. The [MIT license](LICENSE) covers the project code and original filter illustration. Product names and third-party imagery in the live screenshots belong to their respective owners. The optional photo in the screenshots is from [AquaEL](https://www.aquael.com/products/aquaristics/smart-aquarium/ultramax-bt/). The standalone manufacturer photo is not distributed.
