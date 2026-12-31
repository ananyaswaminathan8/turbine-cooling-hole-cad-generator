import os
import win32com.client
import pythoncom
from tilted import cut_tilted_hole

MM = 0.001
length, width, height = 100, 40, 10

sw = win32com.client.Dispatch("SldWorks.Application")
sw.Visible = True

template = sw.GetUserPreferenceStringValue(8)
model = sw.NewDocument(template, 0, 0, 0)
callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)

# Block (same as main.py)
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

# One tilted hole, centered on the front face
cut_tilted_hole(sw, model, x=50, y=20, width=width, height=height, d=4, angle=30)

folder = os.path.join(os.getcwd(), "generated_parts")
os.makedirs(folder, exist_ok=True)
model.SaveAs3(os.path.join(folder, "test_tilted_hole.SLDPRT"), 0, 2)
print("Done. Inspect the part in SolidWorks.")