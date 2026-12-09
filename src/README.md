# Scripts

Both scripts are run from the repository root. They need Python 3 with [CadQuery](https://cadquery.readthedocs.io) and NumPy. The model was developed with CadQuery 2.8.

```bash
pip install cadquery numpy
```

## rook3k.py

The parametric model. Running it writes one STEP file per part, the test gauge for the floppy mounting holes, a small test front and switch holder for the buttons, and the full assembly with reference volumes for the mainboard, floppy drive, PicoPSU and Zorro cards.

```bash
python src/rook3k.py [output_dir]
```

| Argument | Default | Meaning |
|---|---|---|
| `output_dir` | `out/` in the repository root | Where the STEP files are written. Existing files with the same names are overwritten. |

The options most people will want to change are in `config.txt`, described below. All other dimensions are constants near the top of the file, in millimetres. Dimensions marked `ESTIMATE` in the comments have not yet been checked against the hardware.

## config.txt

Both scripts read `config.txt` in the repository root. To use another file, add `--config <file>` to either command. Lines are `key=value`, `#` starts a comment, and a key that is left out or left empty keeps its default. An unknown key or a value of the wrong type stops the script with an error, so a typing mistake does not pass unnoticed.

| Key | Default | Meaning |
|---|---|---|
| `mainboard` | denise_itx | `denise_itx` has the DeniseITX I/O cut-outs and two Zorro slots. `pc_itx` has a standard ATX aperture for a loose I/O shield and no Zorro slots. `alicia_itx` has I/O cut-outs for the Alicia 1200 and no Zorro slots. Its connectors sit in a pocket on the inside of the rear panel and the board sits 2 mm further back, so the U-bracket differs from the DeniseITX one. The cut-outs follow an I/O shield made for the Alicia, but have not been tried with a board in this case yet, and the script gives a warning. |
| `mainboard_clearance` | 50 | Room kept free above the whole mainboard, in mm. The floppy drive hangs over the board, so this sets the minimum width. 50 covers a DeniseITX with an accelerator in the CPU socket: a TF534 on a socket extender with a disk on module measures 49. 14 to 90. Below 40 the PicoPSU sets the width instead. |
| `alicia_backplane` | standard | Only for `mainboard=alicia_itx`. The two joystick ports are one stacked connector, and boards have been built with two different ones. `standard` has 15.88 mm between the ports, which is the connector in the bill of materials. `daredevil` has 19.05 mm. `custom` takes the distance from `alicia_db9_pitch`. |
| `alicia_db9_pitch` | 15.88 | Distance between the centres of the two joystick ports, 13 to 22. Only used with `alicia_backplane=custom`. |
| `alicia_backplane_cm4_expansion_enable` | false | Only for `mainboard=alicia_itx`. Openings for HDMI, Ethernet and USB on the PiStorm32-Lite CM4 expansion breakout, and two screw holes for the printed support that carries that board. The board is 55 x 107.5 mm and is included in the clearance check. The support is not part of this project. |
| `case_orientation` | tower | `tower` stands upright on the foot under the bottom wall. `desktop` is the same case laid on its right side: the foot and the air intake move to the right wall, and the foot is as large as that wall. Every other option that says left, right, top, bottom, height or width means the tower. The STEP files stay in tower coordinates, the renders show the case the way it stands, and the 3MF lays the foot flat. |
| `psu` | pico | `pico` is a PicoPSU in the ATX connector of the mainboard, fed through the DC jack in the rear panel. `flexatx_top` and `flexatx_bottom` are for a Flex ATX supply, 81.5 x 40.5 x 150 mm, lying across the case at the rear, against the right wall. At the top it rests on a ledge above the mainboard, needs `rook_height` of at least 246, and the disk slot sits 12.5 mm lower in the front. At the bottom it rests on two rails and the mainboard is lifted over it, which needs `rook_height` of at least 247. The rear panel gets an opening for the face of the supply with four screw holes, and no DC jack. The opening and the holes are estimates from a drawing and have not been tried with a supply. |
| `rook_height` | 227 | Outer height without the foot. |
| `rook_depth` | 211 | Outer depth. The minimum is 210, which gives a warning because it leaves no room between the switch pins and the edge of the mainboard. It has been built and works, as the pins end below the board. |
| `rook_width` | 125 | Outer width. With a floppy drive the minimum follows from `mainboard_clearance`. |
| `rook_corner_radius` | 4 | Corner radius seen from the front, 0.5 to 6. 0 gives square corners. |
| `bottom` | foot_grill | `foot_grill` is one grill foot under the whole case. `foot_pads` gives four round feet with a recess for a TPU pad, and the pads. `none` leaves the bottom bare. |
| `bottom_pad_height`, `bottom_pad_diameter` | 10, 18 | Size of the feet for `foot_pads`. |
| `rook_foot_grill_height` | 3 | Height of each grill in the foot. |
| `rook_foot_grill_gap` | 2.5 | Gap between the grills. |
| `rook_foot_grills` | 3 | Number of grills. The foot height follows from these three. |
| `chamfer_recess_enable` | true | The recessed chamfer field in the front. `false` gives a flat front. With a floppy drive, a flat front has the drive 10 mm further forward, in a pocket in its back, so the side panel and the eject button differ from those of the chamfer front. |
| `deco_groove_left_enable`, `deco_groove_right_enable` | true, false | The thin decorative grooves in the left and the right chamfer. They need the chamfer recess. The groove at the left is the look the case has had from the start. With both, the front is closer to the Amiga 3000. Until v0.43 the key was `deco_groove_enable`. |
| `deco_groove_left_offset`, `deco_groove_right_offset` | 17.15, 17.15 | Where each groove lies, in mm from the centre of the flat groove with the disk slot. 17.15 is the middle of a chamfer, and at the right that is 4 mm to the right of the eject button. 9.9 to 25.4, and at the right from 16.2 when there is a floppy drive, to clear the eject button. With `floppy_finger_slot=pocket` both start at 15.9, to clear the pocket. |
| `pc_badge_recess_enable` | true | Recess for a 25 x 25 mm case badge. |
| `button_power` | front | `front`, `front_wide`, `back`, `back_wide` or `none`. A wide button fills the pocket and needs the reset button on the other side or absent. The `back` values are planned and not available yet. `none` gives a warning, since the DeniseITX needs a pulse on its power input to turn on. |
| `button_reset` | front | `front`, `back` or `none`. `back` is planned. With no button in the front, the pocket and the switch plate are left out. |
| `button_front_order` | power_bottom | `power_bottom` puts reset above power in the front pocket, with the larger button at the bottom, nearest the corner of the case. `power_top` is the other way round, and was the default until v0.42. Only matters with both buttons in the front. The switches do not move, so the U-bracket is the same either way. |
| `led_1_enable`, `led_2_enable` | true, false | The two LED windows in the groove above the disk slot. LED 1 is the one nearest the edge of the case, LED 2 the one nearest the disk slot. A DeniseITX usually has one LED, so LED 2 is off by default. The disk slot does not move. Until v0.41 the keys were `led_power_enable` and `led_drive_enable`, and both were on. |
| `led_window_width`, `led_window_length` | 2.2, 5.4 | Size of the LED windows. The defaults fit 2 x 5 mm rectangular LEDs with a little clearance. The windows grow from their centres, so the disk slot does not move. |
| `floppy_legacy_enable` | true | Legacy 3.5" floppy drive. `false` removes the disk slot, the eject button and its cut-out, the shelf on the side panel and the test gauge. |
| `floppy_mount_hole_height` | 5 | Height of the mounting holes above the bottom plate of the drive. |
| `floppy_finger_slot` | pocket | Room for a finger at the middle of the disk slot, so a disk can be pushed all the way in. `pocket` is a recess on each side of the slot with a ramp down to the edge of the slot, as on an Amiga 3000. `ramp` is the ramp alone, across the flat bottom of the groove, as on a Checkmate A1500 Plus. `notch` widens the slot to the width of the groove, right through the front. `none` leaves a plain slot. |
| `floppy_finger_slot_length` | 30 | Length of the finger slot along the disk slot, in mm. 15 to 44. 30 suits the pocket, and the ramp looks better a little shorter, at about 28. |
| `zorro_slot_1`, `zorro_slot_2` | open, open | Slot 1 is the lower one. `open` is an opening with a lip and a blanking cover, `closed` is solid panel, `custom` is solid panel with your own cut-outs, see below. |
| `ssd_mount_enable` | false | Four ears on the inside of the left side panel for a 2.5" SSD, above the floppy shelf. The drive is screwed through the ears into its side holes with M3 x 6, so nothing shows on the outside. Mount it while the side panel is off the case. |
| `back_port_vga_enable` | false | Cut-out for a DE-15 panel connector, for example from an Indivision scan doubler. |
| `back_port_vga_rim_thickness` | 0.8 | Material left in the recess behind the VGA cut-out, 0.8 to 1.2. With the cut-out enabled, `out/vga_test_gauge.step` is written with all three steps to try a connector against. |
| `back_port_dc_enable`, `back_port_dc_diameter` | true, 8.1 | Hole for the DC panel jack. |
| `heatinsert_diameter`, `heatinsert_depth`, `heatinsert_wall_thickness` | 4, 4.5, 1.6 | Heat-set insert holes and the minimum wall around them. |

The case size has minimums that depend on the other options. The mainboard, the power and reset switches, the PicoPSU, the Zorro cards and, when enabled, the floppy drive all have to fit. A value below the minimum stops the script and the message states the minimum. A case larger than the Bambu Lab H2D single nozzle volume of 325 x 320 x 325 mm gives a warning and is still built.

The minimums come from clearances calculated in the model. Only the default size has been built up part by part, so treat other sizes as untested. When the width changes, the chamfer field and the floppy slot keep their distance from the left edge and the extra width goes to the right.

### Custom Zorro slots

With `zorro_slot_1=custom` the script looks for `custom1.step` in the same folder as the configuration file, and `custom2.step` for slot 2. The file holds what is to be removed from the panel, so you only draw the holes.

`out/zorro_slot_template.step` shows the field you may cut in. It is 60 x 14 mm and as thick as the rear panel. In the file, x runs along the slot towards the mainboard, y is up, and z goes from the outside face of the panel at 0 to the inside face. The cut-outs may not reach outside the field in x and y, and should pass through it in z.

An optional `custom1_add.step` is joined to the panel after the cut, for a lip or a screw boss. It must overlap the panel a little, not only touch it. The script stops if the result is not one solid body.

### Clearance check

Before anything is written, the reference volumes are tested against each other: mainboard, the clearance above it, PicoPSU, Zorro cards, the RAM module of the DeniseITX, floppy drive, SSD, the switches behind the buttons and the heads of the screws that hold the foot. If two of them occupy the same space the script stops and names them. The check is only as good as the volumes, which are simple boxes.

## make_3mf.py

Writes a Bambu Studio project with the parts oriented for printing. Each large part has its own plate. Small parts of the same kind share a plate, and parts that are needed more than once are laid out as copies. It imports `rook3k.py` and builds the parts itself, so the STEP files are not needed.

```bash
python src/make_3mf.py [version] [template.3mf] [output_dir]
```

| Argument | Default | Meaning |
|---|---|---|
| `version` | the version of the model | Label used in the file name, for example `v0.22` gives `rook3k_v0.22.3mf`. |
| `template.3mf` | `bambu_template.3mf` in the repository root | A project saved from your own Bambu Studio. Printer, filament and process settings and the bed size are taken from it. |
| `output_dir` | the repository root | Where the project file is written. |

The template is not part of the repository, because it holds the printer profile and user details of whoever saved it. To make one, open Bambu Studio, choose your printer, filament and process, and save an empty project as `bambu_template.3mf` in the repository root. Bambu Studio only loads the plate layout when the file carries project settings, which is why the template is required.

## render.py

Draws the three pictures used in the README: two sheets of line drawings and one shaded picture of the case from the front and from the rear. It builds the parts from `rook3k.py`, so it follows `config.txt` and shows the case you have configured.

```bash
pip install cairosvg pillow
python src/render.py [output_dir]
```

| Argument | Default | Meaning |
|---|---|---|
| `output_dir` | `out/` in the repository root | Where `rook3k_overview.png`, `rook3k_rear_panel.png` and `rook3k_shaded.png` are written. |

`--config <file>` works here as well. The shaded picture is drawn with VTK, which is installed together with CadQuery. It needs a graphics driver that can render without a window, which an ordinary desktop has. The colours and the two camera angles are set near the top of the shaded part of the script.

## geometry_check.py

A safety net for tidying up `rook3k.py`. It tells whether a change to the script changed the model, which it should not when the change is only about how the script reads.

```bash
python src/geometry_check.py save       # before the change
python src/geometry_check.py compare    # after the change
```

It builds the model for seven configurations that between them use most of the options, and records the volume, bounding box, centre of mass and number of faces, edges and vertices of every part, reference volume and test gauge. It also records the constants of the model, and the message for each of some twenty configurations that must be refused. `compare` lists what differs and ends with `the model is unchanged` when nothing does. A constant that has been added or removed is listed as a note.

The record is kept in the temporary folder of the system. Give a file name after `save` and `compare` to keep it somewhere else. Both take about a minute.

