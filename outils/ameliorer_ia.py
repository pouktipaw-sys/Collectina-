"""Amélioration « IA » d'un rush basse définition : recadre chaque plan, l'agrandit avec Real-ESRGAN
(realesr-general-x4v3, réseau compact, CPU) puis le ramène en 1080x1920. Un clip mp4 par plan.
Usage : python3 ameliorer_ia.py SOURCE.mp4 POIDS.pth DOSSIER_SORTIE ZOOM  a:b:cx:cy [a:b:cx:cy ...]
  (cx, cy = centre du recadrage en fraction de l'image ; le recadrage garde 1/ZOOM de l'image, en 9:16)
Le module esr.py (RRDBNet / SRVGGNetCompact en pur PyTorch) doit être dans le PYTHONPATH.
"""
import sys, os, subprocess, numpy as np, torch
from PIL import Image
import esr
torch.set_num_threads(os.cpu_count() or 4)
src, weights, out_dir, zoom = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
m = esr.load_compact(weights)
_one = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
import io; w, h = Image.open(io.BytesIO(_one)).size   # taille après rotation du téléphone (ffmpeg tourne l'image)
for spec in sys.argv[5:]:
    a, b, cx, cy = map(float, spec.split(":"))
    out = f"{out_dir}/{os.path.splitext(os.path.basename(src))[0]}_{a:.2f}.mp4"
    if os.path.exists(out): continue
    cw, ch = int(w / zoom) // 2 * 2, int(h / zoom) // 2 * 2
    x0 = int(min(max(w * cx - cw / 2, 0), w - cw)); y0 = int(min(max(h * cy - ch / 2, 0), h - ch))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-i", src, "-t", f"{b - a + 0.1:.3f}", "-vf", f"fps=30,crop={cw}:{ch}:{x0}:{y0}",
                          "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    frs = np.frombuffer(raw, np.uint8).reshape(-1, ch, cw, 3)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
    for f in frs:
        y = esr.upscale(m, np.ascontiguousarray(f))
        enc.stdin.write(np.array(Image.fromarray(y).resize((1080, 1920), Image.LANCZOS)).tobytes())
    enc.stdin.close(); enc.wait(); os.replace(out + ".tmp.mp4", out); print("ok", out, len(frs), flush=True)
