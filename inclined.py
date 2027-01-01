import math
import win32com.client
import pythoncom
from tilted import _get, _select, _newest_feature_name, MM


def make_midspan_plane(model, span, probe):
    """Plane at mid-span, made like the recording: offset from the end face.
    probe = (x, y) in mm, any point inside the airfoil outline."""
    model.ClearSelection2(True)
    ok = _select(model, "", "FACE", probe[0] * MM, probe[1] * MM, span * MM, False, 0)
    if not ok:
        raise RuntimeError("Could not select the blade's end face")
    plane = model.FeatureManager.InsertRefPlane(264, (span / 2) * MM, 0, 0, 0, 0)
    if plane is None:
        raise RuntimeError("Could not create the mid-span plane")
    name = _get(plane, "Name")
    model.ClearSelection2(True)
    return name


def _converter(model, ref):
    """Return a function that maps model coordinates (m) into the active
    sketch's coordinates. ref is a model point used to pick the right
    matrix convention (it must land on the sketch plane)."""
    sketch = _get(model.SketchManager, "ActiveSketch")
    transform = _get(sketch, "ModelToSketchTransform")
    a = [float(v) for v in _get(transform, "ArrayData")]
    scale = a[12] if a[12] else 1.0

    def by_rows(X, Y, Z):
        return (scale * (a[0] * X + a[1] * Y + a[2] * Z) + a[9],
                scale * (a[3] * X + a[4] * Y + a[5] * Z) + a[10],
                scale * (a[6] * X + a[7] * Y + a[8] * Z) + a[11])

    def by_cols(X, Y, Z):
        return (scale * (a[0] * X + a[3] * Y + a[6] * Z) + a[9],
                scale * (a[1] * X + a[4] * Y + a[7] * Z) + a[10],
                scale * (a[2] * X + a[5] * Y + a[8] * Z) + a[11])

    if abs(by_rows(*ref)[2]) <= abs(by_cols(*ref)[2]):
        return by_rows
    return by_cols


def cut_inclined_hole(model, plane_name, site, d, span, reach=3.0):
    """Cut one inclined hole with a revolved cut on the mid-span plane.
    site comes from airfoil.hole_sites. reach = how far (mm) the cylinder
    extends past the surface so the cut opens cleanly."""
    z = (span / 2) * MM
    ix, iy = site["inside"]
    px, py = site["point"]
    ax, ay = site["axis"]
    r = d / 2

    # Corners of the profile in model mm: the axis A-B and a rectangle beside it
    A = (ix, iy)
    B = (px + ax * reach, py + ay * reach)
    nx, ny = -ay, ax
    C = (A[0] + nx * r, A[1] + ny * r)
    D = (B[0] + nx * r, B[1] + ny * r)

    # Sketch on the mid-span plane
    model.ClearSelection2(True)
    _select(model, plane_name, "PLANE", 0, 0, 0, False, 0)
    model.SketchManager.InsertSketch(True)

    convert = _converter(model, (A[0] * MM, A[1] * MM, z))

    def to_sketch(p):
        sx, sy, sz = convert(p[0] * MM, p[1] * MM, z)
        if abs(sz) > 0.05 * MM:
            raise RuntimeError("Plane is not at mid-span (off by %.2f mm)" % (sz / MM))
        return sx, sy

    a_s, b_s, c_s, d_s = to_sketch(A), to_sketch(B), to_sketch(C), to_sketch(D)

    sm = model.SketchManager
    sm.CreateLine(a_s[0], a_s[1], 0, b_s[0], b_s[1], 0)   # Line1 = the axis
    sm.CreateLine(b_s[0], b_s[1], 0, d_s[0], d_s[1], 0)
    sm.CreateLine(d_s[0], d_s[1], 0, c_s[0], c_s[1], 0)
    sm.CreateLine(c_s[0], c_s[1], 0, a_s[0], a_s[1], 0)
    sm.InsertSketch(True)
    sketch_name = _newest_feature_name(model)
    # Revolve cut: same selection order as the recording
    mid = ((A[0] + B[0]) / 2 * MM, (A[1] + B[1]) / 2 * MM, z)
    center = ((A[0] + B[0] + C[0] + D[0]) / 4 * MM,
              (A[1] + B[1] + C[1] + D[1]) / 4 * MM, z)
    print("  sketch:", sketch_name)

    model.ClearSelection2(True)
    ok1 = _select(model, "Line1@" + sketch_name, "EXTSKETCHSEGMENT",
                  mid[0], mid[1], mid[2], False, 16)
    ok2 = _select(model, sketch_name, "SKETCH",
                  center[0], center[1], center[2], True, 2)
    model.SelectionManager.EnableContourSelection = True
    ok3 = _select(model, sketch_name, "SKETCHCONTOUR",
                  center[0], center[1], center[2], True, 2)
    print("  selections (axis, sketch, contour):", ok1, ok2, ok3)

    feature = model.FeatureManager.FeatureRevolve2(
        True, True, False, True, False, False, 0, 0, 2 * math.pi, 0,
        False, False, 0.01, 0.01, 0, 0, 0, True, True, True
    )
    model.SelectionManager.EnableContourSelection = False
    model.ClearSelection2(True)
    if feature is None:
        raise RuntimeError("The revolved cut failed (selections: %s %s %s)"
                           % (ok1, ok2, ok3))
    return feature
    return feature