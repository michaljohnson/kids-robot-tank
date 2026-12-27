# Printing

The default settings work for every part: **PLA, 0.2 mm layers, 3 walls, 25 % infill, no supports.** Every STL is already oriented for printing. Put each colour or material on its own plate, and never mix PLA and PETG on one plate.

| File | Qty to print | Colour (ours) | Notes |
| --- | --- | --- | --- |
| `01_chassis.stl` | 1 | black | Biggest part, best printed overnight |
| `02_lid.stl` | 1 | black | Top face on the bed |
| `03_electronics_deck.stl` | 1 | black | |
| `04_front_face_decor.stl` | 1 | black | Optional decor plate, glued onto the front |
| `05_drive_sprocket_x2.stl` | **2** | black | |
| `06_idler_wheel_x2.stl` | **2** | black | |
| `07_track_links_28x_print_twice.stl` | **2** (= 56 links) | black | One plate = one track. Print a few spare links too |
| `08_cargo_bed_LEGO.stl` | 1 | green | Fits real LEGO bricks |
| `09_snow_plow.stl` | 1 | blue | Prints without supports |
| `10_trailer.stl` | 1 | red | LEGO studs on top |
| `11_trailer_wheel_x2.stl` | **2** | black | |
| `12_lenses_front_x2_PETG.stl` | 1 | clear PETG | Headlights |
| `13_lenses_lid_x2_PETG.stl` | 1 | clear PETG | Eyes in the lid. The lid holes come out slightly bigger, so these plugs are a bit thicker |

For the clear PETG lenses, use the PETG profile and a textured PEI plate (or glue stick on smooth PEI).

## Tracks

Each track has 28 links. They are joined with **1.75 mm filament pieces cut to 12 mm**: push a pin through, then briefly touch both ends with the soldering iron so they mushroom into little rivets. The holes are tight on one link and loose on the next, so the joint turns freely.

## If something does not fit

All fits are constants in `hardware/cad/`. Change the value and rebuild:

| What | Constant | File |
| --- | --- | --- |
| LEGO bricks too loose or too tight | `STUD_R` | `tank_base.py` |
| Track pin too loose or too tight | `PIN_TIGHT` / `PIN_LOOSE` | `tank_base.py` |
| Lenses fall out | plug radius in `eye_lens()` | `build_release.py` |
