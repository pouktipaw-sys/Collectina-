# Montage « la main passe, la carte apparaît » (IMG_1699) dans le style Collectina
# python3 -I magie.py sortie.mp4 [--preview] [--still t1,t2]
import sys, os, math, subprocess, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); SCR = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, SCR)
import magic as M
import edit as E
from PIL import Image
W, H, FPS = 1080, 1920, 30
VO = f"{SCR}/tts/magie_mv2.mp3"
MUSIC = f"{SCR}/music/musique.mp3"

# ---------------------------------------------------------------- plans (temps source IMG_1699)
# (src_début, src_fin, cacher_la_carte)
SEGS = [(38.30, 39.583, True),    # table vide, la main arrive
        (41.067, 43.40, False),   # la Nymphali VMAX est apparue
        (40.00, 41.067, False),   # la main repasse
        (14.017, 22.00, False),   # les 3 cartes
        (22.95, 25.20, False)]
TAIL = 0.6                         # dernière image tenue
starts = []; t = 0.0
for a, b, _ in SEGS: starts.append(t); t += b - a
DUR = t + TAIL
C1, C2, C3, C4 = starts[1], starts[2], starts[3], starts[4]

# ---------------------------------------------------------------- voix (morceaux de la prise ElevenLabs, remis dans l'ordre des apparitions)
# (début source, fin source, position dans la vidéo)
VOP = [(0.00, 1.86, 0.05),   # Regardez bien ma main… Et hop !
       (6.19, 8.45, 1.95),   # La Nymphali VMAX, notée neuf.
       (5.23, 6.10, 4.20),   # On recommence…
       (2.10, 4.95, 5.30),   # La Nymphali ex Terastal Festival, notée neuf et demi.
       (8.72, 12.05, 8.40),  # Et la dernière… La Nymphali ex trente ans, neuf aussi !
       (12.28, 15.79, 11.90)]  # Laquelle vous gardez ? Dites-le-moi en commentaire, et abonnez-vous !
WORDS = [("Regardez", 0, .546), ("bien", .58, .755), ("ma", .778, .871), ("main…", .929, 1.173), ("Et", 1.289, 1.416), ("hop !", 1.451, 1.823),
         ("La", 2.148, 2.264), ("Nymphali", 2.31, 2.659), ("ex", 2.717, 2.833), ("Terastal", 2.879, 3.286), ("Festival,", 3.355, 3.901),
         ("notée", 3.959, 4.226), ("neuf", 4.261, 4.412), ("et", 4.47, 4.516), ("demi.", 4.539, 4.899), ("On", 5.283, 5.41), ("recommence…", 5.433, 6.06),
         ("La", 6.235, 6.351), ("Nymphali", 6.409, 6.815), ("VMAX,", 6.896, 7.488), ("notée", 7.663, 7.953), ("neuf.", 7.999, 8.382),
         ("Et", 8.766, 8.882), ("la", 8.916, 8.986), ("dernière…", 9.033, 9.578), ("La", 9.961, 10.077), ("Nymphali", 10.136, 10.495), ("ex", 10.53, 10.658),
         ("30", 10.704, 10.983), ("ans,", 11.006, 11.169), ("neuf", 11.343, 11.54), ("aussi !", 11.587, 12.005),
         ("Laquelle", 12.33, 12.678), ("vous", 12.701, 12.817), ("gardez ?", 12.841, 13.293), ("Dites-le-moi", 13.468, 13.955), ("en", 13.978, 14.036),
         ("commentaire,", 14.106, 14.745), ("et", 14.838, 14.965), ("abonnez-vous !", 15.012, 15.79)]
def out_t(ts):
    for a, b, o in VOP:
        if a - 0.01 <= ts <= b + 0.01: return o + ts - a
    return None
TW = sorted([(w, out_t(s)) for w, s, e in WORDS], key=lambda x: x[1])
GROUPS = [["Regardez", "bien", "ma", "main…"], ["Et", "hop !"], ["La", "Nymphali", "VMAX,"], ["notée", "neuf."], ["On", "recommence…"],
          ["La", "Nymphali", "ex"], ["Terastal", "Festival,"], ["notée", "neuf", "et", "demi."], ["Et", "la", "dernière…"], ["La", "Nymphali", "ex"],
          ["30", "ans,"], ["neuf", "aussi !"], ["Laquelle", "vous", "gardez ?"], ["Dites-le-moi", "en", "commentaire,"], ["et", "abonnez-vous !"]]
E.KEY = {"main…", "hop !", "VMAX,", "neuf.", "Terastal", "Festival,", "demi.", "dernière…", "30", "ans,", "aussi !", "gardez ?", "commentaire,", "abonnez-vous !"}
CAPS = []; k = 0
for g in GROUPS:
    seg = []
    for gw in g:
        while TW[k][0] != gw: k += 1
        seg.append((TW[k][1], gw)); k += 1
    CAPS.append(seg)
CAPS = [(seg[0][0] - 0.04, (CAPS[i + 1][0][0] - 0.04) if i + 1 < len(CAPS) else DUR, seg) for i, seg in enumerate(CAPS)]
CAPS = [(a, min(b, a + 2.2), s) for a, b, s in CAPS]

# ---------------------------------------------------------------- habillage
STICK = [(0.25, C1 - 0.05, "regarde bien !", 540, 330, -5), (C1 + 0.05, C1 + 1.3, "et hop !", 560, 330, 4),
         (C3 + 0.05, C3 + 1.1, "ta-da !", 540, 330, -4), (11.9, DUR, "laquelle tu gardes ?", 540, 300, -3)]
BADGES = [(2.05, C2 - 0.05, "9", "N-MINT", 860, 1230),            # VMAX seule
          (5.6, 8.35, "9.5", "MINT", 880, 560),                   # Terastal (carte du haut)
          (9.9, 11.85, "9", "NEUF", 830, 1560)]                   # 30 ans (carte du bas)
PLATES = [(2.0, C2 + 0.6, "Nymphali VMAX", "2021", 1700), (5.35, 8.35, "Nymphali ex", "Terastal Festival", 1700),
          (9.95, 11.85, "Nymphali ex", "édition 30 ans", 1700)]
NUMS = [(12.0, "1", 330, 560), (12.15, "2", 560, 1000), (12.3, "3", 330, 1450)]
FLASHES = [C1, C3]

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
    for (a, num, x, y) in NUMS:
        if t >= a:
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
    for (a, b, hide), st in zip(SEGS, starts):
        frs = M.frames(a, b - a + 0.05, fps=FPS)
        hider = M.Hider(frs[min(8, len(frs) - 1)]) if hide else None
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
