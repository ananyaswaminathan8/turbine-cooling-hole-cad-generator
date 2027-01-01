import os
import win32com.client
import pythoncom
from airfoil import naca4, hole_sites
from airfoil_metrics import analyze, make_name
from inclined import make_midspan_plane, cut_inclined_hole
from parameters import airfoil_configs

MM = 0.001
ONLY = None   # e.g. [1] to build only config 1; None builds all

sw = win32com.client.Dispatch("SldWorks.Application")
sw.Visible = True


def flat(points):
    out = []
    for x, y in points:
        out += [x * MM, y * MM, 0.0]
    return out


def build_airfoil(cfg, filename):
    metrics, problems = analyze(cfg)
    if problems:
        raise ValueError("; ".join(problems))

    span = cfg["span"]
    upper, lower = naca4(cfg["code"], cfg["chord"])
    lower[-1] = upper[-1]   # shared trailing edge point
    lower[0] = upper[0]     # shared leading edge point
    sites = hole_sites(upper, "upper", cfg["s_list"], cfg["hole_angle"],
                       cfg.get("wall_depth", 6.0))

    template = sw.GetUserPreferenceStringValue(8)
    model = sw.NewDocument(template, 0, 0, 0)
    callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)

    # --- Blade outline and extrusion ---
    model.Extension.SelectByID2("Front Plane", "PLANE", 0, 0, 0, False, 0, callout, 0)
    model.SketchManager.InsertSketch(True)
    try:
        for curve in (upper, lower):
            data = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, flat(curve))
            if model.SketchManager.CreateSpline2(data, True) is None:
                raise RuntimeError("spline returned nothing")
    except Exception as e:
        print("Spline failed (", e, "), falling back to straight segments")
        model.SketchManager.InsertSketch(True)
        model.ClearSelection2(True)
        model.EditUndo2(1)
        model.Extension.SelectByID2("Front Plane", "PLANE", 0, 0, 0, False, 0, callout, 0)
        model.SketchManager.InsertSketch(True)
        for curve in (upper, lower):
            for a, b in zip(curve[:-1], curve[1:]):
                model.SketchManager.CreateLine(a[0] * MM, a[1] * MM, 0, b[0] * MM, b[1] * MM, 0)
    model.SketchManager.InsertSketch(True)

    model.Extension.SelectByID2("Sketch1", "SKETCH", 0, 0, 0, False, 0, callout, 0)
    feature = model.FeatureManager.FeatureExtrusion2(
        True, False, False, 0, 0, span * MM, 0,
        False, False, False, False, 0, 0,
        False, False, False, False,
        True, True, True, 0, 0, False
    )
    if feature is None:
        raise RuntimeError("Blade extrusion failed")
    model.ClearSelection2(True)

    # --- Holes ---
    plane_name = make_midspan_plane(model, span, sites[0]["inside"])
    for n, site in enumerate(sites, start=1):
        print(f"  hole {n} of {len(sites)}")
        cut_inclined_hole(model, plane_name, site, cfg["hole_diameter"], span)

    # --- Save and close ---
    folder = os.path.join(os.getcwd(), "generated_parts")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, filename)
    model.SaveAs3(path, 0, 2)
    sw.CloseDoc(model.GetPathName)
    print("Saved:", path)


for i, cfg in enumerate(airfoil_configs, start=1):
    if ONLY is not None and i not in ONLY:
        continue
    name = make_name(cfg, i)
    print(f"--- Airfoil config {i}: {name}")
    try:
        build_airfoil(cfg, name)
    except Exception as e:
        print(f"SKIPPED/FAILED config {i}: {type(e).__name__}: {e}")
        try:
            sw.CloseAllDocuments(True)
        except Exception:
            pass