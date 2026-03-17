"""
Text width measurement using fonttools.
Falls back to character-count estimation if fonttools unavailable.
"""
from typing import Optional

try:
    from fonttools.ttLib import TTFont
    HAS_FONTTOOLS = True
except ImportError:
    HAS_FONTTOOLS = False

# Simple per-character width estimation (em units, normalized to font-size=1)
# CJK characters are roughly 1.0, ASCII roughly 0.6
_CJK_RANGES = [
    (0x4E00, 0x9FFF), (0x3400, 0x4DBF), (0x20000, 0x2A6DF),
    (0x2A700, 0x2B73F), (0x2B740, 0x2B81F), (0xF900, 0xFAFF),
    (0x2F800, 0x2FA1F), (0x3000, 0x303F), (0xFF00, 0xFFEF),
    (0xAC00, 0xD7AF), (0x3040, 0x309F), (0x30A0, 0x30FF),
]

def _is_cjk(ch: str) -> bool:
    cp = ord(ch)
    return any(lo <= cp <= hi for lo, hi in _CJK_RANGES)


def estimate_text_width(text: str, font_size: float = 12) -> float:
    """
    Estimate rendered text width in pixels given font_size.
    Uses per-character heuristics: CJK ≈ 1.0em, others ≈ 0.6em.
    """
    width = 0.0
    for ch in text:
        if _is_cjk(ch):
            width += 1.0
        elif ch == ' ':
            width += 0.3
        else:
            width += 0.6
    return width * font_size


def text_width(text: str, font_size: float = 12, font_path: Optional[str] = None) -> float:
    """
    Measure text width. Uses fonttools if font_path provided, else estimates.
    """
    if font_path and HAS_FONTTOOLS:
        try:
            font = TTFont(font_path)
            cmap = font.getBestCmap()
            glyf = font['hmtx'].metrics
            units_per_em = font['head'].unitsPerEm
            total = 0
            for ch in text:
                glyph_name = cmap.get(ord(ch))
                if glyph_name and glyph_name in glyf:
                    total += glyf[glyph_name][0]
                else:
                    total += units_per_em * 0.6
            return (total / units_per_em) * font_size
        except Exception:
            pass
    return estimate_text_width(text, font_size)
