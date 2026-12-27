# Build guide

Do a dry fit before you solder or glue anything. Put every part in place, check it, then take it out again.

## 1. Tracks (child 👦)

1. Lay out 28 links in a row.
2. Push a 12 mm piece of 1.75 mm filament through each joint.
3. An adult briefly touches both pin ends with the soldering iron to make small rivets.
4. Close the loop. Build the second track the same way.

## 2. Chassis floor: layer 1

![](../media/layer1_chassis.png)

| Part | Where |
| --- | --- |
| Left motor | Rear left cradle, shaft out through the side wall |
| Right motor | Front right cradle, shaft out through the side wall |
| Battery | Bay in the middle; the cable leaves through the notch at the rear right |
| Edge sensor (TCRT5000) | On the two small rests at the front of the floor, looking down through the window |
| Distance sensor (VL53L0X) | Slide it from the top into the two rails behind the front wall, chip facing forward |
| Camera | Behind the upper window in the front wall, held with a dot of hot glue |
| Headlight NeoPixels | Behind the two lenses in the front wall, hot glue |

The motors are staggered: the left one drives the **rear** sprocket and the right one drives the **front** sprocket. The other wheel on each side is an idler on an M3 screw.

## 3. Electronics deck: layer 2

![](../media/layer2_deck.png)

- The deck rests on the side rails and holds the battery down.
- **FireBeetle**: on the front standoffs, with the USB-C port right behind the hole in the front wall. You can charge and flash without opening the robot.
- **TB6612**: in the rear corner between the four small stops.
- Fix the deck only at the very end, after everything works. Use two dots of hot glue per rail or double-sided foam tape (no rattling). Hot glue comes off again with a few drops of isopropyl alcohol.

## 4. Lid: layer 3

![](../media/layer3_lid.png)

- **Switch**: hot-glue it underneath, with the lever sticking up through the slot.
- **Buzzer**: under the 3 × 3 sound holes.
- **Eye NeoPixels**: under the two eye lenses.
- The lid is held by 4 × M2 screws. The cargo bed sits on top and uses three of the same screw holes.

## 5. Wheels and tracks

- Push the drive sprockets onto the motor shafts.
- Screw the idlers on with M3 screws. The slot lets you tension the track.
- Put the tracks on.

## 6. Extras

- **Snow plow**: slide it under the front of the floor and fix it with 2 × M2 × 12 screws from below. It is removable.
- **Trailer**: one M3 screw is the hitch pin at the rear tongue, and another M3 screw is the wheel axle.
- **Decor front**: glue it onto the front wall at the end.

## 7. First power-up

1. Switch ON with USB disconnected, and watch for heat or smell. If anything gets warm, switch off.
2. Touch each encoder board: it must stay cold.
3. Flash the firmware (see [firmware/README.md](../firmware/README.md)).
4. Lift the robot so the tracks hang free, and test both motors before the first real drive.
