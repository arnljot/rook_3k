# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright (C) 2026 Arnljot Arntsen
"""Renders the pictures used in the README from the model: two sheets of line drawings and one shaded picture.
Usage: python src/render.py [output_dir]
  output_dir   default: out/ in the repository root
Options are read from config.txt in the repository root, or from the file given with --config <file>.
Needs cairosvg and Pillow besides CadQuery. The shaded picture is drawn with VTK, which comes with CadQuery."""
import os
import sys
import tempfile
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import cadquery as cq
import cairosvg
import vtk
from vtkmodules.util import numpy_support as ns
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
import rook3k as rook

OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.join(rook.ROOT, "out")
TMP = tempfile.mkdtemp()


def stand(s):
    """The model is built as a tower. A desktop case is drawn the way it stands: laid on its right side."""
    return s.rotate((0, 0, 0), (0, 1, 0), 90).translate((0, 0, rook.W)) if rook.DESKTOP else s


# width, depth and height as the case stands
SIZE = (rook.HB, rook.D, rook.W) if rook.DESKTOP else (rook.W, rook.D, rook.HB)
# every printed part as it stands, by name
SHAPES = {name: stand(rook.solid(part.build())) for name, part in rook.PARTS.items()}
rook.check_clearances()


def pick(*bases):
    """The parts whose kind is one of the given names, in model order."""
    return [s for n, s in SHAPES.items() if rook.base_name(n) in bases]


# ---------------------------------------------------------------- line drawings
def line_view(shapes, eye, w=900, h=1000):
    """Hidden-line drawing of the shapes seen from the direction eye, as a picture."""
    n = np.array(eye, float)
    n /= np.linalg.norm(n)
    rt = np.cross([0, 0, 1], n)
    rt /= np.linalg.norm(rt)
    up = np.cross(n, rt)
    m = cq.Matrix([list(rt) + [0], list(up) + [0], list(n) + [0]])
    c = cq.Compound.makeCompound(shapes).transformGeometry(m)
    svg, png = os.path.join(TMP, "v.svg"), os.path.join(TMP, "v.png")
    cq.exporters.export(c, svg, opt={"width": w, "height": h, "marginLeft": 30, "marginTop": 30,
                                      "projectionDir": (0, 0, 1), "showAxes": False, "showHidden": False,
                                      "strokeWidth": 0.35})
    cairosvg.svg2png(url=svg, write_to=png, background_color="white", scale=1.3)
    return Image.open(png).convert("RGB")


def font(size):
    for name in ("DejaVuSans.ttf", "arial.ttf", "Arial.ttf", "Helvetica.ttc"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def sheet(views, path):
    """Several labelled views side by side, cropped below the lowest line."""
    f = font(30)
    h = max(im.height for im, _ in views) + 60
    s = Image.new("RGB", (sum(im.width for im, _ in views), h), "white")
    dr = ImageDraw.Draw(s)
    x = 0
    for im, label in views:
        s.paste(im, (x, 60))
        dr.text((x + 30, 14), label, fill=(40, 40, 40), font=f)
        x += im.width
    bb = ImageChops.difference(s, Image.new("RGB", s.size, "white")).getbbox()
    s.crop((0, 0, s.width, min(s.height, bb[3] + 40))).save(path)


# The reference volumes that are drawn inside the open case: the hardware, without the zones that are only kept free
DRAWN_REFS = ("REF_mainboard", "REF_picopsu", "REF_flexatx_psu", "REF_zorro", "REF_floppy", "REF_ssd", "REF_mx")


def reference_volumes():
    """The reference volumes of DRAWN_REFS as they stand. A numbered one, as REF_mx2, goes by its name without the
    number."""
    return [stand(rook.solid(ref.shape)) for ref in rook.reference_volumes()
            if ref.name.rstrip("0123456789") in DRAWN_REFS]


def line_drawings():
    everything = list(SHAPES.values())
    feet = pick("foot", "foot_pad", "tpu_pad")
    buttons = pick("button_power", "button_reset", "button_eject")
    open_case = pick("front_panel", "u_bracket", "rear_panel") + feet + buttons + reference_volumes()
    sheet([(line_view(pick("front_panel") + feet + buttons, (0, -1, 0), 500, 1000), "Front"),
           (line_view(everything, (-0.7, -1, 0.45)), "Front left"),
           (line_view(open_case, (-1, -0.55, 0.3), 1000, 1000), "Inside, side panel removed"),
           (line_view(everything, (-0.6, 1, 0.35)), "Rear")], os.path.join(OUT_DIR, "rook3k_overview.png"))
    rear, covers = pick("rear_panel"), pick("zorro_cover")
    views = [(line_view(rear, (0, 1, 0), 600, 1000), "Rear panel, outside")]
    if covers:
        views.append((line_view(rear + covers, (0.55, -1, 0.3), 800, 1000), "Inside, with Zorro covers"))
    views.append((line_view(rear, (0.55, -1, 0.3), 800, 1000), "Inside" + (", covers removed" if covers else "")))
    sheet(views, os.path.join(OUT_DIR, "rook3k_rear_panel.png"))


# ---------------------------------------------------------------- shaded picture
BEIGE, DARK, LIGHT = (0.86, 0.83, 0.76), (0.74, 0.71, 0.64), (0.93, 0.91, 0.86)
COLOUR = {"rear_panel": DARK, "foot": DARK, "foot_pad": DARK, "tpu_pad": (0.2, 0.2, 0.2), "zorro_cover": DARK,
          "button_power": LIGHT, "button_reset": LIGHT, "button_eject": LIGHT}


def polydata(shape):
    """A shape as triangles: with smoothed normals for shading, and as it is for finding the sharp edges."""
    vs, ts = shape.tessellate(0.03, 0.08)
    pts = vtk.vtkPoints()
    pts.SetData(ns.numpy_to_vtk(np.array([[p.x, p.y, p.z] for p in vs], float), deep=True))
    cells = vtk.vtkCellArray()
    arr = np.hstack([np.full((len(ts), 1), 3), np.array(ts)]).astype(np.int64).ravel()
    cells.SetCells(len(ts), ns.numpy_to_vtkIdTypeArray(arr, deep=True))
    pd = vtk.vtkPolyData()
    pd.SetPoints(pts)
    pd.SetPolys(cells)
    clean = vtk.vtkCleanPolyData()
    clean.SetInputData(pd)
    clean.Update()
    nrm = vtk.vtkPolyDataNormals()
    nrm.SetInputConnection(clean.GetOutputPort())
    nrm.SetFeatureAngle(18)
    nrm.SplittingOn()
    nrm.ConsistencyOn()
    nrm.AutoOrientNormalsOn()
    nrm.Update()
    return nrm.GetOutput(), clean.GetOutput()


def shaded_view(eye, size=(2800, 3400), dist=820, extra=(), points=None):
    """The whole case seen from the direction eye, rendered at twice the final size.
    extra is a list of (shape, colour) drawn with the parts. With points, a list of positions in the model, the
    result is the picture and where those positions fall in it."""
    ren = vtk.vtkRenderer()
    ren.SetBackground(0.93, 0.93, 0.92)
    ren.SetBackground2(0.99, 0.99, 0.98)
    ren.GradientBackgroundOn()
    drawn = [(shape, COLOUR.get(rook.base_name(name), BEIGE)) for name, shape in SHAPES.items()] + list(extra)
    for shape, colour in drawn:
        smooth, raw = polydata(shape)
        # the surface
        mp = vtk.vtkPolyDataMapper()
        mp.SetInputData(smooth)
        a = vtk.vtkActor()
        a.SetMapper(mp)
        p = a.GetProperty()
        p.SetColor(*colour)
        p.SetAmbient(0.34)
        p.SetDiffuse(0.70)
        p.SetSpecular(0.10)
        p.SetSpecularPower(18)
        ren.AddActor(a)
        # its sharp edges, as thin dark lines
        fe = vtk.vtkFeatureEdges()
        fe.SetInputData(raw)
        fe.BoundaryEdgesOff()
        fe.NonManifoldEdgesOff()
        fe.ManifoldEdgesOff()
        fe.FeatureEdgesOn()
        fe.SetFeatureAngle(40)
        fe.ColoringOff()
        em = vtk.vtkPolyDataMapper()
        em.SetInputConnection(fe.GetOutputPort())
        em.SetResolveCoincidentTopologyToPolygonOffset()
        ea = vtk.vtkActor()
        ea.SetMapper(em)
        ea.GetProperty().SetColor(0.28, 0.27, 0.25)
        ea.GetProperty().SetLineWidth(2.4)
        ea.GetProperty().SetOpacity(0.55)
        ren.AddActor(ea)
    # the camera looks at a point a little below the middle of the case
    c = np.array([SIZE[0] / 2, SIZE[1] / 2, SIZE[2] / 2 - 7.0])
    e = np.array(eye, float)
    e /= np.linalg.norm(e)
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(*c)
    cam.SetPosition(*(c + e * dist))
    cam.SetViewUp(0, 0, 1)
    cam.SetViewAngle(28)
    ren.ResetCameraClippingRange()
    # three lights that follow the camera: a key light, a fill light and one from above
    ren.RemoveAllLights()
    up = np.array([0, 0, 1.0])
    right = np.cross(-e, up)
    right /= np.linalg.norm(right)
    lights = ((e * 0.8 + right * 0.45 + up * 0.5, 0.80), (e * 0.5 - right * 0.9 + up * 0.2, 0.50),
              (e * 0.2 + up * 1.0, 0.35))
    for direction, intensity in lights:
        lt = vtk.vtkLight()
        lt.SetLightTypeToSceneLight()
        lt.SetPosition(*(c + direction * 800))
        lt.SetFocalPoint(*c)
        lt.SetIntensity(intensity)
        lt.SetPositional(False)
        ren.AddLight(lt)
    rw = vtk.vtkRenderWindow()
    rw.SetOffScreenRendering(1)
    rw.SetSize(*size)
    rw.SetMultiSamples(0)
    rw.AddRenderer(ren)

    def grab(zbuffer=False):
        rw.Render()
        w = vtk.vtkWindowToImageFilter()
        w.SetInput(rw)
        if zbuffer:
            w.SetInputBufferTypeToZBuffer()
        else:
            w.SetInputBufferTypeToRGB()
        w.ReadFrontBufferOff()
        w.Update()
        img = w.GetOutput()
        dx, dy, _ = img.GetDimensions()
        return ns.vtk_to_numpy(img.GetPointData().GetScalars()).reshape(dy, dx, -1)[::-1].astype(np.float32)

    plain = grab()
    depth = grab(True)[..., 0]
    # ambient occlusion darkens recesses and slots. It works from the depth picture and leaves dark smudges along the
    # outline of the case, so it is rendered separately and only applied a little way inside the outline.
    basic = vtk.vtkRenderStepsPass()
    ao = vtk.vtkSSAOPass()
    ao.SetRadius(22)
    ao.SetBias(0.6)
    ao.SetKernelSize(256)
    ao.BlurOn()
    ao.SetDelegatePass(basic)
    ren.SetPass(ao)
    occluded = grab()
    inside = Image.fromarray(((depth < 0.9999) * 255).astype(np.uint8))
    inside = inside.filter(ImageFilter.MinFilter(61)).filter(ImageFilter.GaussianBlur(14))
    k = (np.asarray(inside, np.float32) / 255.0)[..., None]
    ratio = np.clip(occluded / np.maximum(plain, 1.0), 0.0, 1.0)
    picture = Image.fromarray(np.clip(plain * (1.0 - k + k * ratio), 0, 255).astype(np.uint8))
    if points is None:
        return picture
    co = vtk.vtkCoordinate()
    co.SetCoordinateSystemToWorld()
    where = []
    for pt in points:
        co.SetValue(*pt)
        x, y = co.GetComputedDoubleDisplayValue(ren)
        where.append((x, size[1] - y))
    return picture, where


def shaded_picture():
    a, b = shaded_view((-0.62, -1.0, 0.42)), shaded_view((0.75, 1.0, 0.42))
    s = Image.new("RGB", (a.width + b.width, a.height))
    s.paste(a, (0, 0))
    s.paste(b, (a.width, 0))
    s.resize((s.width // 2, s.height // 2), Image.LANCZOS).save(os.path.join(OUT_DIR, "rook3k_shaded.png"))


if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    line_drawings()
    shaded_picture()
    print("wrote", OUT_DIR)
