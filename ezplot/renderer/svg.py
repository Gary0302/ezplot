"""
SVG generation core — layout constants, axis drawing, helpers, theming.
"""
from __future__ import annotations
from typing import List, Tuple, Dict, Any
from ..utils.scale import nice_ticks, linear_scale, format_tick

# ── Palette ────────────────────────────────────────────────────────────────
PALETTE = [
    "#3b82f6",  # blue
    "#f97316",  # orange
    "#10b981",  # emerald
    "#8b5cf6",  # violet
    "#ef4444",  # red
    "#06b6d4",  # cyan
    "#f59e0b",  # amber
    "#ec4899",  # pink
]

FONT_FAMILY = "system-ui, -apple-system, 'Segoe UI', sans-serif"
FONT_SIZE_TITLE = 15
FONT_SIZE_LABEL = 11
FONT_SIZE_TICK = 10

PAD_TOP = 40
PAD_RIGHT = 24
PAD_BOTTOM = 52
PAD_LEFT = 56


# ── Theme ──────────────────────────────────────────────────────────────────
THEMES: Dict[str, Dict[str, str]] = {
    "light": {
        "bg":        "#ffffff",
        "axis":      "#d1d5db",
        "grid":      "#f3f4f6",
        "tick_text": "#6b7280",
        "title":     "#111827",
        "label":     "#374151",
        "dot_stroke":"#ffffff",
        "legend_bg": "rgba(255,255,255,0.9)",
        "legend_border": "#e5e7eb",
    },
    "dark": {
        "bg":        "#0f172a",
        "axis":      "#334155",
        "grid":      "#1e293b",
        "tick_text": "#94a3b8",
        "title":     "#f1f5f9",
        "label":     "#cbd5e1",
        "dot_stroke":"#0f172a",
        "legend_bg": "rgba(15,23,42,0.9)",
        "legend_border": "#334155",
    },
}


def get_theme(name: str) -> Dict[str, str]:
    return THEMES.get(name, THEMES["light"])


# ── SVG Builder ────────────────────────────────────────────────────────────
class SVGBuilder:
    def __init__(self, width: int, height: int, theme: str = "light"):
        self.width = width
        self.height = height
        self.theme = get_theme(theme)
        self._parts: List[str] = []

    def add(self, element: str) -> None:
        self._parts.append(element)

    def build(self) -> str:
        inner = "\n  ".join(self._parts)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{self.width}" height="{self.height}" '
            f'viewBox="0 0 {self.width} {self.height}">\n'
            f'  <rect width="{self.width}" height="{self.height}" fill="{self.theme["bg"]}"/>\n'
            f'  {inner}\n'
            f'</svg>'
        )


def text_el(x: float, y: float, content: str, *,
            size: int = FONT_SIZE_TICK,
            color: str = "#6b7280",
            anchor: str = "middle",
            dominant_baseline: str = "auto",
            weight: str = "normal") -> str:
    return (
        f'<text x="{x:.2f}" y="{y:.2f}" '
        f'font-family="{FONT_FAMILY}" font-size="{size}" fill="{color}" '
        f'text-anchor="{anchor}" dominant-baseline="{dominant_baseline}" '
        f'font-weight="{weight}">{content}</text>'
    )


def draw_legend(svg: SVGBuilder, series: list, *,
                px1: float, py0: float, theme: dict) -> None:
    """Draw legend in top-right corner."""
    labeled = [s for s in series if s.get("label")]
    if not labeled:
        return

    item_h = 22       # height per row
    pad_x = 12        # horizontal padding inside box
    pad_y = 10        # vertical padding inside box
    swatch = 10       # square swatch size
    gap = 8           # gap between swatch and text
    font_size = FONT_SIZE_TICK  # 10px

    max_chars = max(len(s["label"]) for s in labeled)
    box_w = pad_x + swatch + gap + max_chars * 6.5 + pad_x
    box_h = pad_y + len(labeled) * item_h + pad_y - (item_h - swatch) / 2

    bx = px1 + 10        # place legend just outside the plot area (to the right)
    by = py0             # align with top of plot

    svg.add(
        f'<rect x="{bx:.1f}" y="{by:.1f}" width="{box_w:.1f}" height="{box_h:.1f}" '
        f'rx="6" fill="{theme["legend_bg"]}" '
        f'stroke="{theme["legend_border"]}" stroke-width="1"/>'
    )

    for i, s in enumerate(labeled):
        col = s.get("color", PALETTE[i % len(PALETTE)])
        # top of swatch for this row
        swatch_top = by + pad_y + i * item_h
        # vertical center of the swatch
        swatch_cy = swatch_top + swatch / 2

        # swatch
        svg.add(
            f'<rect x="{bx + pad_x:.1f}" y="{swatch_top:.1f}" '
            f'width="{swatch}" height="{swatch}" rx="2" fill="{col}"/>'
        )
        # label — dominant-baseline="middle" so text center == swatch center
        svg.add(text_el(
            bx + pad_x + swatch + gap,
            swatch_cy,
            s["label"],
            size=font_size,
            color=theme["tick_text"],
            anchor="start",
            dominant_baseline="middle",
        ))


def draw_axes(svg: SVGBuilder, x_vals, all_y_vals, *,
              width: int, height: int,
              x_label: str = "", y_label: str = "",
              title: str = "",
              has_legend: bool = False,
              ) -> Tuple[float, float, float, float, list, list, float, float, float, float, bool]:
    """
    Draw grid, axes, ticks, labels, title.
    all_y_vals: flat list of ALL y values across all series (for domain calc).
    Returns (px0, py0, px1, py1, x_ticks, y_ticks, x_min, x_max, y_min, y_max, x_categorical)
    """
    theme = svg.theme

    # shrink right pad to make room for legend
    right_pad = PAD_RIGHT + (110 if has_legend else 0)

    px0 = PAD_LEFT
    py0 = PAD_TOP
    px1 = width - right_pad
    py1 = height - PAD_BOTTOM

    # ── X axis ────────────────────────────────────────────────────────
    try:
        x_nums = [float(v) for v in x_vals]
        x_min, x_max, _, x_ticks = nice_ticks(min(x_nums), max(x_nums))
        x_categorical = False
    except (TypeError, ValueError):
        x_categorical = True
        x_ticks = list(x_vals)
        x_nums = list(range(len(x_vals)))
        x_min, x_max = -0.5, len(x_vals) - 0.5

    # ── Y axis (across ALL series) ────────────────────────────────────
    y_nums = [float(v) for v in all_y_vals]
    y_min_data = min(y_nums)
    if y_min_data >= 0:
        y_min_data = 0
    y_min, y_max, _, y_ticks = nice_ticks(y_min_data, max(y_nums))

    def sx(v): return linear_scale(float(v), x_min, x_max, px0, px1)
    def sy(v): return linear_scale(float(v), y_min, y_max, py1, py0)

    # ── Grid ──────────────────────────────────────────────────────────
    for yt in y_ticks:
        yp = sy(yt)
        svg.add(f'<line x1="{px0:.1f}" y1="{yp:.1f}" x2="{px1:.1f}" y2="{yp:.1f}" '
                f'stroke="{theme["grid"]}" stroke-width="1"/>')

    # ── Axis lines ────────────────────────────────────────────────────
    svg.add(f'<line x1="{px0:.1f}" y1="{py1:.1f}" x2="{px1:.1f}" y2="{py1:.1f}" '
            f'stroke="{theme["axis"]}" stroke-width="1.5"/>')
    svg.add(f'<line x1="{px0:.1f}" y1="{py0:.1f}" x2="{px0:.1f}" y2="{py1:.1f}" '
            f'stroke="{theme["axis"]}" stroke-width="1.5"/>')

    # ── Y ticks ───────────────────────────────────────────────────────
    for yt in y_ticks:
        yp = sy(yt)
        svg.add(text_el(px0 - 6, yp, format_tick(yt),
                        color=theme["tick_text"],
                        anchor="end", dominant_baseline="middle"))

    # ── X ticks ───────────────────────────────────────────────────────
    if x_categorical:
        for i, label in enumerate(x_ticks):
            xp = sx(i)
            svg.add(text_el(xp, py1 + 16, str(label),
                            color=theme["tick_text"], anchor="middle"))
    else:
        for xt in x_ticks:
            xp = sx(xt)
            svg.add(text_el(xp, py1 + 16, format_tick(xt),
                            color=theme["tick_text"], anchor="middle"))

    # ── Axis labels ───────────────────────────────────────────────────
    if x_label:
        svg.add(text_el((px0 + px1) / 2, height - 8, x_label,
                        size=FONT_SIZE_LABEL, color=theme["label"]))
    if y_label:
        cx = 13
        cy = (py0 + py1) / 2
        svg.add(f'<text x="{cx}" y="{cy:.1f}" font-family="{FONT_FAMILY}" '
                f'font-size="{FONT_SIZE_LABEL}" fill="{theme["label"]}" '
                f'text-anchor="middle" transform="rotate(-90,{cx},{cy:.1f})">'
                f'{y_label}</text>')

    # ── Title ─────────────────────────────────────────────────────────
    if title:
        svg.add(text_el((px0 + px1) / 2, 20, title,
                        size=FONT_SIZE_TITLE, color=theme["title"],
                        weight="600", dominant_baseline="middle"))

    return px0, py0, px1, py1, x_ticks, y_ticks, x_min, x_max, y_min, y_max, x_categorical


def find_intersections(series_pts: list) -> list:
    """
    Find intersection points between pairs of series.
    series_pts: [[(x,y), ...], [(x,y), ...], ...]
    Returns list of (x_px, y_px) pixel coords of intersections.
    """
    intersections = []
    n = len(series_pts)
    for i in range(n):
        for j in range(i + 1, n):
            pts_a = series_pts[i]
            pts_b = series_pts[j]
            seg_count = min(len(pts_a), len(pts_b)) - 1
            for k in range(seg_count):
                ax1, ay1 = pts_a[k]
                ax2, ay2 = pts_a[k + 1]
                bx1, by1 = pts_b[k]
                bx2, by2 = pts_b[k + 1]

                # Parametric line intersection
                dax = ax2 - ax1; day = ay2 - ay1
                dbx = bx2 - bx1; dby = by2 - by1
                denom = dax * dby - day * dbx
                if abs(denom) < 1e-10:
                    continue  # parallel
                t = ((bx1 - ax1) * dby - (by1 - ay1) * dbx) / denom
                u = ((bx1 - ax1) * day - (by1 - ay1) * dax) / denom
                if 0 <= t <= 1 and 0 <= u <= 1:
                    ix = ax1 + t * dax
                    iy = ay1 + t * day
                    intersections.append((ix, iy))
    return intersections


def draw_intersections(svg: SVGBuilder, intersections: list, theme: dict) -> None:
    """Draw intersection markers."""
    for ix, iy in intersections:
        # outer white ring
        svg.add(f'<circle cx="{ix:.2f}" cy="{iy:.2f}" r="6" '
                f'fill="{theme["bg"]}" stroke="{theme["axis"]}" stroke-width="1.5"/>')
        # inner dot
        svg.add(f'<circle cx="{ix:.2f}" cy="{iy:.2f}" r="2.5" '
                f'fill="{theme["tick_text"]}"/>')
