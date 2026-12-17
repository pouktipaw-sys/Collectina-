# Remplace la voix off par la voix ElevenLabs (tts/pouk_v3.mp3) et recale le montage dessus.
# Écrit build/vo_parts.wav, build/vo_words.json, build/warp.json (mêmes formats que vo_smooth.py).
import sys, json, subprocess, difflib, re, numpy as np, wave
S = "/tmp/claude-0/s/692842284258/scratchpad"; SR = 48000; VO_OFF = 0.3
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout, np.float32).copy()
TW = json.load(open(sys.argv[2]))
TW = [w for w in TW if w[0] != ":"]  # ponctuation seule : on la rattache au mot précédent
for i, w in enumerate(TW):
    if w[0] == "?": TW[i - 1][0] += " ?"; TW[i - 1][2] = w[2]
TW = [w for w in TW if w[0] != "?"]
TW[[w[0] for w in TW].index("mission")][0] = "mission,"
# pauses naturelles entre les phrases (le modèle enchaîne trop vite)
def quiet(t0, t1):
    a, b = int(t0 * SR), int(t1 * SR); f = int(0.01 * SR)
    best, bi = 9, a
    for k in range(a, max(a + 1, b - f), f // 2):
        r = float(np.sqrt((x[k:k + f] ** 2).mean())) if k + f <= len(x) else 0
        if r < best: best, bi = r, k + f // 2
    return bi / SR
cuts = []
for i in range(len(TW) - 1):
    w = TW[i][0]
    g = 0.30 if w.endswith((".", "?")) else 0.12 if w.endswith((",")) or w == "mission," else 0
    if g: cuts.append((quiet(TW[i][2] - 0.06, TW[i + 1][1] + 0.06), g))
out, pos, prev = [], 0, 0.0
fade = int(0.008 * SR)
shift = []
for c, g in cuts + [(len(x) / SR, 0)]:
    seg = x[int(prev * SR):int(c * SR)].copy()
    if len(seg) > 2 * fade: seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    out.append(seg); out.append(np.zeros(int(g * SR), np.float32)); shift.append((c, g)); prev = c
y = np.concatenate(out)
def tnew(t):
    add = 0
    for c, g in shift:
        if t > c: add += g
    return t + add
NWt = [[round(tnew(s), 3), round(tnew(e), 3), w] for w, s, e in TW]
tmp = f"{S}/build/vo_tmp.wav"
with wave.open(tmp, "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", "highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", str(SR), "-ac", "1", f"{S}/build/vo_parts.wav"], check=True)
# mots de la vraie voix (temps v1) = même sélection que vo_smooth.py
W = json.load(open(f"{S}/build/vo_words_v1.json"))
CUTS = [(13.40, 16.40), (17.95, 18.43)]
W = [w for w in W if not any(a <= w[0] < b for a, b in CUTS)]
def norm(t):
    t = t.lower().strip(",.?:! ")
    return {"naphalie": "nymphali", "terrestal": "terastal", "x": "ex", "clémax": "vmax", "il": "elle", "exposé": "exposée", "la": "le" if False else "la"}.get(t, t)
# fusion des apostrophes de whisper (J + 'ai)
OW = []
for s, e, w in W:
    if w.startswith("'") and OW: OW[-1] = [OW[-1][0], e, OW[-1][2] + w]
    else: OW.append([s, e, w])
OW = [[s, e, {"l'élu": "l'élue"}.get(w, w)] for s, e, w in OW]
a = [norm(w) for _, _, w in OW]; b = [norm(w) for _, _, w in NWt]
pairs = []
for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
    for k in range(blk.size): pairs.append((OW[blk.a + k], NWt[blk.b + k]))
warp, la, lb = [], -1, -1
for o, n in pairs:
    for (ta, tb) in ((o[0], n[0]), (o[1], n[1])):
        ta += VO_OFF; tb += VO_OFF
        if ta > la + 1e-3 and tb > lb + 1e-3: warp.append((ta, tb)); la, lb = ta, tb
json.dump(warp, open(f"{S}/build/warp.json", "w"))
NWj = [[s, e, ("entre" if w == "Entre" else w)] for s, e, w in NWt]
json.dump(NWj, open(f"{S}/build/vo_words.json", "w"), ensure_ascii=False)
print("mots appariés", len(pairs), "/", len(OW), "durée voix", round(len(y) / SR, 2), "pauses", len(cuts))
print("non appariés v1:", [OW[i][2] for i in range(len(OW)) if not any(p[0] is OW[i] for p in pairs)])
