import os
import win32com.client
import pythoncom
from airfoil import naca4
from airfoil import hole_sites
from inclined import make_midspan_plane, cut_inclined_hole

MM = 0.001
CHORD = 100.0
SPAN = 40.0
CODE = "2412"

sw = win32com.client.Dispatch("SldWorks.Application")
sw.Visible = True

upper, lower = naca4(CODE, CHORD)
lower[-1] = upper[-1]  # make the trailing edge a single shared point
lower[0] = upper[0]    # same for the leading edge


def flat(points):
    out = []
    for x, y in points:
        out += [x * MM, y * MM, 0.0]
    return out


template = sw.GetUserPreferenceStringValue(8)
model = sw.NewDocument(template, 0, 0, 0)
callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)

model.Extension.SelectByID2("Front Plane", "PLANE", 0, 0, 0, False, 0, callout, 0)
model.SketchManager.InsertSketch(True)

try:
    for curve in (upper, lower):
        data = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, flat(curve))
        result = model.SketchManager.CreateSpline2(data, True)
        if result is None:
            raise RuntimeError("spline returned nothing")
    print("Outline made with splines")
except Exception as e:
    print("Spline failed (", e, "), falling back to straight segments")
    model.SketchManager.InsertSketch(True)      # leave the sketch
    model.ClearSelection2(True)
    model.EditUndo2(1)                          # drop any partial sketch
    model.Extension.SelectByID2("Front Plane", "PLANE", 0, 0, 0, False, 0, callout, 0)
    model.SketchManager.InsertSketch(True)
    for curve in (upper, lower):
        for a, b in zip(curve[:-1], curve[1:]):
            model.SketchManager.CreateLine(a[0] * MM, a[1] * MM, 0, b[0] * MM, b[1] * MM, 0)

model.SketchManager.InsertSketch(True)

model.Extension.SelectByID2("Sketch1", "SKETCH", 0, 0, 0, False, 0, callout, 0)
feature = model.FeatureManager.FeatureExtrusion2(
    True, False, False, 0, 0, SPAN * MM, 0,
    False, False, False, False, 0, 0,
    False, False, False, False,
    True, True, True, 0, 0, False
)
print("Extrusion:", "ok" if feature is not None else "FAILED")
model.ClearSelection2(True)

ANGLE = 30
D = 4.0
N_HOLES = 4   # raise to 4 once one hole works

sites = hole_sites(upper, "upper", [0.15, 0.25, 0.35, 0.45], angle=ANGLE)[:N_HOLES]
plane_name = make_midspan_plane(model, SPAN, sites[0]["inside"])
print("Mid-span plane:", plane_name)

for n, site in enumerate(sites, start=1):
    print("Hole", n, "of", len(sites))
    cut_inclined_hole(model, plane_name, site, D, SPAN)
folder = os.path.join(os.getcwd(), "generated_parts")
os.makedirs(folder, exist_ok=True)
model.SaveAs3(os.path.join(folder, "test_airfoil_hole.SLDPRT"), 0, 2)
print("Done. Inspect the part in SolidWorks.")