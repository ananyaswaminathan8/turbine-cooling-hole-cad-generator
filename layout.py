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


def opening_area(d, angle):
    """Area of the elliptical opening where an inclined hole meets the surface."""
    return math.pi * (d / 2) ** 2 / math.sin(math.radians(angle))


def min_ligament(positions, d, angle):
    """Smallest wall between two openings, measured along the line joining centers."""
    sin_a = math.sin(math.radians(angle))
    smallest = None
    for a in range(len(positions)):
        for b in range(a + 1, len(positions)):
            p, q = positions[a], positions[b]
            dist = math.dist(p, q)
            scaled = math.hypot((p[0] - q[0]) * sin_a, p[1] - q[1])
            gap = dist * (1 - d / scaled)
            if smallest is None or gap < smallest:
                smallest = gap
    return smallest


def check_fit(cfg):
    """Raise ValueError if the layout overlaps or leaves the block."""
    length, width, height = cfg["length"], cfg["width"], cfg["height"]
    d = cfg["hole_diameter"]
    angle = cfg.get("hole_angle", 90)

    if cfg["arrangement"] not in ("inline", "staggered"):
        raise ValueError("arrangement must be 'inline' or 'staggered'")
    if not 10 <= angle <= 90:
        raise ValueError("hole_angle must be between 10 and 90 degrees")

    sin_a = math.sin(math.radians(angle))
    cos_a = math.cos(math.radians(angle))
    half_x = d / (2 * sin_a)            # half-length of the opening along x
    half_y = d / 2
    shift = height * cos_a / sin_a      # sideways drift through the block

    positions = hole_positions(length, width, cfg["hole_count"],
                               cfg["hole_spacing"], cfg["row_count"],
                               cfg["row_spacing"], cfg["arrangement"])

    for a in range(len(positions)):
        for b in range(a + 1, len(positions)):
            dx = (positions[a][0] - positions[b][0]) * sin_a
            dy = positions[a][1] - positions[b][1]
            if math.hypot(dx, dy) <= d:
                raise ValueError("Holes overlap")

    for x, y in positions:
        if (x - half_x <= 0 or x + half_x + shift >= length
                or y - half_y <= 0 or y + half_y >= width):
            raise ValueError("Layout does not fit inside the block "
                             "(check hole angle, length, and width)")


def make_name(cfg, i):
    angle = cfg.get("hole_angle", 90)
    return f"{cfg['arrangement']}_{cfg['row_count']}rows_{angle}deg_{i:02d}.SLDPRT"
