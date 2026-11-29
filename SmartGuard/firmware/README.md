# ESP32 Firmware

Arduino C++ firmware for the **NodeMCU-32S (ESP32)** hardware unit.

## Features

- **Dual Trigger Detection**
  - **Manual push button (`GPIO25`)**: Falling-edge `IRAM_ATTR` interrupt with `200 ms` software debounce, transmitting `"Alert"`.
  - **Offline voice recognition (`UART2` / `GPIO26`, `GPIO27`)**: Polls the Elechouse VR3 module every `50 ms` for the trained `"HELP"` command ID, transmitting `"VoiceAlert"`.
- **Continuous GPS Parsing (`UART1` / `GPIO12`, `GPIO13`)**
  - Continuously feeds NMEA sentences (`9600` baud) into `TinyGPS++` so the latest fix is ready at trigger time.
  - Sends `"latitude,longitude"` formatted to 6 decimal places on alert, or `"0.0,0.0"` if no valid fix is available.
- **Low-Power BLE GATT Server (`"EmergencySwitch"`)**
  - Exposes custom service `4fafc201-1fb5-459e-8fcc-c5c9c331914b` with `READ | NOTIFY` alert and GPS characteristics (`BLE2902` descriptors).
  - Automatically restarts BLE advertising when the smartphone disconnects.

## Building & Flashing

### Option A: Arduino IDE

1. Install the **ESP32** board package via Arduino Boards Manager and select **NodeMCU-32S**.
2. Install the **TinyGPSPlus** library (Mikal Hart) and the **VoiceRecognitionV3** library (for training the VR3 module; see [../docs/VOICE_TRAINING.md](../docs/VOICE_TRAINING.md)).
3. Open [beacon_guard/beacon_guard.ino](beacon_guard/beacon_guard.ino).
4. Verify `HELP_CMD_ID` matches the trained command index in Group 2 on your VR3 module.
5. Connect the ESP32 via USB and upload, then open Serial Monitor at `115200` baud.

### Option B: PlatformIO

```bash
cd firmware
pio run -t upload
pio device monitor -b 115200
```
