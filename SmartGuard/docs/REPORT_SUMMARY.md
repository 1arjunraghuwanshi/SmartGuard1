# Project Report Summary

- **Project Title:** SmartGuard / Beacon Guard — Design & Development of a Wearable Safety Device (`ESP32-Based Personal Safety and Emergency Alert System`)
- **Course:** DSN2099 Project Exhibition - II
- **Institution:** School of Mechanical Engineering, VIT Bhopal University, Madhya Pradesh
- **Submitted by:** Arjun Raghuwanshi (`24BMR10021`)
- **Supervisor:** Dr. Soumitra Keshari Nayak

## Abstract

Personal safety is a growing concern for women, children, the elderly, solo travelers, and patients who need a fast and discreet way to call for help. **Beacon Guard (SmartGuard)** is a low-cost, portable personal safety system built around an **ESP32 (`NodeMCU-32S`)** microcontroller that raises an emergency alert either via a **tactile push button** or the offline spoken keyword **`"HELP"`** using an **Elechouse Voice Recognition Module V3 (`VR3`)**.

The firmware continuously decodes NMEA data from a **u-blox `NEO-6M` GPS receiver** using `TinyGPS++`, monitors the push button via a debounced falling-edge ISR (`200 ms`), and polls the VR3 over hardware `UART2`. On alert, the ESP32 transmits the alert type (`"Alert"` or `"VoiceAlert"`) and latest coordinates over **Bluetooth Low Energy (BLE)** to a companion **MIT App Inventor** Android application, which chooses the best GPS source (phone GPS preferred, wearable GPS fallback) and dispatches an **SMS** with a **Google Maps link** to predefined emergency contacts—allowing operation even without mobile internet.

## Functional Verification Results

| Function | Observed Outcome |
| --- | --- |
| BLE advertising & connection | Device advertises as `"EmergencySwitch"`, app connects, and advertising restarts automatically after disconnection. |
| Button trigger | Pressing the button generates `"Alert"` on the alert characteristic; bounces within `200 ms` are ignored. |
| Voice trigger | Speaking the trained `"HELP"` keyword generates `"VoiceAlert"`. |
| GPS data | Latest `latitude,longitude` (6 decimal places) is transmitted with the alert; `"0.0,0.0"` is sent if no valid fix is available. |
| Location source selection | Companion app uses phone GPS when available and falls back to wearable NEO-6M GPS otherwise. |
| SMS delivery | Emergency contact receives an SMS with the alert type and a clickable Google Maps link. |

## Known Limitations

- Requires a paired smartphone within BLE range to dispatch SMS messages.
- VR3 is speaker-dependent with limited command slots; accuracy may degrade in noisy environments or with untrained speakers.
- GPS time-to-first-fix and accuracy depend on sky visibility (indoors may return `"0.0,0.0"`).
- Firmware uses a fixed command ID constant (`HELP_CMD_ID`) that must match the VR3 training index.
- Quantitative benchmarks (response latency, BLE range, battery runtime, and recognition accuracy in noise) remain future characterization work.

## Future Scope

- Direct **GSM or LoRa** connectivity so alerts can be sent standalone without a paired phone.
- Cloud-based live location tracking dashboard for continuous post-alert updates.
- Multiple custom voice commands for distinct emergency categories.
- Further miniaturization into a smartwatch or slimmer pendant with rechargeable Li-Po management and deep-sleep power optimization.
- False-alarm cancel/confirm window, repeated alert intervals, and an audible deterrent siren.
- Formal quantitative benchmarking of latency, range, battery life, and noisy-environment recognition.

## References

1. Espressif Systems, *ESP32 Series Datasheet*.
2. u-blox AG, *NEO-6 u-blox 6 GPS Modules Data Sheet*.
3. Elechouse, *Voice Recognition Module V3 User Manual and Arduino Library*.
4. Bluetooth SIG, *Bluetooth Core Specification*.
5. M. Hart, *TinyGPSPlus: A new GPS library for Arduino*, GitHub.
6. Massachusetts Institute of Technology, *MIT App Inventor*, `appinventor.mit.edu`.
7. NMEA, *NMEA 0183 Standard for Interfacing Marine Electronic Devices*.
8. S. Singh, S. Mukherjee, and A. Parua, *SMART-GAURD: ESP32-based personal safety and emergency alert system*, GitHub (`https://github.com/shivasingh95/SMART-GAURD-`).
