# Plan « Déballage ASMR n°2 — VIDÉO 2, version longue » (24/12) : Oratoria 9.5, Évoli 9.5, Brindibou 9.5, Marisson 9 ; même style que le déballage ASMR validé (v8).
# Rushs : « 1224 (2)(1)-1.mp4 » (185 s) et « -2.mp4 » (218 s), filmés À L'ENVERS (retournés ici à 180°) ; IMG_1833.MOV (4K, gros plans de fin).
# Son : vrai son des rushs. Le bruit de fond était un ronflement grave (< 150 Hz, PC ou ventilo) : coupé (passe-haut 180 Hz + débruitage FFT + porte douce),
# puis adouci comme l'ASMR n°1 (réglages v2 ci-dessous). Pas de voix, pas de musique. Jamais la carte de dos.
import os, math, subprocess
import numpy as np, cv2

UPL = "/mnt/user-data/uploads"
SRC = {"p1": os.environ.get("ASMR2_P1", f"{UPL}/f060d883-8472-4869-b48f-db8d37d782f8/1224 (2)(1)-1.mp4"),
       "p2": os.environ.get("ASMR2_P2", f"{UPL}/f4aab2da-238e-441e-bcca-3c244bb678ce/1224 (2)(1)-2.mp4"),
       "c": os.environ.get("ASMR2_C", f"{UPL}/d4e1609c-4c90-4e8b-80b6-105dc80d6b29/IMG_1833.MOV")}
FLIP = {"p1", "p2"}                   # filmés à l'envers
SCR = os.environ.get("ASMR2_SCRATCH", "/tmp/claude-0/s/705508405350/scratchpad/asmr2")
SR = 48000
# v2 : passe-haut 300 Hz (le ronflement allait jusqu'à ~400 Hz), porte DOUCE (les petits froissements restent), volume remonté (-22 LUFS)
CLEAN = "highpass=f=300:poles=2,highpass=f=300:poles=2,afftdn=nr=28:nf=-62:tn=1,agate=threshold=0.0015:ratio=1.6:range=0.25:attack=10:release=300," \
        "acompressor=threshold=-30dB:ratio=3:attack=3:release=150:makeup=1,alimiter=limit=0.4,lowpass=f=14000,loudnorm=I=-22:TP=-4:LRA=9"
OFF, _t, _parts = {}, 0.0, []
for k in ("p1", "p2", "c"):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC[k], "-vn", "-ac", "1", "-ar", str(SR), "-af", CLEAN, "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout if not os.path.exists(f"{SCR}/asmr2_tout_v2.wav") else b""
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC[k]], capture_output=True, text=True).stdout)
    OFF[k] = _t; _t += math.ceil(d) + 1; _parts.append(raw)
VOICE = f"{SCR}/asmr2_tout_v2.wav"
if not os.path.exists(VOICE):
    import wave
    buf = np.zeros(int(_t * SR), np.float32)
    for k, raw in zip(("p1", "p2", "c"), _parts):
        x = np.frombuffer(raw, np.float32); i = int(OFF[k] * SR); buf[i:i + len(x)] = x
    with wave.open(VOICE, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(buf, -1, 1) * 32767).astype(np.int16).tobytes())
VOICE_NORM = True          # v2 : volume global remonté (le ronflement étant coupé, le calme reste silencieux)
MUSIC = None
SFX_VOL = 0.10

# ---------------------------------------------------------------- déroulé : (rush, début, fin, centre_x, centre_y[, carte]) ; centres dans l'image REMISE à l'endroit
HOOK_SEQ = [("p1", 78.00, 78.30, .50, .62), ("p1", 134.20, 134.50, .45, .62), ("p2", 19.40, 19.70, .45, .58),
            ("p2", 56.00, 56.30, .55, .60), ("c", 24.00, 24.60, .50, .62)]
# VIDÉO 2 (version longue, à sa demande) : mêmes rushs et cartes, plans longs (2 à 6 s) pour un ASMR plus lent ; jamais la carte de dos.
SEQ = HOOK_SEQ + [
    ("p1", 0.50, 3.50, .45, .60), ("p1", 15.50, 19.00, .40, .60), ("p1", 28.00, 31.00, .55, .62), ("p1", 44.00, 47.00, .55, .62),     # colis, boîte
    ("p1", 71.00, 74.00, .50, .62),                                                                       # la carte sort de la boîte
    ("p1", 76.00, 79.00, .50, .62, (1, "Oratoria", "Nuit Noire (FR) · 2026", "9.5", "NEUF+")),
    ("p1", 80.00, 83.00, .50, .62), ("p1", 104.00, 107.00, .50, .60),
    ("p1", 128.00, 131.00, .45, .62),
    ("p1", 133.00, 136.00, .45, .62, (2, "Évoli", "S&V Promo · 2025", "9.5", "MINT")),
    ("p1", 139.00, 142.00, .45, .62), ("p1", 147.00, 150.00, .45, .62),
    ("p2", 16.00, 18.00, .45, .58),
    ("p2", 18.80, 21.80, .45, .58, (3, "Brindibou", "Nihil Zero (JP) · 2026", "9.5", "MINT")),
    ("p2", 23.50, 26.50, .45, .58),
    ("p2", 52.40, 54.00, .50, .62),
    ("p2", 54.50, 57.50, .55, .60, (4, "Marisson", "Ninja Spinner (JP) · 2026", "9", "N-MINT")),
    ("p2", 61.00, 64.00, .55, .60),
    ("p2", 108.00, 113.00, .45, .62),                                                                     # les 4 ensemble
    ("c", 19.50, 26.00, .52, .60),                                                                        # gros plan 4K : Oratoria (fin plus sombre)
]
TAIL = 0.6
ZOOM = {"p1": 1.18, "p2": 1.18, "c": 1.45}

SHOTS, VOICE_PIECES, FLASHES, BADGES, PLATES, STICKERS = [], [], [], [], [], []
CROPS, SRCK = {}, []
t = 0.0
for it in SEQ:
    k, a, b, cx, cy = it[:5]; i = len(SHOTS)
    SHOTS.append((SRC[k], a, b)); SRCK.append(k)
    CROPS[i] = ((1 - cx, 1 - cy) if k in FLIP else (cx, cy)) + (ZOOM[k],)
    VOICE_PIECES.append((OFF[k] + a, OFF[k] + b, t))
    if len(it) > 5:
        n, nom, serie, note, mention = it[5]; d = b - a
        FLASHES.append(t + 0.04)
        BADGES.append((t + 0.25, t + d, note, mention, 860, 360))
        PLATES.append((t + 0.20, t + d, nom, serie))
        STICKERS.append((t + 0.15, t + d, f"carte {n}/4", 300, 330, -6))
    t += b - a
END = t - 11.5
T_HOOK = sum(b - a for _, a, b, *_ in HOOK_SEQ)
FLASHES = [0.03] + FLASHES
DUR = t + TAIL
NEON = [(0.05, T_HOOK, ["unboxing", "ASMR"], 360, 120)]
STICKERS = [(0.25, T_HOOK, "4 cartes gradées", 560, 1500, -4)] + STICKERS + [(END + 0.15, DUR, "ta préférée ?", 560, 330, -4)]
SUBSCRIBE = END + 0.60

# ---------------------------------------------------------------- recadrage fixe centré sur la carte + lumière à peine relevée
# lumière tamisée : un peu plus sombre, chaude et douce (hautes lumières adoucies) + léger vignettage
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
# v3 : à sa demande, la fin (gros plan 4K, beaucoup plus clair) passe plus SOMBRE : ambiance tamisée
_d = np.clip(_x * 0.72, 0, 1) ** 1.30
_LUT_DARK = np.stack([(np.clip(_d * k, 0, 1) * 255).astype(np.uint8) for k in (1.03, 1.0, 0.95)], 1).reshape(256, 1, 3)
DARK = {"c"}
def HOOK(fr, si, ts):
    h, w = fr.shape[:2]
    if SRCK[si] in FLIP: fr = fr[::-1, ::-1]
    lut = _LUT_DARK if SRCK[si] in DARK else _LUT
    return (cv2.LUT(np.ascontiguousarray(fr), lut).astype(np.float32) * _vig(h, w)).astype(np.uint8)
