# Kids Robot Tank 🤖❄️☀️

**A 3D-printed robot you build together with your child (age 6+).** It has tracks for winter and wheels for summer, a snow plow, a LEGO cargo bed on top and a trailer, and it is driven with an Xbox controller. Almost everything is screwed or plugged together: **no glue, and no soldering** if you buy the motors with cables.

![Kids Robot Tank v2: summer version with wheels (left) and winter version with tracks (right)](media/hero.png)

Built by a parent and her 6-year-old son over the Christmas holidays. Everything you need is in this repository: printable parts, parametric CAD source, wiring, firmware, a shopping list, and a little driving game to practise with.

## What it can do

- **Two versions, one body**: ☀️ summer with four wheels, ❄️ winter with two tracks of printed links.
- **Four motors**, steered like a tank with an **Xbox controller** over Bluetooth, with a turbo button.
- **Snow plow**, **LEGO cargo bed** (real LEGO bricks fit) and a **trailer hitch**.
- **Camera** on the board (OV2640/OV3660), plus optional **distance sensor** (stops before walls), **edge sensor** (stops at stairs) and a **horn**.
- **Safe for kids by design**: fuse in the battery lead, motor voltage limited in software, motors stop when the controller drops out, battery behind a screwed hatch.

## What your child can do

| Task | Who |
|---|---|
| Pick colours, sort the printed parts | 🧒 kid |
| Build the tracks: link + pin, link + pin … (2 × 44) | 🧒 kid · 👩‍🔧 adult melts the pin ends |
| Screw the motors, lid, LEGO bed and plow | 🧒 kid with 👩‍🔧 help |
| Battery, fuse and wiring | 👩‍🔧 adult |
| Flash the firmware | 👩‍🔧 adult |
| Practise in the [driving game](software/driving-game/), then the first real drive | 🧒 kid 🎉 |

## Getting started

1. **Buy the parts**: [docs/shopping-list.md](docs/shopping-list.md) (about CHF 190 for electronics, motors and battery)
2. **Print**: [docs/printing.md](docs/printing.md)
3. **Wire**: [docs/wiring.md](docs/wiring.md)
4. **Build**: [docs/build-guide.md](docs/build-guide.md)
5. **Flash the firmware**: [firmware/README.md](firmware/README.md)

## Repository layout

```
hardware/winter/   tracks version: print files (3MF/STL) + parametric source
hardware/summer/   wheels version: print files + parametric source
firmware/          Arduino firmware for the DFRobot Romeo ESP32-S3
software/          driving game for the browser (practice before the real robot)
docs/              shopping list, printing, wiring, build guide
media/             renders
v1-firebeetle/     the first, smaller tank (FireBeetle 2 ESP32-S3, 2 N20 motors)
```

## Inside

| Winter (tracks) | Summer (wheels) |
|---|---|
| ![](media/robot-v2-winter.png) | ![](media/robot-v2-summer.png) |

## Status

| Part | Status |
|---|---|
| 3D design, summer and winter | ✅ designed; 🔧 to be checked against the real parts before printing |
| Shopping list, wiring, build guide | ✅ |
| Firmware v2 (Romeo, 4 motors, Xbox) | 🚧 written, not yet tested on hardware |
| Camera streaming on v2 | 🚧 planned |
| Driving game | ✅ |
| v1 (FireBeetle tank) | ✅ printed and driven |

## Safety

- **LiPo batteries** are for adults: charge only with a balance charger, in a LiPo bag, never unattended and never overnight. Warm a cold battery to room temperature before charging. Unplug the battery after every drive.
- The **LiPo alarm** on the balance plug (set to 3.5 V per cell) warns before the battery is empty.
- The **5 A fuse** in the battery lead must stay in.
- Screws and filament pins are small parts. Keep them away from younger siblings.
- This is a hobby project. Have someone with electronics experience check your build before the first power-on.

## License

- Firmware and software: [MIT](LICENSE)
- 3D models, documentation and images: [CC BY-SA 4.0](LICENSE-HARDWARE)

## Contributing

Contributions are very welcome, from photos of your build to new accessories. See [CONTRIBUTING.md](CONTRIBUTING.md). Please open pull requests against the **`dev`** branch.

If you build one with your kid, please share a photo. We would love to see it! 💚
