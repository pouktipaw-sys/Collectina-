"""Jeu « Trouve l'intrus » (23/12) : 4 slabs, une ne va pas avec les autres. 3 manches, raisons vérifiables sur ses slabs
(étiquettes SFG : Glaceon VMAX, notes 9 / 9.5 ; Groudon seul légendaire du lot). Usage : python3 jeu_trouve_intrus.py [--preview]"""
import os
os.environ.setdefault("FOND", "nymphali")
os.environ.setdefault("CARTES_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "montage", "slabs_23-12"))
from jeux_commun import *
# v2 (23/12) : ses 12 nouveaux slabs (jamais montrés avant), 3 manches : facile, moyenne, piège pour les pros
NOMS = {"mewtwo": "MEWTWO", "zapdos": "ÉLECTHOR", "mew_fr": "MEW", "m_amphinobi": "MÉGA-AMPHINOBI", "givrali_vstar": "GIVRALI VSTAR",
        "nymphali": "NYMPHALI", "m_gardevoir": "MÉGA-GARDEVOIR", "mew_ex": "MEW EX", "m_dracolosse": "MÉGA-DRACOLOSSE", "zekrom": "ZEKROM",
        "m_dracaufeu_x": "MÉGA-DRACAUFEU X", "magicarpe": "MAGICARPE"}
ROUNDS = [(["mewtwo", "zapdos", "m_amphinobi", "mew_fr"], "m_amphinobi", "pas de la 1re génération !"),
          (["givrali_vstar", "mew_ex", "nymphali", "m_gardevoir"], "mew_ex", "pas une évolution !"),
          (["m_dracolosse", "zekrom", "magicarpe", "m_dracaufeu_x"], "magicarpe", "pas de type Dragon !")]
POS = [(300, 800), (780, 800), (300, 1440), (780, 1440)]; WS = 330
HOOK, SEG, Q0, STEP, RV = 2.3, 6.6, 0.8, 0.8, 3.4
DUR = HOOK + SEG * len(ROUNDS) + 3.0; END = HOOK + SEG * len(ROUNDS)
NAMES = set(n for r in ROUNDS for n in r[0]); SL = {n: slab(n, WS) for n in NAMES}; GL = {n: slab(n, WS, glow=True) for n in NAMES}
T = big("TROUVE", 150); T2 = big("L'INTRUS", 150); STK = st.sticker_img("spécial pros")
QST = st.neon_img("laquelle est l'intrus ?", 70); WHY = {r[1]: st.neon_img(r[2], 68) for r in ROUNDS}
NUM = {i: small(f"manche {i + 1}/3") for i in range(3)}; NAME = {r[1]: big(NOMS[r[1]], 100 if len(NOMS[r[1]]) < 10 else 80) for r in ROUNDS}
FIN = st.neon_img("t'as trouvé les 3 ?", 80); ABO = st.sticker_img("abonne-toi")
def grid(fr, order, t, t0, intrus=None, rv=None):
    for k, n in enumerate(order):
        x, y = POS[k]; p = st.ease_out_back(st.clamp((t - t0 - 0.06 * k) / 0.3), 1.7)
        if rv is not None and t >= rv:
            if n == intrus: st.paste_c(fr, GL[n], x, y, scale=1.0 + 0.12 * st.ease_out_back(st.clamp((t - rv) / 0.3), 2.5), angle=-3)
            else: st.paste_c(fr, SL[n], x, y, scale=0.94, alpha=0.45)
        else: st.paste_c(fr, SL[n], x, y, scale=max(p, .01))
def frame(t):
    fr = BG.copy()
    if t < HOOK:
        grid(fr, ROUNDS[0][0], t, 0.2)
        st.paste_c(fr, T, 540, 190, scale=st.pop_in(t, 0, 0.3, 1.8), angle=-3); st.paste_c(fr, T2, 540, 350, scale=st.pop_in(t, 0.1, 0.3, 1.8), angle=-3)
        st.paste_c(fr, STK, 770, 455, scale=st.pop_in(t, 0.4), angle=6); return fr
    if t < END:
        i = int((t - HOOK) // SEG); t0 = HOOK + i * SEG; order, intrus, _ = ROUNDS[i]; rv = t0 + RV
        grid(fr, order, t, t0, intrus, rv); st.paste_c(fr, NUM[i], 540, 120, scale=st.pop_in(t, t0))
        if t < rv:
            st.paste_c(fr, QST, 540, 290, scale=st.pop_in(t, t0, 0.3, 1.8), angle=-3); countdown(fr, t, t0 + Q0, STEP, y=1800)
        else:
            st.paste_c(fr, NAME[intrus], 540, 280, scale=st.pop_in(t, rv, 0.3, 2.2), angle=-3)
            st.paste_c(fr, WHY[intrus], 540, 1800, scale=st.pop_in(t, rv + 0.25, 0.3, 1.8), angle=-2)
            st.flash_sparkles(fr, t, rv, *POS[order.index(intrus)])
        return fr
    grid(fr, ROUNDS[2][0], t, END)
    st.paste_c(fr, FIN, 540, 280, scale=st.pop_in(t, END, 0.3, 1.8), angle=-3)
    st.paste_c(fr, ABO, 540, 1800, scale=st.pop_in(t, END + 0.5), angle=-5); return fr
sfx = Sfx(DUR); sfx.put(0.2, whoosh())
for i in range(len(ROUNDS)):
    t0 = HOOK + i * SEG; sfx.put(t0, whoosh()); sfx.ticks(t0 + Q0, STEP); sfx.put(t0 + RV, ding())
sfx.put(END, whoosh())
if __name__ == "__main__": render(frame, DUR, sfx, f"{R}/jeux/trouve_l_intrus.mp4")
