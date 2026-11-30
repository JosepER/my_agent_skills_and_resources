---
name: oecd-country-comparison-charts
description: Design and code for slide charts that compare two groups across many countries (e.g. small and large cities, men and women, two years) with one highlighted country and OECD or EU averages - bars for the main group, points for the other, round flags with ISO3 codes, a box with the highlighted country's values, and averages set apart. Use when making, restyling or reviewing a chart with one or two values per country for about 10 to 35 countries, especially when country names are tiny, rotated or overlapping, when one country is the focus, or when a lollipop or dot plot by country is hard to read. Includes a tested matplotlib script based on oecdplots and oecdutils.
---

# Country comparison charts with a focus country

A chart design for slides. The audience should see in a few seconds where the
focus country stands, how its two groups compare, and how it compares with
the averages.

Other skills cover the rest:
- `oecd-plots`: the `oecdplots` package (template, sizes, other charts).
- `oecd-utils`: country groups and other lookups, not chart design.
- `oecd-chart-design-aesthetics`: the official design system and the wording
  rules. This design departs from it: see "Departures" below.

## Before plotting: agree on the method

The method can change the message more than the design. **Ask the user**
before calculating, with options, and say how the results would change:

- **How to combine units** (e.g. cities) into a country value. For a rate:
  - *Mean of the rates*: each unit counts the same ("the typical city").
  - *Ratio of totals*: sum the numerators, sum the denominators, then divide.
    Large units count more ("the whole population of these cities").

  These can be very different when units vary a lot in size. If one very
  large city has a low rate, it lowers the ratio of totals much more than the
  mean of the rates. The order of the two groups can even change.
- **How to calculate the averages**: mean of the countries, mean of all the
  units, or ratio of totals. Also ask which countries to include.
- **Definitions**: groups and thresholds, year, data source, and what to do
  with missing or non-comparable countries.

If colleagues have published the same indicator, compare the method, source
and definitions before comparing the numbers. To find the cause of a
difference, apply their formula to your data: what is left comes from the
data.

Write the method in the script's docstring and give the user a line for the
slide note. Also list the countries that are left out, and why. Check for
countries lost in a join or a filter: they disappear without an error.

## The design

| Part | Rule | Why |
|---|---|---|
| Main group | Bars, which also sort the countries (ascending) | Only one ranking to read |
| Other group | Points on the same position as the bars, with a white outline | The gap is easy to see, and points stay visible on top of bars |
| Countries | Round flag, with the ISO3 code below | Fits about 30 countries without rotated names. Some flags are hard to tell apart when small, so keep the codes |
| Focus country | Dark bar, bold code, and a box with both values | It can be found and read without using the axis |
| Other values | Not written | They would compete with the focus country |
| Averages | Grey bars at the end, after a white line and a gap | They are not part of the ranking |
| Legend | One row above the plot, with the definition of each group: "Small cities (50k-250k)" | It cannot hide data, and needs no note |
| y axis | Title with the full unit: "Municipalities per 100 000 inhabitants" | Without "per 100 000 inhabitants", a rate looks like a count |
| Reference | Thin dashed line, only if it has a meaning (such as 100 in an index) | Other lines add clutter |
| Shape | Wide and short (`width="1"`, `height="1/2"`) | Leaves room on the slide for the title and text |

The title, notes and source go in the slide, not in the image.

### Colours

- **Use the same colour for the same group in all the charts of a
  presentation.** Before choosing colours, check the other charts. If small
  cities are light in one chart and dark in the next, people will read the
  second one the wrong way round.
- Use dark colours for what matters, and grey only for averages and
  reference lines.
- The focus colour replaces the bar colour, so the legend does not show it.
  The bold code and the box make it clear.

### When to use another chart

- **More than about 35 countries:** codes overlap. Use horizontal bars with
  names, or fewer countries. Do not make the text smaller.
- **Three groups or more:** use dots joined by a line, or small multiples.
- **The distribution within countries matters:** show one point per unit.
- **Most values are close to 0 and a few are very high:** the gaps between
  the low ones cannot be seen. Tell the user, and suggest a table or a second
  chart of those countries. Do not use a log axis with bars.

## Mistakes to avoid

- **Bars on a cut axis.** The length of a bar is its value, so bars must
  start at 0. For an index, start them at the reference (`baseline=100`), so
  they show the distance from it. If neither works, use points instead of
  bars.
- **The box hides other countries.** Put it above the highest value nearby,
  not just above the focus country, and link it with a line.
- **The codes of the averages touch the last country.** "OECD" is longer than
  an ISO3 code: leave more space around it.
- **Points near 0 are cut by the axis.** Use `clip_on=False`.
- **A point hides a bar of almost the same value.** This cannot be avoided in
  some countries: mention it if it affects the message.
- **The documentation does not match the chart**, for example if it says that
  the averages are labelled when they are not.

## Code

`scripts/country_comparison.py` draws this chart and avoids the mistakes
above. Copy it next to the user's script, and change the colours if other
charts in the project use different ones.

```python
from country_comparison import Comparison, plot_country_comparison

comparison = Comparison(
    bar_column="rate_small",
    point_column="rate_large",
    bar_label="Small cities (50k-250k)",
    point_label="Large cities (>250k)",
    bar_short="Small",
    point_short="Large",
    y_label="Municipalities per 100 000 inhabitants",
)
fig = plot_country_comparison(
    data=data,  # Polars: iso3, rate_small, rate_large
    comparison=comparison,
    focus="FRA",
    averages=["OECD", "EU27"],  # rows of data, already calculated
)
fig.savefig("chart.png", dpi=300)
```

- The script does not calculate the averages, because the user has to choose
  how (see above). Add them as rows, with the codes `OECD` and `EU27`.
- It stops with an error if a value is missing, a code is repeated, or the
  focus country or an average is not in the data.
- For an index, use `baseline=100` and `value_format="{:.0f}"`.
- It needs `matplotlib`, `numpy`, `pillow`, `polars`, `oecdplots` and
  `oecdutils`. The last two are internal OECD packages: use the same source
  and version as the rest of the project.
- Run `python country_comparison.py <folder>` in that environment to draw two
  examples with made-up data.

### Package tips

Checked in November 2026 with `oecdplots` 0.2 and `oecdutils` 0.1. Check them
again if the versions are different.

- `oecdutils/flags/round/` has 100 px PNG flags, including `OECD.png` and
  `EU27.png`. There is no need to convert the SVG files with `cairosvg`, which
  also needs the Cairo library.
- `oecdutils.countries["SVK"].name` is the OECD name, and
  `oecdutils.countries.groups["OECD"].iso3` the members of a group (also
  `"EU27"`).
- `oecdplots.load_flags.add_flags_axis` adds flags without codes. This is
  enough for a few countries with flags that are easy to recognise.
- Importing `oecdplots` sets the font size to 7.5: set `font.size` after the
  import. Use `fit_figure(fig)` at the end.

## Departures from OECD style

Tell the user about the ones that apply, as `oecd-chart-design-aesthetics`
asks:

- **ISO3 codes instead of names.** The style guide generally avoids them. If
  space requires them, the slides or report need a key to the codes.
- **Text smaller than in the design system.** Codes are 7 pt and the values in
  the box 9 pt. Check that they can be read at the size of the slide. If not,
  use fewer countries.
- **Grey averages and a dark blue focus country.** The design system uses
  Ocean (`#48A7FF`) for the OECD and Cyan (`#45DEFF`) for the focus country.
- **Averages at the end.** The design system sorts the OECD with the
  countries.
- **Template of `oecdplots`** (Arial Narrow, grey background, white
  gridlines), instead of Noto Sans and `#C2CBD6` gridlines.
- **No title or source in the image.** The design system includes them in
  presentations. Add them to the slide, with any territorial footnotes that
  are required (such as for Israel).

## Before finishing

Look at the exported image, not only the code:

- [ ] The user chose the method, and the script and the note explain it.
- [ ] The number of countries is as expected, and the note lists those left
      out.
- [ ] The y axis has the full unit, and bars start at 0 or at the reference.
- [ ] Each group has the same colour as in the other charts.
- [ ] Nothing overlaps: the box, points, flags, codes and legend.
- [ ] The values in the box are the same as in the data.
- [ ] The reply lists the departures from OECD style.
