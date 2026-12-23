"""3 jeux « défi » avec le motion design de Devine la carte v2 (fond de couleur par carte, dessins au trait, rubans, coulée de couleur,
étiquettes noir et blanc), sur ses 6 slabs. Sans voix : elle peut poser sa vraie voix par-dessus.
  zoom  : ZOOM EXTRÊME, devine la carte à partir d'un détail qui se dézoome (4 cartes)
  vf    : VRAI OU FAUX spécial pros (5 affirmations vérifiées)
  note  : 9 OU 9.5 ?, la note SFG est cachée (6 slabs, notes lues sur les étiquettes)
Usage (depuis outils/) : python3 defis_devine.py zoom|vf|note [--preview]  → montage/jeux/defi_<jeu>[_apercu].mp4"""
import os, sys, math, subprocess
import numpy as np
os.environ.setdefault("DEVINE_S", "/tmp/claude-0/s/705508405350/scratchpad/dvs")   # polices (fonts/) + cartes (devine/*.png)
GAME = sys.argv[1]; PREV = "--preview" in sys.argv
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "montage")
OUT = f"{ROOT}/jeux/defi_{GAME}{'_apercu' if PREV else ''}.mp4"; os.makedirs(f"{ROOT}/jeux", exist_ok=True)
sys.argv = [sys.argv[0], OUT] + (["--preview"] if PREV else [])
from PIL import Image, ImageDraw, ImageFilter
import montage_devine_v2 as V
from montage_devine_v2 import (W, H, K, FPS, CW, CY, WHITE, INK, COLORS, INTRO_COL, QLAYOUT, LAYOUTS, SH_CARD, SH_MYST, CARD,
                               anton, inter, text_w, clamp, ease_out, ease_io, back, ribbons, draw_doodles, place, shadowed, tag,
                               clue_box, grade_stamp, mystery_scene, drip_mask, lighten, darken)
from jeux_commun import tick, ding, whoosh, pop as popsnd, MUSIC, SR
ORDER = ["grodoudou", "groudon", "psykokwak", "goupix", "xerneas", "givrali"]      # = ordre de montage_devine.CARDS (couleurs, images)
IDX = {n: k for k, n in enumerate(ORDER)}
NAMES = {"grodoudou": "GRODOUDOU", "groudon": "GROUDON", "psykokwak": "PSYKOKWAK", "goupix": "GOUPIX", "xerneas": "XERNEAS", "givrali": "GIVRALI VMAX"}
GRADES = {"grodoudou": ("9", "N.MINT"), "groudon": ("9.5", "MINT"), "psykokwak": ("9", "N.MINT"), "goupix": ("9", "N.MINT"),
          "xerneas": ("9.5", "MINT"), "givrali": ("9.5", "MINT")}                    # lues sur les étiquettes SFG
PINK = (255, 92, 190)
# ------------------------------------------------------------------ configuration des jeux
if GAME == "zoom":
    TITLE, SUB, Q = "ZOOM EXTRÊME", "devine la carte avec un détail", "T'EN AS EU COMBIEN ?"
    ITEMS = ["groudon", "psykokwak", "xerneas", "givrali"]
    FOCUS = {"groudon": (0.25, 0.50), "psykokwak": (0.45, 0.55), "xerneas": (0.30, 0.40), "givrali": (0.50, 0.47)}
    ZOOMS = [4.2, 2.5, 1.55]; STEP = 1.45; RV = 3 * STEP; SEG = RV + 2.0
    STEPTXT = ["Zoom max… c'est qui ?", "On dézoome un peu…", "Dernière chance !"]
elif GAME == "vf":
    TITLE, SUB, Q = "VRAI OU FAUX", "spécial pros", "T'EN AS EU COMBIEN ?"
    ITEMS = ["groudon", "xerneas", "goupix", "givrali", "grodoudou"]
    VF = {"groudon": ("Groudon est de type Eau.", False, "Il est de type Sol !"),
          "xerneas": ("Xerneas est la mascotte de Pokémon X.", True, "Et Yveltal, celle de Pokémon Y"),
          "goupix": ("Goupix a neuf queues.", False, "Il en a six ! Feunard en a neuf"),
          "givrali": ("Givrali est apparu en 4e génération.", True, "Dans Diamant et Perle"),
          "grodoudou": ("Rondoudou évolue avec une Pierre Soleil.", False, "C'est avec une Pierre Lune !")}
    STEP = 0.8; T0 = 0.7; RV = T0 + 3 * STEP; SEG = RV + 2.3
else:
    TITLE, SUB, Q = "9 OU 9.5 ?", "devine la note de mes slabs", "T'EN AS EU COMBIEN ?"
    ITEMS = ORDER; STEP = 0.7; T0 = 0.5; RV = T0 + 3 * STEP; SEG = RV + 2.0
INTRO, OUTRO = 2.4, 4.0; N = len(ITEMS); T_END = INTRO + N * SEG + OUTRO
# ------------------------------------------------------------------ éléments
HI = {n: Image.open(f"{ROOT}/devine/cartes/{n}.jpg").convert("RGB") for n in ITEMS}
def frame_box(w, h):
    """Cadre blanc à bord noir (même trait que les étiquettes) autour de la fenêtre de zoom."""
    m = int(14 * K); im = Image.new("RGBA", (w + 2 * m, h + 2 * m)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w + 2 * m - 1, h + 2 * m - 1], radius=int(28 * K), fill=WHITE, outline=INK, width=max(2, int(5 * K))); return im, m
ZW, ZH = CW, int(CW * 1.45)
def zoom_view(n, z):
    im = HI[n]; fx, fy = FOCUS[n]; cw = im.width / z; ch = cw * ZH / ZW
    x0 = clamp(fx * im.width - cw / 2, 0, im.width - cw); y0 = clamp(fy * im.height - ch / 2, 0, im.height - ch)
    v = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((ZW, ZH), Image.LANCZOS).convert("RGBA")
    mk = Image.new("L", (ZW, ZH), 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, ZW - 1, ZH - 1], radius=int(20 * K), fill=255); v.putalpha(mk)
    fb, m = frame_box(ZW, ZH); fb.alpha_composite(v, (m, m)); return shadowed(fb)
def covered(n):
    """La carte avec la note SFG cachée sous une pastille noire « ? »."""
    c = CARD[IDX[n]].copy(); d = ImageDraw.Draw(c); w, h = c.size
    x0, y0, x1, y1 = int(0.705 * w), int(0.03 * h), int(0.99 * w), int(0.172 * h)
    d.rounded_rectangle([x0, y0, x1, y1], radius=int(16 * K), fill=INK, outline=WHITE, width=max(2, int(4 * K)))
    f = anton(int((y1 - y0) / K * 0.62)); tw = text_w(d, "?", f); d.text(((x0 + x1 - tw) / 2, y0 + (y1 - y0) * 0.08), "?", font=f, fill=WHITE)
    return shadowed(c)
COV = {n: covered(n) for n in ITEMS} if GAME == "note" else {}
def pill(txt, state, dark=False):
    """state 0 : neutre (blanc, trait noir) ; 1 : bonne réponse (rose) ; 2 : mauvaise (éteinte)."""
    f = anton(70); d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1))); tw = text_w(d0, txt, f)
    bw, bh = max(int(300 * K), tw + int(110 * K)), int(130 * K)
    im = Image.new("RGBA", (bw + int(12 * K), bh + int(12 * K))); d = ImageDraw.Draw(im)
    d.rounded_rectangle([int(10 * K), int(10 * K), bw + int(10 * K), bh + int(10 * K)], radius=bh // 2, fill=INK)
    fill = (INK if dark else PINK) if state == 1 else WHITE   # sur le fond rose de Grodoudou, la bonne réponse passe en noir
    d.rounded_rectangle([0, 0, bw, bh], radius=bh // 2, fill=fill, outline=INK, width=max(2, int(5 * K)))
    d.text(((bw - tw) / 2, int(14 * K)), txt, font=f, fill=WHITE if state == 1 else INK)
    if state == 2: im.putalpha(im.getchannel("A").point(lambda v: int(v * 0.4)))
    return im
PILLS = {}
def get_pill(txt, st_, dark=False):
    if (txt, st_, dark) not in PILLS: PILLS[(txt, st_, dark)] = pill(txt, st_, dark)
    return PILLS[(txt, st_, dark)]
def dots(fr, k_on, col):
    d = ImageDraw.Draw(fr)
    for k in range(3):
        cx = W // 2 + (k - 1) * int(44 * K); cy = int(H - 60 * K); r = int(11 * K)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE if k < k_on else darken(col, 0.25), outline=WHITE, width=max(1, int(3 * K)))
def corners(fr, i, t, enter):
    left = SH_CARD[IDX[ITEMS[i - 1]]] if i > 0 else SH_MYST; dy = (1 - enter) * 300 * K
    place(fr, left, -0.02 * W, H * 0.95 + dy + math.sin(t * 1.4) * 8 * K, 0.62, -38)
    place(fr, SH_MYST, 1.02 * W, H * 0.96 + dy + math.sin(t * 1.4 + 1) * 8 * K, 0.62, 34)
def flash(fr, rl):
    if rl < 0.1: return Image.blend(fr, Image.new("RGBA", fr.size, (255, 255, 255, 255)), 0.75 * (1 - rl / 0.1))
    return fr
# ------------------------------------------------------------------ scènes
def head(fr, i):
    tag(fr, TITLE, W / 2, int(150 * K), 58, 1.0, 0, None)
    d = ImageDraw.Draw(fr); fc = anton(34); s_ = f"{i + 1}/{N}"; d.text((W - int(70 * K) - text_w(d, s_, fc), int(128 * K)), s_, font=fc, fill=WHITE)
def item_scene(i, tl, t):
    n = ITEMS[i]; col = COLORS[IDX[n]]
    fr = Image.new("RGBA", (W, H), col + (255,)); ribbons(fr, col, t)
    draw_doodles(fr, LAYOUTS[IDX[n]] if tl >= RV else QLAYOUT, t, (tl - (RV if tl >= RV else 0.1)) / 1.0)
    enter = ease_out(tl / 0.5); corners(fr, i, t, enter); head(fr, i)
    bob = math.sin(t * 1.5) * 12 * K; rot = 3 * math.sin(t * 1.1); yin = (1 - enter) * -H * 0.7; rin = (1 - enter) * 25
    rl = tl - RV; k_on = min(3, int(max(0, tl - (0 if GAME == "zoom" else T0)) // STEP) + (1 if GAME == "zoom" else 0))
    if GAME == "zoom":
        if tl < RV:
            s = min(2, int(tl // STEP)); a = s * STEP; z0 = ZOOMS[s - 1] if s else ZOOMS[0]
            z = z0 + (ZOOMS[s] - z0) * ease_out((tl - a) / 0.4)
            place(fr, zoom_view(n, z), W / 2, CY + bob + yin, 1.0, rot + rin)
            clue_box(fr, s + 1, STEPTXT[s], W / 2, int(1390 * K), (tl - a) / 0.35, True, rot=-2 if s % 2 else 2); dots(fr, s + 1, col)
        else:
            p = 1 + 0.08 * math.sin(math.pi * clamp(rl / 0.35)); place(fr, SH_CARD[IDX[n]], W / 2, CY + bob, p, rot * ease_out(rl / 0.4))
            tag(fr, NAMES[n], W / 2, int(1410 * K), 92, (rl - 0.1) / 0.4, -3); dots(fr, 3, col); fr = flash(fr, rl)
    elif GAME == "vf":
        txt, ok, why = VF[n]
        place(fr, SH_CARD[IDX[n]], W / 2, int(720 * K) + bob + yin, 0.78, rot + rin)
        clue_box(fr, "?", txt, W / 2, int(1300 * K), (tl - 0.15) / 0.35, True, rot=2)
        for j, (lab, val) in enumerate([("VRAI", True), ("FAUX", False)]):
            st_ = 0 if tl < RV else (1 if val == ok else 2)
            sc = back((tl - 0.3 - 0.08 * j) / 0.35) * (1.1 if st_ == 1 else 1.0)
            place(fr, get_pill(lab, st_, col == COLORS[0]), W / 2 + (j - 0.5) * int(400 * K), int(1530 * K), sc, (-3, 3)[j])
        if tl >= RV:
            clue_box(fr, "!", why, W / 2, int(1720 * K), (rl - 0.25) / 0.35, False); fr = flash(fr, rl)
        dots(fr, k_on, col)
    else:
        g, m = GRADES[n]
        if tl < RV: place(fr, COV[n], W / 2, CY + bob + yin, 1.0, rot + rin)
        else:
            p = 1 + 0.08 * math.sin(math.pi * clamp(rl / 0.35)); place(fr, SH_CARD[IDX[n]], W / 2, CY + bob, p, rot * ease_out(rl / 0.4))
            grade_stamp(fr, W / 2 + CW / 2 - int(10 * K), CY - int(360 * K), g, m, (rl - 0.2) / 0.4)
        tag(fr, NAMES[n], W / 2, int(1400 * K), 70, (tl - 0.1) / 0.4, -3)
        for j, lab in enumerate(["9", "9.5"]):
            st_ = 0 if tl < RV else (1 if lab == g else 2)
            sc = back((tl - 0.3 - 0.08 * j) / 0.35) * (1.1 if st_ == 1 else 1.0)
            place(fr, get_pill(lab, st_, col == COLORS[0]), W / 2 + (j - 0.5) * int(380 * K), int(1610 * K), sc, (-3, 3)[j])
        dots(fr, k_on, col)
        if tl >= RV: fr = flash(fr, rl)
    return fr
def intro_scene(t):
    fr = mystery_scene(t, t, title=False)
    tag(fr, TITLE, W / 2, int(1420 * K), 100 if len(TITLE) < 11 else 84, t / 0.45, -3, SUB); return fr
def outro_scene(t, tl):
    col = V.MYSTERY_CYCLE[int(tl / 0.2) % len(V.MYSTERY_CYCLE)] if tl > 1.6 else INTRO_COL
    fr = Image.new("RGBA", (W, H), col + (255,)); ribbons(fr, col, t); draw_doodles(fr, QLAYOUT, t, tl / 1.0)
    for k, n in enumerate(ITEMS):
        p = ease_out((tl - 0.15 - k * 0.07) / 0.45)
        if p <= 0.01: continue
        c = (N - 1) / 2; place(fr, SH_CARD[IDX[n]], W / 2 + (k - c) * 120 * K, int(900 * K) + abs(k - c) * 22 * K + (1 - p) * H * 0.5, 0.72, -(k - c) * 11)
    tag(fr, Q, W / 2, int(300 * K), 66, (tl - 0.05) / 0.4, 2); tag(fr, "DIS-LE EN COMMENTAIRE", W / 2, int(1470 * K), 46, (tl - 0.9) / 0.4, -2)
    p = back((tl - 1.4) / 0.4)
    if p > 0.01:
        fb = anton(80); d0 = ImageDraw.Draw(fr); s_ = "ABONNE-TOI"; tw = text_w(d0, s_, fb); bw, bh = tw + int(120 * K), int(150 * K)
        pl = Image.new("RGBA", (bw + int(12 * K), bh + int(12 * K))); pd = ImageDraw.Draw(pl)
        pd.rounded_rectangle([int(10 * K), int(10 * K), bw + int(10 * K), bh + int(10 * K)], radius=bh // 2, fill=INK)
        pd.rounded_rectangle([0, 0, bw, bh], radius=bh // 2, fill=WHITE, outline=INK, width=max(2, int(5 * K)))
        pd.text((int(60 * K), int(18 * K)), s_, font=fb, fill=INK); place(fr, pl, W / 2, int(1680 * K), p, 0)
    return fr
def scene(t):
    if t < INTRO: return intro_scene(t)
    if t >= T_END - OUTRO: return outro_scene(t, t - (T_END - OUTRO))
    i = int((t - INTRO) // SEG); return item_scene(i, t - INTRO - i * SEG, t)
DRIP = 0.5; BOUNDS = [INTRO + i * SEG for i in range(N)] + [T_END - OUTRO]
def frame(t):
    fr = scene(t)
    for j, b in enumerate(BOUNDS):
        if b - DRIP <= t < b:
            col = COLORS[IDX[ITEMS[j]]] if j < N else INTRO_COL
            fr.paste(Image.new("RGBA", fr.size, col + (255,)), (0, 0), drip_mask((t - (b - DRIP)) / DRIP, j + 3))
    return fr
# ------------------------------------------------------------------ son : tic-tac, whoosh, ding, musique douce
def build_sfx():
    a = np.zeros(int((T_END + 1.5) * SR), np.float32)
    def put(t, s): i = int(t * SR); a[i:i + len(s)] += s[:max(0, len(a) - i)]
    put(0.1, whoosh())
    for i in range(N):
        t0 = INTRO + i * SEG; put(t0 - DRIP, whoosh())
        if GAME == "zoom":
            for k in range(int(RV / 0.35)): put(t0 + 0.2 + k * 0.35, tick(1800 if k % 2 == 0 else 1300, v=0.4))
            for s in (1, 2): put(t0 + s * STEP, popsnd(0.35))
        else:
            for k in range(3): put(t0 + T0 + k * STEP, tick(1800)); put(t0 + T0 + k * STEP + STEP / 2, tick(1300, v=0.35))
        put(t0 + RV, ding())
    put(T_END - OUTRO - DRIP, whoosh()); return a
if __name__ == "__main__":
    raw = f"/tmp/claude-0/s/705508405350/scratchpad/defi_{GAME}.f32"; build_sfx().tofile(raw)
    enc = ["-c:v", "libx264", "-preset", "veryfast" if PREV else "slow", "-crf", "26" if PREV else "17", "-pix_fmt", "yuv420p"]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", raw, "-stream_loop", "-1", "-i", MUSIC, "-filter_complex",
                          f"[2:a]volume=0.35,afade=t=out:st={T_END - 1}:d=1[m];[1:a][m]amix=2:duration=first:normalize=0,atrim=0:{T_END}[a]",
                          "-map", "0:v", "-map", "[a]", "-t", str(T_END), *enc, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f_ in range(int(T_END * FPS)): p.stdin.write(frame(f_ / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait(); print(OUT, round(T_END, 2))
