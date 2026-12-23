"""Jeu « Garde, échange ou vends ? » (23/12) : 3 slabs, le spectateur choisit pour chacune (G, É ou V) en commentaire.
Ses propres choix ne sont pas inventés : à ajouter seulement si elle les donne. Usage : python3 jeu_garde_echange_vends.py [--preview]"""
from jeux_commun import *
CARDS = ["xerneas", "groudon", "grodoudou"]; WS = 500
HOOK, SEG, Q0, STEP = 2.4, 4.6, 1.0, 0.8
END = HOOK + SEG * len(CARDS); DUR = END + 3.2
SL = {n: slab(n, WS) for n in CARDS}; SM = {n: slab(n, 300) for n in CARDS}
def box(txt, on):
    f = st.luck(62); tw = int(f.getlength(txt)); w, h = max(290, tw + 60), 120
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 12, w + 8, h + 12], 34, fill=(120, 20, 80, 120))
    d.rounded_rectangle([0, 0, w, h], 34, fill=st.HOT if on else (255, 255, 255), outline=(255, 255, 255) if on else st.HOT, width=7)
    t = st.text_img(txt, f, (255, 255, 255) if on else st.PURPLE); im.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2)); return im
LAB = ["GARDE", "ÉCHANGE", "VENDS"]; BX = {(k, on): box(l, on) for k, l in enumerate(LAB) for on in (0, 1)}; BPOS = [(190, 1560), (540, 1560), (890, 1560)]
T = big("GARDE, ÉCHANGE", 105); T2 = big("OU VENDS ?", 120); STK = st.sticker_img("à toi de choisir")
QST = st.neon_img("toi tu fais quoi ?", 76); NAME = {n: big(INFO[n][0], 100) for n in CARDS}; NUM = {i: small(f"{i + 1}/3") for i in range(3)}
FIN = st.neon_img("dis-moi en comm' :", 72); FIN2 = big("G, É OU V ?", 110); ABO = st.sticker_img("abonne-toi")
def boxes(fr, t, t0, roll):
    for k in range(3):
        on = roll is not None and k == roll
        st.paste_c(fr, BX[(k, on)], *BPOS[k], scale=st.pop_in(t, t0 + 0.1 * k) * (1.08 if on else 1.0), angle=(-3, 2, -2)[k])
def frame(t):
    fr = BG.copy()
    if t < HOOK:
        for k, (n, x, y, a) in enumerate([("groudon", 260, 980, 10), ("grodoudou", 820, 980, -10), ("xerneas", 540, 940, 0)]):
            p = st.ease_out_back(st.clamp((t - 0.2 - 0.08 * k) / 0.35), 1.6); st.paste_c(fr, SM[n], x, y + (1 - p) * 300, scale=max(p, .01) * 1.15, angle=a)
        st.paste_c(fr, T, 540, 200, scale=st.pop_in(t, 0, 0.3, 1.8), angle=-3); st.paste_c(fr, T2, 540, 350, scale=st.pop_in(t, 0.1, 0.3, 1.8), angle=-3)
        st.paste_c(fr, STK, 780, 480, scale=st.pop_in(t, 0.4), angle=6); boxes(fr, t, 0.6, None); return fr
    if t < END:
        i = int((t - HOOK) // SEG); t0 = HOOK + i * SEG; n = CARDS[i]; tl = t - t0
        p = st.ease_out_back(st.clamp(tl / 0.3), 1.8); st.paste_c(fr, SL[n], 540, 860, scale=0.8 + 0.2 * p, angle=(1 - p) * 8)
        st.paste_c(fr, NAME[n], 540, 210, scale=st.pop_in(t, t0, 0.25, 2.0), angle=-3); st.paste_c(fr, NUM[i], 930, 110)
        roll = int((tl - Q0) / 0.2) % 3 if Q0 <= tl < Q0 + 3 * STEP else None   # la surbrillance tourne pendant le compte
        boxes(fr, t, t0, roll)
        if tl < Q0 + 3 * STEP: countdown(fr, t, t0 + Q0, STEP, y=1790)
        else: st.paste_c(fr, QST, 540, 1790, scale=st.pop_in(t, t0 + Q0 + 3 * STEP, 0.3, 1.8), angle=-2)
        return fr
    for k, (n, x, y, a) in enumerate([("groudon", 260, 980, 10), ("grodoudou", 820, 980, -10), ("xerneas", 540, 940, 0)]):
        p = st.ease_out_back(st.clamp((t - END - 0.08 * k) / 0.35), 1.6); st.paste_c(fr, SM[n], x, y + (1 - p) * 300, scale=max(p, .01) * 1.15, angle=a)
    st.paste_c(fr, FIN, 540, 200, scale=st.pop_in(t, END, 0.3, 1.8), angle=-3); st.paste_c(fr, FIN2, 540, 350, scale=st.pop_in(t, END + 0.2, 0.3, 1.8), angle=-3)
    boxes(fr, t, END, None); st.paste_c(fr, ABO, 540, 1790, scale=st.pop_in(t, END + 0.6), angle=-5); return fr
sfx = Sfx(DUR); sfx.put(0.2, whoosh())
for i in range(len(CARDS)):
    t0 = HOOK + i * SEG; sfx.put(t0, whoosh()); sfx.ticks(t0 + Q0, STEP); sfx.put(t0 + Q0 + 3 * STEP, pop(0.4))
sfx.put(END, whoosh())
if __name__ == "__main__": render(frame, DUR, sfx, f"{R}/jeux/garde_echange_vends.mp4")
