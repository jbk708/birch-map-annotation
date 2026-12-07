"""Tank masks and heatmaps on the Birch Aquarium map.

Tank outlines live in data/tanks.json as polygons in map_blank.png pixel coordinates.
"""

import argparse
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import Normalize
from PIL import Image, ImageDraw

DATA = Path(__file__).resolve().parents[2] / "data"
TANKS = DATA / "tanks.json"
MAP = Image.open(DATA / "map_blank.png").convert("RGB")


def load_tanks(path=TANKS):
    """Read tank polygons: {name: [(x, y), ...]}."""
    return {name: [tuple(p) for p in poly] for name, poly in json.loads(Path(path).read_text()).items()}


def build_mask(tanks, size):
    """Rasterize tanks into a label image: 0 is background, i + 1 is the i-th tank."""
    mask = Image.new("L", size)
    draw = ImageDraw.Draw(mask)
    for label, poly in enumerate(tanks.values(), start=1):
        draw.polygon(poly, fill=label)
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


def color_overlay(mask, names, values, cmap, vrange):
    """RGBA image coloring each tank with a value; everything else transparent."""
    colors = plt.get_cmap(cmap)(Normalize(*vrange)([values.get(n, np.nan) for n in names]))
    colors[[n not in values for n in names]] = 0
    lut = np.vstack([np.zeros((1, 4)), colors])
    return lut[mask]


def plot_heatmap(values, title="", cmap="viridis", vmin=None, vmax=None, labels=True, tanks_path=TANKS):
    """Draw tank values as a heatmap over the blank map."""
    tanks = load_tanks(tanks_path)
    unknown = sorted(set(values) - set(tanks))
    if unknown:
        raise ValueError(f"Unknown tanks {unknown}; valid names: {list(tanks)}")
    vrange = (min(values.values()) if vmin is None else vmin, max(values.values()) if vmax is None else vmax)
    mask = build_mask(tanks, MAP.size)

    fig, ax = plt.subplots(figsize=(10, 10))
    ax.imshow(MAP)
    ax.imshow(color_overlay(mask, list(tanks), values, cmap, vrange), alpha=0.85)
    if labels:
        for name, value in values.items():
            x, y = np.mean(tanks[name], axis=0)
            ax.text(x, y, f"{name}\n{value:g}", ha="center", va="center", fontsize=6)
    fig.colorbar(plt.cm.ScalarMappable(Normalize(*vrange), cmap), ax=ax, shrink=0.7)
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
    fig.savefig(args.output, dpi=200, bbox_inches="tight")
    print(f"Wrote {args.output}")
