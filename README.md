# Kids Robot Tank 🤖🚜

**A small tracked robot you build together with your child (age 6+).** It drives over carpet and outside, can be steered with an Xbox controller, has a camera, a distance sensor and an edge sensor, and carries LEGO bricks on its back. A snow plow and a trailer come as extras.

![Kids Robot Tank](media/render_front.png)

The project was built by a parent and her 6-year-old son over the Christmas holidays. Everything you need is in this repository: the 3D-printable parts, the parametric CAD source, the wiring plan and the firmware.

## What the robot can do

- **Drives on tracks**: two geared motors with encoders, 3D-printed tracks with filament pins.
- **Xbox controller**: drive it like an RC car (Bluetooth).
- **Camera**: live video on a phone through the robot's own Wi-Fi.
- **Sensors**: a distance sensor at the front stops it before walls, and an edge sensor underneath stops it at table edges and stairs.
- **Lights and sound**: two headlights and two glowing eyes (NeoPixels), plus a horn.
- **LEGO cargo bed and trailer**, so real LEGO bricks fit on top.
- **Snow plow**, attached with two screws and removable.
- **micro-ROS mode** for older kids and grown-ups who want to go further with ROS 2.

## What your child can do

Soldering and the battery are jobs for the adult. A 6-year-old can do a lot of the rest:

| Task | Who |
| --- | --- |
| Pick the colours, sort the printed parts | 👦 child |
| Build the tracks: link + pin, link + pin… (56 links) | 👦 child, adult melts the pin ends |
| Press in the lenses for the eyes and headlights | 👦 child |
| Put motors, battery and sensors into the chassis | 👦 child with help |
| Screw on the lid, cargo bed and snow plow | 👦 child |
| Solder the wires | 🧑 adult |
| Flash the firmware | 🧑 adult |
| First test drive, then the LEGO load test | 👦 child 🎉 |

## Repository layout

```
hardware/stl/     ready-to-print STL files (latest version only)
hardware/cad/     parametric Python source (manifold3d) – change sizes and rebuild
firmware/         Arduino firmware for the FireBeetle 2 ESP32-S3
docs/             parts list, printing, wiring, build guide
media/            renders and photos
```

## Getting started

1. **Buy the parts**: [docs/bom.md](docs/bom.md)
2. **Print the parts**: [docs/printing.md](docs/printing.md), about 20 hours of printing in total
3. **Wire and solder**: [docs/wiring.md](docs/wiring.md), about half a day for a first-time solderer
4. **Assemble**: [docs/build-guide.md](docs/build-guide.md)
5. **Flash the firmware**: [firmware/README.md](firmware/README.md)

## Inside the robot

| Chassis floor | Electronics deck | Lid (underside) |
| --- | --- | --- |
| ![](media/layer1_chassis.png) | ![](media/layer2_deck.png) | ![](media/layer3_lid.png) |

## Status

| Part | Status |
| --- | --- |
| 3D parts (chassis, lid, deck, tracks, wheels, cargo bed, trailer, plow) | ✅ printed and fit-tested |
| Camera test firmware | ✅ |
| Wiring plan | ✅ |
| Main firmware (Xbox driving, sensors, lights, sound) | 🚧 in progress |
| micro-ROS mode | 🚧 in progress |

## Changing the design

All parts are generated from Python, so nothing has to be edited in a CAD program:

```bash
pip install manifold3d trimesh numpy
cd hardware/cad
python build_release.py      # writes every STL into hardware/stl
```

Sizes such as the LEGO stud diameter (`STUD_R` in `tank_base.py`) or the lens fit are plain constants at the top of the files.

## Safety

- The LiPo battery must have a protection circuit (PCM). Charge it only under supervision, and never leave it charging overnight.
- Soldering irons and hot glue are hot. Those steps are for adults.
- Screws and filament pins are small parts. Keep them away from younger siblings.

## License

- Firmware and CAD scripts: [MIT](LICENSE)
- 3D models, documentation and images: [CC BY-SA 4.0](hardware/LICENSE)

If you build one with your kid, please share a photo. We would love to see it! 💚
