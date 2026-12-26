BLOCK = {"length": 100, "width": 40, "height": 10}
HOLES = {"hole_diameter": 4, "hole_count": 5, "hole_spacing": 10,
         "row_count": 2, "row_spacing": 8}

configs = [
    {**BLOCK, **HOLES, "arrangement": "inline",    "hole_angle": 90},
    {**BLOCK, **HOLES, "arrangement": "staggered", "hole_angle": 90},
    {**BLOCK, **HOLES, "arrangement": "inline",    "hole_angle": 30},
    {**BLOCK, **HOLES, "arrangement": "staggered", "hole_angle": 30},
]
