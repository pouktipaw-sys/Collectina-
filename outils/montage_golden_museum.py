import os, json, math, subprocess, sys, wave, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = "/tmp/claude-0/s/692842284258/scratchpad"
U = "/root/.claude/uploads/8d9e1ea8-27bc-5369-a5ef-317c6ae30100"
OUT = sys.argv[1] if len(sys.argv) > 1 else f"{S}/build/collectina_golden_museum.mp4"
PREVIEW = "--preview" in sys.argv
W, H, FPS = 1080, 1920, 30
FRED = f"{S}/fonts/fontsource-fredoka-5.3.1/files/fredoka-latin-%d-normal.woff"
LUCK = f"{S}/fonts/fontsource-luckiest-guy-5.3.1/files/luckiest-guy-latin-400-normal.woff"
def fred(sz, w=700): return ImageFont.truetype(FRED % w, sz)
def luck(sz): return ImageFont.truetype(LUCK, sz)

PINK = (255, 92, 190); HOT = (242, 57, 154); LIGHT = (255, 214, 240); CREAM = (255, 246, 232)
PURPLE = (75, 22, 112); YEL = (255, 196, 70)
SRC = {"1674": f"{U}/7b157a40-IMG_1674.mp4", "1670": f"{U}/66683c25-IMG_1670.mp4", "1671": f"{U}/70f1e5cf-IMG_1671.mov"}
VO_OFF = 0.3

# ---------------------------------------------------------------- timeline
# (start, end, src, src_t, mode)
SHOTS = [
    (0.0, 2.1, "1671", 0.0, "intro"),
    (2.1, 3.6, "1670", 0.2, "punch"),
    (3.6, 6.0, "1674", 1.2, "punch"),
    (6.0, 9.2, "1674", 6.6, "punch"),
    (9.2, 11.4, "1670", 6.0, "punch"),
    (11.4, 13.6, "1674", 16.0, "punch"),
    (13.6, 16.9, "1674", 23.5, "punch"),
    (16.9, 18.4, "1674", 36.0, "plain"),
    (18.4, 21.1, "1674", 59.6, "punch"),
    (21.1, 22.8, "1674", 72.0, "punch"),
    (22.8, 24.9, "1674", 84.0, "punch"),
    (24.9, 26.3, "1674", 40.0, "plain"),
    (26.3, 31.5, "1674", 40.0, "blur"),
]

SWIRLS = [(16.75, 18.55, ["QUI SERA", "L'ÉLUE ?"]), (24.75, 26.45, ["À VOUS", "DE VOTER !"])]
FLASHES = [3.6, 9.2, 13.6]
STICKERS = [  # (t0, t1, text, x, y, angle)
    (2.25, 3.55, "c'est vous qui choisissez", 540, 470, -5),
    (4.2, 5.95, "3 cartes gradées / semaine", 560, 430, 4),
    (9.4, 11.3, "le + de votes gagne", 520, 450, -4),
    (12.3, 13.55, "exposée pour toujours", 560, 430, 5),
    (14.5, 16.8, "collection exceptionnelle", 540, 450, -4),
    (18.5, 21.05, "candidate n°1", 330, 300, -6),
    (21.15, 22.75, "candidate n°2", 330, 300, 5),
    (22.85, 24.85, "candidate n°3", 330, 300, -5),
]
BADGES = [(18.9, 21.05, "9.5", "MINT", 860, 1260), (21.3, 22.75, "9", "NEUF", 860, 1260), (23.1, 24.85, "9", "NM-MT", 860, 1260)]
PLATES = [(18.55, 21.05, "Nymphali ex", "Terastal Festival"), (21.15, 22.75, "Nymphali ex", "édition 30 ans"), (22.85, 24.85, "Nymphali VMAX", "ma préférée, 2021")]
NEON = [(8.05, 9.15, "GOLDEN", "MUSEUM")]

_WP = json.load(open(f"{S}/build/warp.json"))
def Wf(t):
    if t <= _WP[0][0]: return t - _WP[0][0] + _WP[0][1]
    for (a0, b0), (a1, b1) in zip(_WP, _WP[1:]):
        if t <= a1: return b0 + (t - a0) * (b1 - b0) / max(a1 - a0, 1e-6)
    return _WP[-1][1] + (t - _WP[-1][0])
SHOTS = [(0.0 if a == 0 else Wf(a), Wf(b), src, st, mode) for a, b, src, st, mode in SHOTS]
SWIRLS = [(Wf(a), Wf(b), l) for a, b, l in SWIRLS]
FLASHES = [Wf(f) for f in FLASHES]
STICKERS = [(Wf(a), Wf(b), *r) for a, b, *r in STICKERS]
BADGES = [(Wf(a), Wf(b), *r) for a, b, *r in BADGES]
PLATES = [(Wf(a), Wf(b), *r) for a, b, *r in PLATES]
NEON = [(Wf(a), Wf(b), *r) for a, b, *r in NEON]
EC = Wf(26.3)

# ---------------------------------------------------------------- bêtisier
END_MAIN = Wf(31.0)
SHOTS[-1] = (EC, END_MAIN, "1674", 40.0, "blur")
SHOTS.append((END_MAIN, END_MAIN + 1.5, "1674", 46.0, "blur"))
SWIRLS.append((END_MAIN - 0.15, END_MAIN + 1.65, ["BÊTISIER"]))
VOF = f"{U}/70b67652-2.m4a"
# (src video, video start, audio file, [(a0, a1), ...], caption lines [(orig_time, words...)])
BLOOPS = [
    ("1670", 0.0, f"{U}/66683c25-IMG_1670.mp4", [(0.0, 4.75)],
     [(0.0, "Coucou tout le monde"), (1.6, "Déjà ça me *gêne"), (3.04, "je sais pas si on va *gêner")]),
    ("1674", 59.6, VOF, [(41.35, 44.65)], [(41.44, "C'est quoi son *nom déjà ?"), (42.98, "C'est quoi *ton nom ?")]),
    ("1674", 63.0, VOF, [(75.3, 79.25)], [(75.4, "Wow, entre la Nymphali des festivals…"), (77.54, "*wow !"), (77.92, "Ah mais son nom il est *sous le…")]),
    ("1674", 46.0, VOF, [(59.25, 62.3)], [(59.3, "Mais je suis *qui moi ?"), (61.56, "Je *bégaye comment ?")]),
    ("1674", 72.0, VOF, [(93.3, 97.6)], [(93.36, "C'est un problème de *français"), (94.98, "*it's not my first language"), (96.54, "*sorry, I'm not native")]),
    ("1674", 84.0, VOF, [(117.35, 119.4), (121.8, 124.5)], [(117.44, "ou la Nymphali *V…"), (118.92, "ou la…"), (122.48, "j'ai fait… oh c'est *quoi ?")]),
]
BCAPS = []
_t = END_MAIN + 1.5
for vsrc, vst, af, parts, lines in BLOOPS:
    t0 = _t; mapping = []
    for a0, a1 in parts:
        mapping.append((a0, a1, _t)); _t += a1 - a0
    def m(ot):
        for a0, a1, o in mapping:
            if ot < a1: return o + max(0, ot - a0)
        return _t
    for k, (ot, txt) in enumerate(lines):
        st = m(ot); en = m(lines[k + 1][0]) if k + 1 < len(lines) else _t
        ws = txt.split(" ")
        dur = max(0.3, min(en - st, 1.6))
        BCAPS.append((st - 0.03, en - 0.03, [(st + dur * i / len(ws), w) for i, w in enumerate(ws)]))
    SHOTS.append((t0, _t, vsrc, vst, "shake"))
    BLOOPS[BLOOPS.index((vsrc, vst, af, parts, lines))] = (vsrc, vst, af, mapping, lines)
    _t += 0.0
FLASHES += [s[0] for s in SHOTS if s[4] == "shake"][1:]
DUR = SHOTS[-1][1]

# ---------------------------------------------------------------- captions
words = json.load(open(f"{S}/build/vo_words.json"))
fix = {"Naphalie": "Nymphali", "Terrestal": "Terastal", "X,": "ex", "X": "ex", "Clémax": "VMAX ?", "exposé.": "exposée.", "la_remplir": "le"}
toks = []
i = 0
while i < len(words):
    s, e, w = words[i]
    if i + 1 < len(words) and words[i + 1][2].startswith("'"):
        w = w + words[i + 1][2]; e = words[i + 1][1]; i += 1
    if w == "?" and toks:
        toks[-1][2] += " ?" if not toks[-1][2].endswith("?") else ""; toks[-1][1] = e; i += 1; continue
    if w == "la" and i + 2 < len(words) and words[i + 1][2].startswith("remplir"): w = "le"
    w = fix.get(w, w)
    toks.append([s + VO_OFF, e + VO_OFF, w])
    if w == "ex" and toks[-2][2] == "Festival": toks[-1][2] = "ex,"
    i += 1
GROUPS = [["J'ai", "décidé", "de", "créer"], ["mon", "propre", "musée,"], ["mais", "c'est", "vous"], ["qui", "allez", "le", "remplir."],
          ["Chaque", "semaine,"], ["je", "vous", "présenterai"], ["trois", "cartes", "gradées."], ["Votre", "mission,"],
          ["choisir", "celle", "qui"], ["mérite", "sa", "place"], ["dans", "le", "Golden", "Museum."], ["La", "carte", "qui"],
          ["récoltera", "le", "plus"], ["de", "votes,"], ["rejoindra", "officiellement"], ["le", "musée"], ["et", "il", "restera", "exposée."],
          ["Petit", "à", "petit,"], ["on", "va", "construire"], ["une", "vraie", "collection"], ["exceptionnelle"], ["ensemble."],
          ["Alors,", "qui", "sera", "l'élu"], ["entre", "la", "Nymphali"], ["Terastal", "Festival", "ex,"], ["la", "Nymphali", "ex"], ["30", "ans,"],
          ["ou", "la", "Nymphali"], ["VMAX ?"]]
KEY = {"musée,", "vous", "remplir.", "semaine,", "gradées.", "mission,", "place", "Golden", "Museum.", "votes,", "officiellement", "exposée.",
       "collection", "exceptionnelle", "ensemble.", "Terastal", "Festival", "30", "ans,", "VMAX ?", "Nymphali"}
# map groups onto tokens sequentially
caps = []
ti = 0
plain = [t[2] for t in toks]
for g in GROUPS:
    seg = []
    for gw in g:
        while ti < len(toks) and toks[ti][2].strip(",.?") != gw.strip(",.?") and not (gw == "ex," and toks[ti][2] == "ex"):
            ti += 1
        if ti >= len(toks): break
        seg.append(toks[ti]); ti += 1
    if seg:
        caps.append(seg)
# merge stray "ex" after Festival into nothing (whisper hallucinated an extra 'ex')
CAPS = []
for k, seg in enumerate(caps):
    t0 = seg[0][0] - 0.05
    t1 = caps[k + 1][0][0] - 0.05 if k + 1 < len(caps) else seg[-1][1] + 0.6
    t1 = min(t1, seg[-1][1] + 0.9)
    CAPS.append((t0, t1, [(w[0], w[2]) for w in seg]))
# hide captions while a swirl covers the screen
CAPS = [c for c in CAPS if not any(a - 0.05 <= c[0] < b - 0.4 for a, b, _ in SWIRLS)]
for c in BCAPS: KEY.update(w for _, w in c[2] if w.startswith('*'))
CAPS += [(a, b, [(t, w) for t, w in seg]) for a, b, seg in BCAPS]

# ---------------------------------------------------------------- helpers
def ease_out_back(x, s=1.9):
    x = min(max(x, 0), 1); x -= 1; return x * x * ((s + 1) * x + s) + 1
def ease_out(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def clamp(x): return min(max(x, 0.0), 1.0)

def text_img(txt, font, fill, stroke=0, stroke_fill=None, shadow=None, glow=None, extrude=None):
    bb = font.getbbox(txt, stroke_width=stroke)
    pad = 60
    w, h = bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2
    im = Image.new("RGBA", (w, h + (extrude[1] if extrude else 0)), (0, 0, 0, 0))
    org = (pad - bb[0], pad - bb[1])
    if glow:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text(org, txt, font=font, fill=glow[0], stroke_width=stroke + glow[2], stroke_fill=glow[0])
        g = g.filter(ImageFilter.GaussianBlur(glow[1])); im = Image.alpha_composite(im, g); im = Image.alpha_composite(im, g)
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((org[0] + shadow[0], org[1] + shadow[1]), txt, font=font, fill=shadow[2], stroke_width=stroke, stroke_fill=shadow[2])
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(shadow[3])))
    d = ImageDraw.Draw(im)
    if extrude:
        for k in range(extrude[1], 0, -2):
            d.text((org[0], org[1] + k), txt, font=font, fill=extrude[0], stroke_width=stroke, stroke_fill=stroke_fill)
    d.text(org, txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im.crop(im.getbbox())

def paste_c(base, im, cx, cy, scale=1.0, angle=0.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01: return
    if scale != 1.0: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if angle: im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    if alpha < 1.0:
        a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def heart(sz, fill, outline=None, ow=0):
    im = Image.new("RGBA", (sz * 4, sz * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = []
    for k in range(200):
        t = k / 200 * 2 * math.pi
        x = 16 * math.sin(t) ** 3; y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((sz * 2 + x * sz / 9, sz * 2 - y * sz / 9))
    d.polygon(pts, fill=fill)
    if outline: d.line(pts + [pts[0]], fill=outline, width=ow, joint="curve")
    return im.resize((sz, sz), Image.LANCZOS)

# ---------------------------------------------------------------- static frame (neon border)
def make_frame():
    m = 18; r = 56
    fr = Image.new("RGBA", (W, H), (249, 160, 222, 255))
    hole = Image.new("L", (W, H), 0); ImageDraw.Draw(hole).rounded_rectangle((m, m, W - m, H - m), r, fill=255)
    fr.putalpha(Image.eval(hole, lambda v: 255 - v))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).rounded_rectangle((m + 6, m + 6, W - m - 6, H - m - 6), r - 6, outline=(255, 80, 200, 255), width=14)
    glow = glow.filter(ImageFilter.GaussianBlur(16))
    fr = Image.alpha_composite(fr, glow); fr = Image.alpha_composite(fr, glow)
    ImageDraw.Draw(fr).rounded_rectangle((m + 6, m + 6, W - m - 6, H - m - 6), r - 6, outline=(255, 120, 214, 255), width=7)
    ImageDraw.Draw(fr).rounded_rectangle((m + 8, m + 8, W - m - 8, H - m - 8), r - 8, outline=(255, 235, 250, 255), width=2)
    return fr
FRAME = make_frame()

# ---------------------------------------------------------------- captions
CAPF = fred(66, 700)
_capcache = {}
def caption_img(seg, n):
    key = (id(seg), n)
    if key in _capcache: return _capcache[key]
    parts = [w for _, w in seg]
    sp = CAPF.getlength(" ")
    widths = [CAPF.getlength(p.lstrip('*')) for p in parts]
    total = sum(widths) + sp * (len(parts) - 1)
    im = Image.new("RGBA", (int(total) + 80, 140), (0, 0, 0, 0))
    x = 40
    for k, p in enumerate(parts):
        if k < n:
            col = PINK if p in KEY else (255, 255, 255)
            p = p.lstrip('*')
            t = text_img(p, CAPF, col, stroke=7, stroke_fill=(58, 14, 70), shadow=(0, 5, (40, 0, 50, 170), 4))
            im.alpha_composite(t, (int(x - 8), int(70 - t.height / 2 + 4)))
        x += widths[k] + sp
    _capcache[key] = im
    return im

# ---------------------------------------------------------------- swirl transition
def swirl(t, t0, t1, lines):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    p_in = clamp((t - t0) / 0.28); p_out = clamp((t - (t1 - 0.22)) / 0.22)
    cols = [(240, 112, 224), (226, 92, 222), (206, 76, 222), (176, 64, 226), (146, 54, 228), (118, 44, 224)]
    d = ImageDraw.Draw(im)
    cx, cy = W / 2, H / 2 + 40
    base_r = 1250
    for k, c in enumerate(cols):
        grow = ease_out(clamp((t - t0 - k * 0.035) / 0.3))
        R = base_r * (1 - k * 0.16) * grow * (1 + 0.6 * ease_out(p_out))
        if R < 2: continue
        pts = []
        for a in range(0, 360, 4):
            th = math.radians(a)
            wob = 1 + 0.06 * math.sin(3 * th + t * 2.2 + k) + 0.04 * math.sin(5 * th - t * 3.1 + k * 2)
            pts.append((cx + R * wob * 0.78 * math.cos(th), cy + R * wob * math.sin(th)))
        d.polygon(pts, fill=c + (255,), outline=(255, 170, 240, 255), width=3)
    # letters
    font = luck(170)
    li = 0
    ys = [cy - 120, cy + 90] if len(lines) == 2 else [cy]
    for ln, y in zip(lines, ys):
        widths = [font.getlength(ch) for ch in ln]
        x = W / 2 - sum(widths) / 2
        for ch, wdt in zip(ln, widths):
            if ch != " ":
                lt = t - t0 - 0.12 - li * 0.035
                pr = ease_out_back(clamp(lt / 0.32), 2.4)
                g = _letter(ch)
                yy = y - (1 - pr) * 260
                paste_c(im, g, x + wdt / 2, yy, scale=0.6 + 0.4 * pr, angle=(1 - pr) * 25 * (1 if li % 2 else -1), alpha=clamp(lt / 0.12))
            li += 1
            x += wdt
    if p_out > 0:
        a = im.getchannel("A").point(lambda v: int(v * (1 - ease_out(p_out)))); im.putalpha(a)
    return im
_lcache = {}
def _letter(ch):
    if ch not in _lcache:
        _lcache[ch] = text_img(ch, luck(170), CREAM, stroke=9, stroke_fill=PURPLE, extrude=(YEL, 14), shadow=(0, 18, (60, 0, 90, 150), 8))
    return _lcache[ch]

# ---------------------------------------------------------------- stickers, badges, plates, neon
_scache = {}
def sticker_img(txt):
    if txt not in _scache:
        t = text_img(txt, fred(64, 700), HOT, stroke=10, stroke_fill=(255, 255, 255), shadow=(0, 6, (120, 20, 90, 120), 6))
        h = heart(46, PINK, (255, 255, 255), 6)
        im = Image.new("RGBA", (t.width + 40, t.height + 40), (0, 0, 0, 0))
        im.alpha_composite(t, (10, 30)); im.alpha_composite(h, (im.width - 50, 0))
        _scache[txt] = im
    return _scache[txt]

def badge_img(num, lab):
    k = ("b", num, lab)
    if k not in _scache:
        im = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        g = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((20, 20, 200, 200), fill=(255, 80, 190, 200))
        im = Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
        d.ellipse((30, 30, 190, 190), fill=(255, 255, 255)); d.ellipse((40, 40, 180, 180), fill=(244, 84, 176))
        n = text_img(num, luck(72 if len(num) < 3 else 60), (255, 255, 255), stroke=3, stroke_fill=PURPLE)
        im.alpha_composite(n, (110 - n.width // 2, 100 - n.height // 2 - 8))
        l = text_img(lab, fred(22, 700), (255, 255, 255))
        im.alpha_composite(l, (110 - l.width // 2, 142 - l.height // 2))
        for (x, y, s) in [(40, 40, 26), (186, 60, 20), (178, 176, 24)]:
            hh = heart(s, (255, 190, 230), (255, 255, 255), 3); im.alpha_composite(hh, (x - s // 2, y - s // 2))
        _scache[k] = im
    return _scache[k]

def plate_img(title, sub):
    k = ("p", title, sub)
    if k not in _scache:
        tw = text_img(title, luck(70), CREAM, stroke=7, stroke_fill=PURPLE, extrude=(YEL, 8))
        sw = text_img(sub, fred(34, 600), (255, 255, 255), stroke=3, stroke_fill=(200, 40, 140))
        w = max(tw.width, sw.width) + 90; h = 190
        im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((24, 30, w + 16, h + 26), 34, fill=(120, 20, 90, 120))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((20, 20, w + 20, h + 20), 34, fill=(255, 255, 255))
        d.rounded_rectangle((28, 28, w + 12, h + 12), 28, fill=(248, 112, 196))
        d.rounded_rectangle((28, 28, w + 12, 28 + h // 2), 28, fill=(252, 138, 210))
        im.alpha_composite(tw, (20 + w // 2 - tw.width // 2, 38))
        im.alpha_composite(sw, (20 + w // 2 - sw.width // 2, 38 + tw.height + 4))
        _scache[k] = im
    return _scache[k]

def neon_img(txt, sz=150):
    k = ("n", txt, sz)
    if k not in _scache:
        _scache[k] = text_img(txt, fred(sz, 700), (255, 236, 250), stroke=4, stroke_fill=(255, 120, 214), glow=((255, 60, 200, 255), 22, 10))
    return _scache[k]

# ---------------------------------------------------------------- end card
def endcard(t, t0):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lt = t - t0
    p = ease_out_back(clamp(lt / 0.45), 1.6)
    card = _card()
    paste_c(im, card, W / 2, 860 + (1 - p) * 300, scale=0.85 + 0.15 * p, alpha=clamp(lt / 0.2))
    rows = [("1", "Nymphali ex", "Terastal Festival", "9.5"), ("2", "Nymphali ex", "édition 30 ans", "9"), ("3", "Nymphali VMAX", "2021", "9")]
    for k, r in enumerate(rows):
        rp = ease_out_back(clamp((lt - 0.35 - k * 0.18) / 0.35), 2.0)
        paste_c(im, _row(*r), W / 2 + (1 - rp) * 200, 700 + k * 200, alpha=clamp((lt - 0.35 - k * 0.18) / 0.15))
    vp = ease_out_back(clamp((lt - 1.1) / 0.4), 2.2)
    paste_c(im, neon_img("vote en commentaire !", 70), W / 2, 1340, scale=vp, alpha=clamp((lt - 1.1) / 0.1))
    ap = ease_out_back(clamp((lt - 1.6) / 0.4), 2.2)
    bob = math.sin(lt * 4) * 8
    paste_c(im, sticker_img("abonne-toi"), W / 2, 1560 + bob, scale=1.15 * ap, angle=-5, alpha=clamp((lt - 1.6) / 0.1))
    rnd = random.Random(7)
    for k in range(9):
        st = 1.8 + k * 0.25
        if lt > st:
            q = (lt - st) / 2.0
            if q < 1:
                x = 300 + rnd.random() * 480; s = rnd.randint(26, 50)
                paste_c(im, heart(s, rnd.choice([(255, 120, 200), (230, 170, 255), (255, 255, 255)]), (255, 255, 255), 3), x + math.sin(q * 6 + k) * 30, 1660 - q * 420, alpha=1 - q)
    return im
_cc = {}
def _card():
    if "card" not in _cc:
        w, h = 860, 790
        im = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((30, 42, w + 30, h + 42), 46, fill=(120, 20, 90, 110))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(14)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((30, 30, w + 30, h + 30), 46, fill=(255, 247, 252))
        d.rounded_rectangle((30, 30, w + 30, 170), 46, fill=(244, 104, 186)); d.rectangle((30, 120, w + 30, 170), fill=(244, 104, 186))
        tt = text_img("Golden Museum", luck(76), CREAM, stroke=6, stroke_fill=PURPLE, extrude=(YEL, 8))
        im.alpha_composite(tt, (30 + w // 2 - tt.width // 2, 100 - tt.height // 2))
        st = text_img("semaine 1 · qui entre au musée ?", fred(32, 600), (210, 60, 150))
        im.alpha_composite(st, (30 + w // 2 - st.width // 2, 192))
        _cc["card"] = im
    return _cc["card"]
def _row(n, a, b, g):
    k = ("row", n)
    if k not in _cc:
        im = Image.new("RGBA", (780, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 10, 780, 160), 34, fill=(255, 228, 244), outline=(250, 170, 220), width=3)
        d.ellipse((22, 35, 122, 135), fill=(244, 84, 176), outline=(255, 255, 255), width=5)
        nn = text_img(n, luck(64), (255, 255, 255)); im.alpha_composite(nn, (72 - nn.width // 2, 87 - nn.height // 2 - 4))
        ta = text_img(a, fred(46, 700), (120, 30, 110)); im.alpha_composite(ta, (148, 40))
        tb = text_img(b, fred(30, 600), (232, 70, 160)); im.alpha_composite(tb, (150, 96))
        gb = badge_img(g, "")
        gb = gb.resize((150, 150), Image.LANCZOS); im.alpha_composite(gb, (625, 10))
        _cc[k] = im
    return _cc[k]

# ---------------------------------------------------------------- video sources
def reader(src, t, dur, blur=False):
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}"
    if blur: vf += ",gblur=sigma=28,eq=brightness=0.04:saturation=1.1"
    cmd = ["ffmpeg", "-v", "error", "-ss", str(t), "-i", SRC[src], "-t", str(dur + 0.2), "-vf", vf, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    return subprocess.Popen(cmd, stdout=subprocess.PIPE)

_LOGO = None
def logo_img():
    """Logo Collectina (PNG transparent) avec contour blanc + halo rose pour ressortir sur la vidéo."""
    global _LOGO
    if _LOGO is None:
        from PIL import ImageFilter
        lg = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "logo_collectina.png")).convert("RGBA")
        lg = lg.crop(lg.getbbox())
        w = 860; lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
        pad = 40; c = Image.new("RGBA", (lg.width + 2 * pad, lg.height + 2 * pad), (0, 0, 0, 0)); c.paste(lg, (pad, pad), lg)
        a = c.getchannel("A")
        glow = Image.new("RGBA", c.size, (255, 60, 200, 0)); glow.putalpha(a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.8)))
        white = Image.new("RGBA", c.size, (255, 255, 255, 0)); white.putalpha(a.filter(ImageFilter.MaxFilter(13)))
        out = Image.alpha_composite(glow, white); _LOGO = Image.alpha_composite(out, c)
    return _LOGO

def overlay(t):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # intro title
    if t < 2.15:
        p = ease_out_back(clamp((t - 0.15) / 0.5), 1.8)
        hp = ease_out_back(clamp((t - 0.05) / 0.45), 2.4)
        paste_c(ov, _hrt(), W / 2, 700 + math.sin(t * 5) * 6, scale=hp)
        paste_c(ov, logo_img(), W / 2, 900, scale=p)
        paste_c(ov, text_img("le Golden Museum", fred(54, 600), (255, 236, 250), stroke=3, stroke_fill=(255, 110, 210), glow=((255, 60, 200, 255), 12, 4)), W / 2, 1050, alpha=clamp((t - 0.6) / 0.3))
        for (x, y, d0) in [(250, 820, 0.4), (840, 980, 0.6), (300, 1120, 0.8), (800, 760, 0.5)]:
            a = clamp((t - d0) / 0.2) * (0.6 + 0.4 * math.sin(t * 9 + x))
            paste_c(ov, _spark(), x, y, alpha=a)
    for (a, b, l1, l2) in NEON:
        if a <= t < b:
            p = ease_out_back(clamp((t - a) / 0.3), 2.2); out = clamp((t - (b - 0.15)) / 0.15)
            paste_c(ov, neon_img(l1), W / 2, 330, scale=p, alpha=1 - out)
            paste_c(ov, neon_img(l2), W / 2, 500, scale=ease_out_back(clamp((t - a - 0.08) / 0.3), 2.2), alpha=1 - out)
    for (a, b, txt, x, y, ang) in STICKERS:
        if a <= t < b:
            p = ease_out_back(clamp((t - a) / 0.3), 2.6); out = clamp((t - (b - 0.12)) / 0.12)
            paste_c(ov, sticker_img(txt), x, y + math.sin((t - a) * 3) * 5, scale=p * (1 - 0.3 * out), angle=ang, alpha=1 - out)
    for (a, b, num, lab, x, y) in BADGES:
        if a <= t < b:
            p = ease_out_back(clamp((t - a) / 0.35), 2.8); out = clamp((t - (b - 0.1)) / 0.1)
            paste_c(ov, badge_img(num, lab), x, y, scale=p * 1.15, angle=math.sin((t - a) * 4) * 4, alpha=1 - out)
    for (a, b, ti, su) in PLATES:
        if a <= t < b:
            p = ease_out_back(clamp((t - a) / 0.35), 1.7)
            paste_c(ov, plate_img(ti, su), W / 2, 1730 + (1 - p) * 300)
    for (a, b, seg) in CAPS:
        if a <= t < b:
            n = sum(1 for (ws, _) in seg if ws <= t + 0.03)
            if n == 0: continue
            pop = ease_out_back(clamp((t - a) / 0.18), 2.0)
            onplate = any(pa <= t < pb for pa, pb, _, _ in PLATES)
            ci = caption_img(seg, n); fit = min(1.0, 940 / ci.width)
            paste_c(ov, ci, W / 2, 1480 if onplate else 1520, scale=(0.85 + 0.15 * pop) * fit)
    for (a, b, lines) in SWIRLS:
        if a <= t < b:
            ov.alpha_composite(swirl(t, a, b, lines))
    if t >= END_MAIN + 1.4:
        paste_c(ov, sticker_img('bêtisier'), 300, 260 + math.sin(t * 3) * 5, scale=1.1, angle=-6)
    if EC <= t < END_MAIN + 0.4:
        ov.alpha_composite(endcard(t, EC + 0.05))
    for f in FLASHES:
        if f - 0.05 <= t < f + 0.12:
            q = 1 - abs(t - (f + 0.02)) / 0.12
            fl = Image.new("RGBA", (W, H), (255, 170, 225, int(230 * clamp(q))))
            ov.alpha_composite(fl)
    ov.alpha_composite(FRAME)
    return ov
_m = {}
def _hrt():
    if "h" not in _m:
        h = heart(150, (0, 0, 0, 0), (255, 236, 250), 14)
        im = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); im.alpha_composite(h, (75, 75))
        g = im.filter(ImageFilter.GaussianBlur(14)); g2 = Image.new("RGBA", im.size, (255, 60, 200, 0)); g2.putalpha(g.getchannel("A"))
        out = Image.alpha_composite(g2, g2); out = Image.alpha_composite(out, im); _m["h"] = out
    return _m["h"]
def _spark():
    if "s" not in _m:
        im = Image.new("RGBA", (60, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.polygon([(30, 4), (35, 25), (56, 30), (35, 35), (30, 56), (25, 35), (4, 30), (25, 25)], fill=(255, 255, 255))
        _m["s"] = im
    return _m["s"]

# ---------------------------------------------------------------- audio
def build_audio(path):
    sr = 48000
    vo = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{S}/build/vo_parts.wav", "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True).stdout
    vo = np.frombuffer(vo, dtype=np.float32)
    n = int(DUR * sr); mix = np.zeros(n, dtype=np.float32)
    o = int(VO_OFF * sr); mix[o:o + len(vo)] += vo[: n - o]
    rng = np.random.default_rng(1)
    def whoosh(t, d=0.55, g=0.22):
        L = int(d * sr); x = rng.standard_normal(L).astype(np.float32)
        env = np.sin(np.linspace(0, np.pi, L)) ** 2
        # moving one-pole lowpass for a sweep
        y = np.zeros(L, np.float32); a = np.linspace(0.02, 0.35, L); acc = 0.0
        for i in range(L): acc += a[i] * (x[i] - acc); y[i] = acc
        y = y / (np.abs(y).max() + 1e-9) * env * g
        s = int(t * sr); mix[s:s + L] += y[: max(0, n - s)]
    def pop(t, g=0.18, f0=900):
        L = int(0.09 * sr); tt = np.arange(L) / sr
        y = np.sin(2 * np.pi * (f0 * tt + 2500 * tt ** 2)) * np.exp(-tt * 45) * g
        s = int(t * sr); mix[s:s + L] += y[: max(0, n - s)].astype(np.float32)
    def chime(t, g=0.10):
        for k, f in enumerate([1318.5, 1568, 2093]):
            L = int(0.7 * sr); tt = np.arange(L) / sr; y = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 5) * g
            s = int((t + k * 0.08) * sr); mix[s:s + L] += y[: max(0, n - s)].astype(np.float32)
    for vsrc, vst, af, mapping, lines in BLOOPS:
        for a0, a1, o in mapping:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a0), "-i", af, "-t", str(a1 - a0), "-vn", "-af", "loudnorm=I=-15:TP=-1.5", "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True).stdout
            x = np.frombuffer(raw, dtype=np.float32).copy(); L = len(x); f = min(L // 4, int(0.015 * sr))
            if f: x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
            s0 = int(o * sr); mix[s0:s0 + L] += x[: max(0, n - s0)]
    for a, b, _ in SWIRLS: whoosh(a - 0.05, 0.6, 0.25)
    for f in FLASHES: whoosh(f - 0.2, 0.4, 0.14)
    for a, *_ in STICKERS: pop(a, 0.14, 1000)
    for a, *_ in BADGES: pop(a, 0.16, 700)
    for a, *_ in NEON: chime(a, 0.06)
    chime(0.1, 0.07)
    pop(END_MAIN + 1.45, 0.16, 900)
    for k in range(3): pop(EC + 0.4 + k * 0.18, 0.12, 800 + k * 150)
    pop(EC + 1.2, 0.14, 1100); pop(EC + 1.65, 0.14, 1200); chime(EC + 1.65, 0.06)
    mix = np.clip(mix, -1, 1)
    st = np.repeat(mix[:, None], 2, axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((st * 32767).astype(np.int16).tobytes())

def main():
    aud = f"{S}/build/mix.wav"; build_audio(aud)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", aud,
                            "-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                            "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    fi = 0
    total = int(round(DUR * FPS))
    for (a, b, src, st, mode) in SHOTS:
        nfr = int(round(b * FPS)) - int(round(a * FPS))
        rd = reader(src, st, b - a, blur=(mode in ("blur",)))
        intro_blur = mode == "intro"
        last = None
        for k in range(nfr):
            t = fi / FPS
            raw = rd.stdout.read(W * H * 3)
            if len(raw) == W * H * 3: last = raw
            fr = Image.frombytes("RGB", (W, H), last).convert("RGBA")
            lt = k / FPS
            z = 1.0
            sm = 0.5 - 0.5 * math.cos(math.pi * min(lt / (b - a), 1.0))   # mouvement doux, sans à-coup
            cam_dir = 1 if int(a * 10) % 2 else -1
            if mode == "punch": z = 1.04 + 0.02 * sm
            if mode in ("intro", "blur"): z = 1.0 + 0.03 * lt / (b - a)
            if mode == "shake": z = 1.04 + 0.02 * sm
            if z != 1.0:
                cw, ch = int(W / z), int(H / z)
                ox = oy = 0
                if mode in ("punch", "shake"): ox = int(cam_dir * 22 * (2 * sm - 1))
                x0 = min(max((W - cw) // 2 + ox, 0), W - cw); y0 = min(max((H - ch) // 2 + oy, 0), H - ch)
                fr = fr.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR)
            if intro_blur:
                bl = max(0.0, 1 - clamp((t - 1.6) / 0.5))
                if bl > 0:
                    fr = fr.filter(ImageFilter.GaussianBlur(4 + 14 * bl))
                    tint = Image.new("RGBA", (W, H), (60, 10, 60, int(90 * bl))); fr.alpha_composite(tint)
            if mode == "shake":
                g = fr.convert("L").convert("RGBA"); fr = Image.blend(fr, g, 0.25)
            if mode == "blur":
                fr.alpha_composite(Image.new("RGBA", (W, H), (255, 180, 230, 60)))
            fr.alpha_composite(overlay(t))
            enc.stdin.write(fr.convert("RGB").tobytes())
            fi += 1
            if fi % 60 == 0: print(f"{fi}/{total}", flush=True)
        rd.stdout.close(); rd.wait()
    enc.stdin.close(); enc.wait()
    print("done", OUT)

if __name__ == "__main__":
    if "--caps" in sys.argv:
        for c in CAPS: print(f"{c[0]:.2f}-{c[1]:.2f}", " ".join(w for _, w in c[2]))
        sys.exit()
    if "--still" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")]
        for t in ts:
            sh = [s for s in SHOTS if s[0] <= t < s[1]][0]
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(sh[3] + t - sh[0]), "-i", SRC[sh[2]], "-frames:v", "1", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            fr = Image.frombytes("RGB", (W, H), raw).convert("RGBA"); fr.alpha_composite(overlay(t))
            fr.convert("RGB").resize((360, 640)).save(f"{S}/build/still_{t:.2f}.png")
        sys.exit()
    main()
