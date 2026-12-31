import math
import win32com.client
import pythoncom

MM = 0.001  # SolidWorks API uses meters


def _get(obj, name, *args):
    """win32com exposes some no-argument calls as properties and some as
    methods. Try calling first, and fall back to the plain value."""
    attr = getattr(obj, name)
    try:
        return attr(*args)
    except (TypeError, pythoncom.com_error):
        if args:
            raise
        return attr


def _select(model, name, kind, x, y, z, append, mark):
    callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
    return model.Extension.SelectByID2(name, kind, x, y, z, append, mark, callout, 0)


def _newest_feature_name(model):
    feature = _get(model, "FeatureByPositionReverse", 0)
    return _get(feature, "Name")


def cut_tilted_hole(sw, model, x, y, width, height, d, angle):
    """Cut one hole whose opening is centered at (x, y) on the front face
    (z = height). All lengths in mm. angle is measured from the surface
    (30 = shallow). Must be less than 90; use the straight-hole code for 90."""
    if not 10 <= angle < 90:
        raise ValueError("angle must be from 10 up to (not including) 90")
    tilt = math.radians(90 - angle)
    h = height * MM

    # 1. Sketch a pivot line along y, at the hole's x position, on the front face
    _select(model, "", "FACE", 0.2 * MM, 0.2 * MM, h, False, 0)
    model.SketchManager.InsertSketch(True)
    model.SketchManager.CreateLine(x * MM, 0, 0, x * MM, width * MM, 0)
    model.SketchManager.InsertSketch(True)
    line_sketch = _newest_feature_name(model)

    # 2. Tilted reference plane: the line plus the front face, at 90 - angle
    model.ClearSelection2(True)
    _select(model, f"Line1@{line_sketch}", "EXTSKETCHSEGMENT",
            x * MM, y * MM, h, False, 0)
    _select(model, "", "FACE", 0.2 * MM, 0.2 * MM, h, True, 1)
    plane = model.FeatureManager.InsertRefPlane(4, 0, 16, tilt, 0, 0)
    if plane is None:
        raise RuntimeError("SolidWorks could not create the tilted plane")
    plane_name = _get(plane, "Name")

    # 3. Sketch the circle on the tilted plane
    model.ClearSelection2(True)
    _select(model, plane_name, "PLANE", 0, 0, 0, False, 0)
    model.SketchManager.InsertSketch(True)

    # Convert the hole center (on the front face) into this sketch's coordinates
        # Convert the hole center (on the front face) into this sketch's coordinates
    print("Step: reading sketch transform")
    sketch = _get(model.SketchManager, "ActiveSketch")
    transform = _get(sketch, "ModelToSketchTransform")
    a = [float(v) for v in _get(transform, "ArrayData")]
    X, Y, Z = x * MM, y * MM, h
    scale = a[12] if a[12] else 1.0

    # The array is a 3x3 rotation (0-8), a translation (9-11), and a scale (12).
    # I'm not sure whether the rotation is stored by rows or by columns, so try
    # both and keep the one that puts the point on the sketch plane (sz = 0).
    by_rows = (scale * (a[0]*X + a[1]*Y + a[2]*Z) + a[9],
               scale * (a[3]*X + a[4]*Y + a[5]*Z) + a[10],
               scale * (a[6]*X + a[7]*Y + a[8]*Z) + a[11])
    by_cols = (scale * (a[0]*X + a[3]*Y + a[6]*Z) + a[9],
               scale * (a[1]*X + a[4]*Y + a[7]*Z) + a[10],
               scale * (a[2]*X + a[5]*Y + a[8]*Z) + a[11])
    sx, sy, sz = by_rows if abs(by_rows[2]) <= abs(by_cols[2]) else by_cols
    print(f"Sketch coords (mm): {sx / MM:.2f}, {sy / MM:.2f}, off-plane {sz / MM:.4f}")

    model.SketchManager.CreateCircleByRadius(sx, sy, 0, (d / 2) * MM)
    model.SketchManager.InsertSketch(True)
    circle_sketch = _newest_feature_name(model)

    # 4. Cut through all, in both directions (same arguments as the recording)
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