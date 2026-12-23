"""Jeu « Mémoire flash » (23/12) : 6 slabs à mémoriser, une disparaît, laquelle ? 2 manches (la 2e mélangée). Usage : python3 jeu_memoire_flash.py [--preview]"""
from jeux_commun import *
ORDER1 = ["grodoudou", "groudon", "psykokwak", "goupix", "xerneas", "givrali"]
ORDER2 = ["givrali", "goupix", "groudon", "xerneas", "grodoudou", "psykokwak"]   # manche 2 : mélangée après la mémorisation
POS = [(195, 760), (540, 760), (885, 760), (195, 1380), (540, 1380), (885, 1380)]
WS = 290; SL = {n: slab(n, WS) for n in ORDER1}; GL = {n: slab(n, WS, glow=True) for n in ORDER1}; BL = blank(WS)
# manches : (début, ordre à mémoriser, ordre montré, carte disparue, pas du compte)
ROUNDS = [(2.2, ORDER1, ORDER1, "psykokwak", 0.7), (9.4, ORDER1, ORDER2, "goupix", 0.6)]
def times(t0, step): m0 = t0 + 0.3; q = m0 + 3 * step + 0.2; q0 = q + 0.35; rv = q0 + 3 * step + 0.1; return m0, q, q0, rv
END = 16.9; DUR = END + 3.0
T = big("MÉMOIRE", 150); T2 = big("FLASH", 150); STK = st.sticker_img("t'as 3 secondes")
MEMO = big("MÉMORISE !", 110); QST = st.neon_img("laquelle a disparu ?", 72); LVL = {0: small("manche 1/2"), 1: small("manche 2/2 : mélangé !")}
NAME = {n: big(INFO[n][0], 95) for n in ORDER1}; FIN = st.neon_img("t'as eu les 2 ?", 80); ABO = st.sticker_img("abonne-toi")
def grid(fr, order, t, t0, missing=None, glow_t=None):
    for k, n in enumerate(order):
        x, y = POS[k]; p = st.ease_out_back(st.clamp((t - t0 - 0.05 * k) / 0.3), 1.7)
        if n == missing:
            if glow_t is None or t < glow_t: st.paste_c(fr, BL, x, y, scale=max(p, .01))
            else: st.paste_c(fr, GL[n], x, y, scale=1.0 + 0.12 * st.ease_out_back(st.clamp((t - glow_t) / 0.3), 2.5))
        else: st.paste_c(fr, SL[n], x, y, scale=max(p, .01), alpha=0.55 if glow_t is not None and t >= glow_t else 1.0)
def frame(t):
    fr = BG.copy()
    if t < ROUNDS[0][0]:
        grid(fr, ORDER1, t, 0.2)
        st.paste_c(fr, T, 540, 190, scale=st.pop_in(t, 0, 0.3, 1.8), angle=-3); st.paste_c(fr, T2, 540, 350, scale=st.pop_in(t, 0.1, 0.3, 1.8), angle=-3)
        st.paste_c(fr, STK, 820, 450, scale=st.pop_in(t, 0.4), angle=6); return fr
    for i, (t0, mem, show, miss, step) in enumerate(ROUNDS):
        nxt = ROUNDS[i + 1][0] if i + 1 < len(ROUNDS) else END
        if not (t0 <= t < nxt): continue
        m0, q, q0, rv = times(t0, step)
        if t < q:
            grid(fr, mem, t, t0); st.paste_c(fr, MEMO, 540, 270, scale=st.pop_in(t, t0, 0.3, 2.0), angle=-3)
            st.paste_c(fr, LVL[i], 540, 130, scale=st.pop_in(t, t0)); countdown(fr, t, m0, step, y=1790)
        else:
            grid(fr, show, t, q, missing=miss, glow_t=rv)
            if t < rv:
                st.paste_c(fr, QST, 540, 270, scale=st.pop_in(t, q, 0.3, 1.8), angle=-3); countdown(fr, t, q0, step, y=1790)
            else:
                st.paste_c(fr, NAME[miss], 540, 270, scale=st.pop_in(t, rv, 0.3, 2.2), angle=-3)
                st.flash_sparkles(fr, t, rv, *POS[show.index(miss)])
        return fr
    te = t - END; grid(fr, ORDER1, t, END)
    st.paste_c(fr, FIN, 540, 270, scale=st.pop_in(t, END, 0.3, 1.8), angle=-3)
    st.paste_c(fr, ABO, 540, 1790, scale=st.pop_in(te, 0.5), angle=-5); return fr
sfx = Sfx(DUR); sfx.put(0.2, whoosh())
for t0, mem, show, miss, step in ROUNDS:
    m0, q, q0, rv = times(t0, step); sfx.put(t0, whoosh()); sfx.ticks(m0, step); sfx.put(q, whoosh()); sfx.ticks(q0, step); sfx.put(rv, ding())
sfx.put(END, whoosh())
if __name__ == "__main__": render(frame, DUR, sfx, f"{R}/jeux/memoire_flash.mp4")
