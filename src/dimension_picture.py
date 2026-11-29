# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright (C) 2026 Arnljot Arntsen
"""Draws the case from the front and from the rear, with its outer width, depth and height in millimetres.
Usage: python src/dimension_picture.py <picture.png> [title]
Options are read from config.txt in the repository root, or from the file given with --config <file>.
Needs the same packages as render.py."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
import render as r
d = r.d

W, D, H = r.SIZE                                   # as the case stands
base = d.FOOT_H if d.BOTTOM == "foot_grill" else (d.PAD_H if d.BOTTOM == "foot_pads" else 0.0)
OFF, EXT = 20.0, 26.0                              # the dimension lines stand this far from the case
INK = (35, 35, 35)


def dimension_lines():
    """(start, end, start on the case, end on the case, text) for width, depth and height."""
    zb = -base
    return [((0, -OFF, zb), (W, -OFF, zb), (0, 0, zb), (W, 0, zb), f"{W:g}"),
            ((-OFF, 0, zb), (-OFF, D, zb), (0, 0, zb), (0, D, zb), f"{D:g}"),
            ((W + OFF, 0, 0), (W + OFF, 0, H), (W, 0, 0), (W, 0, H), f"{H:g}")]


def picture(path, title):
    lines = dimension_lines()
    pts = []
    for a, b, ca, cb, _ in lines:
        ext = lambda c, e: tuple(np.array(c) + (np.array(e) - np.array(c)) * EXT / OFF)
        pts += [a, b, ca, ext(ca, a), cb, ext(cb, b)]
    extra = [(r.stand(d.ref_flexatx().val()), (0.33, 0.33, 0.35))] if d.FLEX else []
    front, where = r.shaded_view((-0.62, -1.0, 0.42), extra=extra, points=pts)
    rear = r.shaded_view((0.75, 1.0, 0.42), extra=extra)
    s = Image.new("RGB", (front.width + rear.width, front.height)); s.paste(front, (0, 0)); s.paste(rear, (front.width, 0))
    s = s.resize((s.width // 2, s.height // 2), Image.LANCZOS)
    dr = ImageDraw.Draw(s); f = r.font(34)
    for i, (_, _, _, _, text) in enumerate(lines):
        a, b, ca, ea, cb, eb = [(x / 2, y / 2) for x, y in where[6 * i:6 * i + 6]]
        dr.line([ca, ea], fill=INK, width=2); dr.line([cb, eb], fill=INK, width=2); dr.line([a, b], fill=INK, width=3)
        for q in (a, b):
            dr.ellipse([q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5], fill=INK)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        box = dr.textbbox((0, 0), text + " mm", font=f); tw, th = box[2] - box[0], box[3] - box[1]
        dr.rectangle([mx - tw / 2 - 8, my - th / 2 - 8, mx + tw / 2 + 8, my + th / 2 + 12], fill=(246, 246, 244))
        dr.text((mx - tw / 2, my - th / 2 - 4), text + " mm", fill=INK, font=f)
    if title:
        dr.text((40, 30), title, fill=INK, font=r.font(40))
    note = f"Height without the foot. The foot adds {base:g} mm." if base else "The case has no foot."
    dr.text((40, s.height - 70), note, fill=(90, 90, 90), font=r.font(28))
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    s.save(path)


if __name__ == "__main__":
    picture(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "")
