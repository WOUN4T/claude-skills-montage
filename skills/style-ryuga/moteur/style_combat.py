"""Style "combat" (video Ryuga) : une image ou un extrait par phrase, coupes nettes, plaques, barres, sous-titres mot a mot.
Dans le dossier du projet : words.json, scenes.py (DUR, SC, FIX), raw/ raw3/ free/ clips/. Python 3 avec numpy, scipy, pillow
  style_combat.py out.mp4 [imageA imageB] | out.jpg --sheet a b (fin de chaque scene) | out.jpg --clips | OUT --at t t... | --cues    ; HD=1 pour le 1080p"""
import sys, json, subprocess, math, os, re, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
W, H, FPS = 1280, 720, 30
HD = 1.5 if os.environ.get("HD") else 1; PW, PH = int(W * HD), int(H * HD)
if HD > 1: from hd_shim import make; Image, ImageDraw, ImageFilter, ImageFont = make(HD)
OUT = sys.argv[1]; rng = np.random.default_rng(3)
FT = {"anton": "fonts/Anton-Regular.ttf", "bebas": "fonts/BebasNeue-Regular.ttf"}
_f, _i, _t = {}, {}, {}
CY, OR, RD, WH = (70, 215, 255, 255), (255, 176, 32, 255), (255, 62, 70, 255), (240, 246, 255, 255)
VIO, BLU, DK = (108, 40, 190, 255), (20, 96, 200, 255), (8, 10, 24, 255)
exec(open("scenes.py").read())
def img(i):
    """12 -> raw/0012.img ; "k12" -> raw3/0012.img ; "nom" -> free/nom.jpg"""
    if i not in _i:
        p = f"raw/{i:04d}.img" if isinstance(i, int) else f"raw3/{int(i[1:]):04d}.img" if re.fullmatch(r"k\d+", i) else f"free/{i}.jpg"
        im = Image.open(p).convert("RGB"); _i[i] = im.resize((1280, im.height * 1280 // im.width), 3) if im.width > 1920 else im
        if i in globals().get('LIFT', {}): g_ = LIFT[i]; _i[i] = _i[i].point([int(255 * (v / 255) ** g_) for v in range(256)] * 3)
    return _i[i]
def F(n, s): return _f.setdefault((n, s), ImageFont.truetype(FT[n], s))
def cover(im, w, h, z=1., cx=.5, cy=.5):
    s = max(w / im.width, h / im.height) * z; vw, vh = w / s, h / s
    x = min(im.width - vw, max(0, im.width * cx - vw / 2)); y = min(im.height - vh, max(0, im.height * cy - vh / 2))
    return im.resize((w, h), Image.BICUBIC, box=(x, y, x + vw, y + vh))
def txt(s, f, sz, fill, st=0, sc=None, rot=0, sh=0):
    k = (s, f, sz, fill, st, sc, rot, sh)
    if k not in _t:
        fo = F(f, sz); b = fo.getbbox(s, stroke_width=st); p = 6 + sh * 3
        im = Image.new("RGBA", (b[2] - b[0] + 2 * p, b[3] - b[1] + 2 * p)); o = (p - b[0], p - b[1])
        if sh:
            q = Image.new("RGBA", im.size); ImageDraw.Draw(q).text(o, s, font=fo, fill=(0, 0, 0, 220), stroke_width=st, stroke_fill=(0, 0, 0, 220)); im = q.filter(ImageFilter.GaussianBlur(sh))
        ImageDraw.Draw(im).text(o, s, font=fo, fill=fill, stroke_width=st, stroke_fill=sc)
        _t[k] = im.rotate(rot, Image.BICUBIC, expand=True) if rot else im
    return _t[k]
def put(d, s, x, y, z=1., a=1., anc="c"):
    if z <= 0 or a <= 0: return
    if abs(z - 1) > .004: s = s.resize((max(1, int(s.width * z)), max(1, int(s.height * z))), Image.BILINEAR)
    if a < 1: s = s.copy(); s.putalpha(s.getchannel("A").point(lambda v: int(v * a)))
    if anc == "c": x -= s.width / 2; y -= s.height / 2
    if anc == "b": x -= s.width / 2; y -= s.height
    x, y = (int(x), int(y)) if HD == 1 else (round(x * HD) / HD, round(y * HD) / HD); X0, Y0 = max(0, -x), max(0, -y); X1, Y1 = min(s.width, d.width - x), min(s.height, d.height - y)
    if X1 > X0 and Y1 > Y0: d.alpha_composite(s.crop((X0, Y0, X1, Y1)), (x + X0, y + Y0))
cl = lambda v, a=0., b=1.: max(a, min(b, v))
def out(t, t0, d=.3): return 1 - (1 - cl((t - t0) / d)) ** 3
yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32) / HD
VIG = (1 - .5 * (((xx - W / 2) / (W * .7)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2)).clip(.35, 1)[..., None]
GR = [rng.normal(0, 7, (PH, PW, 1)).astype(np.float32) for _ in range(4)]
# ---- mots : FIX = (instant, "texte entendu", "texte corrige")
WD = []
for x in json.load(open("words.json")):
    w = x["w"].strip()
    if not w or x["s"] > DUR - .13: continue
    if (w in "?!:;" or w[0] in "'-" or (not x["w"].startswith(" ") and WD)) and WD: WD[-1]["w"] += (" " if w in "?!:;" else "") + w; WD[-1]["e"] = x["e"]; continue
    WD.append(dict(w=w, s=x["s"], e=x["e"]))
nz_ = lambda s: s.lower().strip(" ,.?!:;")
for t_, a_, b_ in FIX:
    A_, B_ = a_.split(), b_.split(); n_ = len(A_)
    k_ = [k for k in range(len(WD) - n_ + 1) if [nz_(x["w"]) for x in WD[k:k + n_]] == [nz_(q) for q in A_] and abs(WD[k]["s"] - t_) < 4]
    if not k_: print("FIX introuvable", t_, a_, [x["w"] for x in WD if abs(x["s"] - t_) < 2], file=sys.stderr); continue
    k_ = min(k_, key=lambda k: abs(WD[k]["s"] - t_)); end = re.search(r"[ ,.?!]*$", WD[k_ + n_ - 1]["w"]).group()
    if len(B_) > n_: B_ = B_[:n_ - 1] + [" ".join(B_[n_ - 1:])]
    for q in range(n_): WD[k_ + q]["w"] = B_[q] if q < len(B_) else ""
    WD[k_ + len(B_) - 1]["w"] += end if B_[-1][-1] not in ",.?!" else ""
WD = [x for x in WD if x["w"]]
for x in WD: x["w"] = re.sub(r"(?i)miraculus|miraculous+es|miraculouss", "Miraculous", x["w"])
CH = []; c = []
for i, x in enumerate(WD):
    c.append(x)
    if x["w"][-1] in ".,!?" or len(c) >= 5 or sum(len(q["w"]) + 1 for q in c) > 34 or i == len(WD) - 1: CH.append(c); c = []
def chunk(t):
    for k, c in enumerate(CH):
        nx = CH[k + 1][0]["s"] if k + 1 < len(CH) else DUR
        if c[0]["s"] - .03 <= t < nx - .03: return c
def subs(d, t, f, sz, y, col, hi, st=0, sc=None, sh=0, up=False, x0=None):
    c = chunk(t)
    if not c: return
    act = [k for k, x in enumerate(c) if x["s"] - .03 <= t]; act = act[-1] if act else 0
    ims = [txt(x["w"].strip(",.").upper() if up else x["w"].strip(",."), f, sz, hi if k == act else col, st, sc, 0, sh) for k, x in enumerate(c)]
    sp = sz * .27 - 12 - sh * 6; tw = sum(i.width for i in ims) + sp * (len(ims) - 1); x = (W - tw) / 2 if x0 is None else x0
    base = F(f, sz)
    for k, (i, wd) in enumerate(zip(ims, c)):
        s = wd["w"].strip(",."); s = s.upper() if up else s; top = base.getbbox(s, stroke_width=st)[1]; bt = base.getbbox("H", stroke_width=st)[1]
        if k <= act: put(d, i, x, y + top - bt, anc="tl")
        x += i.width + sp
def fin(d): return d.convert("RGB")
def fire(s, sz):
    k = ("fi", s, sz)
    if k not in _t:
        m = txt(s, "anton", sz, (255, 255, 255, 255)).getchannel("A"); h = m.height; mh, mw = np.asarray(m).shape; r = np.linspace(0, 1, mh)[:, None, None]; g = np.array([255, 236, 120]) * (1 - r) + np.array([255, 62, 14]) * r
        t_ = Image.fromarray(np.repeat(g, mw, 1).astype("uint8")).convert("RGBA"); t_.putalpha(m); p = 50; o = Image.new("RGBA", (m.width + 2 * p, h + 2 * p)); gm = Image.new("L", o.size); gm.paste(m, (p, p)); b = Image.new("RGBA", o.size, (255, 80, 10, 255)); b.putalpha(gm.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * .85))); o.alpha_composite(b)
        e = Image.new("RGBA", o.size, (20, 4, 0, 255)); e.putalpha(gm.filter(ImageFilter.MaxFilter(9))); o.alpha_composite(e); o.alpha_composite(t_, (p, p)); _t[k] = o
    return _t[k]
def para(d, x, y, w, h, fill, sk=.35):
    o = Image.new("RGBA", (int(w + h * sk) + 2, int(h) + 1)); ImageDraw.Draw(o).polygon([(h * sk, 0), (w + h * sk, 0), (w, h), (0, h)], fill=fill); put(d, o, x, y, anc="tl")
def soft(t, t0, d=.55): u = cl((t - t0) / d); return u * u * (3 - 2 * u)
def plate(d, s, x, y, t, t0, col, sz=56, rot=0):
    if t < t0: return
    g = txt(s, "bebas", sz, WH if col != OR else (24, 14, 0, 255)); o = Image.new("RGBA", (g.width + 44, g.height + 14)); ImageDraw.Draw(o).polygon([(16, 0), (o.width, 0), (o.width - 16, o.height), (0, o.height)], fill=col); put(o, g, o.width / 2, o.height / 2)
    u = soft(t, t0, .4); put(d, o.rotate(rot, Image.BICUBIC, expand=True) if rot else o, x - 40 * (1 - u), y, 1, u)
def halfimg(i, t, t0, cx=.5): return Image.fromarray((np.asarray(cover(img(i), W // 2, H, 1.04 + .015 * (t - t0), cx, .4), np.float32) * .92).astype("uint8")).convert("RGBA")
def kb(i, t, t0, k, dark, o):
    """image plein cadre, mouvement lent alterne : zoom avant, glisse, zoom arriere"""
    im = img(i); a = t - t0; z0 = o.get("z", 1.05); cx, cy = o.get("cx", .5), o.get("cy", .42); m = k % 3
    z = z0 + .02 * a if m == 0 else z0 + .06 if m == 1 else z0 + max(0, .13 - .02 * a)
    if m == 1: cx += (-.03 + .009 * a) * (1 if k % 2 else -1)
    A = np.asarray(cover(im, W, H, z, cx, cy), np.float32); l = A.mean(2, keepdims=True); A = (l + (A - l) * 1.1) * dark + np.array([4, 9, 26]) * .25
    return Image.fromarray((A * VIG).clip(0, 255).astype("uint8")).convert("RGBA")
EMB = [(rng.random() * W, rng.random() * H, 90 + rng.random() * 260, 1.5 + rng.random() * 3.5, rng.random() * 6) for _ in range(40)]
def lab(d, s, x, y, sz=44, c=WH, a=1.): put(d, txt(s, "bebas", sz, c, 4, DK), x, y, 1, a)
# ---- extraits : ("v", fichier, position, {b: luminosite, vf: filtre})
_c = {}
def clip(k, v, t0, t1, t):
    o = v[3] if len(v) > 3 else {}; n = max(0, int(round((t - t0) * FPS))); c = _c.get("c")
    if not c or c[0] != k or n < c[2] or n - c[2] > 40:
        if c: c[1].kill(); c[1].wait()
        src, ss = f"clips/{v[1]}.mp4", v[2]
        vf = (o["vf"] + "," if "vf" in o else "") + f"fps={FPS},scale={PW}:{PH}:force_original_aspect_ratio=increase:flags=lanczos,crop={PW}:{PH}"
        p_ = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{ss + n / FPS:.3f}", "-i", src, "-t", f"{t1 - t0 + 1}", "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); c = _c["c"] = [k, p_, n, None]; c[3] = p_.stdout.read(PW * PH * 3)
    while c[2] < n:
        b = c[1].stdout.read(PW * PH * 3); c[2] += 1
        if len(b) == PW * PH * 3: c[3] = b
    A = np.frombuffer(c[3], np.uint8).reshape(PH, PW, 3).astype(np.float32) * o.get("b", 1.08) * (.35 + .65 * VIG)
    return Image.fromarray(A.clip(0, 255).astype("uint8")).convert("RGBA")
def frame(i, w, h, col, z=1.02, cx=.5, cy=.45):
    k = ("fr", i, w, h, col, z)
    if k not in _i: e = Image.new("RGBA", (w + 12, h + 12), col); e.paste(cover(img(i), w, h, z, cx, cy), (6, 6)); _i[k] = e
    return _i[k]
def disc(i, r, col, z=1.02, cx=.5, cy=.45):
    k = ("di", i, r, col, cx)
    if k not in _i:
        S = 2 * r + 12; m = Image.new("L", (S, S)); ImageDraw.Draw(m).ellipse([6, 6, S - 7, S - 7], fill=255); e = Image.new("RGBA", (S, S)); ImageDraw.Draw(e).ellipse([0, 0, S - 1, S - 1], fill=col)
        p = Image.new("RGBA", (S, S)); p.paste(cover(img(i), 2 * r, 2 * r, z, cx, cy), (6, 6)); e.paste(p, (0, 0), m); _i[k] = e
    return _i[k]
def bolts(d, t, t0, seed=1):
    """eclairs dessines, doux : un toutes les 1,1 s, qui s'eteignent"""
    a = t - t0; k = int(a / 1.1); u = a - k * 1.1
    if u > .6: return
    r = np.random.default_rng(seed * 97 + k); f = (1 - u / .6) ** 1.5; g = Image.new("RGBA", (W, H)); q = ImageDraw.Draw(g)
    for s_ in range(2):
        x, y = float(r.uniform(80, 420) if s_ == 0 else r.uniform(860, 1200)), -10.; P = [(x, y)]
        while y < H * .82:
            x += float(r.normal(0, 34)); y += float(r.uniform(22, 60)); P.append((x, y))
            if r.random() < .22:
                X, Y = x, y; Z = [(X, Y)]; e = 1 if r.random() < .5 else -1
                for _ in range(5): X += e * float(r.uniform(12, 44)); Y += float(r.uniform(10, 34)); Z.append((X, Y))
                q.line(Z, fill=(190, 225, 255, 200), width=3)
        q.line(P, fill=(235, 246, 255, 255), width=7)
    b = g.filter(ImageFilter.GaussianBlur(12)); put(d, b, 0, 0, 1, f, "tl"); put(d, b, 0, 0, 1, f * .8, "tl"); put(d, g, 0, 0, 1, f, "tl")
ZN = {"rouge": ((196, 44, 40), 0, 1), "jaune": ((236, 180, 44), 1, 0), "noir": ((38, 38, 46), -1, 0), "blanc": ((232, 226, 212), 0, -1)}
AN = globals().get("AN") or {z: (z.upper(), 0) for z in ("rouge", "jaune", "noir", "blanc", "centre")}   # a definir dans scenes.py : {zone: (nom, image)}
def boite(d, t, t0, o):
    """schema de la boite vue du dessus. o : lit {zone: instant}, ani {zone: instant}, tir instant des tiroirs, inc = 2 tiroirs inconnus"""
    cx, cy, R = o.get("x", 640), o.get("y", 312), 262; g = Image.new("RGBA", (W, H)); q = ImageDraw.Draw(g)
    hx = lambda r: [(cx + r * math.cos(math.radians(60 * k)), cy + r * math.sin(math.radians(60 * k))) for k in range(6)]
    q.polygon(hx(R + 14), fill=(92, 54, 24, 255)); q.polygon(hx(R), fill=(186, 128, 72, 255)); q.polygon(hx(R - 12), outline=(110, 66, 30, 255), width=3); tr = o.get("tir")
    V = hx(R - 26)
    for k in range(12):
        a, b = V[k // 2], V[(k // 2 + 1) % 6]; f = .3 if k % 2 == 0 else .7; x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        u = 0 if tr is None else soft(t, tr + k * o.get("pas", .12), .3); c = (120, 78, 40); unk = o.get("inc") and k in (9, 10); e = (255, 62, 70) if unk else (255, 196, 60)
        q.ellipse([x - 19, y - 19, x + 19, y + 19], fill=tuple(int(c[j] + (e[j] - c[j]) * u) for j in range(3)) + (255,), outline=(70, 40, 18, 255), width=3)
        if unk and u > .5: put(g, txt("?", "anton", 28, WH), x, y)
    s = 126
    for z, (col, dx, dy) in ZN.items():
        t1 = o.get("lit", {}).get(z); u = .28 if t1 is None else .28 + .72 * soft(t, t1, .35); P = [(cx, cy), (cx - s, cy + s), (cx + s, cy + s)] if z == "rouge" else [(cx, cy), (cx + s, cy - s), (cx + s, cy + s)] if z == "jaune" else [(cx, cy), (cx - s, cy - s), (cx - s, cy + s)] if z == "noir" else [(cx, cy), (cx - s, cy - s), (cx + s, cy - s)]
        q.polygon(P, fill=tuple(int(70 + (v - 70) * u) for v in col) + (255,))
    q.line([(cx - s, cy - s), (cx + s, cy + s)], fill=(214, 170, 70, 255), width=5); q.line([(cx + s, cy - s), (cx - s, cy + s)], fill=(214, 170, 70, 255), width=5); q.rectangle([cx - s, cy - s, cx + s, cy + s], outline=(214, 170, 70, 255), width=6)
    t1 = o.get("lit", {}).get("centre"); u = .25 if t1 is None else .25 + .75 * soft(t, t1, .35); q.ellipse([cx - 62, cy - 62, cx + 62, cy + 62], fill=tuple(int(70 + (v - 70) * u) for v in (38, 178, 166)) + (255,), outline=(214, 170, 70, 255), width=6)
    put(d, g, 0, 0, 1, soft(t, t0 - .2, .3), "tl")
    PO = {"rouge": (cx + 420, cy + 165), "jaune": (cx + 420, cy - 135), "noir": (cx - 420, cy - 135), "blanc": (cx - 420, cy + 165), "centre": (cx, cy)}
    for z, t1 in o.get("ani", {}).items():
        if t < t1: continue
        u = soft(t, t1, .35); x, y = PO[z]; n, i = AN[z]; col = OR if z == "centre" else ZN[z][0] + (255,) if z != "noir" else (150, 160, 190, 255)
        if z == "centre": put(d, disc(i, 60, col), x, y, 1, u); lab(d, n, cx, cy + 96, 46, WH, u)
        else: put(d, disc(i, 92, col), x, y, .9 + .1 * u, u); lab(d, n, x, y + 122, 46, WH, u)
def scene(t):
    k = max(i for i, m in enumerate(SC) if i == 0 or m[0] - .04 <= t); S = SC[k]; t0, v, h, it = S[:4]; o = S[4] if len(S) > 4 else {}; kind = v[0] if isinstance(v, tuple) else None; t1 = SC[k + 1][0] if k + 1 < len(SC) else DUR
    if kind is None: d = kb(v, t, t0, k, o.get("dark", .98), o)
    elif kind == "v": d = clip(k, v, t0, t1, t)
    elif kind == "sq":
        d = kb(v[1], t, t0, k, .3, dict(z=1.5)); im = img(v[1]); hh = 500; ww = min(820, int(hh * im.width / im.height)); put(d, frame(v[1], ww, hh, OR, 1.0), o.get("x", W / 2), 330, 1 + .014 * (t - t0))
    elif kind == "box": d = kb(v[1], t, t0, k, .36, dict(z=1.25)); boite(d, t, t0, v[2])
    elif kind == "cards":
        d = kb(v[1], t, t0, k, .3, o); n = len(v[2]); w_ = min(376, (W - 100) // n - 24); h_ = int(w_ * (.66 if n < 4 else .95))
        for j, (i, lb, c, ta) in enumerate(v[2]): u = soft(t, ta, .4); x = W / 2 + (j - (n - 1) / 2) * (w_ + 30); put(d, frame(i, w_, h_, c), x, 340 + 24 * (1 - u), 1, u); lab(d, lb, x, 340 + h_ / 2 + 36, 46 if n < 4 else 40, WH, u)
    elif kind == "grid":
        d = kb(v[1], t, t0, k, .25, o)
        for j, (i, lb, ta, *z) in enumerate(v[2]): u = soft(t, ta, .3); x, y = 152 + (j % 5) * 244, 196 + (j // 5) * 238; put(d, frame(i, 216, 156, OR, *(z or [1.05])), x, y, .92 + .08 * u, u); lab(d, lb, x, y + 104, 38, WH, u)
    elif kind == "fiche":   # ("fiche", image, TITRE, [(etiquette, valeur, instant)...]) : image a gauche, lignes a droite
        d = kb(v[1], t, t0, k, .3, dict(z=1.4)); u = soft(t, t0 - .05, .3); put(d, frame(v[1], 520, 440, OR, 1.05, o.get("cx", .5), .4), 330, 350, 1 + .012 * (t - t0), u); lab(d, v[2], 940, 178, 84 if len(v[2]) < 13 else 70, OR, u)
        for j, (e_, val, ta) in enumerate(v[3]):
            u = soft(t, ta, .3); y = 270 + j * 108 + 14 * (1 - u)
            if u > 0: para(d, 640, y, 590, 84, (10, 18, 44, int(225 * u)), .2); put(d, txt(e_, "bebas", 28, CY), 672, y + 2, 1, u, "tl"); put(d, txt(val, "bebas", 46, WH), 672, y + 30, 1, u, "tl")
    else: d = Image.new("RGBA", (W, H)); d.paste(halfimg(v[0], t, t0, o.get("ca", .5)), (0, 0)); d.paste(halfimg(v[1], t, t0, o.get("cb", .5)), (W // 2, 0)); ImageDraw.Draw(d).rectangle([W // 2 - 4, 0, W // 2 + 4, H], fill=OR)
    if "ecl" in o: bolts(d, t, max(t0, o["ecl"]) if t >= o["ecl"] else t + 9, k)
    duo = isinstance(v, tuple) and not isinstance(v[0], str) or (isinstance(v, tuple) and len(v) == 2 and kind != "sq")
    for e in it:
        if t < e[2]: continue
        if e[0] == "p": plate(d, e[1], e[3], e[4], t, e[2], e[5], e[6])
        elif e[0] == "f": u = soft(t, e[2], .5); put(d, fire(e[1], e[3]), e[4], e[5], .95 + .05 * u, u)
        elif e[0] == "b":
            u = soft(t, e[2] + .2, e[6]); val = e[3] + (e[4] - e[3]) * u; a = soft(t, e[2], .3); y = e[5]; c = CY if val > 50 else RD
            para(d, 320, y, 640, 44, (10, 16, 38, int(235 * a)))
            if val > .5: para(d, 320, y, 640 * val / 100, 44, c)
            put(d, txt(e[1], "bebas", 54, WH, 4, DK), 326, y - 62, 1, a, "tl"); n = txt(str(int(round(val))), "bebas", 60, c, 4, DK); put(d, n, 975 - n.width, y - 66, 1, a, "tl")
    if h: w_ = txt(h, "bebas", 34, CY); para(d, 40, 28, max(300, w_.width + 44), 44, (10, 18, 44, 235)); put(d, w_, 66, 30, anc="tl")
    q = Image.new("RGBA", (W, H)); g = ImageDraw.Draw(q)
    for x, y, v_, r, ph in EMB: yy_ = (y - v_ * .3 * t) % (H + 20) - 10; xx_ = x + 20 * math.sin(t * .8 + ph); g.ellipse([xx_ - r, yy_ - r, xx_ + r, yy_ + r], fill=(255, 170, 60, 170))
    d.alpha_composite(q); 
    if globals().get("SOUS_TITRES", True): subs(d, t, "anton", 54, 632, WH, OR, 5, DK, up=True)
    return fin(d)
A_ = sys.argv
if "--at" in A_:
    for t in map(float, A_[A_.index("--at") + 1:]): scene(t).save(f"{OUT}_{t}.png")
elif "--clips" in A_ or "--sheet" in A_:
    cl_ = "--clips" in A_; L = [k for k, s in enumerate(SC) if isinstance(s[1], tuple) and s[1][0] == "v"] if cl_ else list(range(len(SC)))
    a_, b_ = int(A_[-2]), int(A_[-1]); L = L[a_:b_]; T = [(k, f) for k in L for f in ((.03, .5, .97) if cl_ else (.97,))]; S = Image.new("RGB", (6 * 320, 180 * ((len(T) + 5) // 6)))
    for j, (k, f) in enumerate(T):
        e = SC[k + 1][0] if k + 1 < len(SC) else DUR; im = scene(SC[k][0] + (e - SC[k][0]) * f - .02).resize((320, 180)); ImageDraw.Draw(im).text((250, 4), f"{k} {SC[k][0]}", fill="yellow"); S.paste(im, ((j % 6) * 320, j // 6 * 180))
    S.save(OUT, quality=84)
elif "--cues" in A_: json.dump(dict(cuts=[], keys=[(e[2], "big" if e[0] == "f" else "tag") for S in SC for j, e in enumerate(S[3]) if e[0] == "f" or (j == 0 and e[0] == "p" and e[6] >= 84)]), open(OUT, "w")); print(len(SC), "scenes", int(DUR * FPS), "images")
else:
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{PW}x{PH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-f", "mp4", OUT], stdin=subprocess.PIPE)
    a, b = (int(A_[2]), int(A_[3])) if len(A_) > 3 else (0, int(DUR * FPS))
    for fi in range(a, b): p.stdin.write(scene(fi / FPS).tobytes())
    p.stdin.close(); sys.exit(p.wait())
