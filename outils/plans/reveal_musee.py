# Plan « reveal de l'élue du Golden Museum » (rush IMG_1699, voix POUK clonée)
# Les chemins pointent vers les fichiers de la session du 17/12 : à adapter si besoin.
import os
from collectina.montage import cut_times
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
RUSH = os.environ.get("RUSH_1699", "/root/.claude/uploads/8d9e1ea8-27bc-5369-a5ef-317c6ae30100/4ce1a68b-IMG_1699.mp4")

SHOTS = [(RUSH, 8.00, 14.017),     # les 3 candidates, la main arrive et couvre tout
         (RUSH, 14.017, 15.60),    # sous la transition (caché)
         (RUSH, 39.583, 43.40)]    # il ne reste que l'élue, la Nymphali VMAX
(_, C1, C2), _ = cut_times(SHOTS)
DUR = 12.4
TRANSITIONS = [(C1 - 0.15, C2 + 0.15, ["ET L'ÉLUE", "EST…"])]

VOICE = f"{REPO}/montage/magie/voix_reveal_musee.mp3"
VOICE_PIECES = [(0.00, 3.10, 0.30), (3.15, 4.22, 4.30), (4.24, 4.95, C1 - 0.42), (5.00, 5.95, C1 + 0.30),
                (5.97, 7.45, C2 + 0.15), (7.55, 10.03, C2 + 1.80)]
WORDS = [("Trois", 0), ("Nymphali…", .36), ("mais", 1.138), ("une", 1.358), ("seule", 1.556), ("va", 1.765), ("entrer", 1.858), ("au", 2.148),
         ("Golden", 2.276), ("Museum.", 2.589), ("Regardez", 3.204), ("bien", 3.599), ("ma", 3.773), ("main…", 3.901), ("Et", 4.272), ("hop !", 4.54),
         ("Et", 5.027), ("l'élue", 5.19), ("est…", 5.55), ("la", 6.002), ("Nymphali", 6.188), ("VMAX !", 6.757), ("Bienvenue", 7.593), ("au", 8.057),
         ("musée.", 8.185), ("Abonnez-vous", 8.661), ("pour", 9.195), ("la", 9.334), ("suite !", 9.439)]
GROUPS = [["Trois", "Nymphali…"], ["mais", "une", "seule"], ["va", "entrer", "au"], ["Golden", "Museum."], ["Regardez", "bien", "ma", "main…"],
          ["Et", "hop !"], ["Et", "l'élue", "est…"], ["la", "Nymphali", "VMAX !"], ["Bienvenue", "au", "musée."], ["Abonnez-vous"], ["pour", "la", "suite !"]]
KEY = {"Nymphali…", "seule", "Golden", "Museum.", "main…", "hop !", "l'élue", "VMAX !", "musée.", "Abonnez-vous", "suite !"}

STICKERS = [(0.25, 4.2, "qui entre au musée ?", 540, 300, -4), (4.25, C1 - 0.1, "regarde bien !", 540, 330, 4), (C2 + 0.15, DUR, "l'élue !", 540, 330, -4)]
NUMS = [(0.9, C1, "1", 330, 560), (1.05, C1, "2", 560, 1000), (1.2, C1, "3", 330, 1450)]
BADGES = [(C2 + 0.9, DUR, "9", "N-MINT", 860, 1230)]
PLATES = [(C2 + 0.8, DUR - 1.4, "Nymphali VMAX", "entre au Golden Museum")]
SUBSCRIBE = DUR - 1.3
MUSIC = f"{REPO}/montage/musique_douce.mp3"
