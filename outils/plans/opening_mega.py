# Plan « Opening dynamique » (31/12) : 3 boosters japonais MEGA ouverts sur le tapis. Rushs IMG_1889 à 1891 (720x1280 une fois tournés).
# Le son des rushs n'est PAS utilisé (une autre voix la guide derrière) : musique rythmée + bruitages maison.
# Ordre des rushs gardé ; seul le hook (le holo du booster 2) est montré en premier.
import os
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
U = "/root/.claude/uploads/a5ee1608-dc7c-5727-bbc8-9d237feaef99"
R = {"89": f"{U}/8e7e3502-IMG_1889.mp4", "90": f"{U}/d4277a00-IMG_1890.mp4", "91": f"{U}/226683a8-IMG_1891.mp4"}
MUSIC = f"{REPO}/montage/musique_elevenlabs.mp3"; MUSIC_VOL = 0.55

# (rush, début, fin, rôle)
SEQ = [("90", 87.2, 88.9, "hook"),
       ("89", 2.0, 4.5, "intro"), ("90", 1.0, 3.0, None),
       ("90", 20.5, 23.5, "b1"), ("90", 26.5, 28.0, None),
       ("90", 38.6, 39.5, "c"), ("90", 41.2, 42.0, "c"), ("90", 43.6, 44.5, "c"), ("90", 45.6, 46.5, "c"),
       ("90", 48.0, 48.9, "c"), ("90", 51.8, 52.8, "c"),
       ("90", 58.5, 61.5, "b2"), ("90", 68.0, 69.2, None),
       ("90", 74.8, 76.0, "c"), ("90", 78.5, 79.6, "c"), ("90", 83.0, 84.0, "c"), ("90", 85.0, 86.0, "c"),
       ("90", 86.8, 89.4, "holo"),
       ("90", 92.0, 95.0, "b3"), ("91", 0.6, 2.0, None),
       ("91", 4.2, 5.2, "c"), ("91", 6.2, 7.2, "c"), ("91", 8.2, 9.2, "c"), ("91", 9.8, 10.8, "c"), ("91", 11.2, 12.2, "c"),
       ("91", 13.5, 15.5, "bof"), ("91", 17.5, 20.5, "fin")]
SHOTS, CROPS, STICKERS, FLASHES, NEON = [], {}, [], [], []
t = 0.0
for k, (r, a, b, role) in enumerate(SEQ):
    d = b - a; SHOTS.append((R[r], a, b))
    CROPS[k] = (.50, .56, 1.15) if role in ("c", "holo", "hook") else (.50, .50, 1.05)
    if role == "hook":
        NEON.append((0.05, d, ["opening"], 330, 140)); STICKERS.append((0.3, d, "3 boosters MEGA", 540, 1500, -4))
    elif role == "intro": STICKERS.append((t + 0.1, t + d + 2.0, "boosters japonais", 330, 330, -6))
    elif role in ("b1", "b2", "b3"): STICKERS.append((t + 0.1, t + d, f"booster {role[1]}/3", 300, 330, -6))
    elif role == "holo": FLASHES.append(t + 0.05); STICKERS.append((t + 0.3, t + d, "petit holo !", 760, 420, 6))
    elif role == "bof": STICKERS.append((t + 0.1, t + d, "malheureusement...", 540, 1500, -3))
    elif role == "fin": STICKERS.append((t + 0.1, t + d + 1.5, "ta préférée ?", 540, 330, -4))
    if k == 0: FLASHES.append(0.02)
    t += d
TAIL = 1.5
SUBSCRIBE = t - 2.2
