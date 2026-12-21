"""Devine la carte, v3 : EXACTEMENT le montage v2 (motion design pop, indices, minutage, musique, bruitages),
avec 2 changements demandés par l'utilisatrice :
  1. sa VRAIE voix (son des rushs IMG_1774 à IMG_1780, nettoyé) à la place de la voix IA ;
  2. les photos des cartes refaites, nettes, à partir de ses rushs 4K (devine/*.png).
Pas de voix sur la fin (« t'en as trouvé combien ? » reste écrit) : elle n'a pas enregistré cette phrase.
Usage : DEVINE_S=dossier python3 montage_devine_v3.py SORTIE.mp4 [--preview]
  dossier/fonts : polices fontsource (archivo-black 5.3.1, inter 5.3.2, anton) ; dossier/devine : grodoudou.png, groudon.png...
  RUSHS_WAV (variable d'environnement) : dossier des sons nettoyés IMG_xxxx.wav (voir plans/golden_museum_2.py).
"""
import os, subprocess, sys
import numpy as np
import montage_devine_v2 as V2
from montage_devine_v2 import CARDS, INTRO, SEG, CLUE, OUTRO, T_END, FPS, W, H, PREVIEW, D
from montage_devine import MUSIC

OUT = sys.argv[1] if len(sys.argv) > 1 else f"{D}/devine_v3.mp4"
WAV = os.environ.get("RUSHS_WAV", "/tmp/claude-0/s/705508405350/scratchpad/gm/hd")
# sa voix : (rush, début, fin) ; ordre des cartes du montage : Grodoudou, Groudon, Psykokwak, Goupix, Xerneas, Givrali
VO_INTRO = (1774, 6.60, 9.50)                         # « Saurais-tu deviner quel est le Pokémon derrière ces cartes ? »
VO_NAMES = [(1779, 1.80, 3.10),                        # « C'est Grodoudou ! »
            (1775, 13.70, 14.60),                      # « Groudon ! »
            (1774, 11.95, 12.95),                      # « Psykokwak ! »
            (1776, 3.75, 6.05),                        # « Le petit Goupix »
            (1780, 2.00, 3.45),                        # « Et oui, c'était Xerneas ! »
            (1777, 8.60, 10.55)]                       # « Et oui, bravo, c'est Givrali ! »
assert [c[0] for c in CARDS] == ["grodoudou", "groudon", "psykokwak", "goupix", "xerneas", "givrali"]

def build_audio(path):
    parts = [(VO_INTRO, 0.15)] + [(VO_NAMES[i], INTRO + i * SEG + 3 * CLUE + 0.15) for i in range(len(CARDS))]
    sfx = V2.V1.sfx_track().astype(np.float32); sfx.tofile(f"{D}/sfx.f32")
    ins, fc = [], []
    for j, ((n, a, b), at) in enumerate(parts):
        ins += ["-i", f"{WAV}/IMG_{n}.wav"]
        fc.append(f"[{j}:a]atrim={a}:{b},asetpts=N/SR/TB,aresample=44100,afade=t=in:d=0.03,afade=t=out:st={max(0, b - a - 0.06)}:d=0.06,"
                  f"adelay={int(at * 1000)}:all=1[v{j}]")
    nv = len(parts)
    fc.append("".join(f"[v{j}]" for j in range(nv)) + f"amix=inputs={nv}:normalize=0,volume=1.2[vo]")
    fc.append(f"[{nv}:a]atrim=0:{T_END},volume=0.28,afade=t=out:st={T_END - 1.5}:d=1.5[mu]")
    fc.append(f"[{nv + 1}:a]aresample=44100[fx]")
    fc.append("[vo][mu][fx]amix=inputs=3:normalize=0,alimiter=limit=0.95[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-i", MUSIC, "-f", "f32le", "-ar", "44100", "-ac", "1", "-i", f"{D}/sfx.f32",
                    "-filter_complex", ";".join(fc), "-map", "[a]", "-t", str(T_END), "-c:a", "pcm_s16le", path], check=True)

if __name__ == "__main__":
    wav = f"{D}/audio_v3.wav"; build_audio(wav)
    enc = ["-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "slow", "-crf", "26" if PREVIEW else "17", "-pix_fmt", "yuv420p"]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wav, *enc, "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f_ in range(int(T_END * FPS)):
        p.stdin.write(V2.frame(f_ / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    print(OUT, T_END)
