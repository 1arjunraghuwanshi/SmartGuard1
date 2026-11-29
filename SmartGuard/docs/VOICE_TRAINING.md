# Voice Recognition Training Guide (Elechouse VR3)

The **Elechouse Voice Recognition Module V3 (VR3)** is a speaker-dependent, offline voice recognizer that stores trained voice signatures onboard and outputs recognized command IDs over `UART` (`9600` baud).

## Training Procedure

1. Install the official **VoiceRecognitionV3** Arduino library.
2. Wire the VR3 module to your Arduino/ESP32 (remember the `4.3 kΩ / 10 kΩ` voltage divider on `VR3 TX → ESP32 RX2` when running on ESP32).
3. Open the library's training example sketch in the Arduino IDE and open the Serial Monitor (`115200` baud).
4. Use the `sigtrain` command in the Serial Monitor to record the keyword **`"HELP"`** into **Group 2** of the VR3 module.
5. Load Group 2 into the active recognizer so the module listens for `"HELP"` automatically at startup.
6. Confirm the assigned command ID for `"HELP"` and ensure `HELP_CMD_ID` in [../firmware/beacon_guard/beacon_guard.ino](../firmware/beacon_guard/beacon_guard.ino) matches that index.

## Firmware Byte Handling

During operation, the ESP32 polls `Serial2` every `50 ms` and processes incoming bytes as follows:

| Received Value | Meaning / Action in Firmware |
| --- | --- |
| `HELP_CMD_ID` (default `0x00`) | `"HELP"` recognized; send `"VoiceAlert"` and GPS coordinates over BLE |
| `0x01` – `0x14` | Other trained command ID; logged to Serial Monitor |
| `0x21` | Command ID out of scope; logged to Serial Monitor |
| `0x22` | Unknown command; logged to Serial Monitor |
| Any other value | Unhandled response; logged in hexadecimal |
