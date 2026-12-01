"""Shape text with HarfBuzz and emit SVG path data, so custom fonts render on GitHub."""
import io
import os
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONT_DIR = os.environ.get("FONT_DIR", "./node_modules/@fontsource")
_cache = {}


def _load(name):
    if name in _cache:
        return _cache[name]
    fam, weight, style = name.split(":")
    path = f"{FONT_DIR}/{fam}/files/{fam}-latin-{weight}-{style}.woff2"
    tt = TTFont(path)
    tt.flavor = None
    buf = io.BytesIO()
    tt.save(buf)
    data = buf.getvalue()
    tt = TTFont(io.BytesIO(data))
    face = hb.Face(data)
    font = hb.Font(face)
    _cache[name] = (tt, font, tt["head"].unitsPerEm)
    return _cache[name]


def measure(text, font, size, tracking=0):
    tt, hbfont, upem = _load(font)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hbfont, buf, {"kern": True, "liga": True})
    scale = size / upem
    return sum(p.x_advance for p in buf.glyph_positions) * scale + tracking * max(len(text) - 1, 0)


def text_path(text, font, size, x, y, anchor="start", tracking=0):
    """Return SVG path 'd' for text with baseline at (x, y)."""
    tt, hbfont, upem = _load(font)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hbfont, buf, {"kern": True, "liga": True})
    scale = size / upem
    width = measure(text, font, size, tracking)
    if anchor == "middle":
        x -= width / 2
    elif anchor == "end":
        x -= width
    gs = tt.getGlyphSet()
    order = tt.getGlyphOrder()
    pen = SVGPathPen(gs)
    cx = x
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        gname = order[info.codepoint]
        tp = TransformPen(pen, (scale, 0, 0, -scale, cx + pos.x_offset * scale, y - pos.y_offset * scale))
        gs[gname].draw(tp)
        cx += pos.x_advance * scale + tracking
    return pen.getCommands()
