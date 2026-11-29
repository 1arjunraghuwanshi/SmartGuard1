# Beacon Guard (SmartGuard)

> **ESP32-Based Dual-Trigger Wearable Personal Safety & Emergency Alert System**

Beacon Guard (also titled **SmartGuard** in the project thesis) is a low-cost, portable wearable emergency alert pendant built around an **ESP32 (`NodeMCU-32S`)**, an **Elechouse Voice Recognition Module V3 (`VR3`)**, and a **u-blox `NEO-6M` GPS receiver**. It lets a user raise an emergency alert either by **pressing a tactile push button** or by **speaking the offline voice keyword `"HELP"`**, forwarding the alert and GPS coordinates over **Bluetooth Low Energy (BLE)** to a companion **MIT App Inventor** Android app that dispatches an **SMS with a Google Maps link** to predefined emergency contacts—requiring no mobile data connection.

<p align="center">
  <img src="docs/images/fig06_wearable_necklace.png" alt="Beacon Guard Wearable Pendant" width="380" />
  <img src="docs/images/fig07_cad_isometric.png" alt="3D CAD Enclosure Isometric View" width="380" />
</p>

---

## Repository Structure

```text
SmartGuard/
├── .github/                  # Issue/PR templates & validation workflow
├── cad/                      # Parametric CadQuery 3D enclosure & dimensions
│   ├── enclosure.py          # Parametric two-part pendant shell (STEP/STL export)
│   ├── dimensions.md         # Full dimensional specification table
│   └── README.md
├── docs/                     # Architecture, report summary, voice training & figures
│   ├── images/               # All figures extracted from the project report
│   ├── ARCHITECTURE.md       # System workflow & BLE GATT specification
│   ├── REPORT_SUMMARY.md     # Abstract, results, limitations, future scope, references
│   └── VOICE_TRAINING.md     # Elechouse VR3 training & response byte mapping
├── firmware/                 # ESP32 Arduino firmware & PlatformIO config
│   ├── beacon_guard/
│   │   └── beacon_guard.ino
│   ├── platformio.ini
│   └── README.md
├── hardware/                 # BOM, GPIO pinout, voltage divider & prototype photos
│   ├── BOM.md
│   ├── PINOUT.md
│   └── README.md
├── mobile-app/               # Companion Android app (MIT App Inventor) guide
│   └── README.md
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

---

## Key Features

- **Dual Emergency Triggers**
  - **Push Button (`GPIO25`)**: Falling-edge `IRAM_ATTR` interrupt with `200 ms` software debouncing (`"Alert"`).
  - **Offline Voice Trigger (`VR3`)**: Speaker-dependent recognition of `"HELP"` over hardware `UART2` (`"VoiceAlert"`).
- **Dual-Source GPS Fallback**
  - Continuously parses `NEO-6M` NMEA data on the wearable via `TinyGPS++` (`UART1`), sending coordinates only on alert to save power.
  - Companion Android app prefers the phone's GPS when available and falls back to the wearable's GPS coordinates (`"0.0,0.0"` if neither has a fix).
- **Internet-Free SMS Delivery**
  - Dispatches standard cellular SMS alerts containing the alert type and a clickable Google Maps link to every saved emergency contact.
- **Wearable Parametric CAD Enclosure**
  - Rounded `54 × 72 × 24 mm` pendant enclosure (`2.5 mm` walls, `11 mm` corner radius, `Ø16 mm` push-button cap, `3 × 3` `Ø1.2 mm` mic grille, `Ø2 mm` LED window, `9.5 × 3.6 mm` USB-C slot, and lanyard bail).

---

## System Architecture

![System Block Diagram](docs/images/fig01_block_diagram.jpg)

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full BLE GATT specification and sequence diagram.

---

## Hardware Pinout Summary

| Peripheral Signal | ESP32 Pin | Interface | Notes |
| --- | --- | --- | --- |
| Push button | `GPIO25` | Digital input | `INPUT_PULLUP`, falling-edge ISR (`200 ms` debounce) |
| VR3 `RX` | `GPIO27` | `UART2 TX` | `9600` baud |
| VR3 `TX` | `GPIO26` | `UART2 RX` | `9600` baud via `4.3 kΩ / 10 kΩ` voltage divider |
| NEO-6M GPS `RX` | `GPIO13` | `UART1 TX` | `9600` baud |
| NEO-6M GPS `TX` | `GPIO12` | `UART1 RX` | `9600` baud |

Full details and schematic: [hardware/PINOUT.md](hardware/PINOUT.md) and [hardware/BOM.md](hardware/BOM.md).

---

## BLE GATT Service & Characteristics

- **Advertised Name:** `EmergencySwitch`
- **Service UUID:** `4fafc201-1fb5-459e-8fcc-c5c9c331914b`
- **Alert Characteristic (`READ | NOTIFY`):** `beb5483e-36e1-4688-b7f5-ea07361b26a8` → `"Alert"` or `"VoiceAlert"`
- **GPS Characteristic (`READ | NOTIFY`):** `00002a23-0000-1000-8000-00805f9b34fb` → `"latitude,longitude"` (6 decimals) or `"0.0,0.0"`

---

## Quick Start

1. **Wire the hardware** according to [hardware/PINOUT.md](hardware/PINOUT.md) (do not omit the `4.3 kΩ / 10 kΩ` voltage divider on `VR3 TX`).
2. **Train `"HELP"` on the VR3 module** into Group 2 following [docs/VOICE_TRAINING.md](docs/VOICE_TRAINING.md).
3. **Flash the ESP32 firmware** from [firmware/beacon_guard/beacon_guard.ino](firmware/beacon_guard/beacon_guard.ino) using Arduino IDE or PlatformIO ([firmware/README.md](firmware/README.md)).
4. **Set up the Android companion app** ([mobile-app/README.md](mobile-app/README.md)), pair with `"EmergencySwitch"`, and add emergency contacts.
5. **3D print the enclosure** by exporting STEP/STL parts from [cad/enclosure.py](cad/enclosure.py) ([cad/README.md](cad/README.md)).

---

## Academic Context & Credits

- **Course:** DSN2099 Project Exhibition - II (November 2026)
- **Institution:** School of Mechanical Engineering, VIT Bhopal University, Madhya Pradesh
- **Author:** Arjun Raghuwanshi (`24BMR10021`)
- **Supervisor:** Dr. Soumitra Keshari Nayak

See [docs/REPORT_SUMMARY.md](docs/REPORT_SUMMARY.md) for verification results, limitations, future scope, and references.

## License

Released under the [MIT License](LICENSE).
