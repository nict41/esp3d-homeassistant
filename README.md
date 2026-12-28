# ESP3D for Home Assistant

Monitor and control a Marlin 3D printer from Home Assistant, through ESP3D or
any other serial-to-Wi-Fi adapter.

> [!NOTE]
> This is a fork of [dbuezas/esp3d-homeassistant](https://github.com/dbuezas/esp3d-homeassistant)
> by David Buezas, who wrote the integration. [What this fork adds](#what-this-fork-adds)
> lists the differences.

<img width="200" alt="image" src="https://github.com/dbuezas/esp3d-homeassistant/assets/777196/ccb69055-0e8b-41cd-bbea-6f7d19376f05">
<img width="400" alt="image" src="https://github.com/dbuezas/esp3d-homeassistant/assets/777196/b614e39b-cb4f-47c1-9ac5-994e5acee072">
<img width="200" alt="image" src="https://github.com/dbuezas/esp3d-homeassistant/assets/777196/f019ab7f-a9ea-4cdb-80f2-0e4ced05e15c">

## What this fork adds

- **Print progress and time left** from Marlin's `M73` reports, for prints that
  run from a touchscreen or a host rather than the SD card. See
  [Print progress and remaining time](#print-progress-and-remaining-time).
- **Pause detection**, for example when filament runs out:
  `binary_sensor.<device>_print_paused` and `sensor.<device>_pause_reason`. See
  [the example notification](#filament-runout--print-paused-notification).
- An icon for the integration.

## Requirements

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

## Example cards and automations

### Movement & Temperature controls

<details>
  <summary>Controls</summary>

#### Requires

- (optional) [card-mod](https://github.com/thomasloven/lovelace-card-mod)

```yaml
type: vertical-stack
cards:
  - square: false
    columns: 4
    type: grid
    cards:
      - show_name: true
        show_icon: true
        type: button
        name: Preheat
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        entity: sensor.ultimaker_nozzle
        icon: mdi:heat-wave
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              M104 S200
              M140 S50
      - type: button
        name: Cool down
        entity: sensor.ultimaker_nozzle
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        icon: mdi:snowflake-alert
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              M104 S0
              M140 S0
      - type: glance
        entities:
          - entity: binary_sensor.ultimaker_busy
            name: Busy
      - type: button
        entity: switch.3d_printer_tuya_plug_5_switch
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        name: Power
        icon: mdi:power
  - type: glance
    entities:
      - entity: sensor.ultimaker_nozzle
        name: Nozzle
      - entity: number.ultimaker_nozzle
        name: Target
      - entity: sensor.ultimaker_bed
        name: Bed
      - entity: number.ultimaker_bed
        name: Target
      - type: button
        name: Autofetch
        tap_action:
          action: toggle
        entity: switch.ultimaker_fetch_temperatures
  - square: false
    columns: 4
    type: grid
    cards:
      - type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        name: Home X
        entity: sensor.ultimaker_nozzle
        icon: mdi:axis-y-arrow
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: G28 X
      - type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        name: Home Y
        entity: sensor.ultimaker_nozzle
        icon: mdi:axis-x-arrow
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: G28 Y
      - type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        name: Home Z
        entity: sensor.ultimaker_nozzle
        icon: mdi:axis-z-arrow
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: G28 Z
      - type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        name: Home
        entity: sensor.ultimaker_nozzle
        icon: mdi:home
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: G28
  - square: true
    columns: 4
    type: grid
    cards:
      - type: button
        card_mod:
          style: "ha-card { visibility: hidden}"
      - type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        entity: sensor.ultimaker_nozzle
        icon: mdi:arrow-up-bold
        name: " "
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |-
              G91
              G1 Y+10
              G90
      - type: button
        card_mod:
          style: "ha-card { visibility: hidden}"
      - type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        name: Z -10
        entity: sensor.ultimaker_nozzle
        icon: mdi:arrow-up-bold-outline
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |-
              G91
              G1 Z-10
              G90
  - square: true
    columns: 4
    type: grid
    cards:
      - type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        name: " "
        entity: sensor.ultimaker_nozzle
        icon: mdi:arrow-left-bold
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |-
              G91
              G1 X-10
              G90
      - type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        name: " "
        entity: sensor.ultimaker_nozzle
        icon: mdi:circle
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: G1 X100 Y100
      - type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        name: " "
        entity: sensor.ultimaker_nozzle
        icon: mdi:arrow-right-bold
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |-
              G91
              G1 X+10
              G90
      - type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        entity: sensor.ultimaker_nozzle
        name: Motors Off
        icon: mdi:hand-back-left-off-outline
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: M84
  - square: true
    columns: 4
    type: grid
    cards:
      - type: button
        card_mod:
          style: "ha-card { visibility: hidden}"
      - type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        name: " "
        entity: sensor.ultimaker_nozzle
        icon: mdi:arrow-down-bold
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |-
              G91 
              G1 Y-10 
              G90
      - type: button
        card_mod:
          style: "ha-card { visibility: hidden}"
      - type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        name: Z +10
        entity: sensor.ultimaker_nozzle
        icon: mdi:arrow-down-bold-outline
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |-
              G91 
              G1 Z+10 
              G90
  - square: false
    columns: 4
    type: grid
    cards:
      - show_icon: false
        name: 10mm/s
        type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        entity: sensor.ultimaker_nozzle
        icon: mdi:home
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: G1 F600
      - show_icon: false
        name: 50mm/s
        type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        entity: sensor.ultimaker_nozzle
        icon: mdi:home
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: G1 F3000
      - show_icon: false
        name: 100mm/s
        type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        entity: sensor.ultimaker_nozzle
        icon: mdi:home
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: G1 F6000
      - show_icon: false
        name: 200mm/s
        type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        entity: sensor.ultimaker_nozzle
        icon: mdi:home
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: G1 F12000
  - square: false
    columns: 4
    type: grid
    cards:
      - show_icon: false
        name: 500mm/s²
        type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        entity: sensor.ultimaker_nozzle
        icon: mdi:home
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: M204 T500
      - show_icon: false
        name: 1000mm/s²
        type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        entity: sensor.ultimaker_nozzle
        icon: mdi:home
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: M204 T1000
      - show_icon: false
        name: 5000mm/s²
        type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        entity: sensor.ultimaker_nozzle
        icon: mdi:home
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: M204 T5000
      - show_icon: false
        name: 10000mm/s²
        type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        entity: sensor.ultimaker_nozzle
        icon: mdi:home
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: M204 T10000
  - square: false
    columns: 4
    type: grid
    cards:
      - show_icon: false
        name: E-10
        type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        entity: sensor.ultimaker_nozzle
        icon: mdi:home
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              G91
              G1 E-10 F400
              G90
      - show_icon: false
        name: E-1
        type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        entity: sensor.ultimaker_nozzle
        icon: mdi:home
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              G91
              G1 E-1 F400
              G90
      - show_icon: false
        name: E+1
        type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        entity: sensor.ultimaker_nozzle
        icon: mdi:home
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              G91
              G1 E+1 F400
              G90
      - show_icon: false
        name: E+10
        type: button
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        entity: sensor.ultimaker_nozzle
        icon: mdi:home
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              G91
              G1 E+10 F400
              G90
  - type: glance
    entities:
      - entity: sensor.ultimaker_x
        name: X
      - entity: sensor.ultimaker_y
        name: "Y"
      - entity: sensor.ultimaker_z
        name: Z
      - entity: sensor.ultimaker_e
        name: E
      - type: button
        name: Autofetch
        tap_action:
          action: toggle
        entity: switch.ultimaker_fetch_positions
```

</details>

<img width="200" alt="image" src="https://github.com/dbuezas/esp3d-homeassistant/assets/777196/ccb69055-0e8b-41cd-bbea-6f7d19376f05">

---

### Gcode, file and status controls

<details>
  <summary>Status card</summary>

#### Requires

- (optional) [card-mod](https://github.com/thomasloven/lovelace-card-mod)

```yaml
type: vertical-stack
cards:
  - type: entity
    entity: sensor.ultimaker_notification
  - type: entities
    entities:
      - input_text.gcode_to_send
      - script.send_gcode
  - type: glance
    entities:
      - entity: sensor.ultimaker_current_byte
        name: Current
      - entity: sensor.ultimaker_total_bytes
        name: Total
      - entity: sensor.ultimaker_print_progress
        name: Progress
      - type: button
        name: Autofetch
        tap_action:
          action: toggle
        entity: switch.ultimaker_fetch_print_status
  - type: entities
    card_mod:
      style: >-
        {{'ha-card { opacity:.5; pointer-events: none }' if
        states('binary_sensor.ultimaker_is_printing') | bool == true else ''}}
    entities:
      - select.ultimaker_file_selector
  - square: false
    columns: 4
    type: grid
    cards:
      - show_name: true
        show_icon: true
        type: button
        name: Init card
        entity: sensor.ultimaker_nozzle
        icon: mdi:sd
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              M21
      - show_name: true
        show_icon: true
        type: button
        name: SD list
        entity: sensor.ultimaker_nozzle
        icon: mdi:feature-search-outline
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              M20 L
      - show_name: true
        show_icon: true
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        type: button
        name: Print
        entity: sensor.ultimaker_nozzle
        icon: mdi:play
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              M24
      - show_name: true
        show_icon: true
        type: button
        name: STOP
        entity: sensor.ultimaker_nozzle
        icon: mdi:stop
        tap_action:
          action: call-service
          confirmation:
            text: Are you sure to stop?
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              M524 ; Abort SD print
              M77 ; Stop print timer
              M18 ; Disable steppers
      - show_name: true
        show_icon: true
        type: button
        name: Break & Continue
        entity: sensor.ultimaker_nozzle
        icon: mdi:play-protected-content
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              M108
      - show_name: true
        show_icon: true
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        type: button
        name: Change filament
        entity: sensor.ultimaker_nozzle
        icon: mdi:reload
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              M104 S200
              M600 R200
      - show_name: true
        show_icon: true
        type: button
        name: Fetch mesh
        entity: sensor.ultimaker_nozzle
        icon: mdi:grid
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              M420 V
      - show_name: true
        show_icon: true
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        type: button
        name: Load filament
        entity: sensor.ultimaker_nozzle
        icon: mdi:login
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              M701
      - show_name: true
        show_icon: true
        card_mod:
          style: >-
            {{'ha-card { opacity:.5; pointer-events: none }' if
            states('binary_sensor.ultimaker_is_printing') | bool else ''}}
        type: button
        name: Unload filament
        entity: sensor.ultimaker_nozzle
        icon: mdi:logout
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              M702
  - square: false
    columns: 4
    type: grid
    cards:
      - show_name: false
        show_icon: true
        type: button
        entity: sensor.ultimaker_nozzle
        icon: mdi:arrow-left
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              G1 X0 F18000
      - show_name: false
        show_icon: true
        type: button
        entity: sensor.ultimaker_nozzle
        icon: mdi:arrow-right
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              G1 X200 F18000
      - show_name: false
        show_icon: true
        type: button
        entity: sensor.ultimaker_nozzle
        icon: mdi:arrow-up
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              G1 Y200 F18000
      - show_name: false
        show_icon: true
        type: button
        entity: sensor.ultimaker_nozzle
        icon: mdi:arrow-down
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              G1 Y0 F18000
      - show_name: false
        show_icon: true
        type: button
        entity: sensor.ultimaker_nozzle
        icon: mdi:arrow-up-down
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              G1 Y0 F1200
              G1 Y200 F1200
              G1 Y0 F1200
              G1 Y200 F1200
              G1 Y0 F1200
              G1 Y200 F1200
              G1 Y0 F1200
              G1 Y200 F1200
              G1 Y0 F1200
              G1 Y200 F1200
              G1 Y0 F1200
              G1 Y200 F1200
              G1 Y0 F1200
              G1 Y200 F1200
              G1 Y0 F1200
              G1 Y200 F1200
              G1 Y0 F1200
              G1 Y200 F1200
              G1 Y0 F1200
              G1 Y200 F1200
      - show_name: false
        show_icon: true
        type: button
        entity: sensor.ultimaker_nozzle
        icon: mdi:arrow-left-right
        tap_action:
          action: call-service
          service: esp3d.send_gcode
          target:
            device_id: 5b5929effa7b6fcff77688017dee3d24
          data:
            gcode: |
              G1 X0 F1200
              G1 X200 F1200
              G1 X0 F1200
              G1 X200 F1200
              G1 X0 F1200
              G1 X200 F1200
              G1 X0 F1200
              G1 X200 F1200
              G1 X0 F1200
              G1 X200 F1200
              G1 X0 F1200
              G1 X200 F1200
              G1 X0 F1200
              G1 X200 F1200
              G1 X0 F1200
              G1 X200 F1200
              G1 X0 F1200
              G1 X200 F1200
              G1 X0 F1200
              G1 X200 F1200
```

</details>

<img width="200" alt="image" src="https://github.com/dbuezas/esp3d-homeassistant/assets/777196/f019ab7f-a9ea-4cdb-80f2-0e4ced05e15c">

---

### Bed level & printed object visualisation

<details>
  <summary>3d visualization</summary>
  
  ### Requires

- [plotly-graph-card](https://github.com/dbuezas/lovelace-plotly-graph-card)

```yaml
type: custom:plotly-graph
entities:
  - entity: binary_sensor.ultimaker_mesh
    internal: true
    attribute: x
    filters:
      - filter: "y"
      - store_var: x
  - entity: binary_sensor.ultimaker_mesh
    internal: true
    attribute: "y"
    filters:
      - filter: "y"
      - store_var: "y"
  - entity: binary_sensor.ultimaker_mesh
    internal: true
    attribute: z
    filters:
      - filter: "y"
      - store_var: z
    fn: |
      $ex {
        const indexes = [0];
        for (let i = 1; i< vars.z.ys.length;i++){
          const last = JSON.stringify(vars.z.ys[i-1]);
          const curr = JSON.stringify(vars.z.ys[i]);
          if (curr != last) indexes.push(i);
        }
        vars.xs = vars.x.ys.filter((_,i)=>indexes.includes(i)).map(ys=>ys.map((y, _,{length})=>y*200/(length-1)));
        vars.ys = vars.y.ys.filter((_,i)=>indexes.includes(i)).map(ys=>ys.map((y, _,{length})=>y*200/(length-1)));
        vars.zs = vars.z.ys.filter((_,i)=>indexes.includes(i)) 
      }
  - entity: ""
    type: surface
    name: third
    showlegend: true
    colorscale: Hot
    x: $ex vars.xs.at(-1)
    "y": $ex vars.ys.at(-1)
    z: $ex vars.zs.at(-1)
  - entity: ""
    opacity: 0.3
    showscale: false
    type: surface
    name: third
    showlegend: true
    colorscale: Greens
    x: $ex vars.x.ys.at(-2)
    "y": $ex vars.y.ys.at(-2)
    z: $ex vars.z.ys.at(-2)
  - entity: sensor.ultimaker_x
    internal: true
    filters:
      - resample: 2s
      - store_var: xx
  - entity: sensor.ultimaker_y
    internal: true
    filters:
      - resample: 2s
      - store_var: yy
  - entity: sensor.ultimaker_z
    internal: true
    filters:
      - resample: 2s
      - store_var: zz
  - entity: ""
    type: scatter3d
    mode: markers
    showlegend: true
    marker:
      size2: 2
      size: |
        $ex vars.xx.ys.map((_,i,all)=>i==all.length-1?10:2)
      color: >-
        $ex vars.xx.ys.map((_,i,all)=>i==all.length-1?"red":"rgba(50, 50, 217,
        0.3)")
    line:
      color: rgba(50, 50, 217, 0.3)
      width: 1
    fn: |
      $ex {
        vars.min_i = vars.zz.ys.findLastIndex((z,i, zs) => zs[i-1]-1>=z)
        if (vars.min_i==-1)vars.min_i=0; 
      }
    x: $ex vars.xx.ys.slice(vars.min_i)
    "y": $ex vars.yy.ys.slice(vars.min_i)
    z: $ex vars.zz.ys.slice(vars.min_i)
refresh_interval: auto
hours_to_show: 6h
raw_plotly_config: true
layout:
  margin:
    t: 0
    l: 0
    r: 0
    b: 0
  height: 500
  scene:
    annotations:
      - x: $fn ({ vars }) => vars.xx.ys.at(-1)
        "y": $fn ({ vars }) => vars.yy.ys.at(-1)
        z: $fn ({ vars }) => vars.zz.ys.at(-1)
        text: now
        showarrow: tru
        arrowhead: 1
    aspectratio:
      x: 1
      "y": 1
      z: 1
    xaxis:
      title: X
      domain:
        - 0
        - 1
      range:
        - 0
        - 200
    yaxis:
      title: "Y"
      domain:
        - 0
        - 1
      range:
        - 0
        - 200
    zaxis:
      title: Z
      domain:
        - 0
        - 1
      range:
        - -1
        - 200
```
</details>

<img width="400" alt="image" src="https://github.com/dbuezas/esp3d-homeassistant/assets/777196/b614e39b-cb4f-47c1-9ac5-994e5acee072">

---

### Text to speech notification when print finished

<details>
  <summary>Print finish phone notification</summary>

```yaml
alias: Notify 3d print ready
description: ""
trigger:
  - platform: numeric_state
    entity_id:
      - sensor.ultimaker_print_progress
    above: .99
condition: []
action:
  - service: notify.mobile_app_pixel_7
    data:
      message: TTS
      data:
        tts_text: Printer Finishing
        ttl: 0
        priority: high
mode: single
```
</details>

--

### Phone progress notification 

<details>
  <summary>Progress notification</summary>

  ```yaml
alias: Notify print progress
description: Notify print progress
trigger:
  - platform: state
    entity_id:
      - sensor.ultimaker_progress
condition: []
action:
  - service: notify.mobile_app_pixel_7
    data:
      message: |
        {{ trigger.to_state.state }}% complete
      data:
        notification_icon: mdi:printer-3d
        tag: print_progress
        clickAction: /lovelace/ultimaker
        sticky: true
mode: single
```
</details>

### Filament runout / print paused notification

This relies on Marlin's default `HOST_KEEPALIVE_FEATURE` busy heartbeat (`busy: processing` / `busy: paused for user`), which requires no extra configuration beyond `ADVANCED_PAUSE_FEATURE` + `FILAMENT_RUNOUT_SENSOR` + `FILAMENT_RUNOUT_SCRIPT "M600"` already needed to make a filament sensor pause the print.

`sensor.<device>_pause_reason` is a bonus signal that only populates if your Marlin build also has `HOST_ACTION_COMMANDS` enabled (common on TFT setups that use `//action:prompt` for their own touchscreen Continue/Purge buttons). If it's not enabled the sensor just stays empty, which is fine — `binary_sensor.<device>_print_paused` still works either way.

Before relying on this in production, enable `logger: custom_components.esp3d: debug` in HA and pull the filament mid-print to confirm the exact `Received: ...` lines in the log match what's expected, since serial text can vary slightly by Marlin fork/version.

<details>
  <summary>Print paused phone notification</summary>

```yaml
alias: Notify print paused (filament runout)
description: ""
trigger:
  - platform: state
    entity_id:
      - binary_sensor.ultimaker_print_paused
    to: "on"
condition: []
action:
  - service: notify.mobile_app_pixel_7
    data:
      message: >-
        Print paused{{ ' (' + states('sensor.ultimaker_pause_reason') + ')'
        if states('sensor.ultimaker_pause_reason') not in ['', 'unknown', 'unavailable']
        else '' }}
      data:
        priority: high
        tag: print_paused
mode: single
```
</details>

### Android status widget

<img width="400" alt="image" src="https://github.com/user-attachments/assets/bdce2a62-4312-49d0-940f-e3a3aebcc088">


<details>
  <summary>Widget template</summary>
  
  See https://companion.home-assistant.io/docs/integrations/android-widgets/#template for how to add widgets in android 
  
```jinja2
<b>{{states('sensor.ultimaker_notification')}}:</b> {{ states('sensor.ultimaker_progress')|int(100) }}%

{% set remaining = states('sensor.ultimaker_remaining') | int(0) %}
{% if remaining > 0 %}
<br>
<b>⏳ Remain:</b> <i>{{ '%02dh %02dm' | format(remaining // 60, remaining % 60) }}</i>
<br>
<b>⏰ Finish:</b> <i>{{ (now() + timedelta(minutes=remaining)).strftime('%I:%M %p') }}</i>
{% endif %}
<br>
<b>🕒 Updated:</b> <i>{{ now().strftime('%I:%M %p') }}</i>
```
</details>

## Credits and license

The original integration is by [David Buezas](https://github.com/dbuezas) and
its [contributors](https://github.com/dbuezas/esp3d-homeassistant/graphs/contributors).
Licensed under the [Apache License 2.0](LICENSE).
