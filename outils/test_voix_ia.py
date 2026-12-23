"""Test vidéo rapide (23/12, à sa demande) : 3 cartes de sa collection, voix IA « Collectina », sous-titres mot par mot, DA rose."""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
from collectina import style as st
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "montage"); C = f"{R}/devine/cartes"
VOIX = f"{R}/test_voix/voix_collectina_v2.mp3"; TEMPO = 1.1; MUSIC = f"{R}/musique_elevenlabs.mp3"; OUT = f"{R}/test_voix/test_voix_collectina_v2.mp4"
# v2 : prise plus expressive (stabilité 0.28, style 0.45), accélérée x1.1
W, H, FPS, OFF = 1080, 1920, 30, 0.3; DUR = 8.73 / TEMPO + OFF + 0.9
WORDS = [(0, "Trois"), (.383, "cartes"), (.731, "de"), (.859, "ma"), (.998, "collection"), (1.753, "en"), (1.985, "dix"), (2.148, "secondes"),
         (2.786, "*Groudon"), (3.541, "*Xerneas"), (4.563, "Et"), (5.213, "*Givrali"), (5.909, "Alors,"), (6.339, "laquelle"), (6.629, "tu"),
         (6.745, "*préfères ?"), (7.488, "Dis-le"), (7.767, "moi"), (7.906, "en"), (8.011, "*commentaire")]
WORDS = [(a / TEMPO, w) for a, w in WORDS]
GROUPS = [range(0, 5), range(5, 8), range(8, 9), range(9, 10), range(10, 12), range(12, 16), range(16, 20)]
WORDS = [(a + OFF, w) for a, w in WORDS]
caps = []
for gi, g in enumerate(GROUPS):
    seg = [WORDS[k] for k in g]; a = seg[0][0] - 0.04
    b = WORDS[GROUPS[gi + 1][0]][0] - 0.04 if gi + 1 < len(GROUPS) else DUR
    caps.append((a, b, seg))
bg0 = Image.open(f"{C}/xerneas.jpg").convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(40))
BG = Image.blend(bg0, Image.new("RGB", (W, H), (255, 150, 210)), 0.72).convert("RGBA")
def slab(name, w):
    im = Image.open(f"{C}/{name}.jpg").convert("RGB"); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 26, fill=255)
    pad = 18; out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([0, 0, out.width - 1, out.height - 1], 38, fill=(255, 255, 255, 255)); out.paste(im, (pad, pad), m)
    sh = Image.new("RGBA", (out.width + 80, out.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([40, 58, 40 + out.width, 58 + out.height], 38, fill=(120, 20, 80, 130))
    sh = sh.filter(ImageFilter.GaussianBlur(22)); sh.alpha_composite(out, (40, 40)); return sh
NAMES = ["groudon", "xerneas", "givrali"]
BIG = {n: slab(n, 640) for n in NAMES}; SMALL = {n: slab(n, 360) for n in NAMES}
FAN = [("groudon", 235, 1000, 11), ("givrali", 845, 1000, -11), ("xerneas", 540, 950, 0)]
SOLO = [(2.786 / TEMPO + OFF, "groudon", "GROUDON"), (3.541 / TEMPO + OFF, "xerneas", "XERNEAS"), (4.563 / TEMPO + OFF, "givrali", "GIVRALI")]
T_FIN = 5.909 / TEMPO + OFF
title = st.text_img("MA COLLECTION", st.luck(120), (255, 255, 255), stroke=10, stroke_fill=st.HOT, shadow=(6, 10, (120, 20, 80, 150), 8), extrude=(st.PURPLE, 10))
neon = st.neon_img("laquelle tu préfères ?", 76); stick = st.sticker_img("en 10 secondes")
plates = {n: st.text_img(lab, st.luck(110), (255, 255, 255), stroke=10, stroke_fill=st.HOT, shadow=(6, 10, (120, 20, 80, 150), 8), extrude=(st.PURPLE, 10)) for _, n, lab in SOLO}
def fan(fr, t, t0):
    for k, (n, x, y, a) in enumerate(FAN):
        p = st.ease_out_back(st.clamp((t - t0 - 0.08 * k) / 0.35), 1.6)
        st.paste_c(fr, SMALL[n], x, y + (1 - p) * 300, scale=max(p, 0.01) * (1.12 if n == "xerneas" else 1.0), angle=a)
def frame(t):
    fr = BG.copy()
    solo = [s for s in SOLO if s[0] <= t < T_FIN]
    if t < SOLO[0][0]:
        fan(fr, t, 0.0)
        st.paste_c(fr, title, 540, 260, scale=st.ease_out_back(st.clamp(t / 0.3), 1.8), angle=-3)
        st.paste_c(fr, stick, 760, 400, scale=st.pop_in(t, 0.25), angle=6)
    elif solo:
        t0, n, _ = solo[-1]; p = st.ease_out_back(st.clamp((t - t0) / 0.28), 1.8)
        st.paste_c(fr, BIG[n], 540, 900, scale=0.75 + 0.25 * p + 0.02 * (t - t0), angle=(1 - p) * 8)
        st.paste_c(fr, plates[n], 540, 260, scale=st.ease_out_back(st.clamp((t - t0 - 0.05) / 0.25), 2.0), angle=-3)
    else:
        fan(fr, t, T_FIN)
        st.paste_c(fr, neon, 540, 260, scale=st.ease_out_back(st.clamp((t - T_FIN) / 0.3), 1.8), angle=-3)
        st.paste_c(fr, st.heart(70, st.PINK, (255, 255, 255), 7), 150, 420, scale=st.pop_in(t, T_FIN + 0.2), angle=-14)
    st.draw_caption(fr, t, caps, y=1620)
    fr.alpha_composite(st.FRAME); return fr.convert("RGB")
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-i", VOIX, "-stream_loop", "-1", "-i", MUSIC, "-filter_complex",
                      f"[1:a]atempo={TEMPO},adelay={int(OFF*1000)}:all=1,apad[v];[2:a]volume=0.22,afade=t=out:st={DUR-0.8}:d=0.8[m];[v][m]amix=2:duration=first:normalize=0,atrim=0:{DUR}[a]",
                      "-map", "0:v", "-map", "[a]", "-t", str(DUR), "-c:v", "libx264", "-crf", "20", "-preset", "fast", "-pix_fmt", "yuv420p",
                      "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)): p.stdin.write(frame(i / FPS).tobytes())
p.stdin.close(); p.wait(); print(OUT)
