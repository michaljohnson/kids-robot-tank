# Parts list (BOM)

All of these parts were bought in Switzerland (Galaxus, Digitec, Bastelgarage). They are standard parts and also available from DFRobot directly or from other electronics shops.

## Electronics

| Qty | Part | Notes |
| --- | --- | --- |
| 1 | **DFRobot FireBeetle 2 ESP32-S3-U** (DFR0975-U) with OV2640 camera and external antenna | Brain, Wi-Fi + Bluetooth, camera connector, LiPo charger on board |
| 1 | **DFRobot Fermion TB6612FNG motor driver** (DRI0044) | DIR + PWM per motor |
| 2 | **DFRobot FIT0481** micro metal gear motor with encoder, 6 V, ~530 RPM, 30:1 | Comes with a 6-wire cable (JST plug on the motor side) |
| 1 | **DFRobot Gravity VL53L0X ToF distance sensor** | I²C, front sensor |
| 1 | **TCRT5000 IR module** (VCC/GND/DO/AO) | Edge sensor under the floor |
| 4 | **WS2812B NeoPixel** single-LED boards (~10 mm) | 2 headlights + 2 eyes |
| 1 | **Buzzer module** (VCC/GND/I/O) | Horn |
| 1 | **Slide switch** (SPDT or DPDT) | Main power |
| 1 | **1S LiPo 3.7 V, ~1850 mAh, 50 × 33 × 10 mm, with protection circuit** (e.g. Akyga LP103451) | Must fit the 50 × 33 × 10 mm bay |
| 1 | Xbox Wireless Controller (Bluetooth model) | Any Xbox One S / Series controller |

## Small parts

| Qty | Part | Used for |
| --- | --- | --- |
| ~6 | M2 × 10 mm self-tapping screws | Lid and cargo bed |
| 2 | M2 × 12 mm self-tapping screws | Snow plow |
| 4 | M3 × 12–16 mm screws + nuts | Idler wheels, trailer axle, trailer hitch |
| ~1 m | 1.75 mm filament (any) | Track pins |
| | Thin stranded wire (0.14–0.25 mm²) in several colours | Wiring |
| | Heat-shrink tubing, hot glue, double-sided foam tape | |

## Tools

- Soldering iron (temperature controlled) and lead-free solder
- Wire stripper and side cutter
- Multimeter (continuity beep)
- Small Phillips and flat screwdrivers
- Hot-glue gun
- 3D printer with at least a 140 × 120 mm bed (we used a Bambu Lab H2S)

## Software

- [Arduino IDE](https://github.com/arduino/arduino-ide) with [arduino-esp32](https://github.com/espressif/arduino-esp32)
- [DFRobot_AXP313A](https://github.com/DFRobot/DFRobot_AXP313A) (camera power)
- [Bluepad32](https://github.com/ricardoquesada/bluepad32) (Xbox controller)
- [Adafruit NeoPixel](https://github.com/adafruit/Adafruit_NeoPixel)
- [Pololu VL53L0X](https://github.com/pololu/vl53l0x-arduino)
- Optional: [micro_ros_arduino](https://github.com/micro-ROS/micro_ros_arduino)
