# Entity reference

The first column gives the key under the card’s optional `entities` mapping. Use the actual entity ID from Home Assistant for its value. Entity names and IDs can vary by installation language. Select options below are the underlying values for automations.

| Card key | Domain | Setting | Accepted values |
| --- | --- | --- | --- |
| `filtration` | `switch` | Filtration | `on` or `off` |
| `feeding_enabled` | `switch` | Feeding mode | `on` or `off` |
| `timer_1` | `switch` | Feeding timer 1 | `on` or `off` |
| `timer_2` | `switch` | Feeding timer 2 | `on` or `off` |
| `timer_3` | `switch` | Feeding timer 3 | `on` or `off` |
| `timer_4` | `switch` | Feeding timer 4 | `on` or `off` |
| `sunrise_start` | `time` | Day start | `HH:MM:SS` on the filter clock |
| `sunset_end` | `time` | Day end | `HH:MM:SS` on the filter clock |
| `time_1` | `time` | Feeding time 1 | `HH:MM:SS` on the filter clock |
| `time_2` | `time` | Feeding time 2 | `HH:MM:SS` on the filter clock |
| `time_3` | `time` | Feeding time 3 | `HH:MM:SS` on the filter clock |
| `time_4` | `time` | Feeding time 4 | `HH:MM:SS` on the filter clock |
| `day_max` | `number` | Day power / maximum | 50–100% |
| `day_min` | `number` | Day minimum | 50–100% |
| `night_max` | `number` | Night power / maximum | 50–100% |
| `night_min` | `number` | Night minimum | 50–100% |
| `wave_period` | `number` | Wave period | 14–60 s |
| `transition` | `number` | Transition duration | 10–20 min |
| `feeding_power` | `number` | Feeding power | 30–50% |
| `wave_mode` | `select` | Flow pattern | `straight`, `square`, `sine`, `dashed` |
| `day_night` | `select` | Day schedule | `fixed`, `day_night` |

Each timer has two independent settings. For example, set `time_4` to change the fourth time and `timer_4` to enable it. Editing the time alone leaves the timer switch unchanged.

See [mode-specific limits](#filter-controls) before changing power or period. For pulsed flow, keep the minimum at or below the maximum for both day and night.

## Filter controls

Constant flow allows day and night power. Pulsed flow adds minimum power and wave period. Smooth waves lock power and period. Intermittent flow allows the period only. The Bluetooth indicator shows availability independently of the pump switch.

## Flow Heater BT

The heater has 13 read-only entities, including water temperature. Enabling control adds 12 separate entities. Find them under your heater in Home Assistant. The card matches them by device ID.

| Domain | Settings |
| --- | --- |
| `switch` | Heating enabled, heating alarm, sound |
| `number` | Day and night temperature (19–33 °C), power limit (50–500 W in 50 W steps), transition (15–180 min in 15 min steps), calibration (0 or +0.1 °C) |
| `select` | Mode (`fixed`, `day_night`), display unit (`°C`, `°F`) |
| `time` | Day start and end, whole minutes within the same day |

Night temperature and schedule require D&N. Allow time for both transitions. Heater setpoints use °C regardless of the display unit. The power limit sets a ceiling on heating power.

## Card options

Use `device_id` and `heater_device_id` from the visual editor. Set `heater_device_id: none` to hide the heater or `heater_only: true` for a standalone heater. A custom `image` must be a local JPEG, PNG or WebP under `/local/`. The card follows your profile language or accepts `language` set to `en`, `sk`, `cs`, `de`, `fr`, `pl` or `hu`.
