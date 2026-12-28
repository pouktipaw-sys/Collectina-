"""Jeu de mémoire (24/12, demandé le 28/12) avec EXACTEMENT le motion design de « Devine la carte » v2/v4 :
fond de couleur unie par scène, rubans clairs qui tournent, dessins blancs au trait qui flottent, étiquettes blanches à trait noir (Anton),
carte mystère « ??? », pastille de note noire, coulée de couleur entre les scènes, éventail des cartes + « ABONNE-TOI » à la fin.
Ses 6 slabs : découpés de sa grille filmée en 4K (montage/jeu_memoire/*.jpg). Sans voix (elle l'a fait enlever ; voix IA Collectina :
plus de crédits ElevenLabs). Rythme rapide.
Usage (depuis outils/) : python3 jeu_memoire_devine.py [--preview]  → montage/jeu_memoire_devine[_apercu].mp4"""
import os, sys, math, subprocess
import numpy as np
os.environ.setdefault("DEVINE_S", "/tmp/claude-0/s/705508405350/scratchpad/dvs")   # polices (fonts/) + cartes de Devine (devine/*.png)
PREV = "--preview" in sys.argv
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "montage")
OUT = f"{ROOT}/jeu_memoire_devine{'_apercu' if PREV else ''}.mp4"
STILLS = [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")] if "--still" in sys.argv else None
sys.argv = [sys.argv[0], OUT] + (["--preview"] if PREV else [])
from PIL import Image, ImageDraw
import montage_devine_v2 as V
from montage_devine_v2 import (W, H, K, FPS, CW, WHITE, INK, COLORS, INTRO_COL, MYSTERY_CYCLE, QLAYOUT, LAYOUTS, SH_MYST,
                               anton, text_w, clamp, ease_out, back, ribbons, draw_doodles, place, shadowed, tag, clue_box, grade_stamp,
                               drip_mask, darken)
from jeux_commun import tick, ding, whoosh, pop as popsnd, MUSIC, SR

# ------------------------------------------------------------------ cartes (grille comme sur sa table) et ordre des questions
CD = f"{ROOT}/jeu_memoire"
GRID = ["magicarpe", "goupix", "karaclee", "xerneas", "tiplouf", "groudon"]
ROUNDS = [("karaclee", "Qui se cache derrière cette carte ?"), ("magicarpe", "Et ici, c'était qui ?"),
          ("tiplouf", "Et toi, tu sauras me dire c'est laquelle ?"), ("groudon", "Derrière celle-ci, c'était qui ?"),
          ("xerneas", "Plus que deux ! Et celle-ci ?"), ("goupix", "Et pour finir… celle-ci ?")]
NAME = {"karaclee": "KARACLÉE", "magicarpe": "MAGICARPE", "tiplouf": "TIPLOUF", "groudon": "GROUDON", "xerneas": "XERNEAS", "goupix": "GOUPIX"}
GRADE = {"karaclee": ("9", "N.MINT"), "magicarpe": ("9", "N.MINT"), "tiplouf": ("9.5", "MINT"), "groudon": ("9.5", "MINT"),
         "xerneas": ("9.5", "MINT"), "goupix": ("9", "N.MINT")}                      # lues sur les étiquettes SFG
CARD = {n: V.prep(Image.open(f"{CD}/{n}.jpg").convert("RGB")) for n in GRID}
SH = {n: shadowed(CARD[n]) for n in GRID}
GS = 0.40                                                                            # échelle d'une carte dans la grille
POS = [(int(x * K), int(y * K)) for x, y in [(215, 650), (540, 650), (865, 650), (215, 1150), (540, 1150), (865, 1150)]]
CY = int(800 * K)

# ------------------------------------------------------------------ minutage (rapide)
INTRO, MEMO, STEP, FLIP = 2.0, 4.0, 0.8, 1.0           # titre ; 5-4-3-2-1 (0,8 s chacun) ; les 6 cartes se retournent
Q, CNT, REV, BACKT = 1.0, 1.05, 1.6, 0.35              # question ; 3-2-1 ; révélation ; retour dans la grille
SEG = Q + CNT + REV + BACKT
T_MEMO = INTRO; T_FLIP = INTRO + MEMO; T_GAME = T_FLIP + FLIP
OUTRO = 3.6; T_OUT = T_GAME + len(ROUNDS) * SEG; T_END = T_OUT + OUTRO
DRIP = 0.45
SCOL = [COLORS[(i + 1) % len(COLORS)] for i in range(len(ROUNDS))]                   # une couleur par manche (comme une par carte)
MEMO_COL = COLORS[0]

def head(fr, sub=None):
    tag(fr, "JEU DE MÉMOIRE", W / 2, int(150 * K), 58, 1.0, 0, None)
    if sub:
        d = ImageDraw.Draw(fr); fc = anton(34); d.text((W - int(70 * K) - text_w(d, sub, fc), int(128 * K)), sub, font=fc, fill=WHITE)

def flip_place(fr, front, backside, x, y, scale, f, rot=0.0):
    """f 0 = dos (carte mystère), 1 = face ; retournement 3D (écrasement horizontal)."""
    c = math.cos(math.pi * clamp(f)); im = backside if c > 0 else front; sx = max(abs(c), 0.03)
    im = im.resize((max(1, int(im.width * scale * sx)), max(1, int(im.height * scale))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    fr.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

def grid(fr, t, face, skip=None, enter=9.0, hot=None):
    for k, n in enumerate(GRID):
        if n == skip: continue
        x, y = POS[k]; p = back(enter - 0.06 * k) if enter < 2 else 1.0
        if p <= 0.02: continue
        bob = math.sin(t * 1.5 + k) * 6 * K; rot = 2.5 * math.sin(t * 1.1 + k)
        sc = GS * p
        if n == hot:   # la carte visée : elle grossit et se balance
            sc *= 1.18 + 0.06 * math.sin(t * 9); rot = 7 * math.sin(t * 7)
        flip_place(fr, SH[n], SH_MYST, x, y + bob, sc, face.get(n, 1.0), rot)

def big_num(fr, s, t, a, y=int(1500 * K)):
    tag(fr, s, W / 2, y, 150, (t - a) / 0.25, -3 if int(s) % 2 else 3)

def dots(fr, k_on, col):
    d = ImageDraw.Draw(fr)
    for k in range(3):
        cx = W // 2 + (k - 1) * int(44 * K); cy = int(H - 60 * K); r = int(11 * K)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE if k < k_on else darken(col, 0.25), outline=WHITE, width=max(1, int(3 * K)))

# ------------------------------------------------------------------ scènes
def intro_scene(t):
    col = INTRO_COL; fr = Image.new("RGBA", (W, H), col + (255,)); ribbons(fr, col, t); draw_doodles(fr, QLAYOUT, t, t / 1.0)
    for k in range(3):   # 3 cartes mystère en éventail
        p = ease_out((t - 0.05 - 0.08 * k) / 0.45)
        place(fr, SH_MYST, W / 2 + (k - 1) * 230 * K, CY + abs(k - 1) * 40 * K + (1 - p) * H * 0.6 + math.sin(t * 1.5 + k) * 10 * K, 0.62, -(k - 1) * 12)
    tag(fr, "JEU DE MÉMOIRE", W / 2, int(1420 * K), 100, t / 0.4, -3, "6 cartes gradées · 5 secondes")
    return fr

def memo_scene(t, tl):
    col = MEMO_COL; fr = Image.new("RGBA", (W, H), col + (255,)); ribbons(fr, col, t); draw_doodles(fr, LAYOUTS[0], t, tl / 1.0)
    head(fr)
    grid(fr, t, {}, enter=tl / 0.4)
    tag(fr, "RETIENS-LES !", W / 2, int(330 * K), 70, (tl - 0.1) / 0.35, 3)
    j = min(4, int(tl / STEP)); big_num(fr, str(5 - j), tl, j * STEP)
    return fr

def flip_scene(t, tl):
    col = MEMO_COL; fr = Image.new("RGBA", (W, H), col + (255,)); ribbons(fr, col, t); draw_doodles(fr, LAYOUTS[0], t, 2.0)
    head(fr)
    grid(fr, t, {n: 1 - ease_out((tl - 0.07 * k) / 0.3) for k, n in enumerate(GRID)})
    tag(fr, "À TOI DE JOUER !", W / 2, int(1500 * K), 90, (tl - 0.45) / 0.3, -3)
    return fr

def round_scene(i, tl, t):
    n, question = ROUNDS[i]; col = SCOL[i]
    fr = Image.new("RGBA", (W, H), col + (255,)); ribbons(fr, col, t)
    draw_doodles(fr, LAYOUTS[(i + 1) % len(LAYOUTS)] if tl >= Q + CNT else QLAYOUT, t, (tl - (Q + CNT if tl >= Q + CNT else 0.05)) / 1.0)
    head(fr, f"{i + 1}/{len(ROUNDS)}")
    done = {m for m, _ in ROUNDS[:i]}
    face = {m: (1.0 if m in done else 0.0) for m in GRID}
    k = GRID.index(n); gx, gy = POS[k]
    rv = Q + CNT
    if tl < rv:
        grid(fr, t, face, hot=n)
        clue_box(fr, i + 1, question, W / 2, int(1450 * K), tl / 0.3, True, rot=-2 if i % 2 else 2)
        if tl >= Q: dots(fr, min(3, int((tl - Q) / (CNT / 3)) + 1), col)
        return fr
    # révélation : la carte se retourne en volant au centre, puis revient à sa place
    grid(fr, t, face, skip=n)
    fr = Image.blend(fr, Image.new("RGBA", fr.size, col + (255,)), 0.6 if tl < rv + REV else 0.6 * (1 - ease_out((tl - rv - REV) / BACKT)))
    if tl < rv + REV:
        rl = tl - rv; q = ease_out(rl / 0.4)
        x = gx + (W / 2 - gx) * q; y = gy + (CY - gy) * q; sc = GS + (1 - GS) * q
        flip_place(fr, SH[n], SH_MYST, x, y + math.sin(t * 1.5) * 12 * K * q, sc, rl / 0.35, 3 * math.sin(t * 1.1) * q)
        grade_stamp(fr, W / 2 + CW / 2 - int(10 * K), CY - int(360 * K), *GRADE[n], (rl - 0.35) / 0.4)
        tag(fr, NAME[n], W / 2, int(1410 * K), 92, (rl - 0.25) / 0.4, -3)
        dots(fr, 3, col)
        if 0.3 <= rl < 0.42: fr = Image.blend(fr, Image.new("RGBA", fr.size, (255, 255, 255, 255)), 0.7 * (1 - (rl - 0.3) / 0.12))
    else:
        q = ease_out((tl - rv - REV) / BACKT)
        flip_place(fr, SH[n], SH_MYST, W / 2 + (gx - W / 2) * q, CY + (gy - CY) * q, 1 + (GS - 1) * q, 1.0)
    return fr

def outro_scene(t, tl):
    col = MYSTERY_CYCLE[int(tl / 0.2) % len(MYSTERY_CYCLE)] if tl > 1.6 else INTRO_COL
    fr = Image.new("RGBA", (W, H), col + (255,)); ribbons(fr, col, t); draw_doodles(fr, QLAYOUT, t, tl / 1.0)
    for k, n in enumerate(GRID):   # éventail des 6 cartes
        p = ease_out((tl - 0.15 - k * 0.07) / 0.45)
        if p <= 0.01: continue
        a = (k - 2.5) * 11; cx = W / 2 + (k - 2.5) * 120 * K; cy = int(900 * K) + abs(k - 2.5) * 22 * K + (1 - p) * H * 0.5
        place(fr, SH[n], cx, cy, 0.72, -a)
    tag(fr, "T'AS EU COMBIEN SUR 6 ?", W / 2, int(300 * K), 66, (tl - 0.05) / 0.4, 2)
    tag(fr, "DIS-LE EN COMMENTAIRE", W / 2, int(1470 * K), 46, (tl - 0.8) / 0.4, -2)
    p = back((tl - 1.3) / 0.4)
    if p > 0.01:
        fb = anton(80); d0 = ImageDraw.Draw(fr); s_ = "ABONNE-TOI"; tw = text_w(d0, s_, fb); bw, bh = tw + int(120 * K), int(150 * K)
        pill = Image.new("RGBA", (bw + int(12 * K), bh + int(12 * K))); pd = ImageDraw.Draw(pill)
        pd.rounded_rectangle([int(10 * K), int(10 * K), bw + int(10 * K), bh + int(10 * K)], radius=bh // 2, fill=INK)
        pd.rounded_rectangle([0, 0, bw, bh], radius=bh // 2, fill=WHITE, outline=INK, width=max(2, int(5 * K)))
        pd.text((int(60 * K), int(18 * K)), s_, font=fb, fill=INK); place(fr, pill, W / 2, int(1680 * K), p, 0)
    return fr

def scene(t):
    if t < T_MEMO: return intro_scene(t)
    if t < T_FLIP: return memo_scene(t, t - T_MEMO)
    if t < T_GAME: return flip_scene(t, t - T_FLIP)
    if t < T_OUT: i = int((t - T_GAME) // SEG); return round_scene(i, t - T_GAME - i * SEG, t)
    return outro_scene(t, t - T_OUT)

# coulée de couleur : vers la mémorisation, entre les manches, vers la fin
BOUNDS = [(T_MEMO, MEMO_COL)] + [(T_GAME + i * SEG, SCOL[i]) for i in range(len(ROUNDS))] + [(T_OUT, INTRO_COL)]
def frame(t):
    fr = scene(t)
    for j, (b, col) in enumerate(BOUNDS):
        if b - DRIP <= t < b and not (j == 1):          # pas de coulée entre « à toi de jouer » et la 1re manche : même grille
            fr.paste(Image.new("RGBA", fr.size, col + (255,)), (0, 0), drip_mask((t - (b - DRIP)) / DRIP, j + 3))
    return fr

def build_sfx():
    a = np.zeros(int((T_END + 1.5) * SR), np.float32)
    def put(t, s): i = int(t * SR); a[i:i + len(s)] += s[:max(0, len(a) - i)]
    put(0.1, whoosh()); put(1.6 * 0 + 0.3, popsnd(0.3))
    put(T_MEMO - DRIP, whoosh())
    for j in range(5): put(T_MEMO + j * STEP, tick(1800 if j % 2 == 0 else 1300, v=0.45))
    for k in range(6): put(T_FLIP + 0.07 * k, popsnd(0.12))
    put(T_FLIP + 0.45, popsnd(0.35))
    for i in range(len(ROUNDS)):
        t0 = T_GAME + i * SEG
        if i: put(t0 - DRIP, whoosh())
        put(t0 + 0.05, popsnd(0.3))
        for k in range(3): put(t0 + Q + k * CNT / 3, tick(1800, v=0.45))
        put(t0 + Q + CNT, whoosh()); put(t0 + Q + CNT + 0.3, ding()); put(t0 + Q + CNT + REV, whoosh())
    put(T_OUT - DRIP, whoosh()); put(T_OUT + 1.3, popsnd(0.35))
    return a

if __name__ == "__main__":
    if STILLS:
        for s in STILLS: frame(s).convert("RGB").resize((int(360), int(640))).save(f"/tmp/claude-0/s/705508405350/scratchpad/memo/d_still_{s:.2f}.png")
        print("T_END", round(T_END, 2), "T_GAME", T_GAME, "SEG", SEG); sys.exit()
    raw = "/tmp/claude-0/s/705508405350/scratchpad/memo_devine.f32"; build_sfx().tofile(raw)
    enc = ["-c:v", "libx264", "-preset", "veryfast" if PREV else "slow", "-crf", "26" if PREV else "17", "-pix_fmt", "yuv420p"]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", raw, "-stream_loop", "-1", "-i", MUSIC, "-filter_complex",
                          f"[2:a]volume=0.35,afade=t=out:st={T_END - 1}:d=1[m];[1:a][m]amix=2:duration=first:normalize=0,atrim=0:{T_END}[a]",
                          "-map", "0:v", "-map", "[a]", "-t", str(T_END), *enc, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f_ in range(int(T_END * FPS)): p.stdin.write(frame(f_ / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait(); print(OUT, round(T_END, 2))
