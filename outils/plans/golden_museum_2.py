# Plan « Golden Museum » semaine 2 : vote entre Mélofée 9, Forgerette 9.5 et Métalosse 9.5 ; élue de la semaine 1
# (Nymphali VMAX) ; devinette de la semaine prochaine (Psykokwak, Groudon, Givrali VMAX) ; bêtisier.
# Mélange des deux DA : ancienne (logo, néon, stickers, carte « bulletin », bêtisier) + nouvelle (bulle, coupes dans les blancs,
# plans synchronisés sur sa voix, cut toutes les 1,5-3 s).
# Sa VRAIE voix (son des rushs), nettoyée des ratés. Rushs du 21/12 : IMG_1769 à IMG_1777 (4K HEVC), convertis en 1080x1920
# 30 i/s H.264 + son nettoyé (.wav) dans GM2_SRC (voir la commande en bas de ce fichier).
import os, subprocess, wave
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
SRC = os.environ.get("GM2_SRC", "/tmp/claude-0/s/705508405350/scratchpad/gm/hd")
V = {n: f"{SRC}/IMG_{n}.mp4" for n in (1769, 1770, 1771, 1773, 1774, 1775, 1777)}

# ---------------------------------------------------------------- voix : tous les sons nettoyés mis bout à bout dans un seul fichier
SR = 48000
OFF, _t = {}, 0.0
for n in V:
    with wave.open(f"{SRC}/IMG_{n}.wav") as w: d = w.getnframes() / w.getframerate()
    OFF[n] = _t; _t += np.ceil(d) + 1
VOICE = f"{SRC}/voix_toutes.wav"
if not os.path.exists(VOICE):
    parts = []
    for n in V:
        with wave.open(f"{SRC}/IMG_{n}.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16)
        pad = np.zeros(int(round((OFF[n] - sum(len(p) for p in parts) / SR) * SR)), np.int16)
        parts += [pad, x]
    with wave.open(VOICE, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate(parts).tobytes())

# énergie de chaque son (pour enlever les blancs à l'intérieur d'une phrase)
_F = 0.02; _DB = {}
def _db(n):
    if n not in _DB:
        with wave.open(f"{SRC}/IMG_{n}.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        k = int(SR * _F); x = x[:len(x) // k * k].reshape(-1, k)
        _DB[n] = 20 * np.log10(np.sqrt((x ** 2).mean(1)) + 1e-9)
    return _DB[n]
def _split(n, a, b, thr=-29.0, minrun=0.24, keep=0.06):
    db = _db(n); i0, i1 = int(a / _F), int(b / _F); q = db[i0:i1] < thr; out = []; s = a; k = 0
    while k < len(q):
        if q[k]:
            e = k
            while e < len(q) and q[e]: e += 1
            ta, tb = a + k * _F, a + e * _F
            if tb - ta >= minrun and k > 0 and e < len(q): out.append((s, ta + keep)); s = tb - keep
            k = e
        else: k += 1
    out.append((s, b))
    return [(x, y) for x, y in out if y - x > 0.05]

def _w(s):   # « mot@t » séparés par des espaces, groupes de sous-titres séparés par « / », « _ » = espace
    return [[(w.rsplit("@", 1)[0].replace("_", " "), float(w.rsplit("@", 1)[1])) for w in g.split()] for g in s.split("/")] if s else []

# ---------------------------------------------------------------- déroulé (ordre des rushs)
# ("sync", rush, début, fin, sous-titres, couper_les_blancs) : image + voix du même rush, synchronisées
# ("img", rush, début, fin)                                 : image seule (la musique continue)
# ("voice", rush, début, fin, sous-titres)                  : voix posée sur le(s) plan(s) « img » qui suivent
# ("bulle", rush, début, [ligne1, ligne2])                  : transition maison, posée sur la suite du rush
# ("mark", nom)                                             : repère de temps pour l'habillage
SEQ = [
    ("mark", "intro"),
    ("sync", 1771, 1.62, 2.80, "Coucou@1.70 tout@1.96 le@2.06 monde,@2.08 / c'est@2.16 Collectina_!@2.36", False),
    ("img", 1771, 2.80, 3.40),
    ("mark", "aujourdhui"),
    ("sync", 1769, 13.95, 21.25, "Aujourd'hui@14.0 on@14.66 se@14.70 retrouve@14.88 / pour@15.02 une@15.22 nouvelle@15.36 carte@15.54"
                                 " / à@15.76 mettre@15.86 au@16.0 musée.@16.2 / Alors@16.66 comme@16.74 d'habitude,@16.86"
                                 " / ça@17.28 va@17.48 être@17.56 vous@17.74 / qui@17.90 allez@18.02 choisir@18.14"
                                 " / laquelle@18.48 vous@18.66 préférez,@18.84 / et@19.20 elle@19.42 va@19.50 finir@19.62"
                                 " / dans@19.94 mon@20.14 / Golden@20.44 Museum.@20.74", True),
    ("mark", "concept"),
    ("sync", 1771, 31.45, 32.95, "Pour@31.48 rappel,@31.84 / le@32.12 concept@32.18 / est@32.38 simple.@32.56", False),
    ("sync", 1771, 37.42, 45.40, "Parmi@37.50 les@37.86 trois@38.0 / cartes@38.16 de@38.28 la@38.38 semaine,@38.50"
                                 " / vous@38.96 n'allez@39.0 en@39.22 / choisir@39.32 qu'une@39.66 seule.@39.94"
                                 " / Et@40.30 à@40.80 la@41.0 fin,@41.18 / pour@41.42 qu'on@41.64 se@41.72 retrouve@41.90"
                                 " / avec@42.0 l'ultime@42.44 musée@43.14 / des@43.66 meilleures@43.98 cartes@44.22"
                                 " / que@44.56 vous@44.66 avez@44.78 choisies.@44.94", True),
    ("bulle", 1771, 45.40, ["QUI SERA", "L'ÉLUE ?"]),
    ("mark", "melo"),
    ("sync", 1769, 29.30, 32.70, "Alors,@29.40 vous@29.86 préférez@30.06 laquelle_?@30.30 / la@30.90 Mélofée@31.26", False),
    ("mark", "forge"),
    ("sync", 1769, 35.60, 38.70, "la@37.40 Forgerette@37.60", False),
    ("mark", "meta"),
    ("sync", 1769, 42.30, 45.20, "la@43.36 Métalosse@43.60", False),
    ("bulle", 1769, 45.20, ["À VOUS", "DE VOTER !"]),
    ("mark", "vote"),
    ("img", 1769, 47.20, 51.20),
    ("bulle", 1769, 51.20, ["ET L'ÉLUE", "ÉTAIT…"]),
    ("mark", "nymphali"),
    ("sync", 1769, 59.25, 61.00, "La@59.40 dernière@59.80 carte@60.10 / a@60.30 été@60.46 choisie_!@60.62", False),
    ("img", 1773, 1.60, 3.80),
    ("img", 1773, 9.40, 11.00),
    ("mark", "prochaine"),
    ("sync", 1770, 10.90, 12.70, "Alors,@11.50 qu'est-ce@11.74 qu'il_y_aura@11.86 / à@11.96 la@12.12 prochaine_?@12.14", False),
    ("bulle", 1770, 12.70, ["SEMAINE", "PROCHAINE"]),
    ("mark", "devine"),
    ("voice", 1774, 6.60, 9.50, "Saurais-tu@6.68 deviner@7.38 / quel@7.74 est@7.92 le@7.98 Pokémon@8.14 / derrière@8.38 ces@8.58 cartes_?@8.74"),
    ("img", 1774, 0.40, 1.60),
    ("img", 1774, 5.50, 7.00),
    ("mark", "psy"),
    ("sync", 1774, 11.45, 13.00, "Psykokwak_!@12.14", False),
    ("img", 1775, 1.00, 2.20),
    ("mark", "groudon"),
    ("img", 1775, 10.30, 12.40),
    ("sync", 1775, 13.70, 15.10, "Groudon_!@13.86", False),
    ("mark", "givrali"),
    ("sync", 1777, 3.60, 6.10, "Givrali…@4.40", False),
    ("sync", 1777, 8.55, 10.60, "Et@8.70 oui,@8.82 bravo,@9.12 / c'est@9.56 Givrali_!@9.80", False),
    ("img", 1777, 6.30, 7.60),
    ("bulle", 1777, 0.00, ["BÊTISIER"]),
    ("mark", "betisier"),
    ("sync", 1771, 0.45, 2.30, "Coucou@0.50 tout@0.80 le@0.88 monde…@0.95 / coucou@1.66 tout@1.98 le@2.04 monde…@2.06", False),
    ("sync", 1769, 25.30, 27.80, "Alors@25.40 qui@25.66 choisit…@25.80 / alors@26.60 qui@26.90 / choisissez-vous_?@27.26", False),
    ("sync", 1774, 3.85, 6.40, "Saurais-tu…@3.98 / saurais-tu@4.78 deviner@5.22 / c'est@5.50 quel…@5.66", False),
    ("mark", "fin"),
]
TD = 1.5        # durée d'une transition bulle

SHOTS, MODES, VOICE_PIECES, WORDS, GROUPS, TRANSITIONS, M = [], [], [], [], [], [], {}
t = 0.0; pending = []
def _add_words(n, groups, pieces):
    for g in groups:
        ws = []
        for w, ts in g:
            p = [(a, b, o) for a, b, o in pieces if a - 0.01 <= ts <= b + 0.01]
            if not p:   # mot tombé dans un blanc retiré : on le colle au morceau suivant
                nxt = [a for a, b, o in pieces if a > ts]; ts = min(nxt) if nxt else pieces[-1][1] - 0.05
            ws.append((w, OFF[n] + ts))
        WORDS.extend(ws); GROUPS.append([w for w, _ in ws])
mode = "plain"
for it in SEQ:
    k = it[0]
    if k == "mark":
        M[it[1]] = t
        if it[1] == "vote": mode = "blur"
        elif it[1] == "nymphali": mode = "plain"
        elif it[1] == "betisier": mode = "shake"
        continue
    if k == "sync":
        _, n, a, b, gs, cut = it
        pieces = _split(n, a, b) if cut else [(a, b)]
        mine = []
        for x, y in pieces:
            SHOTS.append((V[n], x, y)); MODES.append(mode)
            VOICE_PIECES.append((OFF[n] + x, OFF[n] + y, t)); mine.append((x, y, t)); t += y - x
        _add_words(n, _w(gs), mine)
    elif k == "voice":
        _, n, a, b, gs = it
        VOICE_PIECES.append((OFF[n] + a, OFF[n] + b, t + 0.1)); _add_words(n, _w(gs), [(a, b, t + 0.1)])
    elif k == "img":
        _, n, a, b = it; SHOTS.append((V[n], a, b)); MODES.append("blur" if mode == "blur" else mode); t += b - a
    elif k == "bulle":
        _, n, a, lines = it
        SHOTS.append((V[n], a, a + TD)); MODES.append(mode); TRANSITIONS.append((t, t + TD, lines)); t += TD
DUR = t
KEY = {"Collectina !", "musée.", "vous", "choisir", "Golden", "Museum.", "simple.", "trois", "semaine,", "qu'une", "seule.", "l'ultime",
       "musée", "meilleures", "Mélofée", "Forgerette", "Métalosse", "choisie !", "prochaine ?", "Pokémon", "Psykokwak !", "Groudon !",
       "Givrali…", "Givrali !", "bravo,", "choisit…", "quel…"}

def at(n, ts):   # temps d'un rush (voix) -> temps de sortie
    for a, b, o in VOICE_PIECES:
        if a - 0.01 <= OFF[n] + ts <= b + 0.01: return o + OFF[n] + ts - a
    raise ValueError((n, ts))

# ---------------------------------------------------------------- habillage
T = TRANSITIONS
LOGO = (0.0, 2.0)
NEON = [(0.45, 2.0, ["Golden Museum · semaine 2"], 1010, 56),
        (at(1769, 20.44), at(1769, 20.74) + 1.0, ["GOLDEN", "MUSEUM"])]
STICKERS = [(at(1769, 14.66), at(1769, 16.62), "nouvelle carte", 560, 430, -4),
            (at(1769, 17.74), at(1769, 19.90), "c'est vous qui choisissez", 540, 450, 4),
            (at(1771, 38.0), at(1771, 40.2), "3 cartes / semaine", 560, 430, -5),
            (at(1771, 42.44), T[0][0], "l'ultime musée", 540, 450, 5),
            (M["melo"] + 0.15, M["forge"], "candidate n°1", 330, 300, -6),
            (M["forge"] + 0.15, M["meta"], "candidate n°2", 330, 300, 5),
            (M["meta"] + 0.15, T[1][0], "candidate n°3", 330, 300, -5),
            (at(1769, 60.62), M["prochaine"], "elle entre au musée !", 540, 330, -4),
            (M["devine"] + 0.3, M["psy"], "devine !", 330, 330, 5),
            (M["betisier"], DUR, "bêtisier", 300, 260, -6)]
BADGES = [(at(1769, 31.26), M["forge"], "9", "N-MINT", 860, 1230),
          (at(1769, 37.60), M["meta"], "9.5", "MINT", 860, 1230),
          (at(1769, 43.60), T[1][0], "9.5", "MINT", 860, 1230),
          (at(1769, 60.62), M["prochaine"], "9", "N-MINT", 860, 1230),
          (at(1774, 12.14), M["groudon"], "9", "N-MINT", 860, 1230),
          (at(1775, 13.86), M["givrali"], "9.5", "MINT", 860, 1230),
          (at(1777, 4.40), T[-1][0], "9.5", "MINT", 860, 1230)]
PLATES = [(at(1769, 31.26), M["forge"], "Mélofée AR", "Nihil Zero (JP) · 2026"),
          (at(1769, 37.60), M["meta"], "Forgerette AR", "Clay Burst (JP) · 2023"),
          (at(1769, 43.60), T[1][0], "Métalosse AR", "Cyber Judge (JP) · 2024"),
          (at(1769, 60.62), M["prochaine"], "Nymphali VMAX", "l'élue de la semaine 1"),
          (at(1774, 12.14), M["groudon"], "Psykokwak", "semaine prochaine"),
          (at(1775, 13.86), M["givrali"], "Groudon", "semaine prochaine"),
          (at(1777, 4.40), at(1777, 10.30), "Givrali VMAX", "semaine prochaine")]
FLASHES = [at(1769, 60.62), at(1774, 12.14), at(1775, 13.86), at(1777, 4.40)]
ENDCARD = dict(t0=M["vote"] + 0.05, t1=T[2][0] + 0.3, title="Golden Museum", subtitle="semaine 2 · qui entre au musée ?",
               rows=[("1", "Mélofée AR", "Nihil Zero", "9"), ("2", "Forgerette AR", "Clay Burst", "9.5"), ("3", "Métalosse AR", "Cyber Judge", "9.5")],
               cta="vote en commentaire !")
SUBSCRIBE = at(1777, 10.35)
MUSIC = f"{REPO}/montage/musique_douce.mp3"

# ---------------------------------------------------------------- traitement d'image par mode (pas de zoom, pas de mouvement)
_TINT_B = np.array([255, 180, 230], np.float32)
def _blur(fr, sigma):
    h, w = fr.shape[:2]; s = cv2.resize(fr, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(s, (0, 0), sigma / 4), (w, h), interpolation=cv2.INTER_LINEAR)
def HOOK(fr, si, ts):
    m = MODES[si]
    if m == "blur":
        f = _blur(fr, 28).astype(np.float32) + 10; a = 60 / 255
        return np.clip(f * (1 - a) + _TINT_B * a, 0, 255).astype(np.uint8)
    if m == "shake":
        g = cv2.cvtColor(cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)
        return cv2.addWeighted(fr, 0.75, g, 0.25, 0)
    return fr

# Préparation des rushs (une fois par session) :
#   ffmpeg -i IMG_x.MOV -vf "scale=1080:1920:flags=lanczos,fps=30" -c:v libx264 -preset veryfast -crf 14 -g 15 -an $GM2_SRC/IMG_x.mp4
#   ffmpeg -i IMG_x.MOV -vn -ac 1 -ar 48000 -af "highpass=f=80,afftdn=nr=10:nf=-45,acompressor=threshold=-22dB:ratio=3:attack=5:release=80:makeup=2,
#          equalizer=f=3000:t=q:w=1.2:g=2,loudnorm=I=-16:TP=-1.5" $GM2_SRC/IMG_x.wav
