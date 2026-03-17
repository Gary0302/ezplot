"""Bar chart renderer — multi-series (grouped)."""
from ..renderer.svg import (SVGBuilder, draw_legend, PALETTE, get_theme,
                             text_el, FONT_FAMILY, FONT_SIZE_TITLE,
                             FONT_SIZE_LABEL, FONT_SIZE_TICK,
                             PAD_LEFT, PAD_TOP, PAD_RIGHT, PAD_BOTTOM)
from ..utils.scale import nice_ticks, linear_scale, format_tick
from ..chart import Chart


def render_bar(x_vals, series: list, *, width=600, height=380,
               title="", x_label="", y_label="",
               color=None, colors=None, theme="light") -> Chart:
    t = get_theme(theme)
    svg = SVGBuilder(width, height, theme)
    has_legend = len(series) > 1 or bool(series[0].get("label"))

    right_pad = PAD_RIGHT + (110 if has_legend else 0)
    px0 = PAD_LEFT
    py0 = PAD_TOP
    px1 = width - right_pad
    py1 = height - PAD_BOTTOM

    all_y = [v for s in series for v in s["values"]]
    y_min_data = min(0.0, min(float(v) for v in all_y))
    y_min, y_max, _, y_ticks = nice_ticks(y_min_data, max(float(v) for v in all_y))

    def sy(v): return linear_scale(float(v), y_min, y_max, py1, py0)

    # Grid
    for yt in y_ticks:
        yp = sy(yt)
        svg.add(f'<line x1="{px0}" y1="{yp:.1f}" x2="{px1}" y2="{yp:.1f}" '
                f'stroke="{t["grid"]}" stroke-width="1"/>')

    # Axes
    svg.add(f'<line x1="{px0}" y1="{py1}" x2="{px1}" y2="{py1}" '
            f'stroke="{t["axis"]}" stroke-width="1.5"/>')
    svg.add(f'<line x1="{px0}" y1="{py0}" x2="{px0}" y2="{py1}" '
            f'stroke="{t["axis"]}" stroke-width="1.5"/>')

    # Y ticks
    for yt in y_ticks:
        yp = sy(yt)
        svg.add(text_el(px0 - 6, yp, format_tick(yt),
                        color=t["tick_text"], anchor="end", dominant_baseline="middle"))

    n = len(x_vals)
    n_series = len(series)
    plot_w = px1 - px0
    group_w = plot_w / n
    inner_pad = group_w * 0.15
    bar_w = (group_w - inner_pad * 2) / n_series
    bar_w = max(bar_w, 2)

    palette = colors or ([color] if color else PALETTE)
    legend_series = []

    for si, s in enumerate(series):
        col = palette[si % len(palette)]
        for i, (xv, yv) in enumerate(zip(x_vals, s["values"])):
            bx = px0 + i * group_w + inner_pad + si * bar_w
            top = sy(float(yv))
            base = sy(0)
            bar_h = abs(base - top)
            bar_y = min(top, base)
            r = min(4, bar_w / 4)

            svg.add(
                f'<path d="M {bx:.2f},{bar_y + r:.2f} '
                f'Q {bx:.2f},{bar_y:.2f} {bx + r:.2f},{bar_y:.2f} '
                f'L {bx + bar_w - r:.2f},{bar_y:.2f} '
                f'Q {bx + bar_w:.2f},{bar_y:.2f} {bx + bar_w:.2f},{bar_y + r:.2f} '
                f'L {bx + bar_w:.2f},{bar_y + bar_h:.2f} '
                f'L {bx:.2f},{bar_y + bar_h:.2f} Z" '
                f'fill="{col}" fill-opacity="0.85"/>'
            )

        legend_series.append({"label": s.get("label", ""), "color": col})

    # X labels (group centers)
    for i, xv in enumerate(x_vals):
        cx = px0 + i * group_w + group_w / 2
        svg.add(text_el(cx, py1 + 16, str(xv),
                        color=t["tick_text"], anchor="middle"))

    # Axis labels & title
    if x_label:
        svg.add(text_el((px0 + px1) / 2, height - 8, x_label,
                        size=FONT_SIZE_LABEL, color=t["label"]))
    if y_label:
        cx2 = 13; cy2 = (py0 + py1) / 2
        svg.add(f'<text x="{cx2}" y="{cy2:.1f}" font-family="{FONT_FAMILY}" '
                f'font-size="{FONT_SIZE_LABEL}" fill="{t["label"]}" '
                f'text-anchor="middle" transform="rotate(-90,{cx2},{cy2:.1f})">'
                f'{y_label}</text>')
    if title:
        svg.add(text_el((px0 + px1) / 2, 20, title,
                        size=FONT_SIZE_TITLE, color=t["title"],
                        weight="600", dominant_baseline="middle"))

    if has_legend:
        draw_legend(svg, legend_series, px1=px1, py0=py0, theme=t)

    return Chart(svg.build(), width, height, title)
