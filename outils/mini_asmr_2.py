"""Miniature « Déballage ASMR n°2 » (24/12) : Évoli au centre, Oratoria et Brindibou derrière (images des rushs, montage/asmr_deballage_2)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from collectina import style as st
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "montage"); C = f"{R}/asmr_deballage_2"; W, H = 1080, 1920
bg = Image.open(f"{C}/evoli.jpg").convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(30))
bg = Image.blend(bg, Image.new("RGB", (W, H), (235, 120, 190)), 0.55).convert("RGBA")
def slab(name, w, bright=1.0):
    im = Image.open(f"{C}/{name}.jpg").convert("RGB"); im = ImageEnhance.Brightness(im).enhance(bright)
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 34, fill=255)
    pad = 26; out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([0, 0, out.width - 1, out.height - 1], 46, fill=(255, 255, 255, 255)); out.paste(im, (pad, pad), m)
    sh = Image.new("RGBA", (out.width + 80, out.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([40, 58, 40 + out.width, 58 + out.height], 46, fill=(120, 20, 80, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(22)); sh.alpha_composite(out, (40, 40)); return sh
st.paste_c(bg, slab("oratoria", 400, 0.88), 280, 1140, angle=9)
st.paste_c(bg, slab("brindibou", 400), 800, 1140, angle=-9)
st.paste_c(bg, slab("evoli", 560), 540, 1060)
t1 = st.text_img("UNBOXING", st.luck(170), (255, 255, 255), stroke=12, stroke_fill=st.HOT, shadow=(8, 12, (120, 20, 80, 150), 8), extrude=(st.PURPLE, 12))
st.paste_c(bg, t1, 540, 250, angle=-3)
st.paste_c(bg, st.neon_img("ASMR", 190), 540, 430, angle=-3)
st.paste_c(bg, st.sticker_img("4 cartes gradées"), 300, 1720, angle=-6)
st.paste_c(bg, st.badge_img("9.5", "MINT"), 860, 600, scale=1.5)
st.paste_c(bg, st.heart(90, st.PINK, (255, 255, 255), 8), 830, 1730, angle=12)
st.paste_c(bg, st.heart(60, st.HOT, (255, 255, 255), 6), 170, 560, angle=-15)
bg.alpha_composite(st.FRAME)
OUT = f"{R}/miniature_asmr_deballage_2.jpg"; bg.convert("RGB").save(OUT, quality=95); print(OUT)
