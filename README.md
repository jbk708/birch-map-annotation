# Birch Aquarium Map Heatmaps

Colors each tank on the Birch Aquarium map by a value you supply, such as temperature, salinity or a count.

![Water temperature heatmap](data/examples/temperature.png)

## Setup

Requires [uv](https://docs.astral.sh/uv/).

```sh
uv sync                 # install
uv run pytest           # test
uv run ruff check . && uv run ruff format --check .   # lint
```

## Make a heatmap

1. Write a CSV with a `tank` and a `value` column. Each tank may appear only once. Tanks you leave out stay uncolored.

   ```csv
   tank,value
   1,18.2
   Coral Reef,25.9
   Boreal Jewel 1,9.8
   ```

2. Render it:

   ```sh
   uv run birchmap data/examples/temperature.csv -o heatmap.png --title "Water temperature (°C)" --cmap coolwarm
   ```

   Options: `--cmap` takes any matplotlib colormap name. `--vmin` and `--vmax` fix the color scale. `--no-labels` hides the tank names and values.

### Examples

`data/examples/` holds each example's input CSV next to the image it produces. The values are made up. To regenerate the images:

```sh
uv run birchmap data/examples/temperature.csv -o data/examples/temperature.png --title "Water temperature (°C)" --cmap coolwarm
uv run birchmap data/examples/la_jolla_counts.csv -o data/examples/la_jolla_counts.png --title "Fish count, La Jolla system" --cmap viridis
uv run birchmap data/examples/temperature.csv -o data/examples/temperature_no_labels.png --title "Water temperature (°C), fixed 5–30 scale" --cmap magma --vmin 5 --vmax 30 --no-labels
```

`la_jolla_counts.csv` covers only some tanks, so the rest keep their normal map colors:

![La Jolla fish count heatmap](data/examples/la_jolla_counts.png)

With a fixed color scale and no labels:

![Temperature heatmap without labels](data/examples/temperature_no_labels.png)

A tank name that doesn't match is an error, and the message lists every valid name.

### Tank names

`1` `2` `3` `4` `5` `6` `7` `8` `9a` `9b` `9c` `15` `16` `17` `18` `19` (Kelp Tank) `22` `23` `24` `25` `29` `30`
`Skinks` `Mangrove` `Coral Reef` `Tropical Jewels` `Boreal Jewel 1` `Boreal Jewel 2` `Boreal Jewel 3`
`GPO Habitat` `Pier Piling` `Pier Cylinder` `Open Ocean`

## From Python

```python
from birchmap import MAP, build_mask, load_tanks, plot_heatmap

fig = plot_heatmap({"1": 18.2, "Coral Reef": 25.9}, title="Temp", cmap="coolwarm")
fig.savefig("heatmap.png")

tanks = load_tanks()
mask = build_mask(tanks, MAP.size)  # 2-D array: 0 = not a tank, i + 1 = list(tanks)[i]
```

## Data

- `data/map_blank.png`: the base map, with no labels.
- `data/map_annotated.png`: the labeled reference map, with the life-support system legend.
- `data/tanks.json`: one entry per tank, `{"name": {"label": [x, y], "outline": [[x, y], ...]}}`, in `map_blank.png` pixel coordinates. To fix or add a tank, edit its outline here. To move a label, edit its `label` point. A label placed outside its tank is joined to the tank by a leader line. Pixel `(x, y)` in `map_annotated.png` is `(x - 60, y - 77)` in `map_blank.png`.

Most outlines were traced by flood-filling the tank colors, then straightened and grown out to each tank's drawn border. These were drawn by hand and are approximate:
- `8` and `9a` share one band on the map with no visible boundary. They are split across the middle of the band.
- `Boreal Jewel 1`, `2` and `3` split their strip into equal thirds, numbered 1 to 3 from the end nearest 9c (top right) to the bottom left.
