# Shopping list (v2, Romeo ESP32-S3)

Everything here is plug-in or screw-in. **No soldering is needed** if you use the motors with cables.
Prices are from Swiss shops in December 2026 and only a guide. Any shop that sells the same part works.

## Electronics

| # | Part | Qty | Where we bought it | Price (CHF) |
|---|---|---|---|---|
| 1 | **DFRobot Romeo ESP32-S3** robot board (DFR0994), with camera and antenna | 1 | Bastelgarage 425693 | 47.90 |
| 2 | **TT gear motor 6 V, 200 rpm, with cable** (Makeblock 81320) | 4 | Galaxus 69637949 | 4 × 16.53 |
| 3 | **Jumper wire set** Dupont 20 cm, 60 pcs (F-F, M-F, M-M) | 1 | Bastelgarage 420025 | 8.90 |
| 4 | **2S LiPo 7.4 V, 2200 mAh, XT60**, soft case, max. 108 × 35 × 15 mm (we use LemonRC XT 2200) | 1 | Galaxus 24449884 | ≈ 20 |
| 5 | **XT60 pigtail**, male, 14 AWG (the plug that fits the battery) | 1 | Galaxus | ≈ 5 |
| 6 | **LiPo voltage alarm** 1S–8S, plugs on the balance lead | 1 | Galaxus 3518725 | 13.80 |
| 7 | **In-line fuse holder for mini blade fuses** | 1 | Galaxus 14485678 | 5.70 |
| 8 | **Mini blade fuse 5 A** | 1 (+ spares) | Galaxus 25200429 (assortment) | – |
| 9 | **Wago 221 lever connectors**, 2-way | 2 | hardware store | ≈ 2 |

> **Cheaper motor option:** the yellow TT motor 1:48 *with wheel* (Bastelgarage 420327, CHF 4.90) is the same motor without cable. It needs 2 solder joints per motor.

### Optional sensors

| Part | Qty | What it does |
|---|---|---|
| VL53L0X time-of-flight distance sensor | 1 | stops the robot before walls |
| TCRT5000 line/edge sensor module | 1 | stops the robot at table edges and stairs |
| Active buzzer module (3.3–5 V) | 1 | horn on the **A** button |

They connect with the jumper wires. The robot also drives without them.

## Screws and small parts

| Part | Qty |
|---|---|
| M3 × 30 countersunk screws + M3 nuts (motors) | 8 + 8 |
| M3 × 6–8 screws (board, sensors, camera clamp, buzzer, hitch) | about 16 |
| M3 screws for lid, LEGO bed and plow (+ 4 nuts for the plow) | 12 + 4 |
| Cable ties, small | about 5 |
| Hook-and-loop strap (holds the battery) | 1 |

The screw lengths are estimates until the first robot is assembled.

## 3D printing

About 300–400 g of **PLA** in the colours you like. We used black (body, lid), green (LEGO bed), blue (plow) and orange (hatch, hitch). See [printing.md](printing.md).

## Tools you need anyway

- A **LiPo charger with 2S balance port** (for example SkyRC iMAX B6mini) and a **LiPo bag**
- Small screwdriver, side cutter, wire stripper
- Optional: soldering iron, only to tin the wire ends
