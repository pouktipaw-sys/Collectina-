"""Devine la carte, v2 « pop motion » : un fond de couleur par carte, dessins blancs au trait qui flottent,
grands rubans clairs qui tournent, couleur suivante qui coule du haut, cartes penchées dans les coins.
Même minutage et même voix que montage_devine.py.
Usage : python3 montage_devine_v2.py SORTIE.mp4 [--preview]
"""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import montage_devine as V1
from montage_devine import (CARDS, INTRO, CLUE, SEG, OUTRO, T_END, FPS, W, H, K, PREVIEW, D, S,
                            clamp, ease_out, ease_io, back, text_w, wrap, build_audio)

OUT = sys.argv[1] if len(sys.argv) > 1 else f"{D}/devine_v2.mp4"
ANTON = f"{S}/fonts/anton/package/files/anton-latin-400-normal.woff"
def anton(sz): return ImageFont.truetype(ANTON, int(sz * K))
inter = V1.inter
WHITE = (255, 255, 255); INK = (22, 22, 26)

COLORS = [(240, 128, 182), (214, 66, 52), (247, 196, 52), (243, 132, 44), (72, 78, 168), (74, 190, 228)]
INTRO_COL = (176, 146, 222)
MYSTERY_CYCLE = [(240, 128, 182), (150, 120, 226), (74, 190, 228), (120, 214, 170), (250, 214, 70), (243, 132, 44), (226, 80, 70)]
DOODLES = [["heart", "note", "bubble", "note"], ["flame", "mountain", "bubble", "flame"], ["drop", "spiral", "question", "bubble"],
           ["flame", "leaf", "star", "bubble"], ["sparkle", "star", "leaf", "sparkle"], ["snow", "sparkle", "drop", "snow"]]

def lighten(c, a): return tuple(int(v + (255 - v) * a) for v in c)
def darken(c, a): return tuple(int(v * (1 - a)) for v in c)

# ---------------------------------------------------------------- dessins au trait
def doodle(kind, size):
    s = int(size * K * 2); im = Image.new("RGBA", (s, s)); d = ImageDraw.Draw(im)
    lw = max(2, int(5 * K * 2)); c = s / 2; r = s * 0.4
    def poly(pts, close=True):
        pts = [(c + x * r, c + y * r) for x, y in pts]
        if close: pts.append(pts[0])
        d.line(pts, fill=WHITE, width=lw, joint="curve")
    T = np.linspace(0, 2 * math.pi, 80)
    if kind == "heart":
        poly([(16 * math.sin(t) ** 3 / 17, -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17) for t in T])
    elif kind == "note":
        d.ellipse([c - r * 0.75, c + r * 0.35, c - r * 0.05, c + r * 0.85], outline=WHITE, width=lw)
        d.line([(c - r * 0.07, c + r * 0.6), (c - r * 0.07, c - r * 0.85), (c + r * 0.6, c - r * 0.55), (c + r * 0.6, c - r * 0.15)], fill=WHITE, width=lw)
    elif kind == "bubble":
        d.ellipse([c - r * 0.5, c - r * 0.5, c + r * 0.5, c + r * 0.5], outline=WHITE, width=lw)
    elif kind == "star":
        poly([(math.cos(-math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45), math.sin(-math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45)) for k in range(10)])
    elif kind == "sparkle":
        poly([(math.cos(k * math.pi / 4) * (1 if k % 2 == 0 else 0.22), math.sin(k * math.pi / 4) * (1 if k % 2 == 0 else 0.22)) for k in range(8)])
    elif kind == "flame":
        poly([(0.62 * math.sin(t) * (math.sin(t / 2) ** 1.5) * (1 + 0.12 * math.sin(5 * t)), -math.cos(t) * 0.95) for t in T])
        d.line([(c, c + r * 0.6), (c + r * 0.12, c + r * 0.15), (c - r * 0.05, c - r * 0.2)], fill=WHITE, width=lw)
    elif kind == "drop":
        poly([(0.6 * math.sin(t) * (math.sin(t / 2) ** 1.2), -math.cos(t) * 0.9) for t in T])
    elif kind == "mountain":
        poly([(-1, 0.7), (-0.2, -0.75), (0.15, -0.2), (0.4, -0.5), (1, 0.7)])
        d.line([(c - r * 0.5, c - r * 0.2), (c - r * 0.3, c), (c - r * 0.15, c - r * 0.18), (c + r * 0.05, c + r * 0.05)], fill=WHITE, width=lw)
    elif kind == "leaf":
        a = [(math.cos(t) * 0.9, math.sin(t) * 0.42 * math.sin(t / 2 + 0.0) ** 0) for t in np.linspace(0, math.pi, 40)]
        top = [(x, -abs(y)) for x, y in a]; bot = [(x, abs(y)) for x, y in reversed(a)]
        poly(top + bot)
        d.line([(c - r * 0.9, c), (c + r * 0.9, c)], fill=WHITE, width=lw)
        for k in (-0.4, 0.0, 0.4):
            d.line([(c + r * k, c), (c + r * (k + 0.25), c - r * 0.25)], fill=WHITE, width=lw)
    elif kind == "snow":
        for k in range(6):
            a = k * math.pi / 3; ca, sa = math.cos(a), math.sin(a)
            d.line([(c, c), (c + ca * r, c + sa * r)], fill=WHITE, width=lw)
            for f in (0.55,):
                bx, by = c + ca * r * f, c + sa * r * f
                for sgn in (-1, 1):
                    b = a + sgn * 0.7
                    d.line([(bx, by), (bx + math.cos(b) * r * 0.3, by + math.sin(b) * r * 0.3)], fill=WHITE, width=lw)
    elif kind == "spiral":
        pts = [(math.cos(t) * t / 14, math.sin(t) * t / 14) for t in np.linspace(0, 13, 120)]
        poly(pts, close=False)
    elif kind == "question":
        f = ImageFont.truetype(ANTON, int(s * 0.8))
        w_ = d.textbbox((0, 0), "?", font=f)[2]
        d.text((c - w_ / 2, s * 0.02), "?", font=f, fill=(0, 0, 0, 0), stroke_width=lw // 2 + 1, stroke_fill=WHITE)
    return im.resize((s // 2, s // 2), Image.LANCZOS)

rng = np.random.default_rng(7)
SPOTS = [(0.12, 0.17), (0.86, 0.15), (0.08, 0.40), (0.92, 0.36), (0.15, 0.60), (0.88, 0.58), (0.78, 0.80), (0.22, 0.80), (0.50, 0.07), (0.62, 0.92)]
def make_layout(i):
    lay = []
    for j, (x, y) in enumerate(SPOTS):
        kind = DOODLES[i][j % 4]
        sz = rng.uniform(140, 230) if kind not in ("bubble",) else rng.uniform(60, 100)
        lay.append(dict(img=doodle(kind, sz), x=(x + rng.uniform(-0.03, 0.03)) * W, y=(y + rng.uniform(-0.02, 0.02)) * H,
                        rot0=rng.uniform(-25, 25), spin=rng.uniform(-14, 14), ph=rng.uniform(0, 6.28), delay=j * 0.05))
    return lay
LAYOUTS = [make_layout(i) for i in range(len(CARDS))]
QLAYOUT = [dict(img=doodle("question" if j % 2 == 0 else "bubble", 150 if j % 2 == 0 else 70), x=x * W, y=y * H, rot0=rng.uniform(-20, 20),
                spin=rng.uniform(-10, 10), ph=rng.uniform(0, 6.28), delay=j * 0.04) for j, (x, y) in enumerate(SPOTS)]

def draw_doodles(fr, lay, t, p):
    for o in lay:
        q = back((p - o["delay"]) / 0.35)
        if q <= 0.02: continue
        im = o["img"]
        if q != 1: im = im.resize((max(1, int(im.width * q)), max(1, int(im.height * q))))
        im = im.rotate(o["rot0"] + o["spin"] * t, resample=Image.BICUBIC, expand=True)
        y = o["y"] + math.sin(t * 1.6 + o["ph"]) * 14 * K
        fr.alpha_composite(im, (int(o["x"] - im.width / 2), int(y - im.height / 2)))

# ---------------------------------------------------------------- rubans clairs qui tournent
def ribbons(fr, col, t):
    lay = Image.new("RGBA", fr.size); d = ImageDraw.Draw(lay)
    c = lighten(col, 0.35) + (120,)
    cx, cy = W / 2, H * 0.43
    for k, (R, w_, sp, span) in enumerate([(0.62, 70, 22, 150), (0.42, 50, -30, 120), (0.80, 40, 15, 100)]):
        R *= W; a0 = t * sp + k * 120
        d.arc([cx - R, cy - R * 1.15, cx + R, cy + R * 1.15], a0, a0 + span, fill=c, width=int(w_ * K))
    fr.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3 * K)))

# ---------------------------------------------------------------- cartes
CW = int(540 * K)
def prep(im):
    ch = int(im.height * CW / im.width); im = im.resize((CW, ch), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, CW - 1, ch - 1], radius=int(20 * K), fill=255)
    im.putalpha(m); return im
CARD = [prep(Image.open(f"{D}/{c[0]}.png").convert("RGB")) for c in CARDS]

def mystery_card():
    w_, h_ = CW, int(CW * 1.6)
    im = Image.new("RGBA", (w_, h_)); d = ImageDraw.Draw(im)
    g = np.linspace(0, 1, h_)[:, None]
    arr = (np.array([238, 238, 242])[None, None, :] * (1 - g[..., None] * 0.15)).repeat(w_, 1).astype(np.uint8)
    base = Image.fromarray(arr).convert("RGBA")
    m = Image.new("L", (w_, h_), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w_ - 1, h_ - 1], radius=int(20 * K), fill=255)
    base.putalpha(m); d = ImageDraw.Draw(base)
    d.rounded_rectangle([int(14 * K), int(14 * K), w_ - int(14 * K), h_ - int(14 * K)], radius=int(14 * K), outline=INK, width=max(2, int(5 * K)))
    d.rectangle([int(40 * K), int(40 * K), w_ - int(40 * K), int(190 * K)], fill=WHITE, outline=INK, width=max(2, int(4 * K)))
    f = anton(90); tw = text_w(d, "???", f); d.text(((w_ - tw) / 2, int(52 * K)), "???", font=f, fill=INK)
    fq = anton(120)
    for k in range(9):
        x = int(w_ * (0.2 + 0.3 * (k % 3))); y = int(h_ * (0.33 + 0.2 * (k // 3)))
        d.text((x - int(28 * K), y - int(70 * K)), "?", font=fq, fill=INK)
    for k in range(7):  # traits en biais
        x = int(w_ * rng.uniform(0.1, 0.9)); y = int(h_ * rng.uniform(0.3, 0.9))
        d.line([(x, y), (x + int(30 * K), y - int(50 * K))], fill=INK, width=max(2, int(4 * K)))
    return base
MYST = mystery_card()

def shadowed(im, blur=0):
    pad = int(60 * K)
    c = im.filter(ImageFilter.GaussianBlur(blur * K)) if blur > 0.3 else im
    if blur > 0.3: c.putalpha(im.getchannel("A"))
    sh = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad))
    a = im.getchannel("A").point(lambda v: int(v * 0.45))
    blk = Image.new("RGBA", im.size, (20, 10, 30, 255)); blk.putalpha(a)
    sh.alpha_composite(blk, (pad + int(10 * K), pad + int(26 * K)))
    sh = sh.filter(ImageFilter.GaussianBlur(int(22 * K)))
    sh.alpha_composite(c, (pad, pad))
    return sh

def place(fr, im, cx, cy, scale=1.0, rot=0.0):
    if scale != 1.0: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

SH_CARD = [shadowed(c) for c in CARD]
SH_MYST = shadowed(MYST)
CORNER = 0.62
def corners(fr, i, t, enter):
    # bas gauche : la carte précédente (déjà révélée) sinon une mystère ; bas droite : une mystère
    left = SH_CARD[i - 1] if i > 0 else SH_MYST
    dy = (1 - enter) * 300 * K
    place(fr, left, -0.02 * W, H * 0.95 + dy + math.sin(t * 1.4) * 8 * K, CORNER, -38)
    place(fr, SH_MYST, 1.02 * W, H * 0.96 + dy + math.sin(t * 1.4 + 1) * 8 * K, CORNER, 34)

# ---------------------------------------------------------------- étiquettes
def tag(fr, text, cx, cy, size=64, p=1.0, rot=0.0, sub=None):
    if p <= 0.01: return
    f = anton(size); d0 = ImageDraw.Draw(fr)
    tw = text_w(d0, text, f); pw, ph = int(tw + 90 * K), int(size * 1.75 * K)
    if sub: ph += int(44 * K)
    im = Image.new("RGBA", (pw + int(16 * K), ph + int(16 * K)))
    d = ImageDraw.Draw(im)
    d.rectangle([int(10 * K), int(10 * K), pw + int(10 * K), ph + int(10 * K)], fill=(0, 0, 0, 60))
    d.rectangle([0, 0, pw, ph], fill=WHITE)
    m = int(12 * K); d.rectangle([m, m, pw - m, ph - m], outline=INK, width=max(2, int(4 * K)))
    d.text(((pw - tw) / 2, int(size * 0.28 * K)), text, font=f, fill=INK)
    if sub:
        fs = inter(28, 700); sw = text_w(d, sub, fs)
        d.text(((pw - sw) / 2, ph - int(70 * K)), sub, font=fs, fill=INK)
    place(fr, im, cx, cy, back(p), rot)

def clue_box(fr, n, text, cx, cy, p, big_=True, rot=0.0):
    if p <= 0.01: return
    f = inter(40 if big_ else 28, 800); d0 = ImageDraw.Draw(fr)
    maxw = int(800 * K) if big_ else int(760 * K)
    lines = wrap(d0, text, f, maxw - int(120 * K))
    lh = int((52 if big_ else 36) * K)
    bw = max(text_w(d0, l, f) for l in lines) + int(150 * K); bh = len(lines) * lh + int((44 if big_ else 30) * K)
    im = Image.new("RGBA", (bw + int(12 * K), bh + int(12 * K))); d = ImageDraw.Draw(im)
    d.rounded_rectangle([int(8 * K), int(8 * K), bw + int(8 * K), bh + int(8 * K)], radius=bh // 2 if len(lines) == 1 else int(30 * K), fill=INK)
    d.rounded_rectangle([0, 0, bw, bh], radius=bh // 2 if len(lines) == 1 else int(30 * K), fill=WHITE, outline=INK, width=max(2, int(4 * K)))
    r = int((30 if big_ else 21) * K); ccx = int(26 * K) + r; ccy = bh // 2
    d.ellipse([ccx - r, ccy - r, ccx + r, ccy + r], fill=INK)
    fn = anton(36 if big_ else 26); nw = text_w(d, str(n), fn)
    d.text((ccx - nw / 2, ccy - int((27 if big_ else 19) * K)), str(n), font=fn, fill=WHITE)
    y = (bh - len(lines) * lh) / 2 - int(4 * K)
    for j, l in enumerate(lines): d.text((ccx + r + int(22 * K), y + j * lh), l, font=f, fill=INK)
    place(fr, im, cx, cy, back(p) if big_ else 1.0, rot)

def grade_stamp(fr, cx, cy, grade, mention, p):
    if p <= 0.01: return
    s = int(230 * K); im = Image.new("RGBA", (s, s)); d = ImageDraw.Draw(im); c = s // 2; r = int(100 * K)
    d.ellipse([c - r + int(8 * K), c - r + int(8 * K), c + r + int(8 * K), c + r + int(8 * K)], fill=(0, 0, 0, 70))
    d.ellipse([c - r, c - r, c + r, c + r], fill=INK, outline=WHITE, width=max(2, int(6 * K)))
    fg = anton(92 if len(grade) < 3 else 80); gw = text_w(d, grade, fg); d.text((c - gw / 2, c - int(78 * K)), grade, font=fg, fill=WHITE)
    fm = inter(24, 800); mw = text_w(d, mention, fm); d.text((c - mw / 2, c + int(36 * K)), mention, font=fm, fill=WHITE)
    place(fr, im, cx, cy, back(p), -12 + 25 * (1 - ease_out(p)))

def dots(fr, k_on, col):
    d = ImageDraw.Draw(fr)
    for k in range(3):
        cx = W // 2 + (k - 1) * int(44 * K); cy = int(H - 60 * K); r = int(11 * K)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE if k < k_on else darken(col, 0.25), outline=WHITE, width=max(1, int(3 * K)))

# ---------------------------------------------------------------- coulée de couleur
def drip_mask(p, seed):
    """p 0→1 : la couleur coule du haut avec des gouttes, jusqu'à tout couvrir."""
    r_ = np.random.default_rng(seed)
    xs = np.arange(W)
    base = (-0.25 + 1.45 * ease_io(p)) * H
    edge = base + 18 * K * np.sin(xs / W * 2 * math.pi * 2 + seed)
    for _ in range(7):
        x0 = r_.uniform(0, W); wd = r_.uniform(40, 90) * K; ln = r_.uniform(0.1, 0.32) * H
        edge = np.maximum(edge, base + ln * np.exp(-((xs - x0) / wd) ** 4))
    yy = np.arange(H)[:, None]
    return Image.fromarray(((yy < edge[None, :]) * 255).astype(np.uint8))

# ---------------------------------------------------------------- scènes
CY = int(800 * K)
def card_scene(i, tl, t):
    col = COLORS[i]
    fr = Image.new("RGBA", (W, H), col + (255,))
    ribbons(fr, col, t)
    k = min(2, int(tl // CLUE)) if tl < 3 * CLUE else 3
    draw_doodles(fr, LAYOUTS[i] if tl >= CLUE else QLAYOUT, t, (tl - (CLUE if tl >= CLUE else 0.1)) / 1.0)
    enter = ease_out(tl / 0.5)
    corners(fr, i, t, enter)
    tag(fr, "DEVINE LA CARTE", W / 2, int(150 * K), 58, 1.0, 0, None)
    d = ImageDraw.Draw(fr); fc = anton(34); s_ = f"{i + 1}/{len(CARDS)}"
    d.text((W - int(70 * K) - text_w(d, s_, fc), int(128 * K)), s_, font=fc, fill=WHITE)
    bob = math.sin(t * 1.5) * 12 * K; rot = 3 * math.sin(t * 1.1)
    yin = (1 - enter) * -H * 0.7
    rin = (1 - enter) * 25
    if tl < 3 * CLUE:
        levels = [38, 22, 10]; prev = levels[k - 1] if k else levels[0]
        blur = prev + (levels[k] - prev) * ease_out((tl - k * CLUE) / 0.3)
        place(fr, shadowed(CARD[i], blur), W / 2, CY + bob + yin, 1.0, rot + rin)
        # indices : les anciens en petit au-dessus, le courant en grand
        y = int(1330 * K)
        for j in range(k):
            clue_box(fr, j + 1, CARDS[i][4][j], W / 2, y, 1, big_=False, rot=0)
            y += int(78 * K)
        clue_box(fr, k + 1, CARDS[i][4][k], W / 2, y + int(30 * K), (tl - k * CLUE) / 0.35, True, rot=-2 if k % 2 else 2)
        dots(fr, k + 1, col)
    else:
        rl = tl - 3 * CLUE
        pop = 1 + 0.08 * math.sin(math.pi * clamp(rl / 0.35))
        place(fr, SH_CARD[i], W / 2, CY + bob, pop, rot * ease_out(rl / 0.4))
        grade_stamp(fr, W / 2 + CW / 2 - int(10 * K), CY - int(360 * K), CARDS[i][2], CARDS[i][3], (rl - 0.25) / 0.4)
        tag(fr, CARDS[i][1], W / 2, int(1410 * K), 92, (rl - 0.1) / 0.4, -3)
        dots(fr, 3, col)
        if rl < 0.1: fr = Image.blend(fr, Image.new("RGBA", fr.size, (255, 255, 255, 255)), 0.75 * (1 - rl / 0.1))
    return fr

def mystery_scene(t, tl, title=True):
    col = MYSTERY_CYCLE[int(tl / 0.16) % len(MYSTERY_CYCLE)] if tl > 0.9 else INTRO_COL
    fr = Image.new("RGBA", (W, H), col + (255,))
    ribbons(fr, col, t)
    draw_doodles(fr, QLAYOUT, t, tl / 1.0)
    p = back((tl - 0.1) / 0.5)
    place(fr, SH_MYST, W / 2, CY + int(40 * K) + math.sin(t * 1.5) * 12 * K + (1 - ease_out((tl - 0.1) / 0.5)) * H * 0.6, 1.0, 3 * math.sin(t * 1.1))
    if title:
        tag(fr, "DEVINE LA CARTE", W / 2, int(1420 * K), 100, tl / 0.45, -3, "3 indices · 6 cartes gradées")
    return fr

def outro_scene(t, tl):
    col = MYSTERY_CYCLE[int(tl / 0.2) % len(MYSTERY_CYCLE)] if tl > 1.6 else INTRO_COL
    fr = Image.new("RGBA", (W, H), col + (255,))
    ribbons(fr, col, t)
    draw_doodles(fr, QLAYOUT, t, tl / 1.0)
    for k in range(6):  # éventail des 6 cartes
        p = ease_out((tl - 0.15 - k * 0.07) / 0.45)
        if p <= 0.01: continue
        a = (k - 2.5) * 11
        cx = W / 2 + (k - 2.5) * 120 * K; cy = int(900 * K) + abs(k - 2.5) * 22 * K + (1 - p) * H * 0.5
        place(fr, SH_CARD[k], cx, cy, 0.72, -a)
    tag(fr, "T'EN AS TROUVÉ COMBIEN ?", W / 2, int(300 * K), 66, (tl - 0.05) / 0.4, 2)
    tag(fr, "DIS-LE EN COMMENTAIRE", W / 2, int(1470 * K), 46, (tl - 0.9) / 0.4, -2)
    p = back((tl - 1.4) / 0.4)
    if p > 0.01:
        fb = anton(80); d0 = ImageDraw.Draw(fr); s_ = "ABONNE-TOI"; tw = text_w(d0, s_, fb)
        bw, bh = tw + int(120 * K), int(150 * K)
        pill = Image.new("RGBA", (bw + int(12 * K), bh + int(12 * K))); pd = ImageDraw.Draw(pill)
        pd.rounded_rectangle([int(10 * K), int(10 * K), bw + int(10 * K), bh + int(10 * K)], radius=bh // 2, fill=INK)
        pd.rounded_rectangle([0, 0, bw, bh], radius=bh // 2, fill=WHITE, outline=INK, width=max(2, int(5 * K)))
        pd.text((int(60 * K), int(18 * K)), s_, font=fb, fill=INK)
        place(fr, pill, W / 2, int(1680 * K), p, 0)
    return fr

def scene(t):
    if t < INTRO: return mystery_scene(t, t)
    if t >= T_END - OUTRO: return outro_scene(t, t - (T_END - OUTRO))
    i = int((t - INTRO) // SEG); return card_scene(i, t - INTRO - i * SEG, t)

DRIP = 0.5
def frame(t):
    fr = scene(t)
    # coulée de la couleur suivante sur la fin de chaque scène
    bounds = [INTRO + i * SEG for i in range(len(CARDS))] + [T_END - OUTRO]
    for j, b in enumerate(bounds):
        if b - DRIP <= t < b:
            col = COLORS[j] if j < len(CARDS) else INTRO_COL
            m = drip_mask((t - (b - DRIP)) / DRIP, j + 3)
            fr.paste(Image.new("RGBA", fr.size, col + (255,)), (0, 0), m)
    return fr

if __name__ == "__main__":
    wav = f"{D}/audio.wav"; build_audio(wav)
    enc = ["-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "slow", "-crf", "26" if PREVIEW else "17", "-pix_fmt", "yuv420p"]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wav, *enc, "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f_ in range(int(T_END * FPS)):
        p.stdin.write(frame(f_ / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    print(OUT, T_END)
