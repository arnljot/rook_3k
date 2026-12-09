# Rook 3K

![Rook 3K](logo/rook3k_lockup.svg)

A 3D-printable tower case for the Amiga DeniseITX Mini-ITX mainboard.

![Rook 3K seen from four angles](out/rook3k_overview.png)

![Rear panel with an opening for each connector, Zorro slots and DC jack](out/rook3k_rear_panel.png)

![Rook 3K shaded, seen from the front and from the rear](out/rook3k_shaded.png)

*Renders of the v0.46 CAD model with the default configuration.*

The design is a tribute to the Commodore Amiga 3000 desktop case and to the Checkmate 1500 Plus case, which is itself a tribute to the same Amiga 3000. The name follows from that: the rook is the tower among the chess pieces, and 3K is 3000.

A small volume has been desirable but never an absolute goal. Aesthetics and the creator's own configuration and preferences have guided the design.

## Mainboards

The DeniseITX from Enterlogic is the board in focus, and the one the case has been built and test fitted around. The creator also wants owners of the Alicia 1200 to be able to get a case, so `mainboard=alicia_itx` gives a rear panel for that board.

From there it is natural that the tower takes Mini-ITX boards in general, and the Amiga family of Mini-ITX boards in particular. `mainboard=pc_itx` gives a rear panel with the standard I/O aperture and a recess for a loose I/O shield. That is the way in for the next-generation Amiga boards of this size, the Eyetech MicroA1-C and the ACube Sam440ep. The Ironclad boards for MiSTer are in mind as well, and support for them will be developed.

Only the DeniseITX has been tried in the case so far. The room above the board is laid out for the DeniseITX, so check the height of coolers and cards on other boards before printing.

## Tower or desktop

![Rook 3K as a desktop case, seen from the front and from the rear](out/rook3k_desktop.png)

*Render with `case_orientation=desktop`.*

`case_orientation=desktop` gives the same case laid on its right side, with the mainboard flat at the bottom and the disk slot lying down. The foot and the air intake move from the bottom wall to the right wall, which is the wall the mainboard is mounted on, and the foot is as large as that wall. Only the U-bracket and the foot differ from the tower.

The model is always built as a tower, and every option that says left, right, top, bottom, height or width means the tower. The desktop case is a special mode of it: a tower that has fallen over.

## Status

Work in progress, version 0.46. A complete case has been printed and assembled around a DeniseITX, at the 117 mm width the case had until v0.37. That verified the switch plate and the mainboard mounting holes in the U-bracket, the rear panel with plugs in every port and the jack screws of the D-sub connectors in, the Zorro openings and the DC jack, the floppy shelf in the side panel, the disk slot and the eject button against a Chinon FZ-354, and the power and reset buttons. It also showed that the case was too narrow for a DeniseITX with an accelerator: a TF534 with a disk on module stands 49 mm above the board and met the floppy drive. Since v0.38 the case is 125 mm wide and keeps 50 mm free above the mainboard, set with `mainboard_clearance`. The LED windows were too short for 5 mm LEDs and are longer. A case at the new width has since been printed and assembled. In v0.39 the two front screws of the foot moved 17 mm back, because the head of the right one met the lower switch. The desktop orientation is new in v0.39 and has not been printed. In the assembled case the power and reset buttons scraped in their openings. v0.41 guides them with ribs, and a printed test piece with the new buttons runs clean and lets a clicky switch click on every press. In the assembled case at 125 mm, with the front panel of v0.45, the power and reset buttons run clean in a full front as well, and the click of a TTC Brother V2 is no longer masked by other noise. In the assembled case a disk was hard to push all the way in, because the slot in the front is narrower than a finger. v0.45 adds a finger slot at the middle of the disk slot. The default, `pocket`, is verified in the assembled case, with the front panel, the side panel and the eject button of v0.45. The flat front, `chamfer_recess_enable=false`, has never been printed. Since v0.46 it has the floppy drive 10 mm further forward, in a pocket in its back. `psu=flexatx_top` and `psu=flexatx_bottom` are new in v0.40, for a Flex ATX power supply in a taller case. They have not been printed, and the opening for the supply in the rear panel is an estimate from a drawing. The recess for the VGA connector was too shallow at first and has been set with a test gauge. That cut-out is optional and off by default. `mainboard=alicia_itx` gives a rear panel for the Alicia 1200. Its cut-outs follow an I/O shield that was made for the Alicia and is in use with real boards, but they have not been tried with a board in this case yet. Alicia boards exist with two different joystick connectors, chosen with `alicia_backplane`. See [CHANGELOG.md](CHANGELOG.md).

## Printing

The case is designed for PLA on a Bambu Lab H2D, which is the printer it has been laid out and sliced for. The Bambu Studio project in the repository root uses the H2D bed.

It should also fit printers with a build volume of about 254 x 254 x 254 mm, such as the common 256 mm class. This has been checked against the part dimensions only, not by printing.

| Part | Footprint on the bed | Height |
|---|---|---|
| U-bracket | 227 x 196 mm | 121 mm |
| Left side panel | 227 x 196 mm | 64 mm |
| Front panel | 227 x 125 mm | 13 mm |
| Rear panel | 227 x 125 mm | 13 mm |
| Foot | 207 x 117 mm | 14 mm |

The longest dimension is 227 mm, which leaves about 13 mm of margin on each side of a 254 mm bed. Things to watch on a smaller printer:

- There is little room for a brim or a skirt around the U-bracket and the side panel. Corner lifting on these large flat parts has to be handled by bed adhesion rather than a wide brim.
- Some printers reserve part of the bed, for example a corner for the purge line or the nozzle wipe. Check that the 227 x 196 mm footprint clears it.
- `src/make_3mf.py` takes the bed size from the template project, so a template saved for the smaller printer gives plates laid out for that bed.

Printers with a bed shorter than 227 mm in both directions cannot print the main parts without splitting them.

### Supports and orientation

The parts are laid out to print without supports. Bambu Studio still warns that the U-bracket has a floating cantilever. That is the lower front rib, which stops 18 mm above the bed to make room for the power and reset switches. Its underside is 10 x 11 mm and hangs from the bottom wall. It prints well enough without support. The underside is rough, but it faces the inside of the case and is not seen.

For a cleaner result, enable supports, and the warning goes away. With supports the U-bracket can also be turned another way on the bed. As laid out, the rounded corners along the bed are built from flat layers and show steps, and another orientation can give smoother corners at the cost of support marks elsewhere. That trade-off is left to you.

The pockets in the rear ribs of the U-bracket, where the bosses of the rear panel key in, also print with a small bridge when no support is used. The bridge sags a little. The pockets have 0.5 mm of clearance on each side of the boss to take that up, and the screw centres the rear panel when it is tightened. If the rear panel still goes in stiffly, trim the pockets lightly with a sharp knife.

`rook_corner_radius=0` in `config.txt` gives square corners instead, for those who would rather add their own rounding or chamfer, or none.

## Hardware

Every screw in the case is the same: M3 x 6 with a cylinder head and hex socket (ISO 4762). Each one has 3 mm of material under the head and 3 mm in a heat-set insert. Heads up to 6 mm in diameter fit the counterbores.

| Where | Screws | Inserts |
|---|---|---|
| Front panel to U-bracket, from the inside | 4 | 4, in the front panel |
| Rear panel to U-bracket, from the inside | 4 | 4, in the rear panel |
| Left side panel, from the outside | 4 | 4, in the U-bracket |
| Foot, from the inside | 4 | 4, in the foot |
| Mainboard | 4 | 4, in the U-bracket |
| Floppy drive | 3 | none, into the drive |
| Zorro blanking covers | 2 | 2, in the rear panel |
| SSD, optional | 4 | none, into the drive |

That is 25 screws and 22 inserts for the default configuration. The only screws that show are the four in the left side panel. They sit in counterbores that take a printed plug, held by a small piece of double-sided tape. The hole in the plug is for a needle to lift it out again.

Assembly order matters, because the front and rear panel screws are driven from the inside along the depth of the case. Fit the front panel and the rear panel to the U-bracket before the mainboard goes in. A hex key reaches the screws where a screwdriver does not.

The model is designed for M3 x 3.0 brass heat-set inserts from [CNC Kitchen](https://cnckitchen.com). The insert holes are 4.0 mm in diameter and 4.5 mm deep, with a narrower relief behind the insert for the screw. The `heatinsert_` keys in `config.txt` can be changed to suit other inserts.

The power and reset buttons are intended to press ordinary MX-style mechanical keyboard switches. The two switches snap into a plate in the U-bracket with 14 x 14 mm cut-outs, and the printed buttons sit on the switch stems. Keyboard switches are momentary. Power sits below reset, so the larger button is at the bottom, nearest the corner of the case, and `button_front_order=power_top` swaps the two buttons without moving the switches. A button is a 19 mm long lever on the switch stem, so each opening in the front has guide ribs along the travel, with 0.15 mm of clearance. The buttons are printed lying on their side, so the layers run along the travel, and they need support under the round boss with the cross socket. At rest there is 0.6 mm between the foot of the button and the back of the front, so the switch decides where the button rests and its stem always returns all the way. A click bar only resets at the very top of the travel, and without that gap a TTC Brother V2 clicked on the first press only. The plate `button_test` in the Bambu Studio project has a small front, a small switch holder and the two buttons, for trying switches and fit without printing the case. The holder pushes into a collar on the back of the small front. The switch plate and the fit of the switches are verified in a test print of the U-bracket, and so are the four mainboard mounting holes. The switch pins point towards the front edge of the mainboard with a few millimetres to spare, so solder the wires to the side of the pins, and clip off the plastic locating pegs on the switch if they are in the way.

The front panel is the face plate of the floppy drive, so the eject button is a printed part, `button_eject.step`. A Chinon FZ-354 without face plate has a sheet metal hook where the button goes. The button is a press fit on that hook: a lip goes down behind the bent strip and the tongue of the hook goes up into the button. Put the button on the drive first. Then set the front edge of the side panel against the case and swing the rear edge in, as if it were hinged at the front, so the button threads into its cut-out. The sheet metal measures 0.45 to 0.55 mm, so `eject_test_buttons.step` has the button with 0.5, 0.6 and 0.7 mm slots, marked with one, two and three notches. Print it to find the fit. The buttons stand on end on the plate and need support under the lip. The position of the button is verified in a complete case. The model keeps 2.6 mm between the drive and the front panel. In the assembled case it measured nearer 2 mm, which leaves the button little room, so the drive cannot sit further forward.

At the middle of the disk slot the front has a finger slot, so a finger can follow a disk all the way in. `floppy_finger_slot=pocket`, the default, is a recess on each side of the slot with a ramp down to the edge of the slot, as on an Amiga 3000. `ramp` is the ramp alone, as on a Checkmate A1500 Plus. With both the slot keeps its width, and only looks wider. `notch` widens the slot right through the front, and `none` leaves a plain slot.

A flat front, `chamfer_recess_enable=false`, is solid where the other front has its recess. So that the disk slot does not become a shaft 12.5 mm deep, the drive then sits 10 mm further forward, in a pocket in the back of the front. The plastic in front of the drive, the eject button's fit and the finger slot are the same as with the chamfer. The side panel has the mounting holes 10 mm further forward and the eject button is 10 mm shorter, so those two parts belong to the front they were made with. The side panel still swings in from the front edge. `images/rook3k_flat_front.png` shows the flat front.

The floppy mounting holes in the side panel shelf are verified with the printed test gauge against a Chinon FZ-354 without face plate. Other drives may have the holes at another height, which is set with `floppy_mount_hole_height` in `config.txt`.

## Contents

- `src/rook3k.py` is the parametric CadQuery model. Running it writes the STEP files.
- `src/make_3mf.py` writes a Bambu Studio project with one build plate per part. It needs a `bambu_template.3mf` saved from your own Bambu Studio.
- `config.txt` holds the options that can be changed without editing the model: the mainboard, the case size, floppy drive, buttons, Zorro slots, feet and more.
- `src/render.py` draws the pictures on this page from the model.
- [src/README.md](src/README.md) explains how to run the scripts, which arguments they take and what each option in `config.txt` does.
- `out/` holds the exported STEP files, one per part plus the full assembly, and the renders.
- `rook3k_v0.46.3mf` is the Bambu Studio project for v0.46 with the default configuration, for the Bambu Lab H2D.
- `images/` holds pictures of variants of the case with their outer dimensions, drawn with `src/dimension_picture.py`.
- `logo/` holds the logo as SVG: the mark, a lockup with the name, and a badge version for the 25 mm recess in the front panel. The lettering is Space Grotesk, converted to outlines. `rook3k_social_preview.png` is the 1280 x 640 picture used as the social preview of the repository.

## Trivia

The Rook 3K name has three inspirations. Two are superior, beautiful and legendary cases, the Amiga 3000 and the Checkmate 1500 Plus. The third is a game where the number of possible games is close to endless, and where legend has the inventor ask for one grain on the first square of the board, two on the second, four on the third and so on.

The case has a little of the same. As of v0.46, the choice of mainboard, Zorro slots, Alicia rear panel, buttons and their order, LED windows, foot, front styling, badge recess, floppy drive and its finger slot, rear ports, SSD mount, power supply, and tower or desktop gives 1,843,200 different cases. That is before any change to the height, width and depth, which are free as well.

## Credits

Designed by Arnljot Arntsen. The CAD model was written with Claude Fable 5.2 (Anthropic) as an AI tool, under the designer's direction. All design decisions and all responsibility for the design rest with the designer.

## License

Copyright (C) 2026 Arnljot Arntsen.

This source describes Open Hardware and is licensed under the CERN-OHL-S v2. You may redistribute and modify this source and make products using it under the terms of the CERN-OHL-S v2. The full text is in [LICENSE](LICENSE).

This source is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE. Please see the CERN-OHL-S v2 for applicable conditions.

Source location: https://github.com/arnljot/rook_3k

As per CERN-OHL-S v2 section 4, should you produce hardware based on this source, you must where practicable maintain the source location visible on the product or in its documentation.
