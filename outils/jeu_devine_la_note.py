"""Jeu « 9 ou 9.5 ? Devine la note » (23/12) : ses 6 slabs SFG (photos montage/devine/cartes), note cachée sous un sticker rose,
compte à rebours tic-tac, révélation avec « ding ». Sans voix (texte + sous-titres), musique douce. Usage : python3 jeu_devine_la_note.py [--preview]"""
import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
from collectina import style as st
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "montage"); C = f"{R}/devine/cartes"
MUSIC = f"{R}/musique_elevenlabs.mp3"; PREVIEW = "--preview" in sys.argv
OUT = f"{R}/jeux/devine_la_note{'_apercu' if PREVIEW else ''}.mp4"; os.makedirs(f"{R}/jeux", exist_ok=True)
W, H, FPS, SR = 1080, 1920, 30, 44100
# (fichier, nom affiché, note, mention) : lus sur les étiquettes SFG
CARDS = [("grodoudou", "GRODOUDOU", "9", "N.MINT"), ("groudon", "GROUDON", "9.5", "MINT"), ("psykokwak", "PSYKOKWAK", "9", "N.MINT"),
         ("goupix", "GOUPIX", "9", "N.MINT"), ("xerneas", "XERNEAS", "9.5", "MINT"), ("givrali", "GIVRALI", "9.5", "MINT")]
HOOK, SEG, REVEAL, END = 2.6, 4.2, 2.7, 3.0          # révélation à 2.7 s dans chaque carte
DUR = HOOK + SEG * len(CARDS) + END
COVER = (0.705, 0.03, 0.99, 0.172)                  # zone de la note sur l'étiquette (fractions de la photo)
bg0 = Image.open(f"{C}/xerneas.jpg").convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(40))
BG = Image.blend(bg0, Image.new("RGB", (W, H), (255, 150, 210)), 0.72).convert("RGBA")
def slab(name, w, hide):
    im = Image.open(f"{C}/{name}.jpg").convert("RGB"); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    if hide:
        d = ImageDraw.Draw(im); x0, y0, x1, y1 = [int(v * (im.width if i % 2 == 0 else im.height)) for i, v in enumerate(COVER)]
        d.rounded_rectangle([x0, y0, x1, y1], radius=int(0.025 * w), fill=st.HOT, outline=(255, 255, 255), width=max(3, w // 110))
        q = st.text_img("?", st.luck(int((y1 - y0) * 0.8)), (255, 255, 255), stroke=max(2, w // 160), stroke_fill=st.PURPLE)
        im.paste(q, (int((x0 + x1 - q.width) / 2), int((y0 + y1 - q.height) / 2)), q)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 26, fill=255)
    pad = 18; out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([0, 0, out.width - 1, out.height - 1], 38, fill=(255, 255, 255, 255)); out.paste(im, (pad, pad), m)
    sh = Image.new("RGBA", (out.width + 80, out.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([40, 58, 40 + out.width, 58 + out.height], 38, fill=(120, 20, 80, 130))
    sh = sh.filter(ImageFilter.GaussianBlur(22)); sh.alpha_composite(out, (40, 40)); return sh
HID = {c[0]: slab(c[0], 660, True) for c in CARDS}; SHOW = {c[0]: slab(c[0], 660, False) for c in CARDS}
SMALL = {n: slab(n, 360, True) for n in ("groudon", "xerneas", "givrali")}
def big(txt, sz, col=(255, 255, 255)):
    return st.text_img(txt, st.luck(sz), col, stroke=10, stroke_fill=st.HOT, shadow=(6, 10, (120, 20, 80, 150), 8), extrude=(st.PURPLE, 10))
T_HOOK = big("9 OU 9.5 ?", 170); STK = st.sticker_img("devine la note"); NAMES = {c[0]: big(c[1], 100) for c in CARDS}
GRADE = {c[0]: big(c[2], 300) for c in CARDS}; MENT = {c[0]: st.sticker_img(c[3].lower()) for c in CARDS}
COUNT = {k: big(str(k), 150) for k in (1, 2, 3)}; NUM = {i: st.text_img(f"{i + 1}/6", st.luck(60), (255, 255, 255), stroke=6, stroke_fill=st.PURPLE) for i in range(6)}
Q = st.neon_img("t'as eu combien sur 6 ?", 72); ABO = st.sticker_img("abonne-toi"); TA = st.neon_img("ta réponse ?", 70)
def fan(fr, t, t0):
    for k, (n, x, y, a) in enumerate([("groudon", 235, 1020, 11), ("givrali", 845, 1020, -11), ("xerneas", 540, 970, 0)]):
        p = st.ease_out_back(st.clamp((t - t0 - 0.08 * k) / 0.35), 1.6)
        st.paste_c(fr, SMALL[n], x, y + (1 - p) * 300, scale=max(p, 0.01) * (1.12 if n == "xerneas" else 1.0), angle=a)
def frame(t):
    fr = BG.copy()
    if t < HOOK:
        fan(fr, t, 0.0)
        st.paste_c(fr, T_HOOK, 540, 270, scale=st.ease_out_back(st.clamp(t / 0.3), 1.8), angle=-3)
        st.paste_c(fr, STK, 760, 430, scale=st.pop_in(t, 0.3), angle=6)
    elif t < HOOK + SEG * len(CARDS):
        i = int((t - HOOK) // SEG); tl = t - HOOK - i * SEG; n = CARDS[i][0]
        p = st.ease_out_back(st.clamp(tl / 0.3), 1.8)
        rev = tl >= REVEAL
        im = SHOW[n] if rev else HID[n]
        sh = 0.0 if not rev else 6 * np.exp(-(tl - REVEAL) * 12) * np.sin((tl - REVEAL) * 60)   # petite secousse à la révélation
        st.paste_c(fr, im, 540 + sh, 1000, scale=0.8 + 0.2 * p, angle=(1 - p) * 8)
        st.paste_c(fr, NAMES[n], 540, 250, scale=st.pop_in(tl, 0.05, 0.25, 2.0), angle=-3)
        st.paste_c(fr, NUM[i], 930, 120)
        if not rev:
            k = 3 - int(max(0, tl - 0.5) // 0.733) if tl >= 0.5 else None
            if k and k >= 1:
                t0 = 0.5 + (3 - k) * 0.733
                st.paste_c(fr, COUNT[k], 540, 1690, scale=st.ease_out_back(st.clamp((tl - t0) / 0.2), 2.2))
            else:
                st.paste_c(fr, TA, 540, 1690, scale=st.pop_in(tl, 0.1))
        else:
            r = tl - REVEAL
            st.paste_c(fr, GRADE[n], 540, 1700, scale=st.ease_out_back(st.clamp(r / 0.3), 2.4), angle=-4)
            st.paste_c(fr, MENT[n], 800, 1560, scale=st.pop_in(r, 0.15), angle=8)
            st.flash_sparkles(fr, r, 0.0, 540, 1680)
    else:
        te = t - HOOK - SEG * len(CARDS)
        fan(fr, t, HOOK + SEG * len(CARDS))
        st.paste_c(fr, Q, 540, 270, scale=st.ease_out_back(st.clamp(te / 0.3), 1.8), angle=-3)
        st.paste_c(fr, ABO, 540, 1650, scale=st.pop_in(te, 0.5), angle=-5)
        st.paste_c(fr, st.heart(70, st.PINK, (255, 255, 255), 7), 150, 430, scale=st.pop_in(te, 0.3), angle=-14)
    fr.alpha_composite(st.FRAME); return fr.convert("RGB")
# ---- son : tic-tac du compte à rebours + « ding » de révélation, sur la musique douce
def tick(f, d=0.045, v=0.5):
    x = np.arange(int(d * SR)) / SR; return (v * np.sin(2 * np.pi * f * x) * np.exp(-x * 90)).astype(np.float32)
def ding():
    x = np.arange(int(1.2 * SR)) / SR
    return (0.35 * (np.sin(2 * np.pi * 1318 * x) + 0.5 * np.sin(2 * np.pi * 1976 * x) + 0.3 * np.sin(2 * np.pi * 2637 * x)) * np.exp(-x * 4)).astype(np.float32)
def whoosh():
    n = int(0.25 * SR); x = np.random.default_rng(1).standard_normal(n).astype(np.float32)
    x = np.convolve(x, np.ones(30) / 30, "same"); return (0.25 * x * np.sin(np.linspace(0, np.pi, n))).astype(np.float32)
sfx = np.zeros(int((DUR + 1.5) * SR), np.float32)
def put(t, s): a = int(t * SR); sfx[a:a + len(s)] += s[:len(sfx) - a]
for i in range(len(CARDS)):
    t0 = HOOK + i * SEG; put(t0, whoosh())
    for k in range(3): put(t0 + 0.5 + k * 0.733, tick(1800 if k % 2 == 0 else 1300)); put(t0 + 0.5 + k * 0.733 + 0.366, tick(1300 if k % 2 == 0 else 1800, v=0.35))
    put(t0 + REVEAL, ding())
put(HOOK + SEG * len(CARDS), whoosh())
raw = f"/tmp/claude-0/s/705508405350/scratchpad/note_sfx.f32"; sfx.tofile(raw)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", raw, "-stream_loop", "-1", "-i", MUSIC, "-filter_complex",
                      f"[2:a]volume=0.35,afade=t=out:st={DUR - 1}:d=1[m];[1:a][m]amix=2:duration=first:normalize=0,atrim=0:{DUR}[a]",
                      "-map", "0:v", "-map", "[a]", "-t", str(DUR), "-c:v", "libx264", "-crf", "28" if PREVIEW else "18", "-preset", "veryfast" if PREVIEW else "slow",
                      "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)): p.stdin.write(frame(i / FPS).tobytes())
p.stdin.close(); p.wait(); print(OUT, round(DUR, 2))
