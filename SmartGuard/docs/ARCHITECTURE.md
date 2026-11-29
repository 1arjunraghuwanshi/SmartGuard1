# System Architecture & BLE Protocol

## End-to-End Architecture

**Beacon Guard (SmartGuard)** splits responsibilities across three cooperating layers so the wearable stays compact and battery-friendly while requiring no dedicated SIM card or mobile data connection:

1. **Wearable Hardware Unit (ESP32 + VR3 + NEO-6M + Push Button)** — Monitors manual and voice triggers continuously and maintains the latest GPS fix.
2. **Companion Smartphone App (MIT App Inventor)** — Maintains a BLE GATT subscription, resolves the best available location (phone GPS primary, wearable GPS fallback), and dispatches SMS messages.
3. **Emergency Contacts** — Receive a standard SMS containing the alert type and a clickable Google Maps link (no dedicated receiver app required).

![System Block Diagram](images/fig01_block_diagram.jpg)

## System Workflow

```mermaid
flowchart LR
    A["Trigger: Push Button (GPIO25) or Voice 'HELP' (VR3)"] --> B["ESP32 Firmware"]
    B -->|"BLE Notify: Alert / VoiceAlert + GPS"| C["BeaconGuard Android App"]
    C --> D{"Phone GPS valid?"}
    D -->|Yes| E["Use Phone GPS"]
    D -->|No| F["Fallback to Wearable NEO-6M GPS"]
    E --> G["Send SMS + Google Maps Link"]
    F --> G
    G --> H["Emergency Contacts"]
```

1. The user presses the tactile button or speaks `"HELP"`.
2. The ESP32 detects the input (falling-edge ISR with `200 ms` debounce, or VR3 byte over `UART2`) and formats the latest `TinyGPS++` coordinates.
3. If a BLE client is connected, the ESP32 notifies both the Alert and GPS characteristics.
4. The companion app selects the best coordinate source (phone GPS preferred, wearable GPS fallback) and transmits an SMS with a Google Maps link to all stored emergency contacts.

## BLE GATT Specification

- **Advertised Device Name:** `EmergencySwitch`
- **Reconnect Behavior:** Automatically restarts advertising upon client disconnection.

| Item | UUID | Properties / Descriptors | Payload |
| --- | --- | --- | --- |
| Primary Service | `4fafc201-1fb5-459e-8fcc-c5c9c331914b` | — | Beacon Guard / SmartGuard Service |
| Alert Characteristic | `beb5483e-36e1-4688-b7f5-ea07361b26a8` | `READ`, `NOTIFY`, `BLE2902` | `"Alert"` (button) or `"VoiceAlert"` (voice) |
| GPS Characteristic | `00002a23-0000-1000-8000-00805f9b34fb` | `READ`, `NOTIFY`, `BLE2902` | `"latitude,longitude"` (6 decimals) or `"0.0,0.0"` |

> **Power Optimization:** GPS coordinates are transmitted over BLE **only when an alert is triggered**, rather than streaming continuously, keeping radio traffic and power draw low.
