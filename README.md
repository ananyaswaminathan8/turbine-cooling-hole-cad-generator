# Turbine Cooling-Hole CAD Generator

A Python tool that generates parametric cooling-hole configurations in
SolidWorks, validates them, and compares them with simple geometric metrics.
It is built as a foundation for turbine-blade film-cooling design studies.

![Layout comparison](generated_parts/layout_comparison.png)

## What it does today

- Builds a block in SolidWorks through the API (Python + pywin32)
- Cuts a configurable array of holes: diameter, pitch, row count, row spacing
- Supports inline and staggered arrangements
- Rejects invalid layouts (overlapping holes, holes outside the block) before any CAD runs
- Exports a metrics table: open-area ratio, pitch-to-diameter, minimum ligament
- Plots each layout top-down

![Inline block](docs/inline_block.png)
![Staggered block](docs/staggered_block.png)

## How to run

Requires Windows, SolidWorks, and Python 3.

```
pip install pywin32 matplotlib
python main.py          # generate the SolidWorks parts
python summary.py       # write generated_parts/summary.csv
python plot_layouts.py  # write generated_parts/layout_comparison.png
```

Edit `parameters.py` to define your own configurations.

## Project structure

| File | Purpose |
|---|---|
| `parameters.py` | Hole and block settings for each configuration |
| `layout.py` | Hole placement, validation, and file naming (no SolidWorks needed) |
| `main.py` | Connects to SolidWorks and generates the parts |
| `summary.py` | Computes metrics and writes `summary.csv` |
| `plot_layouts.py` | Draws each layout as a top-down plot |

## Example output

| Config | Arrangement | Holes | P/D | Open area | Min ligament |
|---|---|---|---|---|---|
| 1 | inline | 10 | 2.50 | 3.93% | 4.00 mm |
| 2 | staggered | 10 | 2.50 | 3.93% | 5.43 mm |
| 3 | staggered | 12 | 3.00 | 4.71% | 6.00 mm |

Configs 1 and 2 are identical except for arrangement. Their open area matches,
but staggering increases the minimum wall between holes.

## Why start with blocks?

A flat block separates the automation problem from the geometry problem.
Parameters, validation, CAD generation, and metrics are all proven here
first. The workflow carries over to blades, while the geometry code is what
gets rebuilt.

| Piece | Works on a flat block today | What changes for a blade |
|---|---|---|
| Parameter file | Diameter, pitch, rows, arrangement | Add hole angle and compound angle |
| Validation | Holes fit on the block and don't overlap | Check fit along the curved surface |
| Layout logic | 2D hole centers on a flat face | Map the pattern onto the surface using distance along the surface |
| CAD generation | Circles cut through a flat face | Angled cut axes and a curved, airfoil-like surface |
| Metrics | Open-area ratio, P/D, ligament | Openings become ellipses, so the area formula changes |
| Plots and CSV | Top-down layout | Same approach, with surface coordinates |

## Roadmap

- [x] Parametric block generation through the SolidWorks API
- [x] Inline and staggered hole arrays with validation
- [x] Metrics table and layout plots
- [x] Angled (inclined) holes
- [x] Updated metrics for elliptical openings
- [x] Curved, airfoil-like surface
- [x] Export geometry for CFD
- [ ] CFD comparison with validation against published data

## Limitations

The metrics are geometric only. They do not show which design cools better.
That requires CFD or experiments with consistent boundary conditions, mesh
checks, and validation against published data.
The airfoil is a prismatic extrusion of one section, not a twisted, tapered blade.
Airfoil holes are blind pockets in a solid blade, not connected to an internal passage.
The wall check looks only at each hole's blind end and works in 2D. It ignores the flat end's corners and any spanwise effects, so treat it as a screening tool.
All holes sit at mid-span in one row.

## Lessons learned

- SolidWorks COM properties such as `GetTitle` behave as properties in
  `win32com`, not methods.
- Keeping layout logic separate from CAD code lets me test and plot designs
  without opening SolidWorks.

## Airfoil blade (in progress)

A NACA 2412 section is generated from Python, extruded into a blade in
SolidWorks, and cut with an inclined hole using a revolved cut.

![Airfoil with inclined hole](docs/airfoil_isometric.png)
![Hole axis leaning toward the trailing edge](docs/airfoil_hole_front.png)
![Layout check](generated_parts/airfoil_check.png)