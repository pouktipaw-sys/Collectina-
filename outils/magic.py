# Effet « la main passe, la carte apparaît » sur IMG_1699
import sys, os, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quads import QUADS
SRC = "/root/.claude/uploads/8d9e1ea8-27bc-5369-a5ef-317c6ae30100/4ce1a68b-IMG_1699.mp4"
SW, SH = 720, 1280
REF = None
def frames(t0, dur, fps=30):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(t0), "-i", SRC, "-t", str(dur), "-vf", f"fps={fps},scale={SW}:{SH}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, SH, SW, 3).copy()
_orb = cv2.ORB_create(3000)
def homog(src_rgb, dst_rgb):
    """H qui envoie les coordonnées de src vers dst."""
    a = cv2.cvtColor(src_rgb, cv2.COLOR_RGB2GRAY); b = cv2.cvtColor(dst_rgb, cv2.COLOR_RGB2GRAY)
    ka, da = _orb.detectAndCompute(a, None); kb, db = _orb.detectAndCompute(b, None)
    m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(da, db)
    m = sorted(m, key=lambda x: x.distance)[:400]
    pa = np.float32([ka[x.queryIdx].pt for x in m]); pb = np.float32([kb[x.trainIdx].pt for x in m])
    H, _ = cv2.findHomography(pa, pb, cv2.RANSAC, 4.0)
    return H
def card_masks(H):
    """Masques (float 0..1) des 3 cartes dans le repère du segment, en tenant compte de l'empilement."""
    ms = {}
    for k, q in QUADS.items():
        p = cv2.perspectiveTransform(np.float32([q]), H)[0]
        m = np.zeros((SH, SW), np.uint8); cv2.fillPoly(m, [np.int32(p)], 255)
        ms[k] = m
    m30 = ms["30"]; mv = cv2.bitwise_and(ms["vmax"], cv2.bitwise_not(m30)); m95 = cv2.bitwise_and(ms["95"], cv2.bitwise_not(cv2.bitwise_or(ms["vmax"], m30)))
    out = {}
    for k, m in (("95", m95), ("vmax", mv), ("30", m30)):
        m = cv2.dilate(m, np.ones((9, 9), np.uint8)); out[k] = cv2.GaussianBlur(m, (0, 0), 2.0).astype(np.float32) / 255
    return out
def plate_from(ref, allmask):
    """Table vide : surface lisse ajustée sur les pixels de table (hors cartes)."""
    small = cv2.resize(ref, (90, 160), interpolation=cv2.INTER_AREA).astype(np.float32)
    ms = cv2.resize(allmask, (90, 160)) < 0.02
    yy, xx = np.mgrid[0:160, 0:90]; X = xx[ms] / 90; Y = yy[ms] / 160
    A = np.stack([np.ones_like(X), X, Y, X * X, X * Y, Y * Y, X ** 3, Y ** 3], 1)
    gy, gx = np.mgrid[0:SH, 0:SW]; GX = gx / SW; GY = gy / SH
    B = np.stack([np.ones_like(GX), GX, GY, GX * GX, GX * GY, GY * GY, GX ** 3, GY ** 3], -1)
    pl = np.zeros((SH, SW, 3), np.float32)
    for c in range(3):
        coef, *_ = np.linalg.lstsq(A, small[..., c][ms], rcond=None); pl[..., c] = B @ coef
    rng = np.random.default_rng(1); pl += rng.normal(0, 1.2, pl.shape)
    return np.clip(pl, 0, 255)
def hand_mask(fr, ref):
    d = np.abs(fr.astype(np.int16) - ref.astype(np.int16)).max(-1)
    m = (d > 28).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    return m

def inpaint_plate(ref, mask_u8):
    """Table reconstituée sous la carte (inpainting à basse résolution, lisse, + léger grain)."""
    s = 4
    small = cv2.resize(ref, (SW // s, SH // s), interpolation=cv2.INTER_AREA)
    ms = cv2.resize(mask_u8, (SW // s, SH // s), interpolation=cv2.INTER_NEAREST)
    ms = cv2.dilate(ms, np.ones((3, 3), np.uint8))
    bgr = cv2.cvtColor(small, cv2.COLOR_RGB2BGR)
    pb = cv2.inpaint(bgr, ms, 25, cv2.INPAINT_TELEA)
    pb = cv2.GaussianBlur(pb, (0, 0), 3)
    pl = cv2.resize(cv2.cvtColor(pb, cv2.COLOR_BGR2RGB), (SW, SH), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    pl += np.random.default_rng(2).normal(0, 1.0, pl.shape)
    return np.clip(pl, 0, 255)

def detect_card(ref, margin=150):
    g = cv2.cvtColor(ref, cv2.COLOR_RGB2HSV)
    card = ((g[..., 1] > 70) | (g[..., 2] < 90)).astype(np.uint8) * 255
    card = cv2.morphologyEx(card, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); card = cv2.morphologyEx(card, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(card); k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); cm = (lab == k).astype(np.uint8) * 255
    cnt, _ = cv2.findContours(cm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); (cx, cy), (w, h), ang = cv2.minAreaRect(max(cnt, key=cv2.contourArea))
    box = cv2.boxPoints(((cx, cy), (w + margin, h + margin), ang)).astype(np.int32)
    m = np.zeros(ref.shape[:2], np.uint8); cv2.fillPoly(m, [box], 255)
    return m

class Hider:
    """Cache la carte unique de la fin (table vide), en suivant la caméra et en laissant passer la main."""
    def __init__(self, ref):
        self.ref = ref; self.mask = detect_card(ref)
        self.plate = inpaint_plate(ref, self.mask)
        self.H = np.eye(3); self.feather = cv2.GaussianBlur(self.mask, (0, 0), 18).astype(np.float32) / 255
    def __call__(self, fr):
        try:
            H = homog(self.ref, fr)
            if H is not None and abs(H[0, 0] - 1) < 0.04 and abs(H[1, 1] - 1) < 0.04 and abs(H[0, 2]) < 60 and abs(H[1, 2]) < 60: self.H = H
        except Exception: pass
        wr = cv2.warpPerspective(self.ref, self.H, (SW, SH), borderMode=cv2.BORDER_REPLICATE)
        wp = cv2.warpPerspective(self.plate, self.H, (SW, SH), borderMode=cv2.BORDER_REPLICATE)
        wm = cv2.warpPerspective(self.feather, self.H, (SW, SH))
        d = np.abs(fr.astype(np.int16) - wr.astype(np.int16)).max(-1)
        hm = (d > 32).astype(np.uint8) * 255
        hm = cv2.morphologyEx(hm, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)); hm = cv2.morphologyEx(hm, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))
        # ne garder que les grosses zones (la main), pas les petits écarts de recalage
        n, lab, st, _ = cv2.connectedComponentsWithStats(hm); keep = np.zeros_like(hm)
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] > 6000: keep[lab == i] = 255
        hmf = cv2.GaussianBlur(keep, (0, 0), 4).astype(np.float32) / 255
        h = (wm * (1 - hmf))[..., None]
        return (fr * (1 - h) + wp * h).astype(np.uint8)
