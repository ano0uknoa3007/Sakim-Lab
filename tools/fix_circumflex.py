"""Anton draws the circumflex with a flat top, so on Â, Ê, Ô it looks cut off.
This gives it a proper peak. Already applied to assets/fonts/anton.woff2; only
needed again if the font file is replaced (pip install fonttools brotli)."""
import os
from fontTools.ttLib import TTFont

PATH = os.path.join(os.path.dirname(__file__), '..', 'assets', 'fonts', 'anton.woff2')
font = TTFont(PATH)
glyf, cmap = font['glyf'], font.getBestCmap()

for char in 'ÂÊÔ':
    name = cmap[ord(char)]
    coords, ends, flags = glyf[name].getCoordinates(glyf)
    start = 0
    for end in ends:
        pts = list(range(start, end + 1))
        start = end + 1
        if min(coords[i][1] for i in pts) < 1800 or len(pts) != 7:
            continue  # the letter itself
        xs = [coords[i][0] for i in pts]
        ys = [coords[i][1] for i in pts]
        mid, low, top = (min(xs) + max(xs)) // 2, min(ys), max(ys)
        for i in pts:
            x, y = coords[i]
            side = -1 if x < mid else 1
            if y == top:
                coords[i] = (mid + side * 80, top)          # narrow peak
            elif y > low:
                coords[i] = (mid, 2020)                      # deeper notch
            elif abs(x - mid) < 200:
                coords[i] = (mid + side * 165, low)          # inner feet
        break
    else:
        raise SystemExit('no circumflex found in ' + char)
    glyph = glyf[name]
    if glyph.isComposite():
        from fontTools.ttLib.tables._g_l_y_f import Glyph
        from fontTools.ttLib.tables.ttProgram import Program
        glyph = Glyph()
        glyph.numberOfContours, glyph.endPtsOfContours, glyph.flags = len(ends), ends, flags
        glyph.program = Program()
        glyph.program.fromBytecode(b'')
        glyf[name] = glyph
    else:
        glyph.program.fromBytecode(b'')
    glyph.coordinates = coords
    glyph.recalcBounds(glyf)

font.save(PATH)
