import sys; sys.path.insert(0, "/home/user/Collectina-/outils")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from collectina import style as st
S = "/tmp/claude-0/s/705508405350/scratchpad/mini"; W, H = 1080, 1920
# fond : Manaphy flouté + voile rose
bg = Image.open(f"{S}/Manaphy_1.png").convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(28))
bg = Image.blend(bg, Image.new("RGB", (W, H), (255, 150, 210)), 0.55).convert("RGBA")
def slab(name, box=(0.10, 0.17, 0.90, 0.92), w=520):
    im = Image.open(f"{S}/{name}.png").convert("RGB"); iw, ih = im.size
    im = im.crop((int(box[0] * iw), int(box[1] * ih), int(box[2] * iw), int(box[3] * ih)))
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 34, fill=255)
    pad = 26; out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([0, 0, out.width - 1, out.height - 1], 46, fill=(255, 255, 255, 255))
    out.paste(im, (pad, pad), m)
    sh = Image.new("RGBA", (out.width + 80, out.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([40, 58, 40 + out.width, 58 + out.height], 46, fill=(120, 20, 80, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(22)); sh.alpha_composite(out, (40, 40)); return sh
st.paste_c(bg, slab("Givrali_1", w=400), 300, 1140, angle=9)
st.paste_c(bg, slab("Wailord_2", w=400), 780, 1140, angle=-9)
st.paste_c(bg, slab("Manaphy_1", w=560), 540, 1060)
# titre
t1 = st.text_img("UNBOXING", st.luck(170), (255, 255, 255), stroke=12, stroke_fill=st.HOT, shadow=(8, 12, (120, 20, 80, 150), 8), extrude=(st.PURPLE, 12))
st.paste_c(bg, t1, 540, 250, angle=-3)
st.paste_c(bg, st.neon_img("ASMR", 190), 540, 430, angle=-3)
st.paste_c(bg, st.sticker_img("5 cartes gradées"), 300, 1700, angle=-6)
st.paste_c(bg, st.badge_img("9.5", "MINT"), 860, 600, scale=1.5)
st.paste_c(bg, st.heart(90, st.PINK, (255, 255, 255), 8), 830, 1720, angle=12)
st.paste_c(bg, st.heart(60, st.HOT, (255, 255, 255), 6), 170, 560, angle=-15)
bg.alpha_composite(st.FRAME)
bg.convert("RGB").save("/home/user/Collectina-/montage/miniature_asmr_deballage.jpg", quality=95)
