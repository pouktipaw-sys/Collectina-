# Cover TikTok : tout le contenu dans la zone visible de la grille (3:4 centrée, y 240 à 1680)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edit as E
from PIL import Image, ImageDraw
S = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
im = Image.open(f"{S}/rec/cover_bg.png").convert("RGBA")
veil = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(veil)
for y in range(H):
    a = 0
    if y < 620: a = int(160 * (1 - y / 620) ** 1.1)
    if y > 1380: a = int(175 * min(1, (y - 1380) / 300) ** 1.1)
    if a: d.line((0, y, W, y), fill=(255, 150, 215, a))
im = Image.alpha_composite(im, veil)
E.paste_c(im, E.neon_img("GOLDEN MUSEUM", 112), W / 2, 365)
de = E.text_img("de", E.fred(50, 700), (255, 255, 255), stroke=4, stroke_fill=(255, 90, 200))
lg = E.logo_img(); sc = 0.55; tot = de.width + 12 + lg.width * sc
E.paste_c(im, de, W / 2 - tot / 2 + de.width / 2, 508)
E.paste_c(im, lg, W / 2 - tot / 2 + de.width + 12 + lg.width * sc / 2, 505, scale=sc)
for n, x in enumerate([205, 540, 870], 1):
    E.paste_c(im, E.badge_img(str(n), "CANDIDATE"), x, 1385, scale=0.58)
t = E.text_img("QUI SERA L'ÉLUE ?", E.luck(108), E.CREAM, stroke=9, stroke_fill=E.PURPLE, extrude=(E.YEL, 10))
E.paste_c(im, t, W / 2, 1505, angle=-2, scale=min(1, 990 / t.width))
E.paste_c(im, E.sticker_img("vote en commentaire !"), 545, 1612, angle=-3, scale=0.78)
im.alpha_composite(E.FRAME)
out = sys.argv[1]
im.convert("RGB").save(out, quality=90)
print("ok", out, os.path.getsize(out))
