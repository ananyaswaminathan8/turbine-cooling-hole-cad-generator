import os
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
from layout import hole_positions, check_fit
from parameters import configs

os.makedirs("generated_parts", exist_ok=True)

fig, axes = plt.subplots(len(configs), 1, figsize=(9, 3.6 * len(configs)))
if len(configs) == 1:
    axes = [axes]

for i, (ax, cfg) in enumerate(zip(axes, configs), start=1):
    length, width, d = cfg["length"], cfg["width"], cfg["hole_diameter"]

    try:
        check_fit(length, width, d, cfg["hole_count"], cfg["hole_spacing"],
                  cfg["row_count"], cfg["row_spacing"], cfg["arrangement"])
        positions = hole_positions(length, width, cfg["hole_count"],
                                   cfg["hole_spacing"], cfg["row_count"],
                                   cfg["row_spacing"], cfg["arrangement"])
        title = (f"Config {i}: {cfg['arrangement']}, {len(positions)} holes, "
                 f"D = {d} mm, P/D = {cfg['hole_spacing'] / d:.2f}")
    except ValueError as e:
        positions = []
        title = f"Config {i}: INVALID ({e})"

    ax.add_patch(Rectangle((0, 0), length, width, fill=False, linewidth=2))
    for x, y in positions:
        ax.add_patch(Circle((x, y), d / 2, facecolor="tab:blue", edgecolor="black"))

    ax.set_xlim(-3, length + 3)
    ax.set_ylim(-3, width + 3)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("length (mm)")
    ax.set_ylabel("width (mm)")

plt.tight_layout()
path = os.path.join("generated_parts", "layout_comparison.png")
plt.savefig(path, dpi=150)
print("Saved", path)
plt.show()
