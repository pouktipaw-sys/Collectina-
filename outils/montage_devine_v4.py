"""Devine la carte, v4 : la v3 (motion design pop v2, photos nettes, SA voix pour l'intro) avec 2 changements demandés :
  1. SA vraie voix partout (intro et noms des Pokémon, prises de la v3) : pas de voix IA ;
  2. un bruitage de CHRONO (tic-tac) pendant les 3 indices de chaque carte, qui accélère sur la fin, puis le « ding » de la révélation.
Usage : DEVINE_S=dossier python3 montage_devine_v4.py SORTIE.mp4 [--preview]
  (NOMS_IA=noms.mp3 : option, remplace les noms par une voix IA ; seulement si l'utilisatrice le demande.
   Le 22/12 elle l'a demandé avec SA voix clonée « POUK vraie voix » : montage/devine/noms_voix_pouk.mp3,
   NOMS_BORNES=0-0.66,0.78-1.26,1.42-2.16,2.23-2.84,2.94-3.45,3.46-4.18)
  Version du 23/12 (à sa demande) : INTRO_IA=montage/devine/intro_morjinho_swag_v2.mp3 INTRO_VITESSE=1.34
   NOMS_IA=montage/devine/noms_collectina.mp3 NOMS_BORNES=0-0.72,0.74-1.22,1.22-2.0,2.0-2.68,2.68-3.47,3.47-4.27
   NOM_6=montage/devine/nom_givrali_collectina.mp3 (écrit « Jjivrali » pour qu’elle dise bien « Jivrali »)
"""
import math, os, subprocess, sys, wave
import numpy as np
import montage_devine_v2 as V2
import montage_devine_v3 as V3
from montage_devine_v2 import CARDS, INTRO, SEG, CLUE, T_END, FPS, W, H, PREVIEW, D
from montage_devine import MUSIC

# Indices « pour les pros » (demandés le 23/12), du plus dur au plus facile ; remplacent ceux de la v1 (« je suis tout rose »...)
INDICES_PRO = {
    "grodoudou": ["Type Normal / Fée depuis la 6G", "J'évolue avec une Pierre Lune", "N°040 du Pokédex national"],
    "groudon": ["Talent : Sécheresse", "Capacité signature : Lame Pangéenne", "Primo-Résurgence avec l'Orbe Rouge"],
    "psykokwak": ["Talent : Moiteur ou Ciel Gris", "J'évolue au niveau 33", "N°054, le Pokémon d'Ondine"],
    "goupix": ["Talent caché : Sécheresse", "Ma forme d'Alola est de type Glace", "J'évolue avec une Pierre Feu"],
    "xerneas": ["Talent : Aura Féerique", "Capacité signature : Géo-Contrôle", "Mascotte de Pokémon X"],
    "givrali": ["Talent caché : Corps Gel", "J'évolue près d'un Rocher Glacé", "Évolution d'Évoli de type Glace"],
}
for _i, _c in enumerate(CARDS): CARDS[_i] = (*_c[:4], INDICES_PRO[_c[0]])   # même liste que montage_devine_v2.CARDS
OUT = sys.argv[1] if len(sys.argv) > 1 else f"{D}/devine_v4.mp4"
NOMS = os.environ.get("NOMS_IA")
SR = 44100

def _load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def split_names(x, n=6):
    """Découpe le fichier en n mots, aux n-1 plus longs silences."""
    k = int(0.01 * SR); e = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, "same")); on = e > max(e.max() * 0.04, 1e-4)
    runs, i = [], 0                       # silences (début, fin)
    while i < len(on):
        if not on[i]:
            j = i
            while j < len(on) and not on[j]: j += 1
            runs.append((i, j)); i = j
        else: i += 1
    idx = np.nonzero(on)[0]; first, last = idx[0], idx[-1]
    gaps = sorted([r for r in runs if r[0] > first and r[1] < last], key=lambda r: r[1] - r[0], reverse=True)[:n - 1]
    cuts = sorted(gaps); bounds, s = [], first
    for a, b in cuts: bounds.append((s, a)); s = b
    bounds.append((s, last + 1))
    pad = int(0.03 * SR)
    return [x[max(0, a - pad):b + pad] for a, b in bounds]

def chrono():
    """Tic-tac de chrono pendant les indices (0,5 s puis 0,25 s sur les 2 dernières secondes) ; tic aigu, tac grave."""
    out = np.zeros(int(T_END * SR), np.float32); tt = np.arange(int(0.05 * SR)) / SR
    def click(f): return (np.sin(2 * math.pi * f * tt) * np.exp(-tt * 90) + 0.3 * np.random.default_rng(int(f)).normal(0, 1, len(tt)) * np.exp(-tt * 300)).astype(np.float32)
    tic, tac = click(2600), click(1700)
    for i in range(len(CARDS)):
        s0 = INTRO + i * SEG; t = s0 + (0.9 if i == 0 else 0.25); k = 0; end = s0 + 3 * CLUE - 0.1   # carte 1 : pas de tic-tac sur la fin de l'intro
        while t < end:
            sig = tic if k % 2 == 0 else tac; a = int(t * SR); out[a:a + len(sig)] += 0.16 * sig[:len(out) - a]
            t += 0.25 if t > end - 2.0 else 0.5; k += 1
    return out

def her(n, a, b):
    """Un extrait de SA voix (son nettoyé du rush), avec petits fondus."""
    with wave.open(f"{V3.WAV}/IMG_{n}.wav") as w:
        sr0, ch = w.getframerate(), w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    x = x.reshape(-1, ch).mean(1); seg = x[int(a * sr0):int(b * sr0)]
    seg = np.interp(np.arange(0, len(seg), sr0 / SR), np.arange(len(seg)), seg).astype(np.float32)
    f = int(0.03 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    return seg * 1.2

def _ia(x):
    """Extrait de voix IA : départ juste avant le son (sans couper la 1re consonne), fondus doux, niveau régulier."""
    on = np.nonzero(np.abs(x) > 0.003)[0]; x = x[max(0, on[0] - int(0.04 * SR)):on[-1] + int(0.06 * SR)].copy() if len(on) else x.copy()
    f = min(int(0.015 * SR), len(x) // 4); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    return x / (np.abs(x).max() + 1e-9) * 0.7

def build_audio(path):
    vo = np.zeros(int(T_END * SR), np.float32)
    def put(t, sig): s = int(t * SR); vo[s:s + len(sig)] += sig[:len(vo) - s]
    if os.environ.get("INTRO_IA"):                                # intro : sa voix IA (demandée : « morjinho swag »)
        x = _load(os.environ["INTRO_IA"]); sp = float(os.environ.get("INTRO_VITESSE", "1"))   # ex. 1.34 (demandé le 23/12)
        if sp != 1:
            x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={sp}",
                                              "-f", "f32le", "-"], input=x.tobytes(), capture_output=True).stdout, np.float32).copy()
        put(0.15, _ia(x))
    else:
        put(0.15, her(*V3.VO_INTRO))                              # intro : sa vraie voix
    if NOMS:                                                      # option voix IA (non utilisée par défaut)
        x = _load(NOMS); b = os.environ.get("NOMS_BORNES")       # « a-b,a-b,... » en s (horodatage ElevenLabs) ; sinon découpe aux silences
        parts = [x[int(float(u) * SR):int(float(v) * SR)] for u, v in (p.split("-") for p in b.split(","))] if b else split_names(x)
        names = [_ia(_load(os.environ[f"NOM_{k + 1}"])) if os.environ.get(f"NOM_{k + 1}") else _ia(nm) for k, nm in enumerate(parts)]
    else:                                                         # noms : sa voix (prises de la v3)
        names = [her(*v) for v in V3.VO_NAMES]
    for i, nm in enumerate(names): put(INTRO + i * SEG + 3 * CLUE + 0.15, nm)
    vo.astype(np.float32).tofile(f"{D}/vo_v4.f32")
    sfx = (V2.V1.sfx_track().astype(np.float32)[:len(vo)] + chrono()); sfx.tofile(f"{D}/sfx_v4.f32")
    fc = [f"[0:a]atrim=0:{T_END},volume=0.28,afade=t=out:st={T_END - 1.5}:d=1.5[mu]", "[1:a]anull[vo]", "[2:a]anull[fx]",
          "[vo][mu][fx]amix=inputs=3:normalize=0,alimiter=limit=0.95[a]"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", MUSIC, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", f"{D}/vo_v4.f32",
                    "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", f"{D}/sfx_v4.f32", "-filter_complex", ";".join(fc), "-map", "[a]",
                    "-t", str(T_END), "-c:a", "pcm_s16le", path], check=True)

if __name__ == "__main__":
    wav = f"{D}/audio_v4.wav"; build_audio(wav)
    enc = ["-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "slow", "-crf", "26" if PREVIEW else "17", "-pix_fmt", "yuv420p"]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wav, *enc, "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f_ in range(int(T_END * FPS)):
        p.stdin.write(V2.frame(f_ / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    print(OUT, T_END)
