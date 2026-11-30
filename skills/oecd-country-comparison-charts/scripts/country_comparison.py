"""Compare two groups across countries: bars, points, flags and averages.

Copy this file next to the script of the chart, and import
`plot_country_comparison`. The reasons for each choice are in SKILL.md.

Run it directly to draw two examples with made-up data:

    python country_comparison.py <output folder>

Needs `matplotlib`, `numpy`, `pillow`, `polars`, and the OECD packages
`oecdplots` (template) and `oecdutils` (flags).
"""

# Imports ---------------------------------------------------------------------
import sys
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import polars as pl
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import Patch
from matplotlib.transforms import offset_copy
from oecdplots.base import base_plot, fit_figure
from PIL import Image

# Settings --------------------------------------------------------------------
## Colours: see "Colours" in SKILL.md before changing them.
BAR_COLOUR = "#AECCDB"
POINT_COLOUR = "#1F76AA"
FOCUS_COLOUR = "#2D3E8B"
AVERAGE_COLOUR = "#B5B5B5"
REFERENCE_COLOUR = "#7F7F7F"

## Sizes, in points unless stated. They fit about 30 countries in a chart of
## width "1" (18.6 cm).
FONT_SIZE = 12
VALUE_FONT_SIZE = 9
CODE_FONT_SIZE = 7
POINT_SIZE = 60  # square points
FLAG_ZOOM = 0.13  # flags are 100 px: 13 points across
FLAG_OFFSET = 10  # from the axis to the centre of the flag
CODE_OFFSET = 25  # from the axis to the centre of the code
CALLOUT_OFFSET = 12  # from the highest value nearby to the box

## Positions: countries are 1 apart.
BAR_WIDTH = 0.72
AVERAGE_GAP = 0.6  # extra space between the countries and the averages
AVERAGE_SPACING = 1.4  # averages are further apart, as "OECD" is a long code
CALLOUT_REACH = 3  # the box is above all values at this distance or less
EDGE_DISTANCE = 1.5  # closer to an edge than this, the box is moved inwards
HEADROOM = 0.25  # room for the box, as a share of the range of the data

AVERAGE_LABELS = {"EU27": "EU"}  # codes that are not shown as they are


@dataclass(frozen=True)
class Comparison:
    """What to plot, and its labels.

    Pattern: immutable record (frozen dataclass).

    Attributes:
        bar_column: Column of the main group. It sorts the countries.
        point_column: Column of the group it is compared with.
        bar_label: Legend of the bars, with the definition of the group.
        point_label: Legend of the points, with the definition of the group.
        bar_short: Short name of the bars, for the box.
        point_short: Short name of the points, for the box.
        y_label: Title of the axis, with the unit.
        baseline: Where bars start: 0, or the reference of an index (100).
        value_format: Format of the values in the box.
    """

    bar_column: str
    point_column: str
    bar_label: str
    point_label: str
    bar_short: str
    point_short: str
    y_label: str
    baseline: float = 0
    value_format: str = "{:.1f}"


# Data ------------------------------------------------------------------------
def check_data(
    data: pl.DataFrame, comparison: Comparison, focus: str
) -> None:
    """Check that the data can be plotted.

    Args:
        data: One row per country or average, with `iso3`.
        comparison: What to plot.
        focus: Code of the highlighted country.

    Raises:
        ValueError: If a code is repeated, the focus country is missing, or a
            value is missing.
    """
    repeated = data.filter(pl.col("iso3").is_duplicated())["iso3"].unique()
    if len(repeated) > 0:
        raise ValueError(f"Expected one row per code, repeated: {[*repeated]}")
    if focus not in data["iso3"]:
        raise ValueError(f"The focus country {focus} is not in the data")
    for column in (comparison.bar_column, comparison.point_column):
        is_valid = pl.col(column).is_finite().fill_null(value=False)
        missing = data.filter(~is_valid)["iso3"].to_list()
        if missing:
            raise ValueError(
                f"{column}: no value for {missing}. Remove these countries "
                "and list them in the note"
            )


def add_positions(
    data: pl.DataFrame, averages: list[str], sort_column: str
) -> pl.DataFrame:
    """Sort the countries, put the averages last, and add their positions.

    Args:
        data: One row per country or average, with `iso3`.
        averages: Codes of the averages, in plotting order.
        sort_column: Column that sorts the countries, in ascending order.

    Returns:
        The sorted rows, with `position` (x axis) and `is_average`.

    Raises:
        ValueError: If an average is not in the data.
    """
    missing = [code for code in averages if code not in data["iso3"]]
    if missing:
        raise ValueError(f"Averages that are not in the data: {missing}")
    is_average = pl.col("iso3").is_in(averages)
    countries = data.filter(~is_average).sort(sort_column, "iso3")
    average_rows = [data.filter(pl.col("iso3") == code) for code in averages]
    first_average = countries.height + AVERAGE_GAP
    positions = [float(index) for index in range(countries.height)] + [
        first_average + index * AVERAGE_SPACING
        for index in range(len(averages))
    ]
    return pl.concat([countries, *average_rows]).with_columns(
        pl.Series("position", positions, dtype=pl.Float64),
        is_average.alias("is_average"),
    )


# Chart -----------------------------------------------------------------------
def draw_values(
    ax: Axes, rows: pl.DataFrame, comparison: Comparison, focus: str
) -> None:
    """Draw the bars and the points.

    Args:
        ax: Axes to draw on.
        rows: Output of `add_positions`.
        comparison: What to plot.
        focus: Code of the highlighted country.
    """
    colours = rows.select(
        pl.when(pl.col("is_average"))
        .then(pl.lit(AVERAGE_COLOUR))
        .when(pl.col("iso3") == focus)
        .then(pl.lit(FOCUS_COLOUR))
        .otherwise(pl.lit(BAR_COLOUR))
    ).to_series()
    ax.bar(
        rows["position"].to_list(),
        (rows[comparison.bar_column] - comparison.baseline).to_list(),
        bottom=comparison.baseline,
        color=colours.to_list(),
        width=BAR_WIDTH,
        zorder=2,
    )
    ax.scatter(
        rows["position"].to_list(),
        rows[comparison.point_column].to_list(),
        s=POINT_SIZE,
        color=POINT_COLOUR,
        edgecolors="#FFFFFF",  # separates the point from its bar
        linewidths=0.75,
        zorder=3,
        clip_on=False,  # otherwise, the axis cuts the points near 0
    )
    if comparison.baseline != 0:
        ax.axhline(
            comparison.baseline,
            color=REFERENCE_COLOUR,
            linestyle="--",
            linewidth=0.75,
            zorder=2.5,
        )


def set_limits(
    ax: Axes, rows: pl.DataFrame, comparison: Comparison
) -> None:
    """Set the limits of the axes, with room for the box.

    The y axis always includes the baseline, so bars are never cut.

    Args:
        ax: Axes to change.
        rows: Output of `add_positions`.
        comparison: What to plot.
    """
    values = pl.concat(
        [
            rows[comparison.bar_column].cast(pl.Float64),
            rows[comparison.point_column].cast(pl.Float64).alias(
                comparison.bar_column
            ),
        ]
    )
    lowest = min(values.min(), comparison.baseline)
    highest = max(values.max(), comparison.baseline)
    margin = (highest - lowest) * HEADROOM
    has_values_below = lowest < comparison.baseline
    bottom = lowest - margin / 4 if has_values_below else lowest
    ax.set_ylim(bottom, highest + margin)
    ax.set_xlim(-0.6, rows["position"].max() + 0.8)


def add_countries(ax: Axes, rows: pl.DataFrame, focus: str) -> None:
    """Show each country with its flag and ISO3 code, below the axis.

    The code is needed too: some flags are hard to tell apart when small.

    Args:
        ax: Axes with the bars.
        rows: Output of `add_positions`.
        focus: Code of the highlighted country, in bold.
    """
    flags = files("oecdutils") / "flags" / "round"
    transform = ax.get_xaxis_transform()  # x in data, y in axes fraction
    for iso3, position in rows.select("iso3", "position").iter_rows():
        with (flags / f"{iso3}.png").open("rb") as file:
            flag = np.asarray(Image.open(file).convert("RGBA"))
        ax.add_artist(
            AnnotationBbox(
                OffsetImage(flag, zoom=FLAG_ZOOM),
                xy=(position, 0),
                xycoords=transform,
                xybox=(0, -FLAG_OFFSET),
                boxcoords="offset points",
                frameon=False,
                annotation_clip=False,
            )
        )
        ax.annotate(
            AVERAGE_LABELS.get(iso3, iso3),
            xy=(position, 0),
            xycoords=transform,
            xytext=(0, -CODE_OFFSET),
            textcoords="offset points",
            ha="center",
            va="center",
            fontsize=CODE_FONT_SIZE,
            fontweight="bold" if iso3 == focus else "normal",
            annotation_clip=False,
        )
    ax.set_xticks(rows["position"].to_list())
    ax.tick_params(axis="x", length=0, labelbottom=False)


def get_callout_alignment(ax: Axes, position: float) -> tuple[str, float]:
    """Choose the side of the box that is above the focus country.

    Near an edge, a centred box would cover the labels of the y axis or
    leave the plot.

    Args:
        ax: Axes with their final limits.
        position: Position of the focus country.

    Returns:
        The horizontal alignment of the text, and where the line starts
        (0 is the left of the text, and 1 the right).
    """
    left, right = ax.get_xlim()
    if position - left < EDGE_DISTANCE:
        return "left", 0.0
    if right - position < EDGE_DISTANCE:
        return "right", 1.0
    return "center", 0.5


def add_callout(
    ax: Axes, rows: pl.DataFrame, comparison: Comparison, focus: str
) -> None:
    """Write the two values of the focus country in a box.

    The box is above the values of the nearby countries, so that it does not
    hide them. A line links it to the focus country.

    Args:
        ax: Axes with the bars, with their final limits.
        rows: Output of `add_positions`.
        comparison: What to plot.
        focus: Code of the highlighted country.
    """
    columns = [comparison.bar_column, comparison.point_column]
    row = rows.row(by_predicate=pl.col("iso3") == focus, named=True)
    distance = (pl.col("position") - row["position"]).abs()
    nearby = rows.filter(distance <= CALLOUT_REACH)
    top_nearby = max(
        comparison.baseline, *(nearby[column].max() for column in columns)
    )
    top_focus = max(comparison.baseline, *(row[column] for column in columns))
    alignment, line_start = get_callout_alignment(
        ax=ax, position=row["position"]
    )
    # Data coordinates, moved up by a number of points.
    above_nearby = offset_copy(
        ax.transData, fig=ax.figure, y=CALLOUT_OFFSET, units="points"
    )
    bar_value, point_value = (
        comparison.value_format.format(row[column]) for column in columns
    )
    ax.annotate(
        f"{comparison.bar_short}: {bar_value}\n"
        f"{comparison.point_short}: {point_value}",
        xy=(row["position"], top_focus),
        xytext=(row["position"], top_nearby),
        textcoords=above_nearby,
        ha=alignment,
        va="bottom",
        fontsize=VALUE_FONT_SIZE,
        color=FOCUS_COLOUR,
        arrowprops={
            "arrowstyle": "-",
            "relpos": (line_start, 0),
            "color": FOCUS_COLOUR,
            "linewidth": 0.75,
            "shrinkA": 0,
            "shrinkB": POINT_SIZE**0.5 / 2,  # stops at the edge of a point
        },
        bbox={
            "boxstyle": "round,pad=0.3",
            "facecolor": "#FFFFFF",
            "edgecolor": FOCUS_COLOUR,
            "linewidth": 0.75,
        },
        zorder=4,
    )


def add_legend(ax: Axes, comparison: Comparison) -> None:
    """Add the legend above the plot, where it cannot hide any value.

    Args:
        ax: Axes with the bars.
        comparison: What to plot.
    """
    point = Line2D(
        [],
        [],
        marker="o",
        linestyle="",
        markersize=POINT_SIZE**0.5,
        markerfacecolor=POINT_COLOUR,
        markeredgecolor="#FFFFFF",
        label=comparison.point_label,
    )
    ax.legend(
        handles=[Patch(color=BAR_COLOUR, label=comparison.bar_label), point],
        loc="lower left",
        bbox_to_anchor=(0, 1),
        ncol=2,
        frameon=False,
        handletextpad=0.3,
        borderaxespad=0.2,
    )


def plot_country_comparison(
    data: pl.DataFrame,
    comparison: Comparison,
    focus: str,
    averages: list[str],
) -> Figure:
    """Plot two groups by country, with one highlighted country.

    The title, notes and source go in the slide or report, not in the image.

    Args:
        data: One row per country and average, with `iso3` and both columns.
            Calculate the averages first, and say how in the note.
        comparison: What to plot.
        focus: ISO3 code of the highlighted country.
        averages: Codes of the averages in `data`, such as "OECD" or "EU27".

    Returns:
        The finished figure.
    """
    check_data(data=data, comparison=comparison, focus=focus)
    rows = add_positions(
        data=data, averages=averages, sort_column=comparison.bar_column
    )
    plt.rcParams["svg.fonttype"] = "path"  # same look without the font
    plt.rcParams["font.size"] = FONT_SIZE  # oecdplots sets 7.5 on import
    fig, ax = base_plot(width="1", height="1/2", style="report")
    ax.grid(visible=False, axis="x")
    draw_values(ax=ax, rows=rows, comparison=comparison, focus=focus)
    set_limits(ax=ax, rows=rows, comparison=comparison)
    if averages:
        # Centre of the space between the last country and the first average.
        n_countries = rows.height - len(averages)
        divider = n_countries - 0.5 + AVERAGE_GAP / 2
        ax.axvline(divider, color="#FFFFFF", linewidth=2.5, zorder=1)
    add_countries(ax=ax, rows=rows, focus=focus)
    add_callout(ax=ax, rows=rows, comparison=comparison, focus=focus)
    add_legend(ax=ax, comparison=comparison)
    ax.set_ylabel(comparison.y_label)
    fit_figure(fig)
    return fig


# Examples --------------------------------------------------------------------
def make_example(low: float, high: float, gap: float) -> pl.DataFrame:
    """Make up values for 30 countries and two averages.

    Args:
        low: Lowest value of the bars.
        high: Highest value of the bars.
        gap: Largest difference between a bar and its point.

    Returns:
        Made-up data for `plot_country_comparison`.
    """
    codes = (
        "AUT BEL BGR CAN CHE CHL COL CZE DEU ESP EST FIN FRA GBR GRC HRV HUN "
        "ITA JPN KOR LTU LVA MEX NLD NZL POL PRT ROU SVK SWE"
    ).split()
    random = np.random.default_rng(seed=1)  # same example in each run
    bars = random.uniform(low, high, size=len(codes))
    points = bars + random.uniform(-gap / 4, gap, size=len(codes))
    countries = pl.DataFrame({"iso3": codes, "bar": bars, "point": points})
    means = countries.select(pl.col("bar", "point").mean())
    averages = [
        means.select(pl.lit(code).alias("iso3"), "bar", "point")
        for code in ("OECD", "EU27")
    ]
    return pl.concat([countries, *averages])


def main() -> None:
    """Draw a chart of a rate, and one of an index around 100."""
    output_dir = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    output_dir.mkdir(parents=True, exist_ok=True)
    labels = {
        "bar_column": "bar",
        "point_column": "point",
        "bar_label": "Small cities (50k-250k)",
        "point_label": "Large cities (>250k)",
        "bar_short": "Small",
        "point_short": "Large",
    }
    rate = Comparison(**labels, y_label="Made-up rate per 100 000 inhabitants")
    index = Comparison(
        **labels,
        y_label="Made-up index, country = 100",
        baseline=100,
        value_format="{:.0f}",
    )
    examples = [
        ("example_rate", rate, make_example(low=2, high=40, gap=10)),
        ("example_index", index, make_example(low=80, high=110, gap=30)),
    ]
    for name, comparison, data in examples:
        fig = plot_country_comparison(
            data=data,
            comparison=comparison,
            focus="FRA",
            averages=["OECD", "EU27"],
        )
        fig.savefig(output_dir / f"{name}.png", dpi=300)
        print(f"Saved {output_dir / name}.png")


if __name__ == "__main__":
    main()
