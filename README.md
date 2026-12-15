# AgriSense

LoRa-based agricultural telemetry using two ESP32 nodes and a Raspberry Pi dashboard.

## System

The Ground Unit sends simulated temperature, humidity, water-tank level, light intensity, soil moisture, rain status and battery voltage over a 433 MHz LoRa link. The Master Unit acknowledges packets, adds RSSI and SNR, and forwards the data to a Raspberry Pi over UART. The Pi validates the packet and serves a local Flask dashboard.

## Verified prototype results

- Seven telemetry fields decoded end to end.
- Observed communication range: approximately 4–5 m with the current hardware and antenna setup.
- Sample packet delivery: 12 of 15 Master packets, 80%.
- Packets 4–7 matched across Ground, Master and Raspberry Pi logs.
- Dashboard stale-data warning demonstrated.
- A Ground-side timeout can occur even when the Master and Pi receive the packet because the return ACK can be lost.

These are prototype observations. They are not a controlled 100 m field trial.

## Hardware

- 2 × ESP32 DevKit CP2102
- 2 × SX127x 433 MHz LoRa modules and antennas
- Raspberry Pi 4 gateway
- Two laptops for the Ground simulator and local monitoring

LoRa wiring on both ESP32 boards uses SCK 18, MISO 19, MOSI 23, NSS 5, RESET 14, DIO0 26, 3.3 V and GND. Master UART2 uses TX GPIO 17 and RX GPIO 16 at 115200 baud.

## Repository layout

- `firmware/` — Ground and Master Arduino sketches
- `gateway/` — Python simulator, Flask gateway and dashboard HTML
- `docs/evidence/` — screenshots from the prototype run
- `presentation/` — final LaTeX report and 13-slide presentation

## Running the prototype

On the Ground computer, close Arduino Serial Monitor and run `python gateway/sensor_simulator.py COM9`.

On the Raspberry Pi, connect the Master UART and run `python3 gateway/app.py`. Open `http://<PI-IP>:5000` from a device on the same network.

## Limitations and next steps

The current sensor readings are simulated, history is held in memory, and radio packets are not authenticated or encrypted. Next steps are physical sensor calibration, a controlled distance/PDR test, persistent storage and Grafana integration.

