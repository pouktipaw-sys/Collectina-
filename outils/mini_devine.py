"""Miniature « Devine la carte » : 3 slabs floutés (ses photos, montage/devine/cartes), un « ? » géant, DA rose, angle « spécial pros »."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
from collectina import style as st
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "montage"); C = f"{R}/devine/cartes"; W, H = 1080, 1920
OUT = f"{R}/miniature_devine_la_carte.jpg"
bg = Image.open(f"{C}/xerneas.jpg").convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(40))
bg = Image.blend(bg, Image.new("RGB", (W, H), (255, 150, 210)), 0.72).convert("RGBA")
def slab(name, w, blur):
    im = Image.open(f"{C}/{name}.jpg").convert("RGB"); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 26, fill=255)
    pad = 18; out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([0, 0, out.width - 1, out.height - 1], 38, fill=(255, 255, 255, 255)); out.paste(im, (pad, pad), m)
    sh = Image.new("RGBA", (out.width + 80, out.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([40, 58, 40 + out.width, 58 + out.height], 38, fill=(120, 20, 80, 130))
    sh = sh.filter(ImageFilter.GaussianBlur(22)); sh.alpha_composite(out, (40, 40)); return sh
st.paste_c(bg, slab("groudon", 360, 9), 235, 1170, angle=11)
st.paste_c(bg, slab("givrali", 360, 9), 845, 1170, angle=-11)
st.paste_c(bg, slab("xerneas", 500, 12), 540, 1110, angle=0)
q = st.text_img("?", st.luck(430), (255, 255, 255), stroke=16, stroke_fill=st.HOT, shadow=(10, 14, (120, 20, 80, 160), 10), extrude=(st.PURPLE, 16))
st.paste_c(bg, q, 540, 1090, angle=-6)
t1 = st.text_img("DEVINE", st.luck(185), (255, 255, 255), stroke=12, stroke_fill=st.HOT, shadow=(8, 12, (120, 20, 80, 150), 8), extrude=(st.PURPLE, 12))
t2 = st.text_img("LA CARTE", st.luck(165), (255, 255, 255), stroke=12, stroke_fill=st.HOT, shadow=(8, 12, (120, 20, 80, 150), 8), extrude=(st.PURPLE, 12))
st.paste_c(bg, t1, 540, 215, angle=-3); st.paste_c(bg, t2, 540, 395, angle=-3)
st.paste_c(bg, st.sticker_img("spécial pros"), 790, 545, angle=6)
st.paste_c(bg, st.neon_img("t'en trouves combien sur 6 ?", 66), 540, 1700, angle=-3)
st.paste_c(bg, st.heart(70, st.PINK, (255, 255, 255), 7), 150, 540, angle=-14)
bg.alpha_composite(st.FRAME)
bg.convert("RGB").save(OUT, quality=95); print(OUT)
