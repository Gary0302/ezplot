"""Area chart — line with fill."""
from .line import render_line
from ..chart import Chart


def render_area(x_vals, series, *, width=600, height=380,
                title="", x_label="", y_label="",
                color=None, colors=None, theme="light") -> Chart:
    return render_line(x_vals, series, width=width, height=height,
                       title=title, x_label=x_label, y_label=y_label,
                       color=color, colors=colors, fill=True, theme=theme)
