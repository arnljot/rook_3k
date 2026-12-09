# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright (C) 2026 Arnljot Arntsen
"""Draws the case from the front and from the rear, with its outer width, depth and height in millimetres.
Usage: python src/dimension_picture.py <picture.png> [title]
Options are read from config.txt in the repository root, or from the file given with --config <file>.
Needs the same packages as render.py."""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw
import render
from render import rook

W, D, H = render.SIZE                              # as the case stands
# height of what the case stands on
BASE_H = {"foot_grill": rook.FOOT_H, "foot_pads": rook.PAD_H, "none": 0.0}[rook.BOTTOM]
OFF, EXT = 20.0, 26.0                              # the dimension lines stand this far from the case
INK = (35, 35, 35)


def dimension_lines():
    """(start, end, start on the case, end on the case, text) for width, depth and height."""
    zb = -BASE_H
    return [((0, -OFF, zb), (W, -OFF, zb), (0, 0, zb), (W, 0, zb), f"{W:g}"),
            ((-OFF, 0, zb), (-OFF, D, zb), (0, 0, zb), (0, D, zb), f"{D:g}"),
            ((W + OFF, 0, 0), (W + OFF, 0, H), (W, 0, 0), (W, 0, H), f"{H:g}")]


def picture(path, title):
    lines = dimension_lines()
    pts = []

    def ext(c, e):       # the end of an extension line, which runs from the case and a little past the dimension line
        return tuple(np.array(c) + (np.array(e) - np.array(c)) * EXT / OFF)

    for a, b, ca, cb, _ in lines:
        pts += [a, b, ca, ext(ca, a), cb, ext(cb, b)]
    extra = [(render.stand(rook.solid(rook.ref_flexatx())), (0.33, 0.33, 0.35))] if rook.FLEX else []
    front, where = render.shaded_view((-0.62, -1.0, 0.42), extra=extra, points=pts)
    rear = render.shaded_view((0.75, 1.0, 0.42), extra=extra)
    s = Image.new("RGB", (front.width + rear.width, front.height))
    s.paste(front, (0, 0))
    s.paste(rear, (front.width, 0))
    s = s.resize((s.width // 2, s.height // 2), Image.LANCZOS)
    dr = ImageDraw.Draw(s)
    f = render.font(34)
    for i, (_, _, _, _, text) in enumerate(lines):
        a, b, ca, ea, cb, eb = [(x / 2, y / 2) for x, y in where[6 * i:6 * i + 6]]
        dr.line([ca, ea], fill=INK, width=2)
        dr.line([cb, eb], fill=INK, width=2)
        dr.line([a, b], fill=INK, width=3)
        for q in (a, b):
            dr.ellipse([q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5], fill=INK)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        box = dr.textbbox((0, 0), text + " mm", font=f)
        tw, th = box[2] - box[0], box[3] - box[1]
        dr.rectangle([mx - tw / 2 - 8, my - th / 2 - 8, mx + tw / 2 + 8, my + th / 2 + 12], fill=(246, 246, 244))
        dr.text((mx - tw / 2, my - th / 2 - 4), text + " mm", fill=INK, font=f)
    if title:
        dr.text((40, 30), title, fill=INK, font=render.font(40))
    note = f"Height without the foot. The foot adds {BASE_H:g} mm." if BASE_H else "The case has no foot."
    dr.text((40, s.height - 70), note, fill=(90, 90, 90), font=render.font(28))
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    s.save(path)


if __name__ == "__main__":
    picture(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "")
