# Plan « Devinette » : « Saurais-tu deviner quel est le Pokémon derrière ces cartes ? »
# 6 cartes gradées SFG : Psykokwak 9, Groudon 9.5, Goupix 9, Givrali VMAX 9.5, Grodoudou 9, Xerneas 9.5 ; bêtisier.
# Sa VRAIE voix (son des rushs, nettoyée), pas de voix IA. Pour chaque carte : un plan flou « mystère » avec un « ? »,
# puis la révélation nette (flash + carillon) sur sa voix, avec la pastille de note et le bandeau.
# Rushs du 21/12 : IMG_1774 à IMG_1780 (4K HEVC), convertis en 1080x1920 30 i/s + son nettoyé dans GM2_SRC
# (mêmes commandes que plans/golden_museum_2.py).
import os, wave
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
SRC = os.environ.get("GM2_SRC", "/tmp/claude-0/s/705508405350/scratchpad/gm/hd")
V = {n: f"{SRC}/IMG_{n}.mp4" for n in (1774, 1775, 1776, 1777, 1778, 1779, 1780)}

# ---------------------------------------------------------------- voix : les sons nettoyés mis bout à bout dans un seul fichier
SR = 48000
OFF, _t = {}, 0.0
for n in V:
    with wave.open(f"{SRC}/IMG_{n}.wav") as w: d = w.getnframes() / w.getframerate()
    OFF[n] = _t; _t += np.ceil(d) + 1
VOICE = f"{SRC}/voix_devinette.wav"
if not os.path.exists(VOICE):
    parts = []
    for n in V:
        with wave.open(f"{SRC}/IMG_{n}.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16)
        parts += [np.zeros(int(round(OFF[n] * SR)) - sum(len(p) for p in parts), np.int16), x]
    with wave.open(VOICE, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate(parts).tobytes())

def _w(s):   # « mot@t » séparés par des espaces, groupes séparés par « / », « _ » = espace
    return [[(w.rsplit("@", 1)[0].replace("_", " "), float(w.rsplit("@", 1)[1])) for w in g.split()] for g in s.split("/")] if s else []

# ---------------------------------------------------------------- déroulé
# ("sync", rush, début, fin, sous-titres) : image + voix du même rush
# ("img", rush, début, fin[, mode])        : image seule ; mode "mystere" = carte floutée en rose avec un « ? »
# ("voice", rush, début, fin, sous-titres) : voix posée sur les plans « img » qui suivent
# ("bulle", rush, début, [lignes])         : transition maison
# ("mark", nom)                            : repère pour l'habillage
SEQ = [
    ("voice", 1774, 6.60, 9.50, "Saurais-tu@6.68 deviner@7.38 / quel@7.74 est@7.92 le@7.98 Pokémon@8.14 / derrière@8.38 ces@8.58 cartes_?@8.74"),
    ("img", 1774, 0.20, 1.60),
    ("mark", "q1"), ("img", 1774, 1.60, 3.20, "mystere"),
    ("mark", "psy"), ("sync", 1774, 11.45, 13.00, "Psykokwak_!@12.14"),
    ("img", 1775, 1.00, 2.10),
    ("mark", "q2"), ("img", 1775, 10.30, 11.40, "mystere"),
    ("mark", "groudon"), ("sync", 1775, 13.60, 15.10, "Groudon_!@13.86"),
    ("img", 1775, 15.40, 16.30),
    ("mark", "q3"), ("img", 1776, 0.30, 1.30, "mystere"),
    ("mark", "goupix"), ("sync", 1776, 3.70, 6.10, "Le@3.98 petit@5.14 Goupix_!@5.36"),
    ("mark", "q4"), ("img", 1777, 0.20, 1.20, "mystere"),
    ("mark", "givrali"), ("sync", 1777, 3.90, 6.10, "Givrali…@4.40"),
    ("sync", 1777, 8.55, 10.60, "Et@8.70 oui,@8.82 bravo,@9.12 / c'est@9.56 Givrali_!@9.80"),
    ("mark", "q5"), ("img", 1779, 0.00, 1.00, "mystere"),
    ("mark", "grodoudou"), ("sync", 1779, 1.80, 3.10, "C'est@1.90 Grodoudou_!@2.40"),
    ("img", 1779, 7.35, 8.20),
    ("mark", "q6"), ("img", 1778, 0.00, 1.00, "mystere"),
    ("mark", "xerneas"), ("sync", 1780, 1.95, 3.50, "Et@2.16 oui,@2.26 / c'était@2.78 Xerneas_!@2.86"),
    ("img", 1780, 4.40, 5.60),
    ("mark", "fin_cartes"), ("img", 1778, 1.00, 1.95),
    ("bulle", 1780, 0.00, ["BÊTISIER"]),
    ("mark", "betisier"),
    ("sync", 1774, 3.85, 6.40, "Saurais-tu…@3.98 / saurais-tu@4.78 deviner@5.22 / c'est@5.50 quel…@5.66"),
    ("sync", 1779, 3.90, 4.85, "C'est@4.06 Grodoudou…@4.26"),
    ("sync", 1779, 6.45, 7.45, "C'est@6.60 bien@6.72 Grodoudou_!@6.84"),
]
TD = 1.5
SHOTS, MODES, VOICE_PIECES, WORDS, GROUPS, TRANSITIONS, M = [], [], [], [], [], [], {}
t = 0.0; mode = "plain"
def _add_words(n, groups, a, b, o):
    for g in groups:
        WORDS.extend((w, OFF[n] + min(max(ts, a), b)) for w, ts in g); GROUPS.append([w for w, _ in g])
for it in SEQ:
    k = it[0]
    if k == "mark":
        M[it[1]] = t
        if it[1] == "betisier": mode = "shake"
        continue
    if k == "sync":
        _, n, a, b, gs = it
        SHOTS.append((V[n], a, b)); MODES.append(mode)
        VOICE_PIECES.append((OFF[n] + a, OFF[n] + b, t)); _add_words(n, _w(gs), a, b, t); t += b - a
    elif k == "voice":
        _, n, a, b, gs = it
        VOICE_PIECES.append((OFF[n] + a, OFF[n] + b, t + 0.35)); _add_words(n, _w(gs), a, b, t + 0.35)
    elif k == "img":
        n, a, b = it[1:4]; SHOTS.append((V[n], a, b)); MODES.append(it[4] if len(it) > 4 else mode); t += b - a
    elif k == "bulle":
        _, n, a, lines = it
        SHOTS.append((V[n], a, a + TD)); MODES.append(mode); TRANSITIONS.append((t, t + TD, lines)); t += TD
DUR = t
KEY = {"Pokémon", "deviner", "Psykokwak !", "Groudon !", "Goupix !", "Givrali…", "Givrali !", "bravo,", "Grodoudou !", "Xerneas !",
       "Saurais-tu…", "quel…", "Grodoudou…"}

def at(n, ts):
    for a, b, o in VOICE_PIECES:
        if a - 0.01 <= OFF[n] + ts <= b + 0.01: return o + OFF[n] + ts - a
    raise ValueError((n, ts))

# ---------------------------------------------------------------- habillage
LOGO = (0.0, 1.6)
NEON = [(0.4, 1.6, ["devine le Pokémon !"], 1010, 62)]
CARDS = [  # (repère mystère, repère révélation, mot révélé (rush, t), fin, note, label, nom, sous-titre)
    ("q1", "psy", (1774, 12.14), "q2", "9", "N-MINT", "Psykokwak AR", "MEGA Dream ex (JP) · 2025"),
    ("q2", "groudon", (1775, 13.86), "q3", "9.5", "MINT", "Groudon AR", "Storm Emeralda (JP) · 2026"),
    ("q3", "goupix", (1776, 5.36), "q4", "9", "N-MINT", "Goupix AR", "Mega Brave (JP) · 2025"),
    ("q4", "givrali", (1777, 4.40), "q5", "9.5", "MINT", "Givrali VMAX", "Eevee Heroes (JP) · 2021"),
    ("q5", "grodoudou", (1779, 2.40), "q6", "9", "N-MINT", "Grodoudou AR", "Inferno X (JP) · 2025"),
    ("q6", "xerneas", (1780, 2.86), "fin_cartes", "9.5", "MINT", "Xerneas AR", "Ninja Spinner (JP) · 2026"),
]
STICKERS, BADGES, PLATES, FLASHES = [], [], [], []
for k, (q, r, (n, ts), end, note, lab, name, sub) in enumerate(CARDS):
    tr = at(n, ts); te = M[end] if end != "fin_cartes" else TRANSITIONS[0][0]
    STICKERS.append((M[q] + 0.05, M[r], f"carte {k + 1} / 6 : devine !", 540, 900, [-4, 4][k % 2]))
    BADGES.append((tr, te, note, lab, 860, 1230)); PLATES.append((tr, te, name, sub)); FLASHES.append(tr)
STICKERS += [(M["fin_cartes"] - 1.0, TRANSITIONS[0][0], "t'en as deviné combien ?", 540, 420, -4),
             (M["betisier"], DUR, "bêtisier", 300, 260, -6)]
SUBSCRIBE = M["fin_cartes"] - 0.6
CAP_CUTS = [M[q] for q in ("q2", "q3", "q4", "q5", "q6")]
MUSIC = f"{REPO}/montage/musique_douce.mp3"

# ---------------------------------------------------------------- traitement d'image (pas de zoom, pas de mouvement)
_TINT = np.array([255, 170, 225], np.float32)
def _blur(fr, sigma):
    h, w = fr.shape[:2]; s = cv2.resize(fr, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(s, (0, 0), sigma / 4), (w, h), interpolation=cv2.INTER_LINEAR)
def HOOK(fr, si, ts):
    m = MODES[si]
    if m == "mystere":
        f = _blur(fr, 40).astype(np.float32); a = 0.35
        return np.clip(f * (1 - a) + _TINT * a, 0, 255).astype(np.uint8)
    if m == "shake":
        g = cv2.cvtColor(cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)
        return cv2.addWeighted(fr, 0.75, g, 0.25, 0)
    return fr
