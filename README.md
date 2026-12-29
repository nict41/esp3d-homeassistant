# ESP3D for Home Assistant

Monitor and control a Marlin 3D printer from Home Assistant, through ESP3D or
any other serial-to-Wi-Fi adapter.

> [!NOTE]
> This is a fork of [dbuezas/esp3d-homeassistant](https://github.com/dbuezas/esp3d-homeassistant)
> by David Buezas, who wrote the integration. [What this fork adds](#what-this-fork-adds)
> lists the differences.

<img width="200" alt="Movement and temperature control card" src="https://github.com/dbuezas/esp3d-homeassistant/assets/777196/ccb69055-0e8b-41cd-bbea-6f7d19376f05">
<img width="400" alt="3D view of the bed mesh and print path" src="https://github.com/dbuezas/esp3d-homeassistant/assets/777196/b614e39b-cb4f-47c1-9ac5-994e5acee072">
<img width="200" alt="G-code, file and status card" src="https://github.com/dbuezas/esp3d-homeassistant/assets/777196/f019ab7f-a9ea-4cdb-80f2-0e4ced05e15c">

## What this fork adds

- **Print progress and time left** from Marlin's `M73` reports, for prints that
  run from a touchscreen or a host rather than the SD card. See
  [Print progress and remaining time](#print-progress-and-remaining-time).
- **Pause detection**, for example when filament runs out:
  `binary_sensor.<device>_print_paused` and `sensor.<device>_pause_reason`. See
  [Pause detection](#pause-detection).
- An icon for the integration.

## Requirements

- Home Assistant 2024.1.1 or later
- A printer running Marlin firmware
- A serial-to-Wi-Fi adapter, such as ESP3D with telnet enabled

For automatic updates, the firmware needs these Marlin features:

| Feature | Needed for |
|---|---|
| `AUTO_REPORT_TEMPERATURES` | Temperatures |
| `AUTO_REPORT_POSITION` | Position |
| `AUTO_REPORT_SD_STATUS` | Progress of prints from the SD card |
| `M73_REPORT` | Progress and time left of prints from a touchscreen or host |

## Installation

This fork and the original use the same folder and domain (`esp3d`), so install
only one of them.

### HACS (recommended)

1. In [HACS](https://hacs.xyz/), open the **⋮** menu and choose **Custom repositories**.
2. Add `https://github.com/nict41/esp3d-homeassistant` with type **Integration**.
3. Find **esp3d** in the list, click **Download** and restart Home Assistant.

### Manual

1. Copy the `custom_components/esp3d` folder from this repository into
   `config/custom_components` in your Home Assistant installation.
2. Restart Home Assistant.

## Configuration

1. Go to **Settings > Devices & services** and click **Add integration**.
2. Search for **esp3d**, then enter a name, the adapter's address and its telnet
   port (23 by default).

## Print progress and remaining time

Two sources are supported and can be used together:

| Source | Marlin feature | How it works |
|--------|---------------|--------------|
| SD card | `AUTO_REPORT_SD_STATUS` | Enable the *Fetch print status* switch to poll `M27`. Progress is derived from bytes read vs file size. |
| TFT / host printing | `M73_REPORT` | No polling needed. Marlin echoes `echo: M73 Progress: X%; Time left: Xm;` to serial at each layer change when the slicer sends an `M73` command. The integration parses this automatically and exposes `sensor.<device>_print_progress` (%) and `sensor.<device>_remaining` (minutes). |

When both are active, M73 data takes priority for the progress sensor.

## Pause detection

`binary_sensor.<device>_print_paused` uses Marlin's `HOST_KEEPALIVE_FEATURE`
messages, which are on by default. For filament runout, the firmware also needs
the settings that make a sensor pause the print: `ADVANCED_PAUSE_FEATURE`,
`FILAMENT_RUNOUT_SENSOR` and `FILAMENT_RUNOUT_SCRIPT "M600"`.

`sensor.<device>_pause_reason` is filled in only if the firmware has
`HOST_ACTION_COMMANDS` enabled, which is common with touchscreens. Otherwise it
stays empty, and the paused sensor still works.

Messages vary a little between Marlin versions, so test this before relying on
it: turn on debug logging, pull out the filament during a print, and check the
`Received:` lines in the log.

```yaml
logger:
  logs:
    custom_components.esp3d: debug
```

## Sending G-code

The `esp3d.send_gcode` action sends one or more commands to the printer:

```yaml
action: esp3d.send_gcode
target:
  device_id: YOUR_DEVICE_ID
data:
  gcode: |
    M104 S200
    M140 S50
```

## Examples

Ready-made cards and automations are in [`examples/`](examples). Copy one, then
replace `YOUR_DEVICE_ID` and `my_printer` with your own. The device ID is in the
address bar when you open the printer under **Settings > Devices & services**.

| Example | Needs |
|---|---|
| [Movement and temperature controls](examples/controls-card.yaml) | [card-mod](https://github.com/thomasloven/lovelace-card-mod) (optional) |
| [G-code, file and status controls](examples/status-card.yaml) | [card-mod](https://github.com/thomasloven/lovelace-card-mod) (optional) |
| [Bed mesh and print path in 3D](examples/bed-mesh-card.yaml) | [plotly-graph-card](https://github.com/dbuezas/lovelace-plotly-graph-card) |
| [Spoken alert when a print finishes](examples/notify-print-finished.yaml) | Home Assistant app on Android |
| [Progress notification](examples/notify-progress.yaml) | Home Assistant app |
| [Print paused notification](examples/notify-print-paused.yaml) | Home Assistant app |
| [Android status widget](examples/android-widget.jinja) | A [template widget](https://companion.home-assistant.io/docs/integrations/android-widgets/#template) |

<img width="400" alt="The Android widget, showing progress, time remaining and finish time" src="https://github.com/user-attachments/assets/bdce2a62-4312-49d0-940f-e3a3aebcc088">

## Troubleshooting

**Temperatures or position don't update.** Check that the *Fetch temperatures* or
*Fetch positions* switch is on, and that the firmware has the matching feature
from [Requirements](#requirements).

**There is no progress for a print from the SD card.** Turn on the *Fetch print
status* switch.

**There is no time left.** It comes only from `M73` commands, so your slicer has
to add them to the G-code and the firmware needs `M73_REPORT`.

## Updating and removing

HACS shows new versions of this repository under **Settings**. After an update,
restart Home Assistant.

To remove the integration, delete the printer under **Settings > Devices &
services > ESP3D**, remove the download in HACS (or delete
`custom_components/esp3d`), then restart Home Assistant.

## Support

For a problem that also happens with the original integration, use the
[original project's issues](https://github.com/dbuezas/esp3d-homeassistant/issues).
For the features this fork adds, open a
[pull request](https://github.com/nict41/esp3d-homeassistant/pulls) with a fix or a
description of the problem.

## Credits

The original integration is by [David Buezas](https://github.com/dbuezas) and
its [contributors](https://github.com/dbuezas/esp3d-homeassistant/graphs/contributors).

## License

[Apache License 2.0](LICENSE)
