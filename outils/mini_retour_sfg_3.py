"""Miniature « retour de colis SFG n°3 » : ses 3 slabs (images du rush 1224, montage/retour_sfg_3), Flambino 10 au centre, DA rose."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
from collectina import style as st
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "montage"); C = f"{R}/retour_sfg_3"; W, H = 1080, 1920
OUT = f"{R}/miniature_retour_sfg_3.jpg"
bg = Image.open(f"{C}/flambino.jpg").convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(40))
bg = Image.blend(bg, Image.new("RGB", (W, H), (255, 150, 210)), 0.70).convert("RGBA")
def slab(name, w):
    im = Image.open(f"{C}/{name}.jpg").convert("RGB"); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 26, fill=255)
    pad = 16; out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([0, 0, out.width - 1, out.height - 1], 38, fill=(255, 255, 255, 255)); out.paste(im, (pad, pad), m)
    sh = Image.new("RGBA", (out.width + 80, out.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([40, 58, 40 + out.width, 58 + out.height], 38, fill=(120, 20, 80, 130))
    sh = sh.filter(ImageFilter.GaussianBlur(22)); sh.alpha_composite(out, (40, 40)); return sh
st.paste_c(bg, slab("victini", 380), 215, 1150, angle=10)
st.paste_c(bg, slab("mewtwo", 380), 865, 1150, angle=-10)
st.paste_c(bg, slab("flambino", 500), 540, 1090, angle=0)
t1 = st.text_img("RETOUR", st.luck(180), (255, 255, 255), stroke=12, stroke_fill=st.HOT, shadow=(8, 12, (120, 20, 80, 150), 8), extrude=(st.PURPLE, 12))
t2 = st.text_img("SFG !", st.luck(190), (255, 255, 255), stroke=12, stroke_fill=st.HOT, shadow=(8, 12, (120, 20, 80, 150), 8), extrude=(st.PURPLE, 12))
st.paste_c(bg, t1, 540, 210, angle=-3); st.paste_c(bg, t2, 540, 395, angle=-3)
st.paste_c(bg, st.sticker_img("un 10 PARFAIT ?!"), 760, 560, angle=6)
st.paste_c(bg, st.neon_img("t'as une préférée ?", 70), 540, 1720, angle=-3)
st.paste_c(bg, st.heart(70, st.PINK, (255, 255, 255), 7), 170, 545, angle=-14)
bg.alpha_composite(st.FRAME)
bg.convert("RGB").save(OUT, quality=95); print(OUT)
