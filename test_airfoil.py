import os
import matplotlib.pyplot as plt
from airfoil import naca4, hole_sites

CHORD = 100.0
upper, lower = naca4("2412", CHORD)

sites = hole_sites(upper, "upper", [0.15, 0.25, 0.35, 0.45], angle=30)

fig, ax = plt.subplots(figsize=(10, 4))
outline = upper + lower[::-1]
ax.plot([p[0] for p in outline], [p[1] for p in outline], "k-")

for s in sites:
    (px, py), (ix, iy) = s["point"], s["inside"]
    ax.plot([ix, px], [iy, py], "b-", linewidth=2)                       # hole axis
    ax.plot(px, py, "ro")                                                # exit point
    ax.arrow(px, py, 6 * s["normal"][0], 6 * s["normal"][1],
             color="green", head_width=1.5, length_includes_head=True)

ax.set_xlim(-5, CHORD + 5)
ax.set_ylim(-15, 25)
ax.set_aspect("equal")
ax.set_title("NACA 2412, 30 degree holes (blue), outward normals (green)")
os.makedirs("generated_parts", exist_ok=True)
plt.savefig("generated_parts/airfoil_check.png", dpi=150)
print("Saved generated_parts/airfoil_check.png")
for s in sites:
    print(f"s = {s['s_frac']:.2f}  exit ({s['point'][0]:.2f}, {s['point'][1]:.2f}) mm")