# Plan « Test d'intuition » (30/12) : slabs posés de DOS, le spectateur devine, puis révélation. Sa vraie voix (vocaux 53-59 nettoyés,
# montage/test_intuition/voix_*.wav), musique douce. Rushs IMG_1877-1879 et IMG_1882-1884 (720x1280 une fois tournés).
# Cartes : Pyroli obscur 9 (1997, nouvelle), Créfollet 9.5 (nouvelle), Clamiral 9.5 (nouvelle) ; RE-montrées avec son accord (« m'en fiche ») :
# Dragmara 9, Méga-Gardevoir ex 9.5, Zekrom de N 9.5, Flambino 10.
import os
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
U = "/root/.claude/uploads/a5ee1608-dc7c-5727-bbc8-9d237feaef99"
R = {"77": f"{U}/6844f871-IMG_1877.mp4", "79": f"{U}/f435f9e3-IMG_1879.mp4", "82": f"{U}/f1624247-IMG_1882.mp4",
     "83": f"{U}/3038dbbf-IMG_1883.mp4", "84": f"{U}/8b823c64-IMG_1884.mp4"}
V = f"{REPO}/montage/test_intuition"
MUSIC = f"{REPO}/montage/musique_douce.mp3"; MUSIC_VOL = 0.22
SFX_VOL = 0.5

# (rush, début, fin, cx, cy, zoom, rôle)
SEQ = [
    ("77", 2.0, 6.4, .50, .48, 1.10, "intro"),
    ("79", 37.6, 41.0, .50, .48, 1.10, "q1"), ("79", 41.0, 43.4, .50, .48, 1.10, "cpt"),
    ("79", 47.0, 51.0, .50, .48, 1.05, ("r", "9", "N-MINT", "Pyroli obscur", "Rocket Gang (JP) · 1997")),
    ("82", 2.6, 5.4, .50, .50, 1.10, "q2"), ("82", 5.4, 7.8, .50, .50, 1.10, "cpt"),
    ("82", 14.2, 18.4, .50, .50, 1.05, ("r", "9.5", "MINT", "Créfollet", "Electric Breaker (JP) · 2024")),
    ("83", 8.6, 12.6, .50, .50, 1.05, None),                                                  # les 3 retournées
    ("84", 2.6, 5.4, .50, .50, 1.10, "q3"), ("84", 5.4, 7.6, .50, .50, 1.10, "cpt"),
    ("84", 9.2, 13.2, .50, .50, 1.05, ("r", "9.5", "MINT", "Méga-Gardevoir ex", "MEGA Dream ex (JP) · 2025")),
    ("84", 16.8, 19.6, .50, .50, 1.05, ("r", "9.5", "MINT", "Zekrom de N", "MEGA Dream ex (JP) · 2025")),
    ("84", 30.4, 33.6, .50, .50, 1.10, "q4"), ("84", 33.6, 36.0, .50, .50, 1.10, "cpt"),
    ("84", 68.7, 72.0, .50, .50, 1.05, ("r", "10", "PARFAIT", "Flambino", "Promo · 2026")),
]
QTXT = {"q1": ("manche 1/4", "laquelle date de 1997 ?", "voix_date_1997.wav"),
        "q2": ("manche 2/4", "laquelle te ressemble ?", "voix_te_ressemble.wav"),
        "q3": ("manche 3/4", "laquelle est la plus forte ?", None),
        "q4": ("manche 4/4", "laquelle est notée 10 ?", "voix_notee_10.wav")}
SHOTS, CROPS, STICKERS, BADGES, PLATES, FLASHES, AUDIO_CLIPS = [], {}, [], [], [], [], []
t = 0.0
for k, a, b, cx, cy, z, role in SEQ:
    i = len(SHOTS); SHOTS.append((R[k], a, b)); CROPS[i] = (cx, cy, z); d = b - a
    if role == "intro":
        AUDIO_CLIPS.append((f"{V}/voix_intro.wav", 0, 4.05, t + 0.2))
    elif role in QTXT:
        lab, q, vf = QTXT[role]
        STICKERS += [(t + 0.05, t + d + 2.4, lab, 300, 330, -6), (t + 0.25, t + d + 2.4, q, 540, 1480, -3)]
        if vf: AUDIO_CLIPS.append((f"{V}/{vf}", 0, 3.0, t + 0.3))
    elif role == "cpt":
        for j, n in enumerate("321"): STICKERS.append((t + j * d / 3, t + (j + 1) * d / 3, n, 540, 960, -4 + 4 * j))
    elif isinstance(role, tuple):
        _, note, mention, nom, serie = role
        FLASHES.append(t + 0.05); BADGES.append((t + 0.35, t + d, note, mention, 860, 360)); PLATES.append((t + 0.3, t + d, nom, serie))
    t += d
TAIL = 2.4
DUR = t + TAIL
NEON = [(0.05, 4.4, ["test", "d'intuition"], 360, 130)]
STICKERS = [(0.6, 4.4, "aucun indice", 540, 1500, -3)] + STICKERS + \
           [(t - 2.0, DUR, "t'as eu combien sur 4 ?", 540, 1300, -4), (t - 1.2, DUR, "dis ton score en com'", 540, 1480, 3)]
AUDIO_CLIPS.append((f"{V}/voix_abonne.wav", 0, 1.1, t + 0.4))
SUBSCRIBE = t + 0.4
