# Plan « Test d'intuition » (30/12) : slabs posés de DOS, le spectateur devine, puis révélation. Sa vraie voix (vocaux 53-59 nettoyés,
# montage/test_intuition/voix_*.wav), musique douce. Rushs IMG_1877, 1879, 1882-1884 (720x1280 une fois tournés).
# v2 (30/12, à sa demande) : MI-montage Collectina (vrais rushs, cadre néon, pastilles, bandeaux, flash) MI-motion design des jeux
# (style « Devine la carte » : fond uni + rubans + dessins, cartes mystère « ??? », étiquettes Anton, coulée de couleur) :
# intro, question, 3-2-1 et fin en motion design ; slabs de dos et révélations en vrais rushs.
# v3 : SES questions (1997, Mesprit = Créfollet, une ex = Méga-Gardevoir ex, notée 10), dans l'ordre des rushs.
# Cartes : Pyroli obscur 9 (1997), Créfollet 9.5, Clamiral 9.5 (nouvelles) ; RE-montrées avec son accord : Dragmara, Méga-Gardevoir, Zekrom de N, Flambino 10.
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); OUTILS = os.path.dirname(HERE); REPO = os.path.dirname(OUTILS)
sys.path.insert(0, OUTILS)
os.environ.setdefault("DEVINE_S", "/tmp/claude-0/s/705508405350/scratchpad/dvs")
_argv = sys.argv; sys.argv = [_argv[0]]            # le motion design de Devine en pleine définition (K = 1), comme l'habillage du moteur
from PIL import Image
import montage_devine_v2 as V
from montage_devine_v2 import (W, H, K, CW, WHITE, INK, COLORS, INTRO_COL, MYSTERY_CYCLE, QLAYOUT, LAYOUTS, SH_MYST, anton, text_w,
                               ease_out, back, ribbons, draw_doodles, place, shadowed, tag, clue_box, drip_mask, darken)
sys.argv = _argv
from collectina import audio as A

U = "/root/.claude/uploads/a5ee1608-dc7c-5727-bbc8-9d237feaef99"
R = {"77": f"{U}/6844f871-IMG_1877.mp4", "79": f"{U}/f435f9e3-IMG_1879.mp4", "82": f"{U}/f1624247-IMG_1882.mp4",
     "83": f"{U}/3038dbbf-IMG_1883.mp4", "84": f"{U}/8b823c64-IMG_1884.mp4"}
V_ = f"{REPO}/montage/test_intuition"
MUSIC = f"{REPO}/montage/musique_douce.mp3"; MUSIC_VOL = 0.22
SFX_VOL = 0.5
SLAB = {n: shadowed(V.prep(Image.open(f"{V_}/slabs/{n}.jpg").convert("RGB"))) for n in ["pyroli", "crefollet", "gardevoir", "zekrom", "flambino"]}

# ------------------------------------------------------------------ déroulé : ("M", scène, durée) = motion design ; ("R", rush, a, b, rôle) = vrai rush
ROUNDS = [  # (question à l'écran, vocal, nb de slabs, couleur)
    ("Laquelle date de 1997 ?", "voix_date_1997.wav", 2, COLORS[1]),
    ("Laquelle est Mesprit ?", None, 3, COLORS[5]),
    ("Laquelle est une ex ?", "voix_une_ex.wav", 3, COLORS[2]),
    ("Laquelle est notée 10 ?", "voix_notee_10.wav", 3, COLORS[0])]
REV = lambda note, mention, nom, serie: ("rev", note, mention, nom, serie)
SEQ = [("M", "intro", 3.0), ("R", "77", 2.0, 4.4, None)]
SEQ += [("M", ("q", 0), 2.3), ("R", "79", 38.0, 40.8, ("dos", 0)), ("M", ("cnt", 0), 2.1),
        ("R", "79", 47.0, 51.0, REV("9", "N-MINT", "Pyroli obscur", "Rocket Gang (JP) · 1997"))]
SEQ += [("M", ("q", 1), 2.3), ("R", "82", 2.6, 5.4, ("dos", 1)), ("M", ("cnt", 1), 2.1),
        ("R", "82", 14.2, 18.4, REV("9.5", "MINT", "Créfollet", "Electric Breaker (JP) · 2024")), ("R", "83", 8.6, 12.0, None)]
SEQ += [("M", ("q", 2), 2.1), ("R", "84", 2.6, 5.4, ("dos", 2)), ("M", ("cnt", 2), 2.1),
        ("R", "84", 9.2, 13.2, REV("9.5", "MINT", "Méga-Gardevoir ex", "MEGA Dream ex (JP) · 2025")),
        ("R", "84", 16.8, 19.6, REV("9.5", "MINT", "Zekrom de N", "MEGA Dream ex (JP) · 2025"))]
SEQ += [("M", ("q", 3), 2.3), ("R", "84", 30.4, 33.2, ("dos", 3)), ("M", ("cnt", 3), 2.1),
        ("R", "84", 68.7, 72.0, REV("10", "PARFAIT", "Flambino", "Promo · 2026")), ("M", "outro", 4.2)]

SHOTS, CROPS, STICKERS, BADGES, PLATES, FLASHES, AUDIO_CLIPS, MSEG = [], {}, [], [], [], [], [], []
TICKS, WHOOSH, DINGS = [], [], []
t = 0.0
for k, s in enumerate(SEQ):
    i = len(SHOTS)
    if s[0] == "M":
        _, sc, d = s
        nxt = next(x for x in SEQ[k:] + SEQ[:k] if x[0] == "R")       # rush caché sous le motion design (il faut une image)
        SHOTS.append((R[nxt[1]], 0.0, d)); MSEG.append((t, t + d, sc))
        if sc == "intro": AUDIO_CLIPS.append((f"{V_}/voix_intro.wav", 0, 4.05, 0.2))
        elif sc == "outro": AUDIO_CLIPS.append((f"{V_}/voix_abonne.wav", 0, 1.1, t + 1.5)); DINGS.append(t + 1.5)
        elif sc[0] == "q":
            vf = ROUNDS[sc[1]][1]
            if vf: AUDIO_CLIPS.append((f"{V_}/{vf}", 0, 3.0, t + 0.35))
            DINGS.append(t + 0.05)
        elif sc[0] == "cnt": TICKS += [t + 0.05 + j * d / 3 for j in range(3)]
        if k: WHOOSH.append(t - 0.45)
    else:
        _, r, a, b, role = s; d = b - a; SHOTS.append((R[r], a, b)); CROPS[i] = (.50, .48 if r == "79" else .50, 1.08)
        if role and role[0] == "dos":
            n = role[1]; STICKERS.append((t + 0.1, t + d, f"manche {n + 1}/4", 300, 330, -6))
        elif role and role[0] == "rev":
            _, note, mention, nom, serie = role
            FLASHES.append(t + 0.05); BADGES.append((t + 0.35, t + d, note, mention, 860, 360)); PLATES.append((t + 0.3, t + d, nom, serie))
    t += d
DUR = t
NEON = []

# ------------------------------------------------------------------ scènes de motion design (style Devine la carte)
CY = int(820 * K)
def mysteries(fr, t, n, tl, shake=0.0):
    sc = 0.5 if n == 2 else 0.4; gap = 300 if n == 2 else 330
    for j in range(n):
        p = ease_out((tl - 0.05 - 0.07 * j) / 0.4)
        x = W / 2 + (j - (n - 1) / 2) * gap * K; y = CY + (1 - p) * H * 0.6 + math.sin(t * 1.6 + j) * 10 * K
        rot = 3 * math.sin(t * 1.2 + j) + shake * math.sin(t * 14 + j * 2)
        place(fr, SH_MYST, x, y, sc, rot)

def head(fr, sub):
    tag(fr, "TEST D'INTUITION", W / 2, int(200 * K), 60, 1.0, 0)
    tag(fr, sub, W / 2 + int(250 * K), int(340 * K), 46, 1.0, 5)

from PIL import ImageDraw
def m_scene(sc, tl, t):
    if sc == "intro":
        col = INTRO_COL; fr = Image.new("RGBA", (W, H), col + (255,)); ribbons(fr, col, t); draw_doodles(fr, QLAYOUT, t, tl / 1.0)
        for j in range(3):
            p = ease_out((tl - 0.05 - 0.08 * j) / 0.45)
            place(fr, SH_MYST, W / 2 + (j - 1) * 230 * K, CY + abs(j - 1) * 40 * K + (1 - p) * H * 0.6 + math.sin(t * 1.5 + j) * 10 * K, 0.6, -(j - 1) * 12)
        tag(fr, "TEST D'INTUITION", W / 2, int(1440 * K), 96, tl / 0.4, -3, "4 manches · aucun indice")
        return fr
    if sc == "outro":
        col = MYSTERY_CYCLE[int(tl / 0.2) % len(MYSTERY_CYCLE)] if tl > 2.2 else INTRO_COL
        fr = Image.new("RGBA", (W, H), col + (255,)); ribbons(fr, col, t); draw_doodles(fr, QLAYOUT, t, tl / 1.0)
        names = list(SLAB)
        for j, n in enumerate(names):
            p = ease_out((tl - 0.15 - j * 0.08) / 0.45)
            if p <= 0.01: continue
            a = (j - 2) * 12; cx = W / 2 + (j - 2) * 175 * K; cy = int(920 * K) + abs(j - 2) * 26 * K + (1 - p) * H * 0.5
            place(fr, SLAB[n], cx, cy, 0.5, -a)
        tag(fr, "T'AS EU COMBIEN SUR 4 ?", W / 2, int(330 * K), 66, (tl - 0.05) / 0.4, 2)
        tag(fr, "DIS TON SCORE EN COMMENTAIRE", W / 2, int(1480 * K), 44, (tl - 0.8) / 0.4, -2)
        p = back((tl - 1.4) / 0.4)
        if p > 0.01:
            fb = anton(80); d0 = ImageDraw.Draw(fr); s_ = "ABONNE-TOI"; tw = text_w(d0, s_, fb); bw, bh = tw + int(120 * K), int(150 * K)
            pill = Image.new("RGBA", (bw + int(12 * K), bh + int(12 * K))); pd = ImageDraw.Draw(pill)
            pd.rounded_rectangle([int(10 * K), int(10 * K), bw + int(10 * K), bh + int(10 * K)], radius=bh // 2, fill=INK)
            pd.rounded_rectangle([0, 0, bw, bh], radius=bh // 2, fill=WHITE, outline=INK, width=max(2, int(5 * K)))
            pd.text((int(60 * K), int(18 * K)), s_, font=fb, fill=INK); place(fr, pill, W / 2, int(1680 * K), p, 0)
        return fr
    kind, i = sc; q, _, n, col = ROUNDS[i]
    fr = Image.new("RGBA", (W, H), col + (255,)); ribbons(fr, col, t)
    head(fr, f"MANCHE {i + 1}/4")
    if kind == "q":
        draw_doodles(fr, QLAYOUT, t, tl / 1.0); mysteries(fr, t, n, tl)
        clue_box(fr, i + 1, q, W / 2, int(1450 * K), tl / 0.3, True, rot=-2 if i % 2 else 2)
    else:
        draw_doodles(fr, LAYOUTS[(i + 1) % len(LAYOUTS)], t, tl / 1.0); mysteries(fr, t, n, 9.0, shake=4.0)
        j = min(2, int(tl / 0.7)); tag(fr, str(3 - j), W / 2, int(1460 * K), 150, (tl - j * 0.7) / 0.25, -3 if j % 2 else 3)
        tag(fr, "TON CHOIX ?", W / 2, int(1720 * K), 50, (tl - 0.1) / 0.3, 2)
    return fr

DRIP = 0.45
def EXTRA_DRAW(ov, t):
    for k, (a, b, sc) in enumerate(MSEG):
        if a <= t < b: ov.alpha_composite(m_scene(sc, t - a, t)); return
        if k and a - DRIP <= t < a:   # coulée de la couleur de la scène suivante sur la fin du rush
            col = INTRO_COL if sc == "outro" else ROUNDS[sc[1]][3]
            ov.paste(Image.new("RGBA", ov.size, col + (255,)), (0, 0), drip_mask((t - (a - DRIP)) / DRIP, k + 3)); return

# bruitages du motion design (tic-tac du 3-2-1, whoosh des coulées, ding des questions), ajoutés au mixage du moteur
_write = A.Mix.write
def _mix_write(self, path, music=None, music_vol=0.30):
    for x in TICKS: self.pop(x, 0.16, 1800)
    for x in WHOOSH: self.whoosh(x, 0.5, 0.22)
    for x in DINGS: self.chime(x, 0.07)
    _write(self, path, music, music_vol)
A.Mix.write = _mix_write
