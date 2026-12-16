# Cover verticale Collectina (1080x1920) : vraie image des 3 cartes + éléments maison
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edit as E
from PIL import Image, ImageDraw, ImageFilter
S = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
bg = Image.open(f"{S}/rec/cover_bg.png").convert("RGBA")
# léger voile rose en haut et en bas pour la lisibilité des textes (pas derrière les cartes)
veil = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(veil)
for y in range(H):
    a = 0
    if y < 560: a = int(150 * (1 - y / 560) ** 1.4)
    if y > 1400: a = int(170 * ((y - 1400) / 520) ** 1.2)
    if a: d.line((0, y, W, y), fill=(255, 150, 215, a))
im = Image.alpha_composite(bg, veil)
# logo en haut
# titre néon « GOLDEN MUSEUM » (le même que dans la vidéo) + « de collectina »
E.paste_c(im, E.neon_img("GOLDEN", 165), W / 2, 215)
E.paste_c(im, E.neon_img("MUSEUM", 165), W / 2, 395)
de = E.text_img("de", E.fred(56, 700), (255, 255, 255), stroke=4, stroke_fill=(255, 90, 200))
lg = E.logo_img(); sc = 0.62
tot = de.width + 14 + lg.width * sc
E.paste_c(im, de, W / 2 - tot / 2 + de.width / 2, 548)
E.paste_c(im, lg, W / 2 - tot / 2 + de.width + 14 + lg.width * sc / 2, 545, scale=sc)
# numéros des candidates sur chaque carte
for n, (x, y) in enumerate([(205, 1390), (540, 1390), (870, 1390)], 1):
    E.paste_c(im, E.badge_img(str(n), "CANDIDATE"), x, y, scale=0.62)
# titre
t1 = E.text_img("QUI SERA", E.luck(150), E.CREAM, stroke=10, stroke_fill=E.PURPLE, extrude=(E.YEL, 12))
t2 = E.text_img("L'ÉLUE ?", E.luck(170), E.CREAM, stroke=10, stroke_fill=E.PURPLE, extrude=(E.YEL, 12))
E.paste_c(im, t1, W / 2, 1530, angle=-2)
E.paste_c(im, t2, W / 2, 1680, angle=-2)
E.paste_c(im, E.sticker_img("vote en commentaire !"), 560, 1820, angle=-4, scale=0.85)
im.alpha_composite(E.FRAME)
out = sys.argv[1] if len(sys.argv) > 1 else f"{S}/build/cover.png"
im.convert("RGB").save(out, quality=95)
print("ok", out)
