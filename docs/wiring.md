# Wiring (v2, Romeo ESP32-S3)

```
 2S LiPo ──XT60──► pigtail red ──[ 5 A fuse ]──► Romeo VIN (+)
                   pigtail black ─────────────► Romeo GND (−)

 Romeo M1 ── front left motor      Romeo M3 ── front right motor
 Romeo M2 ── rear left motor       Romeo M4 ── rear right motor

 LiPo balance plug ──► LiPo alarm (set to 3.5 V)
```

## 1. Board settings (before anything is connected)

- **PMODE jumper → PH/EN.** The firmware uses one pin for direction and one for speed.
- **JP1:** one battery feeds the board *and* the motors. Check on the DFRobot wiki page for DFR0994 which JP1 position joins VIN and VM, and set it that way.
- **Power switch SW → off.**

## 2. Battery lead with fuse

1. Cut the **red** wire of the XT60 pigtail about 5 cm behind the plug.
2. Strip 10 mm on both ends and on both wires of the fuse holder.
3. Join them with **two Wago 221 connectors**: pigtail red → fuse holder → pigtail red.
4. Put the **5 A fuse** in the holder. The holder clips into its cradle in the body.
5. Red → **VIN**, black → **GND** on the Romeo's power terminal. Tighten and pull gently on each wire.

> ⚠️ Check the polarity twice before the first power-on. Red is plus.

## 3. Motors

Cut the small plug off each motor cable, strip 6–8 mm, twist the strands tight (tinning with a little solder is optional) and screw them into the motor terminals:

| Terminal | Motor |
|---|---|
| M1 | front left |
| M2 | rear left |
| M3 | front right |
| M4 | rear right |

The two wires of a motor can go either way round. If a motor turns backwards on the first test, change `INVERT[]` in the firmware (or swap its two wires).

## 4. Optional sensors and buzzer

They plug into the Romeo's 3-pin headers (signal / 5 V / GND) and the I2C header with jumper wires. Write the pins you used into the top of `firmware/robot_v2/robot_v2.ino` (`BUZZER_PIN`, `EDGE_PIN`, `I2C_SDA`, `I2C_SCL`, `USE_DISTANCE_SENSOR`).

## 5. Camera and antenna

- Camera ribbon into the camera connector, contacts the right way round, latch closed.
- Screw the 2.4 GHz antenna onto its connector. Without the antenna, Bluetooth range is very short.

## 6. LiPo alarm

Plug it onto the battery's balance plug with the **black wire on "−"**. Set the alarm to **3.5 V per cell**. When it beeps, stop driving and recharge. Unplug the alarm after driving, otherwise it slowly drains the battery.

## Motor pins (for the firmware)

| Motor | EN (speed) | PH (direction) |
|---|---|---|
| M1 | IO12 | IO13 |
| M2 | IO14 | IO21 |
| M3 | IO9 | IO10 |
| M4 | IO47 | IO11 |
