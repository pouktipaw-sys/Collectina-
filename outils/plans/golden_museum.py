# Plan « Golden Museum » (semaine 1 : vote entre 3 Nymphali), sa VRAIE voix nettoyée + bêtisier.
# Refait avec le moteur d'après la version validée (edit.py du 15/12) : mêmes plans, mêmes temps,
# mais transition maison « bulle » à la place de la spirale violette, et musique douce en fond.
# Les chemins pointent vers les fichiers de la session du 15-17/12 : à adapter si besoin (variables d'environnement).
import os
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
SCR = os.environ.get("GM_SCRATCH", "/tmp/claude-0/s/692842284258/scratchpad")   # rushs stabilisés + voix nettoyée
UP = os.environ.get("GM_UPLOADS", "/root/.claude/uploads/8d9e1ea8-27bc-5369-a5ef-317c6ae30100")
SRC = {k: f"{SCR}/stab2/{k}.mp4" for k in ("1674", "1670", "1671")}   # stabiliser.sh (vidstab fort)

# ---------------------------------------------------------------- plans (ordre d'origine) : (rush, début_src, durée, mode)
# mode : intro = flou qui se lève sous le logo ; blur = fond flou rose sous la carte de fin ; shake = bêtisier (un peu désaturé)
_MAIN = [("1671", 0.0, 2.15, "intro"),
         ("1670", 0.2, 1.50, "plain"),
         ("1674", 1.2, 2.43, "plain"),
         ("1674", 6.6, 3.139, "plain"),    # « Golden Museum » en néon
         ("1670", 6.0, 2.281, "plain"),
         ("1674", 16.0, 2.34, "plain"),
         ("1674", 36.0, 1.432, "plain"),   # sous la transition « QUI SERA L'ÉLUE ? »
         ("1674", 62.1, 2.368, "plain"),   # candidate 1 (passage net)
         ("1674", 72.0, 1.75, "plain"),    # candidate 2
         ("1674", 87.0, 2.10, "plain"),    # candidate 3 (passage net)
         ("1674", 40.0, 1.40, "plain"),    # sous la transition « À VOUS DE VOTER ! »
         ("1674", 40.0, 4.70, "blur"),     # carte « bulletin »
         ("1674", 46.0, 1.50, "blur")]     # sous la transition « BÊTISIER »
END_MAIN = sum(d for *_, d, _ in _MAIN)          # 29.09 : début du bêtisier

# ---------------------------------------------------------------- bêtisier : son du rush / du mémo vocal + sous-titres
MEMO = f"{UP}/70b67652-2.m4a"
_BLOOPS = [  # (rush vidéo, début vidéo, fichier son, [(début_son, fin_son), ...], [(t_son, phrase), ...]) ; *mot = rose
    ("1670", 0.0, f"{UP}/66683c25-IMG_1670.mp4", [(0.0, 4.75)],
     [(0.0, "Coucou tout le monde"), (1.6, "Déjà ça me *gêne"), (3.04, "je sais pas si on va *gêner")]),
    ("1674", 63.0, MEMO, [(75.3, 79.25)], [(75.4, "Wow, entre la Nymphali des festivals…"), (77.54, "*wow !"), (77.92, "Ah mais son nom il est *sous le…")]),
    ("1674", 46.0, MEMO, [(59.25, 62.3)], [(59.3, "Mais je suis *qui moi ?"), (61.56, "Je *bégaye comment ?")]),
    ("1674", 87.0, MEMO, [(117.35, 119.4), (121.8, 124.5)], [(117.44, "ou la Nymphali *V…"), (118.92, "ou la…"), (122.48, "j'ai fait… oh c'est *quoi ?")]),
]
AUDIO_CLIPS, EXTRA_CAPS, _bshots = [], [], []
_t = END_MAIN
for vsrc, vst, af, parts, lines in _BLOOPS:
    t0 = _t; mp = []
    for a0, a1 in parts: mp.append((a0, a1, _t)); AUDIO_CLIPS.append((af, a0, a1, _t)); _t += a1 - a0
    def _m(ot):
        for a0, a1, o in mp:
            if ot < a1: return o + max(0, ot - a0)
        return _t
    for k, (ot, txt) in enumerate(lines):
        st = _m(ot); en = _m(lines[k + 1][0]) if k + 1 < len(lines) else _t
        ws = txt.split(" "); d = max(0.3, min(en - st, 1.6))
        EXTRA_CAPS.append((st - 0.03, en - 0.03, [(st + d * i / len(ws), w) for i, w in enumerate(ws)]))
    _bshots.append((vsrc, vst, _t - t0, "shake"))

_ALL = _MAIN + _bshots
SHOTS = [(SRC[s], a, a + d) for s, a, d, _ in _ALL]
MODES = [m for *_, m in _ALL]
from collectina.montage import cut_times
CUT, DUR = cut_times(SHOTS)
EC = CUT[11]                                     # 22.89 : début du fond flou de la carte de fin

# ---------------------------------------------------------------- voix nettoyée (vraie voix) : un seul morceau à 0.3 s
VOICE = f"{SCR}/build/vo_parts.wav"
VOICE_PIECES = [(0.0, 20.64, 0.3)]
WORDS = [("J'ai", 0.0), ("décidé", 0.2), ("de", 0.4), ("créer", 0.62), ("mon", 0.78), ("propre", 0.92), ("musée,", 1.12),
         ("mais", 1.83), ("c'est", 1.93), ("vous", 2.11), ("qui", 2.33), ("allez", 2.51), ("le", 2.59), ("remplir.", 2.73),
         ("Chaque", 3.45), ("semaine,", 3.77), ("je", 4.24), ("vous", 4.28), ("présenterai", 4.32), ("trois", 4.72), ("cartes", 4.86),
         ("gradées.", 5.08), ("Votre", 5.78), ("mission,", 5.94), ("choisir", 6.43), ("celle", 6.69), ("qui", 6.83), ("mérite", 6.97),
         ("sa", 7.23), ("place", 7.37), ("dans", 7.59), ("le", 7.79), ("Golden", 7.93), ("Museum.", 8.15), ("La", 9.03), ("carte", 9.17),
         ("qui", 9.31), ("récoltera", 9.45), ("le", 9.85), ("plus", 9.95), ("de", 10.11), ("votes,", 10.25), ("rejoindra", 10.68),
         ("officiellement", 10.98), ("le", 11.50), ("musée,", 11.60), ("et", 11.94), ("elle", 12.12), ("restera", 12.20), ("exposée.", 12.50),
         ("Alors,", 13.58), ("qui", 14.05), ("sera", 14.27), ("l'élue ?", 14.47),
         ("entre", 15.13), ("la", 15.27), ("Nymphali", 15.47), ("Terastal", 15.83), ("Festival,", 16.57),
         ("la", 17.26), ("Nymphali", 17.36), ("ex", 17.78), ("30", 18.04), ("ans,", 18.46), ("ou", 18.97), ("la", 19.27), ("Nymphali", 19.41),
         ("VMAX ?", 19.95)]
GROUPS = [["J'ai", "décidé", "de", "créer"], ["mon", "propre", "musée,"], ["mais", "c'est", "vous"], ["qui", "allez", "le", "remplir."],
          ["Chaque", "semaine,"], ["je", "vous", "présenterai"], ["trois", "cartes", "gradées."], ["Votre", "mission,"],
          ["choisir", "celle", "qui"], ["mérite", "sa", "place"], ["dans", "le", "Golden", "Museum."], ["La", "carte", "qui"],
          ["récoltera", "le", "plus"], ["de", "votes,"], ["rejoindra", "officiellement"], ["le", "musée,"], ["et", "elle", "restera", "exposée."],
          ["Alors,", "qui", "sera", "l'élue ?"], ["entre", "la", "Nymphali"], ["Terastal", "Festival,"], ["la", "Nymphali", "ex"], ["30", "ans,"],
          ["ou", "la", "Nymphali"], ["VMAX ?"]]
KEY = {"musée,", "vous", "remplir.", "semaine,", "gradées.", "mission,", "place", "Golden", "Museum.", "votes,", "officiellement", "exposée.",
       "Terastal", "Festival,", "30", "ans,", "VMAX ?", "Nymphali"}

# ---------------------------------------------------------------- habillage (temps finaux de la version validée)
LOGO = (0.0, 2.15)
NEON = [(0.6, 2.15, ["le Golden Museum"], 1010, 60),       # sous le logo
        (8.18, 9.185, ["GOLDEN", "MUSEUM"])]
TRANSITIONS = [(13.818, 15.324, ["QUI SERA", "L'ÉLUE ?"]),
               (21.34, 23.04, ["À VOUS", "DE VOTER !"]),
               (END_MAIN - 1.65, END_MAIN + 0.15, ["BÊTISIER"])]
FLASHES = [3.65, 9.219] + CUT[14:]                 # + chaque nouveau plan du bêtisier
STICKERS = [(2.3, 3.6, "c'est vous qui choisissez", 540, 470, -5),
            (4.25, 6.03, "3 cartes gradées / semaine", 560, 430, 4),
            (9.39, 11.4, "le + de votes gagne", 520, 450, -4),
            (12.4, 13.54, "exposée pour toujours", 560, 430, 5),
            (15.307, 17.59, "candidate n°1", 330, 300, -6),
            (17.69, 19.34, "candidate n°2", 330, 300, 5),
            (19.44, 21.44, "candidate n°3", 330, 300, -5),
            (END_MAIN - 0.1, DUR, "bêtisier", 300, 260, -6)]
BADGES = [(15.57, 17.59, "9.5", "MINT", 860, 1260), (17.84, 19.34, "9", "NEUF", 860, 1260), (19.69, 21.44, "9", "NM-MT", 860, 1260)]
PLATES = [(15.324, 17.59, "Nymphali ex", "Terastal Festival"), (17.69, 19.34, "Nymphali ex", "édition 30 ans"),
          (19.44, 21.44, "Nymphali VMAX", "ma préférée, 2021")]
ENDCARD = dict(t0=EC + 0.05, t1=END_MAIN - 1.1, title="Golden Museum", subtitle="semaine 1 · qui entre au musée ?",
               rows=[("1", "Nymphali ex", "Terastal Festival", "9.5"), ("2", "Nymphali ex", "édition 30 ans", "9"), ("3", "Nymphali VMAX", "2021", "9")],
               cta="vote en commentaire !")
MUSIC = f"{REPO}/montage/musique_douce.mp3"

# ---------------------------------------------------------------- traitement d'image par mode (pas de zoom, pas de mouvement)
_TINT_I = np.array([60, 10, 60], np.float32); _TINT_B = np.array([255, 180, 230], np.float32)
def _blur(fr, sigma):   # flou gaussien rapide (calculé en 1/4 de résolution)
    h, w = fr.shape[:2]; s = cv2.resize(fr, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(s, (0, 0), sigma / 4), (w, h), interpolation=cv2.INTER_LINEAR)
def HOOK(fr, si, ts):
    m = MODES[si]
    if m == "intro":
        bl = 1 - min(max((ts - 1.6) / 0.5, 0), 1)
        if bl > 0:
            f = cv2.GaussianBlur(fr, (0, 0), 4 + 14 * bl).astype(np.float32); a = 90 / 255 * bl
            return (f * (1 - a) + _TINT_I * a).astype(np.uint8)
    elif m == "blur":
        f = _blur(fr, 28).astype(np.float32) * 1.0 + 10; a = 60 / 255
        return np.clip(f * (1 - a) + _TINT_B * a, 0, 255).astype(np.uint8)
    elif m == "shake":
        g = cv2.cvtColor(cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)
        return cv2.addWeighted(fr, 0.75, g, 0.25, 0)
    return fr
