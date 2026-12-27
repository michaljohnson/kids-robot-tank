# Firmware

| Folder | Board | What it does | Status |
|---|---|---|---|
| `robot_v2/` | DFRobot Romeo ESP32-S3 | Xbox controller drives 4 motors; turbo, horn, sensor stops, safety stops | written, **not yet tested on hardware** |
| `../v1-firebeetle/firmware/` | FireBeetle 2 ESP32-S3 | firmware of the first, smaller tank | v1 |

## Setup (Arduino IDE)

1. **Settings → Additional boards manager URLs**, add
   `https://raw.githubusercontent.com/ricardoquesada/esp32-arduino-lib-builder/master/bluepad32_files/package_esp32_bluepad32_index.json`
2. **Boards Manager** → install **esp32_bluepad32**.
3. **Tools → Board → esp32_bluepad32 → ESP32S3 Dev Module**, USB CDC On Boot = Enabled, Flash Size = 16MB, PSRAM = OPI PSRAM.
4. Only if you use the distance sensor: **Library Manager** → install **VL53L0X** (Pololu) and set `USE_DISTANCE_SENSOR 1`.
5. Connect the Romeo by USB-C and upload `robot_v2/robot_v2.ino`.

[Bluepad32](https://github.com/ricardoquesada/bluepad32) handles the controller.

## Controls

| Input | Action |
|---|---|
| Left stick | drive and steer |
| RB (hold) | turbo |
| B | stop immediately |
| A | horn (with buzzer) |

To pair, hold the small pairing button on top of the Xbox controller until the logo blinks fast. The controller rumbles once when it is connected.

## Safety in the firmware

- Motors stop when the controller disconnects or goes silent for 0.5 s.
- Motor voltage is capped at about **6 V** (TT motors are rated 3–6 V; a full 2S battery has 8.4 V).
- Speed ramps up and down gently to protect the plastic gears.
- Optional sensors block forward driving near walls and edges; reversing and turning still work.
- The Romeo cannot measure battery voltage. The **LiPo alarm** on the balance plug does that job.

## First test

Lift the robot so the tracks are in the air. Push the stick forward: all four motors should turn the "forward" way. Fix any motor that turns backwards with `INVERT[]` at the top of the sketch.
