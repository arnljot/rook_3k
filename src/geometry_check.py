# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright (C) 2026 Arnljot Arntsen
"""Safety net for tidying up rook3k.py: tells whether a change to the script changed the model.

It builds the model for a handful of configurations and records a fingerprint of every part: volume, bounding box,
centre of mass and the number of faces, edges and vertices. The constants of the model and the messages for a few
configurations that must be refused are recorded as well.

Usage: python src/geometry_check.py save [file]      before the change
       python src/geometry_check.py compare [file]   after the change
  file   default: geometry_baseline.json in the temporary folder of the system

A change that is meant to alter the model will of course show up here. The check is for changes that are not.
"""
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

SRC = os.path.dirname(os.path.abspath(__file__))
TOLERANCE = 1e-6

# Configurations that are built. Each is the default case with these keys changed.
BUILDS = {
    "default": {},
    "flat_front": {"chamfer_recess_enable": "false", "floppy_finger_slot": "ramp", "led_2_enable": "true"},
    "desktop_pads_ssd": {"case_orientation": "desktop", "bottom": "foot_pads", "ssd_mount_enable": "true",
                         "floppy_finger_slot": "notch", "back_port_vga_enable": "true"},
    "alicia_cm4": {"mainboard": "alicia_itx", "alicia_backplane": "daredevil",
                   "alicia_backplane_cm4_expansion_enable": "true", "deco_groove_right_enable": "true"},
    "pc_itx_bare": {"mainboard": "pc_itx", "floppy_legacy_enable": "false", "button_power": "front_wide",
                    "button_reset": "none", "bottom": "none", "rook_corner_radius": "0",
                    "pc_badge_recess_enable": "false"},
    "flexatx_top": {"psu": "flexatx_top", "rook_height": "250", "button_front_order": "power_top",
                    "floppy_finger_slot": "none", "zorro_slot_1": "closed"},
    "flexatx_bottom": {"psu": "flexatx_bottom", "rook_height": "250", "button_power": "none", "button_reset": "none",
                       "zorro_slot_2": "custom", "rook_width": "130"},
}

# Configurations that must be refused. The message is recorded.
REFUSED = {
    "too_narrow": {"rook_width": "100"},
    "too_low": {"rook_height": "150"},
    "too_shallow": {"rook_depth": "200"},
    "wide_power_with_reset": {"button_power": "front_wide"},
    "power_at_the_back": {"button_power": "back", "button_reset": "none"},
    "cm4_without_alicia": {"alicia_backplane_cm4_expansion_enable": "true"},
    "zorro_without_denise": {"mainboard": "pc_itx", "zorro_slot_1": "open"},
    "alicia_pitch": {"mainboard": "alicia_itx", "alicia_backplane": "custom", "alicia_db9_pitch": "30"},
    "renamed_key": {"led_power_enable": "true"},
    "unknown_key": {"no_such_key": "1"},
    "not_a_number": {"rook_width": "wide"},
    "corner_radius": {"rook_corner_radius": "9"},
    "foot_too_low": {"rook_foot_grills": "1"},
    "pad_too_low": {"bottom": "foot_pads", "bottom_pad_height": "5"},
    "led_window": {"led_window_length": "9"},
    "groove_offset": {"deco_groove_left_offset": "5"},
    "finger_slot_length": {"floppy_finger_slot_length": "60"},
    "insert_too_deep": {"heatinsert_depth": "9"},
    "clearance": {"mainboard_clearance": "5"},
    "flexatx_too_low": {"psu": "flexatx_top"},
    "custom_slot_missing": {"zorro_slot_1": "custom"},
}


def fingerprint(shape):
    s = shape.val() if hasattr(shape, "val") else shape
    bb, c = s.BoundingBox(), s.Center()
    return {"volume": s.Volume(), "box": [bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax],
            "centre": [c.x, c.y, c.z], "count": [len(s.Faces()), len(s.Edges()), len(s.Vertices())]}


def plain(value):
    """A constant as something JSON can hold, or None if it is not a plain value."""
    if isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, (list, tuple)):
        items = [plain(v) for v in value]
        return None if any(i is None for i in items) else items
    return None


def worker(config_dir):
    """Runs in its own process, with --config already on the command line: build everything and print the result."""
    import cadquery as cq
    if os.path.basename(config_dir).startswith("flexatx_bottom"):
        # a cut-out for the custom Zorro slot, in the coordinates of the slot template
        cut = cq.Workplane("XY").box(20.0, 8.0, 5.0, centered=False).translate((10.0, 3.0, -1.0))
        cq.exporters.export(cut, os.path.join(config_dir, "custom2.step"))
    import rook3k as m
    m.check_clearances()
    shapes = {name: fn() for name, (fn, _) in m.PARTS.items()}
    shapes["zorro_slot_template"] = m.zorro_slot_template()
    pcb, comp = m.ref_board()
    shapes.update({"REF_mainboard": pcb, "REF_component_zone": comp, "REF_sd_zone": m.ref_sd_zone(),
                   "REF_psu": m.ref_flexatx() if m.FLEX else m.ref_picopsu()})
    for prefix, group in (("REF_mx", m.ref_mx()), ("REF_zorro", m.ref_zorro()), ("REF_foot_screw", m.ref_foot_screws())):
        shapes.update({f"{prefix}{i + 1}": s for i, s in enumerate(group)})
    if m.FLOPPY:
        shapes.update({"REF_floppy": m.ref_floppy(), "floppy_test_gauge": m.floppy_test_gauge(),
                       "eject_test_buttons": m.eject_test_buttons()})
    if m.SSD:
        shapes["REF_ssd"] = m.ref_ssd()
    if m.CM4:
        shapes["REF_cm4_expansion"] = m.ref_cm4()
    if m.MAINBOARD == "denise_itx":
        shapes["REF_ram_module"] = m.ref_ram()
    if len(m.FRONT_BUTTONS) == 2:
        shapes["button_test_front"], shapes["button_test_holder"] = m.button_test_parts()
    if m.CFG["back_port_vga_enable"]:
        shapes["vga_test_gauge"] = m.vga_test_gauge()
    constants = {k: plain(v) for k, v in vars(m).items() if k.isupper() and not k.startswith("_")}
    constants = {k: v for k, v in constants.items() if v is not None and k not in ("ROOT", "CFG_DIR")}
    print("RESULT " + json.dumps({"shapes": {k: fingerprint(s) for k, s in shapes.items()}, "constants": constants}))


def run(name, changes, folder):
    config_dir = os.path.join(folder, name)
    os.makedirs(config_dir, exist_ok=True)
    config = os.path.join(config_dir, "config.txt")
    with open(config, "w", encoding="utf-8") as f:
        f.writelines(f"{k}={v}\n" for k, v in changes.items())
    done = subprocess.run([sys.executable, os.path.abspath(__file__), "worker", config_dir, "--config", config],
                          capture_output=True, text=True, cwd=SRC)
    # the folder is new for every run, so it is left out of the messages
    messages = [line.replace(config_dir + os.sep, "").replace(config_dir, "")
                for line in done.stderr.splitlines() if line.startswith(("config error", "warning"))]
    result = next((json.loads(line[7:]) for line in done.stdout.splitlines() if line.startswith("RESULT ")), None)
    if result is None and name in BUILDS:
        sys.exit(f"{name}: the model was not built\n{done.stderr}")
    return {"messages": messages, "result": result}


def collect():
    jobs = {**BUILDS, **REFUSED}
    with tempfile.TemporaryDirectory() as folder, ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 2)) as pool:
        return dict(zip(jobs, pool.map(lambda item: run(item[0], item[1], folder), jobs.items())))


def differences(old, new, where=""):
    """The places where two results differ, as lines of text."""
    if isinstance(old, dict) and isinstance(new, dict):
        out = []
        for key in sorted(set(old) | set(new)):
            if key not in new:
                out.append(f"{where}{key}: gone")
            elif key not in old:
                out.append(f"{where}{key}: new")
            else:
                out += differences(old[key], new[key], f"{where}{key}: ")
        return out
    if isinstance(old, list) and isinstance(new, list) and len(old) == len(new):
        return [line for i, (a, b) in enumerate(zip(old, new)) for line in differences(a, b, f"{where}[{i}] ")]
    numbers = all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (old, new))
    same = abs(old - new) <= TOLERANCE * max(1.0, abs(old)) if numbers else old == new
    return [] if same else [f"{where}{old!r} -> {new!r}"]


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "worker":
        worker(sys.argv[2])
        sys.exit()
    if len(sys.argv) < 2 or sys.argv[1] not in ("save", "compare"):
        sys.exit(__doc__)
    path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(tempfile.gettempdir(), "geometry_baseline.json")
    if sys.argv[1] == "save":
        with open(path, "w", encoding="utf-8") as f:
            json.dump(collect(), f, indent=1)
        print("saved", path)
    else:
        with open(path, encoding="utf-8") as f:
            found = differences(json.load(f), collect())
        # a constant that has come or gone is a change to the script, not to the model: it is named once, as a note
        renamed = [d for d in found if "constants: " in d and d.endswith((": gone", ": new"))]
        changed = [d for d in found if d not in renamed]
        notes = sorted({"constant " + d.split("constants: ")[1] for d in renamed})
        print("\n".join(notes + changed))
        if changed:
            sys.exit(f"{len(changed)} differences from {path}")
        print("the model is unchanged")
