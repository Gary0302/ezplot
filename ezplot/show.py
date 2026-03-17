"""
ez.show() — display one or more charts.
"""
from __future__ import annotations
from .chart import Chart
from .renderer.svg import THEMES


def show(*charts: Chart, format: str = "h") -> None:
    """
    Display charts.

    Parameters
    ----------
    *charts : Chart
    format : "h" | "v"
        "h" = horizontal (side by side), "v" = vertical (stacked).
    """
    if not charts:
        return
    if len(charts) == 1:
        _display(charts[0].svg())
        return
    combined = _combine(charts, format)
    _display(combined)


def _combine(charts: tuple, format: str) -> str:
    gap = 16
    bg = THEMES["light"]["bg"]

    if format == "v":
        total_w = max(c.width for c in charts)
        total_h = sum(c.height for c in charts) + gap * (len(charts) - 1)
        parts = []
        y_offset = 0
        for c in charts:
            parts.append(f'<g transform="translate(0,{y_offset})">{_inner(c.svg())}</g>')
            y_offset += c.height + gap
    else:
        total_w = sum(c.width for c in charts) + gap * (len(charts) - 1)
        total_h = max(c.height for c in charts)
        parts = []
        x_offset = 0
        for c in charts:
            parts.append(f'<g transform="translate({x_offset},0)">{_inner(c.svg())}</g>')
            x_offset += c.width + gap

    inner = "\n  ".join(parts)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{total_w}" height="{total_h}" '
        f'viewBox="0 0 {total_w} {total_h}">\n'
        f'  <rect width="{total_w}" height="{total_h}" fill="{bg}"/>\n'
        f'  {inner}\n'
        f'</svg>'
    )


def _inner(svg_str: str) -> str:
    import re
    svg_str = re.sub(r'<svg[^>]*>', '', svg_str, count=1)
    svg_str = svg_str.replace('</svg>', '')
    return svg_str.strip()


def _display(svg_str: str) -> None:
    try:
        from IPython.display import display, SVG
        display(SVG(svg_str))
    except ImportError:
        import tempfile, webbrowser
        with tempfile.NamedTemporaryFile(suffix=".svg", delete=False, mode="w") as f:
            f.write(svg_str)
            path = f.name
        print(f"Chart saved to: {path}")
        try:
            webbrowser.open(f"file://{path}")
        except Exception:
            pass
