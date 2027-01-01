import math


def naca4(code="0012", chord=100.0, n=80):
    """NACA 4-digit airfoil. Returns (upper, lower), each a list of (x, y) in mm,
    running from the leading edge to the trailing edge. Cosine spacing puts more
    points where the curvature is high. The trailing edge is closed."""
    m = int(code[0]) / 100.0        # max camber
    p = int(code[1]) / 10.0         # location of max camber
    t = int(code[2:]) / 100.0       # thickness ratio

    upper, lower = [], []
    for i in range(n + 1):
        x = 0.5 * (1 - math.cos(math.pi * i / n))
        yt = 5 * t * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x**2
                      + 0.2843 * x**3 - 0.1036 * x**4)
        if m == 0 or p == 0:
            yc, dyc = 0.0, 0.0
        elif x < p:
            yc = m / p**2 * (2 * p * x - x**2)
            dyc = 2 * m / p**2 * (p - x)
        else:
            yc = m / (1 - p)**2 * ((1 - 2 * p) + 2 * p * x - x**2)
            dyc = 2 * m / (1 - p)**2 * (p - x)
        th = math.atan(dyc)
        upper.append(((x - yt * math.sin(th)) * chord, (yc + yt * math.cos(th)) * chord))
        lower.append(((x + yt * math.sin(th)) * chord, (yc - yt * math.cos(th)) * chord))
    return upper, lower


def hole_sites(curve, side, s_list, angle, depth=6.0):
    """Hole locations on one surface (the upper or lower curve from naca4).
    s_list: positions as fractions (0 to 1) of the surface length from the
    leading edge. angle: inclination of the hole from the surface, in degrees.
    The hole leans toward the trailing edge, in the airfoil's cross-section plane.
    depth: how far (mm) the hole axis extends inside the wall.
    Returns a list of dicts with the exit point, outward normal, flow direction,
    and the axis end point inside the body."""
    # cumulative arc length along the surface
    s = [0.0]
    for a, b in zip(curve[:-1], curve[1:]):
        s.append(s[-1] + math.dist(a, b))
    total = s[-1]

    sites = []
    for frac in s_list:
        target = frac * total
        k = max(1, next(i for i, v in enumerate(s) if v >= target))
        (x0, y0), (x1, y1) = curve[k - 1], curve[k]
        f = (target - s[k - 1]) / (s[k] - s[k - 1])
        px, py = x0 + f * (x1 - x0), y0 + f * (y1 - y0)

        tx, ty = x1 - x0, y1 - y0                      # tangent toward the trailing edge
        L = math.hypot(tx, ty)
        tx, ty = tx / L, ty / L
        nx, ny = (-ty, tx) if side == "upper" else (ty, -tx)   # outward normal

        a = math.radians(angle)
        ax = tx * math.cos(a) + nx * math.sin(a)       # flow direction, inside to outside
        ay = ty * math.cos(a) + ny * math.sin(a)
        inside = (px - ax * depth / math.sin(a), py - ay * depth / math.sin(a))
        sites.append({"point": (px, py), "normal": (nx, ny),
                      "axis": (ax, ay), "inside": inside, "s_frac": frac})
    return sites
