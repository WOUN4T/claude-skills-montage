"""Rend en haute definition un moteur PIL ecrit en coordonnees fixes (ex. 1280x720).
Chaque image porte son echelle s (pixels reels = logiques x s). Usage : from hd_shim import make ; Image, ImageDraw, ImageFilter, ImageFont = make(1.5)"""
import numpy as np
from PIL import Image as I, ImageDraw as D, ImageFilter as Fi, ImageFont as Fo
def make(K):
    px = lambda v, s: int(round(v * s))
    class L:
        def __init__(o, im, s): o.p, o.s = im, s
        width = property(lambda o: o.p.width / o.s if o.p.width / o.s % 1 else int(o.p.width / o.s)); height = property(lambda o: o.p.height / o.s if o.p.height / o.s % 1 else int(o.p.height / o.s))
        size = property(lambda o: (o.width, o.height)); mode = property(lambda o: o.p.mode)
        def __array__(o, dtype=None, copy=None): a = np.asarray(o.p); return a.astype(dtype) if dtype else a
        def convert(o, *a): return L(o.p.convert(*a), o.s)
        def copy(o): return L(o.p.copy(), o.s)
        def getchannel(o, c): return L(o.p.getchannel(c), o.s)
        def point(o, f): return L(o.p.point(f), o.s)
        def putalpha(o, m): o.p.putalpha(m.p if isinstance(m, L) else m)
        def tobytes(o): return o.p.tobytes()
        def save(o, *a, **k): o.p.save(*a, **k)
        def resize(o, z, r=None, box=None): return L(o.p.resize((max(1, px(z[0], K)), max(1, px(z[1], K))), r, box=tuple(v * o.s for v in box) if box else None), K)
        def rotate(o, a, r=0, expand=False): return L(o.p.rotate(a, r, expand=expand), o.s)
        def crop(o, b): return L(o.p.crop(tuple(px(v, o.s) for v in b)), o.s)
        def filter(o, f): n, r = f; r = r * o.s; return L(o.p.filter(Fi.GaussianBlur(r) if n == "G" else getattr(Fi, n)(max(3, int(r / 2) * 2 + 1))), o.s)
        def paste(o, im, at=(0, 0), m=None): o.p.paste(im.p if isinstance(im, L) else im, tuple(px(v, o.s) for v in at[:2]), m.p if m else None)
        def alpha_composite(o, im, at=(0, 0)): o.p.alpha_composite(im.p, tuple(px(v, o.s) for v in at))
    class ImageM:
        def __getattr__(o, n): return getattr(I, n)
        def new(o, m, z, *c): return L(I.new(m, (max(1, px(z[0], K)), max(1, px(z[1], K))), *c), K)
        def open(o, f): return L(I.open(f), 1)
        def fromarray(o, a, *m): return L(I.fromarray(a, *m), K)
        def composite(o, a, b, m):
            q = m.p if m.p.size == a.p.size else m.p.resize(a.p.size, I.BILINEAR); return L(I.composite(a.p, b.p, q), a.s)
        def blend(o, a, b, u): return L(I.blend(a.p, b.p, u), a.s)
    class Dr:
        def __init__(o, im, *m): o.d, o.s = D.Draw(im.p, *m), im.s
        def c(o, v): return [tuple(q * o.s for q in e) if isinstance(e, (tuple, list)) else e * o.s for e in v]
        def __getattr__(o, n):
            def f(xy, *a, **k):
                if n == "rounded_rectangle" and a: a = (a[0] * o.s,) + a[1:]
                if "width" in k: k["width"] = max(1, px(k["width"], o.s))
                return getattr(o.d, n)(o.c(xy), *a, **k)
            return f
        def text(o, xy, s, font=None, stroke_width=0, **k): o.d.text(tuple(v * o.s for v in xy), s, font=font.f if font else None, stroke_width=px(stroke_width, o.s), **k)
    class DrawM:
        Draw = staticmethod(lambda im, *m: Dr(im, *m))
        floodfill = staticmethod(lambda im, p, c, thresh=0: D.floodfill(im.p, tuple(min(px(v, im.s), z - 1) for v, z in zip(p, im.p.size)), c, thresh=thresh))
    class FiltM: GaussianBlur = staticmethod(lambda r: ("G", r)); MaxFilter = staticmethod(lambda r: ("MaxFilter", r)); MinFilter = staticmethod(lambda r: ("MinFilter", r)); MedianFilter = staticmethod(lambda r: ("MedianFilter", r))
    class Font:
        def __init__(o, f): o.f = f
        def getbbox(o, s, stroke_width=0): return tuple(v / K for v in o.f.getbbox(s, stroke_width=px(stroke_width, K)))
    class FontM: truetype = staticmethod(lambda p, z: Font(Fo.truetype(p, px(z, K))))
    return ImageM(), DrawM, FiltM, FontM
