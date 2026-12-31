# Plan « Opening dynamique » (31/12) : 3 boosters japonais « Aura Seeker » (MEGA M7) ouverts sur le tapis. Rushs IMG_1890 et 1891.
# Le son des rushs n'est PAS utilisé (une autre voix la guide derrière).
# v4 (31/12, à sa demande) : montage FLUIDE : plus de hook répété (le holo n'apparaît qu'une fois), plus de plan où l'on voit d'autres mains
# (IMG_1889 en entier, la fin d'IMG_1891), plus de carte montrée deux fois ; 38 s. Nouveau texte à dire, calé sans blancs :
# montage/opening_mega/a_dire.md. Sa voix : OPENING_VOIX=fichier.m4a + pieces dans VOIX_PIECES (à caler quand elle aura réenregistré).
# (v2/v3 utilisaient son vocal 62 : montage/opening_mega/voix_v62.wav, mots_v62.json.)
import os
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
U = "/root/.claude/uploads/a5ee1608-dc7c-5727-bbc8-9d237feaef99"
R = {"90": f"{U}/d4277a00-IMG_1890.mp4", "91": f"{U}/226683a8-IMG_1891.mp4"}
MUSIC = os.environ.get("OPENING_MUSIC", f"{REPO}/montage/musiques/c_sweet_you.mp3"); MUSIC_VOL = 0.45

# (rush, début, fin, rôle) — dans l'ordre du rush
SEQ = [("90", 0.5, 5.4, "intro"),
       ("90", 20.5, 23.5, "b1"), ("90", 26.5, 28.0, None),
       ("90", 38.6, 39.5, "c"), ("90", 41.2, 42.6, "c"), ("90", 45.6, 46.5, "c"), ("90", 48.0, 48.9, "c"), ("90", 50.2, 51.0, "c"),
       ("90", 58.5, 61.5, "b2"), ("90", 68.0, 69.2, None),
       ("90", 74.8, 76.0, "c"), ("90", 78.5, 79.6, "c"), ("90", 83.0, 84.0, "c"), ("90", 85.0, 86.0, "c"),
       ("90", 86.6, 89.6, "holo"),
       ("90", 92.0, 95.0, "b3"), ("91", 0.6, 2.0, None),
       ("91", 4.2, 5.2, "c"), ("91", 8.2, 9.2, "c"), ("91", 9.8, 10.8, "c"), ("91", 11.2, 12.6, "fin")]
SHOTS, CROPS, STICKERS, FLASHES, NEON = [], {}, [], [], []
t = 0.0
for k, (r, a, b, role) in enumerate(SEQ):
    d = b - a; SHOTS.append((R[r], a, b))
    CROPS[k] = (.50, .56, 1.15) if role in ("c", "holo", "fin") else (.50, .50, 1.05)
    if role == "intro": NEON.append((0.05, d, ["opening"], 330, 140)); STICKERS.append((0.4, d, "Aura Seeker", 540, 1500, -4))
    elif role in ("b1", "b2", "b3"): STICKERS.append((t + 0.1, t + d, f"booster {role[1]}/3", 300, 330, -6))
    elif role == "holo": FLASHES.append(t + 0.05); STICKERS.append((t + 0.3, t + d, "petit holo !", 760, 420, 6))
    elif role == "fin": STICKERS.append((t + 0.1, t + d + 2.4, "ta préférée ?", 540, 330, -4))
    t += d
TAIL = 2.4
SUBSCRIBE = t + 0.3
if os.environ.get("OPENING_VOIX"):
    VOICE = os.environ["OPENING_VOIX"]; VOICE_PIECES = eval(os.environ.get("VOIX_PIECES", "None"))
