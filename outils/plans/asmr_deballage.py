# Plan « Déballage ASMR » (style japonais) : enveloppes SFG, boîtes, Givrali V 9 et Aquali V 9, plan final de la collection.
# ASMR pur : AUCUNE voix, AUCUNE musique, AUCUN bruitage ajouté. Seulement le son des rushs (débruité, volume homogène).
# Coupes courtes (~1,2 s), ordre des rushs respecté. Habillage japonais épuré (textes verticaux en Noto Serif JP,
# sceau « 鑑定 » rose, fondus doux) + cadre néon rose maison. Pas de zoom, pas de mouvement ajouté.
# Rushs du 21/12 : IMG_1781, 1783, 1784, 1788 (4K HEVC 60 i/s) convertis en 1080x1920 30 i/s dans ASMR_SRC :
#   ffmpeg -i IMG_x.MOV -vf "scale=1080:1920:flags=lanczos,fps=30" -c:v libx264 -preset veryfast -crf 14 -g 15 -an IMG_x.mp4
#   ffmpeg -i IMG_x.MOV -vn -ac 1 -ar 48000 -af "highpass=f=60,afftdn=nr=12:nf=-60:tn=1,loudnorm=I=-23:TP=-2" asmr_IMG_x.wav
import os, glob, math, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from collectina import style as S
HERE = os.path.dirname(os.path.abspath(__file__)); OUTILS = os.path.dirname(HERE)
SRC = os.environ.get("ASMR_SRC", "/tmp/claude-0/s/705508405350/scratchpad/as/hd")
NS = (1781, 1783, 1784, 1788)
V = {n: f"{SRC}/IMG_{n}.mp4" for n in NS}

# ---------------------------------------------------------------- son des rushs, mis bout à bout dans un seul fichier
SR = 48000; OFF, _t = {}, 0.0
for n in NS:
    with wave.open(f"{SRC}/asmr_IMG_{n}.wav") as w: d = w.getnframes() / w.getframerate()
    OFF[n] = _t; _t += math.ceil(d) + 1
VOICE = f"{SRC}/asmr_tout.wav"
if not os.path.exists(VOICE):
    parts = []
    for n in NS:
        with wave.open(f"{SRC}/asmr_IMG_{n}.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16)
        parts += [np.zeros(int(round(OFF[n] * SR)) - sum(len(p) for p in parts), np.int16), x]
    with wave.open(VOICE, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate(parts).tobytes())
VOICE_NORM = False
MUSIC = None

# ---------------------------------------------------------------- plans (rush, début, fin), dans l'ordre des rushs ; le son suit l'image
CUTS = [
    (1781, 0.50, 1.70), (1781, 9.60, 10.60), (1781, 10.80, 12.00),                       # les enveloppes SFG
    (1783, 9.00, 10.20), (1783, 13.00, 14.00), (1783, 21.60, 22.80),                     # ouverture de l'enveloppe
    (1783, 26.00, 27.20), (1783, 30.80, 32.00), (1783, 34.80, 36.00),                    # la boîte
    (1783, 37.50, 38.70), (1783, 40.00, 41.20), (1783, 46.50, 47.70), (1783, 51.00, 52.20),
    (1783, 56.00, 57.20), (1783, 60.50, 62.70), (1784, 2.00, 3.20),                      # Givrali V
    (1784, 10.00, 11.20), (1784, 16.60, 17.80), (1784, 18.80, 20.00), (1784, 22.80, 24.00),
    (1784, 27.50, 29.70), (1784, 33.00, 34.20),                                          # Aquali V
    (1784, 41.50, 42.70), (1784, 46.30, 47.50), (1784, 53.50, 54.70), (1784, 59.50, 60.70), (1784, 62.00, 63.20),
    (1788, 0.00, 4.50),                                                                  # la collection
]
SHOTS, VOICE_PIECES, CUT_T = [], [], []
t = 0.0
for n, a, b in CUTS:
    SHOTS.append((V[n], a, b)); VOICE_PIECES.append((OFF[n] + a, OFF[n] + b, t)); CUT_T.append(t); t += b - a
DUR = t
def shot_t(i): return CUT_T[i]

# ---------------------------------------------------------------- habillage japonais
JP = os.path.join(OUTILS, "assets", "fonts", "jp")
_JPF = {}
def _jp_files(w):
    if w not in _JPF: _JPF[w] = [(f, set(TTFont(f).getBestCmap())) for f in sorted(glob.glob(f"{JP}/noto-serif-jp-{w}-*.woff"))]
    return _JPF[w]
def jp_char(ch, sz, w="600"):
    for f, cm in _jp_files(w):
        if ord(ch) in cm: return ImageFont.truetype(f, sz)
    return S.fred(sz, 600)   # lettres latines et chiffres
WHITE = (255, 255, 255); PINK = S.HOT; SHADOW = (60, 20, 70)

def vtext(txt, sz, fill=WHITE, w="600", gap=1.08):
    """Texte vertical (une lettre par ligne, comme en japonais), avec une ombre douce."""
    cells = [(c, jp_char(c, sz, w)) for c in txt]
    hh = int(sz * gap * len(cells) + sz * 0.4); ww = int(sz * 1.5)
    im = Image.new("RGBA", (ww, hh)); d = ImageDraw.Draw(im)
    for k, (c, f) in enumerate(cells):
        bx = d.textbbox((0, 0), c, font=f); cw = bx[2] - bx[0]
        x = (ww - cw) / 2 - bx[0]; y = k * sz * gap
        if c == "ー":   # en vertical, le trait d'allongement se dessine debout
            cl = Image.new("RGBA", (ww, int(sz * 1.3))); cd = ImageDraw.Draw(cl)
            cd.text((x + 3, 4), c, font=f, fill=SHADOW + (110,)); cd.text((x, 0), c, font=f, fill=fill)
            im.alpha_composite(cl.rotate(-90, center=(ww / 2, sz * 0.55)), (0, int(y))); continue
        d.text((x + 3, y + 4), c, font=f, fill=SHADOW + (110,))
        d.text((x, y), c, font=f, fill=fill)
    return im

def htext(txt, sz, fill=WHITE, w="600", spacing=0.0):
    f = S.fred(sz, 600)
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    cw = [d0.textbbox((0, 0), c, font=jp_char(c, sz, w) if ord(c) > 255 else f)[2] for c in txt]
    ww = int(sum(cw) + spacing * sz * (len(txt) - 1) + 12); im = Image.new("RGBA", (ww, int(sz * 1.5))); d = ImageDraw.Draw(im); x = 4
    for c, wd in zip(txt, cw):
        ff = jp_char(c, sz, w) if ord(c) > 255 else f
        d.text((x + 2, 3), c, font=ff, fill=SHADOW + (110,)); d.text((x, 0), c, font=ff, fill=fill); x += wd + spacing * sz
    return im

def hanko(top, bottom, sz=150):
    """Sceau rose carré (style tampon japonais) : 2 lignes."""
    im = Image.new("RGBA", (sz, sz)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, sz - 4, sz - 4], radius=14, outline=PINK, width=7)
    d.rounded_rectangle([14, 14, sz - 14, sz - 14], radius=8, fill=PINK + (230,))
    ft = htext(top, int(sz * 0.30), WHITE); fb = htext(bottom, int(sz * 0.26), WHITE)
    im.alpha_composite(ft, ((sz - ft.width) // 2, int(sz * 0.16))); im.alpha_composite(fb, ((sz - fb.width) // 2, int(sz * 0.56)))
    return im

def fade(t, a, b, d=0.35):
    return S.clamp((t - a) / d) * (1 - S.clamp((t - (b - d)) / d))

def put(ov, im, x, y, alpha, dy=0):
    if alpha <= 0.01: return
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    ov.alpha_composite(im, (int(x), int(y + dy)))

_CACHE = {}
def C(key, fn):
    if key not in _CACHE: _CACHE[key] = fn()
    return _CACHE[key]

GIV = (shot_t(14), shot_t(16))          # Givrali V à l'écran
AQU = (shot_t(20), shot_t(22))          # Aquali V à l'écran
END = (shot_t(27), DUR)
TITLE = (0.0, shot_t(3))

def EXTRA_DRAW(ov, t):
    # titre : « 開封 » vertical + ASMR
    if TITLE[0] <= t < TITLE[1]:
        a = fade(t, TITLE[0] + 0.15, TITLE[1]); dy = (1 - S.ease_out(S.clamp((t - 0.15) / 0.6))) * 30
        put(ov, C("t1", lambda: vtext("開封", 190)), 760, 360, a, dy)
        put(ov, C("t2", lambda: htext("A S M R", 54)), 740, 820, a, dy)
        put(ov, C("t3", lambda: htext("collectina", 40, S.LIGHT)), 742, 890, a * 0.9, dy)
    # cartes : nom vertical en katakana, nom français, sceau « 鑑定 9 »
    for (a0, b0), jp, fr, no in ((GIV, "グレイシア", "Givrali V", "No.01"), (AQU, "シャワーズ", "Aquali V", "No.02")):
        if a0 <= t < b0:
            a = fade(t, a0 + 0.2, b0); dy = (1 - S.ease_out(S.clamp((t - a0 - 0.2) / 0.6))) * 26
            put(ov, C(no + "n", lambda: htext(no, 34, S.LIGHT)), 870, 300, a, dy)
            put(ov, C(jp, lambda: vtext(jp, 96)), 900, 360, a, dy)
            put(ov, C(fr, lambda: htext(fr, 46)), 90, 1580, a, dy)
            put(ov, C(fr + "s", lambda: htext("Eevee Heroes · 2021", 32, S.LIGHT)), 92, 1650, a, dy)
            put(ov, C("hk9", lambda: hanko("鑑定", "9")), 90, 1380, S.clamp((t - a0 - 0.45) / 0.3), 0)
    # fin : collection + ありがとう + abonne-toi
    if END[0] <= t:
        a = S.clamp((t - END[0] - 0.2) / 0.4); dy = (1 - S.ease_out(S.clamp((t - END[0] - 0.2) / 0.6))) * 26
        put(ov, C("e1", lambda: vtext("ありがとう", 100)), 900, 300, a, dy)
        put(ov, C("e2", lambda: htext("abonne-toi", 50)), 90, 1620, S.clamp((t - END[0] - 1.0) / 0.4), 0)
        put(ov, C("e3", lambda: htext("コレクション", 40, S.LIGHT)), 92, 1560, a, dy)
