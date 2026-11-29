/**
 * Beacon Guard (SmartGuard) - ESP32 Emergency Alert Firmware
 *
 * Dual-trigger personal safety wearable firmware built for NodeMCU-32S (ESP32).
 * - Button trigger on GPIO25 (falling-edge ISR with 200 ms debounce) -> "Alert"
 * - Offline voice trigger via Elechouse VR3 on UART2 (GPIO26/27)    -> "VoiceAlert"
 * - GPS fix parsing via u-blox NEO-6M + TinyGPS++ on UART1 (GPIO12/13)
 * - BLE GATT Server ("EmergencySwitch") notifying alert type + coordinates
 */

#include <Arduino.h>
#include <BLE2902.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <HardwareSerial.h>
#include <TinyGPS++.h>

// -----------------------------------------------------------------------------
// Pin Definitions (Table 2)
// -----------------------------------------------------------------------------
constexpr uint8_t BUTTON_PIN = 25;   // Momentary push button to GND (INPUT_PULLUP)

constexpr uint8_t GPS_RX_PIN = 12;   // Connected to NEO-6M TX
constexpr uint8_t GPS_TX_PIN = 13;   // Connected to NEO-6M RX

constexpr uint8_t VR3_RX_PIN = 26;   // Connected to VR3 TX via 4.3k/10k divider
constexpr uint8_t VR3_TX_PIN = 27;   // Connected to VR3 RX

// -----------------------------------------------------------------------------
// Serial & Timing Constants
// -----------------------------------------------------------------------------
constexpr uint32_t DEBUG_BAUD = 115200;
constexpr uint32_t GPS_BAUD = 9600;
constexpr uint32_t VR3_BAUD = 9600;

constexpr uint32_t DEBOUNCE_MS = 200;
constexpr uint32_t VR3_POLL_INTERVAL_MS = 50;
constexpr uint32_t LOOP_DELAY_MS = 10;

// Trained VR3 command ID for "HELP" (adjust to match training index in Group 2)
constexpr uint8_t HELP_CMD_ID = 0x00;

// -----------------------------------------------------------------------------
// BLE GATT Identifiers (Table 3)
// -----------------------------------------------------------------------------
constexpr const char* BLE_DEVICE_NAME = "EmergencySwitch";
constexpr const char* SERVICE_UUID = "4fafc201-1fb5-459e-8fcc-c5c9c331914b";
constexpr const char* ALERT_CHAR_UUID = "beb5483e-36e1-4688-b7f5-ea07361b26a8";
constexpr const char* GPS_CHAR_UUID = "00002a23-0000-1000-8000-00805f9b34fb";

// -----------------------------------------------------------------------------
// Global State
// -----------------------------------------------------------------------------
HardwareSerial gpsSerial(1);  // UART1
HardwareSerial vr3Serial(2);  // UART2
TinyGPSPlus gps;

BLEServer* pServer = nullptr;
BLECharacteristic* pAlertChar = nullptr;
BLECharacteristic* pGpsChar = nullptr;

volatile bool deviceConnected = false;
volatile bool buttonAlertPending = false;
volatile uint32_t lastButtonPressMs = 0;

uint32_t lastVr3PollMs = 0;

// -----------------------------------------------------------------------------
// BLE Server Callbacks
// -----------------------------------------------------------------------------
class GuardServerCallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer* server) override {
    deviceConnected = true;
    Serial.println("[BLE] Client connected.");
  }

  void onDisconnect(BLEServer* server) override {
    deviceConnected = false;
    Serial.println("[BLE] Client disconnected. Restarting advertising...");
    BLEDevice::startAdvertising();
  }
};

// -----------------------------------------------------------------------------
// Push-Button Interrupt Service Routine (200 ms software debounce)
// -----------------------------------------------------------------------------
void IRAM_ATTR onButtonPressed() {
  uint32_t now = millis();
  if (now - lastButtonPressMs >= DEBOUNCE_MS) {
    lastButtonPressMs = now;
    // Defer BLE notification to loop() because BLE/FreeRTOS calls are not IRAM-safe.
    buttonAlertPending = true;
  }
}

// -----------------------------------------------------------------------------
// Alert & GPS Transmission
// -----------------------------------------------------------------------------
String formatGpsCoordinates() {
  if (gps.location.isValid()) {
    char buf[32];
    snprintf(buf, sizeof(buf), "%.6f,%.6f", gps.location.lat(), gps.location.lng());
    return String(buf);
  }
  return String("0.0,0.0");
}

void sendEmergencyAlert(const char* alertType) {
  String coords = formatGpsCoordinates();
  Serial.print("[ALERT] Triggered: ");
  Serial.print(alertType);
  Serial.print(" | GPS: ");
  Serial.println(coords);

  if (!deviceConnected) {
    Serial.println("[BLE] Alert not sent: no smartphone connected.");
    return;
  }

  pAlertChar->setValue(alertType);
  pAlertChar->notify();

  pGpsChar->setValue(coords.c_str());
  pGpsChar->notify();

  Serial.println("[BLE] Alert and GPS notifications transmitted.");
}

// -----------------------------------------------------------------------------
// VR3 Response Byte Handling (Table 4)
// -----------------------------------------------------------------------------
void handleVr3Byte(uint8_t value) {
  if (value == HELP_CMD_ID) {
    Serial.println("[VR3] Recognized keyword: HELP");
    sendEmergencyAlert("VoiceAlert");
  } else if (value >= 0x01 && value <= 0x14) {
    Serial.print("[VR3] Other trained command ID: 0x");
    Serial.println(value, HEX);
  } else if (value == 0x21) {
    Serial.println("[VR3] Command ID out of scope (0x21).");
  } else if (value == 0x22) {
    Serial.println("[VR3] Unknown command (0x22).");
  } else {
    Serial.print("[VR3] Unhandled response: 0x");
    Serial.println(value, HEX);
  }
}

// -----------------------------------------------------------------------------
// Setup & Main Loop
// -----------------------------------------------------------------------------
void setup() {
  Serial.begin(DEBUG_BAUD);
  Serial.println("\n=== Beacon Guard (SmartGuard) Booting ===");

  pinMode(BUTTON_PIN, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(BUTTON_PIN), onButtonPressed, FALLING);

  gpsSerial.begin(GPS_BAUD, SERIAL_8N1, GPS_RX_PIN, GPS_TX_PIN);
  vr3Serial.begin(VR3_BAUD, SERIAL_8N1, VR3_RX_PIN, VR3_TX_PIN);

  BLEDevice::init(BLE_DEVICE_NAME);
  pServer = BLEDevice::createServer();
  pServer->setCallbacks(new GuardServerCallbacks());

  BLEService* pService = pServer->createService(SERVICE_UUID);

  pAlertChar = pService->createCharacteristic(
      ALERT_CHAR_UUID,
      BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_NOTIFY);
  pAlertChar->addDescriptor(new BLE2902());

  pGpsChar = pService->createCharacteristic(
      GPS_CHAR_UUID,
      BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_NOTIFY);
  pGpsChar->addDescriptor(new BLE2902());

  pService->start();

  BLEAdvertising* pAdvertising = BLEDevice::getAdvertising();
  pAdvertising->addServiceUUID(SERVICE_UUID);
  pAdvertising->setScanResponse(true);
  BLEDevice::startAdvertising();

  Serial.println("[BLE] Advertising as \"EmergencySwitch\". Ready.");
}

void loop() {
  // 1. Dispatch deferred push-button interrupt alert immediately
  if (buttonAlertPending) {
    buttonAlertPending = false;
    sendEmergencyAlert("Alert");
  }

  // 2. Continuously feed incoming NMEA sentences to TinyGPS++
  while (gpsSerial.available() > 0) {
    gps.encode(static_cast<char>(gpsSerial.read()));
  }

  // 3. Poll VR3 module every 50 ms
  uint32_t now = millis();
  if (now - lastVr3PollMs >= VR3_POLL_INTERVAL_MS) {
    lastVr3PollMs = now;
    while (vr3Serial.available() > 0) {
      uint8_t response = static_cast<uint8_t>(vr3Serial.read());
      handleVr3Byte(response);
    }
  }

  // 4. Short delay to feed watchdog timer
  delay(LOOP_DELAY_MS);
}
