"""Golden Museum v3 : cartes détourées, mises en page variées, musique ElevenLabs."""
import sys, math, subprocess
S = "/tmp/claude-0/s/692842284258/scratchpad"
OUT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else f"{S}/build/golden_museum_v3.mp4"
PREVIEW = "--preview" in sys.argv
STILLS = "--stills" in sys.argv
sys.path.insert(0, S)
_argv = sys.argv; sys.argv = ["edit_v2.py", "/dev/null"]
import edit_v2 as V
sys.argv = _argv
E = V.E
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS = V.W, V.H, V.FPS
clamp, ease_out, ease_back = E.clamp, E.ease_out, E.ease_out_back
SH, FULL, EC, END_MAIN = V.SH, V.FULL, V.EC, V.END_MAIN

def load_cut(name, maxw, maxh):
    im = Image.open(f"{S}/cut/{name}.png").convert("RGBA")
    sc = min(maxw / im.width, maxh / im.height)
    return im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
CUT = {"terastal": load_cut("terastal", 700, 980), "30ans": load_cut("30ans", 860, 1000), "vmax": load_cut("vmax", 680, 980),
       "vmax_main": load_cut("vmax_main", 800, 980)}
SMALL = {k: load_cut(n, 420, 600) for k, n in (("terastal", "terastal"), ("30ans", "30ans"), ("vmax", "vmax"))}
THUMB = {k: load_cut(n, 90, 120) for k, n in (("terastal", "terastal"), ("30ans", "30ans"), ("vmax", "vmax"))}

LAYOUT = {0: ("trio", None), 1: ("win", "R"), 2: ("trio", "pop"), 3: ("win", "L"), 4: ("win", "C"), 5: ("cut", "vmax_main"),
          6: ("win", "R"), 8: ("cut", "terastal"), 9: ("cut", "30ans"), 10: ("cut", "vmax")}
TITLES = dict(V.TITLES); TITLES.update({8: ["N°1"], 9: ["N°2"], 10: ["N°3"]})
BLOOP_TITLES = [["OUPS !"], ["EUH…", "SON NOM ?"], ["WOW ?"], ["QUI SUIS-JE ?"], ["NOT", "NATIVE"], ["C'EST QUOI ?"]]
FIRST_BLOOP = 14

_sh = {}
def shadow_of(im, key):
    if key not in _sh:
        a = im.getchannel("A").filter(ImageFilter.GaussianBlur(28)).point(lambda v: int(v * 0.45))
        s = Image.new("RGBA", im.size, (120, 0, 60, 0)); s.putalpha(a); _sh[key] = s
    return _sh[key]

def place(ov, im, cx, cy, ang=0.0, sx=1.0, blur=0.0, key=None, alpha=1.0):
    if sx < 0.999:
        im = im.resize((max(1, int(im.width * sx)), im.height), Image.BILINEAR)
    if ang: im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    if blur > 2: im = V.hblur(im, blur)
    if alpha < 1: a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    sh = shadow_of(im, (key, im.size)) if key else None
    if sh is not None: ov.alpha_composite(sh, (int(cx - im.width / 2), int(cy - im.height / 2 + 34)))
    ov.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def entry(lt, side=1):
    p = clamp(lt / 0.28)
    return (1 - ease_out(p)) * 900 * side, (1 - p) * 170

def draw_cut(ov, name, t, lt, k):
    im = CUT[name]
    dx, bl = entry(lt, 1 if k % 2 else -1)
    turn = 0.35 + 0.65 * ease_out(clamp(lt / 0.45))       # flip-in like a card turning
    ang = (-6 if k % 2 else 6) + math.sin(t * 1.4) * 2.5
    place(ov, im, W / 2 + dx, 1170 + math.sin(t * 2) * 10, ang=ang, sx=turn, blur=bl, key=name)

def draw_trio(ov, t, lt, pop):
    spec = [("30ans", -270, 1200, 10), ("vmax", 280, 1200, -10), ("terastal", 0, 1100, 0)]
    for i, (n, x, y, a) in enumerate(spec):
        d = i * 0.18 if pop else i * 0.06
        p = ease_back(clamp((lt - d) / 0.4), 1.7)
        if p <= 0: continue
        place(ov, SMALL[n], W / 2 + x, y + (1 - p) * 700 + math.sin(t * 2 + i) * 9, ang=a + math.sin(t * 1.3 + i) * 2, key="s" + n,
              alpha=clamp((lt - d) / 0.12))

def draw_win(ov, frame, t, lt, side, shake=False):
    xo = {"L": -70, "R": 70, "C": 0}[side]; base = {"L": 6, "R": -6, "C": -3}[side]
    ang = base + math.sin(t * 1.3) * 1.5
    win = V.window(frame, lt, ang)
    dx, bl = entry(lt, -1 if side == "L" else 1)
    if shake: dx += math.sin(t * 23) * 8
    place(ov, win, W / 2 + xo + dx, 1170 + math.sin(t * 2) * 8, blur=bl, key="win" + side)

CAPF = E.fred(68, 700)
def caption(ov, t):
    for (a, b, seg) in E.CAPS:
        if a <= t < b:
            n = sum(1 for (ws, _) in seg if ws <= t + 0.03)
            if n == 0: return
            words = [w for _, w in seg]
            full = " ".join(w.lstrip("*") for w in words); fw = CAPF.getlength(full)
            im = Image.new("RGBA", (int(fw) + 60, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 30
            for kk, wd in enumerate(words):
                p = wd.lstrip("*")
                if kk < n:
                    d.text((x, 30), p, font=CAPF, fill=(255, 255, 255), stroke_width=9, stroke_fill=(214, 14, 110))
                    if wd in E.KEY: d.text((x, 30), p, font=CAPF, fill=(255, 226, 120), stroke_width=9, stroke_fill=(214, 14, 110))
                x += CAPF.getlength(p + " ")
            E.paste_c(ov, im, W / 2, 1795, scale=min(1.0, 1000 / im.width))
            return

def endcard(ov, t):
    lt = t - EC
    V.draw_title(ov, ["VOTE EN", "COMMENTAIRE"], t, EC, 430)
    rows = [("1", "terastal", "Terastal Festival", "9,5"), ("2", "30ans", "Nymphali ex 30 ans", "9"), ("3", "vmax", "Nymphali VMAX", "9")]
    f = E.fred(50, 700)
    for k, (n, th, name, g) in enumerate(rows):
        p = ease_back(clamp((lt - 0.4 - k * 0.15) / 0.35), 1.8)
        im = Image.new("RGBA", (880, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 15, 879, 155), 70, fill=(214, 14, 110, 235))
        nb = V.puffy_line(n, 120); im.alpha_composite(nb, (70 - nb.width // 2, 85 - nb.height // 2))
        tb = THUMB[th]; im.alpha_composite(tb, (150 - tb.width // 2 + 10, 85 - tb.height // 2))
        d.text((225, 55), name, font=f, fill=(255, 255, 255))
        gb = V.puffy_line(g, 100); im.alpha_composite(gb, (810 - gb.width // 2, 85 - gb.height // 2))
        E.paste_c(ov, im, W / 2 + (1 - p) * 300, 900 + k * 190, alpha=clamp((lt - 0.4 - k * 0.15) / 0.15), angle=(-2 + k * 2) * p)
    ap = ease_back(clamp((lt - 1.2) / 0.4), 2.2)
    E.paste_c(ov, V.puffy_line("abonne-toi", 150), W / 2, 1560 + math.sin(t * 3) * 8, scale=ap)

def compose(t, k, lt, frame):
    img = np.clip(V.BG + V.GRAIN[int(t * FPS) % 4], 0, 255).astype(np.uint8)
    ov = Image.fromarray(img, "RGB").convert("RGBA")
    full = [f for f in FULL if f[0] <= t < f[1]]
    if full:
        a, b, lines = full[0]
        if "L'ÉLUE ?" in lines: V.mystery(ov, t, a, b)
        else: V.draw_title(ov, lines, t, a, H / 2, size=250)
        V.confetti(ov, t); return ov
    if EC <= t < END_MAIN:
        V.confetti(ov, t); endcard(ov, t); return ov
    start = SH[k][0]
    if k >= FIRST_BLOOP:
        bi = k - FIRST_BLOOP
        V.draw_title(ov, BLOOP_TITLES[bi % len(BLOOP_TITLES)], t, start, 520, size=250)
        draw_win(ov, frame, t, lt, "L" if bi % 2 else "R", shake=True)
        V.confetti(ov, t)
        E.paste_c(ov, V.pill("bêtisier"), 200, 150, angle=-5)
        caption(ov, t); return ov
    lines = TITLES.get(k, [""])
    big = k in (8, 9, 10)
    V.draw_title(ov, lines, t, start, 600 if big else 560, size=420 if big else 250)
    kind, arg = LAYOUT.get(k, ("win", "C"))
    if kind == "trio": draw_trio(ov, t, lt, arg == "pop")
    elif kind == "cut": draw_cut(ov, arg, t, lt, k)
    else: draw_win(ov, frame, t, lt, arg)
    V.confetti(ov, t)
    if k in V.PILLS:
        pp = ease_back(clamp((lt - 0.25) / 0.3), 2.0)
        E.paste_c(ov, V.pill(V.PILLS[k]), W / 2, 1690, scale=pp)
    caption(ov, t)
    return ov

def build_audio(path):
    E.STICKERS[:] = []; E.BADGES[:] = []; E.NEON[:] = []
    E.FLASHES[:] = [s[0] for s in SH[1:] if not any(a - 0.3 < s[0] < b for a, b, _ in FULL)]
    raw = f"{S}/build/mix_v3_voice.wav"; E.build_audio(raw)
    dur = E.DUR
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-i", f"{S}/music/musique.mp3", "-filter_complex",
        f"[1:a]atrim=0:{dur},afade=t=in:d=0.4,afade=t=out:st={dur - 1.5}:d=1.5,volume=0.8[m];"
        "[0:a]asplit=2[v][key];[m][key]sidechaincompress=threshold=0.015:ratio=14:attack=15:release=350:makeup=1[md];"
        "[v][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[out]",
        "-map", "[out]", "-ar", "48000", "-ac", "2", path], check=True)

def main():
    aud = f"{S}/build/mix_v3.wav"; build_audio(aud)
    vf = ["-vf", "scale=540:960"] if PREVIEW else []
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", aud] + vf +
                           ["-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "medium", "-crf", "28" if PREVIEW else "19", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    fi = 0
    for k, (a, b, src, st, mode) in enumerate(SH):
        nfr = int(round(b * FPS)) - int(round(a * FPS))
        need = LAYOUT.get(k, ("win",))[0] == "win" or k >= FIRST_BLOOP
        rd = E.reader(src, st, b - a) if need else None
        last = None; blank = Image.new("RGB", (W, H))
        for j in range(nfr):
            fr = blank
            if rd:
                raw = rd.stdout.read(W * H * 3)
                if len(raw) == W * H * 3: last = raw
                fr = Image.frombytes("RGB", (W, H), last)
            ov = compose(fi / FPS, k, j / FPS, fr)
            enc.stdin.write(ov.convert("RGB").tobytes()); fi += 1
        if rd: rd.stdout.close(); rd.wait()
    enc.stdin.close(); enc.wait(); print("done", OUT)

def stills(ts):
    outs = []
    for t in ts:
        k = max(i for i, s in enumerate(SH) if s[0] <= t)
        src, st = SH[k][2], SH[k][3]
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(st + t - SH[k][0]), "-i", E.SRC[src], "-frames:v", "1", "-vf",
                              f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        outs.append(compose(t, k, t - SH[k][0] + 0.6, Image.frombytes("RGB", (W, H), raw)).convert("RGB").resize((270, 480)))
    sheet = Image.new("RGB", (270 * 7, 480 * 2))
    for i, o in enumerate(outs): sheet.paste(o, ((i % 7) * 270, (i // 7) * 480))
    sheet.save(f"{S}/build/v3_stills.jpg")

if __name__ == "__main__":
    if STILLS: stills([0.9, 3.0, 5.2, 8.0, 10.0, 12.2, 15.0, 17.4, 19.6, 21.6, 23.4, 27.6, 34.0, 45.0])
    else: main()
