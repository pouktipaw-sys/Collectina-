import json, subprocess, numpy as np, wave
S = "/tmp/claude-0/s/692842284258/scratchpad"
SR = 48000; TEMPO = 1.0; VO_OFF = 0.3
def load(path, ss=None, t=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + ["-i", path] + (["-t", str(t)] if t else []) + ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()
x = load(f"{S}/build/vo_parts_v1.wav")
W = json.load(open(f"{S}/build/vo_words_v1.json"))
# passages retirés à la demande (temps de vo_parts_v1) : phrase « Petit à petit … ensemble. » et le rire après « l'élu »
CUTS = [(13.40, 16.40), (17.95, 18.43)]
W = [w for w in W if not any(a <= w[0] < b for a, b in CUTS)]
W = [[18.46, w[1], w[2]] if w[2] == "entre" else w for w in W]
# chunks: split where gap > 0.12, and at the take junction before "entre"
chunks = [[W[0]]]
for a, b in zip(W, W[1:]):
    if b[0] - a[1] > 0.12 or b[2].startswith("entre"): chunks.append([b])
    else: chunks[-1].append(b)
out = []; warp = []; pos = 0.0
fade = int(0.025 * SR)
for k, c in enumerate(chunks):
    s0 = max(0, c[0][0] - 0.05); e0 = c[-1][1] + 0.07
    if k + 1 < len(chunks): e0 = min(e0, chunks[k + 1][0][0] - 0.03)
    seg = x[int(s0 * SR):int(e0 * SR)].copy()
    seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    warp.append((s0, pos)); warp.append((e0, pos + (e0 - s0)))
    out.append(seg); pos += e0 - s0
    if k + 1 < len(chunks):
        last = c[-1][2]
        g = 0.30 if last.endswith((".", "?", "!")) else 0.15 if last.endswith(",") else 0.10
        if chunks[k + 1][0][2].startswith("entre"): g = 0.14
        out.append(np.zeros(int(g * SR), np.float32)); pos += g
y = np.concatenate(out)
# room tone bed from a quiet stretch of the original file (avoids dead digital silence)
rt = load(f"{S}/../../../../../root/.claude/uploads/8d9e1ea8-27bc-5369-a5ef-317c6ae30100/70b67652-2.m4a", 9.45, 1.3)
rt = np.tile(rt, int(len(y) / len(rt)) + 1)[:len(y)]
y = y + rt * 0.9
tmp = f"{S}/build/vo_tmp.wav"
with wave.open(tmp, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
    f"highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,equalizer=f=3000:t=q:w=1.2:g=2,loudnorm=I=-14:TP=-1.5:LRA=9",
    "-ar", str(SR), "-ac", "1", f"{S}/build/vo_parts.wav"], check=True)
warp = [(a + VO_OFF, b / TEMPO + VO_OFF) for a, b in warp]
def wf(t):
    if t <= warp[0][0]: return t - warp[0][0] + warp[0][1]
    for (a0, b0), (a1, b1) in zip(warp, warp[1:]):
        if t <= a1: return b0 + (t - a0) * (b1 - b0) / max(a1 - a0, 1e-6)
    return warp[-1][1] + (t - warp[-1][0])
json.dump(warp, open(f"{S}/build/warp.json", "w"))
NW = [[round(wf(s + VO_OFF) - VO_OFF, 3), round(wf(e + VO_OFF) - VO_OFF, 3), w] for s, e, w in W]
json.dump(NW, open(f"{S}/build/vo_words.json", "w"), ensure_ascii=False)
print("old", W[-1][1], "new", NW[-1][1], "chunks", len(chunks))
