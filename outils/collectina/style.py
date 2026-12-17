"""Bibliothèque de style Collectina : tous les éléments maison réutilisables.

Format : vertical 1080x1920. Tous les éléments renvoient des images PIL RGBA à coller avec paste_c().
- FRAME : cadre néon rose (à coller en dernier, au-dessus de tout)
- caption_img(seg, n) : sous-titre mot par mot (seg = [(t, mot), ...], n = nb de mots visibles) ;
  un mot est rose s'il est dans KEY ou s'il commence par '*'
- sticker_img(txt) : sticker rose avec cœur (à coller en biais : angle -5..5)
- badge_img(note, label) : pastille de note ronde (ex. "9.5", "MINT") ou numéro de candidate
- plate_img(titre, sous_titre) : bandeau nom de carte
- neon_img(txt) : texte néon rose
- swirl(t, t0, t1, lignes) : transition spirale violette avec lettres qui rebondissent
- logo_img() : logo Collectina avec halo
- endcard(t, t0, titre, sous_titre, rows) : carte « bulletin » de fin + « abonne-toi »
- flash_sparkles(ov, t, f, cx, cy) : flash rose + étincelles au moment d'une apparition
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "assets")
FONTS = os.path.join(ASSETS, "fonts")
def fred(sz, w=700): return ImageFont.truetype(os.path.join(FONTS, f"fredoka-latin-{w}-normal.woff"), sz)
def luck(sz): return ImageFont.truetype(os.path.join(FONTS, "luckiest-guy-latin-400-normal.woff"), sz)
def chewy(sz): return ImageFont.truetype(os.path.join(FONTS, "chewy-latin-400-normal.woff"), sz)

PINK = (255, 92, 190); HOT = (242, 57, 154); LIGHT = (255, 214, 240); CREAM = (255, 246, 232)
PURPLE = (75, 22, 112); YEL = (255, 196, 70)
KEY = set()   # mots clés en rose dans les sous-titres (modifiable : style.KEY = {...})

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
            col = PINK if (p in KEY or p.startswith('*')) else (255, 255, 255)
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

# ---------------------------------------------------------------- logo
_LOGO = None
def logo_img(width=860):
    """Logo Collectina (PNG transparent) avec contour blanc + halo rose."""
    global _LOGO
    if _LOGO is None:
        lg = Image.open(os.path.join(ASSETS, "logo_collectina.png")).convert("RGBA")
        lg = lg.crop(lg.getbbox())
        lg = lg.resize((width, int(lg.height * width / lg.width)), Image.LANCZOS)
        pad = 40; c = Image.new("RGBA", (lg.width + 2 * pad, lg.height + 2 * pad), (0, 0, 0, 0)); c.paste(lg, (pad, pad), lg)
        a = c.getchannel("A")
        glow = Image.new("RGBA", c.size, (255, 60, 200, 0)); glow.putalpha(a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.8)))
        white = Image.new("RGBA", c.size, (255, 255, 255, 0)); white.putalpha(a.filter(ImageFilter.MaxFilter(13)))
        _LOGO = Image.alpha_composite(Image.alpha_composite(glow, white), c)
    return _LOGO

# ---------------------------------------------------------------- étincelles + flash
_m = {}
def spark():
    if "s" not in _m:
        im = Image.new("RGBA", (60, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.polygon([(30, 4), (35, 25), (56, 30), (35, 35), (30, 56), (25, 35), (4, 30), (25, 25)], fill=(255, 255, 255))
        _m["s"] = im
    return _m["s"]
_spark = spark

def flash_sparkles(ov, t, f, cx=W / 2, cy=960):
    """Flash rose bref à l'instant f, puis 10 étincelles qui s'écartent autour de (cx, cy)."""
    if f - 0.04 <= t < f + 0.14:
        q = 1 - abs(t - (f + 0.03)) / 0.12
        ov.alpha_composite(Image.new("RGBA", (W, H), (255, 170, 225, int(210 * clamp(q)))))
    if f <= t < f + 0.7:
        lt = t - f
        for j in range(10):
            ang = j * 2 * math.pi / 10 + 0.3; r = 180 + lt * 520
            paste_c(ov, spark(), cx + math.cos(ang) * r, cy + math.sin(ang) * r * 1.2, scale=1.3 * (1 - lt / 0.7), alpha=1 - lt / 0.7)

# ---------------------------------------------------------------- éléments animés prêts à l'emploi
def pop_in(t, a, dur=0.3, s=2.6):
    """Facteur d'échelle 0→1 avec rebond, pour une entrée à l'instant a."""
    return ease_out_back(clamp((t - a) / dur), s)

def draw_sticker(ov, t, a, b, txt, x, y, ang):
    if a <= t < b:
        paste_c(ov, sticker_img(txt), x, y + math.sin((t - a) * 3) * 5, scale=pop_in(t, a), angle=ang)

def draw_badge(ov, t, a, b, num, lab, x, y, size=1.1):
    if a <= t < b:
        out = clamp((t - (b - 0.1)) / 0.1)
        paste_c(ov, badge_img(num, lab), x, y, scale=pop_in(t, a, 0.35, 2.8) * size, angle=math.sin((t - a) * 4) * 4, alpha=1 - out)

def draw_plate(ov, t, a, b, title, sub, y=1700):
    if a <= t < b:
        p = ease_out_back(clamp((t - a) / 0.35), 1.7); out = clamp((t - (b - 0.15)) / 0.15)
        paste_c(ov, plate_img(title, sub), W / 2, y + (1 - p) * 300 + out * 300)
        return True
    return False

def draw_caption(ov, t, caps, y=1560):
    """caps = [(t_début, t_fin, [(t_mot, mot), ...]), ...]"""
    for (a, b, seg) in caps:
        if a <= t < b:
            n = sum(1 for (ws, _) in seg if ws <= t + 0.03)
            if n == 0: continue
            pop = ease_out_back(clamp((t - a) / 0.18), 2.0)
            ci = caption_img(seg, n); fit = min(1.0, 940 / ci.width)
            paste_c(ov, ci, W / 2, y, scale=(0.85 + 0.15 * pop) * fit)

def build_caps(timed_words, groups, end):
    """timed_words = [(mot, t_sortie)] triés ; groups = [[mot, ...], ...] → liste caps pour draw_caption.
    Un groupe introuvable est ignoré (robuste aux coupes)."""
    caps = []; k = 0
    for g in groups:
        seg = []; kk = k; ok = True
        for gw in g:
            while kk < len(timed_words) and timed_words[kk][0] != gw: kk += 1
            if kk >= len(timed_words): ok = False; break
            seg.append((timed_words[kk][1], gw)); kk += 1
        if ok: caps.append(seg); k = kk
    caps = [(s[0][0] - 0.04, (caps[i + 1][0][0] - 0.04) if i + 1 < len(caps) else end, s) for i, s in enumerate(caps)]
    return [(a, min(b, a + 2.2), s) for a, b, s in caps]

# ---------------------------------------------------------------- carte « bulletin » de fin
def _end_card(title, subtitle):
    w, h = 860, 790
    im = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((30, 42, w + 30, h + 42), 46, fill=(120, 20, 90, 110))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 30, w + 30, h + 30), 46, fill=(255, 247, 252))
    d.rounded_rectangle((30, 30, w + 30, 170), 46, fill=(244, 104, 186)); d.rectangle((30, 120, w + 30, 170), fill=(244, 104, 186))
    tt = text_img(title, luck(76), CREAM, stroke=6, stroke_fill=PURPLE, extrude=(YEL, 8))
    im.alpha_composite(tt, (30 + w // 2 - tt.width // 2, 100 - tt.height // 2))
    st = text_img(subtitle, fred(32, 600), (210, 60, 150))
    im.alpha_composite(st, (30 + w // 2 - st.width // 2, 192))
    return im

def _end_row(n, a, b, g):
    im = Image.new("RGBA", (780, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 10, 780, 160), 34, fill=(255, 228, 244), outline=(250, 170, 220), width=3)
    d.ellipse((22, 35, 122, 135), fill=(244, 84, 176), outline=(255, 255, 255), width=5)
    nn = text_img(n, luck(64), (255, 255, 255)); im.alpha_composite(nn, (72 - nn.width // 2, 87 - nn.height // 2 - 4))
    ta = text_img(a, fred(46, 700), (120, 30, 110)); im.alpha_composite(ta, (148, 40))
    tb = text_img(b, fred(30, 600), (232, 70, 160)); im.alpha_composite(tb, (150, 96))
    gb = badge_img(g, "").resize((150, 150), Image.LANCZOS); im.alpha_composite(gb, (625, 10))
    return im

_ec = {}
def endcard(t, t0, title="Golden Museum", subtitle="qui entre au musée ?", rows=(), cta="vote en commentaire !"):
    """rows = [("1", "Nymphali ex", "Terastal Festival", "9.5"), ...] (3 lignes max)"""
    key = (title, subtitle, tuple(rows))
    if key not in _ec: _ec[key] = (_end_card(title, subtitle), [_end_row(*r) for r in rows])
    card, rimgs = _ec[key]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lt = t - t0
    p = ease_out_back(clamp(lt / 0.45), 1.6)
    paste_c(im, card, W / 2, 860 + (1 - p) * 300, scale=0.85 + 0.15 * p, alpha=clamp(lt / 0.2))
    for k, r in enumerate(rimgs):
        rp = ease_out_back(clamp((lt - 0.35 - k * 0.18) / 0.35), 2.0)
        paste_c(im, r, W / 2 + (1 - rp) * 200, 700 + k * 200, alpha=clamp((lt - 0.35 - k * 0.18) / 0.15))
    if cta:
        vp = ease_out_back(clamp((lt - 1.1) / 0.4), 2.2)
        paste_c(im, neon_img(cta, 70), W / 2, 1340, scale=vp, alpha=clamp((lt - 1.1) / 0.1))
    ap = ease_out_back(clamp((lt - 1.6) / 0.4), 2.2)
    paste_c(im, sticker_img("abonne-toi"), W / 2, 1560 + math.sin(lt * 4) * 8, scale=1.15 * ap, angle=-5, alpha=clamp((lt - 1.6) / 0.1))
    rnd = random.Random(7)
    for k in range(9):
        st = 1.8 + k * 0.25
        if lt > st:
            q = (lt - st) / 2.0
            x = 300 + rnd.random() * 480; s = rnd.randint(26, 50); col = rnd.choice([(255, 120, 200), (230, 170, 255), (255, 255, 255)])
            if q < 1: paste_c(im, heart(s, col, (255, 255, 255), 3), x + math.sin(q * 6 + k) * 30, 1660 - q * 420, alpha=1 - q)
    return im


# ---------------------------------------------------------------- transition « bulle » (référence : collectina-apercu-hf, « DERNIÈRE CARTE »)
# 1) une bulle blanche monte du bas et couvre l'écran ; 2) des anneaux ondulés poussent du centre, rose pâle → violet ;
# 3) les lettres arrivent une par une depuis des positions éparpillées en tournant ; 4) tout tombe vers le bas en dôme,
# les lettres dégringolent, et le plan suivant apparaît par le haut. Durée conseillée : 1,4 à 1,8 s.
_RINGS = [(240, 120, 225), (226, 98, 222), (208, 82, 222), (182, 68, 226), (152, 56, 228), (124, 44, 224)]
_bl = {}
def _bubble_letter(ch):
    if ch not in _bl:
        _bl[ch] = text_img(ch, luck(150), CREAM, stroke=9, stroke_fill=(244, 96, 180), extrude=((255, 176, 92), 12), shadow=(0, 14, (90, 10, 90, 130), 7))
    return _bl[ch]

def _ease_in(x): x = clamp(x); return x * x * x

def bubble_transition(t, t0, t1, lines, seed=3):
    """Image RGBA plein écran à coller au-dessus de la vidéo (sous le cadre) pour t0 <= t < t1."""
    lt = t - t0; D = t1 - t0
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = W / 2, H * 0.46
    # 1) bulle blanche qui monte
    pin = ease_out(clamp(lt / 0.2))
    top = H + 40 - pin * (H + 900)
    pts = []
    for k in range(0, 61):
        x = -60 + (W + 120) * k / 60; u = (2 * x / W - 1)
        pts.append((x, top + 520 * u * u + 18 * math.sin(k * 0.5 + t * 6)))
    pts += [(W + 60, H + 60), (-60, H + 60)]
    d.polygon(pts, fill=(253, 246, 252, 255))
    # 2) anneaux ondulés, du pâle au violet
    sat = ease_out(clamp((lt - 0.12) / 0.5))
    for k, c in enumerate(_RINGS):
        grow = ease_out(clamp((lt - 0.1 - k * 0.05) / 0.4))
        R = 1500 * (1 - k * 0.16) * grow
        if R < 3: continue
        col = tuple(int(255 + (cc - 255) * (0.35 + 0.65 * sat)) for cc in c)
        P = []
        for a in range(0, 360, 4):
            th = math.radians(a)
            wob = 1 + 0.07 * math.sin(3 * th + t * 2.4 + k) + 0.04 * math.sin(5 * th - t * 3.3 + k * 2)
            P.append((cx + R * wob * 0.74 * math.cos(th), cy + R * wob * math.sin(th)))
        d.polygon(P, fill=col + (255,), outline=(255, 190, 245, 255), width=3)
    # 3) lettres
    rnd = random.Random(seed)
    q_out = clamp((lt - (D - 0.32)) / 0.32)
    font = luck(150); li = 0
    ys = [cy - 70, cy + 80] if len(lines) == 2 else [cy]
    # décalage entre lettres : toutes posées au moins 0,25 s avant la chute, même pour un texte long
    n = sum(len(ln) for ln in lines); stag = min(0.045, max(0.015, (D - 0.32 - 0.25 - 0.28 - 0.28) / max(1, n - 1)))
    letters = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for ln, y in zip(lines, ys):
        widths = [font.getlength(ch) * 0.98 for ch in ln]
        x = W / 2 - sum(widths) / 2
        for ch, wdt in zip(ln, widths):
            dx, dy, rot = rnd.uniform(-320, 320), rnd.uniform(-420, 420), rnd.uniform(-60, 60)
            fall_dx, fall_rot = rnd.uniform(-90, 90), rnd.uniform(-70, 70)
            if ch != " ":
                p = clamp((lt - 0.28 - li * stag) / 0.28)
                e = ease_out_back(p, 1.6)
                px = x + wdt / 2 + dx * (1 - e) + fall_dx * q_out
                py = y + dy * (1 - e) + math.sin(t * 5 + li) * 3 + (_ease_in(q_out) * 900 + q_out * 120 * (li % 3))
                paste_c(letters, _bubble_letter(ch), px, py, scale=0.55 + 0.45 * e, angle=rot * (1 - e) + fall_rot * q_out, alpha=clamp(p / 0.25))
            li += 1; x += wdt
    im.alpha_composite(letters)
    # 4) sortie : tout tombe en dôme
    if q_out > 0:
        off = _ease_in(q_out) * (H + 600)
        moved = Image.new("RGBA", (W, H), (0, 0, 0, 0)); moved.alpha_composite(im, (0, int(off)) if off < H else (0, H - 1))
        m = Image.new("L", (W, H), 0); md = ImageDraw.Draw(m)
        P = [(x, off + 420 * ((2 * x / W - 1) ** 2) - 60) for x in range(0, W + 1, 20)] + [(W, H), (0, H)]
        md.polygon(P, fill=255)
        a = Image.composite(moved.getchannel("A"), Image.new("L", (W, H), 0), m)
        moved.putalpha(a); im = moved
    return im
