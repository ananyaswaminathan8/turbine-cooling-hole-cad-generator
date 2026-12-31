import math
import win32com.client
import pythoncom
from tilted import _get, _select, _newest_feature_name, MM


def cut_tilted_holes(sw, model, positions, width, height, d, angle):
    """Cut every hole in `positions` (mm, on the front face z = height) with one
    tilted plane, one sketch containing all circles, and one cut."""
    if not 10 <= angle < 90:
        raise ValueError("angle must be from 10 up to (not including) 90")
    tilt = math.radians(90 - angle)
    h = height * MM
    x0 = sum(p[0] for p in positions) / len(positions)

    print("  Step 1: pivot line")
    _select(model, "", "FACE", 0.2 * MM, 0.2 * MM, h, False, 0)
    model.SketchManager.InsertSketch(True)
    model.SketchManager.CreateLine(x0 * MM, 0, 0, x0 * MM, width * MM, 0)
    model.SketchManager.InsertSketch(True)
    line_sketch = _newest_feature_name(model)

    print("  Step 2: tilted plane")
    model.ClearSelection2(True)
    _select(model, "Line1@" + line_sketch, "EXTSKETCHSEGMENT",
            x0 * MM, (width / 2) * MM, h, False, 0)
    _select(model, "", "FACE", 0.2 * MM, 0.2 * MM, h, True, 1)
    plane = model.FeatureManager.InsertRefPlane(4, 0, 16, tilt, 0, 0)
    if plane is None:
        raise RuntimeError("SolidWorks could not create the tilted plane")
    plane_name = _get(plane, "Name")

    print("  Step 3: circles")
    model.ClearSelection2(True)
    _select(model, plane_name, "PLANE", 0, 0, 0, False, 0)
    model.SketchManager.InsertSketch(True)

    sketch = _get(model.SketchManager, "ActiveSketch")
    transform = _get(sketch, "ModelToSketchTransform")
    a = [float(v) for v in _get(transform, "ArrayData")]
    scale = a[12] if a[12] else 1.0

    def by_rows(X, Y, Z):
        sx = scale * (a[0] * X + a[1] * Y + a[2] * Z) + a[9]
        sy = scale * (a[3] * X + a[4] * Y + a[5] * Z) + a[10]
        sz = scale * (a[6] * X + a[7] * Y + a[8] * Z) + a[11]
        return sx, sy, sz

    def by_cols(X, Y, Z):
        sx = scale * (a[0] * X + a[3] * Y + a[6] * Z) + a[9]
        sy = scale * (a[1] * X + a[4] * Y + a[7] * Z) + a[10]
        sz = scale * (a[2] * X + a[5] * Y + a[8] * Z) + a[11]
        return sx, sy, sz

    # A point on the pivot line lies in the plane, so it must land at sz = 0.
    ref = (x0 * MM, (width / 2) * MM, h)
    if abs(by_rows(*ref)[2]) <= abs(by_cols(*ref)[2]):
        convert = by_rows
    else:
        convert = by_cols
    off = convert(*ref)[2] / MM
    print("  reference point off-plane:", round(off, 4), "mm (should be ~0)")

    for (x, y) in positions:
        sx, sy, _ = convert(x * MM, y * MM, h)
        print("   circle at sketch mm:", round(sx / MM, 2), round(sy / MM, 2))
        model.SketchManager.CreateCircleByRadius(sx, sy, 0, (d / 2) * MM)
    model.SketchManager.InsertSketch(True)               # <-- close the sketch
    circle_sketch = _newest_feature_name(model)

    print("  Step 4: cut")
    model.ClearSelection2(True)
    _select(model, circle_sketch, "SKETCH", 0, 0, 0, False, 0)
    feature = model.FeatureManager.FeatureCut4(
        False, False, False, 1, 1, 0.01, 0.01,
        False, False, False, False,
        1.74532925199433E-02, 1.74532925199433E-02,
        False, False, False, False, False,
        True, True, True, True, False, 0, 0, False, False
    )
    if feature is None:
        raise RuntimeError("The tilted cut failed")
    return feature