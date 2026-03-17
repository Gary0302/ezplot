"""Line chart renderer — single and multi-series."""
from ..renderer.svg import (SVGBuilder, draw_axes, draw_legend, PALETTE, get_theme,
                             find_intersections, draw_intersections)
from ..utils.scale import linear_scale
from ..chart import Chart


def render_line(x_vals, series: list, *, width=600, height=380,
                title="", x_label="", y_label="",
                color=None, colors=None, fill=False, theme="light") -> Chart:
    t = get_theme(theme)
    svg = SVGBuilder(width, height, theme)

    has_legend = len(series) > 1 or bool(series[0].get("label"))
    all_y = [v for s in series for v in s["values"]]

    px0, py0, px1, py1, x_ticks, y_ticks, x_min, x_max, y_min, y_max, x_cat = draw_axes(
        svg, x_vals, all_y, width=width, height=height,
        x_label=x_label, y_label=y_label, title=title,
        has_legend=has_legend,
    )

    def sx(v): return linear_scale(float(v), x_min, x_max, px0, px1)
    def sy(v): return linear_scale(float(v), y_min, y_max, py1, py0)

    try:
        x_nums = [float(v) for v in x_vals]
    except (TypeError, ValueError):
        x_nums = list(range(len(x_vals)))

    palette = colors or ([color] if color else PALETTE)

    all_series_pts = []
    legend_series = []

    for i, s in enumerate(series):
        col = palette[i % len(palette)]
        pts = [(sx(xn), sy(float(yn))) for xn, yn in zip(x_nums, s["values"])]
        all_series_pts.append(pts)

        if fill:
            path_d = f"M {pts[0][0]:.2f},{py1:.2f} "
            path_d += " ".join(f"L {px:.2f},{py:.2f}" for px, py in pts)
            path_d += f" L {pts[-1][0]:.2f},{py1:.2f} Z"
            svg.add(f'<path d="{path_d}" fill="{col}" fill-opacity="0.12" stroke="none"/>')

        points_str = " ".join(f"{px:.2f},{py:.2f}" for px, py in pts)
        svg.add(f'<polyline points="{points_str}" fill="none" stroke="{col}" '
                f'stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>')

        for px, py in pts:
            svg.add(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="3.5" fill="{col}" '
                    f'stroke="{t["dot_stroke"]}" stroke-width="1.5"/>')

        legend_series.append({"label": s.get("label", ""), "color": col})

    # Intersection markers (only for multi-series)
    if len(all_series_pts) > 1:
        intersections = find_intersections(all_series_pts)
        draw_intersections(svg, intersections, t)

    if has_legend:
        draw_legend(svg, legend_series, px1=px1, py0=py0, theme=t)

    return Chart(svg.build(), width, height, title)
