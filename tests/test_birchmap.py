import numpy as np
import pytest

from birchmap import (
    MAP,
    build_mask,
    color_overlay,
    load_tanks,
    plot_heatmap,
    read_values,
)

SQUARES = {
    "a": [(0, 0), (4, 0), (4, 4), (0, 4)],
    "b": [(6, 6), (9, 6), (9, 9), (6, 9)],
}


def test_build_mask_labels_each_tank_by_order():
    mask = build_mask(SQUARES, (10, 10))
    assert mask[2, 2] == 1
    assert mask[7, 7] == 2
    assert mask[5, 5] == 0


def test_every_shipped_tank_is_visible_in_mask():
    tanks = load_tanks()
    mask = build_mask(tanks, MAP.size)
    labels = set(np.unique(mask)) - {0}
    assert labels == set(range(1, len(tanks) + 1))


def test_read_values(tmp_path):
    csv = tmp_path / "v.csv"
    csv.write_text("tank,value\n1,3.5\nCoral Reef,-2\n")
    assert read_values(csv) == {"1": 3.5, "Coral Reef": -2.0}


def test_read_values_rejects_duplicate_tank(tmp_path):
    csv = tmp_path / "v.csv"
    csv.write_text("tank,value\n1,3\n1,4\n")
    with pytest.raises(ValueError, match="1"):
        read_values(csv)


def test_color_overlay_colors_only_tanks_with_values():
    mask = build_mask(SQUARES, (10, 10))
    rgba = color_overlay(mask, list(SQUARES), {"a": 1.0}, "viridis", (0, 1))
    assert rgba[2, 2, 3] > 0
    assert rgba[7, 7, 3] == 0
    assert rgba[5, 5, 3] == 0


def test_plot_heatmap_rejects_unknown_tank():
    with pytest.raises(ValueError, match="Atlantis"):
        plot_heatmap({"Atlantis": 1.0})


def test_plot_heatmap_returns_figure():
    fig = plot_heatmap({"1": 1.0, "Coral Reef": 5.0}, title="t")
    assert fig.axes[0].get_title() == "t"
