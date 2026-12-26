import csv
import math
import os
from layout import hole_positions, check_fit, make_name
from parameters import configs


def summarize(i, cfg):
    positions = hole_positions(cfg["length"], cfg["width"], cfg["hole_count"],
                               cfg["hole_spacing"], cfg["row_count"],
                               cfg["row_spacing"], cfg["arrangement"])
    d = cfg["hole_diameter"]
    n = len(positions)

    hole_area = math.pi * (d / 2) ** 2
    total_hole_area = n * hole_area
    plate_area = cfg["length"] * cfg["width"]

    # Smallest wall between any two holes (edge to edge)
    min_ligament = min(
        math.dist(positions[a], positions[b]) - d
        for a in range(n) for b in range(a + 1, n)
    )

    return {
        "file": make_name(cfg, i),
        "arrangement": cfg["arrangement"],
        "hole_diameter_mm": d,
        "total_holes": n,
        "pitch_to_diameter": round(cfg["hole_spacing"] / d, 2),
        "row_spacing_to_diameter": round(cfg["row_spacing"] / d, 2),
        "total_hole_area_mm2": round(total_hole_area, 2),
        "open_area_ratio_pct": round(100 * total_hole_area / plate_area, 2),
        "min_ligament_mm": round(min_ligament, 2),
        "status": "ok",
    }


rows = []
for i, cfg in enumerate(configs, start=1):
    try:
        check_fit(cfg["length"], cfg["width"], cfg["hole_diameter"],
                  cfg["hole_count"], cfg["hole_spacing"],
                  cfg["row_count"], cfg["row_spacing"], cfg["arrangement"])
        rows.append(summarize(i, cfg))
    except ValueError as e:
        rows.append({"file": make_name(cfg, i), "status": f"invalid: {e}"})

os.makedirs("generated_parts", exist_ok=True)
path = os.path.join("generated_parts", "summary.csv")

columns = ["file", "arrangement", "hole_diameter_mm", "total_holes",
           "pitch_to_diameter", "row_spacing_to_diameter",
           "total_hole_area_mm2", "open_area_ratio_pct",
           "min_ligament_mm", "status"]

with open(path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)

for row in rows:
    print(row)
print("Wrote", path)