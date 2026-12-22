"""Déballage ASMR v4 « retour aux bases » : montage simple et propre.
- Rushs en plein écran, recadrage fixe serré sur les mains et la carte (pas de zoom animé, pas de mouvement).
- Lumière claire et douce. Coupes franches, son des rushs uniquement (pas de voix, pas de musique, aucun bruitage).
- Seulement de petits textes discrets : nom + note de chaque carte à sa révélation, « unboxing ASMR » au début, « abonne-toi » à la fin.
Usage : ASMR_SRC=<rushs 1080x1920 + asmr_IMG_x.wav> python3 montage_asmr.py SORTIE.mp4 [--preview] [--still t1,t2]
"""
import os, subprocess, sys, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from collectina import style as ST

OUT = sys.argv[1]
SRC = os.environ.get("ASMR_SRC", "/tmp/claude-0/s/705508405350/scratchpad/as/hd")
PREVIEW = "--preview" in sys.argv
K = 0.5 if PREVIEW else 1.0
W, H, FPS = int(1080 * K), int(1920 * K), 30

# ---------------------------------------------------------------- déroulé : sections (couleur, dessins, plans). Plan = (rush, début, fin[, carte])
# carte = (nom, série, note, mention) : plan de révélation (flash blanc, tampon, étiquette du nom).
SECTIONS = [
    dict(n=None, cuts=[(1781, 0.30, 2.10), (1781, 9.60, 11.40), (1783, 9.00, 10.80), (1783, 21.40, 23.00)]),
    dict(n=1, cuts=[(1783, 26.00, 27.60), (1783, 30.60, 32.20), (1783, 34.60, 36.20), (1783, 37.40, 39.00),
                                    (1783, 46.40, 48.00), (1783, 51.00, 52.60),
                                    (1783, 60.40, 63.20, ("Givrali V", "Eevee Heroes · 2021", "9", "N-MINT"))]),
    dict(n=2, cuts=[(1784, 11.60, 13.20), (1784, 16.40, 18.00), (1784, 22.60, 24.20),
                                    (1784, 27.40, 30.00, ("Aquali V", "Eevee Heroes · 2021", "9", "N-MINT")), (1784, 41.40, 43.00), (1784, 46.20, 47.80)]),
    dict(n=3, cuts=[(1786, 36.00, 37.60), (1786, 48.20, 49.80), (1786, 58.00, 59.60), (1786, 68.00, 69.60),
                                      (1786, 98.00, 100.60, ("Wailord", "Battle Partners · 2025", "9", "N-MINT"))]),
    dict(n=4, cuts=[(1786, 110.40, 112.00), (1786, 118.00, 120.60, ("Manaphy", "VSTAR Universe · 2022", "9.5", "MINT"))]),
    dict(n=5, cuts=[(1786, 130.40, 132.00), (1786, 136.00, 137.60),
                                   (1786, 146.40, 149.00, ("Karaclée", "White Flare · 2025", "9", "N-MINT"))]),
    dict(n=None, outro=True, cuts=[(1786, 212.00, 213.60), (1786, 222.00, 223.60), (1788, 0.00, 4.50)]),
]
ZOOM = 1.35   # recadrage fixe (aucun mouvement) : on garde 1/1,35 de l'image, en 9:16
# centre du recadrage de chaque plan (x, y en fraction de l'image), réglé à la main sur la carte / les mains, dans l'ordre des plans.
# y est limité à 0.42 pour ne jamais montrer le pull et les genoux en bas.
CENTERS = [
    (0.40, 0.42), (0.58, 0.37), (0.30, 0.42), (0.55, 0.42),   # colis
    (0.60, 0.42), (0.50, 0.42), (0.55, 0.42), (0.45, 0.37), (0.45, 0.42), (0.50, 0.40), (0.60, 0.42),   # carte 1
    (0.38, 0.40), (0.45, 0.42), (0.55, 0.42), (0.55, 0.42), (0.45, 0.42), (0.45, 0.42),   # carte 2
    (0.40, 0.42), (0.40, 0.40), (0.55, 0.42), (0.60, 0.42), (0.40, 0.42),   # carte 3
    (0.45, 0.42), (0.50, 0.40),   # carte 4
    (0.36, 0.42), (0.42, 0.42), (0.50, 0.42),   # carte 5
    (0.50, 0.42), (0.50, 0.42), (0.42, 0.42),   # fin
]


PLAN = []   # (t0, t1, section, rush, a, b, carte)
t = 0.0
for si, s in enumerate(SECTIONS):
    s["t0"] = t
    for c in s["cuts"]:
        n, a, b = c[:3]; PLAN.append((t, t + b - a, si, n, a, b, c[3] if len(c) > 3 else None)); t += b - a
    s["t1"] = t
T_END = t

# ---------------------------------------------------------------- lumière claire et douce
def _lut():
    x = np.arange(256) / 255.0
    f = np.clip(x * 1.03, 0, 1)                         # lumière à peine relevée (naturelle)
    y = 0.80 * f + 0.20 * (1 - (1 - f) ** 1.6)
    chans = (np.clip(y * 1.005, 0, 1), y, y)
    return np.stack([(c * 255).astype(np.uint8) for c in chans], 1).reshape(256, 1, 3)
LUT = _lut()
def grade(fr):
    out = cv2.LUT(fr, LUT)
    l = cv2.cvtColor(out, cv2.COLOR_RGB2GRAY)[..., None].astype(np.float32)
    return np.clip(l + (out.astype(np.float32) - l) * 1.04, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- images des rushs, recadrées en plein écran
def clip_frames(n, a, b, cx, cy):
    cw = f"iw/{ZOOM}"; ch = f"ih/{ZOOM}"
    vf = (f"fps={FPS},crop={cw}:{ch}:min(max(iw*{cx}-{cw}/2\\,0)\\,iw-{cw}):min(max(ih*{cy}-{ch}/2\\,0)\\,ih-{ch}),scale={W}:{H}:flags=lanczos")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-i", f"{SRC}/IMG_{n}.mp4", "-t", f"{b - a + 0.1:.3f}", "-vf", vf,
                          "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return [grade(f) for f in np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)]

# ---------------------------------------------------------------- petits textes discrets (blanc, ombre douce, fondu)
def soft_text(lines):
    """lines = [(texte, taille, graisse)] -> image RGBA alignée à gauche, ombre douce."""
    fonts = [ST.fred(int(sz * K), w) for _, sz, w in lines]
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    ws = [d0.textbbox((0, 0), t, font=f)[2] for (t, _, _), f in zip(lines, fonts)]
    hs = [int(sz * K * 1.25) for _, sz, _ in lines]
    pad = int(24 * K); im = Image.new("RGBA", (max(ws) + 2 * pad, sum(hs) + 2 * pad))
    sh = Image.new("RGBA", im.size); ds = ImageDraw.Draw(sh); d = ImageDraw.Draw(im); y = pad
    for (t, _, _), f, h in zip(lines, fonts, hs):
        ds.text((pad + 2, y + 3), t, font=f, fill=(40, 20, 40, 150)); d.text((pad, y), t, font=f, fill=(255, 255, 255, 255)); y += h
    out = sh.filter(ImageFilter.GaussianBlur(int(6 * K))); out.alpha_composite(im); return out
_TX = {}
def text_at(fr, key, lines, x, y, alpha, center=False):
    if alpha <= 0.01: return
    if key not in _TX: _TX[key] = soft_text(lines)
    im = _TX[key]
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    fr.alpha_composite(im, (int(x - im.width / 2) if center else int(x), int(y)))
def fade(t, a, b, d=0.3): return ST.clamp((t - a) / d) * (1 - ST.clamp((t - (b - d)) / d))

def compose(t, vid, plan):
    t0, t1, si, n, a, b, card = plan; s = SECTIONS[si]
    fr = Image.fromarray(vid).convert("RGBA")
    if si == 0:
        text_at(fr, "intro", [("unboxing ASMR", 54, 600), ("5 cartes gradées · son original", 30, 400)], W / 2, int(150 * K), fade(t, 0.3, 3.4), True)
    if card:
        nom, serie, note, mention = card
        text_at(fr, nom, [(f"{nom}  ·  {note} {mention}", 54, 600), (serie, 36, 400)], int(60 * K), int(1640 * K), fade(t, t0 + 0.25, t1))
    if s.get("outro"):
        text_at(fr, "fin", [("ta préférée ?", 50, 600), ("abonne-toi", 34, 400)], W / 2, int(150 * K), fade(t, s["t0"] + 0.4, T_END + 1), True)
    return fr

# ---------------------------------------------------------------- son : uniquement les rushs, recollés avec fondus courts
SR = 48000
def build_audio(path):
    out = np.zeros(int(T_END * SR) + SR, np.float32); cache = {}
    for (t0, t1, si, n, a, b, card) in PLAN:
        if n not in cache:
            with wave.open(f"{SRC}/asmr_IMG_{n}.wav") as w: cache[n] = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        x = cache[n][int(a * SR):int(b * SR)].copy(); f = int(0.02 * SR)
        x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        s0 = int(t0 * SR); out[s0:s0 + len(x)] += x
    out = out[:int(T_END * SR)]; tail = int(0.6 * SR); out[-tail:] *= np.linspace(1, 0, tail)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    stills = [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")] if "--still" in sys.argv else None
    if not stills:
        wav = OUT + ".wav"; build_audio(wav)
        enc = ["-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "slow", "-crf", "22" if PREVIEW else "17", "-pix_fmt", "yuv420p"]
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-i", wav, *enc, "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    fi = 0
    for pl in PLAN:
        t0, t1, si, n, a, b, card = pl
        nfr = int(round(t1 * FPS)) - int(round(t0 * FPS))
        if stills and not any(t0 <= s < t1 for s in stills): fi += nfr; continue
        vids = clip_frames(n, a, b, *CENTERS[PLAN.index(pl)])
        for k in range(nfr):
            t = fi / FPS; fi += 1
            if stills and not any(abs(t - s) < 0.5 / FPS for s in stills): continue
            im = compose(t, vids[min(k, len(vids) - 1)], pl).convert("RGB")
            if stills: im.resize((360, 640)).save(f"{os.path.splitext(OUT)[0]}_{t:.2f}.png")
            else: p.stdin.write(im.tobytes())
    if not stills:
        p.stdin.close(); p.wait(); os.remove(wav)
    print(OUT, round(T_END, 2))
