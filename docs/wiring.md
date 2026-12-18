# Wiring

Wires are soldered **directly** to the boards, with no pin headers and no Dupont plugs. That keeps the body flat. Power is distributed by two small "stars": one 3V3 bundle and one GND bundle, each made of several wires soldered together and covered with heat shrink.

## Pin plan (FireBeetle 2 ESP32-S3)

| FireBeetle pin | GPIO | Goes to |
| --- | --- | --- |
| SCK | 17 | TB6612 **PWM1** (left motor speed) |
| MO | 15 | TB6612 **DIR1** (left motor direction) |
| MI | 16 | TB6612 **PWM2** (right motor speed) |
| D7 | 9 | TB6612 **DIR2** (right motor direction) |
| D6 | 18 | Left encoder **A** |
| D3 | 38 | Left encoder **B** |
| D12 | 12 | Right encoder **A** |
| D11 | 13 | Right encoder **B** |
| A5 | 11 | VL53L0X **D** (SDA) |
| A4 | 10 | VL53L0X **C** (SCL) |
| D10 | 14 | TCRT5000 **DO** |
| TX | 43 | NeoPixel chain **DIN** |
| RX | 44 | Buzzer **I/O** |
| 3V3 | – | 3V3 star |
| GND | – | GND star |

⚠️ **Do not use** SDA, SCL (camera I²C), D5, D9, D2, A0–A3, D14, D+ or D−. They are used by the camera, the boot pin or USB.

## Power

```
Battery red  ──► switch (middle pin) ──► switch (outer pin) ──┬─► FireBeetle "+" pad (Li-ion, underside)
                                                              └─► TB6612 VM
Battery black ─────────────────────────────────────────────────┬─► FireBeetle "−" pad (Li-ion, underside)
                                                              └─► TB6612 GND (motor side)
```

- The FireBeetle charges the battery over USB-C, but only while the **switch is ON**.
- **3V3 star**: FireBeetle 3V3 → TB6612 VCC, both encoder VCCs, VL53L0X +, TCRT5000 VCC, NeoPixels, buzzer.
- **GND star**: FireBeetle GND → TB6612 GND (logic side), encoders, VL53L0X, TCRT5000, NeoPixels, buzzer.

## Motors and encoders

The 6-wire motor cable plugs into the motor's encoder board. Cut off the loose end and solder it in. On our motors the colours were:

| Wire | Encoder board | Goes to |
| --- | --- | --- |
| white | M1 | TB6612 M1+ (left) / M2+ (right) |
| red | M2 | TB6612 M1− (left) / M2− (right) |
| **black** | **VCC** | 3V3 star |
| green | A | FireBeetle D6 (left) / D12 (right) |
| yellow | B | FireBeetle D3 (left) / D11 (right) |
| **blue** | **GND** | GND star |

⚠️ **Here black is plus and blue is minus.** Before soldering, check your cable with the multimeter's continuity beep: touch the bare blue wire and the pad marked GND on the encoder board. Swapped motor wires or swapped A/B do no harm, because the firmware can flip them. Swapped VCC/GND can destroy the encoder.

**First power-up:** solder one motor first, switch on, and touch its encoder board. If it gets warm, switch off at once and swap black and blue.

## NeoPixel chain

```
TX ─► headlight L ─► headlight R ─► eye R ─► eye L
```

Every LED gets 3V3 and GND. DIN of the next LED connects to DOUT of the previous one. The wires up to the eyes in the lid are about 20 cm long, so the lid can be opened.

## Suggested wire lengths

| Connection | Qty | Length |
| --- | --- | --- |
| FireBeetle ↔ TB6612 signals | 4 | 7 cm |
| FireBeetle → TCRT / first LED | 2 | 10 cm |
| Headlight L → headlight R | 3 | 7 cm |
| Headlights → eyes in the lid | 3 | 20 cm |
| Eye R → eye L | 3 | 5 cm |
| FireBeetle → buzzer in the lid | 1 | 20 cm |
| Battery → switch in the lid | 2 | 20 cm |
