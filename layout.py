import math
def hole_positions(length, width, hole_count, hole_spacing,
                   row_count, row_spacing, arrangement):
    """Return a list of (x, y) hole centers in mm, centered on the block."""
    stagger = hole_spacing / 2 if arrangement == "staggered" and row_count > 1 else 0
    span_x = (hole_count - 1) * hole_spacing + stagger
    first_x = length / 2 - span_x / 2
    first_y = width / 2 - (row_count - 1) * row_spacing / 2

    positions = []
    for r in range(row_count):
        offset = stagger if r % 2 == 1 else 0
        for n in range(hole_count):
            positions.append((first_x + offset + n * hole_spacing,
                              first_y + r * row_spacing))
    return positions

def check_fit(length, width, hole_diameter, hole_count, hole_spacing,
              row_count, row_spacing, arrangement):
    """Raise an error if the layout doesn't fit or holes would overlap."""
    if arrangement not in ("inline", "staggered"):
        raise ValueError("arrangement must be 'inline' or 'staggered'")
    if hole_spacing <= hole_diameter:
        raise ValueError("hole_spacing must be larger than hole_diameter")

    if row_count > 1:
        if arrangement == "inline":
            nearest = row_spacing
        else:
            nearest = math.hypot(hole_spacing / 2, row_spacing)
        if nearest <= hole_diameter:
            raise ValueError("Rows are too close: holes would overlap")

    positions = hole_positions(length, width, hole_count, hole_spacing,
                               row_count, row_spacing, arrangement)
    r = hole_diameter / 2
    for x, y in positions:
        if x - r <= 0 or x + r >= length or y - r <= 0 or y + r >= width:
            raise ValueError("Layout does not fit inside the block")
def make_name(cfg, i):
    return f"{cfg['arrangement']}_{cfg['row_count']}rows_{i:02d}.SLDPRT"