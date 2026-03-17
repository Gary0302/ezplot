"""Scatter chart renderer — multi-series."""
from ..renderer.svg import SVGBuilder, draw_axes, draw_legend, PALETTE, get_theme
from ..utils.scale import linear_scale
from ..chart import Chart


def render_scatter(x_vals, series: list, *, width=600, height=380,
                   title="", x_label="", y_label="",
                   color=None, colors=None, theme="light") -> Chart:
    t = get_theme(theme)
    svg = SVGBuilder(width, height, theme)
    has_legend = len(series) > 1 or bool(series[0].get("label"))
    all_y = [v for s in series for v in s["values"]]

    px0, py0, px1, py1, _, _, x_min, x_max, y_min, y_max, _ = draw_axes(
        svg, x_vals, all_y, width=width, height=height,
        x_label=x_label, y_label=y_label, title=title,
        has_legend=has_legend,
    )

    def sx(v): return linear_scale(float(v), x_min, x_max, px0, px1)
    def sy(v): return linear_scale(float(v), y_min, y_max, py1, py0)

    palette = colors or ([color] if color else PALETTE)
    legend_series = []

    for i, s in enumerate(series):
        col = palette[i % len(palette)]
        for xv, yv in zip(x_vals, s["values"]):
            px = sx(float(xv))
            py = sy(float(yv))
            svg.add(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="5" '
                    f'fill="{col}" fill-opacity="0.7" stroke="{col}" stroke-width="1"/>')
        legend_series.append({"label": s.get("label", ""), "color": col})

    if has_legend:
        draw_legend(svg, legend_series, px1=px1, py0=py0, theme=t)

    return Chart(svg.build(), width, height, title)
