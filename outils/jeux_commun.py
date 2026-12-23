"""Base commune des jeux Collectina (23/12) : fond rose flouté, slabs (ses photos montage/devine/cartes), titres, bruitages, rendu ffmpeg."""
import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
from collectina import style as st
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "montage"); C = os.environ.get("CARTES_DIR", f"{R}/devine/cartes")   # dossier des photos de slabs
MUSIC = f"{R}/musique_elevenlabs.mp3"; W, H, FPS, SR = 1080, 1920, 30, 44100
PREVIEW = "--preview" in sys.argv
# (fichier, nom affiché, note, mention, année, légendaire) : lus sur les étiquettes SFG
INFO = {"grodoudou": ("GRODOUDOU", "9", "N.MINT", 2025, False), "groudon": ("GROUDON", "9.5", "MINT", 2026, True),
        "psykokwak": ("PSYKOKWAK", "9", "N.MINT", None, False), "goupix": ("GOUPIX", "9", "N.MINT", 2025, False),
        "xerneas": ("XERNEAS", "9.5", "MINT", 2026, True), "givrali": ("GIVRALI", "9.5", "MINT", 2021, False)}
bg0 = Image.open(f"{C}/{os.environ.get('FOND', 'xerneas')}.jpg")   # fond flouté : une carte du jeu
bg0 = bg0.convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(40))
BG = Image.blend(bg0, Image.new("RGB", (W, H), (255, 150, 210)), 0.72).convert("RGBA")
def slab(name, w, dim=0.0, glow=False):
    im = Image.open(f"{C}/{name}.jpg").convert("RGB"); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    if dim: im = Image.blend(im, Image.new("RGB", im.size, (60, 30, 60)), dim)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 22, fill=255)
    pad = max(10, w // 30); out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([0, 0, out.width - 1, out.height - 1], 34, fill=st.HOT + (255,) if glow else (255, 255, 255, 255))
    out.paste(im, (pad, pad), m)
    g = 40; sh = Image.new("RGBA", (out.width + 2 * g, out.height + 2 * g), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([g, g + 18, g + out.width, g + 18 + out.height], 34, fill=(255, 80, 190, 230) if glow else (120, 20, 80, 130))
    sh = sh.filter(ImageFilter.GaussianBlur(26 if glow else 20)); sh.alpha_composite(out, (g, g)); return sh
def blank(w, h_ratio=1.79):
    """Emplacement vide « ? » de la taille d'un slab."""
    pad = max(10, w // 30); bw, bh = w + 2 * pad, int(w * h_ratio) + 2 * pad
    im = Image.new("RGBA", (bw + 80, bh + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 40, 40 + bw, 40 + bh], 34, fill=(255, 255, 255, 90), outline=(255, 255, 255, 230), width=6)
    q = st.text_img("?", st.luck(int(w * 0.6)), (255, 255, 255), stroke=8, stroke_fill=st.HOT); im.alpha_composite(q, (40 + (bw - q.width) // 2, 40 + (bh - q.height) // 2))
    return im
def big(txt, sz, col=(255, 255, 255)):
    return st.text_img(txt, st.luck(sz), col, stroke=10, stroke_fill=st.HOT, shadow=(6, 10, (120, 20, 80, 150), 8), extrude=(st.PURPLE, 10))
def small(txt, sz=60): return st.text_img(txt, st.luck(sz), (255, 255, 255), stroke=6, stroke_fill=st.PURPLE)
COUNT = {k: big(str(k), 150) for k in (1, 2, 3)}
def countdown(fr, tl, t0, step=0.7, y=1760):
    """Compte 3-2-1 à partir de t0 (renvoie True tant qu'il tourne)."""
    if not (t0 <= tl < t0 + 3 * step): return False
    k = 3 - int((tl - t0) // step); a = t0 + (3 - k) * step
    st.paste_c(fr, COUNT[k], 540, y, scale=st.ease_out_back(st.clamp((tl - a) / 0.2), 2.2)); return True
# ---- bruitages
def tick(f, d=0.045, v=0.5):
    x = np.arange(int(d * SR)) / SR; return (v * np.sin(2 * np.pi * f * x) * np.exp(-x * 90)).astype(np.float32)
def ding():
    x = np.arange(int(1.2 * SR)) / SR
    return (0.35 * (np.sin(2 * np.pi * 1318 * x) + 0.5 * np.sin(2 * np.pi * 1976 * x) + 0.3 * np.sin(2 * np.pi * 2637 * x)) * np.exp(-x * 4)).astype(np.float32)
def whoosh():
    n = int(0.25 * SR); x = np.random.default_rng(1).standard_normal(n).astype(np.float32)
    x = np.convolve(x, np.ones(30) / 30, "same"); return (0.25 * x * np.sin(np.linspace(0, np.pi, n))).astype(np.float32)
def pop(v=0.3):
    x = np.arange(int(0.08 * SR)) / SR; return (v * np.sin(2 * np.pi * (500 + 2500 * x / 0.08) * x) * np.exp(-x * 40)).astype(np.float32)
class Sfx:
    def __init__(self, dur): self.a = np.zeros(int((dur + 1.5) * SR), np.float32)
    def put(self, t, s): i = int(t * SR); self.a[i:i + len(s)] += s[:max(0, len(self.a) - i)]
    def ticks(self, t0, step=0.7):
        for k in range(3): self.put(t0 + k * step, tick(1800)); self.put(t0 + k * step + step / 2, tick(1300, v=0.35))
def render(frame, dur, sfx, out):
    out = out.replace(".mp4", "_apercu.mp4") if PREVIEW else out; os.makedirs(os.path.dirname(out), exist_ok=True)
    raw = f"/tmp/claude-0/s/705508405350/scratchpad/{os.path.basename(out)}.f32"; sfx.a.tofile(raw)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", raw, "-stream_loop", "-1", "-i", MUSIC, "-filter_complex",
                          f"[2:a]volume=0.35,afade=t=out:st={dur - 1}:d=1[m];[1:a][m]amix=2:duration=first:normalize=0,atrim=0:{dur}[a]",
                          "-map", "0:v", "-map", "[a]", "-t", str(dur), "-c:v", "libx264", "-crf", "28" if PREVIEW else "18",
                          "-preset", "veryfast" if PREVIEW else "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)):
        fr = frame(i / FPS); fr.alpha_composite(st.FRAME); p.stdin.write(fr.convert("RGB").tobytes())
    p.stdin.close(); p.wait(); print(out, round(dur, 2))
