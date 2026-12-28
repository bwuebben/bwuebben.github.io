# /// script
# dependencies = ["matplotlib"]
# ///
"""Draw representatives in the lattice of the faces of the thirty-point example."""
import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Polygon

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--night", action="store_true", help="Draw the dark-mode palette")
night = parser.parse_args().night
filename = "smoothability-faces-dark.png" if night else "smoothability-faces.png"
output = Path(__file__).resolve().parents[1] / "assets/illustrations" / filename
if night:
    background, grid, dots = "#181e24", "#35444e", "#6a808a"
    square_color, pentagon_color, hexagon_color = "#ffa5a3", "#ffcf85", "#86daca"
else:
    background, grid, dots = "#f3f1ec", "#dedbd2", "#bdb7aa"
    square_color, pentagon_color, hexagon_color = "#833d39", "#78592f", "#336655"

hexagon = [(1, 0), (1, 1), (0, 1), (-1, 0), (-1, -1), (0, -1)]
faces = [
    ([(0, 0), (1, 0), (1, 1), (0, 1)], square_color),
    (hexagon[1:], pentagon_color),
    (hexagon, hexagon_color),
]

fig = plt.figure(figsize=(12, 3.58), dpi=100, facecolor=background)
for index, (vertices, color) in enumerate(faces):
    ax = fig.add_axes([index / 3, 0, 1 / 3, 1])
    ax.set_aspect("equal")
    ax.axis("off")
    xs, ys = zip(*vertices)
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    ax.set_xlim(cx - 1.9, cx + 1.9)
    ax.set_ylim(cy - 1.7, cy + 1.7)
    for k in range(-3, 4):
        ax.axvline(k, color=grid, linewidth=0.8, zorder=0)
        ax.axhline(k, color=grid, linewidth=0.8, zorder=0)
    for x in range(-3, 4):
        ax.scatter([x] * 7, range(-3, 4), s=7, color=dots, linewidths=0)
    ax.add_patch(Polygon(vertices, facecolor=color, alpha=0.15 if night else 0.11, edgecolor="none"))
    ax.add_patch(Polygon(vertices, facecolor="none", edgecolor=color, linewidth=3.8, joinstyle="round"))
    ax.scatter(xs, ys, s=60, color=color, linewidths=0, zorder=4)
    if len(vertices) > 4:
        ax.scatter([0], [0], s=40, color=color, linewidths=0, zorder=4)

fig.savefig(output, dpi=100)
plt.close(fig)
