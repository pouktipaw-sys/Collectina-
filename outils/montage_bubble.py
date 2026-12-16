"""Collectina Golden Museum — DA 'bubble' (dégradé rose, lettres bulles 3D, objet incliné devant le texte)."""
import sys, math, random, subprocess
S = "/tmp/claude-0/s/692842284258/scratchpad"
OUT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else f"{S}/build/golden_museum_bubble.mp4"
PREVIEW = "--preview" in sys.argv
sys.argv = ["edit.py", "/dev/null"]
sys.path.insert(0, S)
import edit as E
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = E.W, E.H, E.FPS
MODAK = f"{S}/fonts/fontsource-modak-5.3.1/package/files/modak-latin-400-normal.woff"
def modak(sz): return ImageFont.truetype(MODAK, sz)
clamp, ease_out, ease_back = E.clamp, E.ease_out, E.ease_out_back

# ------------------------------------------------------------ titles per shot
SH = E.SHOTS
TITLES = {0: ["MON PROPRE", "MUSÉE"], 1: ["C'EST VOUS", "QUI CHOISISSEZ"], 2: ["3 CARTES", "PAR SEMAINE"],
          3: ["GOLDEN", "MUSEUM"], 4: ["LE + DE VOTES", "GAGNE"], 5: ["EXPOSÉE", "POUR TOUJOURS"],
          6: ["ON CONSTRUIT", "ENSEMBLE"], 7: ["QUI SERA", "L'ÉLUE ?"], 8: ["CANDIDATE", "N°1"],
          9: ["CANDIDATE", "N°2"], 10: ["CANDIDATE", "N°3"], 11: ["À VOUS", "DE VOTER !"], 12: ["VOTE EN", "COMMENTAIRE"],
          13: ["BÊTISIER"]}
PILLS = {8: "Nymphali ex · Terastal Festival · 9,5", 9: "Nymphali ex · édition 30 ans · 9", 10: "Nymphali VMAX · 2021 · 9"}
FULL = [(a, b, l) for a, b, l in E.SWIRLS]          # full-screen giant title moments
EC, END_MAIN = E.EC, E.END_MAIN

# ------------------------------------------------------------ background + grain
def make_bg():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    t = np.clip((x / W) * 0.45 + (y / H) * 0.75, 0, 1)[..., None]
    c0 = np.array([238, 24, 126], np.float32); c1 = np.array([246, 108, 96], np.float32)
    img = c0 * (1 - t) + c1 * t
    r = np.sqrt(((x - W * 0.5) / W) ** 2 + ((y - H * 0.55) / H) ** 2)[..., None]
    img = img + (1 - np.clip(r * 2.2, 0, 1)) * 22
    return np.clip(img, 0, 255)
BG = make_bg()
rng = np.random.default_rng(3)
GRAIN = [rng.normal(0, 7, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1) for _ in range(4)]

# ------------------------------------------------------------ puffy 3D bubble text
_pc = {}
def puffy_line(txt, size):
    key = (txt, size)
    if key in _pc: return _pc[key]
    f = modak(size)
    bb = f.getbbox(txt); pad = 60
    w, h = bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), txt, font=f, fill=255)
    M = np.asarray(m, np.float32) / 255
    inner = np.asarray(m.filter(ImageFilter.GaussianBlur(size * 0.10)), np.float32) / 255
    depth = np.clip((inner - 0.5) * 2, 0, 1)
    dark = np.array([246, 150, 186], np.float32); light = np.array([255, 232, 240], np.float32)
    col = dark + (light - dark) * depth[..., None]
    # top highlight
    sh = np.roll(M, int(size * 0.06), axis=0); edge = np.clip(M - sh, 0, 1)
    edge = np.asarray(Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(size * 0.03)), np.float32) / 255
    col = col + (255 - col) * (edge[..., None] * 0.85)
    # bottom inner shade
    sb = np.roll(M, -int(size * 0.05), axis=0); be = np.clip(M - sb, 0, 1)
    be = np.asarray(Image.fromarray((be * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(size * 0.04)), np.float32) / 255
    col = col * (1 - be[..., None] * 0.25)
    rgba = np.dstack([np.clip(col, 0, 255), M * 255 * 0.93]).astype(np.uint8)
    txt_im = Image.fromarray(rgba, "RGBA")
    shadow = Image.new("RGBA", (w, h + 30), (0, 0, 0, 0))
    sm = m.filter(ImageFilter.GaussianBlur(size * 0.08)).point(lambda v: int(v * 0.45))
    shadow.paste((150, 10, 70, 255), (0, int(size * 0.10)), sm)
    shadow.alpha_composite(txt_im, (0, 0))
    out = shadow.crop(shadow.getbbox())
    _pc[key] = out
    return out

def title_block(lines, maxw=1000, size=210):
    ims = [puffy_line(l, size) for l in lines]
    sc = min(1.0, maxw / max(i.width for i in ims))
    if sc < 1.0:
        ims = [puffy_line(l, int(size * sc)) for l in lines]
    return ims

def draw_title(ov, lines, t, t0, cy, size=210, full=False):
    ims = title_block(lines, size=size)
    gap = -int(size * 0.18)
    total = sum(i.height for i in ims) + gap * (len(ims) - 1)
    y = cy - total / 2
    for k, im in enumerate(ims):
        p = ease_back(clamp((t - t0 - k * 0.07) / 0.38), 2.2)
        bob = math.sin(t * 2.2 + k) * 6
        E.paste_c(ov, im, W / 2, y + im.height / 2 + bob, scale=0.5 + 0.5 * p, alpha=clamp((t - t0 - k * 0.07) / 0.1))
        y += im.height + gap

# ------------------------------------------------------------ video window (the "can")
WW, WH = 700, 930
_mask = Image.new("L", (WW, WH), 0); ImageDraw.Draw(_mask).rounded_rectangle((0, 0, WW, WH), 46, fill=255)
def window(frame_rgb, lt, ang):
    fr = frame_rgb.crop((0, 240, 1080, 1680)).resize((WW, WH), Image.BILINEAR)
    win = Image.new("RGBA", (WW + 24, WH + 24), (0, 0, 0, 0))
    border = Image.new("L", (WW + 24, WH + 24), 0); ImageDraw.Draw(border).rounded_rectangle((0, 0, WW + 23, WH + 23), 56, fill=255)
    win.paste((255, 236, 244, 255), (0, 0), border)
    fr.putalpha(_mask); win.alpha_composite(fr, (12, 12))
    return win.rotate(ang, resample=Image.BICUBIC, expand=True)

def hblur(im, amount):
    if amount < 2: return im
    a = np.asarray(im, np.float32); acc = np.zeros_like(a); n = 9
    for i in range(n):
        acc += np.roll(a, int((i - n // 2) * amount / n), axis=1)
    return Image.fromarray((acc / n).astype(np.uint8), "RGBA")

_shadow_cache = {}
def win_shadow(win):
    k = win.size
    if k not in _shadow_cache:
        a = win.getchannel("A").filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * 0.5))
        s = Image.new("RGBA", win.size, (120, 0, 60, 0)); s.putalpha(a); _shadow_cache[k] = s
    return _shadow_cache[k]

# ------------------------------------------------------------ confetti
rc = random.Random(11)
CONF = [(rc.random() * W, rc.random() * H, rc.uniform(-1, 1), rc.choice([(255, 255, 255), (255, 214, 228), (255, 240, 200)]), rc.uniform(0.3, 1.0)) for _ in range(22)]
def confetti(ov, t):
    d = ImageDraw.Draw(ov)
    for (x, y, sp, c, s) in CONF:
        xx = (x + math.sin(t * 0.7 + sp * 3) * 30) % W
        yy = (y + t * 40 * s) % H
        if 320 < xx < 760 and 650 < yy < 1650: continue
        a = t * 1.5 * sp + x
        L = 26 * s + 10
        dx, dy = math.cos(a) * L / 2, math.sin(a) * L / 2
        d.line((xx - dx, yy - dy, xx + dx, yy + dy), fill=c + (230,), width=int(7 * s + 4))

# ------------------------------------------------------------ captions / pill / end card
CAPF = E.fred(56, 600)
def caption(ov, t):
    for (a, b, seg) in E.CAPS:
        if a <= t < b:
            n = sum(1 for (ws, _) in seg if ws <= t + 0.03)
            if n == 0: return
            parts = [w for _, w in seg][:n]
            x_words = []
            full = " ".join(p.lstrip("*") for p in [w for _, w in seg])
            fw = CAPF.getlength(full); x = W / 2 - fw / 2
            im = Image.new("RGBA", (W, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            for k, (_, wd) in enumerate(seg):
                p = wd.lstrip("*"); key = wd in E.KEY
                if k < n:
                    d.text((x + 3, 34 + 4), p, font=CAPF, fill=(150, 10, 70, 140))
                    d.text((x, 34), p, font=CAPF, fill=(255, 222, 234) if key else (255, 255, 255))
                x += CAPF.getlength(p + " ")
            sc = min(1.0, 980 / max(fw, 1))
            E.paste_c(ov, im, W / 2, 1790, scale=sc)
            return

_pill = {}
def pill(txt):
    if txt not in _pill:
        f = E.fred(40, 600); w = int(f.getlength(txt)) + 70
        im = Image.new("RGBA", (w, 84), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, 83), 42, fill=(255, 255, 255, 240))
        d.text((35, 16), txt, font=f, fill=(226, 30, 120)); _pill[txt] = im
    return _pill[txt]

def endcard(ov, t):
    lt = t - EC
    draw_title(ov, ["VOTE EN", "COMMENTAIRE"], t, EC, 420)
    rows = [("1", "Terastal Festival", "9,5"), ("2", "Nymphali ex 30 ans", "9"), ("3", "Nymphali VMAX", "9")]
    f = E.fred(50, 700)
    for k, (n, name, g) in enumerate(rows):
        p = ease_back(clamp((lt - 0.4 - k * 0.15) / 0.35), 1.8)
        im = Image.new("RGBA", (860, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 10, 859, 140), 65, fill=(214, 14, 110, 235))
        nb = puffy_line(n, 120); im.alpha_composite(nb, (50 - nb.width // 2 + 40, 75 - nb.height // 2))
        d.text((150, 46), name, font=f, fill=(255, 255, 255))
        gb = puffy_line(g, 100); im.alpha_composite(gb, (790 - gb.width // 2, 75 - gb.height // 2))
        E.paste_c(ov, im, W / 2 + (1 - p) * 300, 900 + k * 185, alpha=clamp((lt - 0.4 - k * 0.15) / 0.15), angle=(-2 + k * 2) * p)
    ap = ease_back(clamp((lt - 1.2) / 0.4), 2.2)
    E.paste_c(ov, puffy_line("abonne-toi", 150), W / 2, 1560 + math.sin(t * 3) * 8, scale=ap)

# ------------------------------------------------------------ mystery card ("?") moment
def _still(t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", E.SRC["1674"], "-frames:v", "1", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (W, H), raw)
_side = {}
def side_cards():
    if not _side:
        for k, tt in (("L", 61.0), ("R", 86.0)):
            w = window(_still(tt), 0, 0).resize((400, 532), Image.BILINEAR)
            _side[k] = hblur(w.filter(ImageFilter.GaussianBlur(3)), 70)
        m = Image.new("RGBA", (590, 790), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
        d.rounded_rectangle((0, 0, 589, 789), 50, fill=(232, 22, 120, 255))
        q = puffy_line("?", 420); m.alpha_composite(q, (295 - q.width // 2, 395 - q.height // 2))
        _side["M"] = m
    return _side
def mystery(ov, t, a, b):
    lt = t - a; sc = side_cards()
    draw_title(ov, ["QUI SERA", "L'ÉLUE ?"], t, a, 360, size=230)
    for k, sgn, ang in (("L", -1, 12), ("R", 1, -12)):
        pp = ease_out(clamp((lt - 0.25) / 0.35))
        x = W / 2 + sgn * (390 + (1 - pp) * 600)
        E.paste_c(ov, sc[k], x, 1420, angle=ang, alpha=clamp((lt - 0.25) / 0.1))
    pm = ease_back(clamp((lt - 0.1) / 0.4), 1.8)
    E.paste_c(ov, sc["M"], W / 2, 1200 + (1 - pm) * 500 + math.sin(t * 3) * 8, alpha=clamp((lt - 0.1) / 0.15))

# ------------------------------------------------------------ per frame
def compose(t, k, lt, frame):
    img = np.clip(BG + GRAIN[int(t * FPS) % 4], 0, 255).astype(np.uint8)
    ov = Image.fromarray(img, "RGB").convert("RGBA")
    full = [f for f in FULL if f[0] <= t < f[1]]
    if full:
        a, b, lines = full[0]
        if "L'ÉLUE ?" in lines:
            mystery(ov, t, a, b); confetti(ov, t); return ov
        draw_title(ov, lines, t, a, H / 2, size=250)
        confetti(ov, t)
        return ov
    if EC <= t < END_MAIN:
        confetti(ov, t); endcard(ov, t); return ov
    start = SH[k][0]
    lines = TITLES.get(k, ["BÊTISIER"])
    if k >= 14: lines = ["BÊTISIER"]
    tt0 = start if k < 14 else SH[14][0]
    draw_title(ov, lines, t, tt0, 560, size=240)
    # window
    ang = -5 + math.sin(t * 1.3) * 1.5
    win = window(frame, lt, ang)
    p = clamp(lt / 0.24)
    dx = (1 - ease_out(p)) * 900
    if SH[k][4] == "shake": dx += math.sin(t * 23) * 8
    win = hblur(win, (1 - p) * 160) if p < 1 else win
    cx, cy = W / 2 + dx, 1160 + math.sin(t * 2) * 8
    ov.alpha_composite(win_shadow(win), (int(cx - win.width / 2), int(cy - win.height / 2 + 30)))
    ov.alpha_composite(win, (int(cx - win.width / 2), int(cy - win.height / 2)))
    confetti(ov, t)
    if k in PILLS:
        pp = ease_back(clamp((lt - 0.2) / 0.3), 2.0)
        E.paste_c(ov, pill(PILLS[k]), W / 2, 1690, scale=pp)
    caption(ov, t)
    return ov

def main():
    E.STICKERS[:] = []; E.BADGES[:] = []; E.NEON[:] = []
    E.FLASHES[:] = [s[0] for s in SH[1:] if not any(a - 0.3 < s[0] < b for a, b, _ in FULL)]
    aud = f"{S}/build/mix_v2.wav"; E.build_audio(aud)
    vf = ["-vf", "scale=540:960"] if PREVIEW else []
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", aud] + vf +
                           ["-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "medium", "-crf", "28" if PREVIEW else "19", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    fi = 0
    for k, (a, b, src, st, mode) in enumerate(SH):
        nfr = int(round(b * FPS)) - int(round(a * FPS))
        rd = E.reader(src, st, b - a)
        last = None
        for j in range(nfr):
            raw = rd.stdout.read(W * H * 3)
            if len(raw) == W * H * 3: last = raw
            fr = Image.frombytes("RGB", (W, H), last)
            ov = compose(fi / FPS, k, j / FPS, fr)
            enc.stdin.write(ov.convert("RGB").tobytes()); fi += 1
        rd.stdout.close(); rd.wait()
    enc.stdin.close(); enc.wait(); print("done", OUT)

if __name__ == "__main__":
    if "--still" in sys.argv[0:0] or "STILL" in __import__("os").environ:
        pass
    main()
