"""Moteur de montage Collectina : un « plan » (fichier Python) décrit la vidéo, ce module la fabrique.

Utilisation :
    python3 -m collectina.montage plans/mon_plan.py sortie.mp4 --preview          # aperçu rapide
    python3 -m collectina.montage plans/mon_plan.py sortie.mp4 --still 1.5,6.2    # images fixes pour vérifier
    python3 -m collectina.montage plans/mon_plan.py sortie.mp4                    # rendu HD (après validation)
(à lancer depuis le dossier outils/)

Variables d'un plan (seule SHOTS est obligatoire) :
    SHOTS        [(rush.mp4, début, fin), ...]  dans l'ordre de la vidéo d'origine
    TAIL         secondes où la dernière image est tenue (défaut 0)
    VOICE        fichier de voix ; VOICE_PIECES [(début_src, fin_src, position), ...] (défaut : toute la voix à 0.3 s)
    WORDS        [(mot, début_src), ...]  horodatage mot par mot de la voix (transcrire.py ou ElevenLabs)
    GROUPS       [[mot, ...], ...]  découpage des sous-titres ; KEY = mots en rose
    STICKERS     [(t0, t1, texte, x, y, angle)]
    BADGES       [(t0, t1, note, label, x, y)]
    PLATES       [(t0, t1, titre, sous_titre)]
    NUMS         [(t0, t1, numéro, x, y)]  pastilles « candidate »
    TRANSITIONS  [(t0, t1, [ligne1, ligne2])]  transition bulle (DA maison)
    FLASHES      [t, ...]  flash rose + étincelles
    LOGO         (t0, t1)  logo Collectina en intro
    ENDCARD      dict(t0=..., title=..., subtitle=..., rows=[...], cta=...)  (+ t1=... optionnel : fin de la carte)
    NEON         [(t0, t1, [ligne, ...])] ou (t0, t1, lignes, y, taille)  titre néon rose (défaut y=330, taille 150)
    EXTRA_CAPS   [(t0, t1, [(t, mot), ...])]  sous-titres déjà horodatés (ex. bêtisier, son du rush)
    AUDIO_CLIPS  [(fichier, début_src, fin_src, position)]  sons en plus de la voix (ex. bêtisier)
    CAP_CUTS     [t, ...]  instants où un sous-titre en cours disparaît (ex. début d'un plan « mystère »)
    SUBSCRIBE    t  sticker « abonne-toi » à partir de t
    MUSIC        musique de fond douce (baisse sous la voix) ; MUSIC_VOL (0.30)
    CROPS        {index_plan: (cx, cy, zoom)}  recadrage fixe fait dans la source pleine définition (net)
    HOOK(fr, shot_index, t_src) -> fr   traitement d'image optionnel (ex. cacher une carte)
    EXTRA_DRAW(ov, t)  habillage maison du plan, dessiné sous le cadre néon (sans bruitage)
    SPEED        ralenti des images (ex. 0.65) ; chaque plan (rush, a, b) dure b - a À L'ÉCRAN et montre (b - a) × SPEED s du rush
    SFX_VOL      volume des bruitages maison (défaut 1 ; 0.3 = très léger, pour l'ASMR)
    VOICE_NORM   False : la voix (ou le son des rushs) n'est pas renormalisée au chargement (défaut True)
"""
import sys, os, math, runpy
from PIL import Image
from . import style as S, audio as A, rendu as R

FPS = 30

def cut_times(shots):
    """Instants (dans la vidéo montée) où commence chaque plan, et durée totale."""
    st = []; t = 0.0
    for _, a, b in shots: st.append(t); t += b - a
    return st, t

def _timed_words(P):
    pieces = P.get("VOICE_PIECES") or [(0, 9999, 0.3)]
    def out_t(ts):
        for a, b, o in pieces:
            if a - 0.01 <= ts <= b + 0.01: return o + ts - a
    tw = [(w, out_t(s)) for w, s in P.get("WORDS", [])]
    return sorted([x for x in tw if x[1] is not None], key=lambda x: x[1])

EXIT = 0.40   # la bulle commence à tomber ~0,32 s avant sa fin : la coupe doit être faite avant

def align_cuts(shots, transitions):
    """Si une coupe tombe pendant la sortie d'une transition, on l'avance sous la bulle
    (le plan suivant commence plus tôt dans son rush), pour que la bulle s'ouvre sur le bon plan."""
    shots = [list(x) for x in shots]
    for (ta, tb, _) in transitions:
        t = 0.0
        for i in range(len(shots) - 1):
            t += shots[i][2] - shots[i][1]
            limit = tb - EXIT
            if limit < t <= tb + 0.05 and t - limit > 0.01:
                d = min(t - limit, shots[i + 1][1], shots[i][2] - shots[i][1] - 0.1)
                shots[i][2] -= d; shots[i + 1][1] -= d
                break
    return [tuple(x) for x in shots]

def build(P):
    shots = P["SHOTS"]; starts, total = cut_times(shots)
    dur = P.get("DUR", total + P.get("TAIL", 0))
    S.KEY = set(P.get("KEY", ()))
    caps = S.build_caps(_timed_words(P), P.get("GROUPS", []), dur) if P.get("WORDS") else []
    caps = sorted(caps + list(P.get("EXTRA_CAPS", [])), key=lambda c: c[0])
    trans = P.get("TRANSITIONS", [])
    caps = [c for c in caps if not any(a - 0.05 <= c[0] < b - 0.2 for a, b, _ in trans)]  # pas de sous-titres sur une transition
    caps = [(a, min([b] + [ta + 0.1 for ta, tb, _ in trans if a < ta]), s) for a, b, s in caps]
    caps = [(a, min([b] + [c for c in P.get("CAP_CUTS", ()) if a < c]), s) for a, b, s in caps]   # sous-titre coupé net à ces instants
    return starts, dur, caps

def overlay(P, t, dur, caps):
    ov = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))
    if P.get("LOGO"):
        a, b = P["LOGO"]
        if a <= t < b:
            p = S.ease_out_back(S.clamp((t - a) / 0.5), 1.8); out = S.clamp((t - (b - 0.25)) / 0.25)
            S.paste_c(ov, S.logo_img(), S.W / 2, 820 + math.sin(t * 2.5) * 8, scale=0.6 + 0.4 * p, alpha=S.clamp((t - a) / 0.2) * (1 - out))
    for st in P.get("STICKERS", []): S.draw_sticker(ov, t, *st)
    for bd in P.get("BADGES", []): S.draw_badge(ov, t, *bd)
    for (a, b, num, x, y) in P.get("NUMS", []):
        if a <= t < b: S.paste_c(ov, S.badge_img(num, "CANDIDATE"), x, y, scale=S.pop_in(t, a) * 0.8)
    onplate = any(S.draw_plate(ov, t, *pl) for pl in P.get("PLATES", []))
    S.draw_caption(ov, t, caps, y=1480 if onplate else 1560)
    if P.get("SUBSCRIBE") is not None and t >= P["SUBSCRIBE"]:
        a = P["SUBSCRIBE"]; S.paste_c(ov, S.sticker_img("abonne-toi"), S.W / 2, 1760 + math.sin((t - a) * 4) * 6, scale=1.1 * S.pop_in(t, a), angle=-4)
    for ne in P.get("NEON", []):
        a, b, lines = ne[:3]; y0, sz = (list(ne[3:5]) + [330, 150][len(ne[3:5]):])
        if a <= t < b:
            out = S.clamp((t - (b - 0.15)) / 0.15)
            for k, ln in enumerate(lines):
                S.paste_c(ov, S.neon_img(ln, sz), S.W / 2, y0 + k * sz * 1.13, scale=S.ease_out_back(S.clamp((t - a - 0.08 * k) / 0.3), 2.2), alpha=1 - out)
    for f in P.get("FLASHES", []): S.flash_sparkles(ov, t, f)
    if P.get("ENDCARD") and P["ENDCARD"]["t0"] <= t < P["ENDCARD"].get("t1", 1e9):
        e = dict(P["ENDCARD"]); e.pop("t1", None); ov.alpha_composite(S.endcard(t, e.pop("t0"), **e))
    for (a, b, lines) in P.get("TRANSITIONS", []):
        if a <= t < b: ov.alpha_composite(S.bubble_transition(t, a, b, lines))
    if P.get("EXTRA_DRAW"): P["EXTRA_DRAW"](ov, t)
    ov.alpha_composite(S.FRAME)
    return ov

def build_audio(P, path, dur):
    m = A.Mix(dur, P.get("SFX_VOL", 1.0))
    if P.get("VOICE"):
        vo = A.load(P["VOICE"], loudnorm=P.get("VOICE_NORM", True))
        m.voice_pieces(vo, P.get("VOICE_PIECES") or [(0, len(vo) / A.SR, 0.3)])
    for f, a, b, o in P.get("AUDIO_CLIPS", []): m.add(A.load(f, a, b - a), o, 0.015)
    if P.get("LOGO"): m.chime(P["LOGO"][0] + 0.1)
    for ne in P.get("NEON", []): m.chime(ne[0], 0.06)
    if P.get("ENDCARD"):   # entrée des lignes, du « vote en commentaire » et de l'« abonne-toi »
        e = P["ENDCARD"]; t0 = e["t0"]
        for k in range(len(e.get("rows", ()))): m.pop(t0 + 0.4 + k * 0.18, 0.12, 800 + k * 150)
        if e.get("cta", "vote en commentaire !"): m.pop(t0 + 1.15, 0.14, 1100)
        m.pop(t0 + 1.65, 0.14, 1200); m.chime(t0 + 1.65, 0.06)
    for a, b, _ in P.get("TRANSITIONS", []): m.transition(a, b)
    for f in P.get("FLASHES", []): m.whoosh(f - 0.3, 0.5, 0.2); m.chime(f)
    for st in P.get("STICKERS", []): m.pop(st[0], 0.12, 1000)
    for bd in P.get("BADGES", []): m.pop(bd[0], 0.14, 700)
    for nm in P.get("NUMS", []): m.pop(nm[0], 0.11, 850)
    if P.get("SUBSCRIBE") is not None: m.pop(P["SUBSCRIBE"], 0.14, 1100)
    m.write(path, P.get("MUSIC"), P.get("MUSIC_VOL", 0.30))

def render(plan_path, out, preview=True, stills=None):
    P = runpy.run_path(plan_path)
    P["SHOTS"] = align_cuts(P["SHOTS"], P.get("TRANSITIONS", []))
    starts, dur, caps = build(P)
    hook = P.get("HOOK")
    enc = None
    if not stills:
        aud = out + ".mix.wav"; build_audio(P, aud, dur); enc = R.Encoder(out, aud, FPS, preview)
    fi = 0; last = None
    for si, ((src, a, b), st) in enumerate(zip(P["SHOTS"], starts)):
        nfr = int(round((st + b - a) * FPS)) - int(round(st * FPS))
        need = (not stills) or any(st - 0.1 <= s < st + (b - a) + 0.1 for s in stills)
        frs = R.frames(src, a, b - a + 0.1, FPS, crop=(P.get("CROPS") or {}).get(si), speed=P.get("SPEED", 1.0)) if need else None
        for k in range(nfr):
            t = fi / FPS; fi += 1
            if stills and not any(abs(t - s) < 0.5 / FPS for s in stills): continue
            fr = frs[min(k, len(frs) - 1)]
            if hook: fr = hook(fr, si, a + k / FPS)
            im = Image.fromarray(R.sharpen(fr)).convert("RGBA"); im.alpha_composite(overlay(P, t, dur, caps)); last = im
            if stills:
                p = f"{os.path.splitext(out)[0]}_still_{t:.2f}.png"; im.convert("RGB").resize((360, 640)).save(p); print(p)
            else: enc.write(im)
    while not stills and fi < int(round(dur * FPS)):   # dernière image tenue, habillage toujours animé
        t = fi / FPS; fi += 1
        im = Image.fromarray(R.sharpen(fr)).convert("RGBA"); im.alpha_composite(overlay(P, t, dur, caps)); enc.write(im)
    if enc: enc.close(); os.remove(out + ".mix.wav")
    print("fini", out, round(dur, 2), "s")

if __name__ == "__main__":
    a = sys.argv[1:]
    st = [float(x) for x in a[a.index("--still") + 1].split(",")] if "--still" in a else None
    render(a[0], a[1], preview="--preview" in a, stills=st)
