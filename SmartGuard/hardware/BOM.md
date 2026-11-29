# Bill of Materials (BOM)

Components used in the Beacon Guard (SmartGuard) hardware prototype:

| # | Component | Specification / Model | Qty | Function |
| :-: | --- | --- | :-: | --- |
| 1 | Microcontroller | ESP32 development board (`NodeMCU-32S`) | 1 | Central controller, dual hardware UART host, BLE GATT server |
| 2 | Voice recognition module | Elechouse Voice Recognition Module V3 (`VR3`) with microphone | 1 | Speaker-dependent offline recognition of the `"HELP"` keyword |
| 3 | GPS receiver | u-blox `NEO-6M` with external ceramic patch antenna | 1 | Acquires latitude and longitude via NMEA sentences (9600 baud) |
| 4 | Push button | Momentary tactile push button | 1 | Manual hardware emergency alert trigger |
| 5 | Resistors | `4.3 kΩ` and `10 kΩ` | 1 each | Resistive voltage divider on the `VR3 TX → ESP32 RX2` line |
| 6 | Power supply | `5 V` supply (battery holder / USB) | 1 | Powers the ESP32 and peripherals |
| 7 | Companion smartphone | Android smartphone running the companion app | 1 | BLE client, primary GPS provider, SMS dispatcher |

## Prototyping Accessories

- Solderless breadboard (for initial bring-up and module testing)
- Male-to-male / male-to-female jumper wires
- Micro-USB / USB-C cable (for flashing firmware and serial debugging at `115200` baud)
- 3D-printed pendant enclosure (see [../cad/](../cad/))
