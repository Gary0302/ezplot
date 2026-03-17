"""
ez.plot() — main entry point.
Parses data input and dispatches to the correct chart renderer.
"""
from __future__ import annotations
from typing import Optional, Union, List, Dict
from .chart import Chart

CHART_TYPES = ("line", "bar", "scatter", "area")


def _resolve_xy(data=None, x=None, y=None):
    """
    Normalize all input forms into (x_vals, series) where:
      series = [{"label": str, "values": list}, ...]

    Accepted forms:
      plot(df, x="col", y="col")               → single series
      plot(df, x="col", y=["col1","col2"])      → multi series, label = col name
      plot({"a":[..],"b":[..]}, x="a", y="b")  → single series
      plot(x=[..], y=[..])                      → single series
      plot(x=[..], y={"Label": [..], ...})      → multi series
    """
    def wrap_single(x_list, y_list, label=""):
        return list(x_list), [{"label": label, "values": list(y_list)}]

    if data is not None:
        # ── DataFrame ──────────────────────────────────────────────────
        try:
            import pandas as pd
            if isinstance(data, pd.DataFrame):
                if x is None or y is None:
                    raise ValueError("DataFrame requires x and y.")
                x_vals = list(data[x])
                if isinstance(y, list):
                    series = [{"label": col, "values": list(data[col])} for col in y]
                    return x_vals, series
                else:
                    return wrap_single(x_vals, data[y], label=y)
        except ImportError:
            pass

        # ── dict ───────────────────────────────────────────────────────
        if isinstance(data, dict):
            if x is None or y is None:
                raise ValueError("dict data requires x and y keys.")
            x_vals = list(data[x])
            if isinstance(y, list):
                series = [{"label": col, "values": list(data[col])} for col in y]
                return x_vals, series
            return wrap_single(x_vals, data[y], label=str(y))

        raise TypeError(f"Unsupported data type: {type(data)}")

    # ── Direct arrays ──────────────────────────────────────────────────
    if x is not None and y is not None:
        if isinstance(y, dict):
            # y = {"Label": [...], "Label2": [...]}
            series = [{"label": k, "values": list(v)} for k, v in y.items()]
            return list(x), series
        return wrap_single(x, y)

    raise ValueError("Provide either data+x+y, or x= and y= directly.")


def plot(
    data=None,
    *,
    x=None,
    y=None,
    type: str = "line",
    title: str = "",
    x_label: str = "",
    y_label: str = "",
    color: Optional[str] = None,
    colors: Optional[List[str]] = None,
    width: int = 600,
    height: int = 380,
    theme: str = "light",
) -> Chart:
    """
    Create a chart.

    Parameters
    ----------
    data : DataFrame | dict | None
    x : str | list
    y : str | list | List[str] | dict
        Single series: list of values or column name.
        Multi series:  list of column names (DataFrame/dict) or
                       dict of {"Label": [values]} (direct arrays).
    type : "line" | "bar" | "scatter" | "area"
    title : str  — supports any Unicode/CJK
    x_label, y_label : str
    color : str   — single color hex (single series)
    colors : list — list of hex colors (multi series)
    width, height : int
    theme : "light" | "dark"
    """
    if type not in CHART_TYPES:
        raise ValueError(f"type must be one of {CHART_TYPES}, got {type!r}")

    x_vals, series = _resolve_xy(data, x, y)

    kwargs = dict(width=width, height=height, title=title,
                  x_label=x_label, y_label=y_label,
                  color=color, colors=colors, theme=theme)

    if type == "line":
        from .charts.line import render_line
        return render_line(x_vals, series, **kwargs)
    elif type == "bar":
        from .charts.bar import render_bar
        return render_bar(x_vals, series, **kwargs)
    elif type == "scatter":
        from .charts.scatter import render_scatter
        return render_scatter(x_vals, series, **kwargs)
    elif type == "area":
        from .charts.area import render_area
        return render_area(x_vals, series, **kwargs)
