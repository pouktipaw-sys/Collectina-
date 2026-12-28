"""Lecture des rushs et encodage. Toujours un aperçu (--preview) avant le rendu HD."""
import subprocess, numpy as np, cv2
from PIL import Image
from .style import W, H

def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration",
                          "-of", "default=nw=1", path], capture_output=True, text=True).stdout
    d = dict(l.split("=", 1) for l in out.split() if "=" in l)
    return {"duration": float(d.get("duration", 0)), "fps": d.get("r_frame_rate")}

def frames(path, t0, dur, fps=30, size=(W, H), crop=None, speed=1.0):
    """Images RGB (numpy) d'un rush, recadrées en vertical plein écran (la rotation du téléphone est gérée par ffmpeg).
    crop = (cx, cy, zoom) : recadrage fixe fait dans la source à pleine définition (ex. 4K), centré sur (cx, cy) en fraction,
    gardant 1/zoom de l'image : bien plus net que d'agrandir l'image déjà réduite."""
    t0 = max(0.0, round(t0, 4))   # align_cuts peut donner -1e-16 : ffmpeg ne rend alors aucune image
    pre = ""
    if crop:
        cx, cy, z = crop
        pre = (f"crop=iw/{z}:ih/{z}:min(max(iw*{cx}-iw/{z}/2\\,0)\\,iw-iw/{z}):min(max(ih*{cy}-ih/{z}/2\\,0)\\,ih-ih/{z}),")
    slow = f"setpts=PTS/{speed},framerate={fps}," if speed != 1.0 else ""   # ralenti doux (images fondues), dur = durée APRÈS ralenti
    vf = f"{slow}fps={fps},{pre}scale={size[0]}:{size[1]}:force_original_aspect_ratio=increase:flags=lanczos,crop={size[0]}:{size[1]}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-i", path, "-t", str(dur), "-vf", vf, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, size[1], size[0], 3)

def sharpen(fr):
    """Netteté douce (les rushs téléphone sont souvent un peu mous)."""
    return cv2.addWeighted(fr, 1.25, cv2.GaussianBlur(fr, (0, 0), 1.6), -0.25, 0)

def sharpness(fr):
    """Score de netteté (Laplacien) : pour choisir les passages où la carte est nette (pas pendant la mise au point)."""
    return cv2.Laplacian(cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY), cv2.CV_64F).var()

class Encoder:
    def __init__(self, out, audio, fps=30, preview=True):
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                                   "-i", audio, "-c:v", "libx264", "-preset", "veryfast" if preview else "slow", "-crf", "23" if preview else "17",
                                   "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    def write(self, im):
        self.p.stdin.write((im.convert("RGB") if isinstance(im, Image.Image) else Image.fromarray(im)).tobytes())
    def close(self):
        self.p.stdin.close(); self.p.wait()
