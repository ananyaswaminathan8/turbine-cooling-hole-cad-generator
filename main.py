import os
import math
import win32com.client
import pythoncom
from parameters import configs
from layout import hole_positions, check_fit, make_name

MM = 0.001  # SolidWorks API uses meters

sw = win32com.client.Dispatch("SldWorks.Application")
sw.Visible = True

def create_block_with_holes(cfg, filename):
    check_fit(cfg["length"], cfg["width"], cfg["hole_diameter"],
              cfg["hole_count"], cfg["hole_spacing"],
              cfg["row_count"], cfg["row_spacing"], cfg["arrangement"])

    length, width, height = cfg["length"], cfg["width"], cfg["height"]

    template = sw.GetUserPreferenceStringValue(8)
    model = sw.NewDocument(template, 0, 0, 0)
    callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)

    # --- Block (same as before) ---
    model.Extension.SelectByID2("Front Plane", "PLANE", 0, 0, 0, False, 0, callout, 0)
    model.SketchManager.InsertSketch(True)
    model.SketchManager.CreateCornerRectangle(0, 0, 0, length * MM, width * MM, 0)
    model.SketchManager.InsertSketch(True)

    model.Extension.SelectByID2("Sketch1", "SKETCH", 0, 0, 0, False, 0, callout, 0)
    model.FeatureManager.FeatureExtrusion2(
        True, False, False, 0, 0, height * MM, 0,
        False, False, False, False, 0, 0,
        False, False, False, False,
        True, True, True, 0, 0, False
    )

    # --- Holes ---
    model.Extension.SelectByID2(
        "", "FACE", (length / 2) * MM, (width / 2) * MM, height * MM,
        False, 0, callout, 0
    )
    model.SketchManager.InsertSketch(True)

    positions = hole_positions(length, width, cfg["hole_count"], cfg["hole_spacing"],
                               cfg["row_count"], cfg["row_spacing"], cfg["arrangement"])
    for x, y in positions:
        model.SketchManager.CreateCircleByRadius(
            x * MM, y * MM, 0, (cfg["hole_diameter"] / 2) * MM
        )

    model.SketchManager.InsertSketch(True)

    # Cut through all
    model.Extension.SelectByID2("Sketch2", "SKETCH", 0, 0, 0, False, 0, callout, 0)
    model.FeatureManager.FeatureCut4(
        True, False, False, 1, 0, 0.0, 0.0,
        False, False, False, False, 0.0, 0.0,
        False, False, False, False, False,
        True, True, False, False, False,
        0, 0.0, False, False
    )

    # --- Save and close ---
    folder = os.path.join(os.getcwd(), "generated_parts")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, filename)
    model.SaveAs3(path, 0, 2)

    sw.CloseDoc(model.GetPathName)  # keep whichever close line worked for you
    print("Saved:", path)

for i, cfg in enumerate(configs, start=1):
    create_block_with_holes(cfg, make_name(cfg, i))