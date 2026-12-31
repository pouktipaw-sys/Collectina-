# Plan « Opening dynamique » (31/12) : 3 boosters japonais « Aura Seeker » (MEGA M7) ouverts sur le tapis. Rushs IMG_1890 et 1891.
# Le son des rushs n'est PAS utilisé (une autre voix la guide derrière).
# v4 : montage FLUIDE (pas de hook répété, pas d'autres mains, pas de carte en double).
# v5 : SA voix des vocaux 63 + 64 (règle : toujours la DERNIÈRE prise quand elle répète, jamais un mot coupé) + la fin
# « dites-moi… en commentaire » de l'ancien vocal 62. Morceaux nettoyés et mis à niveau dans montage/opening_mega/voix_v4.wav
# (liste : voix_v4.json) ; « bof » et « allez » de l'ancien vocal 62 comblent les blancs (sa règle). Chaque partie de la vidéo s'allonge si sa voix est plus longue : jamais de blanc ni de parole coupée.
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
U = "/root/.claude/uploads/a5ee1608-dc7c-5727-bbc8-9d237feaef99"
R = {"90": f"{U}/d4277a00-IMG_1890.mp4", "91": f"{U}/226683a8-IMG_1891.mp4"}
OM = f"{REPO}/montage/opening_mega"
MUSIC = os.environ.get("OPENING_MUSIC", f"{REPO}/montage/musiques/c_sweet_you.mp3"); MUSIC_VOL = 0.30
VOICE = f"{OM}/voix_v4.wav"
VX = {d["cle"]: d for d in json.load(open(f"{OM}/voix_v4.json"))}

# parties : (rôle, [(rush, début, fin)], [morceaux de voix], attente avant la 1re phrase, fin max du dernier plan)
PARTS = [("intro", [("90", 0.5, 5.4)], ["intro", "lucario"], 0.2, 12.0),
         ("b1", [("90", 21.0, 23.2), ("90", 26.6, 27.6)], ["b1"], 0.3, 28.0),
         ("c", [("90", 38.6, 39.5), ("90", 41.2, 42.6), ("90", 45.6, 46.5), ("90", 48.0, 48.9), ("90", 50.2, 51.0)], ["bof", "mignonne", "doucement", "espoir"], 0.2, 51.6),
         ("b2", [("90", 59.0, 61.2), ("90", 68.0, 69.2)], ["b2a", "b2b", "allez62"], 0.4, 69.6),
         ("c", [("90", 74.8, 76.0), ("90", 78.5, 79.6), ("90", 83.0, 84.0), ("90", 85.0, 86.0)], ["nonnon"], 0.5, 86.3),
         ("holo", [("90", 86.6, 89.8)], ["holo"], 0.1, 89.8),
         ("b3", [("90", 90.2, 95.0), ("91", 0.6, 2.0)], ["b3", "stp"], 0.2, 3.0),
         ("c", [("91", 4.2, 5.2), ("91", 8.2, 9.2), ("91", 9.8, 10.8), ("91", 11.2, 12.6)], ["rien", "degoutee"], 0.1, 13.2),
         ("fin", [], ["com"], 0.2, 0)]
GAP = {"b2b": 0.05, "allez62": 0.6}                        # « La deuxième, » + « je la sens mieux celle-là. » : une seule phrase
SHOTS, CROPS, STICKERS, FLASHES, NEON, VOICE_PIECES, EXTRA_CAPS = [], {}, [], [], [], [], []
KEY = {"Aura", "Seeker,", "Méga-Lucario,", "Lucario,", "holo,", "dégoûtée.", "commentaire.", "deuxième,", "dernier"}
t = 0.0; cur = 0.0
for role, shots, voix, lead, maxend in PARTS:
    t0 = t; d = sum(b - a for _, a, b in shots)
    vc = max(t0 + lead, cur)
    plan = []
    for k in voix:
        x = VX[k]; vc = max(vc, cur + GAP.get(k, 0.15)) if plan else vc
        plan.append((x["pos"], x["pos"] + x["dur"], vc)); cur = vc + x["dur"]; vc = cur
    need = cur + 0.25 - t0
    if shots and need > d and role not in ("holo",):        # la partie s'allonge (dernier plan) pour ne pas couper sa phrase
        r, a, b = shots[-1]; shots[-1] = (r, a, min(maxend, b + need - d)); d = sum(b - a for _, a, b in shots)
    for r, a, b in shots:
        i = len(SHOTS); SHOTS.append((R[r], a, b))
        CROPS[i] = (.50, .56, 1.15) if role in ("c", "holo") else (.50, .50, 1.05)
    VOICE_PIECES += plan
    for (va, vb, at), k in zip(plan, voix):               # sous-titres : mots répartis sur la durée de la phrase, par groupes de 3
        ws = VX[k]["texte"].split(); L = sum(len(w) + 2 for w in ws); acc = 0; timed = []
        for w in ws: timed.append((at + 0.05 + (vb - va - 0.15) * acc / L, w)); acc += len(w) + 2
        for g in range(0, len(timed), 3):
            grp = timed[g:g + 3]; end = timed[g + 3][0] if g + 3 < len(timed) else at + (vb - va)
            EXTRA_CAPS.append((grp[0][0], end, grp))
    if role == "intro": NEON.append((0.05, 2.4, ["opening"], 330, 140)); STICKERS.append((0.4, d, "Aura Seeker", 330, 330, -6))
    elif role in ("b1", "b2", "b3"): STICKERS.append((t0 + 0.1, t0 + d, f"booster {role[1]}/3", 300, 330, -6))
    elif role == "holo": FLASHES.append(t0 + 0.05); STICKERS.append((t0 + 0.3, t0 + d, "petit holo !", 760, 420, 6))
    t += d
END = t
TAIL = max(2.4, cur + 0.6 - END)
STICKERS.append((END - 0.8, END + TAIL, "ta préférée ?", 540, 330, -4))
SUBSCRIBE = END + 0.2
