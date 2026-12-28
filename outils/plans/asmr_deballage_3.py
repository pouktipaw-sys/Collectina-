# Plan « Déballage ASMR n°3 » (28/12) : colis SFG, Lakmécygne 9.5, Dragmara 9, Magirêve 9.5 ; même style que les déballages ASMR n°1 et n°2.
# Rushs : « 1228-1.mp4 » à « 1228-9.mp4 » (1080x1920, filmés du dessus, à l'endroit). Ordre des rushs respecté. Jamais la carte de dos
# (dos Pokémon dans la boîte : 1228-1 31-35 s, 1228-2 0-11 s et 26-35 s, 1228-3 16-19 s → évités).
# Son : les rushs sont presque muets (-65 dB) : leurs petits bruits (papier, boîte, plastique) sont remontés et débruités.
# v2 : sans musique, oiseaux + brise, ralenti 0,65, plans plus longs, pas de flash.
import os, math, subprocess
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))

U = "/root/.claude/uploads/a5ee1608-dc7c-5727-bbc8-9d237feaef99"; M = "/mnt/user-data/uploads"
SRC = {"r1": f"{M}/5b678e2b-6fac-48f2-89ce-b7b7f2dd79e9/1228-1.mp4", "r2": f"{M}/01d12e00-f109-4470-920d-8de19b88f818/1228-2.mp4",
       "r3": f"{U}/9a7fa41d-1228-3.mp4", "r4": f"{U}/f28882ef-1228-4.mp4", "r5": f"{U}/62e8bca8-1228-5.mp4",
       "r6": f"{M}/1435c46b-9587-4201-9831-acd682471502/1228-6.mp4", "r7": f"{U}/a1aa2edf-1228-7.mp4",
       "r8": f"{U}/8493f2c8-1228-8.mp4", "r9": f"{U}/265166a1-1228-9.mp4"}
SRC = {k: os.environ.get(f"ASMR3_{k.upper()}", v) for k, v in SRC.items()}
SCR = os.environ.get("ASMR3_SCRATCH", "/tmp/claude-0/s/705508405350/scratchpad/asmr3"); os.makedirs(SCR, exist_ok=True)
SR = 48000
CLEAN = "volume=26dB,highpass=f=120,afftdn=nr=24:nf=-50:tn=1,agate=threshold=0.004:ratio=1.8:range=0.3:attack=10:release=300," \
        "acompressor=threshold=-30dB:ratio=3:attack=3:release=150:makeup=1,alimiter=limit=0.35,lowpass=f=13000"
OFF, _t = {}, 0.0
for k in SRC:
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC[k]], capture_output=True, text=True).stdout)
    OFF[k] = _t; _t += math.ceil(d) + 1
VOICE = f"{SCR}/asmr3_tout.wav"
if not os.path.exists(VOICE):
    import wave
    buf = np.zeros(int(_t * SR), np.float32)
    for k in SRC:
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", SRC[k], "-vn", "-ac", "1", "-ar", str(SR), "-af", CLEAN, "-f", "f32le", "-"],
                                         capture_output=True, check=True).stdout, np.float32)
        i = int(OFF[k] * SR); buf[i:i + len(x)] = x
    with wave.open(VOICE, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(buf, -1, 1) * 32767).astype(np.int16).tobytes())
VOICE_NORM = False
# v2 (28/12) : à sa demande, PAS de musique : rendu « full ASMR », oiseaux + brise (synthétisés, outils/oiseaux.py) et mouvements lents
MUSIC = f"{REPO}/montage/asmr_deballage_3/oiseaux.wav"; MUSIC_VOL = 0.30
SFX_VOL = 0.04
SPEED = 0.65              # ralenti : chaque plan montre (b - a) × 0,65 s du rush

# ---------------------------------------------------------------- déroulé en temps du RUSH : (rush, début, fin, centre_x, centre_y[, zoom][, carte])
HOOK_SEQ = [("r2", 18.80, 19.40, .50, .64), ("r4", 1.80, 2.40, .50, .64), ("r9", 20.00, 20.90, .50, .56, 1.38)]
SEQ = HOOK_SEQ + [
    ("r1", 1.40, 2.40, .55, .64), ("r1", 6.20, 7.20, .55, .64), ("r1", 18.40, 19.40, .50, .64),              # l'enveloppe SFG
    ("r1", 25.00, 26.00, .50, .64), ("r1", 29.00, 30.20, .55, .64),                                         # la boîte s'ouvre
    ("r2", 16.60, 18.40, .50, .64, (1, "Lakmécygne", "White Flare (JP) · 2025", "9.5", "MINT")),
    ("r2", 20.40, 21.60, .50, .64),                                                                      # Lakmécygne qui brille
    ("r2", 37.00, 38.80, .50, .64, (2, "Dragmara", "Nihil Zero (JP) · 2026", "9", "N-MINT")),
    ("r3", 9.00, 10.20, .50, .64),                                                                       # Dragmara qui brille
    ("r4", 0.80, 2.60, .50, .64, (3, "Magirêve", "Triplet Beat (JP) · 2023", "9.5", "MINT")),
    ("r4", 5.00, 6.20, .50, .64),                                                                        # Magirêve qui brille
    ("r6", 28.00, 29.40, .50, .64),                                                                      # le plastique (ASMR)
    ("r9", 19.40, 22.20, .50, .56, 1.38),                                                                # les 3 ensemble
]
TAIL = 0.8
ZOOM = {k: 1.32 for k in SRC}

SHOTS, VOICE_PIECES, FLASHES, BADGES, PLATES, STICKERS = [], [], [], [], [], []
CROPS, SRCK = {}, []
t = 0.0
for it in SEQ:
    k, a, b, cx, cy = it[:5]; i = len(SHOTS)
    z = it[5] if len(it) > 5 and not isinstance(it[5], tuple) else ZOOM[k]
    d = (b - a) / SPEED                                   # durée à l'écran
    SHOTS.append((SRC[k], a, a + d)); SRCK.append(k)
    CROPS[i] = (cx, cy, z)
    VOICE_PIECES.append((OFF[k] + a, OFF[k] + a + d, t))     # petits bruits du rush (vitesse normale, très bas)
    if isinstance(it[-1], tuple):
        n, nom, serie, note, mention = it[-1]
        BADGES.append((t + 0.4, t + d, note, mention, 860, 360))
        PLATES.append((t + 0.3, t + d, nom, serie))
        STICKERS.append((t + 0.25, t + d, f"carte {n}/3", 300, 330, -6))
    t += d
END = t - (22.20 - 19.40) / SPEED
T_HOOK = sum((b - a) / SPEED for _, a, b, *_ in HOOK_SEQ)
DUR = t + TAIL
NEON = [(0.05, T_HOOK, ["unboxing", "ASMR"], 360, 120)]
STICKERS = [(0.4, T_HOOK, "3 cartes gradées", 560, 1500, -4)] + STICKERS + [(END + 0.3, DUR, "ta préférée ?", 560, 330, -4)]
SUBSCRIBE = END + 1.0

# ---------------------------------------------------------------- lumière tamisée (comme ASMR n°1 et n°2) + léger vignettage
_x = np.arange(256) / 255.0
_y = np.clip(_x * 0.95, 0, 1) ** 1.06
_y = _y - 0.10 * np.clip(_y - 0.75, 0, 1)
_LUT = np.stack([(np.clip(_y * k, 0, 1) * 255).astype(np.uint8) for k in (1.03, 1.0, 0.95)], 1).reshape(256, 1, 3)
_VIG = {}
def _vig(h, w):
    if (h, w) not in _VIG:
        yy, xx = np.mgrid[0:h, 0:w]; r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / math.sqrt(2)
        _VIG[(h, w)] = (1 - 0.22 * np.clip((r - 0.45) / 0.55, 0, 1) ** 1.5)[..., None].astype(np.float32)
    return _VIG[(h, w)]
def HOOK(fr, si, ts):
    h, w = fr.shape[:2]
    return (cv2.LUT(np.ascontiguousarray(fr), _LUT).astype(np.float32) * _vig(h, w)).astype(np.uint8)
