"""La police « Fil » du menu, tirée de l'alphabet de menus.py : python vallee/police.py (depuis work/)."""
import math
import sys
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from menus import alphabet

TRAIT, BLANC, K = 10, 20, 7                                             # K : unités de police par centième de capitale


def ruban(pts, t):
    """Le contour d'un trait à bouts droits."""
    q = [p for i, p in enumerate(pts) if not i or math.dist(p, pts[i-1]) > 1e-6]
    g, h = [], []
    for i, (a, b) in enumerate(q):
        (u0, v0), (u1, v1) = q[max(0, i-1)], q[min(len(q)-1, i+1)]
        n = math.hypot(u1-u0, v1-v0)/(t/2)
        g.append((a-(v1-v0)/n, b+(u1-u0)/n)); h.append((a+(v1-v0)/n, b-(u1-u0)/n))
    garde = [i for i in range(len(q)) if i in (0, len(q)-1) or i % 3 == 0 or math.dist(q[i-1], q[i+1]) < .2]
    return [g[i] for i in garde]+[h[i] for i in reversed(garde)]


def glyphe(traits):
    s = TTGlyphPen(None)
    for pts in traits:
        c = [(round(x*K), round((100-y)*K)) for x, y in ruban(pts, TRAIT)]
        s.moveTo(c[0])
        for p in c[1:]:
            s.lineTo(p)
        s.closePath()
    return s.glyph()


if __name__ == '__main__':
    a = {c: v for c, v in alphabet(TRAIT).items()}
    noms = {c: f'uni{ord(c):04X}' for c in a}
    f = FontBuilder(1000, isTTF=True)
    f.setupGlyphOrder(['.notdef', 'space', *noms.values()])
    f.setupCharacterMap({32: 'space'} | {ord(c): n for c, n in noms.items()})
    f.setupGlyf({'.notdef': glyphe([]), 'space': glyphe([])} | {noms[c]: glyphe(t) for c, (_, t) in a.items()})
    cote = BLANC*K//2
    for c, n in noms.items():                                           # le blanc se partage des deux côtés
        g = f.font['glyf'][n]
        g.coordinates.translate((cote, 0)); g.recalcBounds(f.font['glyf'])
    f.setupHorizontalMetrics({'.notdef': (300, 0), 'space': (330, 0)} | {noms[c]: (round(w*K)+2*cote, f.font['glyf'][noms[c]].xMin) for c, (w, _) in a.items()})
    f.setupHorizontalHeader(ascent=950, descent=-250)
    f.setupNameTable(dict(familyName='Fil', styleName='Regular'))
    f.setupOS2(sTypoAscender=950, sTypoDescender=-250, usWinAscent=950, usWinDescent=250, sCapHeight=700, sxHeight=460)
    f.setupPost()
    f.save(ICI/'aube'/'fil.ttf')
    print(len(a), 'signes')
