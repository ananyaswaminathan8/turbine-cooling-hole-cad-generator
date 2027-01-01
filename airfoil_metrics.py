import math
from airfoil import naca4, hole_sites


def _seg_dist(p, a, b):
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _dist_to_outline(p, outline):
    n = len(outline)
    return min(_seg_dist(p, outline[i], outline[(i + 1) % n]) for i in range(n))


def _inside(p, outline):
    x, y = p
    flag = False
    n = len(outline)
    for i in range(n):
        x1, y1 = outline[i]
        x2, y2 = outline[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            if x1 + (y - y1) * (x2 - x1) / (y2 - y1) > x:
                flag = not flag
    return flag


def _length(curve):
    return sum(math.dist(a, b) for a, b in zip(curve[:-1], curve[1:]))


def analyze(cfg):
    """Return (metrics dict, problems list). No SolidWorks needed."""
    upper, lower = naca4(cfg["code"], cfg["chord"])
    outline = upper + lower[::-1]
    depth = cfg.get("wall_depth", 6.0)
    min_wall = cfg.get("min_wall", 1.0)
    d, angle = cfg["hole_diameter"], cfg["hole_angle"]
    r = d / 2
    problems = []

    if cfg.get("side", "upper") != "upper":
        problems.append("only the upper surface is supported so far")
    if not 15 <= angle < 90:
        problems.append("hole_angle must be from 15 up to 90")
        return {}, problems

    sites = hole_sites(upper, "upper", cfg["s_list"], angle, depth)
    surf_len = _length(upper)
    sin_a = math.sin(math.radians(angle))

    s_sorted = sorted(cfg["s_list"])
    gaps = [(b - a) * surf_len for a, b in zip(s_sorted[:-1], s_sorted[1:])]
    opening_len = d / sin_a
    min_gap = min(gaps) if gaps else None
    ligament = (min_gap - opening_len) if gaps else None
    if ligament is not None and ligament < min_wall:
        problems.append(f"openings nearly touch (ligament {ligament:.2f} mm)")

    clearances = []
    for s in sites:
        if not _inside(s["inside"], outline):
            clearances.append(-1.0)
        else:
            clearances.append(_dist_to_outline(s["inside"], outline) - r)
    worst = min(clearances)
    if worst < min_wall:
        bad = [f"{s['s_frac']:.2f}" for s, c in zip(sites, clearances) if c < min_wall]
        problems.append(f"wall too thin at hole end for s = {', '.join(bad)}")

    area_each = math.pi * r ** 2 / sin_a
    total = area_each * len(sites)
    metrics = {
        "holes": len(sites),
        "hole_angle_deg": angle,
        "hole_diameter_mm": d,
        "opening_length_mm": round(opening_len, 2),
        "opening_area_each_mm2": round(area_each, 2),
        "total_opening_area_mm2": round(total, 2),
        "open_area_ratio_pct": round(100 * total / (surf_len * cfg["span"]), 2),
        "min_pitch_to_diameter": round(min_gap / d, 2) if gaps else "",
        "min_ligament_mm": round(ligament, 2) if gaps else "",
        "min_wall_clearance_mm": round(worst, 2),
    }
    return metrics, problems


def make_name(cfg, i):
    return f"airfoil_{cfg['code']}_{cfg['hole_angle']}deg_{i:02d}.SLDPRT"