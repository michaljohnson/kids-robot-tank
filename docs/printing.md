# Printing (v2)

> ⚠️ **Measure first.** Several sizes (motor holes, sensor holes, camera, trailer hitch) are still estimates. Wait until your parts have arrived and compare them with the design before you print the body. The track links can be printed any time.

The print files are ready-made plates for Bambu Studio, OrcaSlicer or PrusaSlicer (`.3mf`, with walls, infill and supports already set). Material: **PLA**, 0.4 mm nozzle, 0.2 mm layers.

## Winter (tracks) – `hardware/winter/print/`

| File | Parts | Colour |
|---|---|---|
| `robot-v2-winter-plate-1-pla.3mf` | lid with fenders | black |
| `robot-v2-winter-plate-2-pla.3mf` | robot body | black |
| `robot-v2-winter-plate-3-pla.3mf` | LEGO cargo bed, trailer hitch, power hatch, camera clamp | green, orange, orange, grey |
| `robot-v2-winter-plate-4-pla.3mf` | snow plow | blue |
| `sprocket-print-4x.stl` | track sprocket, **print 4** | grey |
| `track-links-28x.stl` | 28 track links, **print 4 plates** (= 112, you need 88) | black |

## Summer (wheels) – `hardware/summer/print/`

| File | Parts | Colour |
|---|---|---|
| `robot-v2-summer-plate-1.3mf` | lid with fenders | black |
| `robot-v2-summer-plate-2.3mf` | robot body, power hatch | black, orange |
| `robot-v2-summer-plate-3.3mf` | LEGO cargo bed, trailer hitch, camera clamp | green, orange, grey |
| `robot-v2-summer-plate-4.3mf` | snow plow | blue |

The summer version uses the wheels that come with the yellow TT motors (67 mm).

## Track links

Each track is a loop of **44 links** (10 mm pitch, 12 mm wide). Join them with pieces of **1.75 mm filament cut to 12 mm**: push a pin through, then briefly touch both ends with a soldering iron so they mushroom into little rivets. The holes are tight on one link and loose on the next, so the joint turns freely.

## Changing the design

`hardware/*/source/` holds the parametric source (Partdown) of every part. Sizes such as wall thickness, hitch height or track width are named values at the top of each file.
