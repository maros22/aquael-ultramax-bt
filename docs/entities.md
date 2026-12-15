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

See [mode-specific limits](../README.md#using-controls) before changing power or period. For pulsed flow, keep the minimum at or below the maximum for both day and night.
