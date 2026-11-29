# Hardware Design

This directory documents the hardware components, pin connections, voltage-level shifting, and physical prototype assembly for **Beacon Guard (SmartGuard)**.

## Prototype Progression

1. **Breadboard Prototype** — Each peripheral (push button, Elechouse VR3, u-blox NEO-6M GPS) was wired to the NodeMCU-32S ESP32 on a solderless breadboard and verified over the Arduino Serial Monitor.
2. **Wearable Necklace Form** — Once verified, the electronics were miniaturized into a pendant/necklace enclosure (`54 × 72 × 24 mm`) so the push button and voice trigger remain easily accessible during daily wear.

| Components Overview | Circuit Diagram |
| :---: | :---: |
| ![Components](../docs/images/fig02_components.jpg) | ![Circuit Diagram](../docs/images/fig03_circuit_diagram.jpg) |

| Breadboard Prototype | Wearable Necklace Form |
| :---: | :---: |
| ![Breadboard Prototype](../docs/images/fig04_breadboard_prototype.jpg) | ![Wearable Necklace](../docs/images/fig06_wearable_necklace.png) |

## Files

- [BOM.md](BOM.md) — Bill of Materials and component functions.
- [PINOUT.md](PINOUT.md) — ESP32 GPIO assignments, UART mapping, and 5 V-to-3.3 V resistor divider wiring.
