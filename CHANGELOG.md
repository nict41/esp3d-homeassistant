# Changelog

Versions follow the original integration, with a fourth number for this fork's own
releases: 1.1.0.1 is the first release here based on the original 1.1.0.

## 1.1.0.1

29 December 2026. The fork's first release. It brings in version 1.1.0 of the
[original integration](https://github.com/dbuezas/esp3d-homeassistant), by David
Buezas and contributors, and keeps this fork's `M73` progress and pause detection.

### Added

- German translation.

### Changed

- `send_gcode` reaches every printer you choose, not only the first. With several
  printers, the reply is `responses`, with one entry per device ID.
- `send_gcode` now fails with an error if a printer isn't connected or doesn't
  answer in time.

### Fixed

- The integration loads without ESPHome. Before, it failed to start unless ESPHome's
  package was also installed.
- Removing one printer no longer removes the `send_gcode` action for the others.
- Progress and time left from the last print no longer carry over to a new print from
  the SD card.
- A dead connection is noticed and reopened.
