# ezplot

Simple, beautiful charts with multilingual support. SVG-native.

```bash
pip install ezplot
pip install ezplot[png]      # PNG export
pip install ezplot[all]      # PNG + pandas
```

## Quick Start

```python
import ezplot as ez

# Direct arrays
a = ez.plot(x=[1,2,3,4,5], y=[10,25,18,40,33], type="line", title="My Chart")

# Dict input
b = ez.plot({"month": ["Jan","Feb","Mar"], "sales": [120,85,200]},
            x="month", y="sales", type="bar")

# DataFrame
import pandas as pd
df = pd.DataFrame({"date": [2020,2021,2022], "rev": [100,140,180]})
c = ez.plot(df, x="date", y="rev", type="line")

ez.show(a)               # display
ez.show(a, b)            # side by side
ez.show(a, b, format="v") # stacked

a.save("chart.svg")
a.save("chart.png")      # requires ezplot[png]
```

## Multi-series (overlay)

```python
ez.plot(
    x=[2020, 2021, 2022, 2023],
    y={"Revenue": [100,140,130,180], "Cost": [80,95,110,120]},
    type="line",
    title="Revenue vs Cost",
)

# DataFrame: pass list of column names
ez.plot(df, x="date", y=["revenue", "cost"], type="line")
```

## Dark mode

```python
ez.plot(x=[...], y=[...], type="line", theme="dark")
```

## Chart types

| type | description |
|---|---|
| `"line"` | Line chart |
| `"bar"` | Bar chart (grouped for multi-series) |
| `"scatter"` | Scatter plot |
| `"area"` | Area chart (line with fill) |

## Why ezplot?

- **Multilingual by default** — CJK, Arabic, Cyrillic titles/labels work out of the box (SVG renders via system fonts)
- **Zero system dependencies** — pure Python + optional `resvg-py` wheel for PNG
- **Clean API** — one function, sensible defaults
- **Jupyter native** — `_repr_svg_()` for inline display
- **Light & dark themes**
- **Intersection markers** — multi-series lines show crossing points automatically

## License

MIT
