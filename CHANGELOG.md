# Changelog

All notable changes to Rook 3K, a case for the DeniseITX mainboard. Versions are tagged `vX.Y` in git.

## v0.46 - A finger slot in the flat front

- A flat front, `chamfer_recess_enable=false`, is 12.5 mm of solid plastic round the disk slot, where the chamfer front has 2.5 mm at the bottom of its recess. A disk had to be pushed down a shaft narrower than a finger, and v0.45 left the flat front without a finger slot.
- With a flat front the floppy drive now sits 10 mm further forward, the depth of the recess, in a pocket in the back of the front. The plastic in front of the drive is 2.5 mm, as with the chamfer, and so are the room for the eject button and the distance from the face to the drive.
- `floppy_finger_slot` now works with a flat front, with the same four values and the same shapes. The message from v0.45 is gone.
- With a flat front the side panel has the floppy mounting holes 10 mm further forward, and the eject button is 10 mm shorter. Both belong to the front they were made with.
- The pocket is closed towards the left, so nothing shows from the side. The side panel still swings in from its front edge: the corner of the drive is clear of the pocket at about 7 degrees, and the pocket has 1.5 mm of room where it passes.
- The default case, with the chamfer, is unchanged. No printed part of it changes. The flat front has not been printed.
- New picture `images/rook3k_flat_front.png`.

## v0.45 - A finger slot

- In the assembled case a disk was hard to push all the way in: the slot in the front is 8 mm wide, and a finger does not follow the disk into it.
- New key `floppy_finger_slot`, at the middle of the disk slot. `pocket`, the default, is a recess on each side of the slot that follows the surface 1.5 mm down and reaches 10 mm out, with a ramp down to the edge of the slot, as on an Amiga 3000. `ramp` is the ramp alone, across the 3 mm of flat groove on each side, as on a Checkmate A1500 Plus. `notch` widens the slot to the 14 mm of the groove, right through the front. `none` gives the plain slot the case had until now.
- With `pocket` and `ramp` the slot keeps its width all the way, and 0.2 mm is left at its edge. The corners have a 1 mm radius.
- New key `floppy_finger_slot_length`, 30 by default, 15 to 44.
- A decorative groove must clear the pocket, so with `pocket` its offset starts at 15.9. The default of 17.15 is unchanged.
- A flat front, `chamfer_recess_enable=false`, has no finger slot, and a `config.txt` that asks for one gets a message.
- Moving the drive towards the front was tried first, with a side panel 1.4 mm forward, and dropped: the hook of the drive then stood in front of the case with a disk in, and the eject button was squeezed. The drive sits about 2 mm behind the front panel in the assembled case, not the 2.6 mm of the model.
- Only the front panel changes. The pictures in `images/` and `out/` are redrawn, except `images/rook3k_deco_groove_right.png`, which shows the front of v0.44.

## v0.44 - A groove in the right chamfer

- New key `deco_groove_right_enable`, off by default: a decorative groove in the right chamfer, like the one in the left. `images/rook3k_deco_groove_right.png` shows the front with and without it.
- Both grooves can be moved. `deco_groove_left_offset` and `deco_groove_right_offset` give the place in mm from the centre of the flat groove with the disk slot. The default for both is 17.15, the middle of the chamfer, which at the right is 4 mm to the right of the eject button.
- `deco_groove_enable` is now `deco_groove_left_enable`. A `config.txt` with the old name gets a message with the new one.
- The default case is unchanged. No printed part changes.

## v0.43 - Power at the bottom

- `button_front_order=power_bottom` is now the default: reset above power, with the larger button at the bottom, nearest the corner of the case. `power_top` gives the order the case had until now.
- The switches do not move, so the U-bracket is unchanged. The front panel and the two buttons change.
- This commit also carries the files of v0.42. The commit tagged v0.42 only removed the old project file, so the LED change described under v0.42 is first in the repository here.

## v0.42 - One LED window by default

- The two LED keys are now `led_1_enable` and `led_2_enable`. LED 1 is the window nearest the edge of the case, LED 2 the one nearest the disk slot. They were `led_power_enable` and `led_drive_enable`, and a `config.txt` with the old names gets a message with the new one.
- `led_2_enable` is off by default, since a DeniseITX usually has one LED. Until now both windows were on.
- The disk slot and the floppy shelf do not move. Only the front panel changes, by the one window.

## v0.41 - Buttons that do not scrape, and click every time

- In the assembled case the power and reset buttons scraped in their openings. A button is a 19 mm long lever on the switch stem, and it wandered in a plain opening with 0.3 mm of clearance.
- Each opening in the front now has guide ribs along the travel, two on each long side and one on each short side, with 0.15 mm of clearance to the button. Between the ribs the clearance is 0.4 mm.
- The buttons are printed lying on their side, so no surface has layer lines across the travel. The foot is flush with the button on that side, and the face has a 0.5 mm chamfer. They need support under the boss with the cross socket.
- There is 0.6 mm between the foot of the button and the back of the front at rest. Before, the foot could stop the button just short of the top, and a switch with a click bar, a TTC Brother V2, then clicked on the first press only. The boss round the cross socket is 5.5 mm, down from 5.8.
- New plate `button_test` in the Bambu Studio project, and `button_test_front.step` and `button_test_holder.step`: a small front and a small switch holder, cut from the model, that push together like the front and the U-bracket.
- Tried in print with that test piece: the scraping is all but gone, and the switch clicks on every press. The front panel itself has not been printed with the ribs.
- The front panel and the two buttons change. The U-bracket, the rear panel, the side panel, the foot and the eject button are the same as in v0.40.

## v0.40 - Flex ATX power supply

- New key `psu`: `pico`, `flexatx_top` or `flexatx_bottom`. `pico` is the default and gives the case as before.
- A Flex ATX supply, 81.5 x 40.5 x 150 mm, lies across the case at the rear, against the right wall and clear of the ribs, so the rear panel is held as before. It does not fit in the default case, so these variants raise the minimum height.
- `flexatx_top`: the supply rests on a ledge above the mainboard. The minimum height is 246 mm, and the disk slot sits 12.5 mm lower in the front so the floppy drive hangs below the supply.
- `flexatx_bottom`: the supply rests on two rails above the bottom wall, and the mainboard, the Zorro slots and the I/O openings are lifted 45 mm over it. The minimum height is 247 mm.
- The rear panel gets an opening for the face of the supply with four screw holes, and the DC jack is left out. The opening and the holes are estimates from a drawing of one supply and have not been tried with one.
- The supply is a reference volume in the clearance check, in place of the PicoPSU.
- New script `src/dimension_picture.py` draws the case with its outer dimensions. The first three pictures are in the new folder `images/`: the default tower and the two Flex ATX towers.
- No printed part of the default case changes.

## v0.39 - Desktop orientation

- New key `case_orientation`, `tower` or `desktop`. A desktop case is the same case laid on its right side, with the mainboard flat at the bottom and the disk slot lying down.
- In a desktop case the foot sits on the right wall and is as large as that wall, 219 x 207 mm. The air intake is in the right wall, under the mainboard and between its two rows of standoffs. The bottom wall of the tower is then closed. The four foot screws are outside the mainboard, below its lower edge and above its upper edge. `bottom=foot_pads` follows in the same way.
- The model is still built as a tower, and every option that says left, right, top, bottom, height or width means the tower. The STEP files are in tower coordinates. The renders show a desktop case the way it stands, and the 3MF lays its foot flat on the plate.
- Only the U-bracket and the foot differ between the two orientations. The desktop case has not been printed.
- Fix for the tower as well: the head of the front right foot screw met the switch plate and the lower switch. The two front foot screws move from 27 to 44 mm behind the front, so the U-bracket and the foot of v0.39 do not match those of v0.38. The heads of the foot screws are now part of the clearance check.

## v0.38 - Wider case, with room for an accelerator

- The first complete case was assembled around a DeniseITX. The floppy shelf, the disk slot, the eject button and the power and reset buttons fit. The floppy drive met a disk on module on a TF534 accelerator, which stands 49 mm above the mainboard, and the side panel bulged by almost 4 mm.
- The model had that height as a constant, but it was never part of the clearance check. The check only knew the PicoPSU at 36 mm.
- New key `mainboard_clearance`, 50 by default: the room kept free above the whole mainboard. It is part of the clearance check and sets the minimum width when there is a floppy drive.
- The default width is 125 mm, up from 117. The extra 8 mm is in the right margin of the front. The rear panel openings follow the mainboard and are where they were, measured from the right wall.
- The LED windows are 5.4 mm long, up from 5.0, which left no clearance for a 5 mm LED. They grow from their centres, so the disk slot and the floppy shelf do not move.
- New key `button_front_order`: `power_bottom` puts the power button below the reset button. The switches stay where they are, so the U-bracket is the same either way.
- The U-bracket, the front panel, the rear panel and the foot change with the width. The side panel, the power, reset and eject buttons are the same parts as in v0.37.

## v0.37 - Mouse and keyboard openings moved

- A print of the v0.36 rear panel fitted over the D-sub connectors, with the jack screws through the panel. Held in place by them, the panel showed that the mouse and keyboard sockets were not centred in their openings.
- The two openings move 0.4 mm towards the upper edge of the board and 0.7 mm away from the board. The offset is measured in photos of the print and is good to about 0.2 mm. The openings are 11.5 mm for a socket of 9.5 mm, so plugs went in before as well.
- Only the rear panel changes, and only for the DeniseITX.

## v0.36 - The DeniseITX rear panel closes against the U-bracket

- With the mainboard screwed in, the rear panel stood 1.6 to 1.8 mm off the U-bracket in the middle. The fronts of the connector housings stand 2.8 to 3.1 mm behind the rear edge of the board, which is about 2 mm into the rear panel, and the stacked connectors have a solid front between their two ports that met the panel.
- The housings now sit in pockets on the inside of the rear panel, 2.2 mm deep, which leaves 0.8 mm. The outside is unchanged and flat, and the shells of the connectors reach as far out as before. The mainboard stays where it was, so the U-bracket does not change.
- Each connector has its own opening: D-shaped openings with holes for the jack screws for video, the two joystick ports, parallel and serial. Until now they shared two long rectangles. The round openings for keyboard, mouse and audio are as before.
- The positions along the edge are the ones verified in print. The centres of the D-sub connectors are from a 3D model of the board, and agree with that print within 0.4 mm. The new openings and the pockets have not been printed yet.
- Only the rear panel changes. The Alicia and `pc_itx` rear panels are the same as in v0.35.

## v0.35 - More clearance where the rear panel keys into the U-bracket

- The pockets in the rear ribs of the U-bracket have 0.5 mm of clearance on each side of the bosses of the rear panel, up from 0.25. Printed as laid out and without support, one side of each pocket is a small bridge that sags, and the rear panel went in with friction. The screw centres the panel when it is tightened.
- README mentions this under supports and orientation.
- Only the U-bracket changes. A U-bracket from v0.24 to v0.34 works with a light trim of the pockets.
- Apart from this, the rear panel and the U-bracket have been fitted together without problems.

## v0.34 - The RAM module of the DeniseITX in the clearance check

- The SIMM that stands along the upper edge of the DeniseITX is now a reference volume, 26.0 mm high, and part of the clearance check. Modules are usually 25.4 to 26.0 mm high, and the PlusRAM-2 is 25.33. Until now the tallest thing the model knew of on the board, apart from the PicoPSU and the Zorro cards, was 14 mm.
- With the default case there is 15.9 mm between the module and the floppy drive. A module of 31.75 mm, which exists but is uncommon, would still have 10.1 mm.
- No printed part changes.

## v0.33 - The real size of the DeniseITX

- The DeniseITX is larger than the 170 x 170 mm of Mini-ITX. The board outline of revision 2.1 is 172.91 x 171.58 mm, and other revisions may differ. The mounting holes, the rear edge and the edge by the Zorro slots are where the standard has them, so the extra 2.91 mm is at the upper edge and the extra 1.58 mm at the front edge. The model now uses this size for the DeniseITX. The Alicia is given the same size, which is the safe side for the clearance check, though that board may be closer to the standard. `pc_itx` keeps 170 x 170.
- No printed part changes, and the default depth is still 211. The mainboard has been fitted with the switches at a depth of both 210 and 211, and both work.
- The depth warning now gives the real distance. At 211 there is 1.0 mm between the pin tips of the switches and the front edge of the mainboard, and at 210 there is none. The pins end below the board. Earlier versions reported 2.6 and 1.6 mm.
- The minimum depth without front buttons is 191.6, up from 190, and the minimum height is 201.9, up from 199.

## v0.32 - Openings for the PiStorm32-Lite CM4 expansion on the Alicia

- New option `alicia_backplane_cm4_expansion_enable`, off by default. It adds openings for HDMI, Ethernet and USB above the audio jacks and the PCMCIA slot, and two screw holes for the printed support that carries the board. The pocket on the inside of the rear panel reaches up behind the Ethernet jack.
- The openings and the screw holes are taken from the same I/O shield as the other Alicia cut-outs. The outline of the board, 55.0 x 107.5 mm, is taken from its published fabrication files, and the board is included in the clearance check.
- The option is refused for other mainboards. The expansion belongs to the PiStorm32-Lite, which is made for the Amiga 1200 and its clones.
- The support for the board is not part of this project. The screw holes are where the shield has them.
- The parts of the default configuration are unchanged.

## v0.31 - Alicia cut-outs checked against an I/O shield

- The cut-outs for `mainboard=alicia_itx` now follow an I/O shield that was made for the Alicia and is in use with real boards, used here with the permission of its maker. The positions from the 3D model were 0.6 to 0.7 mm off sideways, the same for every connector, and within 0.4 mm in height except for the audio jacks.
- The openings take their sizes from the shield: 11.5 mm for keyboard and mouse, larger D-shaped openings for RGB and the joystick ports, oval openings for audio, and a PCMCIA opening of 64.0 x 11.8 mm, which is 3.6 mm higher than before.
- New option `alicia_backplane`. Alicia boards exist with two different stacked joystick connectors: `standard` with 15.88 mm between the ports and `daredevil` with 19.05 mm. `custom` takes the distance from `alicia_db9_pitch`.
- The cut-outs have still not been tried with a board in this case, and the script still gives a warning.
- The parts of the default configuration are unchanged.

## v0.30 - Square corners as an option, notes on supports

- `rook_corner_radius=0` gives square corners. Before, the smallest value was 0.5.
- README has a section on supports and orientation. It explains the floating cantilever warning that Bambu Studio gives for the U-bracket, and what supports and another orientation can do for the rounded corners.
- The parts of the default configuration are unchanged.

## v0.29 - Closed meshes in the 3MF project

- The meshes in the 3MF project are now closed. Until now every face of a part had its own copy of the vertices along its edges, so no two faces were joined, and a slicer had to work out for itself how the outlines of each layer fitted together. Bambu Studio got this wrong for one of the four mainboard posts in the U-bracket of v0.24: the post was right in the Prepare view and came out with a thin neck after slicing, and was printed that way.
- `src/make_3mf.py` joins the vertices and gives a warning if a mesh is still not closed.
- The parts themselves are unchanged, and so are the STEP files. A project made with an earlier version should be made again, or the parts imported from the STEP files.

## v0.28 - Eject button for the floppy drive

- New part `button_eject.step`. A Chinon FZ-354 without face plate has no button of its own, only a sheet metal hook. The button is a press fit on the hook, like a saddle: a lip goes down behind the bent strip and the tongue of the hook goes up into the button. It goes on the drive first, and threads into the front panel when the side panel is swung in on its front edge. That movement is checked in the model. The face of the button is flat, parallel to the front of the case, with rounded edges.
- `eject_test_buttons.step` has the button with slots of 0.5, 0.6 and 0.7 mm for the sheet metal, marked with one, two and three notches. It has its own plate in the 3MF project. The buttons are printed standing on end, with support under the lip.
- The cut-out in the front panel moves 2.2 mm towards the end of the disk slot and sits wholly on the chamfer, 0.7 mm from the groove. It has rounded corners.
- The drive sits 2.6 mm behind the front panel, up from 0.3, to make room for the hook and the button. The mounting holes in the shelf of the side panel move with it.
- The front panel and the left side panel change. The other parts are the same as in v0.27.
- The position of the hook is read from pictures of the drive, and its travel is measured roughly. All of it is an estimate until the drive has been tried in a complete case.

## v0.27 - Alicia 1200 connectors in a pocket on the inside

- Only `mainboard=alicia_itx` changes. The parts of the default configuration are the same as in v0.26.
- The rear panel is 3 mm thick, which left the D-sub connectors too short on the outside for a plug to seat. The connector housings and the rear edge of the board now sit in a pocket on the inside of the rear panel, which leaves 1 mm of material, as a sheet metal shield would. The outside of the panel stays flat.
- The Alicia therefore sits 2 mm further back than a DeniseITX, and the mounting posts in the U-bracket move with it. A U-bracket printed for one board does not fit the other.
- The openings for RGB and the two joystick ports are D-shaped.
- The dimensions have still not been verified against an actual Alicia.

## v0.26 - Alicia 1200 added, VGA cut-out off by default

- `mainboard=alicia_itx` is available. The rear panel gets cut-outs for RGB, keyboard, mouse, two joystick ports, audio and PCMCIA, and no Zorro slots. The dimensions have not been verified against an actual Alicia yet, and the script gives a warning. The cut-outs are plain rectangles and round holes for now.
- `back_port_vga_enable` is now false by default. The cut-out is for a panel connector from a scan doubler, which most builds do not have. Set it to true to get the rear panel of v0.25.
- With the default configuration only the rear panel changes. `out/vga_test_gauge.step` is no longer in `out/`, the script writes it when the VGA cut-out is enabled.
- `src/render.py` draws the line drawings and the shaded picture in the README from the model, for any configuration.

## v0.25 - VGA recess set from the test gauge

- The recess for the VGA panel connector now leaves 0.8 mm of material, down from 1.5. All three steps of the test gauge fitted, 1.2, 1.0 and 0.8 mm, and the deepest was chosen.
- `back_port_vga_rim_thickness` sets this value, from 0.8 to 1.2.
- Only the rear panel changes. The other parts are the same as in v0.24.
- README shows a shaded render of the case below the line drawings.
- The VGA test gauge is still exported as `out/vga_test_gauge.step`, but no longer has a plate in the 3MF project.

## v0.24 - One screw size, panels fastened from the inside

- Every screw is now M3 x 6 with a cylinder head, with 3 mm under the head and 3 mm in the insert.
- Front panel: the screws through the front ribs of the U-bracket have counterbores for the heads. The right hand screws moved 3 mm towards the middle.
- Rear panel: fastened from the inside. The rear panel has four bosses with inserts that sit in pockets in the rear ribs. There are no screws on the back of the case any more.
- Left side panel: cylinder head screws in counterbores instead of countersunk screws, with a boss behind each. `side_plug.step` is a plug that hides the screw head.
- The ribs of the U-bracket are 10 mm high and 11 mm deep, up from 8 by 8, to make room for this.
- The U-bracket, the left side panel and the rear panel change. The front panel changes only in the position of two insert holes. A rear panel from v0.22 or v0.23 still lines up with the new U-bracket for a trial fit.
- README lists the screws and inserts and the assembly order.
- Not test printed in this form.

## v0.23 - Mainboard profiles, slot states and more options

- `mainboard` selects the board profile. `denise_itx` is unchanged, `pc_itx` gives a standard ATX aperture with a pocket for a loose I/O shield, `alicia_itx` is reserved.
- `zorro_slot_1` and `zorro_slot_2` replace `zorro_cutout_enable`. Each slot is `open`, `closed` or `custom`. A custom slot cuts a user supplied STEP file out of the closed panel, and `out/zorro_slot_template.step` shows the field to draw on.
- `button_power` and `button_reset` place each button on its own: in the front, absent, or for power one wide button. Values for buttons at the back are reserved and not available yet.
- `led_power_enable` and `led_drive_enable` switch each LED window.
- `bottom` chooses the grill foot, four feet with TPU pads, or nothing.
- `ssd_mount_enable` adds four ears on the inside of the left side panel for a 2.5" SSD. The drive is screwed through its side holes, so no screws show on the outside.
- Clearance check: the reference volumes are tested against each other before the parts are written.
- The 3MF project puts the two buttons on one plate, and lays out feet and pads as four copies.
- Test print of the rear panel verified the I/O cut-outs, the Zorro openings and the DC jack. The VGA recess did not fit.
- `out/vga_test_gauge.step` is a small plate with three VGA cut-outs that leave 1.2, 1.0 and 0.8 mm in the recess, to find the thickness the panel connector needs. It has its own plate in the 3MF project.
- The default configuration gives the same parts as v0.22.
- Not test printed: `pc_itx`, the feet with pads, the SSD mount and custom slots.

## v0.22 - Configuration file, English names and verified fits

- Default depth increased from 210 to 211 mm, which gives 1 mm more between the switch pins and the mainboard. 210 is still allowed and gives a warning. The U-bracket, the left side panel and the foot change; the front and rear panels are unchanged.
- Test print of the U-bracket verified the MX switch plate and the four mainboard mounting holes.
- Code, comments, part names and file names are now in English. The model script is `src/rook3k.py`, the assembly is `out/rook3k_v0.22.step` and the Bambu Studio project is `rook3k_v0.22.3mf`. Earlier versions in the history are in Norwegian.
- The two identical Zorro blanking covers are exported as one file, `zorro_cover.step`.
- make_3mf.py takes the version from the model when none is given.
- Renders are regenerated with fixed file names, so the README links stay valid between versions.
- `config.txt` added and read by both scripts: case size with minimum checks, corner radius, foot grills, and switches for the chamfer recess, badge recess, legacy floppy, Zorro cut-outs, VGA and DC ports, plus LED window and heat-set insert dimensions.
- Floppy mounting holes verified with the test gauge against a Chinon FZ-354 without face plate. Hole height corrected from 5.75 to 5.0 mm in the model.
- Zorro openings and lips are positioned from the right side, so they follow the mainboard when the width changes.
- README has a printing section: designed for the Bambu Lab H2D, with part sizes and an assessment for 254 mm class printers.
- STL exports removed; the model script no longer writes them.
- Scripts moved to `src/`, with a README on how to run them. Both take an optional output directory.
- STEP files and renders moved to `out/`, which is where the model script now writes by default. The 3MF project stays in the repository root.
- Logo added: a chess rook with circuit board traces, as mark, lockup and badge.
- The project is named Rook 3K.
- Source location set to https://github.com/arnljot/rook_3k.
- Licensed under CERN-OHL-S-2.0. Copyright and licence notices added to README and scripts.

## v0.21 - Connector recesses and 3MF export

- 12.1 mm recess for the DC jack and a 33.2 x 13.3 mm recess for the VGA panel connector on the inside of the rear panel; DC hole 8.1 mm.
- make_3mf.py writes a Bambu Studio project with one build plate per part, oriented for printing, using project settings from a template project.

## v0.20 - Connectors above the Zorro openings

- VGA (now horizontal) and DC inlet moved above the Zorro openings to keep the lip screws accessible.
- Blanking cover gets a plug that seats in the opening.

## v0.19 - Covers patterned on a PCI cover

- Lip and blanking cover follow the layout of a standard PCI slot cover (tab, screw in the insertion direction, hole 6.45 mm inside the panel), narrowed and shortened for the DeniseITX slot pitch.

## v0.18 - Rear panel rework

- I/O cut-outs following the DeniseITX I/O shield layout built into the rear panel; the separate shield aperture is gone.
- Two Zorro openings (15.24 mm pitch) with an inner lip and insert hole, and a blanking cover.
- VGA (DE-15) and DC inlet cut-outs.

## v0.17 - Heat-set inserts

- M3 brass heat-set insert holes (4.0 x 4.5 mm) for foot, front panel, rear panel, side panel and mainboard standoffs.
- Contact pads on the side panel at the four screws.

## v0.16 - Test gauge and STL export

- Small printable gauge to verify floppy hole positions and hole height (5.0, 5.5 and 6.0 mm) before printing the side panel.
- Hole height set to 5.75 mm pending that test.
- STL export for all parts.

## v0.15 - Exact floppy holes

- Slots replaced by three exact M3 holes at 21, 81 and 111 mm from the drive front; drive length 129 mm.

## v0.14 - Simpler shelf

- Shelf reduced to a plain T with three small gussets.
- Slotted holes covering the mounting patterns in the Mitsubishi MF355B specification and SFF-8301.

## v0.13 - Floppy shelf

- Shelf on the left side panel that carries the floppy drive; body height 227 mm.
- The panel with drive swings in around its front edge so the eject button enters its cut-out.

## v0.12 - Foot corner posts

- Corner posts of the foot inset in both directions so the slats run unbroken around the corners.

## v0.11 - Switches behind the buttons

- Button plungers with a foot and a cross socket for MX-style key switches; switch plate integrated in the U-bracket.
- Depth increased to 210 mm so the switches fit between front panel and mainboard.
- Keep-out zone reserved behind the right front edge for a future SD card opening.

## v0.10 - Smaller buttons

- Buttons reduced to 7 x 12 and 7 x 8 mm so the button pocket matches the badge recess height.

## v0.9 - Wider case, recess shifted left

- Width increased to 117 mm; the chamfer field keeps its own symmetry but moves left so the floppy clears the PicoPSU.
- Left edge equals the top edge (22 mm). Buttons and badge recess moved to the lower right.
- Depth increased to 195 mm to make room for the PicoPSU in front of the mainboard.

## v0.8 - Measured component data

- Floppy raised to clear the disk-on-module on the accelerator card; body height 225 mm.
- Slot offset in the drive and PicoPSU height taken from measurements.
- Known issue: floppy drive and PicoPSU collide with a centred slot at 95 mm width.

## v0.7 - Foot symmetry fix

- Foot screw blocks were asymmetric and filled the slats on one side. Now mirrored and inset.

## v0.6 - Badge recess

- Top edge grooves removed; chamfer groove limited to the left chamfer face.
- 27 x 27 x 1 mm recess for a 25 mm PC badge in the lower left corner.

## v0.5 - Front detailing

- Button pocket aligned with the lower border of the top edge; gap between buttons halved; buttons moved 4 mm further left.
- Decorative 1.8 x 0.5 mm groove in the left chamfer and two grooves on the top edge.

## v0.4 - Buttons on the left edge

- Power and reset moved to the left edge, with the pocket open through the side of the front.

## v0.3 - Slimmer top edge

- Top edge reduced to 22 mm, close to the side edges.
- Centre groove widened to 14 mm; chamfers 20.3 mm.
- Buttons turned upright and moved towards the top right corner.

## v0.2 - First design review

- Floppy drive rotated 180 degrees and raised so the slot sits directly below the LED windows.
- Side chamfers narrowed from 31 to 23.3 mm; top edge raised to 32 mm.
- Rectangular power and reset buttons in a pocket on the top edge.
- Foot mirrored so both long sides show the slats.
- Rear panel takes a standard ITX I/O shield (158.75 x 44.45 mm aperture with flange rebate).

## v0.1 - Initial concept

- First parametric CadQuery model of an upright case for the DeniseITX mainboard: front panel, U-bracket (top, right side, bottom), left side panel, rear panel and a slatted foot.
- Amiga 3000 style front rotated 90 degrees: recessed chamfer field with a vertical groove holding the floppy slot.
- Outer size 95 x 187 x 226 mm. Reference volumes for mainboard, floppy drive, PicoPSU and Zorro cards.
