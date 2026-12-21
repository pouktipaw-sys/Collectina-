# Plan « retour de gradation SFG n°2 » : Forgerette 9.5, Mélofée 9, Métalosse 9.5. Sa VRAIE voix (son du rush), nettoyée des ratés.
# Rush principal : IMG_1713 (original, 188 s). Gros plans propres sur fond blanc : originaux 4K (IMG_1701/1704/1705/1707)
# + 2 versions WhatsApp sans original (Mélofée 2c1c7341, Métalosse en recul 09dbbe0c). Poster : IMG_1716.
# Les chemins pointent vers les fichiers de la session du 17/12 : à adapter si besoin (variables d'environnement).
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
UP = os.environ.get("SFG2_UPLOADS", "/root/.claude/uploads/8d9e1ea8-27bc-5369-a5ef-317c6ae30100")
SCR = os.environ.get("SFG2_SCRATCH", "/tmp/claude-0/s/692842284258/scratchpad/sfg2")
MAIN = f"{UP}/b3c3ecd0-IMG_1713.mp4"
FORGE_HD = f"{UP}/3ef4814d-IMG_1713.mp4"   # v9 : passage Forgerette de IMG_1713 (44,44-59,13 s) en meilleure qualité, envoyé le 21/12
FH = 44.44                                  # 0 s de FORGE_HD = 44,44 s de MAIN (même prise, son identique)
POSTER = f"{UP}/c826fc22-IMG_1716.mov"                                  # poster Pikachu / Mentali
FORGE_A = f"{UP}/1d022e6f-IMG_1705.mov"                                 # Forgerette, gros plan 1,65 s
FORGE_B = f"{UP}/7d1bf4a0-IMG_1707.mov"                                 # Forgerette en main, 1,43 s
MELO_A = f"{UP}/2c1c7341-WhatsApp_Video_2026-12-17_at_16.19.46.mp4"    # Mélofée 1,95 s (pas d'original)
MELO_B = f"{UP}/720f34ca-IMG_1704.mov"                                  # Mélofée 1,37 s
META_A = f"{UP}/b528edcb-IMG_1701.mov"                                  # Métalosse 2,1 s
META_B = f"{UP}/09dbbe0c-WhatsApp_Video_2026-12-17_at_16.19.43.mp4"    # Métalosse en recul 2,4 s (pas d'original)

# ---------------------------------------------------------------- voix : son du rush, nettoyé (passe-haut, compression douce, présence)
VOICE = f"{SCR}/voix_rush_propre.wav"
if not os.path.exists(VOICE):
    os.makedirs(SCR, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", MAIN, "-vn", "-af",
                    "highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,equalizer=f=3000:t=q:w=1.2:g=2",
                    "-ar", "48000", "-ac", "1", VOICE], check=True)

# Morceaux gardés, par partie : (début_src, fin_src, silence_après, groupes de sous-titres « mot@t_src », séparés par « / », « _ » = espace)
# v10 : hésitation dans « j'avais envoyé trois cartes, il y a environ deux semaines » retirée.
# v5 : « l'étiquette… qui… a sorti à la carte » (hésitant, inachevé) coupé : la phrase s'arrête sur « qui fait plaisir ».
# v4 : début sans hésitations (« Alors » retiré, pauses de « on va… les… regarder » enlevées).
# v3 : retirés « En fait l'étiquette, tu précises… » (voix hors champ), la prise bafouillée « notée 9 » (113 s) ;
# Mélofée (v8) : « Ensuite, on a notre petite Mélofée, gradée 9, pas mal ! C'est toujours une AR. »
# Coupés (v2, plus rythmé) : « la Société Française de Gradation », « et je suis trop contente », « le plus… »,
# les blancs et respirations dans les phrases (_split). Coupés (v1) : « Bonne chance / regarde maintenant », le 1er « Coucou… attends je sais comment on le dit », « il y a vraiment de temps,
# il y a pas si longtemps que ça », le 1er « on commence par une petite », tous les ratés de la Mélofée (63-153 s, discussion hors champ,
# rires, « exercices d'articulation »), « c'est… la Métalosse » hésitant, le 1er « je m'attendais » (répété), le 2e « notée 9.5 », le « qui… » avant « qui continue le dessin ».
def _w(s):
    return [[(w.rsplit("@", 1)[0].replace("_", " "), float(w.rsplit("@", 1)[1])) for w in g.split()] for g in s.split("/")]
PARTS = [
    [(9.78, 13.92, 0.25, _w("Coucou@9.80 tout@10.0 le@10.08 monde,@10.14 / c'est@10.30 Collectina_!@10.40 / Aujourd'hui@10.90 on@11.22 se@11.30 retrouve@11.40"
                         " / pour@11.58 un@11.72 nouveau@11.86 / retour@12.08 de@12.38 gradation@12.50 / de@12.90 chez@13.10 SFG,@13.24")),
     # v10 : « troiiis… cartes, iil y a » hésitant -> « trois » raccourci (16,85), « cartes » à 17,40, « il y a » pris à 19,03
     (16.08, 16.85, 0.00, _w("J'avais@16.10 envoyé@16.26 / trois@16.64 cartes,@17.42")),
     (17.40, 17.82, 0.10, []),
     (19.03, 20.20, 0.20, _w("il@19.06 y_a@19.16 environ@19.24 / deux@19.54 semaines.@19.84")),
     (20.45, 21.32, 0.00, _w("Et@20.58 aujourd'hui,@20.72")),        # v4 : pauses hésitantes « on va… les… regarder » recollées
     (21.56, 21.92, 0.00, _w("on@21.60 va@21.72 les@22.94")),
     (22.84, 23.06, 0.00, []),
     (23.13, 24.10, 0.00, _w("regarder@23.16 ensemble_!@23.50"))],
    [(43.05, 44.95, 0.30, _w("on@43.10 commence@43.20 / par@43.50 une@43.75 petite@43.90 / Forgerette@44.10")),
     (45.90, 47.93, 0.20, _w("d'Évolutions@45.95 à@46.40 Paldea,@46.55 / notée@47.06 9.5_!@47.40")),
     (49.74, 53.00, 0.25, _w("moi@49.76 personnellement@49.90 / je@50.22 la@50.34 trouve@50.38 / trop@50.54 belle_!@50.78"
                         " / Vous@51.06 voyez,@51.40 / c'est@51.58 une@51.68 AR,@51.78 / elle@52.12 est@52.26 magnifique.@52.34")),
     (53.80, 55.22, 0.25, _w("Toujours@53.84 avec@53.96 le@54.14 / petit@54.30 détail@54.42 / qui@54.72 fait@54.82 plaisir.@54.92")),
     (58.60, 60.50, 0.35, _w("Ça@58.70 c'est@59.06 un@59.20 truc@59.32 / que@59.42 j'aime@59.56 beaucoup@59.66 / chez@59.88 SFG.@60.06"))],
    [(63.92, 64.34, 0.30, _w("Ensuite,@63.96")),
     # v8 : « ah oui c'est vrai, j'avais envoyé ma Mélofée ! » (effet de surprise) et « Donc » retirés à sa demande
     (92.87, 96.72, 0.30, _w("on@92.90 a@93.08 / notre@93.16 petite@93.30 / Mélofée,@93.44 / gradée@94.45 9,@94.86 / pas@96.30 mal_!@96.40")),
     (116.10, 117.05, 0.00, _w("C'est@116.16 toujours@116.30 une@116.52 AR.@116.72"))],
    [(157.20, 159.08, 0.35, _w("Et@157.25 pour@157.60 finir,@157.85 / celle@158.45 que@158.60 j'attends,@158.75")),
     (166.55, 171.05, 0.30, _w("C'est@166.60 la@166.80 Métalosse,@167.10 / notée@167.66 9.5_!@167.90 / oh@168.50 my@168.78 god_!@168.92"
                           " / Vous@169.30 savez@169.48 celle-là@169.64 / quand@169.96 je@170.08 l'ai@170.16 packée,@170.26")),
     (171.66, 174.42, 0.30, _w("je@171.70 m'attendais@171.80 / à@172.50 ce@172.60 que@172.68 ce@172.78 soit@172.88 / du@172.98 lourd,@173.10"
                           " / et@173.46 c'est@173.62 du@173.78 lourd@173.90 / effectivement_!@174.06")),
     (176.20, 178.30, 0.10, _w("une@176.24 petite@176.34 AR@176.46 / qui@176.74 fait@176.82 plaisir,@176.94 / toujours@177.54 l'étiquette@177.70")),
     (179.10, 180.00, 0.05, _w("full@179.15 art@179.65")),
     (181.58, 182.72, 0.20, _w("qui@181.62 continue@181.76 / le@182.10 dessin.@182.30")),
     (182.82, 184.75, 0.20, _w("C'est@182.85 un@183.00 détail,@183.04 / mais@183.40 c'est@183.50 un@183.60 détail@183.64 / très@183.86 très@184.14 important@184.32")),
     (185.70, 186.85, 0.00, _w("qui@185.75 fait@185.85 tout@186.02 / son@186.26 charme.@186.40"))],
]
KEY = {"plaisir.", "Collectina !", "SFG,", "SFG.", "gradation", "Gradation.", "trois", "cartes,", "ensemble !", "Forgerette", "9.5 !", "belle !", "AR,", "AR.", "AR",
       "magnifique.", "l'étiquette", "assortie", "full", "art.", "art", "Mélofée,", "Mélofée !", "9,", "mal !", "Métalosse,", "god !", "lourd,", "lourd", "dessin.", "important", "charme."}

# ---------------------------------------------------------------- voix resserrée : on enlève les blancs et respirations DANS chaque morceau
# (détection d'énergie sur le son du rush : un blanc de plus de 0,12 s sous -42 dB est ramené à 0,08 s ; on ne coupe jamais dans un mot)
import numpy as np
GAP = 0.08                    # entre deux phrases
_raw = subprocess.run(["ffmpeg", "-v", "error", "-i", MAIN, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
_x = np.frombuffer(_raw, np.float32); _F = 0.02
_db = 20 * np.log10(np.sqrt(np.mean(_x[:len(_x) // 320 * 320].reshape(-1, 320) ** 2, axis=1)) + 1e-9)
def _split(a, b, thr=-40.0, minrun=0.16, keep=0.05):
    """Morceaux parlés de [a, b] : chaque blanc interne de plus de minrun est retiré (on garde keep de chaque côté)."""
    i0, i1 = int(a / _F), int(b / _F); q = _db[i0:i1] < thr; out = []; s = a; k = 0
    while k < len(q):
        if q[k]:
            e = k
            while e < len(q) and q[e]: e += 1
            ta, tb = a + k * _F, a + e * _F
            if tb - ta >= minrun and k > 0 and e < len(q):
                out.append((s, ta + keep)); s = tb - keep
            k = e
        else: k += 1
    out.append((s, b))
    return [(x, y) for x, y in out if y - x > 0.05]

TD = 1.4                      # durée d'une transition bulle
LEAD = [0.10, 0.20, 0.30]     # petit temps après la voix d'une partie avant la bulle
VOICE_PIECES, WORDS, GROUPS, SEC, TRANSITIONS = [], [], [], [], []
def _snap(ts):                # un mot horodaté dans un blanc retiré -> début du morceau parlé suivant
    for a, b, o in VOICE_PIECES:
        if a - 0.01 <= ts <= b + 0.01: return ts
    return min((a for a, b, o in VOICE_PIECES if a > ts), default=ts)
t = 0.5
for k, part in enumerate(PARTS):
    t0 = t
    for a, b, gap, groups in part:
        for x, y in _split(a, b):
            VOICE_PIECES.append((x, y, t)); t += y - x
        if gap > 0: t += GAP          # gap 0 : morceau recollé directement au suivant
        for g in groups:
            for w, ts in g: assert any(x <= ts <= y for x, y, _, _ in part), (w, ts)   # un mot hors morceau ferait sauter son groupe
    if part[-1][2] > 0: t -= GAP
    for a, b, _, groups in part:
        for g in groups:
            WORDS += [(w, _snap(ts)) for w, ts in g]; GROUPS.append([w for w, _ in g])
    SEC.append((t0, t))
    if k < 3:
        ta = t + LEAD[k]; TRANSITIONS.append((ta, ta + TD, [["PREMIÈRE", "CARTE"], ["CARTE", "SUIVANTE"], ["DERNIÈRE", "CARTE"]][k]))
        t = ta + TD + 0.05     # la voix reprend juste après la bulle
SUBSCRIBE = SEC[3][1] + 0.15
DUR = SUBSCRIBE + 1.7
def at(ts):   # temps source de la voix -> temps de sortie
    ts = _snap(ts)
    for a, b, o in VOICE_PIECES:
        if a - 0.01 <= ts <= b + 0.01: return o + ts - a
    raise ValueError(ts)

# ---------------------------------------------------------------- images ; b = None : « jusqu'à la limite de la partie »
# Un plan toutes les ~1,5-2,5 s. Pour chaque carte : d'abord le rush AVEC la main (dans l'ordre d'origine), ENSUITE les gros plans propres.
# Coupe sous la bulle, 0,5 s avant sa fin.
CUTIN = [0.0] + [b - 0.5 for _, b, _ in TRANSITIONS]
VIDEO = [
    [(POSTER, 0.0, 2.2), (MAIN, 11.80, 13.60), (MAIN, 14.50, 16.30), (MAIN, 17.40, 19.00), (MAIN, 20.40, 21.90), (MAIN, 23.40, None)],
    # v9 : plans en main pris dans FORGE_HD (même rush, plus net) ; mêmes moments qu'en v8 quand ils sont dans l'extrait
    [(FORGE_HD, 0.00, 1.90), (FORGE_HD, 2.10, 3.60),
     (FORGE_HD, 3.60, 4.75), (FORGE_HD, 5.60, 7.20),
     (FORGE_HD, 54.40 - FH, None), (FORGE_A, 0.0, 1.65), (FORGE_B, 0.0, 1.43)],          # Forgerette
    [(MAIN, 94.30, 95.20), (MAIN, 95.40, 96.30), (MAIN, 96.30, 97.20), (MAIN, 112.90, None), (MELO_A, 0.0, 0.95), (MELO_B, 0.0, 1.15)],                                           # Mélofée
    [(MAIN, 157.20, 158.60), (MAIN, 163.40, 164.75), (MAIN, 165.00, 166.40),     # v7 : en main seulement là où il n'y a pas de mèche
     (META_A, 0.00, 2.00), (META_B, 0.60, 2.35), (META_A, 0.10, 2.10), (META_B, 0.60, 2.35),
     (META_A, 0.00, 2.00), (META_B, 0.60, 2.35), (META_A, 0.10, 2.10), (META_B, 0.66, None)],                 # Métalosse
]
UNDER = [(MAIN, 37.30), (MAIN, 61.00), (MAIN, 153.40)]     # sous la bulle : la main / le pull couvre l'écran
SHOTS = []
for k, chunks in enumerate(VIDEO):
    end = TRANSITIONS[k][0] if k < 3 else DUR
    fixed = sum(b - a for _, a, b in chunks if b is not None)
    for src, a, b in chunks:
        if b is None: b = a + (end - CUTIN[k] - fixed); assert b > a + 0.6, (k, b - a)   # partie trop courte : retirer un plan
        SHOTS.append((src, a, b))
    if k < 3:
        s, a = UNDER[k]; SHOTS.append((s, a, a + CUTIN[k + 1] - end))

# ---------------------------------------------------------------- habillage
LOGO = (0.0, 2.2)
NEON = [(0.45, 2.2, ["retour gradation SFG"], 1010, 62)]
STICKERS = [(at(13.24), at(15.30), "SFG", 760, 420, -5),
            (at(16.62), at(20.15), "3 cartes", 330, 430, 4),
            (at(50.54), at(52.30), "trop belle !", 330, 380, -4),
            (at(168.50), at(169.90), "oh my god !", 330, 380, 5),
            (at(179.15), at(182.70), "étiquette full art", 560, 400, -4)]
BADGES = [(at(47.06), TRANSITIONS[1][0], "9.5", "MINT", 860, 1230),
          (at(94.45), TRANSITIONS[2][0], "9", "N-MINT", 860, 1230),
          (at(167.66), SUBSCRIBE, "9.5", "MINT", 860, 1230)]
PLATES = [(at(44.10), TRANSITIONS[1][0], "Forgerette AR", "Clay Burst (JP) · 2023"),
          (at(93.44), TRANSITIONS[2][0], "Mélofée AR", "Nihil Zero (JP) · 2026"),
          (at(167.10), SUBSCRIBE - 0.05, "Métalosse AR", "Cyber Judge (JP) · 2024")]
MUSIC = f"{REPO}/montage/musique_douce.mp3"

# ---------------------------------------------------------------- v6 : pas de cheveux à l'image
# Recadrage FIXE par plan (même cadre du début à la fin du plan, aucun zoom animé) pour sortir du cadre
# la mèche sombre en bas / à droite. CROP = {index du plan dans SHOTS: (x0, y0, largeur)} en fraction
# de l'image (hauteur = largeur : on garde le 9:16). Les plans absents de CROP ne sont pas touchés.
CROP = {7: (0.03, 0.0, 0.85), 8: (0.02, 0.0, 0.85), 9: (0.02, 0.0, 0.85), 10: (0.04, 0.0, 0.85), 11: (0.02, 0.0, 0.85),
        15: (0.02, 0.0, 0.85), 16: (0.02, 0.0, 0.85), 17: (0.02, 0.0, 0.85), 18: (0.02, 0.0, 0.85),
        23: (0.04, 0.0, 0.94), 24: (0.04, 0.0, 0.94)}   # v7 : Métalosse en main = 163-166,4 s (sans mèche), puis gros plans
def HOOK(fr, si, ts):
    c = CROP.get(si)
    if not c: return fr
    import cv2
    H, W = fr.shape[:2]; x0, y0, w = c
    sub = fr[int(round(y0 * H)):int(round((y0 + w) * H)), int(round(x0 * W)):int(round((x0 + w) * W))]
    return cv2.resize(sub, (W, H), interpolation=cv2.INTER_LANCZOS4)
