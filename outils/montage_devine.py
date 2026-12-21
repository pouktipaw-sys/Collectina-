"""Devine la carte : 6 cartes gradées, 3 indices chacune, flou qui se lève.
DA « carnet de collection » : papier crème, encre noire, un seul accent orange.
Usage : python3 montage_devine.py SORTIE.mp4 [--preview]
"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = os.environ.get("DEVINE_S", "/tmp/claude-0/s/843536388543/scratchpad")   # dossier de travail : polices (fonts/) et cartes (devine/*.png)
D = f"{S}/devine"
OUT = sys.argv[1] if len(sys.argv) > 1 else f"{D}/devine.mp4"
PREVIEW = "--preview" in sys.argv
K = 0.5 if PREVIEW else 1.0
W, H, FPS = int(1080 * K), int(1920 * K), 30
MUSIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "montage", "musique_elevenlabs.mp3")

F = f"{S}/fonts"
BLACK = f"{F}/fontsource-archivo-black-5.3.1/package/files/archivo-black-latin-400-normal.woff"
INTER = f"{F}/fontsource-inter-5.3.2/package/files/inter-latin-%d-normal.woff"
def big(sz): return ImageFont.truetype(BLACK, int(sz * K))
def inter(sz, w=700): return ImageFont.truetype(INTER % w, int(sz * K))

PAPER = (243, 239, 230); INK = (20, 20, 20); ORANGE = (255, 91, 31); GREY = (150, 145, 135)

CARDS = [  # fichier, nom, note, mention, indices
    ("grodoudou", "GRODOUDOU", "9", "NM", ["Je suis toute rose", "J'évolue d'un Pokémon qui chante pour endormir", "Je suis un gros ballon tout doux"]),
    ("groudon", "GROUDON", "9.5", "MINT", ["Je suis légendaire", "Je fais monter la terre et la lave", "Kyogre est mon ennemi juré"]),
    ("psykokwak", "PSYKOKWAK", "9", "NM", ["Je suis jaune", "J'ai tout le temps mal à la tête", "Je suis le Pokémon d'Ondine"]),
    ("goupix", "GOUPIX", "9", "NM", ["Je suis orange", "J'ai six queues", "Je suis un petit renard de feu"]),
    ("xerneas", "XERNEAS", "9.5", "MINT", ["Je suis légendaire", "Je donne la vie", "Mes bois brillent de toutes les couleurs"]),
    ("givrali", "GIVRALI VMAX", "9.5", "MINT", ["Je suis bleu", "Je suis une évolution d'Évoli", "Je suis de type glace"]),
]
# voix : (début, fin) dans voix.mp3 (horodatage mot par mot ElevenLabs)
VO_INTRO = (0.0, 2.02)
VO_NAMES = [(2.03, 3.06), (3.06, 4.22), (4.22, 5.54), (5.54, 6.58), (6.58, 7.70), (7.70, 9.31)]
VO_OUTRO = (9.31, 12.28)

INTRO = 2.4; CLUE = 2.0; REVEAL = 2.0; SEG = 3 * CLUE + REVEAL; OUTRO = 4.0
T_END = INTRO + len(CARDS) * SEG + OUTRO

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def back(x, s=1.7):
    x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2

# ---------------------------------------------------------------- fond papier
rng = np.random.default_rng(3)
grain = rng.normal(0, 5, (H, W, 1))
bg = np.clip(np.array(PAPER, float)[None, None, :] + grain, 0, 255).astype(np.uint8)
BG = Image.fromarray(bg)
d = ImageDraw.Draw(BG)
step = int(60 * K)
for x in range(0, W, step): d.line([(x, 0), (x, H)], fill=(232, 227, 216), width=1)
for y in range(0, H, step): d.line([(0, y), (W, y)], fill=(232, 227, 216), width=1)

# ---------------------------------------------------------------- cartes
CW = int(600 * K)
def load_card(name):
    im = Image.open(f"{D}/{name}.png").convert("RGB")
    ch = int(im.height * CW / im.width)
    im = im.resize((CW, ch), Image.LANCZOS)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, CW - 1, ch - 1], radius=int(22 * K), fill=255)
    card = Image.new("RGBA", im.size); card.paste(im, (0, 0), mask)
    pad = int(60 * K)
    sh = Image.new("RGBA", (CW + 2 * pad, ch + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([pad, pad + int(18 * K), pad + CW, pad + ch + int(18 * K)], radius=int(22 * K), fill=(60, 40, 20, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(int(26 * K)))
    return card, sh, pad
CARD_IMG = [load_card(c[0]) for c in CARDS]

def text_w(draw, s, font): return draw.textbbox((0, 0), s, font=font)[2]

def wrap(draw, s, font, maxw):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if text_w(draw, t, font) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines

def paste_card(fr, i, cx, cy, blur, scale=1.0, rot=0.0, alpha=1.0):
    card, sh, pad = CARD_IMG[i]
    c = card.filter(ImageFilter.GaussianBlur(blur * K)) if blur > 0.3 else card
    if blur > 0.3:  # flou propre sur les bords : on refait le masque arrondi
        m = Image.new("L", c.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, c.width - 1, c.height - 1], radius=int(22 * K), fill=255)
        c.putalpha(m)
    layer = Image.new("RGBA", sh.size); layer.alpha_composite(sh); layer.alpha_composite(c, (pad, pad))
    if scale != 1.0:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.BICUBIC)
    if rot: layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: layer.putalpha(layer.getchannel("A").point(lambda a: int(a * alpha)))
    fr.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))

def header(fr, i, t_local):
    d = ImageDraw.Draw(fr)
    f = inter(30, 800)
    d.text((int(60 * K), int(110 * K)), "DEVINE LA CARTE", font=f, fill=INK)
    n = f"{i + 1:02d}/{len(CARDS):02d}"
    d.text((W - int(60 * K) - text_w(d, n, f), int(110 * K)), n, font=f, fill=ORANGE)
    d.line([(int(60 * K), int(160 * K)), (W - int(60 * K), int(160 * K))], fill=INK, width=max(1, int(3 * K)))

def grade_stamp(fr, cx, cy, grade, mention, p):
    if p <= 0: return
    s = back(p)
    r = int(105 * K * s)
    if r < 2: return
    lay = Image.new("RGBA", (int(260 * K), int(260 * K)))
    d = ImageDraw.Draw(lay); c = lay.width // 2
    d.ellipse([c - r, c - r, c + r, c + r], fill=INK)
    d.ellipse([c - r + int(8 * K), c - r + int(8 * K), c + r - int(8 * K), c + r - int(8 * K)], outline=ORANGE, width=max(1, int(4 * K)))
    if s > 0.6:
        fg = big(74 if len(grade) < 3 else 62); fm = inter(24, 800)
        gw = text_w(d, grade, fg); d.text((c - gw / 2, c - int(62 * K)), grade, font=fg, fill=PAPER)
        mw = text_w(d, mention, fm); d.text((c - mw / 2, c + int(30 * K)), mention, font=fm, fill=ORANGE)
    lay = lay.rotate(-12 + 22 * (1 - ease_out(p)), resample=Image.BICUBIC)
    fr.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))

def clues(fr, i, tl):
    d = ImageDraw.Draw(fr)
    x0 = int(60 * K); y = int(1360 * K)
    fnum = big(46); ftxt = inter(44, 800); fold = inter(30, 600)
    for k, clue in enumerate(CARDS[i][4]):
        t0 = k * CLUE
        if tl < t0: break
        cur = k == min(2, int(tl // CLUE)) and tl < 3 * CLUE
        p = ease_out((tl - t0) / 0.35)
        if cur:
            lines = wrap(d, clue, ftxt, W - x0 - int(170 * K))
            dy = int((1 - p) * 40 * K)
            lay = Image.new("RGBA", fr.size); ld = ImageDraw.Draw(lay)
            ld.text((x0, y + dy - int(6 * K)), f"0{k + 1}", font=fnum, fill=ORANGE + (int(255 * p),))
            for j, ln in enumerate(lines):
                ld.text((x0 + int(110 * K), y + dy + j * int(56 * K)), ln, font=ftxt, fill=INK + (int(255 * p),))
            fr.alpha_composite(lay)
            y += len(lines) * int(56 * K) + int(28 * K)
        else:
            lines = wrap(d, clue, fold, W - x0 - int(170 * K))
            d.text((x0, y), f"0{k + 1}", font=inter(30, 800), fill=GREY)
            for j, ln in enumerate(lines):
                d.text((x0 + int(110 * K), y + j * int(40 * K)), ln, font=fold, fill=GREY)
            y += len(lines) * int(40 * K) + int(22 * K)
    # barre de temps
    p = clamp(tl / (3 * CLUE))
    yb = H - int(170 * K)
    d.line([(x0, yb), (W - x0, yb)], fill=(222, 216, 204), width=max(1, int(8 * K)))
    d.line([(x0, yb), (x0 + (W - 2 * x0) * p, yb)], fill=ORANGE, width=max(1, int(8 * K)))
    for k in range(3):  # 3 points d'indice
        cx = W // 2 + (k - 1) * int(40 * K); cy = yb + int(50 * K); r = int(9 * K)
        on = tl >= k * CLUE
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ORANGE if on else (222, 216, 204))

def name_plate(fr, i, p):
    if p <= 0: return
    name = CARDS[i][1]
    f = big(110 if len(name) < 10 else 86)
    d = ImageDraw.Draw(fr)
    tw = text_w(d, name, f)
    lay = Image.new("RGBA", fr.size); ld = ImageDraw.Draw(lay)
    y = int(1440 * K)
    x = (W - tw) / 2 + (1 - ease_out(p)) * W * 0.6
    ld.text((x, y), name, font=f, fill=INK)
    # soulignement orange qui balaie
    q = ease_out((p - 0.25) / 0.6)
    ld.rectangle([(W - tw) / 2, y + int(140 * K), (W - tw) / 2 + tw * q, y + int(158 * K)], fill=ORANGE)
    fr.alpha_composite(lay)

def frame(t):
    fr = BG.copy().convert("RGBA")
    d = ImageDraw.Draw(fr)
    if t < INTRO:  # titre cinétique
        for j, (word, yy, delay) in enumerate([("DEVINE", 760, 0.0), ("LA CARTE", 900, 0.18)]):
            p = ease_out((t - delay) / 0.45)
            f = big(150 if j == 0 else 120)
            tw = text_w(d, word, f)
            lay = Image.new("RGBA", fr.size); ld = ImageDraw.Draw(lay)
            ld.text(((W - tw) / 2, yy * K + (1 - p) * 120 * K), word, font=f, fill=INK + (int(255 * p),))
            fr.alpha_composite(lay)
        q = ease_out((t - 0.55) / 0.5)
        tw = text_w(d, "LA CARTE", big(120))
        d.rectangle([(W - tw) / 2, int(1060 * K), (W - tw) / 2 + tw * q, int(1080 * K)], fill=ORANGE)
        p = ease_out((t - 0.9) / 0.4)
        sub = "3 indices · 6 cartes gradées"
        f = inter(40, 700); sw = text_w(d, sub, f)
        lay = Image.new("RGBA", fr.size)
        ImageDraw.Draw(lay).text(((W - sw) / 2, int(1140 * K)), sub, font=f, fill=INK + (int(255 * p),))
        fr.alpha_composite(lay)
        if t > INTRO - 0.25:  # glisse vers la gauche
            off = ease_io((t - (INTRO - 0.25)) / 0.25) * W
            sh = Image.new("RGBA", fr.size); sh.paste(fr, (-int(off), 0)); fr = Image.alpha_composite(BG.convert("RGBA"), sh)
        return fr
    if t >= T_END - OUTRO:  # fin
        tl = t - (T_END - OUTRO)
        f = big(96)
        for j, (s_, yy) in enumerate([("T'EN AS", 330), ("TROUVÉ", 440), ("COMBIEN ?", 550)]):
            p = ease_out((tl - j * 0.12) / 0.4)
            tw = text_w(d, s_, f)
            lay = Image.new("RGBA", fr.size)
            ImageDraw.Draw(lay).text(((W - tw) / 2, yy * K + (1 - p) * 80 * K), s_, font=f, fill=(ORANGE if j == 2 else INK) + (int(255 * p),))
            fr.alpha_composite(lay)
        tw = int(250 * K)
        for k in range(6):
            p = back((tl - 0.3 - k * 0.07) / 0.45)
            if p <= 0.01: continue
            card = CARD_IMG[k][0]
            th = card.resize((tw, int(card.height * tw / card.width)), Image.LANCZOS)
            th = th.resize((max(1, int(th.width * p)), max(1, int(th.height * p))))
            cx = W // 2 + (k % 3 - 1) * int(300 * K); cy = int((870 if k < 3 else 1290) * K)
            fr.alpha_composite(th, (int(cx - th.width / 2), int(cy - th.height / 2)))
        p = back((tl - 1.4) / 0.4)
        if p > 0.01:
            fb = big(64); s_ = "ABONNE-TOI"; tw2 = text_w(d, s_, fb)
            bw, bh = tw2 + int(110 * K), int(130 * K)
            pill = Image.new("RGBA", (bw, bh)); pd = ImageDraw.Draw(pill)
            pd.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=bh // 2, fill=ORANGE)
            pd.text((int(55 * K), int(26 * K)), s_, font=fb, fill=PAPER)
            pill = pill.resize((max(1, int(bw * p)), max(1, int(bh * p))))
            fr.alpha_composite(pill, (int(W / 2 - pill.width / 2), int(1660 * K - pill.height / 2)))
        fd = inter(36, 700); s_ = "Dis-le en commentaire"; sw = text_w(d, s_, fd)
        if tl > 1.0: d.text(((W - sw) / 2, int(1530 * K)), s_, font=fd, fill=INK)
        return fr

    i = int((t - INTRO) // SEG); tl = t - INTRO - i * SEG
    header(fr, i, tl)
    cx, cy = W // 2, int(800 * K)
    float_rot = 1.2 * math.sin(t * 1.3)
    enter = ease_out(tl / 0.35)
    xoff = (1 - enter) * W
    leave = ease_io((tl - (SEG - 0.25)) / 0.25)
    xoff -= leave * W
    if tl < 3 * CLUE:
        # flou par paliers, transitions courtes
        levels = [40, 22, 10]
        k = min(2, int(tl // CLUE)); prev = levels[k - 1] if k else levels[0]
        blur = prev + (levels[k] - prev) * ease_out((tl - k * CLUE) / 0.3)
        paste_card(fr, i, cx + xoff, cy, blur, rot=float_rot)
        clues(fr, i, tl)
    else:
        rl = tl - 3 * CLUE
        pop = 1 + 0.07 * math.sin(math.pi * clamp(rl / 0.35))
        paste_card(fr, i, cx + xoff, cy, 0, scale=pop, rot=float_rot * (1 - ease_out(rl / 0.3)))
        card = CARD_IMG[i][0]
        grade_stamp(fr, cx + card.width / 2 - int(20 * K) + xoff, cy - card.height / 2 + int(60 * K), CARDS[i][2], CARDS[i][3], (rl - 0.25) / 0.4)
        lay = Image.new("RGBA", fr.size); name_plate(lay, i, rl / 0.5)
        if xoff: sh = Image.new("RGBA", fr.size); sh.paste(lay, (int(xoff), 0)); lay = sh
        fr.alpha_composite(lay)
        if rl < 0.1:  # flash
            fr = Image.blend(fr, Image.new("RGBA", fr.size, (255, 255, 255, 255)), 0.7 * (1 - rl / 0.1))
    return fr

# ---------------------------------------------------------------- son
SR = 44100
def sfx_track():
    n = int(T_END * SR); out = np.zeros(n)
    r = np.random.default_rng(1)
    def add(t, sig, g):
        a = int(t * SR); b = min(n, a + len(sig)); out[a:b] += g * sig[: b - a]
    def whoosh(dur=0.35):
        m = int(dur * SR); x = r.normal(0, 1, m)
        x = np.convolve(x, np.ones(30) / 30, "same")
        env = np.sin(np.linspace(0, math.pi, m)) ** 2
        return x * env
    def tick():
        m = int(0.06 * SR); tt = np.arange(m) / SR
        return np.sin(2 * math.pi * 1800 * tt) * np.exp(-tt * 60)
    def ding():
        m = int(0.8 * SR); tt = np.arange(m) / SR
        return (np.sin(2 * math.pi * 1318 * tt) + 0.5 * np.sin(2 * math.pi * 1976 * tt)) * np.exp(-tt * 5)
    add(0.0, whoosh(0.5), 0.25)
    for i in range(len(CARDS)):
        s0 = INTRO + i * SEG
        add(s0 - 0.25, whoosh(), 0.3)
        for k in range(3): add(s0 + k * CLUE, tick(), 0.25)
        add(s0 + 3 * CLUE, ding(), 0.22)
    add(T_END - OUTRO - 0.25, whoosh(), 0.3)
    return out

def build_audio(path):
    vo = f"{D}/voix.mp3"
    parts = [(VO_INTRO, 0.15)] + [(VO_NAMES[i], INTRO + i * SEG + 3 * CLUE + 0.15) for i in range(len(CARDS))] + [(VO_OUTRO, T_END - OUTRO + 0.2)]
    sfx = sfx_track().astype(np.float32)
    sfx.tofile(f"{D}/sfx.f32")
    fc = []; ins = ["-i", vo] * len(parts)
    for j, ((a, b), at) in enumerate(parts):
        fc.append(f"[{j}:a]atrim={a}:{b},asetpts=N/SR/TB,afade=t=out:st={max(0, b - a - 0.06)}:d=0.06,adelay={int(at * 1000)}:all=1[v{j}]")
    nv = len(parts)
    fc.append("".join(f"[v{j}]" for j in range(nv)) + f"amix=inputs={nv}:normalize=0,volume=1.4[vo]")
    fc.append(f"[{nv}:a]atrim=0:{T_END},volume=0.28,afade=t=out:st={T_END - 1.5}:d=1.5[mu]")
    fc.append(f"[{nv + 1}:a]aresample=44100[fx]")
    fc.append("[vo][mu][fx]amix=inputs=3:normalize=0,alimiter=limit=0.95[a]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *ins, "-i", MUSIC, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", f"{D}/sfx.f32",
           "-filter_complex", ";".join(fc), "-map", "[a]", "-t", str(T_END), "-c:a", "pcm_s16le", path]
    subprocess.run(cmd, check=True)

if __name__ == "__main__":
    wav = f"{D}/audio.wav"; build_audio(wav)
    enc = ["-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "slow", "-crf", "26" if PREVIEW else "17", "-pix_fmt", "yuv420p"]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wav, *enc, "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    nf = int(T_END * FPS)
    for f_ in range(nf):
        p.stdin.write(frame(f_ / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    print(OUT, T_END)
