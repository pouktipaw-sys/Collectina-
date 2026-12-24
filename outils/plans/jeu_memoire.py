# Plan « Jeu de mémoire » (24/12) : 6 slabs posés face visible, 5 secondes pour les retenir, puis retournés ; elle les révèle un par un.
# Karaclée 9, Magicarpe 9, Tiplouf 9.5, Groudon 9.5, Xerneas 9.5, Goupix 9. Sa VRAIE voix (son des rushs), meilleures prises, ordre du rush.
# Rushs du 24/12 (dans l'ordre du tournage) : IMG_1841.MOV (intro, 4K), IMG_1842.MOV (grille, 4K), « 1224 (3)(1)-1.mp4 », « -2.mp4 ».
# Coupés : « Écoute-moi, c'est Collectina » (1re prise), « Oh là là, c'est bizarre », les prises ratées de « ça te dirait de travailler… »,
# « Je te propose d'en commencer avec 6 » (doublon), « Oulà », le 1er « Et maintenant ici », « Saurais-tu me dire c'est lequel » (1re prise),
# l'aparté « Tu vas manger ? … Non, moi je veux pas », le 1er « Dis-moi ton score en commentaire » (doublon), le retournement des 6 cartes (sous la bulle).
import os, math, subprocess, wave
import numpy as np

UPL = "/mnt/user-data/uploads"
SRC = {"c1": os.environ.get("MEMO_C1", f"{UPL}/be2e6164-6dec-44bb-9ab1-1a7bc88b8074/IMG_1841.MOV"),
       "c2": os.environ.get("MEMO_C2", f"{UPL}/1491577b-a906-438a-a46d-1bc0bc8bb22a/IMG_1842.MOV"),
       "p1": os.environ.get("MEMO_P1", f"{UPL}/e5876915-c598-487f-bbb6-95b04cc8eb60/1224 (3)(1)-1.mp4"),
       "p2": os.environ.get("MEMO_P2", f"{UPL}/f3120407-934e-43a3-8279-7e227972dbbb/1224 (3)(1)-2.mp4")}
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
SCR = os.environ.get("MEMO_SCRATCH", "/tmp/claude-0/s/705508405350/scratchpad/memo"); os.makedirs(SCR, exist_ok=True)
SR = 48000
CLEAN = "highpass=f=100,afftdn=nr=12:nf=-50:tn=1,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,equalizer=f=3000:t=q:w=1.2:g=2"

# ---------------------------------------------------------------- un seul fichier son : les 4 rushs bout à bout (décalages OFF) + une zone de tic-tac
OFF, _t = {}, 0.0
for k in ("c1", "c2", "p1", "p2"):
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC[k]], capture_output=True, text=True).stdout)
    OFF[k] = _t; _t += math.ceil(d) + 1
OFF["sfx"] = _t
TICK_MEMO, TICK_SUSP = 0.0, 7.0          # dans la zone sfx : 5 tics (1 par seconde), puis 3 tics rapides (1 par 0,5 s)
VOICE = f"{SCR}/memo_voix.wav"
if not os.path.exists(VOICE):
    buf = np.zeros(int((_t + 10) * SR), np.float32)
    for k in ("c1", "c2", "p1", "p2"):
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", SRC[k], "-vn", "-ac", "1", "-ar", str(SR), "-af", CLEAN, "-f", "f32le", "-"],
                                         capture_output=True, check=True).stdout, np.float32)
        i = int(OFF[k] * SR); buf[i:i + len(x)] = x
    tt = np.arange(int(0.05 * SR)) / SR
    def click(f): return (np.sin(2 * math.pi * f * tt) * np.exp(-tt * 90)).astype(np.float32)
    for j, s in enumerate([TICK_MEMO + 0.05 + i for i in range(5)] + [TICK_SUSP + 0.05 + 0.5 * i for i in range(3)]):
        a = int((OFF["sfx"] + s) * SR); c = click(2600 if j % 2 == 0 else 1700); buf[a:a + len(c)] += 0.12 * c
    with wave.open(VOICE, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(buf, -1, 1) * 32767).astype(np.int16).tobytes())
VOICE_NORM = True
MUSIC = f"{REPO}/montage/musique_douce.mp3"

def _w(k, s):
    return [[(w.rsplit("@", 1)[0].replace("_", " "), OFF[k] + float(w.rsplit("@", 1)[1])) for w in g.split()] for g in s.split("/")]

# ---------------------------------------------------------------- déroulé : (type, rush, début, fin, mots, plans vidéo [(rush, début, fin|None)])
# « v » = un morceau de SA voix (vidéo calée dessus par défaut) ; « memo » = 5 s pour retenir ; « susp » = 3-2-1 avant la révélation ; « bulle » = transition
SEG = [
    ("v", "c1", 3.38, 5.80, _w("c1", "Salut,@3.40 toi_!@3.66 / C'est@4.00 Collectina_!@4.10 / Tu@4.90 viens@5.02 jouer@5.10 / avec@5.24 moi_?@5.40"), None),
    ("v", "c1", 16.82, 19.00, _w("c1", "Ça@16.84 te@17.16 dirait@17.30 / de@17.54 travailler@17.72 / ta@17.78 mémoire@17.92 / avec@18.10 des@18.20 Pokémon_?@18.34"), None),
    ("v", "c1", 32.80, 34.90, _w("c1", "Je@32.86 vais@33.52 te@33.68 mettre@33.84 / plusieurs@34.04 Pokémon.@34.34"), None),
    ("v", "c1", 35.60, 37.65, _w("c1", "D'abord,@35.64 on@36.00 commence@36.00 / avec@36.42 6_!@37.16"), None),
    ("v", "c2", 7.70, 10.40, _w("c2", "Je@7.74 te@7.98 laisse@8.18 / 5_secondes@8.44 / pour@9.06 les@9.32 retenir_!@9.50"), [("c2", 2.0, None)]),
    ("memo", None, 5.0, None, [], [("c2", 10.5, None)]),
    ("bulle", None, 1.4, None, ["À TOI", "DE JOUER !"], [("c2", 20.0, None)]),
    ("v", "c2", 40.84, 43.05, _w("c2", "Saurais-tu@40.86 me@41.32 dire@41.44 / qui@41.60 c'est@41.74 qui@41.88 se_cache@41.90 / derrière@42.02 cette@42.18 carte_?@42.38"), [("c2", 39.6, None)]),
    ("susp", None, 1.5, None, [], [("c2", 45.0, None)]),
    ("v", "p1", 1.40, 4.10, _w("p1", "Et@2.30 oui,@2.84 / c'était@3.22 Karaclée_!@3.40"), None),
    ("v", "p1", 11.70, 14.05, _w("p1", "Et@11.72 maintenant@11.96 ici,@12.26 / c'était@13.24 qui_?@13.36"), None),
    ("susp", None, 1.5, None, [], [("p1", 19.0, None)]),
    ("v", "p1", 21.40, 25.40, _w("p1", "Et@22.26 oui,@22.80 / c'était@23.66 Magicarpe_!@23.86"), None),
    ("v", "p1", 29.05, 30.42, _w("p1", "Celui-là,@29.10 / je@29.56 pense@29.58 que@29.72 / tout@29.88 le_monde@29.96 / l'a@30.04 retenu_!@30.20"), None),
    ("v", "p1", 32.94, 34.40, _w("p1", "Et@32.96 toi,@33.10 / tu@33.16 sauras@33.28 me@33.42 dire@33.56 / c'est@33.64 lequel_?@33.78"), None),
    ("susp", None, 1.5, None, [], [("p1", 40.5, None)]),
    ("v", "p1", 42.80, 45.95, _w("p1", "Et@43.88 oui,@44.16 / c'était@44.76 Tiplouf_!@44.94"), None),
    ("v", "p2", 0.00, 3.25, _w("p2", "Maintenant,@0.00 / derrière@0.72 celui-ci,@0.84 / c'était@1.60 qui_?@1.84"), None),
    ("susp", None, 1.5, None, [], [("p2", 3.3, None)]),
    ("v", "p2", 7.40, 9.10, _w("p2", "Groudon_!@8.42"), None),
    ("v", "p2", 10.24, 11.62, _w("p2", "Allez,@10.26 / il_en_reste@10.74 plus@11.00 / que@11.10 deux_!@11.26"), None),
    ("v", "p2", 13.54, 15.50, _w("p2", "Derrière@13.56 celui-ci…@13.88"), None),
    ("susp", None, 1.5, None, [], [("p2", 12.0, None)]),           # (pas 15.5 : la Xerneas se voit déjà)
    ("v", "p2", 17.20, 20.30, _w("p2", "Xerneas_!@19.56"), None),
    ("v", "p2", 33.68, 36.05, _w("p2", "Et@33.70 pour@33.86 finir,@34.02 / celle-ci_!@35.00"), None),
    ("susp", None, 1.5, None, [], [("p2", 36.5, None)]),
    ("v", "p2", 40.20, 42.95, _w("p2", "Une@42.06 Vulpix_!@42.40"), None),
    ("v", "p2", 55.08, 57.85, _w("p2", "Alors,@55.12 / t'as@55.54 une@55.58 bonne@55.68 mémoire@55.78 / ou@56.00 pas_?@56.16"
                                  " / Dis-moi@56.78 ton@56.98 score@57.06 / en@57.22 commentaire_!@57.38"), [("p2", 51.4, None)]),
]
# cartes : (index du segment de révélation, n°, nom, extension, note, mention)
CARDS = [(9, 1, "Karaclée", "White Flare (JP) · 2025", "9", "N-MINT"), (12, 2, "Magicarpe", "Triplet Beat (JP) · 2023", "9", "N-MINT"),
         (16, 3, "Tiplouf", "Inferno X (JP) · 2025", "9.5", "MINT"), (19, 4, "Groudon", "Storm Emeralda (JP) · 2026", "9.5", "MINT"),
         (23, 5, "Xerneas", "Ninja Spinner (JP) · 2026", "9.5", "MINT"), (26, 6, "Goupix", "Mega Brave (JP) · 2025", "9", "N-MINT")]
KEY = {"Collectina !", "mémoire", "Pokémon ?", "6 !", "5 secondes", "retenir !", "carte ?", "Karaclée !", "qui ?", "Magicarpe !", "retenu !", "lequel ?",
       "Tiplouf !", "Groudon !", "deux !", "Xerneas !", "celle-ci !", "Vulpix !", "mémoire", "score", "commentaire !"}
TAIL = 1.6

SHOTS, VOICE_PIECES, WORDS, GROUPS, TRANSITIONS, SEGT, COUNTS = [], [], [], [], [], [], []
t = 0.0
for typ, k, a, b, words, vid in SEG:
    d = (b - a) if typ == "v" else a
    if typ == "v":
        VOICE_PIECES.append((OFF[k] + a, OFF[k] + b, t))
        for g in words: WORDS += g; GROUPS.append([w for w, _ in g])
        vid = vid or [(k, a, None)]
    elif typ == "memo":
        VOICE_PIECES.append((OFF["sfx"] + TICK_MEMO, OFF["sfx"] + TICK_MEMO + 5.0, t)); COUNTS += [(t + i, t + i + 1, str(5 - i)) for i in range(5)]
    elif typ == "susp":
        VOICE_PIECES.append((OFF["sfx"] + TICK_SUSP, OFF["sfx"] + TICK_SUSP + 1.5, t)); COUNTS += [(t + 0.5 * i, t + 0.5 * i + 0.5, str(3 - i)) for i in range(3)]
    elif typ == "bulle":
        TRANSITIONS.append((t, t + d, [[w] for w in words]))
    fixed = sum(y - x for _, x, y in vid if y is not None)
    for src, x, y in vid:
        if y is None: y = x + d - fixed
        SHOTS.append((SRC[src], x, y))
    SEGT.append((t, t + d)); t += d
SUBSCRIBE = t - 1.2
DUR = t + TAIL
SHOTS[-1] = (SHOTS[-1][0], SHOTS[-1][1], SHOTS[-1][2] + TAIL)

# ---------------------------------------------------------------- habillage
LOGO = (0.0, 2.0)
NEON = [(0.30, 2.4, ["teste ta mémoire !"], 1010, 66)]
STICKERS = [(SEGT[5][0], SEGT[5][1], "retiens-les !", 540, 330 + 1100, -4),
            (SEGT[20][0], SEGT[21][1], "plus que 2 !", 330, 380, -5),
            (SEGT[27][0] + 1.0, DUR, "ton score ?", 540, 420, -4)]
BADGES, PLATES = [], []
for i, n, name, sub, note, lab in CARDS:
    a, b = SEGT[i]; a = max(a, b - 2.4)
    BADGES.append((a, b, note, lab, 860, 1230)); PLATES.append((a, b, name, sub))
    STICKERS.append((a, b, f"carte {n}/6", 300, 330, -5))

from collectina import style as S
_NUM = {}
def _num(s):
    if s not in _NUM:
        _NUM[s] = S.text_img(s, S.luck(230), (255, 255, 255), stroke=14, stroke_fill=S.HOT, shadow=(8, 12, (120, 20, 80, 150), 8), extrude=(S.PURPLE, 12))
    return _NUM[s]
def EXTRA_DRAW(ov, tt):
    for a, b, s in COUNTS:
        if a <= tt < b:
            S.paste_c(ov, _num(s), S.W / 2, 330, scale=S.ease_out_back(S.clamp((tt - a) / 0.2), 2.2))
