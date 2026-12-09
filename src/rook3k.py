# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright (C) 2026 Arnljot Arntsen
"""
Rook 3K, an upright 3D-printable case for the DeniseITX Mini-ITX mainboard (CadQuery).

Coordinates: X to the right seen from the front, Y towards the rear (front = 0), Z up (bottom of the case body = 0).
The mainboard stands on edge on the right wall with the component side facing left,
the ports at the rear and the Zorro slots at the bottom.

Run:  python src/rook3k.py [output_dir]
      Writes one STEP file per part plus the assembly. output_dir defaults to out/ in the repository root.
      Options are read from config.txt in the repository root, or from the file given with --config <file>.
All dimensions in mm. Dimensions marked ESTIMATE have not been checked against the hardware.

The file, from top to bottom:
  configuration       the keys of config.txt, their defaults, and the reader
  options             the choices in the configuration, as short names
  parameters          every dimension, one group per subject: body, screws, ribs, power supply, front, buttons,
                      mainboard, I/O cut-outs, rear panel, floppy drive, foot, SSD
  validation          the choices, sizes and values the design cannot hold
  helpers             boxes, cylinders, insert holes and the coordinates of the I/O shield
  buttons             power, reset and eject, and the layout of the button pocket
  front panel, U-bracket, side panel, rear panel, foot
                      one section per part. Each part is built by a short function at the end of its section,
                      from steps that are named for what they add (add_...) or cut away (cut_...)
  reference volumes   mainboard, drives and power supply: not printed, used for the clearance check
  test gauges         small prints for trying a fit before the large parts are printed
  part list           PARTS, which the other scripts build from, and the main program

Names that are used all over the file:
  W, D, HB            outer width, depth and height of the body
  T                   wall thickness
  R                   corner radius
  XC                  centre of the flat groove and the disk slot, across the front
  Y_TUBE0, Y_TUBE1    back of the front panel and inside of the rear panel: the tube between them is the body
  X_PCB               component side of the mainboard
  BOARD_Z0            lower edge of the mainboard
  u, v                position on the mainboard: u from the edge with the Zorro slots, v from the rear edge
  sx, sy              position on the I/O shield, see io_to_panel
  *_X0, *_X1          where something starts and ends along an axis, likewise Y and Z
  *_M                 a flat margin round the chamfer field of the front
"""
import math
import os
import sys
from typing import Callable, NamedTuple, Optional
import cadquery as cq
from cadquery import Vector as V

VERSION = "v0.46"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # repository root, the parent of src/

# ---------------------------------------------------------------- configuration
# key: default. The type of the default decides how the value in config.txt is parsed.
CONFIG_DEFAULTS = {
    "mainboard": "denise_itx",
    "mainboard_clearance": 50.0,
    "alicia_backplane": "standard",
    "alicia_db9_pitch": 15.88,
    "alicia_backplane_cm4_expansion_enable": False,
    "case_orientation": "tower",
    "psu": "pico",
    "rook_height": 227.0,
    "rook_depth": 211.0,
    "rook_width": 125.0,
    "rook_corner_radius": 4.0,
    "rook_foot_grill_height": 3.0,
    "rook_foot_grill_gap": 2.5,
    "rook_foot_grills": 3,
    "bottom": "foot_grill",
    "bottom_pad_height": 10.0,
    "bottom_pad_diameter": 18.0,
    "ssd_mount_enable": False,
    "chamfer_recess_enable": True,
    "deco_groove_left_enable": True,
    "deco_groove_left_offset": 17.15,
    "deco_groove_right_enable": False,
    "deco_groove_right_offset": 17.15,
    "pc_badge_recess_enable": True,
    "button_power": "front",
    "button_reset": "front",
    "button_front_order": "power_bottom",
    "led_1_enable": True,
    "led_2_enable": False,
    "led_window_width": 2.2,
    "led_window_length": 5.4,
    "floppy_legacy_enable": True,
    "floppy_mount_hole_height": 5.0,
    "floppy_finger_slot": "pocket",
    "floppy_finger_slot_length": 30.0,
    "zorro_slot_1": "open",
    "zorro_slot_2": "open",
    "back_port_vga_enable": False,
    "back_port_vga_rim_thickness": 0.8,
    "back_port_dc_enable": True,
    "back_port_dc_diameter": 8.1,
    "heatinsert_diameter": 4.0,
    "heatinsert_depth": 4.5,
    "heatinsert_wall_thickness": 1.6,
}

# allowed values for the keys that take a word
CONFIG_CHOICES = {
    "mainboard": ("denise_itx", "pc_itx", "alicia_itx"),
    "case_orientation": ("tower", "desktop"),
    "psu": ("pico", "flexatx_top", "flexatx_bottom"),
    "alicia_backplane": ("standard", "daredevil", "custom"),
    "zorro_slot_1": ("open", "closed", "custom"),
    "zorro_slot_2": ("open", "closed", "custom"),
    "button_power": ("front", "front_wide", "back", "back_wide", "none"),
    "button_reset": ("front", "back", "none"),
    "button_front_order": ("power_bottom", "power_top"),
    "floppy_finger_slot": ("pocket", "ramp", "notch", "none"),
    "bottom": ("foot_grill", "foot_pads", "none"),
}

# Keys that have changed name, so an old config.txt gets a clear message
CONFIG_RENAMED = {"led_power_enable": "led_1_enable", "led_drive_enable": "led_2_enable",
                  "deco_groove_enable": "deco_groove_left_enable"}


def config_error(msg):
    sys.exit(f"config error: {msg}")


def warn(msg):
    print(f"warning: {msg}", file=sys.stderr)


def load_config():
    """Read key=value lines from config.txt. Missing keys keep their defaults, unknown keys are errors."""
    path = os.path.join(ROOT, "config.txt")
    explicit = "--config" in sys.argv
    if explicit:
        i = sys.argv.index("--config")
        if i + 1 >= len(sys.argv):
            config_error("--config needs a file name")
        path = sys.argv[i + 1]
        del sys.argv[i:i + 2]
    cfg, given = dict(CONFIG_DEFAULTS), set()
    folder = os.path.dirname(os.path.abspath(path))
    if not os.path.exists(path):
        if explicit:
            config_error(f"{path} not found")
        return cfg, given, folder
    with open(path, encoding="utf-8") as f:
        for no, line in enumerate(f, 1):
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            if "=" not in line:
                config_error(f"{path} line {no}: expected key=value")
            key, val = (t.strip() for t in line.split("=", 1))
            if key in CONFIG_RENAMED:
                config_error(f"{path} line {no}: '{key}' is now called '{CONFIG_RENAMED[key]}'")
            if key not in CONFIG_DEFAULTS:
                config_error(f"{path} line {no}: unknown key '{key}'")
            if val == "":
                continue                      # empty value keeps the default
            default = CONFIG_DEFAULTS[key]
            given.add(key)
            if isinstance(default, str):
                if val not in CONFIG_CHOICES[key]:
                    choices = ", ".join(CONFIG_CHOICES[key])
                    config_error(f"{path} line {no}: {key} must be one of {choices}, got '{val}'")
                cfg[key] = val
                continue
            try:
                if isinstance(default, bool):
                    if val.lower() not in ("true", "false"):
                        raise ValueError
                    cfg[key] = val.lower() == "true"
                elif isinstance(default, int):
                    cfg[key] = int(val)
                else:
                    cfg[key] = float(val.replace(",", "."))
            except ValueError:
                kind = "true or false" if isinstance(default, bool) else "a number"
                config_error(f"{path} line {no}: {key} must be {kind}, got '{val}'")
    return cfg, given, folder


CFG, CFG_GIVEN, CFG_DIR = load_config()      # values, the keys set in the file, and the folder of the file

# ---------------------------------------------------------------- options
# What does not go together is caught in check_options, in the validation section.
MAINBOARD = CFG["mainboard"]
CM4 = CFG["alicia_backplane_cm4_expansion_enable"]     # only with the Alicia
HAS_ZORRO = MAINBOARD == "denise_itx"
ZORRO_KEYS = ("zorro_slot_1", "zorro_slot_2")
ZORRO_SLOTS = [CFG[k] if HAS_ZORRO else "closed" for k in ZORRO_KEYS]     # open, closed or custom
ZORRO = "open" in ZORRO_SLOTS                    # at least one opening with lip and blanking cover
ZORRO_CARDS = [s != "closed" for s in ZORRO_SLOTS]

POWER, RESET = CFG["button_power"], CFG["button_reset"]
# The model is always built as a tower: x to the right, y to the rear, z up, and every name that says left, right, top
# or bottom means the tower. A desktop case is the same tower laid on its right side. The foot and the air intake then
# move from the bottom wall to the right wall, which is the wall the mainboard is mounted on.
DESKTOP = CFG["case_orientation"] == "desktop"
BOTTOM = CFG["bottom"]
# Power supply. pico is a PicoPSU in the ATX connector of the mainboard, fed through the DC jack in the rear panel.
# A Flex ATX supply lies across the case at the rear, above or below the mainboard, and the case has to be taller.
PSU = CFG["psu"]
FLEX = PSU != "pico"
FLOPPY = CFG["floppy_legacy_enable"]
SSD = CFG["ssd_mount_enable"]
# A flat front is solid where the chamfer front has its recess, so the disk slot would be a shaft as deep as the front
# is thick. The drive therefore sits further forward by the depth of the recess, in a pocket in the back of the front.
# The plastic in front of the drive, the eject button and the finger slot are then the same in both fronts.
FLAT_FRONT = not CFG["chamfer_recess_enable"]
VGA = CFG["back_port_vga_enable"]                # cut-out for a DE-15 panel connector in the rear panel

# ---------------------------------------------------------------- parameters
# ---- body: the outer size, the walls and the tube between the front and the rear panel
W = CFG["rook_width"]           # outer width
# outer depth. 210 is the minimum, 211 adds 1 mm between the switch pins and the mainboard
D = CFG["rook_depth"]
HB = CFG["rook_height"]         # height of the case body without the foot
R = CFG["rook_corner_radius"]   # corner radius seen from the front
T = 3.0             # wall thickness
T_REAR = 3.0        # rear panel
REC = 10.0          # front panel: depth of the chamfer
FLOOR = 2.5         # front panel: material behind the groove
T_FRONT = REC + FLOOR
Y_TUBE0 = T_FRONT               # back of the front panel
Y_TUBE1 = D - T_REAR            # inside of the rear panel
X_SPLIT = 4.0       # split between the left side panel and the U-bracket

# ---- screws: M3 with brass heat-set inserts in blind holes. Defaults for CNC Kitchen M3 x 3.0
INS_D = CFG["heatinsert_diameter"]
INS_DEPTH = CFG["heatinsert_depth"]     # hole depth, with room in front of the insert for displaced plastic
INS_WALL = CFG["heatinsert_wall_thickness"]
INS_BOSS_R = max(4.0, INS_D / 2 + INS_WALL)    # radius of round bosses that hold an insert
INS_EXT = 4.0       # narrower extension behind the insert, so the screw does not bottom out
SCREW_HOLE_D = 3.4         # clearance hole for a screw
# Every screw in the case is M3 x 6 with a cylinder head: 3 mm of material under the head and 3 mm in the insert.
HEAD_D, HEAD_H = 6.5, 3.0          # counterbore for the screw head (heads up to 6 mm), and the head height
UNDER_HEAD = 3.0                   # material left under a screw head

# ---- ribs along the edges of the U-bracket, which the front, rear and side panels are screwed to
RIB_H = max(10.0, INS_D + 2 * INS_WALL + 2.0)     # ribs: height
RIB_D = max(11.0, INS_D + 2 * INS_WALL + 3.0)     # ribs: depth from the front or rear panel
RIB_Z = [(T, T + RIB_H), (HB - T - RIB_H, HB - T)]
RIB_Y = [(Y_TUBE0, Y_TUBE0 + RIB_D), (Y_TUBE1 - RIB_D, Y_TUBE1)]
PANEL_SCREW_Z = [T + 4.0, HB - T - 4.0]            # front and rear panel screws, both driven from the inside
FRONT_SCREW_X = [25.0, W - 28.0]
REAR_SCREW_X = [25.0, W - 25.0]
REAR_BOSS_L = RIB_D - UNDER_HEAD - 0.2             # boss on the rear panel that sits in a pocket in the rib
REAR_BOSS_W = 8.0
# Clearance on each side of the boss in its pocket. The U-bracket is printed with one side of the pocket as a small
# bridge, which sags a little without support. 0.25 was tight in a print, and the screw centres the panel anyway.
REAR_BOSS_CLEAR = 0.5
# side panel screws sit in a counterbore that also takes a plug over the head
PLUG_T = 1.0
SIDE_CB = PLUG_T + 0.2 + HEAD_H                    # plug, tape and head
SIDE_BOSS_X1 = SIDE_CB + UNDER_HEAD                # the boss on the side panel ends here, the rib starts just after
RIB_X0 = SIDE_BOSS_X1 + 0.2
SIDE_SCREW_Y = [Y_TUBE0 + 5.5, Y_TUBE1 - 5.5]
SIDE_SCREW_Z = [T + RIB_H / 2, HB - T - RIB_H / 2]

# ---- power supply
FLEX_W, FLEX_H, FLEX_L = 81.5, 40.5, 150.0     # Flex ATX: width and height of the face, and length
FLEX_REST = 3.0     # the ledge or the rails the supply rests on
# Flex ATX supply: against the right wall, with its face on the inside of the rear panel and clear of the ribs
FLEX_X1 = W - T - 0.5
FLEX_X0 = FLEX_X1 - FLEX_W
FLEX_Z0 = (T + RIB_H + 0.5) if PSU == "flexatx_bottom" else (HB - T - RIB_H - 0.5 - FLEX_H)
PICO_H, PICO_T, PICO_W = 36.0, 23.0, 45.0   # PicoPSU above the mainboard, thickness, width (measured)
PICO_OVERHANG = 2.5      # PicoPSU overhang past the front edge of the mainboard (measured, approximate)

# ---- front (Amiga 3000 rotated 90 degrees): the chamfer field with its flat groove
CHAMFER_W = 20.3    # width of the sloping face from each side
GROOVE = 14.0       # flat groove at the bottom of the chamfer
STEEP = 4.0         # width of the steep chamfer at top and bottom
LEFT_M = 22.0       # flat margin to the left of the chamfer field. Equal to TOP_M, so the field sits towards the left
RIGHT_M = W - LEFT_M - 2 * CHAMFER_W - GROOVE
# flat margin, top. The floppy drive hangs below a supply at the top
TOP_M = 22.0 + (12.5 if PSU == "flexatx_top" else 0.0)
BOT_M = 45.0        # flat margin, bottom
XC = LEFT_M + CHAMFER_W + GROOVE / 2      # centre of the groove and the disk slot
Z_REC0, Z_REC1 = BOT_M, HB - TOP_M
Z_GROOVE1 = Z_REC1 - STEEP
# decorative grooves in the chamfers
DECO_W, DECO_D = 1.8, 0.5       # decorative groove
DECO_END = 1.0                  # the groove stops this far from the top and bottom edge of the chamfer
# Centres of the decorative grooves, across the front
DECO_GROOVES = []
if not FLAT_FRONT:
    if CFG["deco_groove_left_enable"]:
        DECO_GROOVES.append(XC - CFG["deco_groove_left_offset"])
    if CFG["deco_groove_right_enable"]:
        DECO_GROOVES.append(XC + CFG["deco_groove_right_offset"])
# LED windows in the groove
LED_W, LED_L = CFG["led_window_width"], CFG["led_window_length"]
LED_TOP_GAP = 2.0   # from the top of the groove to the first LED
LED_PITCH = 7.0
# The LED centres and the disk slot are placed for a 5.0 long window and do not move with led_window_length, so the
# floppy shelf in the side panel stays where it is.
Z_LEDS = [Z_GROOVE1 - LED_TOP_GAP - 2.5 - i * LED_PITCH for i in range(2)]
# disk slot
SLOT_L, SLOT_W = 100.0, 8.0
Z_SLOT1 = Z_LEDS[-1] - 2.5 - 3.5            # disk slot placed just below the LEDs
ZC_SLOT = Z_SLOT1 - SLOT_L / 2
SLOT_FACE_Y = 0.0 if FLAT_FRONT else REC    # the surface round the slot: the bottom of the groove, or the flat front
SLOT_BACK_Y = SLOT_FACE_Y + FLOOR           # and the back of the plastic there
# case badge
BADGE, BADGE_MARGIN, BADGE_D = 25.0, 1.0, 1.0   # recess for a 25 x 25 case badge
BADGE_X, BADGE_Z = 6.5, 6.5     # from the side (or from the button pocket) and from the bottom edge of the front
BADGE_RIGHT = True              # badge at the bottom right instead of the left

# ---- power and reset buttons in the front, and the MX switches behind them
BTN_RIGHT = True    # buttons at the right edge instead of the left
BTN_LOW = True      # button pocket at the bottom, lower edge in line with the badge recess
BTN_POCKET_D = 3.0  # depth of the pocket for power and reset
BTN_W = 7.0         # the buttons stand on end
BTN_PWR_L, BTN_RST_L = 12.0, 8.0     # gives a pocket as tall as the badge recess (27)
BTN_GAP, BTN_EDGE = 2.0, 2.5
BTN_XC = 7.5        # button centre from the side. The MX switch then sits about 3.6 mm further in than the button
BTN_OUT = 3.5       # the button protrudes this far in front of the panel at rest
BTN_CLEAR = 0.4     # between the button and the wall of its opening
# The button is a long lever on the switch stem and wandered in a plain opening with 0.3 of clearance, scraping on the
# wall. Rounded ribs along the travel now guide it, two on each long side and one on each short side.
BTN_GUIDE_CLEAR = 0.15     # between the button and the guide ribs
BTN_GUIDE_R = 0.6
# Between the foot of the button and the back of the front at rest. The switch then sets the rest position, and its
# stem always returns all the way: a click bar only resets at the very top
BTN_FOOT_GAP = 0.6
BTN_BOSS_R = 2.75          # boss round the cross socket, the 5.5 mm of a keycap post, which also fits stems with walls
BTN_FACE_CH = 0.5          # chamfer round the face of the button, which is printed face down: takes the elephant foot
BTN_FOOT_T = 3.0        # foot of the button behind the front panel
BTN_BOSS_L = 4.0        # boss with a cross socket for the switch stem
# MX switches behind the buttons, common MX footprint. Plate cut-out and fit verified in a test print of the U-bracket
MX_BODY = 15.6      # housing, square
MX_CUT = 14.0       # cut-out in the switch plate
MX_PLATE_T = 1.5
MX_STEM = 3.6       # stem above the top of the housing
MX_TOP = 6.6        # top of the housing to the upper side of the plate
MX_BELOW = 5.0      # upper side of the plate to the bottom of the housing
MX_PINS = 3.3
MX_X = W - T - 0.7 - MX_BODY / 2      # switch centre, as far towards the right wall as possible
# buttons in the front panel, from the top of the pocket: (part name, length)
FRONT_BUTTONS = []
if POWER == "front":
    FRONT_BUTTONS.append(("button_power", BTN_PWR_L))
elif POWER == "front_wide":
    FRONT_BUTTONS.append(("button_power", BTN_PWR_L + BTN_GAP + BTN_RST_L))
if RESET == "front":
    FRONT_BUTTONS.append(("button_reset", BTN_RST_L))
if CFG["button_front_order"] == "power_bottom":      # the larger button at the bottom, nearest the corner of the case
    FRONT_BUTTONS.reverse()           # the switches stay where they are, so the switch plate is the same either way
BTN_LENGTHS = [l for _, l in FRONT_BUTTONS]
if len(FRONT_BUTTONS) == 2:
    MX_Z = [27.5, 11.5]               # upper and lower switch. 16 mm between centres
else:
    MX_Z = [BADGE_Z + BTN_EDGE + l / 2 for l in BTN_LENGTHS]     # a single switch sits centred behind its button
Y_MX_TOP = T_FRONT + BTN_FOOT_T + BTN_BOSS_L           # top of the housing
Y_MX_PLATE = Y_MX_TOP + MX_TOP                 # front face of the switch plate
Y_MX_END = Y_MX_PLATE + MX_BELOW + MX_PINS     # pin tips
# the lower front rib stops here to make room for the switches
RIB_FRONT_BOTTOM_X1 = (MX_X - MX_BODY / 2 - 2.0) if BTN_LENGTHS else W - T

# ---- mainboard (Mini-ITX 170 x 170). Mounting holes and standoffs verified in a test print of the U-bracket
# Size of the mainboard: along the rear edge, and from the rear edge to the front edge. The mounting holes follow
# Mini-ITX, but the DeniseITX is larger than the 170 x 170 of the standard: 172.91 x 171.58 in the board outline of
# revision 2.1. The rear edge and the edge by the Zorro slots are where the standard has them, and the extra is at the
# opposite edges. Other revisions may differ. On a revision 2.x board in a case of depth 211, the gap to the switches
# looks like the 1.0 mm this size gives. The Alicia is given the same size, which is the safe side for the clearance
# check: a 3D model of it has this outline, but the board may be closer to the standard.
PCB_U, PCB_V = (170.0, 170.0) if MAINBOARD == "pc_itx" else (172.91, 171.58)
PCB_T = 1.6
STANDOFF = 6.0
# mounting holes: (u from the Zorro edge, v from the rear edge)
ITX_HOLES = [(6.35, 10.16), (163.83, 33.02), (6.35, 165.1), (163.83, 165.1)]
# Zorro edge of the board above the bottom of the body. A Flex ATX supply at the bottom lies above the lower ribs, and
# the board is lifted over it with room for the lips of the Zorro covers
BOARD_Z0 = (T + RIB_H + 0.5 + FLEX_H + 6.0) if PSU == "flexatx_bottom" else 15.0
X_PCB_UNDER = W - T - STANDOFF        # underside of the PCB, on top of the standoffs
X_PCB = X_PCB_UNDER - PCB_T           # component side of the PCB
COMP_H = 14.0       # tallest ordinary component ESTIMATE
# Room kept free above the whole mainboard. 50 covers a DeniseITX with an accelerator in the CPU socket: a TF534 on a
# socket extender with a disk on module on top measures 49 above the board. That stack met the floppy drive in the
# first complete case, which was 117 wide.
MB_CLEAR = CFG["mainboard_clearance"]
# RAM module of the DeniseITX: a SIMM that stands on the board along the upper edge. Modules are usually 25.4 to 26.0
# high, and the PlusRAM-2 is 25.33. A few are as high as 31.75. Position and seat height from a 3D model of the board.
RAM_H, RAM_SEAT = 26.0, 0.5          # height of the module, and the lower edge of the module above the board
RAM_U, RAM_V = (162.9, 171.5), (41.4, 149.0)

# ---- I/O cut-outs in the rear panel, one layout per mainboard, in the coordinates of an ATX I/O shield
IO_AP_W, IO_AP_H = 158.75, 44.45   # ATX I/O aperture
IO_AP_EDGE = 2.0                   # a shield reaches this far outside the aperture all round
IO_SHIELD_W, IO_SHIELD_H = 162.75, 48.45    # outline of a loose ATX shield
IO_RIM = 1.0                       # the rim left for a loose shield to clip to
IO_BELOW_PCB = 2.24                # edge of the aperture below the underside of the PCB (ATX)
# centre of the aperture measured from the Zorro edge. Fitted to a picture of the board, verified in a test print of
# the rear panel
IO_CENTER_U = 92.2
# D-sub connectors. The opening is D-shaped, with the wide side away from the PCB
DSUB_HALF_H = 5.9                  # the opening reaches this far to each side of the centre of the connector
DSUB_WIDE_IN, DSUB_NARROW_IN = 2.55, 4.15   # its wide and its narrow side end this far inside the jack screws
DSUB_R = 2.8                       # corner radius of the opening
# Only for the Alicia. The two joystick ports are one stacked connector, which exists with two distances between the
# ports.
ALICIA_DB9_PITCH = {"standard": 15.88, "daredevil": 19.05}.get(CFG["alicia_backplane"], CFG["alicia_db9_pitch"])
# PiStorm32-Lite CM4 expansion breakout (PiStorm32 IO revB) for the Alicia: a 55.0 x 107.5 mm board above the mainboard
# with HDMI, Ethernet and USB at the rear. The outline of the board is from its published fabrication files.
CM4_BOARD = (72.6, 127.6, 27.8, 29.4, 107.5)                   # sx0, sx1, sy0, sy1 and length


class IoLayout(NamedTuple):
    """The cut-outs for one mainboard. Positions are in shield coordinates, see io_to_panel."""
    rects: list = []                # openings, (sx0, sy0, sx1, sy1)
    circles: list = []              # openings, (sx, sy, diameter)
    dsubs: list = []                # D-sub connectors, (sx, sy, distance between the jack screws)
    ovals: list = []                # openings, (sx, sy, width, height)
    polygons: list = []             # openings, each a list of corners (sx, sy)
    pockets: list = []              # pockets on the inside for the connector housings, ((sx0, sy0), (sx1, sy1))
    pocket_left: float = 0.8        # material left in the pockets
    jack_screw_holes: bool = True   # a hole at each jack screw of a D-sub connector
    loose_shield: bool = False      # a pocket on the inside for the I/O shield that came with the board


def io_denise():
    """Cut-outs for the DeniseITX in shield coordinates (0..162.75 x 0..48.45): sx = 173.575 - u, sy = height above the
    board + 5.81. One opening per connector. The round openings, and the extent of the D-sub connectors along the
    edge, are verified in a test print with plugs in every port. The centres of the D-sub connectors are from a 3D
    model of the board, which agrees with that print within 0.4 mm. Until v0.35 the D-sub connectors shared two long
    rectangles, (16.1, 5.0)-(151.25, 18.6) and (16.1, 24.5)-(100.75, 38.1).
    Mouse and keyboard were at (9.0, 12.35) and (9.0, 27.6) until v0.36. With the panel held by the jack screws of the
    D-sub connectors, the two sockets sat about 0.4 towards the upper edge of the board and 0.7 further from the board,
    measured in photos of the v0.36 print. MEASURED IN PHOTOS, about 0.2 either way."""
    return IoLayout(
        circles=[(157.5, 12.9, 7.5), (8.6, 13.05, 11.5), (8.6, 28.3, 11.5)],       # audio, mouse, keyboard
        # the lower row is 6.35 above the board, the upper 25.40
        dsubs=[(125.53, 12.16, 44.27),                                             # DB23 video
               (84.73, 12.16, 25.0), (84.73, 31.21, 25.0),                         # two DB9: joystick and mouse
               (42.50, 12.16, 47.04), (42.50, 31.21, 47.04)],                      # two DB25: parallel and serial
        # The fronts of the connector housings stand 2.8 to 3.1 mm behind the rear edge of the board, measured, which
        # is 2 mm into the rear panel. They sit in pockets on the inside, so the panel closes against the U-bracket and
        # the shells reach as far out as through a sheet metal shield. Kept clear of the Zorro openings.
        pockets=[((0.4, 5.2), (152.9, 19.2)), ((0.4, 19.2), (102.1, 38.4))],
        pocket_left=0.8)


def io_pc_itx():
    """Any Mini-ITX board: the standard ATX aperture for a loose I/O shield, with a pocket on the inside so the shield
    can clip to a thin rim."""
    return IoLayout(rects=[(IO_AP_EDGE, IO_AP_EDGE, IO_AP_EDGE + IO_AP_W, IO_AP_EDGE + IO_AP_H)], loose_shield=True)


def io_alicia():
    """Cut-outs for the Alicia 1200, taken from an I/O shield made for it and used with real boards. The positions agree
    within 0.7 mm with a 3D model of the board. Not tried with a board in this case yet.
    With the CM4 expansion, also the openings for that board and the two screw holes for its support, from the same
    shield."""
    hd15 = (19.10, 31.00)                                         # HD15 (RGB), above keyboard and mouse
    db9 = [(51.88, 12.15), (51.88, 12.15 + ALICIA_DB9_PITCH)]     # two DB9, stacked
    rects = [(96.60, 4.80, 160.60, 16.60)]                        # PCMCIA
    circles = [(10.50, 11.95, 11.5), (27.75, 12.15, 11.5)]        # PS/2 keyboard and mouse
    circles += [(c[0] + dx, c[1], 3.4) for c in [hd15] + db9 for dx in (-12.5, 12.5)]   # jack screws
    polygons = []
    # The connector housings and the rear edge of the PCB sit in a pocket on the inside of the rear panel, so the
    # outside stays flat and the connectors reach as far out as through a sheet metal shield.
    pockets = [((-0.03, 3.41), (174.18, max(38.41, db9[1][1] + 7.2)))]
    if CM4:
        rects += [(91.60, 29.40, 108.60, 44.35), (111.00, 30.15, 126.10, 37.70)]         # Ethernet, USB
        circles += [(82.10, 25.27, 3.2), (118.10, 25.27, 3.2)]       # for the printed support of the board
        polygons.append([(73.20, 36.50), (89.20, 36.50), (89.20, 32.10), (86.70, 29.95), (75.75, 29.95),
                         (73.20, 32.10)])                            # HDMI
        pockets.append(((71.5, 38.0), (128.7, 45.7)))                # the pocket reaches up behind the Ethernet jack
    return IoLayout(
        rects=rects, circles=circles, polygons=polygons, pockets=pockets, pocket_left=1.0,
        dsubs=[(c[0], c[1], 25.0) for c in [hd15] + db9],
        ovals=[(75.50, 12.95, 11.0, 12.5), (89.35, 12.95, 11.0, 12.5)],                  # audio
        jack_screw_holes=False)                                      # they are among the circles


IO = {"denise_itx": io_denise, "pc_itx": io_pc_itx, "alicia_itx": io_alicia}[MAINBOARD]()
IO_SY_MAX = max([r[3] for r in IO.rects] + [pocket[1][1] for pocket in IO.pockets])
IO_X_MIN = X_PCB_UNDER - (IO_SY_MAX - IO_AP_EDGE - IO_BELOW_PCB)   # left edge of the I/O cut-outs and pockets
# Rear edge of the PCB to the inside of the rear panel ESTIMATE. Negative for the Alicia, whose edge sits in the pocket
IO_GAP = IO.pocket_left - T_REAR + 1.0 if MAINBOARD == "alicia_itx" else 1.0
Y_PCB_REAR = Y_TUBE1 - IO_GAP
Y_PCB_FRONT = Y_PCB_REAR - PCB_V
# zone reserved for a future SD card opening at the right edge (not modelled, only kept free)
SD_Z0, SD_Z1 = T + 35.0, T + 115.0
SD_DEPTH = 26.0     # from the front edge of the mainboard and inwards
SD_OFFSET = 15.0    # from the underside of the mainboard and out to the left

# ---- rear panel: vents, Zorro openings, DC jack and VGA
REAR_CUT_Y0, REAR_CUT_Y1 = Y_TUBE1 - 1, D + 1            # a cut right through the rear panel starts and ends here
VENT_X0, VENT_X1 = 10.0, min(64.0, IO_X_MIN - 2.0)       # exhaust vents, kept clear of the I/O cut-outs
VENT_Z0, VENT_SLOT, VENT_PITCH = 125.0, 3.0, 7.0         # the lowest vent, the height of a vent and their pitch
INTAKE_SLOT, INTAKE_PITCH = 4.0, 9.0                     # air intake under the mainboard: width and pitch of its slots
# Zorro cards: two slots, card planes read from a picture of the board and verified in a test print of the rear panel
ZORRO_U = [5.2, 5.2 + 15.24]       # card plane from the lower edge of the mainboard
ZORRO_OPEN_W = 11.0
SLOT_FIELD_H = 14.0                # height of the field a custom slot may cut in, centred on the card plane
# extent of the opening, measured from the right side since the cards hang on the mainboard. 31 and 91 at width 117
ZORRO_X0, ZORRO_X1 = W - 86.0, W - 26.0
# Lip and blanking cover patterned on a standard PCI blanking cover, narrowed and shortened:
# a plate against the inside of the rear panel, a tab bent inwards at the end furthest from the mainboard, screw hole
# 6.45 above the underside of the plate and 1.5 off centre in the original. The screw runs in the insertion direction
# of the card.
LIP_X0, LIP_X1 = W - 94.1, W - 87.6   # the lip in X. 22.9 and 29.4 at width 117
LIP_D = 10.2                       # how far the lip stands in from the rear panel
# the lip in Z relative to the card plane. The rest of the width is the neck of the cover
LIP_Z = (-2.25, 6.25)
LIP_HOLE_IN = 6.45                 # insert hole from the inside of the rear panel (as on the standard cover)
LIP_HOLE_DZ = 2.0                  # insert hole relative to the card plane
COVER_W = 12.5
COVER_T = 1.5
COVER_TAB_H = 13.5
# DC and VGA sit above the Zorro openings, so the screws in the lips can be reached from the left
DC_X, DC_Z, DC_D = 14.0, 52.0, CFG["back_port_dc_diameter"]   # neck measured to 7.75
DC_REC_D, DC_REC_LEFT = 12.1, 2.0    # recess on the inside and the material left. Neck 4.5 long, nut 1.88 thick
VGA_X, VGA_Z = 44.0, 52.0          # DE-15 lying down
VGA_OPEN_W, VGA_OPEN_H, VGA_OPEN_R = 18.0, 10.0, 2.0      # opening for the connector, and its corner radius ESTIMATE
VGA_SCREW_PITCH, VGA_SCREW_D = 25.0, 3.2                  # the two screw holes ESTIMATE
# recess for the housing of the panel connector, and the material left. 1.5 was too thick; 1.2, 1.0 and 0.8 all fit
# in the test gauge
VGA_REC_W, VGA_REC_H, VGA_REC_LEFT = 32.6 + 0.6, 12.7 + 0.6, CFG["back_port_vga_rim_thickness"]
VGA_REC_LEFT_TEST = [1.2, 1.0, 0.8]    # the three thicknesses in the test gauge

# ---- floppy drive, standard 3.5", with its eject button, finger slot and shelf
FD_W, FD_H, FD_L = 101.6, 25.4, 129.0   # length = 21 + 60 + 30 + 18, measured with calipers
FD_SLOT_FROM_TOP = 9.0 + 3.3 / 2   # 9 mm from the lid to the disk (measured), plus half the thickness of a disk
FD_X0 = XC - FD_SLOT_FROM_TOP      # the lid of the drive, which faces left
# Exact holes for the side holes of the drive: 21, 81 and 111 from the front of the drive. M3 x 0.5.
# Verified with the test gauge against a Chinon FZ-354 without face plate: all three positions fit, hole height 5.0.
FD_HOLES_Y = [21.0, 81.0, 111.0]
# hole centre above the bottom plate of the drive. 5.0 for a Chinon FZ-354
FD_HOLE_UP = CFG["floppy_mount_hole_height"]
FD_REAR_HOLE = FD_HOLES_Y[-1]
FD_HOLE_UPS_TEST = [5.0, 5.5, 6.0]         # the hole heights in the test gauge, front to rear
# Eject button for a Chinon FZ-354 without face plate. The drive has a sheet metal hook instead of a button: a strip
# 24.81 wide and 5.0 high, bent down from the disk tray, with a 9.93 x 1.49 tongue on its upper edge between two legs
# that leave a 16.66 wide opening. The button sits on the hook like a saddle: a lip goes down behind the strip and the
# tongue goes up into the button. Measured with calipers where possible. The position is read from pictures: the centre
# of the hook is 35.7 from the centre of the drive and the lower edge of the strip is 22.6 below the lid. ESTIMATE
EJECT_L, EJECT_W = 22.0, 5.0         # stem of the button, as seen from the front
EJECT_R = 0.8                        # corner radius of the stem
# stem centre from the centre of the groove: the hole sits just inside the chamfer
EJECT_DX = GROOVE / 2 + 1.0 + EJECT_W / 2
EJECT_FROM_TOP = 14.3                # eject centre below the upper end of the disk slot
EJECT_X, EJECT_Z = XC + EJECT_DX, Z_SLOT1 - EJECT_FROM_TOP      # centre of the stem
# the flat face stands at least this far out of the chamfer with a disk in the drive
EJECT_OUT = 4.0
EJECT_FACE_R = 0.6                   # rounding of the edge of the face
EJECT_PLATE_T = 1.2                  # the part of the button in front of the hook that is wider than the stem
# the hook stands this far in front of the drive with a disk in, and 1.5 inside without ESTIMATE
EJECT_HOOK_OUT = 1.0
EJECT_TRAVEL = 2.5                   # the hook moves this far in when the button is pressed ESTIMATE
EJECT_STRIP_LOW = 22.6               # lower edge of the strip below the lid ESTIMATE
EJECT_STRIP_H, EJECT_TONGUE_H, EJECT_TONGUE_W, EJECT_OPEN_W = 5.0, 1.49, 9.93, 16.66
# slot for the sheet metal, which measures 0.45 to 0.55. Press fit, tune with the test buttons
EJECT_SLOT = 0.6
EJECT_SLOTS_TEST = (0.5, 0.6, 0.7)   # the three test buttons, marked with one, two and three notches
EJECT_LIP_T, EJECT_LIP_D = 1.2, 5.0  # the lip behind the strip. There is 6 mm of free depth
# Where the drive sits behind the front, see FLAT_FRONT
FD_FORWARD = REC if FLAT_FRONT else 0.0
# front of the drive to the back of the front panel: hook, button and air. Negative when the drive stands in the front
FD_GAP = EJECT_HOOK_OUT + EJECT_PLATE_T + 0.4 - FD_FORWARD
FD_POCKET_SIDE = 0.8    # room round the drive in the pocket of a flat front
FD_POCKET_SWING = 1.5   # and at the right, where the corner of the drive passes when the side panel swings in
# Finger slot: room for a finger at the middle of the disk slot, so a disk can be pushed all the way in.
# pocket  a recess on each side of the slot that follows the surface, with a ramp down to the edge of the slot, as on
#         an Amiga 3000
# ramp    the ramp alone, across the flat bottom of the groove, as on a Checkmate A1500 Plus
# notch   the slot widened to the width of the groove, right through the front
FINGER = CFG["floppy_finger_slot"] if FLOPPY else "none"
FINGER_L = CFG["floppy_finger_slot_length"]     # along the disk slot
FINGER_POCKET_W = 10.0     # the pocket reaches this far out from the edge of the slot
FINGER_POCKET_D = 1.5      # depth of the pocket below the surface
FINGER_EDGE = 0.2          # thickness left at the edge of the slot, one layer
FINGER_R = 1.0             # radius of the corners, as seen from the front
# reach from the centre of the slot
FINGER_OUT = {"pocket": 4.0 + FINGER_POCKET_W, "ramp": 7.0, "notch": 7.0, "none": 0.0}[FINGER]
# floppy shelf on the left side panel
SHELF_T = 4.0
SHELF_Y0, SHELF_Y1 = 1.5, FD_REAR_HOLE + 10.0   # extent of the shelf behind the front panel
GUSSET = 15.0                     # small gussets under the shelf

# ---- foot: one grill foot, or four separate feet with TPU pads
FOOT_FIN_T, FOOT_FIN_GAP, FOOT_FINS = CFG["rook_foot_grill_height"], CFG["rook_foot_grill_gap"], CFG["rook_foot_grills"]
FOOT_H = FOOT_FINS * FOOT_FIN_T + (FOOT_FINS - 1) * FOOT_FIN_GAP      # foot, 14.0 with the default values
FOOT_INSET = 4.0
# the wall the foot sits on: its size across the case, from the left or the bottom edge
BASE_A = HB if DESKTOP else W
# (distance across that wall, y). The front pair sits behind the switches: until v0.38 it was at y 27, where the head of
# the screw at the right met the switch plate and the lower switch. On the right wall both rows are outside the
# mainboard, below its lower edge and above its upper edge
FOOT_SCREWS = [(10.0, 44.0), (BASE_A - 10.0, 44.0), (10.0, D - 34.0), (BASE_A - 10.0, D - 34.0)]
# separate feet with TPU pads, as an alternative to the grill foot
PAD_H, PAD_D = CFG["bottom_pad_height"], CFG["bottom_pad_diameter"]
PAD_REC, PAD_TPU_T, PAD_EXT = 1.5, 2.5, 2.0     # recess for the TPU pad, pad thickness, hole extension below the insert

# ---- 2.5" SSD flat against the left side panel, above the floppy shelf and to the left of the drive, connector end up
# It sits between four ears on the panel and is screwed through them into its side holes, so nothing shows on the
# outside. Mount it while the side panel is off the case.
# Outline and side holes after SFF-8201 as remembered, ESTIMATE until tried against a drive.
SSD_L, SSD_W, SSD_T = 100.0, 69.85, 7.0
SSD_HOLE_UP = 3.0                  # side holes above the bottom face of the drive
SSD_HOLE_Z = (14.0, 90.6)          # side holes from the connector end
SSD_GAP = 0.25                     # play between the drive and each ear
SSD_EAR_T, SSD_EAR_W = 3.0, 10.0   # thickness of an ear and its width along the drive
SSD_Y0 = T_FRONT + 25.0
SSD_Y1 = SSD_Y0 + SSD_W
SSD_Z0 = 86.0


# ---------------------------------------------------------------- validation
EPS = 1e-6          # slack in the comparisons, so a value that is exactly at its limit passes


def check_options():
    """Choices that do not go together, or that are planned but not built yet."""
    if MAINBOARD == "alicia_itx":
        warn("the cut-outs for mainboard=alicia_itx follow an I/O shield made for the Alicia, but have not been "
             "tried with a board in this case yet")
    if CM4 and MAINBOARD != "alicia_itx":
        config_error(f"alicia_backplane_cm4_expansion_enable=true is not possible with mainboard={MAINBOARD}. "
                     "The CM4 expansion is for the PiStorm32-Lite, which fits the Alicia only")
    for key in ZORRO_KEYS:
        if not HAS_ZORRO and key in CFG_GIVEN and CFG[key] != "closed":
            config_error(f"{key}={CFG[key]} is not possible, mainboard={MAINBOARD} has no Zorro slots")
    # a wide power button takes the place of the reset button on the same side
    if POWER == "front_wide" and RESET == "front":
        config_error("button_power=front_wide needs button_reset=back or none")
    if POWER == "back_wide" and RESET == "back":
        config_error("button_power=back_wide needs button_reset=front or none")
    for key, value in (("button_power", POWER), ("button_reset", RESET)):
        if "back" in value:
            config_error(f"{key}={value} is planned but not available yet")
    if POWER == "none":
        warn("button_power=none leaves the case without a power button. The DeniseITX needs a pulse on its "
             "power input to turn on")
    if MAINBOARD == "alicia_itx" and not 13.0 <= ALICIA_DB9_PITCH <= 22.0:
        config_error(f"alicia_db9_pitch={ALICIA_DB9_PITCH:g} must be between 13 and 22")


def min_height():
    """The mainboard must clear the upper rib, and the front must hold the LEDs and the floppy slot."""
    h_min = BOARD_Z0 + PCB_U + RIB_H + T + 1.0
    if FLOPPY:
        h_min = max(h_min, BOT_M + TOP_M + 2 * STEEP + LED_TOP_GAP + LED_L + LED_PITCH + 3.5 + SLOT_L)
    if PSU == "flexatx_top":      # above the mainboard: the ledge, the supply, and the upper ribs
        h_min = max(h_min, BOARD_Z0 + PCB_U + 1.0 + FLEX_REST + FLEX_H + 0.5 + RIB_H + T)
    return h_min


def min_depth():
    """The front edge of the mainboard must sit behind the pins of the power and reset switches."""
    if BTN_LENGTHS:
        # the pin tips of the switches level with the front edge of the mainboard. Built and found to work with a
        # DeniseITX: the pins end below the board
        d_min = Y_MX_END + PCB_V + IO_GAP + T_REAR
    else:                                              # without switches the PicoPSU overhang sets the limit
        d_min = T_FRONT + 1.0 + PICO_OVERHANG + PCB_V + IO_GAP + T_REAR
    if FLEX:
        d_min = max(d_min, Y_MX_END + 3.0 + FLEX_L + T_REAR if BTN_LENGTHS else T_FRONT + 20.0 + FLEX_L + T_REAR)
    return d_min


def min_width():
    """Front layout, rear panel cut-outs, Zorro card height, and the floppy drive clear of what stands on the
    mainboard."""
    w_min = LEFT_M + 2 * CHAMFER_W + GROOVE + BTN_XC + BTN_W / 2 + BTN_EDGE + 2.0
    io_w = X_PCB_UNDER - IO_X_MIN                                              # width taken by the I/O cut-outs
    w_min = max(w_min, VENT_X0 + 30.0 + 2.0 + io_w + T + STANDOFF)             # room for 30 mm wide vents
    if VGA:
        w_min = max(w_min, VGA_X + VGA_REC_W / 2 + 2.0 + io_w + T + STANDOFF)  # VGA clear of the I/O cut-outs
    if any(ZORRO_CARDS):
        w_min = max(w_min, T + 74.0 + 1.5 + PCB_T + STANDOFF + T)              # 74 mm high Zorro card
    if FLOPPY:
        w_min = max(w_min, FD_X0 + FD_H + max(MB_CLEAR, PICO_H + 4.0) + PCB_T + STANDOFF + T)
    if FLEX:
        w_min = max(w_min, T + 0.5 + FLEX_W + 0.5 + T)
    return w_min


def check_case_size():
    """The outer size against the minimums of this configuration, and the corner radius."""
    d_min = min_depth()
    for key, val, low in (("rook_height", HB, min_height()), ("rook_depth", D, d_min), ("rook_width", W, min_width())):
        if val < low - EPS:
            config_error(f"{key}={val:g} is too small, the minimum with this configuration is {low:.1f}")
    if BTN_LENGTHS and D < d_min + 1.0 - EPS:
        warn(f"rook_depth={D:g} leaves only {max(0.0, D - d_min):.1f} mm between the switch pins and the "
             f"edge of the mainboard, {math.ceil(d_min + 1.0 - 0.05):d} or more is recommended")
    if R != 0 and not 0.5 <= R <= 6.0:
        config_error(f"rook_corner_radius={R:g} must be 0, for square corners, or between 0.5 and 6.0")


def check_bottom():
    """The grill foot or the pads must be high enough to hold their heat inserts."""
    if BOTTOM == "foot_grill":
        if FOOT_FINS < 1 or FOOT_FIN_T < 0.8 or FOOT_FIN_GAP < 0:
            config_error("rook_foot_grills must be at least 1, rook_foot_grill_height at least 0.8 and "
                         "rook_foot_grill_gap not negative")
        foot_min = INS_DEPTH + INS_EXT + 1.5
        if FOOT_H < foot_min - EPS:
            config_error(f"the foot is {FOOT_H:g} high, it must be at least {foot_min:g} to hold the heat inserts")
    if BOTTOM == "foot_pads":
        pad_min = INS_DEPTH + PAD_EXT + 1.0 + PAD_REC
        if PAD_H < pad_min - EPS:
            config_error(f"bottom_pad_height={PAD_H:g} is too low, the minimum with these heat inserts is {pad_min:g}")
        pad_d_min = max(12.0, INS_D + 2 * INS_WALL + 4.0)
        if not pad_d_min - EPS <= PAD_D <= 20.0 + EPS:
            config_error(f"bottom_pad_diameter={PAD_D:g} must be between {pad_d_min:g} and 20")


def check_ssd():
    ssd_top = SSD_Z0 + SSD_L + 25.0                    # the drive and its cable
    if SSD and ssd_top > HB - T + EPS:
        config_error(f"ssd_mount_enable needs rook_height of at least {ssd_top + T:.0f} for the drive and its cable")


def check_inserts():
    """The heat inserts must fit the plastic they sit in."""
    if INS_D < 2.0 or INS_DEPTH < 2.0 or INS_WALL < 0.8:
        config_error("heatinsert_diameter and heatinsert_depth must be at least 2.0 and heatinsert_wall_thickness "
                     "at least 0.8")
    if INS_DEPTH + 3.0 + 1.5 > T_FRONT + EPS:
        config_error(f"heatinsert_depth={INS_DEPTH:g} is too deep for the {T_FRONT:g} mm front panel")
    if ZORRO and INS_D / 2 + INS_WALL > (LIP_Z[1] - LIP_Z[0]) / 2 + EPS:
        warn(f"the Zorro lips are too narrow for heatinsert_wall_thickness={INS_WALL:g}")


def check_front():
    """The LED windows must fit the groove, and each decorative groove must lie in its chamfer."""
    if not (0.5 <= LED_W <= GROOVE - 2.0 and 0.5 <= LED_L <= LED_PITCH - 1.0):
        config_error(f"led_window_width must be 0.5 to {GROOVE - 2.0:g} and led_window_length 0.5 to "
                     f"{LED_PITCH - 1.0:g}")
    # a decorative groove lies in its chamfer, and the one at the right clears the eject button
    lo, hi = GROOVE / 2 + DECO_W / 2 + 1.0, GROOVE / 2 + CHAMFER_W - DECO_W / 2 - 1.0
    lo_r = max(lo, EJECT_DX + EJECT_W / 2 + 0.8 + DECO_W / 2 + 1.5) if FLOPPY else lo
    if FINGER == "pocket" and not FLAT_FRONT:        # the grooves clear the pocket of the finger slot
        lo, lo_r = max(lo, FINGER_OUT + DECO_W / 2 + 1.0), max(lo_r, FINGER_OUT + DECO_W / 2 + 1.0)
    for side, low in (("left", lo), ("right", lo_r)):
        off = CFG[f"deco_groove_{side}_offset"]
        if not FLAT_FRONT and CFG[f"deco_groove_{side}_enable"] and not low <= off <= hi:
            config_error(f"deco_groove_{side}_offset={off:g} must be between {low:g} and {hi:g}")


def check_floppy():
    if FINGER != "none" and not 15.0 - EPS <= FINGER_L <= 44.0 + EPS:
        config_error(f"floppy_finger_slot_length={FINGER_L:g} must be between 15 and 44")
    if FLOPPY and not 2.5 <= FD_HOLE_UP <= 12.0:
        config_error(f"floppy_mount_hole_height={FD_HOLE_UP:g} must be between 2.5 and 12.0")


def check_rear_ports():
    if not 0.8 - EPS <= VGA_REC_LEFT <= 1.2 + EPS:
        config_error(f"back_port_vga_rim_thickness={VGA_REC_LEFT:g} must be between 0.8 and 1.2")
    if not 3.0 <= DC_D <= 20.0:
        config_error(f"back_port_dc_diameter={DC_D:g} must be between 3.0 and 20.0")


def warn_print_volume():
    """Bambu Lab H2D, single nozzle: 325 x 320 x 325 mm. The U-bracket lies on its right wall."""
    a, b = sorted((HB, Y_TUBE1 - Y_TUBE0), reverse=True)
    if a > 325.0 or b > 320.0 or W > 325.0:
        warn(f"{W:g} x {D:g} x {HB:g} exceeds the Bambu Lab H2D single nozzle volume of 325 x 320 x 325 mm")


def validate_config():
    """Stop on values the design cannot hold, warn on values that exceed the Bambu Lab H2D single nozzle volume.
    The first value that fails stops the script, so the order here is the order the messages come in."""
    check_options()
    check_case_size()
    check_bottom()
    check_ssd()
    check_inserts()
    check_front()
    if not COMP_H <= MB_CLEAR <= 90.0:
        config_error(f"mainboard_clearance={MB_CLEAR:g} must be between {COMP_H:g} and 90")
    check_floppy()
    check_rear_ports()
    warn_print_volume()


validate_config()


# ---------------------------------------------------------------- helpers
def box(x0, x1, y0, y1, z0, z1):
    """A box from where it starts and ends along each axis."""
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(p, d, r, h):
    """A cylinder with radius r and height h, from point p in direction d."""
    return cq.Solid.makeCylinder(r, h, V(*p), V(*d))


def insert_hole(p, d, ext=INS_EXT):
    """Hole for an M3 heat-set insert from the surface at point p, inwards in direction d."""
    p0 = [p[i] - 0.5 * d[i] for i in range(3)]
    h = cq.Solid.makeCylinder(INS_D / 2, INS_DEPTH + 0.5, V(*p0), V(*d))
    return h.fuse(cq.Solid.makeCylinder(1.6, INS_DEPTH + 0.5 + ext, V(*p0), V(*d)))


def slots(start, stop, width, pitch):
    """Where each slot in a row of vents starts and ends, for slots that begin before stop."""
    out = []
    while start < stop:
        out.append((start, start + width))
        start += pitch
    return out


def solid(shape):
    """The shape itself, whether it comes as a workplane or as a solid."""
    return shape.val() if hasattr(shape, "val") else shape


def rounded(y0, y1, inset=0.0, r=R):
    """A slice of the body from y0 to y1, with the corners of the case. With an inset, the space inside the walls."""
    b = box(inset, W - inset, y0, y1, inset, HB - inset)
    return b.edges("|Y").fillet(r) if r > 0 else b


def body_tube():
    """The four walls of the body as one tube. It is split into the U-bracket and the left side panel."""
    return rounded(Y_TUBE0, Y_TUBE1).cut(rounded(Y_TUBE0 - 1, Y_TUBE1 + 1, inset=T, r=1.0))


def on_base(s):
    """The foot and the pads are modelled under the bottom wall. In a desktop case they go on the right wall instead."""
    return s.rotate((0, 0, 0), (0, 1, 0), -90).translate((W, 0, 0)) if DESKTOP else s


def io_to_panel(sx, sy):
    """Shield coordinate -> (x, z) in the case."""
    z = BOARD_Z0 + IO_CENTER_U - (sx - IO_SHIELD_W / 2)
    x = X_PCB_UNDER - (sy - IO_AP_EDGE - IO_BELOW_PCB)
    return x, z


def io_box(sx0, sy0, sx1, sy1, y0, y1):
    """A box from y0 to y1 between two opposite corners that are given in shield coordinates."""
    (xa, za), (xb, zb) = io_to_panel(sx0, sy0), io_to_panel(sx1, sy1)
    return box(min(xa, xb), max(xa, xb), y0, y1, min(za, zb), max(za, zb))


def zorro_planes():
    """The planes of the two Zorro cards, in Z."""
    return [BOARD_Z0 + u for u in ZORRO_U]


# ---------------------------------------------------------------- buttons
def button_layout():
    """The button pocket in the front, and the buttons in it from the top, each as (x0, x1, z0, z1).
    The pocket is open towards the side of the case."""
    pocket_h = 2 * BTN_EDGE + sum(BTN_LENGTHS) + BTN_GAP * (len(BTN_LENGTHS) - 1)
    pz1 = BADGE_Z + pocket_h if BTN_LOW else Z_REC1
    pz0 = pz1 - pocket_h
    z = pz1 - BTN_EDGE
    holes = []
    xc = W - BTN_XC if BTN_RIGHT else BTN_XC
    for length in BTN_LENGTHS:
        holes.append((xc - BTN_W / 2, xc + BTN_W / 2, z - length, z))
        z -= length + BTN_GAP
    if BTN_RIGHT:
        return (xc - BTN_W / 2 - BTN_EDGE, W + 1.0, pz0, pz1), holes
    return (-1.0, xc + BTN_W / 2 + BTN_EDGE, pz0, pz1), holes


def button(i):
    """Button i, with a foot and a boss for the MX stem. Printed with the front face down."""
    (x0, x1, z0, z1) = button_layout()[1][i]
    b = box(x0, x1, -BTN_OUT, T_FRONT + BTN_FOOT_T, z0, z1).faces("<Y").chamfer(BTN_FACE_CH)
    # the foot reaches a little past the button below and above, and less towards the other button
    below = 1.3 if i == 1 else 0.8
    above = 0.8 if i == 1 else 1.3
    foot_x0 = min(x0 - 1.3, MX_X - 4.0)
    # the foot is flush with the side of the button nearest the wall, so the button can be printed lying on that side
    b = b.union(box(foot_x0, x1, T_FRONT + BTN_FOOT_GAP, T_FRONT + BTN_FOOT_T, z0 - below, z1 + above))
    b = b.union(cyl((MX_X, T_FRONT + BTN_FOOT_T, MX_Z[i]), (0, 1, 0), BTN_BOSS_R, BTN_BOSS_L))
    # cross socket for the stem of the switch
    for (dx, dz) in ((2.1, 0.7), (0.7, 2.1)):
        b = b.cut(box(MX_X - dx, MX_X + dx, Y_MX_TOP - MX_STEM - 0.1, Y_MX_TOP + 1, MX_Z[i] - dz, MX_Z[i] + dz))
    return b


def button_eject(slot=EJECT_SLOT, marks=0):
    """Eject button that sits on the hook of the drive, see the constants. Drawn with a disk in the drive.
    slot is the width of the slot for the sheet metal, and marks the number of notches that tell test buttons apart.
    Local coordinates: h down from the lid, f forwards from the front of the drive, a along the hook from its centre.
    Printed standing on one end, with support under the lip and the bridge, which start 3 mm above the plate."""
    ez, xl, yd = EJECT_Z, FD_X0, T_FRONT + FD_GAP

    def bx(h0, h1, f0, f1, a0, a1):        # a box in the local coordinates
        return box(xl + h0, xl + h1, yd - f1, yd - f0, ez + a0, ez + a1)

    def face(x):         # front face of the panel at x, in Y
        if FLAT_FRONT:
            return 0.0
        return max(0.0, REC * (1 - (x - XC - GROOVE / 2) / CHAMFER_W))

    f_hook = EJECT_HOOK_OUT                                  # front face of the strip
    h_low = EJECT_STRIP_LOW
    h_strip = h_low - EJECT_STRIP_H                          # upper edge of the strip
    h_tongue = h_strip - EJECT_TONGUE_H                      # upper edge of the tongue
    h_top = h_tongue - 0.9                                   # top of the button, level with the sheet above the legs
    half, hl = EJECT_OPEN_W / 2 - 0.25, EJECT_L / 2
    x0, x1 = EJECT_X - EJECT_W / 2, EJECT_X + EJECT_W / 2
    hs0 = x0 - xl                                            # upper side of the stem
    f_step = f_hook + EJECT_TRAVEL + 0.3                     # the stem is wider than the hook from here, clear of it
    # stem with a flat face parallel to the front of the case, rounded all round
    y_face = min(face(x0), face(x1)) - EJECT_OUT
    b = box(x0, x1, y_face, yd - f_step, ez - hl, ez + hl).edges("|Y").fillet(EJECT_R)
    b = b.faces("<Y").edges().fillet(EJECT_FACE_R)
    # neck against the strip
    b = b.union(bx(hs0, h_low - 0.1, f_hook, f_step + 0.1, -hl + EJECT_R, hl - EJECT_R))
    # plate in front of the tongue
    b = b.union(bx(h_top, hs0 + 0.1, f_hook, f_hook + EJECT_PLATE_T, -hl, hl))
    f_back = f_hook - slot - EJECT_LIP_T
    # bridge over the tongue
    rear = bx(h_top, h_tongue, f_back, f_hook, -half, half)
    for s in (-1, 1):                                        # beside the tongue
        a = sorted((s * (EJECT_TONGUE_W / 2 + 0.1), s * half))
        rear = rear.union(bx(h_tongue, h_strip - 0.1, f_hook - slot, f_hook, a[0], a[1]))
    # lip behind the strip
    rear = rear.union(bx(h_top, h_strip + EJECT_LIP_D - 0.2, f_back, f_hook - slot, -half, half))
    b = b.union(rear)
    for k in range(marks):                   # notches in the upper edge of the plate, at the top when printed
        a = half + 0.6 + 0.9 * k
        b = b.cut(bx(h_top - 1, h_top + 0.7, f_hook - 0.1, f_hook + EJECT_PLATE_T + 0.1, a, a + 0.5))
    return b


# ---------------------------------------------------------------- front panel
def rect_wire(y):
    """The outline of the chamfer recess at depth y behind the face of the front. The field narrows inwards."""
    t = y / REC
    side = CHAMFER_W * t
    x0, x1 = LEFT_M + side, W - RIGHT_M - side
    z0, z1 = Z_REC0 + STEEP * t, Z_REC1 - STEEP * t
    pts = [V(x0, y, z0), V(x1, y, z0), V(x1, y, z1), V(x0, y, z1), V(x0, y, z0)]
    return cq.Wire.makePolygon(pts)


def chamfer_recess():
    """The recess of the chamfer field, as a solid that starts in front of the panel."""
    return cq.Solid.makeLoft([rect_wire(-1.0), rect_wire(REC)], True)


def cut_disk_slot(p):
    """The disk slot in the groove. A flat front also gets the pocket in its back that the drive stands in."""
    p = p.cut(box(XC - SLOT_W / 2, XC + SLOT_W / 2, -1, T_FRONT + 1, ZC_SLOT - SLOT_L / 2, ZC_SLOT + SLOT_L / 2))
    if FLAT_FRONT:
        p = p.cut(box(FD_X0 - FD_POCKET_SIDE, FD_X0 + FD_H + FD_POCKET_SWING, SLOT_BACK_Y, T_FRONT + 1,
                      ZC_SLOT - FD_W / 2 - FD_POCKET_SIDE, ZC_SLOT + FD_W / 2 + FD_POCKET_SIDE))
    return p


def finger_slot_profile():
    """The cross-section of the finger slot at the right of the disk slot, seen from above: points as
    (distance from the centre of the slot, y)."""
    face, back = SLOT_FACE_Y, SLOT_BACK_Y
    x0 = SLOT_W / 2
    if FINGER == "notch":
        return [(x0 - 1, back + 1), (GROOVE / 2, back + 1), (GROOVE / 2, -1), (x0 - 1, -1)]
    if FINGER == "ramp":
        return [(x0 - 1, back - FINGER_EDGE), (x0, back - FINGER_EDGE), (GROOVE / 2, face), (GROOVE / 2, -1),
                (x0 - 1, -1)]
    x1 = FINGER_OUT
    face_out = face if FLAT_FRONT else REC - REC * (x1 - GROOVE / 2) / CHAMFER_W   # the surface at the outer edge
    return [(x0 - 1, back - FINGER_EDGE), (x0, back - FINGER_EDGE), (x0 + 0.8, face + FINGER_POCKET_D),
            (GROOVE / 2, face + FINGER_POCKET_D), (x1, face_out + FINGER_POCKET_D), (x1, -1), (x0 - 1, -1)]


def cut_finger_slot(p):
    """Room for a finger on each side of the disk slot, at its middle. See FINGER for the three shapes."""
    if FINGER == "none":
        return p
    c = (cq.Workplane("XY").polyline(finger_slot_profile()).close().extrude(FINGER_L)
         .translate((0, 0, -FINGER_L / 2)).edges("|Y").fillet(FINGER_R))
    for side in (c, c.mirror("YZ")):
        p = p.cut(side.translate((XC, 0, ZC_SLOT)))
    return p


def cut_eject_hole(p):
    """The opening for the eject button. It is on the right chamfer, as the drive has its lid towards the left."""
    c = BTN_CLEAR
    # 0.4 more on the right, where the button brushes the edge when the side panel is swung in on its front edge
    hole = box(EJECT_X - EJECT_W / 2 - c, EJECT_X + EJECT_W / 2 + c + 0.4, -1, T_FRONT + 1,
               EJECT_Z - EJECT_L / 2 - c, EJECT_Z + EJECT_L / 2 + c)
    return p.cut(hole.edges("|Y").fillet(EJECT_R + c))


def cut_led_windows(p):
    """LED windows at the top of the groove: LED 1 nearest the edge, LED 2 nearest the slot."""
    for z, on in zip(Z_LEDS, (CFG["led_1_enable"], CFG["led_2_enable"])):
        if on:
            p = p.cut(box(XC - LED_W / 2, XC + LED_W / 2, -1, T_FRONT + 1, z - LED_L / 2, z + LED_L / 2))
    return p


def cut_button_opening(p, x0, x1, z0, z1):
    """The opening for one button through the floor of the pocket, with guide ribs along the travel of the button."""
    c = BTN_CLEAR
    p = p.cut(box(x0 - c, x1 + c, -1, T_FRONT + 1, z0 - c, z1 + c))
    # guide ribs from the floor of the pocket to the back of the panel: two on each long side, one on each short side
    off = c - BTN_GUIDE_CLEAR - BTN_GUIDE_R          # rib axis, measured from the wall into the opening
    ya, yb = BTN_POCKET_D + 0.4, T_FRONT
    zs = (z0 + (z1 - z0) * 0.25, z0 + (z1 - z0) * 0.75)
    ribs = [(x0 - c + off, ya, z) for z in zs] + [(x1 + c - off, ya, z) for z in zs]
    ribs += [((x0 + x1) / 2, ya, z0 - c + off), ((x0 + x1) / 2, ya, z1 + c - off)]
    keep = box(x0 - c - 0.05, x1 + c + 0.05, ya, yb, z0 - c - 0.05, z1 + c + 0.05)
    for pos in ribs:
        p = p.union(cq.Workplane("XY").add(cyl(pos, (0, 1, 0), BTN_GUIDE_R, yb - ya)).intersect(keep))
    return p


def cut_button_pocket(p):
    """The pocket with the power and reset buttons standing on end, and an opening for each button."""
    if not BTN_LENGTHS:
        return p
    (px0, px1, pz0, pz1), holes = button_layout()
    p = p.cut(box(px0, px1, -1, BTN_POCKET_D, pz0, pz1))
    for hole in holes:
        p = cut_button_opening(p, *hole)
    return p


def cut_deco_grooves(p):
    """Decorative grooves in the chamfers, 0.5 deep perpendicular to the face. Their place is given from the centre
    of the flat groove, and 17.15 is the middle of a chamfer."""
    dy = DECO_D * math.hypot(REC, CHAMFER_W) / CHAMFER_W
    shifted = chamfer_recess().translate(V(0, dy, 0))            # the recess, moved in by the depth of a groove

    def zlim(x):         # the groove follows the steep chamfers at the top and the bottom
        t = min(x - LEFT_M, LEFT_M + 2 * CHAMFER_W + GROOVE - x) / CHAMFER_W
        return Z_REC0 + STEEP * t + DECO_END, Z_REC1 - STEEP * t - DECO_END

    for centre in DECO_GROOVES:
        gx = centre - DECO_W / 2
        (a0, a1), (b0, b1) = zlim(gx), zlim(gx + DECO_W)
        strip = (cq.Workplane("XZ").polyline([(gx, a0), (gx + DECO_W, b0), (gx + DECO_W, b1), (gx, a1)]).close()
                 .extrude(-T_FRONT).translate((0, -1, 0)))
        p = p.cut(cq.Workplane("XY").add(shifted).intersect(strip))
    return p


def cut_badge_recess(p):
    """Recess for the case badge, beside the button pocket."""
    if not CFG["pc_badge_recess_enable"]:
        return p
    size = BADGE + 2 * BADGE_MARGIN
    x0 = W - BADGE_X - size if BADGE_RIGHT else BADGE_X
    if BTN_LOW and BTN_RIGHT and BADGE_RIGHT:
        pocket_x0 = button_layout()[0][0] if BTN_LENGTHS else W
        x0 = pocket_x0 - BADGE_X - size
    return p.cut(box(x0, x0 + size, -1, BADGE_D, BADGE_Z, BADGE_Z + size).edges("|Y").fillet(1.5))


def front_panel():
    """The front, with the chamfer field, the disk slot, the LED windows and the button pocket."""
    p = rounded(0, T_FRONT)
    if not FLAT_FRONT:
        p = p.cut(chamfer_recess())
    if FLOPPY:
        p = cut_disk_slot(p)
        p = cut_finger_slot(p)
        p = cut_eject_hole(p)
    p = cut_led_windows(p)
    p = cut_button_pocket(p)
    p = cut_deco_grooves(p)
    p = cut_badge_recess(p)
    # insert holes at the back for the screws through the ribs of the U-bracket
    for z in PANEL_SCREW_Z:
        for x in FRONT_SCREW_X:
            p = p.cut(insert_hole((x, T_FRONT, z), (0, -1, 0), ext=3.0))
    return p


# ---------------------------------------------------------------- U-bracket
def add_ribs(u):
    """Ribs at top and bottom, front and rear: mounting for the front, rear and side panels."""
    for (y0, y1) in RIB_Y:
        for (z0, z1) in RIB_Z:
            x1 = RIB_FRONT_BOTTOM_X1 if (y0 == Y_TUBE0 and z0 == T) else W - T
            u = u.union(box(RIB_X0, x1, y0, y1, z0, z1))
    return u


def cut_rib_screws(u):
    """The screw holes in the ribs, for the side panel, the front and the rear panel."""
    for iy, (y0, y1) in enumerate(RIB_Y):
        for iz, (z0, z1) in enumerate(RIB_Z):
            z = PANEL_SCREW_Z[iz]
            # side panel screw into the end of the rib
            u = u.cut(insert_hole((RIB_X0, SIDE_SCREW_Y[iy], SIDE_SCREW_Z[iz]), (1, 0, 0)))
            if iy == 0:
                # front: screw from the inside through the rib, with the head sunk so 3 mm is left under it
                for x in FRONT_SCREW_X:
                    u = u.cut(cyl((x, y0 - 1, z), (0, 1, 0), SCREW_HOLE_D / 2, RIB_D + 2))
                    u = u.cut(cyl((x, y0 + UNDER_HEAD, z), (0, 1, 0), HEAD_D / 2, RIB_D - UNDER_HEAD + 1))
            else:
                # rear: a pocket for the boss on the rear panel, and a screw from the inside through the web that is
                # left
                for x in REAR_SCREW_X:
                    w = REAR_BOSS_W / 2 + REAR_BOSS_CLEAR
                    u = u.cut(box(x - w, x + w, y0 + UNDER_HEAD, y1 + 0.1, z0, z1))
                    u = u.cut(cyl((x, y0 - 1, z), (0, 1, 0), SCREW_HOLE_D / 2, UNDER_HEAD + 2))
    return u


def add_switch_plate(u):
    """Plate for the MX switches, with a stiffener along the upper edge."""
    if not MX_Z:
        return u
    x0, z1 = MX_X - MX_BODY / 2 - 3.0, max(MX_Z) + MX_BODY / 2 + 2.5
    plate = box(x0, W - T, Y_MX_PLATE, Y_MX_PLATE + MX_PLATE_T, T, z1)
    plate = plate.union(box(x0, W - T, Y_MX_PLATE - 5.0, Y_MX_PLATE + MX_PLATE_T, z1 - 1.5, z1))
    for z in MX_Z:
        c = MX_CUT / 2
        plate = plate.cut(box(MX_X - c, MX_X + c, Y_MX_PLATE - 1, Y_MX_PLATE + MX_PLATE_T + 1, z - c, z + c))
    return u.union(plate)


def add_standoffs(u):
    """Standoffs for the mainboard, each with an insert."""
    for (hole_u, hole_v) in ITX_HOLES:
        y, z = Y_PCB_REAR - hole_v, BOARD_Z0 + hole_u
        u = u.union(cyl((X_PCB_UNDER, y, z), (1, 0, 0), INS_BOSS_R, STANDOFF + 0.5))
        u = u.cut(insert_hole((X_PCB_UNDER, y, z), (1, 0, 0), ext=3.0))
    return u


def add_psu_rest(u):
    """What a Flex ATX supply rests on: a ledge on the right wall, or two rails on the bottom wall."""
    y0 = Y_TUBE1 - FLEX_L + 6.0
    if PSU == "flexatx_top":
        u = u.union(box(W - T - 6.0, W - T + 0.1, y0, Y_TUBE1 - RIB_D - 1.0, FLEX_Z0 - FLEX_REST, FLEX_Z0))
    if PSU == "flexatx_bottom":
        # one side of each rail slopes, so they print without support
        h = FLEX_Z0 - T
        for x in (FLEX_X0 + 6.0, FLEX_X1 - 4.0 - h - 6.0):
            pts = [(x, T - 0.1), (x + 4.0 + h, T - 0.1), (x + 4.0, FLEX_Z0), (x, FLEX_Z0)]
            u = u.union(cq.Workplane("XZ").polyline(pts).close().extrude(-(FLEX_L - 6.0 - RIB_D - 1.0))
                        .translate((0, y0, 0)))
    return u


def cut_air_intake(u):
    """The air intake, in the wall the foot sits on."""
    if DESKTOP:
        # in the right wall, under the mainboard and between its two rows of standoffs
        z0 = BOARD_Z0 + min(hole_u for hole_u, _ in ITX_HOLES) + INS_BOSS_R + 2.5
        z1 = BOARD_Z0 + max(hole_u for hole_u, _ in ITX_HOLES) - INS_BOSS_R - 2.5
        for (y0, y1) in slots(39.0, Y_TUBE1 - 20, INTAKE_SLOT, INTAKE_PITCH):
            u = u.cut(box(W - T - 1, W + 1, y0, y1, z0, z1))
        return u
    # in the bottom, above the foot
    for (y0, y1) in slots(30.0, Y_TUBE1 - 20, INTAKE_SLOT, INTAKE_PITCH):
        u = u.cut(box(16, W - 15, y0, y1, -1, T + 1))
    return u


def cut_foot_screw_holes(u):
    """Holes for the screws that hold the foot or the pads, driven from the inside."""
    if BOTTOM == "none":
        return u
    for (across, y) in FOOT_SCREWS:
        if DESKTOP:
            u = u.cut(cyl((W + 1, y, across), (-1, 0, 0), SCREW_HOLE_D / 2, T + 2))
        else:
            u = u.cut(cyl((across, y, -1), (0, 0, 1), SCREW_HOLE_D / 2, T + 2))
    return u


def u_bracket():
    """Top, bottom and right wall in one piece, with the ribs the panels are screwed to, the standoffs for the
    mainboard and the plate for the switches."""
    u = body_tube().intersect(box(X_SPLIT, W + 1, 0, D, -1, HB + 1))
    u = add_ribs(u)
    u = cut_rib_screws(u)
    u = add_switch_plate(u)
    u = add_standoffs(u)
    u = add_psu_rest(u)
    u = cut_air_intake(u)
    u = cut_foot_screw_holes(u)
    return u


# ---------------------------------------------------------------- side panel
def add_side_screws(s):
    """A boss, a counterbore and a hole for each of the four screws that hold the side panel."""
    for y in SIDE_SCREW_Y:
        for z in SIDE_SCREW_Z:
            # boss that reaches into the corner where the rib is cut short, so the screw head can sit deep enough for a
            # plug
            hz = RIB_H / 2 - 0.2
            s = s.union(box(T - 0.1, SIDE_BOSS_X1, y - 5.3, y + 5.3, z - hz, z + hz))
            s = s.cut(cyl((-1, y, z), (1, 0, 0), HEAD_D / 2, 1 + SIDE_CB))
            s = s.cut(cyl((-1, y, z), (1, 0, 0), SCREW_HOLE_D / 2, SIDE_BOSS_X1 + 2))
            # two stepped layers above the counterbore, so its ceiling prints as plain bridges without supports
            r, c = HEAD_D / 2, SCREW_HOLE_D / 2
            s = s.cut(box(SIDE_CB - 0.01, SIDE_CB + 0.2, y - r, y + r, z - c, z + c))
            s = s.cut(box(SIDE_CB + 0.19, SIDE_CB + 0.4, y - c, y + c, z - c, z + c))
    return s


def add_ssd_ears(s):
    """Four ears with a screw hole each, in line with the side holes of the drive."""
    x_hole = T + SSD_HOLE_UP
    for dz in SSD_HOLE_Z:
        z = SSD_Z0 + SSD_L - dz
        for y in (SSD_Y0 - SSD_GAP - SSD_EAR_T, SSD_Y1 + SSD_GAP):
            ear = box(T - 0.1, x_hole + 3.5, y, y + SSD_EAR_T, z - SSD_EAR_W / 2, z + SSD_EAR_W / 2)
            s = s.union(ear.cut(cyl((x_hole, y - 1, z), (0, 1, 0), SCREW_HOLE_D / 2, SSD_EAR_T + 2)))
    return s


def floppy_shelf():
    """Shelf the floppy drive rests on and is screwed to, with gussets underneath."""
    drive = ref_floppy().val().BoundingBox()
    z_top = drive.zmin
    y0, y1 = T_FRONT + SHELF_Y0, T_FRONT + SHELF_Y1
    shelf = box(T, drive.xmax, y0, y1, z_top - SHELF_T, z_top)
    for y in (y0, (y0 + y1) / 2 - 1.5, y1 - 3.0):
        pts = [(T, z_top - SHELF_T), (T + GUSSET, z_top - SHELF_T), (T, z_top - SHELF_T - GUSSET)]
        shelf = shelf.union(cq.Workplane("XZ").polyline(pts).close().extrude(-3.0).translate((0, y, 0)))
    x_hole = drive.xmax - FD_HOLE_UP
    for hole_y in FD_HOLES_Y:
        y = T_FRONT + FD_GAP + hole_y
        shelf = shelf.cut(cyl((x_hole, y, z_top - SHELF_T - 1), (0, 0, 1), SCREW_HOLE_D / 2, SHELF_T + 2))
        shelf = shelf.cut(cyl((x_hole, y, z_top - SHELF_T - 1), (0, 0, 1), 3.2, 1.0 + 1.8))   # counterbore for the head
    return shelf


def side_panel():
    """The left wall, with the shelf for the floppy drive and the ears for an SSD."""
    s = body_tube().intersect(box(-1, X_SPLIT, 0, D, -1, HB + 1))
    s = add_side_screws(s)
    if SSD:
        s = add_ssd_ears(s)
    if FLOPPY:
        s = s.union(floppy_shelf())
    return s


def side_plug(i):
    """Plug that hides the head of a side panel screw. Held by a small piece of double-sided tape.
    The hole in the middle is for a needle to lift it out again."""
    y, z = [(y, z) for y in SIDE_SCREW_Y for z in SIDE_SCREW_Z][i]
    d = cq.Workplane("YZ").circle((HEAD_D - 0.2) / 2).circle(0.5).extrude(PLUG_T)
    return d.translate((0, y, z))


# ---------------------------------------------------------------- rear panel
def cut_dsub(p, sx, sy, pitch):
    """D-shaped opening for a D-sub connector, wide side away from the PCB, with a hole for each jack screw."""
    x, z = io_to_panel(sx, sy)
    wide, narrow = pitch / 2 - DSUB_WIDE_IN, pitch / 2 - DSUB_NARROW_IN
    pts = [(x - DSUB_HALF_H, z - wide), (x - DSUB_HALF_H, z + wide),
           (x + DSUB_HALF_H, z + narrow), (x + DSUB_HALF_H, z - narrow)]
    p = p.cut(cq.Workplane("XZ").polyline(pts).close().extrude(50, both=True).edges("|Y").fillet(DSUB_R)
              .translate((0, Y_TUBE1, 0)))
    if IO.jack_screw_holes:
        for dz in (-pitch / 2, pitch / 2):
            p = p.cut(cyl((x, REAR_CUT_Y0, z + dz), (0, 1, 0), SCREW_HOLE_D / 2, T_REAR + 2))
    return p


def cut_io(p):
    """The I/O cut-outs of the mainboard, straight in the panel: openings right through, then the pockets on the
    inside for the connector housings."""
    y0, y1 = REAR_CUT_Y0, REAR_CUT_Y1
    for rect in IO.rects:
        p = p.cut(io_box(*rect, y0, y1))
    for (sx, sy, dia) in IO.circles:
        x, z = io_to_panel(sx, sy)
        p = p.cut(cyl((x, y0, z), (0, 1, 0), dia / 2, T_REAR + 2))
    for (sx, sy, pitch) in IO.dsubs:
        p = cut_dsub(p, sx, sy, pitch)
    for (sx, sy, w, h) in IO.ovals:
        x, z = io_to_panel(sx, sy)
        oval = cq.Workplane("XZ").center(x, z).ellipse(h / 2, w / 2).extrude(50, both=True)
        p = p.cut(oval.translate((0, Y_TUBE1, 0)))
    for outline in IO.polygons:
        pts = [io_to_panel(sx, sy) for sx, sy in outline]
        p = p.cut(cq.Workplane("XZ").polyline(pts).close().extrude(50, both=True).translate((0, Y_TUBE1, 0)))
    for (corner0, corner1) in IO.pockets:
        p = p.cut(io_box(*corner0, *corner1, y0, Y_TUBE1 + T_REAR - IO.pocket_left))
    if IO.loose_shield:
        # pocket on the inside, a little larger than the shield, so the shield can clip to a thin rim
        p = p.cut(io_box(-0.3, -0.3, IO_SHIELD_W + 0.3, IO_SHIELD_H + 0.3, y0, Y_TUBE1 + T_REAR - IO_RIM))
    return p


def zorro_slot_template():
    """The field a custom slot may cut in, in the coordinates of the custom file: x along the slot towards the
    mainboard, y up, z from the outside face (0) to the inside face of the rear panel."""
    return box(0, ZORRO_X1 - ZORRO_X0, 0, SLOT_FIELD_H, 0, T_REAR)


def custom_slot(p, i, zp):
    """Cut custom<n>.step out of the closed slot, and add custom<n>_add.step if it exists."""
    n = i + 1
    length = ZORRO_X1 - ZORRO_X0

    def load(fname, required):
        path = os.path.join(CFG_DIR, fname)
        if not os.path.exists(path):
            if required:
                config_error(f"zorro_slot_{n}=custom needs {path}. Draw the cut-outs on zorro_slot_template.step from "
                             "the output folder")
            return None
        shape = cq.importers.importStep(path).val()
        bb = shape.BoundingBox()
        tol = 0.01
        if bb.xmin < -tol or bb.xmax > length + tol or bb.ymin < -tol or bb.ymax > SLOT_FIELD_H + tol:
            config_error(f"{fname} reaches outside the slot field of {length:g} x {SLOT_FIELD_H:g} mm "
                         f"(x {bb.xmin:.2f}..{bb.xmax:.2f}, y {bb.ymin:.2f}..{bb.ymax:.2f})")
        if bb.zmin < -20.0 or bb.zmax > 40.0:
            config_error(f"{fname} reaches more than 20 mm outside or 37 mm inside the rear panel")
        # file coordinates (x, y, z) -> case coordinates (ZORRO_X0 + x, D - z, card plane - half field + y)
        return shape.rotate(V(0, 0, 0), V(1, 0, 0), 90).translate(V(ZORRO_X0, D, zp - SLOT_FIELD_H / 2))

    p = p.cut(load(f"custom{n}.step", True))
    add = load(f"custom{n}_add.step", False)
    if add is not None:
        p = p.union(add)
    solids = p.solids().vals()
    if len(solids) != 1 or not p.val().isValid():
        config_error(f"zorro_slot_{n}=custom does not leave the rear panel as one solid body, check custom{n}.step")
    return p


def cut_zorro_slots(p):
    """Zorro openings, each with a lip and an insert hole on the inside. A custom slot gets the cut-outs of its file."""
    for i, zp in enumerate(zorro_planes()):
        if ZORRO_SLOTS[i] == "custom":
            p = custom_slot(p, i, zp)
        if ZORRO_SLOTS[i] != "open":
            continue
        h = ZORRO_OPEN_W / 2
        p = p.cut(box(ZORRO_X0, ZORRO_X1, REAR_CUT_Y0, REAR_CUT_Y1, zp - h, zp + h))
        p = p.union(box(LIP_X0, LIP_X1, Y_TUBE1 - LIP_D, Y_TUBE1 + 0.1, zp + LIP_Z[0], zp + LIP_Z[1]))
        p = p.cut(insert_hole((LIP_X0, Y_TUBE1 - LIP_HOLE_IN, zp + LIP_HOLE_DZ), (1, 0, 0), ext=1.0))
    return p


def cut_power_inlet(p):
    """The opening for the face of a Flex ATX supply, or the hole for the DC jack of a PicoPSU."""
    y0, y1 = REAR_CUT_Y0, REAR_CUT_Y1
    if FLEX:
        # Opening for the face of a Flex ATX supply, with four screw holes. ESTIMATE from a drawing of one supply: the
        # holes 32 apart and 4.4 from the short ends, and an opening that clears them. Not tried with a supply.
        xc, zc = (FLEX_X0 + FLEX_X1) / 2, FLEX_Z0 + FLEX_H / 2
        opening = box(xc - FLEX_W / 2 + 8.0, xc + FLEX_W / 2 - 8.0, y0, y1, zc - 17.0, zc + 17.0)
        p = p.cut(opening.edges("|Y").fillet(2.0))
        for dx in (-FLEX_W / 2 + 4.4, FLEX_W / 2 - 4.4):
            for dz in (-16.0, 16.0):
                p = p.cut(cyl((xc + dx, y0, zc + dz), (0, 1, 0), SCREW_HOLE_D / 2, T_REAR + 2))
    elif CFG["back_port_dc_enable"]:
        # DC jack to the left of the mainboard, with a recess on the inside for its nut
        p = p.cut(cyl((DC_X, y0, DC_Z), (0, 1, 0), DC_D / 2, T_REAR + 2))
        p = p.cut(cyl((DC_X, y0, DC_Z), (0, 1, 0), max(DC_REC_D, DC_D + 4.0) / 2, 1 + T_REAR - DC_REC_LEFT))
    return p


def cut_vga(p, x, z, recess_y, through_y):
    """Cut-out for a DE-15 panel connector centred on (x, z). recess_y is the extent in Y of the recess for the housing
    of the connector, on the inside, and through_y that of the opening and the two screw holes."""
    y0, y1 = through_y
    p = p.cut(box(x - VGA_REC_W / 2, x + VGA_REC_W / 2, *recess_y, z - VGA_REC_H / 2, z + VGA_REC_H / 2))
    opening = box(x - VGA_OPEN_W / 2, x + VGA_OPEN_W / 2, y0, y1, z - VGA_OPEN_H / 2, z + VGA_OPEN_H / 2)
    p = p.cut(opening.edges("|Y").fillet(VGA_OPEN_R))
    for dx in (-VGA_SCREW_PITCH / 2, VGA_SCREW_PITCH / 2):
        p = p.cut(cyl((x + dx, y0, z), (0, 1, 0), VGA_SCREW_D / 2, T_REAR + 2))
    return p


def cut_exhaust_vents(p):
    """Exhaust vents at the upper left. They stop below a Flex ATX supply at the top when it reaches that far left."""
    z_end = HB - 16
    if PSU == "flexatx_top" and FLEX_X0 < VENT_X1 + 3.0:
        z_end = min(z_end, FLEX_Z0 - 6.0)
    for (z0, z1) in slots(VENT_Z0, z_end, VENT_SLOT, VENT_PITCH):
        p = p.cut(box(VENT_X0, VENT_X1, REAR_CUT_Y0, REAR_CUT_Y1, z0, z1))
    return p


def add_rear_bosses(p):
    """Bosses with an insert each, for the screws that come from the inside through the ribs of the U-bracket."""
    for z, (z0, z1) in zip(PANEL_SCREW_Z, RIB_Z):
        for x in REAR_SCREW_X:
            y_end = Y_TUBE1 - REAR_BOSS_L
            p = p.union(box(x - REAR_BOSS_W / 2, x + REAR_BOSS_W / 2, y_end, Y_TUBE1 + 0.1, z0 + 0.3, z1 - 0.3))
            p = p.cut(insert_hole((x, y_end, z), (0, 1, 0), ext=1.5))
    return p


def rear_panel():
    """The rear, with the I/O cut-outs of the mainboard, the Zorro openings, the power inlet and the vents."""
    p = rounded(Y_TUBE1, D)
    p = cut_io(p)
    p = cut_zorro_slots(p)
    p = cut_power_inlet(p)
    if VGA:
        p = cut_vga(p, VGA_X, VGA_Z, recess_y=(REAR_CUT_Y0, Y_TUBE1 + T_REAR - VGA_REC_LEFT),
                    through_y=(REAR_CUT_Y0, REAR_CUT_Y1))
    p = cut_exhaust_vents(p)
    p = add_rear_bosses(p)
    return p


def zorro_cover(i):
    """Blanking cover for Zorro opening i, patterned on a standard PCI blanking cover.
    Printed with the plug down and supports under the neck and the tab. Dropped into place and screwed to the lip with
    M3 x 6."""
    zp = zorro_planes()[i]
    w = COVER_W / 2
    yi = Y_TUBE1                                   # inside of the rear panel
    tt = 1.5                                       # thickness of the tab
    c = box(LIP_X1 + 0.3, ZORRO_X1 + 1.5, yi - COVER_T, yi, zp - w, zp + w)                     # plate over the opening
    c = c.union(box(LIP_X0 - tt, LIP_X1 + 0.3, yi - COVER_T, yi, zp - w, zp + LIP_Z[0] - 0.5))  # neck past the lip
    c = c.union(box(LIP_X0 - tt, LIP_X0, yi - COVER_TAB_H, yi, zp - w, zp + w))                 # tab against the lip
    # plug that enters the opening, so the cover rests in the rear panel and not only on the screw
    k = 0.25
    h = ZORRO_OPEN_W / 2 - k
    c = c.union(box(ZORRO_X0 + k, ZORRO_X1 - k, yi - 0.1, yi + T_REAR - 0.4, zp - h, zp + h))
    c = c.cut(cyl((LIP_X0 - tt - 1, yi - LIP_HOLE_IN, zp + LIP_HOLE_DZ), (1, 0, 0), SCREW_HOLE_D / 2, tt + 2))
    return c


# ---------------------------------------------------------------- foot
def foot():
    """The grill foot: a stack of frames on posts, screwed on from the inside of the case."""
    x0, x1, y0, y1 = FOOT_INSET, BASE_A - FOOT_INSET, FOOT_INSET, D
    rim = 6.0                                             # width of the frames
    f = None
    z = -FOOT_H
    while z < -0.1:
        frame = box(x0, x1, y0, y1, z, z + FOOT_FIN_T)
        frame = frame.cut(box(x0 + rim, x1 - rim, y0 + rim, y1 - rim, z - 1, z + FOOT_FIN_T + 1))
        f = frame if f is None else f.union(frame)
        z += FOOT_FIN_T + FOOT_FIN_GAP
    # posts that carry the grills, about 28 mm apart, along the two long sides
    n = 6
    for i in range(n + 1):
        y = y0 + 1.5 + (y1 - y0 - 4.0 - 3.0) * i / n      # the corner posts are inset in depth as well
        f = f.union(box(x0 + 1.5, x0 + rim, y, y + 4.0, -FOOT_H, 0))
        f = f.union(box(x1 - rim, x1 - 1.5, y, y + 4.0, -FOOT_H, 0))
    # and across the front and the rear
    nx = max(3, round((x1 - x0) / 38.0))                  # 3 across a tower, more across the right wall
    for i in range(1, nx):
        x = x0 + (x1 - x0 - 4.0) * i / nx
        for ya in (y0, y1 - rim):
            ya0, ya1 = (ya + 1.5, ya + rim) if ya == y0 else (ya, ya + rim - 1.5)
            f = f.union(box(x, x + 4.0, ya0, ya1, -FOOT_H, 0))
    # a block with an insert for each screw
    for (x, y) in FOOT_SCREWS:
        hb = max(5.0, INS_D / 2 + INS_WALL)
        block = box(x - hb, x + hb, y - hb, y + hb, -FOOT_H, 0)
        f = f.union(block.intersect(box(x0 + 1.5, x1 - 1.5, y0, y1, -FOOT_H, 0)))
        f = f.cut(insert_hole((x, y, 0.0), (0, 0, -1)))
    return on_base(f)


def foot_pad(i):
    """One of four separate feet, screwed on from the inside like the grill foot. Printed with the recess up."""
    x, y = FOOT_SCREWS[i]
    f = cq.Workplane("XY").circle(PAD_D / 2).extrude(PAD_H).translate((x, y, -PAD_H))
    f = f.cut(insert_hole((x, y, 0.0), (0, 0, -1), ext=PAD_EXT))
    return on_base(f.cut(cyl((x, y, -PAD_H - 1.0), (0, 0, 1), (PAD_D - 4.0) / 2, 1.0 + PAD_REC)))


def tpu_pad(i):
    """Soft pad for the recess under a foot, printed in TPU. Stands 1 mm proud of the foot."""
    x, y = FOOT_SCREWS[i]
    return on_base(cq.Workplane("XY").circle((PAD_D - 4.0 - 0.3) / 2).extrude(PAD_TPU_T)
                   .translate((x, y, -PAD_H + PAD_REC - PAD_TPU_T)))


# ---------------------------------------------------------------- reference volumes (not printed)
def ref_board():
    """The PCB of the mainboard, and the room kept free above it."""
    pcb = box(X_PCB, X_PCB + PCB_T, Y_PCB_FRONT, Y_PCB_REAR, BOARD_Z0, BOARD_Z0 + PCB_U)
    comp = box(X_PCB - MB_CLEAR, X_PCB, Y_PCB_FRONT + 2, Y_PCB_REAR, BOARD_Z0 + 2, BOARD_Z0 + PCB_U - 2)
    return pcb, comp


def ref_cm4():
    """The CM4 expansion board, and the block of connectors at its rear end."""
    sx0, sx1, sy0, sy1, length = CM4_BOARD
    board = io_box(sx0, sy0, sx1, sy1, Y_PCB_REAR - length, Y_PCB_REAR)
    return board.union(io_box(73.2, sy1, 126.1, 44.35, Y_PCB_REAR - 21.0, Y_PCB_REAR))


def ref_ram():
    """The RAM module of the DeniseITX."""
    return box(X_PCB - RAM_SEAT - RAM_H, X_PCB, Y_PCB_REAR - RAM_V[1], Y_PCB_REAR - RAM_V[0],
               BOARD_Z0 + RAM_U[0], BOARD_Z0 + RAM_U[1])


def ref_floppy():
    """The floppy drive, on its side with the lid towards the left."""
    return box(FD_X0, FD_X0 + FD_H, T_FRONT + FD_GAP, T_FRONT + FD_GAP + FD_L, ZC_SLOT - FD_W / 2, ZC_SLOT + FD_W / 2)


def ref_picopsu():
    """The PicoPSU in the ATX connector of the mainboard.
    ATX CN1: u 103..153, v 157..167 ESTIMATE from a picture of the board.
    PicoPSU measured: 36 above the board, 23 thick, 45 wide, overhangs the front edge of the board by about 2.5."""
    return box(X_PCB - PICO_H, X_PCB, Y_PCB_FRONT - PICO_OVERHANG, Y_PCB_FRONT - PICO_OVERHANG + PICO_T,
               BOARD_Z0 + 103.0, BOARD_Z0 + 103.0 + PICO_W)


def ref_flexatx():
    """The Flex ATX power supply."""
    return box(FLEX_X0, FLEX_X1, Y_TUBE1 - FLEX_L, Y_TUBE1, FLEX_Z0, FLEX_Z0 + FLEX_H)


def ref_zorro():
    """The Zorro cards: TandemIDE 129 x 74 in slot 1, network card 134 x 53 in slot 2.
    Centred on the Zorro connector (26..157 from the rear edge, ESTIMATE)."""
    cards = []
    yc = Y_PCB_REAR - 91.5
    for zp, (length, h), present in zip(zorro_planes(), ((129.0, 74.0), (134.0, 53.0)), ZORRO_CARDS):
        if present:
            cards.append(box(X_PCB - 1.5 - h, X_PCB - 1.5, yc - length / 2, yc + length / 2, zp - 0.8, zp + 0.8))
    return cards


def ref_mx():
    """The MX switches behind the buttons: housing and pins."""
    out = []
    for z in MX_Z:
        h = MX_BODY / 2
        out.append(box(MX_X - h, MX_X + h, Y_MX_TOP, Y_MX_PLATE + MX_BELOW, z - h, z + h)
                   .union(box(MX_X - 3, MX_X + 3, Y_MX_PLATE + MX_BELOW, Y_MX_END, z - 3, z + 3)))
    return out


def ref_sd_zone():
    """The zone kept free for a future SD card opening."""
    x1 = X_PCB + PCB_T - SD_OFFSET
    return box(W - RIGHT_M + 3.0, x1, T_FRONT, Y_PCB_FRONT + SD_DEPTH, SD_Z0, SD_Z1)


def ref_ssd():
    """The 2.5\" SSD against the left side panel."""
    return box(T, T + SSD_T, SSD_Y0, SSD_Y1, SSD_Z0, SSD_Z0 + SSD_L)


def ref_foot_screws():
    """The heads of the screws that hold the foot, on the inside of the wall the foot sits on."""
    if BOTTOM == "none":
        return []
    if DESKTOP:
        return [cyl((W - T, y, z), (-1, 0, 0), HEAD_D / 2, HEAD_H) for (z, y) in FOOT_SCREWS]
    return [cyl((x, y, T), (0, 0, 1), HEAD_D / 2, HEAD_H) for (x, y) in FOOT_SCREWS]


class Ref(NamedTuple):
    """A reference volume: something that sits in the case and is not printed."""
    name: str               # in the assembly
    label: Optional[str]    # in the message when it collides with another volume. None: not part of the check
    shape: object
    colour: tuple           # in the assembly: red, green, blue and, for a see-through volume, alpha
    group: Optional[str]    # volumes of the same group may overlap: what sits on the mainboard is the group "board"


def reference_volumes():
    """The reference volumes this configuration has, in the order the clearance check takes them."""
    pcb, comp = ref_board()
    refs = [Ref("REF_mainboard", "the mainboard", pcb, (0.4, 0.1, 0.4), "board"),
            Ref("REF_component_zone", "the clearance above the mainboard (mainboard_clearance)", comp,
                (0.6, 0.3, 0.8, 0.3), "board")]
    if FLEX:
        refs.append(Ref("REF_flexatx_psu", "the Flex ATX power supply", ref_flexatx(), (0.5, 0.5, 0.55), None))
    else:
        refs.append(Ref("REF_picopsu", "the PicoPSU", ref_picopsu(), (0.9, 0.8, 0.1), "board"))
    slots_with_card = [i for i, present in enumerate(ZORRO_CARDS) if present]
    for k, (i, card) in enumerate(zip(slots_with_card, ref_zorro())):
        refs.append(Ref(f"REF_zorro{k + 1}", f"the Zorro card in slot {i + 1}", card, (0.1, 0.6, 0.2), "board"))
    if CM4:
        refs.append(Ref("REF_cm4_expansion", "the CM4 expansion board", ref_cm4(), (0.1, 0.2, 0.6), "board"))
    if MAINBOARD == "denise_itx":
        refs.append(Ref("REF_ram_module", "the RAM module", ref_ram(), (0.1, 0.5, 0.3), "board"))
    if FLOPPY:
        refs.append(Ref("REF_floppy", "the floppy drive", ref_floppy(), (0.8, 0.7, 0.5), None))
    if SSD:
        refs.append(Ref("REF_ssd", "the SSD", ref_ssd(), (0.3, 0.3, 0.35), None))
    for i, switch in enumerate(ref_mx()):
        refs.append(Ref(f"REF_mx{i + 1}", f"switch {i + 1} behind the buttons", switch, (0.2, 0.2, 0.2), None))
    refs.append(Ref("REF_sd_zone", None, ref_sd_zone(), (0.2, 0.5, 0.9, 0.3), None))
    return refs


def check_clearances():
    """Test the reference volumes against each other and stop if two of them occupy the same space.
    Parts that sit on the mainboard are not tested against the mainboard or each other."""
    items = [(r.label, r.shape, r.group) for r in reference_volumes() if r.label]
    items += [(f"the head of foot screw {i + 1}", head, "foot") for i, head in enumerate(ref_foot_screws())]
    for a in range(len(items)):
        for b in range(a + 1, len(items)):
            (name_a, shape_a, group_a), (name_b, shape_b, group_b) = items[a], items[b]
            if group_a is not None and group_a == group_b:
                continue
            common = solid(shape_a).intersect(solid(shape_b))
            vol = common.Volume() if common.isValid() else 0.0
            if vol > 1.0:
                bb = common.BoundingBox()
                config_error(f"{name_a} and {name_b} collide: they overlap by "
                             f"{bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")


# ---------------------------------------------------------------- test gauges
def button_test_parts():
    """A small piece of the front with the button pocket, and a small piece of the U-bracket with the switch plate, for
    trying the buttons without printing the case. The two push together the way the front goes on the U-bracket."""
    xa, zb, ye = RIB_FRONT_BOTTOM_X1, max(MX_Z) + MX_BODY / 2 + 6.5, Y_MX_END + 3.0    # just clear of the front rib
    g, w, hc = 0.15, 2.0, 6.0          # clearance, wall and height of the collar that takes the holder
    (_, _, pz0, pz1), _ = button_layout()
    front = front_panel().intersect(box(xa, W + 1, -10, T_FRONT, -1, zb))
    # a margin all round, as thick as the front so it prints flat, with the pocket carried through it
    m = g + w
    front = front.union(box(xa - m, W + m, 0, T_FRONT, -m, zb + m).cut(box(xa, W, -1, T_FRONT + 1, 0, zb)))
    front = front.cut(box(W - 0.01, W + m + 1, -1, BTN_POCKET_D, pz0, pz1))
    collar = box(xa - m, W + m, T_FRONT, T_FRONT + hc, -m, zb + m)
    front = front.union(collar.cut(box(xa - g, W + g, T_FRONT - 1, T_FRONT + hc + 1, -g, zb + g)))
    holder = u_bracket().intersect(box(xa, W + 1, T_FRONT, ye, -1, zb))
    holder = holder.union(box(xa, W, T_FRONT, ye, zb - 2.5, zb))
    return front, holder


def eject_test_buttons():
    """The eject button with three slot widths, side by side, to find the press fit."""
    out = cq.Workplane("XY")
    for k, s in enumerate(EJECT_SLOTS_TEST):
        out = out.add(button_eject(s, k + 1).translate((16.0 * k, 0, 0)))
    return out.combine()


def floppy_test_gauge():
    """Small gauge for trying the holes against the drive before the side panel is printed. Printed flat.
    The side of the drive lies on the plate, the bottom plate against the long edge and the front against the short
    edge."""
    length = FD_HOLES_Y[-1] + 8.0
    p = box(0, 14.0, 0, length, 0, 3.0)
    p = p.union(box(-2.0, 0, -2.0, length, 0, 9.0))   # long stop = bottom plate of the drive
    p = p.union(box(-2.0, 14.0, -2.0, 0, 0, 9.0))     # short stop = front of the drive
    # each hole has its own height above the bottom plate, so one print settles the height: front 5.0, middle 5.5,
    # rear 6.0
    # the number of notches in the outer edge at a hole shows which one it is (1, 2, 3)
    for i, (hy, up) in enumerate(zip(FD_HOLES_Y, FD_HOLE_UPS_TEST)):
        p = p.cut(cyl((up, hy, -1), (0, 0, 1), 1.6, 5.0))
        for k in range(i + 1):
            yn = 3.0 * (k - i / 2.0)
            p = p.cut(box(12.5, 15.0, hy - 1.0 + yn, hy + 1.0 + yn, -1, 4.0))
    return p


def vga_test_gauge():
    """Small plate with three VGA cut-outs, each with a different thickness left in the recess, to find the one
    the panel connector fits. Printed with the outside face down. The notches at the edge count 1, 2, 3 from the bottom.
    Local coordinates: x across, y through the plate with the outside face at 0, z up."""
    w, pitch = VGA_REC_W + 12.0, VGA_REC_H + 5.0
    p = box(0, w, 0, T_REAR, 0, len(VGA_REC_LEFT_TEST) * pitch + 5.0)
    xc = (w - 4.0) / 2
    for i, left in enumerate(VGA_REC_LEFT_TEST):
        zc = 5.0 + VGA_REC_H / 2 + i * pitch
        p = cut_vga(p, xc, zc, recess_y=(left, T_REAR + 1), through_y=(-1, T_REAR + 1))
        for k in range(i + 1):
            zn = zc + 3.0 * (k - i / 2.0)
            p = p.cut(box(w - 2.0, w + 1, -1, T_REAR + 1, zn - 0.8, zn + 0.8))
    return p


def test_parts():
    """The test prints this configuration has, by file name."""
    parts = {}
    if FLOPPY:
        parts["floppy_test_gauge"] = floppy_test_gauge()
        parts["eject_test_buttons"] = eject_test_buttons()
    if len(FRONT_BUTTONS) == 2:
        parts["button_test_front"], parts["button_test_holder"] = button_test_parts()
    if VGA:
        parts["vga_test_gauge"] = vga_test_gauge()
    return parts


# ---------------------------------------------------------------- part list and main program
class Part(NamedTuple):
    build: Callable         # makes the shape
    colour: tuple           # in the assembly: red, green and blue


# colours in the assembly
FRONT_COLOUR = (0.85, 0.83, 0.78)
BODY_COLOUR = (0.75, 0.73, 0.68)
BUTTON_COLOUR = (0.9, 0.88, 0.82)
DARK_COLOUR = (0.45, 0.45, 0.45)
COVER_COLOUR = (0.6, 0.6, 0.6)
TPU_COLOUR = (0.15, 0.15, 0.15)

# Parts that are printed more than once. They are exported as one STEP file and laid out as copies in the 3MF.
MULTI = ("zorro_cover", "foot_pad", "tpu_pad", "side_plug")


def base_name(name):
    """The kind of a part: the name without the number of a copy, so zorro_cover_2 is a zorro_cover."""
    head, _, tail = name.rpartition("_")
    return head if tail.isdigit() and head in MULTI else name


def part_list():
    """The printed parts of this configuration, by name. A part that is printed more than once has a number."""
    parts = {}

    def copies(kind, numbers, build, colour):
        for i in numbers:
            parts[f"{kind}_{i + 1}"] = Part(lambda i=i: build(i), colour)

    copies("zorro_cover", [i for i, state in enumerate(ZORRO_SLOTS) if state == "open"], zorro_cover, COVER_COLOUR)
    for i, (name, _) in enumerate(FRONT_BUTTONS):
        parts[name] = Part(lambda i=i: button(i), BUTTON_COLOUR)
    if FLOPPY:
        parts["button_eject"] = Part(button_eject, BUTTON_COLOUR)
    parts["front_panel"] = Part(front_panel, FRONT_COLOUR)
    parts["u_bracket"] = Part(u_bracket, BODY_COLOUR)
    parts["side_panel_left"] = Part(side_panel, BODY_COLOUR)
    parts["rear_panel"] = Part(rear_panel, DARK_COLOUR)
    copies("side_plug", range(4), side_plug, BODY_COLOUR)
    if BOTTOM == "foot_grill":
        parts["foot"] = Part(foot, DARK_COLOUR)
    elif BOTTOM == "foot_pads":
        copies("foot_pad", range(4), foot_pad, DARK_COLOUR)
        copies("tpu_pad", range(4), tpu_pad, TPU_COLOUR)
    return parts


PARTS = part_list()


def main():
    """Write one STEP file per part, the assembly with the reference volumes, and the test prints."""
    # Output directory: first argument, else out/ in the repository root (the parent of src/)
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "out")
    os.makedirs(out, exist_ok=True)
    check_clearances()

    def export(shape, name):
        cq.exporters.export(shape, os.path.join(out, f"{name}.step"))

    asm = cq.Assembly(name="rook3k")
    written = set()
    for name, part in PARTS.items():
        shape = part.build()
        if base_name(name) not in written:           # identical copies are written once
            export(shape, base_name(name))
            written.add(base_name(name))
        asm.add(shape, name=name, color=cq.Color(*part.colour))
    if HAS_ZORRO:
        export(zorro_slot_template(), "zorro_slot_template")
    for ref in reference_volumes():
        asm.add(ref.shape, name=ref.name, color=cq.Color(*ref.colour))
    asm.save(os.path.join(out, f"rook3k_{VERSION}.step"))
    for name, shape in test_parts().items():
        export(shape, name)
    print("ok", out)


if __name__ == "__main__":
    main()
