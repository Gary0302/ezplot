"""PNG export via resvg-py."""

def svg_to_png(svg_str: str) -> bytes:
    try:
        import resvg_py
        return resvg_py.svg_to_png(svg_str.encode("utf-8"))
    except ImportError:
        raise ImportError(
            "PNG export requires resvg-py.\n"
            "Install: pip install ezplot[png]  or  pip install resvg-py"
        )
