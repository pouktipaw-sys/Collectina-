# Plan « retour de colis SFG n°3 » (24/12) : Victini 9.5 NEUF+, Mewtwo ex 9.5 MINT (30th Celebration), Flambino 10 PARFAIT.
# Sa VRAIE voix (son du rush), meilleures prises seulement. Rush unique « 1224 (1).mp4 » (280 s, 1080x1920, 30 i/s), envoyé le 24/12 :
# chemin à adapter dans une autre session (variable SFG3_RUSH).
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
MAIN = os.environ.get("SFG3_RUSH", "/mnt/user-data/uploads/21d3903b-767f-494b-b91d-780acdc67fd6/1224 (1).mp4")
SCR = os.environ.get("SFG3_SCRATCH", "/tmp/claude-0/s/705508405350/scratchpad/sfg3")
VOICE = f"{SCR}/voix_rush_propre.wav"
if not os.path.exists(VOICE):
    os.makedirs(SCR, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", MAIN, "-vn", "-af",
                    "highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,equalizer=f=3000:t=q:w=1.2:g=2",
                    "-ar", "48000", "-ac", "1", VOICE], check=True)

# Coupés : les 4 reprises de « donc on va tout de suite voir c'est lesquels », « comme d'hab… cette boîte », les « Et donc notre… » ratés,
# les doublons (« Victini 9,5 et Écarlate et Violet » ×2, « non vraiment carrément »), « je me rappelle grave… » hésitant,
# « l'étiquette qui… » (incertain), « j'ai tout oublié », les « wow wow wow », la 2e prise de « merci d'avoir regardé » et de « n'hésitez pas à commenter ».
def _w(s):
    return [[(w.rsplit("@", 1)[0].replace("_", " "), float(w.rsplit("@", 1)[1])) for w in g.split()] for g in s.split("/")]
PARTS = [
    [(0.10, 6.55, 0.25, _w("Coucou@0.14 tout@0.70 le@0.82 monde,@0.88 / c'est@1.14 Collectina_!@1.16 / Aujourd'hui@1.82 on@2.36 se@2.44 retrouve@2.56"
                        " / pour@2.80 un@3.00 nouveau@3.12 / retour@3.28 de@3.60 colis,@3.76 / des@4.44 cartes@4.50 gradées@4.78 / de@5.18 chez@5.38 SFG_!@5.50")),
     (6.90, 8.95, 0.20, _w("Bon,@6.96 celles-là,@7.38 / j'les_ai@7.70 envoyées@7.74 / il_y_a@8.26 longtemps…@8.58")),
     (11.42, 12.75, 0.00, _w("Donc@11.46 on@11.54 va@11.64 / tout@11.66 de@11.76 suite@11.82 / voir@11.86 c'est@11.98 lesquels@12.05 / ensemble_!@12.24"))],
     # v5 (24/12) : à sa demande, sa phrase entière d'un seul bloc, v6 : une seule prise, sans la reprise ni coupe
    [(59.40, 62.10, 0.25, _w("Et@59.43 donc@59.93 notre@60.17 / première@60.39 carte@60.95 / sera…@61.53")),
     (69.25, 72.45, 0.25, _w("une@69.29 Victini@69.55 / notée@70.59 9,5_!@71.39")),
     (72.90, 75.45, 0.20, _w("Regardez-moi@72.93 comment@73.53 / elle@73.75 est@73.97 magnifique_!@74.13")),
     (78.45, 79.95, 0.00, _w("Mais@78.47 vraiment,@78.97 / j'aime@79.35 trop_!@79.57"))],
    [(156.94, 157.80, 0.10, _w("C'est@156.96 la@157.30 Mewtwo@157.48")),
     (158.72, 160.85, 0.25, _w("ex,@158.74 notée@159.56 9,5_!@159.94")),
     (162.22, 163.30, 0.15, _w("Édition@162.24 30_ans,@162.66")),
     (163.68, 165.05, 0.25, _w("oh_là_là,@163.70 / elle@164.40 est@164.50 magnifique_!@164.54")),
     (168.44, 169.40, 0.20, _w("Regardez-moi@168.46 ça_!@168.88")),
     # v2 (24/12) : à sa demande, « je vais vous arrêter… contempliez cette carte » et « Wow ! Non vraiment ! » passent de Victini à Mewtwo
     # v8 : à sa demande, le passage EN ENTIER comme dans le rush (« Là, là… contempliez cette carte. Regardez-moi ça. … Wow. Non, vraiment. »), d'un bloc
     (106.70, 115.95, 0.00, _w("Là,_là,@106.75 je@107.09 vais@107.15 vous@107.23 arrêter@107.41 / devant@107.67 votre@107.81 vidéo@108.03" " / et@108.82 que@109.03 vous@109.17 / contempliez@109.29 cette@109.77 carte.@109.95 / Regardez-moi@110.59 ça_!@111.15 / Wow_!@114.87 / Non,@115.29 vraiment_!@115.53"))],
    [(188.06, 189.60, 0.10, _w("Et@188.08 la@188.32 dernière@188.52 aussi,@188.94")),
     (197.56, 199.15, 0.25, _w("je@197.58 me@197.90 rappelle@197.98 / grave@198.16 grâce@198.52 / à@198.68 l'étiquette.@198.78")),
     (201.44, 203.05, 0.20, _w("Vous@201.46 avez@201.72 une@202.00 seconde@202.28 / pour@202.58 deviner_!@202.68")),
     (203.80, 205.50, 0.30, _w("Vous@203.82 avez@204.00 pas_?@204.16 / Pas@204.94 de@205.10 soucis_!@205.18")),
     (220.62, 223.20, 0.25, _w("Et@220.66 c'est@221.06 / la@221.76 Flambino_!@222.14")),
     (228.44, 228.98, 0.15, _w("Oh_mais@228.47 wow_!@228.61")),
     (229.74, 231.00, 0.25, _w("Mais@229.77 qu'est-ce@229.93 qui@230.21 se@230.33 passe,@230.51 là_?@230.81")),
     (236.04, 237.55, 0.30, _w("Regardez-moi@236.07 comment@236.61 / elles@236.81 sont@236.95 magnifiques_!@237.03")),
     (252.42, 253.80, 0.15, _w("Merci@252.45 d'avoir@252.85 regardé@253.05 / cette@253.35 vidéo_!@253.45")),
     (254.18, 255.20, 0.25, _w("N'hésitez@254.21 pas@254.43 / à@254.63 vous@254.71 abonner_!@254.81")),
     (259.12, 261.20, 0.25, _w("Je@259.16 suis@259.22 très,_très@259.32 contente@259.94 / des@260.36 notes@260.48 que@260.62 j'ai_eues_!@260.76")),
     (261.82, 264.55, 0.25, _w("Maintenant,@261.86 / n'hésitez@262.30 pas@262.42 / à@262.68 commenter@262.82 / pour@263.30 me@263.56 dire@263.64"
                           " / c'est@263.70 laquelle@263.80 / votre@264.00 préférée_!@264.20")),
     (269.25, 271.70, 0.30, _w("Moi,@269.28 franchement,@269.48 / j'ai@270.04 ma@270.20 chouchou…@270.30 / devinez@270.84 en@271.10 commentaire_!@271.16")),
     (275.28, 277.95, 0.15, _w("Et@275.30 on@275.82 se@276.06 retrouve@276.18 / très@276.44 bientôt@276.68 / pour@276.94 une@277.12 / nouvelle@277.26 vidéo_!@277.42")),
     (278.40, 279.10, 0.00, _w("Salut_!@278.42"))],
]
KEY = {"Collectina !", "colis,", "gradées", "SFG !", "Victini", "9,5 !", "magnifique !", "trop !", "carte.", "Mewtwo", "ex,", "30 ans,", "magnifiques !",
       "l'étiquette.", "deviner !", "Flambino !", "wow !", "abonner !", "notes", "commenter", "préférée !", "chouchou…", "commentaire !", "vidéo !", "Salut !"}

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

# v3 : morceaux gardés tels quels (le resserrage coupait DANS « première carte » : voix hachée)
NOSPLIT = {59.40, 106.70}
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
        for x, y in [(a, b)]:   # v4 : plus AUCUNE coupe à l'intérieur d'une phrase (le resserrage hachait « c'est », « première carte »…)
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
        ta = t + LEAD[k]; TRANSITIONS.append((ta, ta + TD, [["C'EST", "PARTI !"], ["CARTE", "SUIVANTE"], ["DERNIÈRE", "CARTE"]][k]))
        t = ta + TD + 0.05     # la voix reprend juste après la bulle
SUBSCRIBE = SEC[3][1] + 0.15
DUR = SUBSCRIBE + 1.7
def at(ts):   # temps source de la voix -> temps de sortie
    ts = _snap(ts)
    for a, b, o in VOICE_PIECES:
        if a - 0.01 <= ts <= b + 0.01: return o + ts - a
    raise ValueError(ts)

# ---------------------------------------------------------------- images, dans l'ordre du rush ; b = None : « jusqu'à la limite de la partie »
CUTIN = [0.0] + [b - 0.5 for _, b, _ in TRANSITIONS]
VIDEO = [
    [(MAIN, 0.6, 2.6), (MAIN, 21.6, 23.4), (MAIN, 40.0, 41.6), (MAIN, 55.0, 56.6), (MAIN, 62.8, None)],                     # enveloppe, boîte, carte de dos
    [(MAIN, 68.2, 70.4), (MAIN, 72.6, 74.8), (MAIN, 76.9, 78.9), (MAIN, 104.4, None)],   # Victini
    [(MAIN, 153.6, 156.0), (MAIN, 156.4, 158.2), (MAIN, 159.4, 160.6), (MAIN, 160.8, 161.5), (MAIN, 162.0, 163.0), (MAIN, 163.8, 165.0), (MAIN, 166.2, 167.7), (MAIN, 168.4, 171.4), (MAIN, 172.2, None)],   # v7 : sans reflet blanc sur la carte ;                                                    # Mewtwo
    # la carte reste de dos (boîte) jusqu'à « la Flambino » : pas de spoil pendant « vous avez une seconde pour deviner »
    [(MAIN, 188.2, 190.0), (MAIN, 201.0, 201.0 + at(221.70) - (CUTIN[3] + 1.8)), (MAIN, 221.6, 223.6), (MAIN, 224.4, 226.6), (MAIN, 228.6, 229.8), (MAIN, 233.0, 235.4),
     (MAIN, 246.6, None)],                                                                                               # Flambino, puis les 3 ensemble
]
UNDER = [(MAIN, 66.0), (MAIN, 118.3), (MAIN, 181.2)]     # sous la bulle : la main / la manche couvre l'écran
SHOTS = []
for k, chunks in enumerate(VIDEO):
    end = TRANSITIONS[k][0] if k < 3 else DUR
    fixed = sum(b - a for _, a, b in chunks if b is not None)
    for src, a, b in chunks:
        if b is None: b = a + (end - CUTIN[k] - fixed); assert b > a + 0.6, (k, b - a)
        SHOTS.append((src, a, b))
    if k < 3:
        s, a = UNDER[k]; SHOTS.append((s, a, a + CUTIN[k + 1] - end))

# ---------------------------------------------------------------- habillage
LOGO = (0.0, 2.2)
NEON = [(0.45, 2.2, ["retour de colis SFG"], 1010, 62)]
STICKERS = [(at(5.50), at(8.95), "SFG", 760, 420, -5),
            (at(73.97), at(79.90), "trop belle !", 330, 380, -4),
            (at(162.24), at(165.00), "30 ans", 330, 380, 5),
            (at(201.46), at(205.40), "1 seconde !", 330, 380, -4),
            (at(228.47), at(231.00), "10 PARFAIT !", 540, 380, 4),
            (at(263.30), at(264.50), "ta préférée ?", 540, 420, -4)]
BADGES = [(at(70.59), TRANSITIONS[1][0], "9.5", "NEUF+", 860, 1230),
          (at(159.56), TRANSITIONS[2][0], "9.5", "MINT", 860, 1230),
          (at(228.47), at(237.50), "10", "PARFAIT", 860, 1230)]
PLATES = [(at(69.55), TRANSITIONS[1][0], "Victini", "S&V Promo SVP 208 · 2025"),
          (at(157.48), TRANSITIONS[2][0], "Mewtwo ex", "30th Celebration (JP) · 2026"),
          (at(222.14), at(237.50), "Flambino", "Promo Méga-Évolution · 2026")]
MUSIC = f"{REPO}/montage/musique_douce.mp3"
