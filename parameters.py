BLOCK = {"length": 100, "width": 40, "height": 10}
HOLES = {"hole_diameter": 4, "hole_count": 5, "hole_spacing": 10,
         "row_count": 2, "row_spacing": 8}

configs = [
    {**BLOCK, **HOLES, "arrangement": "inline",    "hole_angle": 90},
    {**BLOCK, **HOLES, "arrangement": "staggered", "hole_angle": 90},
    {**BLOCK, **HOLES, "arrangement": "inline",    "hole_angle": 30},
    {**BLOCK, **HOLES, "arrangement": "staggered", "hole_angle": 30},
]

AIRFOIL = {"code": "2412", "chord": 100.0, "span": 40.0,
           "hole_diameter": 4.0, "side": "upper",
           "s_list": [0.25, 0.35, 0.45, 0.55]}

airfoil_configs = [
    {**AIRFOIL, "hole_angle": 30},
    {**AIRFOIL, "hole_angle": 40},
    {**AIRFOIL, "hole_angle": 50},
    {**AIRFOIL, "hole_angle": 20},   # expected to be rejected: openings overlap
]