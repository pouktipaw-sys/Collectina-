# Plan « Opening dynamique » (31/12) : 3 boosters japonais « Aura Seeker » (MEGA M7) ouverts sur le tapis. Rushs IMG_1889 à 1891.
# Le son des rushs n'est PAS utilisé (une autre voix la guide derrière).
# v3 (31/12) : SANS ses ratés (faux départs, « là, là », « j'espère que… », « un holo » dit deux fois, « si vous, vous »).
# v2 : SA voix off (vocal 62, enregistré en regardant l'aperçu, texte montage/opening_mega/a_dire.md), nettoyée et recalée plan par plan ;
# sous-titres mot par mot ; musique CC0 « Sweet You » (Loyalty Freak Music) en attendant son choix (montage/musiques/).
# Ordre des rushs gardé ; seul le hook (le holo du booster 2) est montré en premier.
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
U = "/root/.claude/uploads/a5ee1608-dc7c-5727-bbc8-9d237feaef99"
R = {"89": f"{U}/8e7e3502-IMG_1889.mp4", "90": f"{U}/d4277a00-IMG_1890.mp4", "91": f"{U}/226683a8-IMG_1891.mp4"}
OM = f"{REPO}/montage/opening_mega"
MUSIC = os.environ.get("OPENING_MUSIC", f"{REPO}/montage/musiques/c_sweet_you.mp3"); MUSIC_VOL = 0.30
VOICE = f"{OM}/voix_v62.wav"

# (rush, début, fin, rôle, [(début_voix, fin_voix, décalage dans le plan), ...])  — morceaux du vocal 62 (bornes sur l'énergie du son)
SEQ = [("90", 87.2, 88.9, "hook", [(2.40, 4.18, 0.15)]),                                   # J'ai ouvert 3 boosters Aura Seeker
       ("89", 1.5, 7.0, "intro", [(5.65, 7.70, 0.25)]),                                     # c'est la nouvelle extension japonaise
       ("90", 0.5, 5.4, None, [(15.30, 19.45, 0.15)]),                                      # et franchement moi je vise le Méga-Lucario
       ("90", 20.5, 23.5, "b1", [(25.40, 25.85, 0.3)]),                                     # Allez
       ("90", 26.5, 28.0, None, []),
       ("90", 38.6, 39.5, "c", [(26.20, 26.90, 0.2)]),                                      # bof
       ("90", 41.2, 42.0, "c", [(31.50, 34.00, 0.3)]),                                      # celle-là elle est mignonne mais elle est pas ouf
       ("90", 43.6, 44.5, "c", []), ("90", 45.6, 46.5, "c", []),
       ("90", 48.0, 48.9, "c", [(35.30, 37.30, 0.0)]),                                      # bon ça commence doucement mais j'espère que…
       ("90", 50.2, 51.0, "c", []), ("90", 51.8, 52.8, "c", []),
       ("90", 58.5, 61.5, "b2", [(41.30, 43.00, 0.6)]),                                     # là, là, le deuxième, je le sens mieux
       ("90", 68.0, 69.2, None, [(44.05, 44.35, 0.3)]),                                     # allez
       ("90", 74.8, 76.0, "c", []), ("90", 78.5, 79.6, "c", [(45.40, 46.75, 0.0)]),        # non, non
       ("90", 83.0, 84.0, "c", []), ("90", 85.0, 86.0, "c", [(47.05, 47.40, 0.45), (50.60, 51.45, 0.0)]),       # Ah ! Un holo, pas mal.
       ("90", 86.6, 89.8, "holo", [(52.65, 54.35, 1.75)]),                                  # c'est pas Lucario mais je prends
       ("90", 91.4, 95.0, "b3", [(57.10, 59.45, 0.6)]),                                     # une dernière, allez Lucario s'il te plaît
       ("91", 0.6, 2.0, None, []),
       ("91", 4.2, 5.2, "c", [(60.60, 64.35, 0.0)]),                                        # allez Lucario, allez, allez, allez
       ("91", 6.2, 7.2, "c", []), ("91", 8.2, 9.2, "c", []), ("91", 9.8, 10.8, "c", []), ("91", 11.2, 12.2, "c", []),
       ("91", 13.4, 16.6, "bof", [(64.40, 67.70, 0.2)]),                                    # non, rien, moi je suis dégoûtée
       ("91", 16.8, 20.9, "fin", [(70.20, 72.90, 0.1)])]                                    # bon, dites-moi… en commentaire…
SHOTS, CROPS, STICKERS, FLASHES, NEON, VOICE_PIECES, DRIFT = [], {}, [], [], [], [], []
t = 0.0
for k, (r, a, b, role, vp) in enumerate(SEQ):
    d = b - a; SHOTS.append((R[r], a, b))
    CROPS[k] = (.50, .56, 1.15) if role in ("c", "holo", "hook") else (.50, .50, 1.05)
    for va, vb, o in vp:                          # jamais deux phrases l'une sur l'autre : au plus tôt 0,2 s après la précédente
        pos = max(t + o, (VOICE_PIECES[-1][2] + VOICE_PIECES[-1][1] - VOICE_PIECES[-1][0] + 0.2) if VOICE_PIECES else 0)
        VOICE_PIECES.append((va, vb, pos)); DRIFT.append((k, round(pos - t - o, 2)))
    if role == "hook": NEON.append((0.05, d, ["opening"], 330, 140)); FLASHES.append(0.02)
    elif role == "intro": STICKERS.append((t + 0.1, t + d, "Aura Seeker", 330, 330, -6))
    elif role in ("b1", "b2", "b3"): STICKERS.append((t + 0.1, t + d, f"booster {role[1]}/3", 300, 330, -6))
    elif role == "holo": STICKERS.append((t + 0.3, t + d, "petit holo !", 760, 420, 6))
    elif role == "fin": STICKERS.append((t + 0.1, t + d + 1.5, "ta préférée ?", 540, 330, -4))
    t += d
FLASHES.append(sum(b - a for _, a, b, *_ in SEQ[:18]) + 0.05)      # flash sur le holo
TAIL = 2.0
SUBSCRIBE = t - 1.8

# sous-titres mot par mot (mots de sa voix, recalés sur la vidéo ; fragments « J » + « 'ai » recollés)
_W = json.load(open(f"{OM}/mots_v62.json"))
_FIX = {"Une": "Un", "holo,": "holo !"}
def _words():
    ws = []
    for w, a, b in _W:
        if ws and (w[0] in "'-" or w == "!"): ws[-1][0] += ("" if w[0] in "'-" else " ") + w; continue
        ws.append([_FIX.get(w, w), a, b])
    return ws
EXTRA_CAPS = []
for va, vb, pos in VOICE_PIECES:
    piece = [(pos + (a - va), w) for w, a, b in _words() if va - 0.05 <= a < vb]
    for i in range(0, len(piece), 3):            # groupes de 3 mots
        grp = piece[i:i + 3]; end = piece[i + 3][0] if i + 3 < len(piece) else pos + (vb - va) + 0.2
        EXTRA_CAPS.append((grp[0][0], end, grp))
KEY = {"Aura", "Seeker,", "Méga-Lucario.", "Lucario,", "holo", "holo !", "dégoûtée.", "commentaire,", "deuxième,", "dernière,"}
