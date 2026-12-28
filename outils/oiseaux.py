"""Ambiance « oiseaux + brise » synthétisée (pas de fichier d'oiseaux, pas de crédits ElevenLabs) : python3 oiseaux.py sortie.wav durée [graine]"""
import sys, wave, numpy as np
SR = 48000
def chirp(rng):
    out = []
    kind = rng.integers(3)
    for _ in range(rng.integers(2, 7)):
        d = rng.uniform(0.04, 0.12); n = int(d * SR); x = np.linspace(0, 1, n)
        if kind == 0: f = rng.uniform(3200, 4200) + rng.uniform(1200, 2400) * x            # montée
        elif kind == 1: f = rng.uniform(5200, 6400) - rng.uniform(1500, 2800) * x ** 0.7  # descente
        else: f = rng.uniform(3800, 4800) + 500 * np.sin(2 * np.pi * rng.uniform(25, 45) * x * d)   # trille
        ph = 2 * np.pi * np.cumsum(f) / SR
        env = np.sin(np.pi * x) ** 1.5
        out += [env * (np.sin(ph) + 0.12 * np.sin(2 * ph)), np.zeros(int(rng.uniform(0.03, 0.09) * SR))]
    return np.concatenate(out) * rng.uniform(0.25, 0.6)
def ambiance(dur, seed=3):
    rng = np.random.default_rng(seed); n = int(dur * SR)
    w = rng.standard_normal(n); b = np.cumsum(w); b -= np.convolve(b, np.ones(4801) / 4801, "same")   # brise : bruit sourd et doux
    b = b / (np.abs(b).max() + 1e-9) * 0.05 * (0.7 + 0.3 * np.sin(2 * np.pi * np.arange(n) / SR / 7.3))
    a = b.copy(); t = rng.uniform(0.2, 1.0)
    while t < dur - 1:
        c = chirp(rng); i = int(t * SR); a[i:i + len(c)] += c[:max(0, n - i)] * (0.55 if rng.random() < 0.5 else 0.3)   # près / loin
        t += rng.uniform(0.6, 2.4)
    return a / (np.abs(a).max() + 1e-9) * 0.5
if __name__ == "__main__":
    x = ambiance(float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 3)
    with wave.open(sys.argv[1], "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
