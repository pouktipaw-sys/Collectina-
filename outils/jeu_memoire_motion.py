"""Jeu de mémoire en MOTION DESIGN (24/12, à sa demande : « fait un motion design… et fait plus vite »).
Ses 6 slabs (découpés de sa grille filmée en 4K, IMG_1842) animés sur fond rose : entrée en grille, 5 s pour retenir, retournement en vague,
pour chaque carte : elle pulse, 3-2-1 rapide, elle se retourne et vole au centre (nom + note), puis reprend sa place face visible.
Sa VRAIE voix (son des rushs, nettoyé, accéléré ×1,08 sans changer sa hauteur), meilleures prises, dans l'ordre. Musique douce en fond.
Usage : python3 jeu_memoire_motion.py [--preview]"""
import sys, os, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from collectina import style as st

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "montage"); CD = f"{R}/jeu_memoire"; os.makedirs(CD, exist_ok=True)
W, H, FPS, SR = 1080, 1920, 30, 48000
PREVIEW = "--preview" in sys.argv
UPL = "/mnt/user-data/uploads"
SRC = {"c1": os.environ.get("MEMO_C1", f"{UPL}/be2e6164-6dec-44bb-9ab1-1a7bc88b8074/IMG_1841.MOV"),
       "c2": os.environ.get("MEMO_C2", f"{UPL}/1491577b-a906-438a-a46d-1bc0bc8bb22a/IMG_1842.MOV"),
       "p1": os.environ.get("MEMO_P1", f"{UPL}/e5876915-c598-487f-bbb6-95b04cc8eb60/1224 (3)(1)-1.mp4"),
       "p2": os.environ.get("MEMO_P2", f"{UPL}/f3120407-934e-43a3-8279-7e227972dbbb/1224 (3)(1)-2.mp4")}
SCR = os.environ.get("MEMO_SCRATCH", "/tmp/claude-0/s/705508405350/scratchpad/memo"); os.makedirs(SCR, exist_ok=True)
TEMPO = 1.08

# ---------------------------------------------------------------- les 6 slabs, dans la grille comme sur sa table (haut : Magicarpe, Goupix, Karaclée ; bas : Xerneas, Tiplouf, Groudon)
GRID = ["magicarpe", "goupix", "karaclee", "xerneas", "tiplouf", "groudon"]
BOX = {"magicarpe": (100, 262, 232, 455), "goupix": (237, 262, 362, 452), "karaclee": (363, 250, 502, 449),
       "xerneas": (92, 476, 230, 708), "tiplouf": (233, 476, 372, 708), "groudon": (376, 456, 521, 692)}   # en 540x960 (×4 en 4K)
if not all(os.path.exists(f"{CD}/{n}.jpg") for n in GRID):
    fr = f"{SCR}/grille4k.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "6.0", "-i", SRC["c2"], "-frames:v", "1", fr], check=True)
    g = Image.open(fr).convert("RGB")
    for n in GRID: g.crop(tuple(v * 4 for v in BOX[n])).save(f"{CD}/{n}.jpg", quality=95)
INFO = {"karaclee": ("KARACLÉE", "9", "N-MINT"), "magicarpe": ("MAGICARPE", "9", "N-MINT"), "tiplouf": ("TIPLOUF", "9.5", "MINT"),
        "groudon": ("GROUDON", "9.5", "MINT"), "xerneas": ("XERNEAS", "9.5", "MINT"), "goupix": ("GOUPIX", "9", "N-MINT")}

CW, CH = 560, 820                      # carte en grand (centre) ; en grille : ×0.5
def card_front(n):
    im = Image.open(f"{CD}/{n}.jpg").convert("RGB").resize((CW, CH), Image.LANCZOS)
    return framed(im)
def framed(im, ring=(255, 255, 255), glow=None):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 30, fill=255)
    p = 16; out = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([0, 0, out.width - 1, out.height - 1], 44, fill=ring + (255,)); out.paste(im, (p, p), m)
    g = 50; sh = Image.new("RGBA", (out.width + 2 * g, out.height + 2 * g), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([g, g + 22, g + out.width, g + 22 + out.height], 44, fill=glow or (120, 20, 80, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(30 if glow else 22)); sh.alpha_composite(out, (g, g)); return sh
def card_back(glow=False):
    """Dos maison Collectina (rose, cœur, « ? ») : pas le dos officiel."""
    im = Image.new("RGB", (CW, CH)); a = np.linspace(0, 1, CH)[:, None, None]
    im = Image.fromarray((np.array([255, 120, 200]) * (1 - a) + np.array([160, 90, 230]) * a).repeat(CW, 1).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for k in range(-CH, CW, 70): d.line([(k, 0), (k + CH, CH)], fill=(255, 160, 220), width=14)
    d.rounded_rectangle([40, 40, CW - 40, CH - 40], 30, outline=(255, 255, 255), width=10)
    im = im.convert("RGBA"); st.paste_c(im, st.heart(330, (255, 255, 255), st.HOT, 12), CW / 2, CH / 2)
    st.paste_c(im, st.text_img("?", st.luck(260), st.HOT, stroke=10, stroke_fill=(255, 255, 255)), CW / 2, CH / 2 + 10)
    return framed(im.convert("RGB"), ring=st.HOT if glow else (255, 255, 255), glow=(255, 60, 180, 255) if glow else None)
FRONT = {n: card_front(n) for n in GRID}; BACK = card_back(); BACKG = card_back(glow=True)
GS = 0.5                                                     # échelle en grille
POS = [(205, 640), (540, 640), (875, 640), (205, 1150), (540, 1150), (875, 1150)]
CENTER = (540, 860); BIG = 1.12

def big(txt, sz, col=(255, 255, 255)):
    return st.text_img(txt, st.luck(sz), col, stroke=10, stroke_fill=st.HOT, shadow=(6, 10, (120, 20, 80, 150), 8), extrude=(st.PURPLE, 10))
TITLE = [big("TESTE TA", 120), big("MÉMOIRE !", 150)]
TOI = [big("À TOI", 170), big("DE JOUER !", 140)]
NUM = {k: big(str(k), 260) for k in range(1, 6)}
NAME = {n: big(INFO[n][0], 110) for n in GRID}
BADGE = {n: st.badge_img(INFO[n][1], INFO[n][2]) for n in GRID}
RET = st.sticker_img("retiens-les !"); SCORE = st.sticker_img("ton score : ?/6"); ABO = st.sticker_img("abonne-toi")
CNT = {i: st.sticker_img(f"carte {i}/6") for i in range(1, 7)}

# ---------------------------------------------------------------- fond animé : dégradé rose + cœurs et étincelles qui flottent
def _bg():
    a = np.linspace(0, 1, H)[:, None, None]
    return Image.fromarray((np.array([255, 182, 222]) * (1 - a) + np.array([214, 160, 245]) * a).repeat(W, 1).astype(np.uint8)).convert("RGBA")
BG = _bg(); rng = np.random.default_rng(7)
FLOAT = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(30, 90), rng.uniform(0.15, 0.4), rng.uniform(0, 6.3), k % 3) for k in range(22)]
HEARTS = [st.heart(100, (255, 255, 255)), st.heart(100, (255, 120, 200))]
def background(t):
    fr = BG.copy()
    for x, y, sz, sp, ph, kind in FLOAT:
        yy = (y - t * 60 * sp * 3) % (H + 200) - 100; xx = x + math.sin(t * sp * 2 + ph) * 30
        im = HEARTS[kind % 2] if kind < 2 else st.spark()
        st.paste_c(fr, im, xx, yy, scale=sz / 100 if kind < 2 else sz / 60, angle=math.sin(t + ph) * 15, alpha=0.35)
    return fr

# ---------------------------------------------------------------- sa voix : rushs nettoyés + accélérés (×1,08), puis morceaux
CLEAN = f"highpass=f=100,afftdn=nr=12:nf=-50:tn=1,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,equalizer=f=3000:t=q:w=1.2:g=2,atempo={TEMPO},loudnorm=I=-15:TP=-1.5"
AUD = {}
for k in SRC:
    p = f"{SCR}/voix_{k}_t{TEMPO}.f32"
    if not os.path.exists(p):
        open(p, "wb").write(subprocess.run(["ffmpeg", "-v", "error", "-i", SRC[k], "-vn", "-ac", "1", "-ar", str(SR), "-af", CLEAN, "-f", "f32le", "-"],
                                           capture_output=True, check=True).stdout)
    AUD[k] = np.fromfile(p, np.float32)
def piece(k, a, b):
    """Morceau [a, b] (temps du rush ; bornes vérifiées sur l'énergie du son, les horodatages Whisper de « Groudon », « Xerneas », « Vulpix » étaient décalés d'~1 s) ; les blancs au début et à la fin sont rognés (on ne coupe jamais dans un mot)."""
    x = AUD[k]; i0, i1 = int(a / TEMPO * SR), int(b / TEMPO * SR); seg = x[i0:i1]
    e = np.sqrt(np.convolve(seg ** 2, np.ones(480) / 480, "same")); on = np.nonzero(e > 10 ** (-55 / 20))[0]   # seuil bas : on ne rogne que les vrais blancs
    if len(on): s, f = max(0, on[0] - 4800), min(len(seg), on[-1] + 7200); seg = seg[s:f]; i0 += s
    seg = seg.copy(); fd = int(0.012 * SR); seg[:fd] *= np.linspace(0, 1, fd); seg[-fd:] *= np.linspace(1, 0, fd)
    return seg, i0 / SR * TEMPO          # morceau + son début réel (temps du rush)

# ---------------------------------------------------------------- déroulé
def W_(s): return [[(w.rsplit("@", 1)[0].replace("_", " "), float(w.rsplit("@", 1)[1])) for w in g.split()] for g in s.split("/")]
VOX, WORDS, GROUPS = [], [], []
t = 0.25
def say(k, a, b, words, gap=0.06):
    global t
    seg, a2 = piece(k, a, b); VOX.append((t, seg))
    for g in W_(words):
        for w, ts in g: WORDS.append((w, t + max(0.0, ts - a2) / TEMPO))
        GROUPS.append([w for w, _ in g])
    t0 = t; t += len(seg) / SR + gap; return t0
EV = {}
EV["title"] = t
# v2 : à sa demande, « Salut toi, c'est Collectina, tu viens jouer avec moi ? » enlevé
say("c1", 16.82, 19.00, "Ça@16.84 te@17.16 dirait@17.30 / de@17.54 travailler@17.72 / ta@17.78 mémoire@17.92 / avec@18.10 des@18.20 Pokémon_?@18.34")
EV["grid_in"] = say("c1", 32.80, 34.90, "Je@32.86 vais@33.52 te@33.68 mettre@33.84 / plusieurs@34.04 Pokémon.@34.34")
say("c1", 35.60, 37.65, "D'abord,@35.64 on@36.00 commence@36.00 / avec@36.42 6_!@37.16")
say("c2", 7.70, 10.40, "Je@7.74 te@7.98 laisse@8.18 / 5_secondes@8.44 / pour@9.06 les@9.32 retenir_!@9.50", gap=0.1)
STEP = 0.8; EV["memo"] = t; t += 5 * STEP
EV["flip_all"] = t; t += 0.75; EV["toi"] = t - 0.35; t += 0.85
# (carte, [question(s)], réponse)
QA = [("karaclee", [("c2", 40.84, 43.05, "Saurais-tu@40.86 me@41.32 dire@41.44 / qui@41.60 c'est@41.74 qui@41.88 se_cache@41.90 / derrière@42.02 cette@42.18 carte_?@42.38")],
       ("p1", 2.10, 4.10, "Et@2.30 oui,@2.84 / c'était@3.22 Karaclée_!@3.40")),
      ("magicarpe", [("p1", 11.70, 14.05, "Et@11.72 maintenant@11.96 ici,@12.26 / c'était@13.24 qui_?@13.36")],
       ("p1", 22.10, 25.40, "Et@22.26 oui,@22.80 / c'était@23.66 Magicarpe_!@23.86")),
      ("tiplouf", [("p1", 29.05, 30.42, "Celui-là,@29.10 / je@29.56 pense@29.58 que@29.72 / tout@29.88 le_monde@29.96 / l'a@30.04 retenu_!@30.20"),
                   ("p1", 32.94, 34.40, "Et@32.96 toi,@33.10 / tu@33.16 sauras@33.28 me@33.42 dire@33.56 / c'est@33.64 lequel_?@33.78")],
       ("p1", 43.80, 45.95, "Et@43.88 oui,@44.16 / c'était@44.76 Tiplouf_!@44.94")),
      ("groudon", [("p2", 0.00, 3.25, "Maintenant,@0.00 / derrière@0.72 celui-ci,@0.84 / c'était@1.60 qui_?@1.84")],
       ("p2", 6.80, 7.75, "Groudon_!@6.96")),
      ("xerneas", [("p2", 10.24, 11.62, "Allez,@10.26 / il_en_reste@10.74 plus@11.00 / que@11.10 deux_!@11.26"), ("p2", 13.54, 15.50, "Derrière@13.56 celui-ci…@13.88")],
       ("p2", 18.95, 19.85, "Xerneas_!@19.15")),
      ("goupix", [("p2", 33.68, 36.05, "Et@33.70 pour@33.86 finir,@34.02 / celle-ci_!@35.00")],
       ("p2", 41.45, 42.40, "Une@41.66 Vulpix_!@41.85"))]
SUSP = 0.36; FLY = 0.38; BACKT = 0.32
ROUNDS = []
for i, (n, qs, ans) in enumerate(QA):
    q0 = t
    for q in qs: say(*q)
    s0 = t; t += 3 * SUSP
    rv = t; t += FLY; say(*ans, gap=0.0); t = max(t + 0.45, rv + 1.6)
    ret = t; t += BACKT + 0.1
    ROUNDS.append(dict(n=n, i=i + 1, q0=q0, s0=s0, rv=rv, ret=ret))
EV["end"] = t
say("p2", 55.08, 57.85, "Alors,@55.12 / t'as@55.54 une@55.58 bonne@55.68 mémoire@55.78 / ou@56.00 pas_?@56.16 / Dis-moi@56.78 ton@56.98 score@57.06 / en@57.22 commentaire_!@57.38")
EV["abo"] = t - 0.9; DUR = t + 1.4

st.KEY = {"mémoire", "Pokémon ?", "6 !", "5 secondes", "retenir !", "carte ?", "Karaclée !", "qui ?", "Magicarpe !", "retenu !", "lequel ?",
          "Tiplouf !", "Groudon !", "deux !", "Xerneas !", "celle-ci !", "Vulpix !", "score", "commentaire !"}
CAPS = st.build_caps(sorted(WORDS, key=lambda x: x[1]), GROUPS, DUR)

# ---------------------------------------------------------------- dessin
def paste_card(fr, front, back, x, y, scale, flip, alpha=1.0):
    """flip 0 = dos, 1 = face ; retournement en 3D (écrasement horizontal)."""
    c = math.cos(math.pi * st.clamp(flip)); im = back if c > 0 else front; sx = max(abs(c), 0.02)
    w, h = int(im.width * scale * sx), int(im.height * scale)
    if w < 2 or h < 2: return
    st.paste_c(fr, im.resize((w, h), Image.BILINEAR), x, y, alpha=alpha)
def ease(x): x = st.clamp(x); return x * x * (3 - 2 * x)
def frame(t):
    fr = background(t)
    # état de chaque carte : face (1) ou dos (0)
    face = {}
    for k, n in enumerate(GRID):
        if t < EV["flip_all"]: f = 1.0
        else: f = 1 - ease((t - EV["flip_all"] - 0.07 * k) / 0.3)
        for r in ROUNDS:
            if r["n"] == n and t >= r["rv"]: f = 1.0
        if t >= EV["end"]: f = max(f, ease((t - EV["end"] - 0.06 * k) / 0.3))
        face[n] = f
    cur = next((r for r in ROUNDS if r["q0"] <= t < r["ret"] + BACKT), None)
    # grille
    for k, n in enumerate(GRID):
        x, y = POS[k]
        if t < EV["grid_in"]: continue
        p = st.ease_out_back(st.clamp((t - EV["grid_in"] - 0.12 * k) / 0.35), 1.8)
        if p <= 0: continue
        if cur and cur["n"] == n and t >= cur["rv"]: continue        # elle vole au centre (dessinée plus bas)
        sc = GS * p; dim = 1.0
        if cur and cur["n"] == n and t < cur["rv"]:                  # la carte visée pulse
            sc *= 1.0 + 0.07 * (0.5 + 0.5 * math.sin((t - cur["q0"]) * 10))
            st.paste_c(fr, BACKG, x, y, scale=sc); continue
        if cur and cur["rv"] <= t: dim = 0.45
        paste_card(fr, FRONT[n], BACK, x, y + (1 - p) * 120, sc, face[n], alpha=dim)
    # carte qui vole au centre puis revient
    if cur and t >= cur["rv"]:
        k = GRID.index(cur["n"]); gx, gy = POS[k]
        if t < cur["ret"]:
            q = ease((t - cur["rv"]) / FLY); x = gx + (CENTER[0] - gx) * q; y = gy + (CENTER[1] - gy) * q; sc = GS + (BIG - GS) * q
            paste_card(fr, FRONT[cur["n"]], BACK, x, y + math.sin(t * 3) * 6 * q, sc, q)
            a = cur["rv"] + FLY * 0.8
            st.flash_sparkles(fr, t, a, CENTER[0], CENTER[1])
            if t >= a:
                st.paste_c(fr, NAME[cur["n"]], 540, 250, scale=st.pop_in(t, a, 0.3, 2.4), angle=-3)
                st.paste_c(fr, BADGE[cur["n"]], 880, 470, scale=1.15 * st.pop_in(t, a + 0.1, 0.35, 2.8), angle=math.sin((t - a) * 4) * 5)
                st.paste_c(fr, CNT[cur["i"]], 230, 420, scale=st.pop_in(t, a + 0.15), angle=-6)
        else:
            q = ease((t - cur["ret"]) / BACKT); x = CENTER[0] + (gx - CENTER[0]) * q; y = CENTER[1] + (gy - CENTER[1]) * q
            paste_card(fr, FRONT[cur["n"]], BACK, x, y, BIG + (GS - BIG) * q, 1.0)
    # 3-2-1 avant chaque révélation
    if cur and cur["s0"] <= t < cur["rv"]:
        j = int((t - cur["s0"]) / SUSP); a = cur["s0"] + j * SUSP
        st.paste_c(fr, NUM[3 - j], 540, 250, scale=st.ease_out_back(st.clamp((t - a) / 0.15), 2.4))
    # titre, mémorisation, « à toi de jouer »
    if t < EV["grid_in"] + 0.3:
        out = st.clamp((t - EV["grid_in"]) / 0.3)
        for j, im in enumerate(TITLE):
            st.paste_c(fr, im, 540, 250 + j * 150, scale=st.pop_in(t, EV["title"] + 0.1 * j, 0.35, 2.0) * (1 - out), angle=-3)
        st.paste_c(fr, st.logo_img(), 540, 1120 + math.sin(t * 2.5) * 8, scale=0.8 * st.pop_in(t, 0.0, 0.45, 1.8), alpha=1 - out)
    if EV["memo"] <= t < EV["flip_all"]:
        j = int((t - EV["memo"]) / STEP); a = EV["memo"] + j * STEP
        st.paste_c(fr, NUM[5 - j], 540, 250, scale=st.ease_out_back(st.clamp((t - a) / 0.15), 2.4))
        st.paste_c(fr, RET, 540, 1440, scale=st.pop_in(t, EV["memo"]), angle=-4)
        w = 900 * (1 - (t - EV["memo"]) / (5 * STEP))                 # barre de temps qui se vide
        ImageDraw.Draw(fr).rounded_rectangle([90, 1500, 90 + max(w, 20), 1530], 15, fill=st.HOT)
    if EV["toi"] <= t < EV["toi"] + 1.15:
        out = st.clamp((t - (EV["toi"] + 1.0)) / 0.15)
        for j, im in enumerate(TOI):
            st.paste_c(fr, im, 540, 820 + j * 170, scale=st.pop_in(t, EV["toi"] + 0.08 * j, 0.3, 2.6) * (1 - out), angle=-4)
    if t >= EV["end"]:
        st.paste_c(fr, SCORE, 540, 300, scale=1.3 * st.pop_in(t, EV["end"] + 0.2), angle=-4)
    if t >= EV["abo"]:
        st.paste_c(fr, ABO, 540, 1760 + math.sin((t - EV["abo"]) * 4) * 6, scale=1.1 * st.pop_in(t, EV["abo"]), angle=-4)
    st.draw_caption(fr, t, CAPS, y=1600)
    return fr

# ---------------------------------------------------------------- son : sa voix + bruitages + musique douce
def tick(f, d=0.045, v=0.35): x = np.arange(int(d * SR)) / SR; return (v * np.sin(2 * np.pi * f * x) * np.exp(-x * 90)).astype(np.float32)
def ding():
    x = np.arange(int(1.0 * SR)) / SR
    return (0.22 * (np.sin(2 * np.pi * 1318 * x) + 0.5 * np.sin(2 * np.pi * 1976 * x) + 0.3 * np.sin(2 * np.pi * 2637 * x)) * np.exp(-x * 5)).astype(np.float32)
def whoosh(v=0.18):
    n = int(0.25 * SR); x = np.random.default_rng(1).standard_normal(n).astype(np.float32)
    x = np.convolve(x, np.ones(30) / 30, "same"); return (v * x * np.sin(np.linspace(0, np.pi, n))).astype(np.float32)
def pop(v=0.18): x = np.arange(int(0.08 * SR)) / SR; return (v * np.sin(2 * np.pi * (500 + 2500 * x / 0.08) * x) * np.exp(-x * 40)).astype(np.float32)
A = np.zeros(int((DUR + 1) * SR), np.float32)
def put(t, s): i = int(t * SR); A[i:i + len(s)] += s[:max(0, len(A) - i)]
# v3 : à sa demande, SANS sa voix (le texte reste à l'écran, même rythme) ; musique remontée
if os.environ.get("MEMO_VOIX"): [put(t0, seg) for t0, seg in VOX]
put(0.05, whoosh()); put(EV["grid_in"], whoosh())
for k in range(6): put(EV["grid_in"] + 0.12 * k, pop(0.1))
for j in range(5): put(EV["memo"] + j * STEP, tick(2600 if j % 2 == 0 else 1700))
put(EV["flip_all"], whoosh()); put(EV["toi"], pop(0.22))
for r in ROUNDS:
    for j in range(3): put(r["s0"] + j * SUSP, tick(2200))
    put(r["rv"], whoosh()); put(r["rv"] + FLY * 0.8, ding()); put(r["ret"], whoosh(0.1))
put(EV["end"], whoosh()); put(EV["abo"], pop(0.2))

if __name__ == "__main__":
    out = f"{R}/jeu_memoire_motion" + ("_apercu" if PREVIEW else "") + ".mp4"
    raw = f"{SCR}/motion_audio.f32"; A.tofile(raw)
    stills = [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")] if "--still" in sys.argv else None
    if stills:
        for s in stills:
            im = frame(s); im.alpha_composite(st.FRAME); im.convert("RGB").resize((360, 640)).save(f"{SCR}/m_still_{s:.2f}.png")
        print("DUR", round(DUR, 2), {k: round(v, 2) for k, v in EV.items()}, [round(r["rv"], 2) for r in ROUNDS]); sys.exit()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", raw, "-stream_loop", "-1", "-i", f"{R}/musique_douce.mp3", "-filter_complex",
                          f"[2:a]volume=0.40,afade=t=out:st={DUR - 1}:d=1[m];[1:a][m]amix=2:duration=first:normalize=0,alimiter=limit=0.95,atrim=0:{DUR}[a]",
                          "-map", "0:v", "-map", "[a]", "-t", str(DUR), "-c:v", "libx264", "-crf", "24" if PREVIEW else "17",
                          "-preset", "veryfast" if PREVIEW else "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        fr = frame(i / FPS); fr.alpha_composite(st.FRAME); p.stdin.write(fr.convert("RGB").tobytes())
    p.stdin.close(); p.wait(); print(out, round(DUR, 2))
