# Plan « Déballage ASMR » v6 : court, rythmé, addictif, DA rose maison.
# - Coupes courtes (~0,6 s), révélations un peu plus longues (~1,4 s) ; ordre des rushs respecté ; ~20 s pour tourner en boucle.
# - Jamais la carte retournée (dos Pokémon dans la boîte) : seulement colis, boîtes, mains et cartes face visible.
# - Recadrage fixe serré et centré sur la carte (HOOK), sans aucun mouvement ; pas le pull ni les genoux.
# - Son ASMR : vrai son des rushs adouci (compression douce, pics limités, -27 LUFS) ; sons maison presque inaudibles ;
#   pas de voix, pas de musique. Fichiers asmr_soft_IMG_x.wav : asmr_IMG_x.wav passé dans
#   acompressor=threshold=-30dB:ratio=3:attack=3:release=150:makeup=1,alimiter=limit=0.4,lowpass=f=14000,loudnorm=I=-27:TP=-6:LRA=7
# - DA rose : cadre néon, néon titre, flash rose à chaque carte, pastille de note, bandeau nom, stickers en biais, « abonne-toi ».
import os, math, wave
import numpy as np, cv2

SRC = os.environ.get("ASMR_SRC", "/tmp/claude-0/s/705508405350/scratchpad/as/hd")
NS = (1781, 1783, 1784, 1786, 1788)
V = {n: f"{SRC}/IMG_{n}.mp4" for n in NS}
# Qualité : on recadre directement dans les originaux 4K (ASMR_ORIG = dossier des IMG_x.MOV, ou chemins ci-dessous),
# et les plans d'IMG_1786 (reçu seulement en 540x960) sont agrandis par IA (ameliorer_ia.py, Real-ESRGAN) dans ASMR_UP.
_UPL = "/mnt/user-data/uploads"
ORIG = {1781: f"{_UPL}/ed21a58a-9397-4189-a448-380e85a1f51e/IMG_1781.MOV", 1783: f"{_UPL}/06f8378e-040f-42e8-970a-983b60e401b0/IMG_1783.MOV",
        1784: f"{_UPL}/8903e16d-1d18-49f3-a7de-15023811c905/IMG_1784.MOV", 1788: f"{_UPL}/87fac9e5-86cd-45c7-967f-3021dbafbaa3/IMG_1788.MOV"}
# IMG_1786 en 1080x1920 : renvoyé le 22/12 en 9 morceaux (1222_23-1 à 9), recollés dans l'ordre -> mêmes minutages que l'ancien 540x960
ORIG[1786] = os.environ.get("ASMR_1786", "/tmp/claude-0/s/705508405350/scratchpad/nr/IMG_1786_hd.mp4")
if os.environ.get("ASMR_ORIG"): ORIG = {n: f"{os.environ['ASMR_ORIG']}/IMG_{n}.MOV" for n in ORIG}
UP = os.environ.get("ASMR_UP", f"{SRC}/up")
ZOOM = 1.35

# ---------------------------------------------------------------- son des rushs, mis bout à bout dans un seul fichier
SR = 48000; OFF, _t = {}, 0.0
for n in NS:
    with wave.open(f"{SRC}/asmr_soft_IMG_{n}.wav") as w: d = w.getnframes() / w.getframerate()
    OFF[n] = _t; _t += math.ceil(d) + 1
VOICE = f"{SRC}/asmr_tout_doux.wav"
if not os.path.exists(VOICE):
    parts, cur = [], 0
    for n in NS:
        with wave.open(f"{SRC}/asmr_soft_IMG_{n}.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16)
        pad = int(round(OFF[n] * SR)) - cur; parts += [np.zeros(pad, np.int16), x]; cur += pad + len(x)
    with wave.open(VOICE, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate(parts).tobytes())
VOICE_NORM = False
MUSIC = None
SFX_VOL = 0.10          # sons maison à peine perceptibles : c'est le vrai son qui compte (ASMR)

# ---------------------------------------------------------------- déroulé : (rush, début, fin, centre_x, centre_y[, carte])
# carte = (n°, nom, série, note, mention)
# hook visuel (avant le déballage) : les 5 cartes défilent très vite, puis la collection
HOOK_SEQ = [
    (1783, 61.00, 61.30, .60, .42), (1784, 28.20, 28.50, .55, .42), (1786, 98.80, 99.10, .40, .42),
    (1786, 118.80, 119.10, .50, .40), (1786, 147.20, 147.50, .50, .42), (1788, 1.00, 1.50, .42, .42),
]
SEQ = HOOK_SEQ + [
    (1781, 0.50, 1.10, .40, .42),          # colis SFG
    (1783, 9.20, 9.80, .55, .42), (1783, 21.80, 22.40, .55, .42),
    (1783, 26.20, 26.80, .60, .42), (1783, 31.00, 31.60, .50, .42), (1783, 35.00, 35.60, .55, .42),       # carte 1
    (1783, 60.60, 62.00, .60, .42, (1, "Givrali V", "Eevee Heroes (JP) · 2021", "9", "N-MINT")),
    (1784, 2.00, 2.80, .50, .40),
    (1784, 22.60, 23.20, .55, .40),                                                                       # carte 2
    (1784, 27.60, 29.00, .55, .42, (2, "Aquali V", "Eevee Heroes (JP) · 2021", "9", "N-MINT")),
    (1786, 36.20, 36.80, .45, .42), (1786, 38.20, 38.80, .45, .42), (1786, 46.00, 46.60, .55, .42),       # carte 3
    (1786, 98.20, 99.60, .40, .42, (3, "Wailord", "Battle Partners (JP) · 2025", "9", "N-MINT")),
    (1786, 110.60, 111.20, .45, .42),                                                                     # carte 4
    (1786, 118.20, 119.60, .50, .40, (4, "Manaphy", "VSTAR Universe (JP) · 2022", "9.5", "MINT")),
    (1786, 136.00, 136.60, .45, .42),                                                                     # carte 5
    (1786, 146.60, 148.00, .50, .42, (5, "Karaclée", "White Flare (JP) · 2025", "9", "N-MINT")),
    (1788, 0.00, 2.80, .42, .42),                                                                         # la collection
]
TAIL = 0.6

SHOTS, VOICE_PIECES, CENTERS, FLASHES, BADGES, PLATES, STICKERS = [], [], [], [], [], [], []
CROPS, READY = {}, set()     # READY : plans déjà recadrés à la source (4K ou IA) -> HOOK ne recadre plus
t = 0.0
for it in SEQ:
    n, a, b, cx, cy = it[:5]; i = len(SHOTS); up = f"{UP}/IMG_{n}_{a:.2f}.mp4"
    if n in ORIG and os.path.exists(ORIG[n]):
        SHOTS.append((ORIG[n], a, b)); CROPS[i] = (cx, cy, ZOOM); READY.add(i)
    elif os.path.exists(up):
        SHOTS.append((up, 0.0, b - a)); READY.add(i)
    else:
        SHOTS.append((V[n], a, b))
    VOICE_PIECES.append((OFF[n] + a, OFF[n] + b, t)); CENTERS.append((cx, cy))
    if len(it) > 5:
        k, nom, serie, note, mention = it[5]; d = b - a
        FLASHES.append(t + 0.04)
        BADGES.append((t + 0.25, t + d, note, mention, 860, 360))
        PLATES.append((t + 0.20, t + d, nom, serie))
        STICKERS.append((t + 0.15, t + d, f"carte {k}/5", 300, 330, -6))
    t += b - a
END = t - 2.8
T_HOOK = sum(b - a for _, a, b, *_ in HOOK_SEQ)
FLASHES = [0.03] + FLASHES
DUR = t + TAIL

NEON = [(0.05, T_HOOK, ["unboxing", "ASMR"], 360, 120)]
STICKERS = [(0.25, T_HOOK, "5 cartes gradées", 560, 1500, -4)] + STICKERS + [(END + 0.15, DUR, "ta préférée ?", 560, 330, -4)]
SUBSCRIBE = END + 0.60

# ---------------------------------------------------------------- recadrage fixe centré sur la carte + lumière à peine relevée
ZOOM = 1.35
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
def HOOK(fr, si, ts):
    h, w = fr.shape[:2]
    if si in READY: return (cv2.LUT(np.ascontiguousarray(fr), _LUT).astype(np.float32) * _vig(h, w)).astype(np.uint8)
    cw, ch = int(w / ZOOM), int(h / ZOOM); cx, cy = CENTERS[si]
    x0 = int(min(max(w * cx - cw / 2, 0), w - cw)); y0 = int(min(max(h * cy - ch / 2, 0), h - ch))
    out = cv2.resize(np.ascontiguousarray(fr[y0:y0 + ch, x0:x0 + cw]), (w, h), interpolation=cv2.INTER_LANCZOS4)
    return (cv2.LUT(out, _LUT).astype(np.float32) * _vig(h, w)).astype(np.uint8)
