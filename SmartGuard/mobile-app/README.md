# Companion Android Application (MIT App Inventor)

The companion Android application was built with **MIT App Inventor** and acts as the BLE-to-SMS bridge between the wearable hardware and predefined emergency contacts.

| Companion App UI | Received Emergency SMS |
| :---: | :---: |
| ![BeaconGuard App UI](../docs/images/fig05_app_ui.jpg) | ![Emergency SMS Alert](../docs/images/fig10_sms_alert_result.png) |

## Core Responsibilities

1. **BLE Discovery & Subscription**
   - Scans for and connects to the ESP32 peripheral advertising as `"EmergencySwitch"`.
   - Subscribes to notifications on both custom GATT characteristics:
     - **Alert Characteristic**: `beb5483e-36e1-4688-b7f5-ea07361b26a8` (`"Alert"` or `"VoiceAlert"`)
     - **GPS Characteristic**: `00002a23-0000-1000-8000-00805f9b34fb` (`"latitude,longitude"` or `"0.0,0.0"`)
2. **Dual-Source Location Selection**
   - Prefers the smartphone's own GPS sensor when a valid fix is available.
   - Falls back to the coordinates forwarded by the wearable's u-blox NEO-6M GPS module when phone GPS is unavailable.
3. **Emergency Contact Management & SMS Dispatch**
   - Allows the user to add and delete emergency contacts directly in the app (`Add Emergency Contact`, `Delete Selected Contact`).
   - Sends an SMS containing the alert type and a clickable Google Maps link (`https://maps.google.com/?q=<lat>,<lon>`) to every saved contact—requiring only basic cellular SMS coverage and no mobile data.

## Setup Steps

1. Build and install the MIT App Inventor Android package (`.apk`) on an Android smartphone.
2. Enable Bluetooth and Location permissions for the app.
3. Power on the ESP32 wearable and tap **Connect to Switch** inside the app.
4. Add one or more emergency contact phone numbers.
5. Trigger a test alert (button press or `"HELP"`) and verify SMS delivery with the live Google Maps link.
