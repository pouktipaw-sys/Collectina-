"""Miniature du jeu de mémoire (28/12), même DA que la vidéo (style Devine la carte) → montage/miniature_jeu_memoire.jpg (1080x1920)."""
import sys, math
sys.argv = [sys.argv[0], "--still", "0"]   # import du jeu sans rendu
import jeu_memoire_devine as J
from PIL import Image
col = J.COLORS[0]
fr = Image.new("RGBA", (J.W, J.H), col + (255,)); J.ribbons(fr, col, 1.3); J.draw_doodles(fr, J.LAYOUTS[0], 1.3, 3.0)
K = J.K
# grille : 3 slabs visibles, 3 cartes mystère (une en train de se retourner)
face = {"magicarpe": 1.0, "goupix": 0.0, "karaclee": 1.0, "xerneas": 0.0, "tiplouf": 1.0, "groudon": 0.32}
for k, n in enumerate(J.GRID):
    x, y = J.POS[k]
    J.flip_place(fr, J.SH[n], J.SH_MYST, x, y + 120 * K, J.GS * 1.08, face[n], [-4, 3, -2, 3, -3, 5][k])
J.tag(fr, "TESTE TA MÉMOIRE", J.W / 2, int(250 * K), 108, 1.0, -3)
J.tag(fr, "6 CARTES · 5 SECONDES", J.W / 2, int(430 * K), 62, 1.0, 3)
J.tag(fr, "T'AS COMBIEN ?", J.W / 2, int(1640 * K), 120, 1.0, -3)
fr.convert("RGB").save(f"{J.ROOT}/miniature_jeu_memoire.jpg", quality=93)
print("ok", fr.size)
