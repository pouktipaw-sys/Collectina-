# Plan « Déballage ASMR » v2 : tout le déballage SFG du 21/12, dans l'ordre des rushs (1781, 1783, 1784, 1786, 1788).
# ASMR pur : AUCUNE voix, AUCUNE musique. Son = le vrai son des rushs (débruité, volume homogène) ; bruitages maison
# (bulle, flash, pop) gardés mais très bas (SFX_VOL). Coupes courtes (~1,2 s), plans « carte » un peu plus longs.
# DA maison (identité « bulle ») : cadre néon rose, transition bulle entre les cartes, flash rose à chaque révélation,
# pastille de note, bandeau nom de carte, sticker en biais, néon titre, « abonne-toi ». Pas de zoom, pas de mouvement ajouté.
# Lumière : étalonnage clair et doux (« bright / airy » des unboxings connus) appliqué à toutes les images (HOOK).
# 5 cartes : Givrali V 9, Aquali V 9 (Eevee Heroes 2021), Wailord 9 (Battle Partners 2025), Manaphy 9.5 (VSTAR Universe 2022),
# Karaclée 9 (White Flare 2025) — lu sur les étiquettes SFG.
# Rushs convertis dans ASMR_SRC (1786 n'existe qu'en 540x960 : l'envoyer en original pour la HD) :
#   ffmpeg -i IMG_x.MOV -vf "scale=1080:1920:flags=lanczos,fps=30" -c:v libx264 -preset veryfast -crf 14 -g 15 -an IMG_x.mp4
#   ffmpeg -i IMG_x.MOV -vn -ac 1 -ar 48000 -af "highpass=f=60,afftdn=nr=12:nf=-60:tn=1,loudnorm=I=-23:TP=-2" asmr_IMG_x.wav
import os, math, wave
import numpy as np, cv2

SRC = os.environ.get("ASMR_SRC", "/tmp/claude-0/s/705508405350/scratchpad/as/hd")
NS = (1781, 1783, 1784, 1786, 1788)
V = {n: f"{SRC}/IMG_{n}.mp4" for n in NS}

# ---------------------------------------------------------------- son des rushs, mis bout à bout dans un seul fichier
SR = 48000; OFF, _t = {}, 0.0
for n in NS:
    with wave.open(f"{SRC}/asmr_IMG_{n}.wav") as w: d = w.getnframes() / w.getframerate()
    OFF[n] = _t; _t += math.ceil(d) + 1
VOICE = f"{SRC}/asmr_tout_v2.wav"
if not os.path.exists(VOICE):
    parts, cur = [], 0
    for n in NS:
        with wave.open(f"{SRC}/asmr_IMG_{n}.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16)
        pad = int(round(OFF[n] * SR)) - cur; parts += [np.zeros(pad, np.int16), x]; cur += pad + len(x)
    with wave.open(VOICE, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate(parts).tobytes())
VOICE_NORM = False
MUSIC = None
SFX_VOL = 0.30

# ---------------------------------------------------------------- déroulé (ordre des rushs). ("cut", rush, a, b) / ("bulle", rush, a, lignes) /
# ("carte", rush, a, b, note, label, nom, série)  = plan de révélation (flash + pastille + bandeau). Le son suit toujours l'image.
TD = 1.5
SEQ = [
    ("cut", 1781, 0.50, 1.70), ("cut", 1781, 9.60, 10.60), ("cut", 1781, 10.80, 12.00),          # les colis SFG
    ("cut", 1783, 9.00, 10.20), ("cut", 1783, 21.60, 22.80), ("cut", 1783, 26.00, 27.20),         # carte n°1 : ouverture
    ("cut", 1783, 30.80, 32.00), ("cut", 1783, 34.80, 36.00), ("cut", 1783, 37.50, 38.70),
    ("cut", 1783, 46.50, 47.70), ("cut", 1783, 51.00, 52.20), ("cut", 1783, 56.00, 57.20),
    ("carte", 1783, 60.50, 62.70, "9", "N-MINT", "Givrali V", "Eevee Heroes (JP) · 2021"),
    ("cut", 1784, 2.00, 3.20),
    ("bulle", 1784, 10.00, ["CARTE", "N°2"]),                                                        # carte n°2
    ("cut", 1784, 16.60, 17.80), ("cut", 1784, 18.80, 20.00), ("cut", 1784, 22.80, 24.00),
    ("carte", 1784, 27.50, 29.70, "9", "N-MINT", "Aquali V", "Eevee Heroes (JP) · 2021"),
    ("cut", 1784, 41.50, 42.70), ("cut", 1784, 46.30, 47.50), ("cut", 1786, 15.00, 16.20),
    ("bulle", 1786, 36.00, ["CARTE", "N°3"]),                                                        # carte n°3
    ("cut", 1786, 44.20, 45.20), ("cut", 1786, 48.50, 49.50), ("cut", 1786, 58.00, 59.20), ("cut", 1786, 68.00, 69.20),
    ("carte", 1786, 98.00, 100.20, "9", "N-MINT", "Wailord", "Battle Partners (JP) · 2025"),
    ("bulle", 1786, 106.50, ["CARTE", "N°4"]),                                                       # carte n°4
    ("carte", 1786, 118.00, 120.20, "9.5", "MINT", "Manaphy", "VSTAR Universe (JP) · 2022"),
    ("bulle", 1786, 129.80, ["CARTE", "N°5"]),                                                       # carte n°5
    ("cut", 1786, 136.00, 137.20),
    ("carte", 1786, 146.50, 148.70, "9", "N-MINT", "Karaclée", "White Flare (JP) · 2025"),
    ("bulle", 1786, 177.50, ["LES 5", "CARTES"]),                                                   # rangement + collection
    ("cut", 1786, 200.00, 201.20), ("cut", 1786, 212.00, 213.20), ("cut", 1786, 222.00, 223.20),
    ("cut", 1788, 0.00, 4.50),
]

SHOTS, VOICE_PIECES, TRANSITIONS, FLASHES, BADGES, PLATES = [], [], [], [], [], []
t = 0.0
for it in SEQ:
    k, n, a = it[:3]
    b = a + TD if k == "bulle" else it[3]
    SHOTS.append((V[n], a, b)); VOICE_PIECES.append((OFF[n] + a, OFF[n] + b, t))
    if k == "bulle": TRANSITIONS.append((t, t + TD, it[3]))
    if k == "carte":
        _, _, _, _, note, lab, nom, serie = it
        FLASHES.append(t + 0.05)
        BADGES.append((t + 0.35, t + (b - a), note, lab, 880, 400))
        PLATES.append((t + 0.30, t + (b - a), nom, serie))
    t += b - a
DUR = t
END = t - 4.5                      # début du plan final (collection)

NEON = [(0.15, 3.30, ["unboxing", "ASMR"], 330, 130)]
STICKERS = [(0.60, 3.30, "chut…", 300, 620, -6),
            (END + 0.30, END + 2.40, "5 cartes gradées", 560, 360, -4)]
SUBSCRIBE = END + 1.20

# ---------------------------------------------------------------- lumière : clair et doux, noirs un peu relevés, léger rose chaud
def _lut():
    x = np.arange(256) / 255.0
    f = np.clip(x * 1.10, 0, 1)
    y = 0.5 * f + 0.5 * (1 - (1 - f) ** 1.8)
    y = 0.035 + 0.955 * y
    chans = (np.clip(y * 1.015, 0, 1), y * 0.995, np.clip(y * 1.01, 0, 1))
    return np.stack([(c * 255).astype(np.uint8) for c in chans], 1).reshape(256, 1, 3)
_LUT = _lut()
def HOOK(fr, si, ts):
    out = cv2.LUT(np.ascontiguousarray(fr), _LUT)
    l = cv2.cvtColor(out, cv2.COLOR_RGB2GRAY)[..., None].astype(np.float32)
    return np.clip(l + (out.astype(np.float32) - l) * 1.08, 0, 255).astype(np.uint8)
