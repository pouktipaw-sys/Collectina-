"""Son Collectina : voix off + bruitages (whoosh, pop, carillon) + musique douce qui baisse sous la voix."""
import subprocess, wave, numpy as np

SR = 48000

def load(path, start=None, dur=None, loudnorm=True):
    """Charge un fichier audio en mono float32 (48 kHz). loudnorm = volume homogène (-14 LUFS)."""
    cmd = ["ffmpeg", "-v", "error"]
    if start is not None: cmd += ["-ss", str(start)]
    cmd += ["-i", path]
    if dur is not None: cmd += ["-t", str(dur)]
    if loudnorm: cmd += ["-af", "loudnorm=I=-14:TP=-1.5"]
    cmd += ["-vn", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()

class Mix:
    def __init__(self, dur, sfx=1.0):
        self.sfx = sfx   # volume des bruitages (whoosh, pop, carillon) : 1 = normal, 0.3 = très léger (ASMR)
        self.dur = dur; self.n = int(dur * SR); self.x = np.zeros(self.n, np.float32); self.rng = np.random.default_rng(1)

    def add(self, sig, t, fade=0.012):
        sig = sig.copy(); f = min(len(sig) // 4, int(fade * SR))
        if f: sig[:f] *= np.linspace(0, 1, f); sig[-f:] *= np.linspace(1, 0, f)
        s = int(t * SR)
        if s < 0: sig = sig[-s:]; s = 0   # son qui commencerait avant 0 s (ex. whoosh d'un flash tout au début) : on coupe le début
        if s >= self.n or not len(sig): return
        self.x[s:s + len(sig)] += sig[:self.n - s]

    def voice_pieces(self, vo, pieces):
        """pieces = [(début_source, fin_source, position_dans_la_vidéo), ...] : recolle des morceaux de voix."""
        for a, b, o in pieces: self.add(vo[int(a * SR):int(b * SR)], o)

    def whoosh(self, t, d=0.5, g=0.2):
        L = int(d * SR); x = self.rng.standard_normal(L).astype(np.float32); env = np.sin(np.linspace(0, np.pi, L)) ** 2
        y = np.zeros(L, np.float32); al = np.linspace(0.02, 0.35, L); acc = 0.0
        for i in range(L): acc += al[i] * (x[i] - acc); y[i] = acc
        self.add(y / (np.abs(y).max() + 1e-9) * env * g * self.sfx, t, 0)

    def pop(self, t, g=0.13, f0=1000):
        tt = np.arange(int(0.09 * SR)) / SR
        self.add((np.sin(2 * np.pi * (f0 * tt + 2500 * tt ** 2)) * np.exp(-tt * 45) * g * self.sfx).astype(np.float32), t, 0)

    def chime(self, t, g=0.07):
        for k, f in enumerate([1318.5, 1568, 2093, 2637]):
            tt = np.arange(int(0.8 * SR)) / SR
            self.add((np.sin(2 * np.pi * f * tt) * np.exp(-tt * 5) * g * self.sfx).astype(np.float32), t + k * 0.06, 0)

    def transition(self, t0, t1):
        """Bruitages de la transition bulle : whoosh à l'entrée, whoosh + carillon à la sortie."""
        self.whoosh(t0 - 0.05, 0.6, 0.25); self.whoosh(t1 - 0.35, 0.5, 0.18); self.chime(t1 - 0.05)

    def write(self, path, music=None, music_vol=0.30):
        """Écrit le mix stéréo. Avec music : musique douce en boucle, baissée automatiquement sous la voix."""
        tmp = path + ".tmp.wav"
        with wave.open(tmp, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(self.x, -1, 1) * 32767).astype(np.int16).tobytes())
        if music:
            fc = (f"[1:a]atrim=0:{self.dur},volume={music_vol},afade=t=out:st={max(0, self.dur - 0.8)}:d=0.8[m];[0:a]asplit[v][sc];"
                  "[m][sc]sidechaincompress=threshold=0.02:ratio=10:attack=20:release=300[md];[v][md]amix=inputs=2:normalize=0,alimiter=limit=0.95")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-stream_loop", "-1", "-i", music, "-filter_complex", fc, "-ar", str(SR), "-ac", "2", path], check=True)
        else:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-ac", "2", path], check=True)
        import os; os.remove(tmp)
