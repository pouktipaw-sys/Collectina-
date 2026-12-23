"""Miniature Golden Museum semaine 2 : les 3 candidates en éventail, DA rose. Images : plans du montage (plans/golden_museum_2.py)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
from collectina import style as st
S = os.environ.get("MINI_SRC", "/tmp/claude-0/s/705508405350/scratchpad/minigm"); W, H = 1080, 1920
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "montage", "miniature_golden_museum_2.jpg")
bg = Image.open(f"{S}/melo_1.png").convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(30))
bg = Image.blend(bg, Image.new("RGB", (W, H), (255, 150, 210)), 0.55).convert("RGBA")
def slab(name, box, w):
    im = Image.open(f"{S}/{name}.png").convert("RGB"); iw, ih = im.size
    im = im.crop((int(box[0] * iw), int(box[1] * ih), int(box[2] * iw), int(box[3] * ih)))
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 30, fill=255)
    pad = 22; out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([0, 0, out.width - 1, out.height - 1], 42, fill=(255, 255, 255, 255)); out.paste(im, (pad, pad), m)
    sh = Image.new("RGBA", (out.width + 80, out.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([40, 58, 40 + out.width, 58 + out.height], 42, fill=(120, 20, 80, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(22)); sh.alpha_composite(out, (40, 40)); return sh
CARDS = [("forge_0", (0.20, 0.09, 0.88, 0.72), "9.5", "MINT"), ("melo_1", (0.27, 0.0, 0.92, 0.63), "9", "N-MINT"),
         ("meta_2", (0.25, 0.09, 0.94, 0.71), "9.5", "MINT")]
POS = [(285, 1170, 9, 360), (540, 1070, 0, 450), (795, 1170, -9, 360)]   # Forgerette à gauche, Mélofée au centre (devant), Métalosse à droite
for i in (0, 2, 1):
    name, box, note, lab = CARDS[i]; x, y, a, w = POS[i]
    st.paste_c(bg, slab(name, box, w), x, y, angle=a)
for num, (x, y) in [("2", (150, 840)), ("1", (540, 640)), ("3", (930, 840))]:   # numéros = ordre de la vidéo
    st.paste_c(bg, st.badge_img(num, "candidate"), x, y, scale=1.0)
t1 = st.text_img("GOLDEN", st.luck(180), (255, 255, 255), stroke=12, stroke_fill=st.HOT, shadow=(8, 12, (120, 20, 80, 150), 8), extrude=(st.PURPLE, 12))
t2 = st.text_img("MUSEUM", st.luck(180), (255, 255, 255), stroke=12, stroke_fill=st.HOT, shadow=(8, 12, (120, 20, 80, 150), 8), extrude=(st.PURPLE, 12))
st.paste_c(bg, t1, 540, 210, angle=-3); st.paste_c(bg, t2, 540, 390, angle=-3)
st.paste_c(bg, st.sticker_img("semaine 2"), 800, 530, angle=6)
st.paste_c(bg, st.neon_img("laquelle tu choisis ?", 76), 540, 1700, angle=-3)
st.paste_c(bg, st.heart(70, st.PINK, (255, 255, 255), 7), 150, 520, angle=-14)
bg.alpha_composite(st.FRAME)
bg.convert("RGB").save(OUT, quality=95); print(OUT)
