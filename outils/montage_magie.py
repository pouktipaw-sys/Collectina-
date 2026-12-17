# Montage « la main passe, la carte apparaît » (IMG_1699) dans le style Collectina
# python3 -I magie.py sortie.mp4 [--preview] [--still t1,t2]
import sys, os, math, subprocess, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); SCR = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, SCR)
import magic as M
import edit as E
sys.path.insert(0, '/home/user/Collectina-/outils')
from collectina import style as ST
from PIL import Image
W, H, FPS = 1080, 1920, 30
VO = f"{SCR}/tts/musee_mv2.mp3"
MUSIC = f"{SCR}/music/musique.mp3"

# ---------------------------------------------------------------- plans (temps source IMG_1699, ordre du rush)
# (src_début, src_fin, temps source de l'image de référence pour cacher la carte, ou None)
SEGS = [(8.00, 14.017, None),      # les 3 candidates, la main arrive et couvre tout
        (14.017, 15.60, None),     # sous la spirale (caché)
        (39.583, 43.40, None)]     # la spirale s'ouvre : il ne reste que l'élue, la Nymphali VMAX
starts = []; t = 0.0
for a, b, _ in SEGS: starts.append(t); t += b - a
C1 = starts[1]; C2 = starts[2]
SWIRLS = [(C1 - 0.15, C2 + 0.15, ["ET L'ÉLUE", "EST…"])]
DUR = 12.4

# ---------------------------------------------------------------- voix (prise ElevenLabs, voix POUK)
# (début source, fin source, position dans la vidéo)
VOP = [(0.00, 3.10, 0.30),         # Trois Nymphali… mais une seule va entrer au Golden Museum.
       (3.15, 4.22, 4.30),         # Regardez bien ma main…
       (4.24, 4.95, C1 - 0.42),    # Et hop !
       (5.00, 5.95, C1 + 0.30),    # Et l'élue est…  (sur la spirale)
       (5.97, 7.45, C2 + 0.15),    # la Nymphali VMAX !
       (7.55, 10.03, C2 + 1.80)]   # Bienvenue au musée. Abonnez-vous pour la suite !
WORDS = [("Trois", 0, .325), ("Nymphali…", .36, 1.045), ("mais", 1.138, 1.289), ("une", 1.358, 1.521), ("seule", 1.556, 1.741), ("va", 1.765, 1.834),
         ("entrer", 1.858, 2.125), ("au", 2.148, 2.218), ("Golden", 2.276, 2.543), ("Museum.", 2.589, 3.03), ("Regardez", 3.204, 3.576), ("bien", 3.599, 3.75),
         ("ma", 3.773, 3.855), ("main…", 3.901, 4.18), ("Et", 4.272, 4.47), ("hop !", 4.54, 4.911), ("Et", 5.027, 5.155), ("l'élue", 5.19, 5.468),
         ("est…", 5.55, 5.886), ("la", 6.002, 6.107), ("Nymphali", 6.188, 6.629), ("VMAX !", 6.757, 7.419), ("Bienvenue", 7.593, 8.022), ("au", 8.057, 8.139),
         ("musée.", 8.185, 8.545), ("Abonnez-vous", 8.661, 9.172), ("pour", 9.195, 9.3), ("la", 9.334, 9.392), ("suite !", 9.439, 9.985)]
def out_t(ts):
    for a, b, o in VOP:
        if a - 0.01 <= ts <= b + 0.01: return o + ts - a
    return None
TW = sorted([(w, out_t(s)) for w, s, e in WORDS], key=lambda x: x[1])
GROUPS = [["Trois", "Nymphali…"], ["mais", "une", "seule"], ["va", "entrer", "au"], ["Golden", "Museum."],
          ["Regardez", "bien", "ma", "main…"], ["Et", "hop !"], ["Et", "l'élue", "est…"], ["la", "Nymphali", "VMAX !"], ["Bienvenue", "au", "musée."], ["Abonnez-vous"], ["pour", "la", "suite !"]]
E.KEY = {"Nymphali…", "seule", "Golden", "Museum.", "main…", "hop !", "l'élue", "VMAX !", "musée.", "Abonnez-vous", "suite !"}
CAPS = []; k = 0
for g in GROUPS:
    seg = []
    for gw in g:
        while TW[k][0] != gw: k += 1
        seg.append((TW[k][1], gw)); k += 1
    CAPS.append(seg)
CAPS = [(seg[0][0] - 0.04, (CAPS[i + 1][0][0] - 0.04) if i + 1 < len(CAPS) else DUR, seg) for i, seg in enumerate(CAPS)]
CAPS = [(a, min(b, a + 2.2), s) for a, b, s in CAPS]
CAPS = [c for c in CAPS if not any(a - 0.05 <= c[0] < b - 0.2 for a, b, _ in SWIRLS)]  # pas de sous-titres sur la spirale
CAPS = [(a, min(b, SWIRLS[0][0] + 0.1) if a < SWIRLS[0][0] else b, s) for a, b, s in CAPS]

# ---------------------------------------------------------------- habillage
STICK = [(0.25, 4.2, "qui entre au musée ?", 540, 300, -4), (4.25, C1 - 0.1, "regarde bien !", 540, 330, 4),
         (C2 + 0.15, DUR, "l'élue !", 540, 330, -4)]
BADGES = [(C2 + 0.9, DUR, "9", "N-MINT", 860, 1230)]            # VMAX seule
PLATES = [(C2 + 0.8, DUR - 1.4, "Nymphali VMAX", "entre au Golden Museum", 1700)]
NUMS = [(0.9, C1, "1", 330, 560), (1.05, C1, "2", 560, 1000), (1.2, C1, "3", 330, 1450)]
FLASHES = []

def overlay(t):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for (a, b, txt, x, y, ang) in STICK:
        if a <= t < b:
            p = E.ease_out_back(E.clamp((t - a) / 0.3), 2.6)
            E.paste_c(ov, E.sticker_img(txt), x, y + math.sin((t - a) * 3) * 5, scale=p, angle=ang)
    for (a, b, num, lab, x, y) in BADGES:
        if a <= t < b:
            p = E.ease_out_back(E.clamp((t - a) / 0.35), 2.8); out = E.clamp((t - (b - 0.1)) / 0.1)
            E.paste_c(ov, E.badge_img(num, lab), x, y, scale=p * 1.1, angle=math.sin((t - a) * 4) * 4, alpha=1 - out)
    for (a, b, num, x, y) in NUMS:
        if a <= t < b:
            p = E.ease_out_back(E.clamp((t - a) / 0.3), 2.6)
            E.paste_c(ov, E.badge_img(num, "CANDIDATE"), x, y, scale=p * 0.8)
    onplate = False
    for (a, b, ti, su, y) in PLATES:
        if a <= t < b:
            onplate = True
            p = E.ease_out_back(E.clamp((t - a) / 0.35), 1.7); out = E.clamp((t - (b - 0.15)) / 0.15)
            E.paste_c(ov, E.plate_img(ti, su), W / 2, y + (1 - p) * 300 + out * 300)
    for (a, b, seg) in CAPS:
        if a <= t < b:
            n = sum(1 for (ws, _) in seg if ws <= t + 0.03)
            if n == 0: continue
            pop = E.ease_out_back(E.clamp((t - a) / 0.18), 2.0)
            ci = E.caption_img(seg, n); fit = min(1.0, 940 / ci.width)
            E.paste_c(ov, ci, W / 2, 1480 if onplate else 1560, scale=(0.85 + 0.15 * pop) * fit)
    if t >= DUR - 1.3:
        a = DUR - 1.3; p = E.ease_out_back(E.clamp((t - a) / 0.3), 2.6)
        E.paste_c(ov, E.sticker_img("abonne-toi"), W / 2, 1760, scale=1.1 * p, angle=-4)
    for f in FLASHES:
        if f - 0.04 <= t < f + 0.14:
            q = 1 - abs(t - (f + 0.03)) / 0.12
            ov.alpha_composite(Image.new("RGBA", (W, H), (255, 170, 225, int(210 * E.clamp(q)))))
        if f <= t < f + 0.7:  # étincelles autour de la carte qui apparaît
            lt = t - f
            for j in range(10):
                ang = j * 2 * math.pi / 10 + 0.3; r = 180 + lt * 520
                x = W / 2 + math.cos(ang) * r; y = 960 + math.sin(ang) * r * 1.2
                E.paste_c(ov, E._spark(), x, y, scale=1.3 * (1 - lt / 0.7), alpha=1 - lt / 0.7)
    for (a, b, lines) in SWIRLS:
        if a <= t < b: ov.alpha_composite(ST.bubble_transition(t, a, b, lines))
    ov.alpha_composite(E.FRAME)
    return ov

# ---------------------------------------------------------------- audio
def build_audio(path):
    sr = 48000; n = int(DUR * sr); mix = np.zeros(n, np.float32)
    vo = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", VO, "-af", "loudnorm=I=-14:TP=-1.5", "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True).stdout, np.float32)
    for a, b, o in VOP:
        x = vo[int(a * sr):int(b * sr)].copy(); f = int(0.012 * sr); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        s = int(o * sr); mix[s:s + len(x)] += x[:max(0, n - s)]
    rng = np.random.default_rng(1)
    def whoosh(t, d=0.5, g=0.2):
        L = int(d * sr); x = rng.standard_normal(L).astype(np.float32); env = np.sin(np.linspace(0, np.pi, L)) ** 2
        y = np.zeros(L, np.float32); al = np.linspace(0.02, 0.35, L); acc = 0.0
        for i in range(L): acc += al[i] * (x[i] - acc); y[i] = acc
        y = y / (np.abs(y).max() + 1e-9) * env * g; s = int(t * sr); mix[s:s + L] += y[:max(0, n - s)]
    def pop(t, g=0.14, f0=900):
        L = int(0.09 * sr); tt = np.arange(L) / sr; y = np.sin(2 * np.pi * (f0 * tt + 2500 * tt ** 2)) * np.exp(-tt * 45) * g
        s = int(t * sr); mix[s:s + L] += y[:max(0, n - s)].astype(np.float32)
    def chime(t, g=0.08):
        for k, f in enumerate([1318.5, 1568, 2093, 2637]):
            L = int(0.8 * sr); tt = np.arange(L) / sr; y = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 5) * g
            s = int((t + k * 0.06) * sr); mix[s:s + L] += y[:max(0, n - s)].astype(np.float32)
    for f in FLASHES: whoosh(f - 0.3, 0.5, 0.2); chime(f, 0.07)
    for a, b, _ in SWIRLS: whoosh(a - 0.05, 0.6, 0.25); whoosh(b - 0.35, 0.5, 0.18); chime(b - 0.05, 0.07)
    for a, *_ in STICK: pop(a, 0.12, 1000)
    for a, *_ in BADGES: pop(a, 0.14, 700)
    for a, *_ in NUMS: pop(a, 0.11, 850)
    pop(DUR - 1.3, 0.14, 1100)
    tmp = path + ".vo.wav"
    import wave
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    # musique douce sous la voix (baisse automatiquement quand elle parle)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-stream_loop", "-1", "-i", MUSIC, "-filter_complex",
                    f"[1:a]atrim=0:{DUR},volume=0.30,afade=t=out:st={DUR - 0.8}:d=0.8[m];[0:a]asplit[v][sc];[m][sc]sidechaincompress=threshold=0.02:ratio=10:attack=20:release=300[md];[v][md]amix=inputs=2:normalize=0,alimiter=limit=0.95",
                    "-ar", str(sr), "-ac", "2", path], check=True)
    os.remove(tmp)

# ---------------------------------------------------------------- vidéo
def main():
    out = sys.argv[1]; preview = "--preview" in sys.argv
    stills = [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")] if "--still" in sys.argv else None
    audio = out + ".m4a.wav"
    if not stills: build_audio(audio)
    enc = None
    if not stills:
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", audio,
                                "-c:v", "libx264", "-preset", "veryfast" if preview else "slow", "-crf", "23" if preview else "17", "-pix_fmt", "yuv420p",
                                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    fi = 0; last = None
    for (a, b, ref), st in zip(SEGS, starts):
        frs = M.frames(a, b - a + 0.05, fps=FPS)
        hider = M.Hider(M.frames(ref, 0.04, fps=FPS)[0]) if ref is not None else None
        nfr = int(round((st + b - a) * FPS)) - int(round(st * FPS))
        for k in range(nfr):
            t = fi / FPS
            fr = frs[min(k, len(frs) - 1)]
            if stills and not any(abs(t - s) < 0.5 / FPS for s in stills):
                fi += 1; continue
            if hider is not None: fr = hider(fr)
            big = cv2.resize(fr, (W, H), interpolation=cv2.INTER_CUBIC)
            big = cv2.addWeighted(big, 1.25, cv2.GaussianBlur(big, (0, 0), 1.6), -0.25, 0)
            im = Image.fromarray(big).convert("RGBA"); im.alpha_composite(overlay(t)); last = im
            if stills: im.convert("RGB").resize((360, 640)).save(f"{HERE}/still_{t:.2f}.png")
            else: enc.stdin.write(im.convert("RGB").tobytes())
            fi += 1
    while not stills and fi < int(round(DUR * FPS)):
        t = fi / FPS; im = last.copy().convert("RGB"); base = Image.fromarray(np.array(im)).convert("RGBA")
        enc.stdin.write(last.convert("RGB").tobytes()); fi += 1
    if enc: enc.stdin.close(); enc.wait(); os.remove(audio)
    print("done", out, round(DUR, 2))

if __name__ == "__main__":
    main()
