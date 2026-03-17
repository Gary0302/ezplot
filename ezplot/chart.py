"""
Chart object — the result of ez.plot(). Holds SVG content and metadata.
"""
from __future__ import annotations
import os
from typing import Optional


class Chart:
    def __init__(self, svg: str, width: int, height: int, title: str = ""):
        self._svg = svg
        self.width = width
        self.height = height
        self.title = title

    def svg(self) -> str:
        return self._svg

    def save(self, path: str) -> None:
        ext = os.path.splitext(path)[-1].lower()
        if ext == ".svg":
            with open(path, "w", encoding="utf-8") as f:
                f.write(self._svg)
            print(f"Saved SVG → {path}")
        elif ext == ".png":
            self._save_png(path)
        else:
            raise ValueError(f"Unsupported format: {ext}. Use .svg or .png")

    def _save_png(self, path: str) -> None:
        try:
            import resvg_py
            png_bytes = resvg_py.svg_to_png(self._svg.encode("utf-8"))
            with open(path, "wb") as f:
                f.write(png_bytes)
            print(f"Saved PNG → {path}")
        except ImportError:
            raise ImportError(
                "PNG export requires resvg-py.\n"
                "Install with: pip install ezplot[png]  or  pip install resvg-py"
            )

    def _repr_svg_(self) -> str:
        """Jupyter inline display."""
        return self._svg

    def __repr__(self) -> str:
        return f"<Chart title={self.title!r} size={self.width}x{self.height}>"
