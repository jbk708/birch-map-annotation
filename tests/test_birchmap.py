import numpy as np
import pytest

from birchmap import (
    MAP,
    build_mask,
    load_tanks,
    plot_heatmap,
    read_values,
)

SQUARES = {
    "a": {"label": (2, 2), "outline": [(0, 0), (4, 0), (4, 4), (0, 4)]},
    "b": {"label": (7, 7), "outline": [(6, 6), (9, 6), (9, 9), (6, 9)]},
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


def test_shipped_labels_are_on_the_map():
    for tank in load_tanks().values():
        x, y = tank["label"]
        assert 0 <= x < MAP.width and 0 <= y < MAP.height


def test_plot_heatmap_rejects_unknown_tank():
    with pytest.raises(ValueError, match="Atlantis"):
        plot_heatmap({"Atlantis": 1.0})


def test_plot_heatmap_returns_figure():
    fig = plot_heatmap({"1": 1.0, "Coral Reef": 5.0}, title="t")
    assert fig.axes[0].get_title() == "t"
