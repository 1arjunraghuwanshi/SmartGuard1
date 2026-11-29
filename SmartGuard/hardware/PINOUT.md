# Pinout & Wiring Guide

## ESP32 Peripheral Connections

The ESP32 uses its two additional hardware UART peripherals (`Serial1` and `Serial2`) so the NEO-6M GPS and Elechouse VR3 modules can be read simultaneously without software serial overhead. `Serial` (UART0) is reserved for USB serial debugging at `115200` baud.

| Peripheral Signal | ESP32 Pin | Interface | Notes |
| --- | --- | --- | --- |
| Push button (one side) | `GPIO25` (`D25`) | Digital input | Configured with `INPUT_PULLUP`; other side connected to `GND` (falling-edge ISR) |
| VR3 `RX` | `GPIO27` (`D27`) | `UART2 TX` (`Serial2`) | `9600` baud |
| VR3 `TX` | `GPIO26` (`D26`) | `UART2 RX` (`Serial2`) | **Connected through `4.3 kΩ / 10 kΩ` voltage divider** (`9600` baud) |
| NEO-6M GPS `RX` | `GPIO13` (`D13`) | `UART1 TX` (`Serial1`) | `9600` baud |
| NEO-6M GPS `TX` | `GPIO12` (`D12`) | `UART1 RX` (`Serial1`) | `9600` baud |

## Power Connections

- **ESP32 (`VIN` / `GND`)** ← `5 V` supply (`+` / `-`)
- **Elechouse VR3 (`VCC` / `GND`)** ← `5 V` supply (`+` / `-`)
- **u-blox NEO-6M (`VCC` / `GND`)** ← ESP32 `3V3` pin and common `GND`

## Voltage Divider on VR3 `TX`

Because the Elechouse VR3 module operates at **5 V logic** while the ESP32 GPIO pins are **3.3 V logic**, a resistive voltage divider steps down the `VR3 TX` output before reaching `GPIO26`:

```text
VR3 TX (5 V) ──[ 4.3 kΩ ]──┬──▶ ESP32 GPIO26 (UART2 RX2)
                           │
                       [ 10 kΩ ]
                           │
                          GND
```

$$V_{\text{GPIO26}} = 5\,\text{V} \times \frac{10\,\text{k}\Omega}{4.3\,\text{k}\Omega + 10\,\text{k}\Omega} \approx 3.50\,\text{V}$$

## Circuit Schematic Reference

![Circuit Diagram](../docs/images/fig03_circuit_diagram.jpg)
