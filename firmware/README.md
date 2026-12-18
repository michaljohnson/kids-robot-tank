# Firmware

Target board: **DFRobot FireBeetle 2 ESP32-S3-U** (DFR0975-U).

## Arduino IDE settings

| Setting | Value |
| --- | --- |
| Board | ESP32S3 Dev Module |
| USB CDC On Boot | Enabled |
| PSRAM | OPI PSRAM |
| Flash Size | 16MB |
| Partition Scheme | Huge APP |

Board package: [arduino-esp32](https://github.com/espressif/arduino-esp32). Add `https://espressif.github.io/arduino-esp32/package_esp32_index.json` to the Boards Manager URLs.

## Sketches

| Folder | What it does | Status |
| --- | --- | --- |
| `camera_test/` | Opens the Wi-Fi network `Panzer-Cam` (password `panzer123`) and streams the camera to `http://192.168.4.1/stream`. Works without any soldering. | ✅ |
| `robot/` | Main firmware: Xbox controller driving (Bluepad32), encoders, distance and edge sensor stop, lights, horn | 🚧 in progress |
| `ros_mode/` | micro-ROS mode (ROS 2 topics for drive, sensors and odometry) | 🚧 in progress |

## Camera ribbon

The ribbon goes into the connector labelled **CAM** (the one closer to the USB-C port), with the **gold contacts facing up**, away from the board. Lift the black latch, slide the ribbon in flat, and press the latch down.
