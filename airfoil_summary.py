import csv
import os
from airfoil_metrics import analyze, make_name
from parameters import airfoil_configs

columns = ["file", "status", "holes", "hole_angle_deg", "hole_diameter_mm",
           "opening_length_mm", "opening_area_each_mm2", "total_opening_area_mm2",
           "open_area_ratio_pct", "min_pitch_to_diameter", "min_ligament_mm",
           "min_wall_clearance_mm"]

rows = []
for i, cfg in enumerate(airfoil_configs, start=1):
    metrics, problems = analyze(cfg)
    row = {"file": make_name(cfg, i), **metrics}
    row["status"] = "ok" if not problems else "invalid: " + "; ".join(problems)
    rows.append(row)

os.makedirs("generated_parts", exist_ok=True)
path = os.path.join("generated_parts", "airfoil_summary.csv")
with open(path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)

for row in rows:
    print(row)
print("Wrote", path)