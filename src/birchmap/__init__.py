"""Tank masks and heatmaps on the Birch Aquarium map.

Tanks live in data/tanks.json as an outline polygon and a label position, in map_blank.png pixel coordinates.
"""

import argparse
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import patheffects
from matplotlib.colors import Normalize
from matplotlib.patches import Polygon
from matplotlib.path import Path as Outline
from PIL import Image, ImageDraw

DATA = Path(__file__).resolve().parents[2] / "data"
TANKS = DATA / "tanks.json"
MAP = Image.open(DATA / "map_blank.png").convert("RGB")
SHADOW_OFFSET = (7, 7)
LABEL_STYLE = {"ha": "center", "path_effects": [patheffects.withStroke(linewidth=0.75, foreground="white")]}


def load_tanks(path=TANKS):
    """Read tanks: {name: {"label": (x, y), "outline": [(x, y), ...]}}."""
    return {
        name: {"label": tuple(tank["label"]), "outline": [tuple(p) for p in tank["outline"]]}
        for name, tank in json.loads(Path(path).read_text()).items()
    }


def build_mask(tanks, size):
    """Rasterize tanks into a label image: 0 is background, i + 1 is the i-th tank."""
    mask = Image.new("L", size)
    draw = ImageDraw.Draw(mask)
    for label, tank in enumerate(tanks.values(), start=1):
        draw.polygon(tank["outline"], fill=label)
    return np.array(mask)


def read_values(path):
    """Read a `tank,value` CSV into {tank: value}."""
    values = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            tank = row["tank"].strip()
            if tank in values:
                raise ValueError(f"Duplicate tank in {path}: {tank}")
            values[tank] = float(row["value"])
    return values


def draw_label(ax, name, value, tank):
    """Bold tank name above its value; a leader line joins labels placed outside their tank."""
    x, y = tank["label"]
    leader = None
    if not Outline(tank["outline"]).contains_point((x, y)):
        leader = {"arrowstyle": "-", "color": "#333333", "lw": 0.6, "shrinkB": 0}
    tank_center = np.mean(tank["outline"], axis=0)
    ax.annotate(name, tank_center, (x, y), arrowprops=leader, **LABEL_STYLE, weight="bold", fontsize=6.5, va="bottom")
    ax.annotate(f"{value:g}", (x, y), (0, -2), textcoords="offset points", **LABEL_STYLE, fontsize=6, va="top")


def plot_heatmap(values, title="", cmap="viridis", vmin=None, vmax=None, labels=True, tanks_path=TANKS):
    """Draw tank values as a heatmap over the blank map."""
    tanks = load_tanks(tanks_path)
    unknown = sorted(set(values) - set(tanks))
    if unknown:
        raise ValueError(f"Unknown tanks {unknown}; valid names: {list(tanks)}")
    vrange = (min(values.values()) if vmin is None else vmin, max(values.values()) if vmax is None else vmax)
    norm = Normalize(*vrange)
    cmap = plt.get_cmap(cmap)

    fig, ax = plt.subplots(figsize=(10, 10))
    ax.imshow(MAP)
    # Shadows go down first so no shadow falls on a neighboring tank.
    for name in values:
        ax.add_patch(Polygon(np.add(tanks[name]["outline"], SHADOW_OFFSET), fc="black", alpha=0.3, lw=0))
    for name, value in values.items():
        ax.add_patch(Polygon(tanks[name]["outline"], fc=cmap(norm(value)), ec="#333333", lw=0.8, joinstyle="miter"))
    if labels:
        for name, value in values.items():
            draw_label(ax, name, value, tanks[name])
    fig.colorbar(plt.cm.ScalarMappable(norm, cmap), ax=ax, shrink=0.7)
    ax.set_title(title)
    ax.axis("off")
    return fig


def main():
    parser = argparse.ArgumentParser(description="Render a tank,value CSV as a heatmap on the Birch Aquarium map.")
    parser.add_argument("csv", help="CSV with columns: tank,value")
    parser.add_argument("-o", "--output", default="heatmap.png")
    parser.add_argument("--title", default="")
    parser.add_argument("--cmap", default="viridis")
    parser.add_argument("--vmin", type=float)
    parser.add_argument("--vmax", type=float)
    parser.add_argument("--no-labels", action="store_true")
    args = parser.parse_args()

    values = read_values(args.csv)
    fig = plot_heatmap(values, args.title, args.cmap, args.vmin, args.vmax, not args.no_labels)
    fig.savefig(args.output, dpi=300, bbox_inches="tight")
    print(f"Wrote {args.output}")
