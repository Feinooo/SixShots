# -*- coding: utf-8 -*-
"""
SIX SHOTS — bundle exclusif « HOLLYQUILL » (Noël 2026, Sheriff + couteau) : TOUS les sons, fabriqués ici.
Synthèse numpy faite maison : aucun enregistrement, aucun son repris d'un clip, d'un jeu ou d'un artiste.
Outils : audio/watergun_sons.py (ws) et audio/basique_sons.py (bs), importés tels quels (jamais modifiés).

    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I audio/hollyquill/hollyquill_sons.py [noms...]

Sortie (ici, dans audio/hollyquill/) : <nom>.wav (44,1 kHz, 16 bits, mono) + <nom>.png (enveloppe + spectrogramme)
+ SONS.md (durée, instants MESURÉS des transitoires comparés aux moments du contrat, crête, RMS, référence de niveau),
réécrit à chaque lancement à partir de tous les .wav présents (on peut ne refaire qu'un son).

Direction : docs/hollyquill/DIRECTION_ARTISTIQUE.md §4 ; moments : docs/hollyquill/CONTRAT_SONS.md (tables en
MAJUSCULES ci-dessous : changer les deux ensemble).

Univers : mécanique précieuse + hiver. Chaque timbre est un modèle physique simple :
  - grelots de traîneau : coque sphérique (5 modes inharmoniques 2,3-8 kHz, chacun doublé d'un jumeau désaccordé qui
    le fait frémir) frappée par sa bille, qui rebondit 2 à 5 fois de plus en plus vite et faiblement à chaque secousse ;
  - cloches cristallines : partiels presque harmoniques (1 / 2,01 / 3,03 / 4,16 ...) qui battent lentement ;
    glockenspiel : lame libre (1 / 2,756 / 5,404) + petit coup de maillet ; boîte à musique : lame de peigne (1 / 6,27)
    pincée par une goupille + la caisse en bois ;
  - neige poudreuse : souffle filtré + flux de micro-cristaux (impulsions de Poisson) ; neige qui crisse / gel :
    stick-slip (accrocs dont la cadence monte) ; glace qui craque : claquement très sec + fractures secondaires dans
    les 30 ms + « piou » dispersif (les aigus arrivent avant les graves) ; glace brisée : dizaines d'éclats ;
  - piquants (aiguilles sèches secouées) : flux de micro-tics colorés par de petits modes aigus très amortis ;
  - cliquets de la pomme de pin : modes de bois courts (+ un soupçon d'or).
Gamme : do majeur (les 6 ampoules / 6 balles = do ré mi sol la do, partout). Rien au-dessus de ~9 kHz (modes
plafonnés à 8,6 kHz, adoucissement final de bs.master). Une graine par élément (reproductible).
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True          # n'écrit rien dans audio/__pycache__ (on ne touche qu'à audio/hollyquill)
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.dirname(ICI)
_spec = importlib.util.spec_from_file_location("basique_sons", os.path.join(AUDIO, "basique_sons.py"))
bs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bs)
ws = bs.ws                               # le même module d'outils que bs (même hasard)

SR = ws.SR
T, piste, poser, bande, env, bruit = ws.T, ws.piste, ws.poser, ws.bande, ws.env, ws.bruit
norm, convol, forme_cloche, filtre_mobile = bs.norm, bs.convol, bs.forme_cloche, bs.filtre_mobile
etincelle, mat, corps, resonance = bs.etincelle, bs.mat, bs.corps, bs.resonance
SORTIE = ICI


# ============================================================ outils
def graine(g):
    """Remet le hasard à une graine fixe (ws.bruit, bs.resonance et nos fonctions puisent tous dans ws.rng)."""
    bs.graine(g)


def R():
    return ws.rng


def N(d):
    return int(round(d * SR))


def db(v):
    return 20 * np.log10(v + 1e-12)


_DEMI = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}


def hz(nom):
    """'C6' -> 1046,5 Hz (la 440) ; '#' pour un dièse."""
    k = _DEMI[nom[0]] + (1 if "#" in nom else 0) + 12 * (int(nom[-1]) - 4)
    return 440.0 * 2 ** (k / 12)


def ir_modes(fs, decs, amps, d, battement=0.0, jumeau=0.5, fmax=8600.0, phase0=False):
    """Réponse d'un objet frappé : sinus amortis (fréquence, constante de temps, poids), chacun doublé d'un jumeau
    désaccordé de « battement » (le métal frémit au lieu de biper). Rien au-dessus de fmax (pas de sifflement).
    phase0 : les modes partent de zéro (cloches, lames : attaque propre) ; sinon phase au hasard (chocs secs)."""
    t = T(d)
    ir = np.zeros_like(t)
    for f, dc, a in zip(fs, decs, amps):
        if f > fmax or a <= 0:
            continue
        ph = 0.0 if phase0 else R().random() * 2 * np.pi
        ir += a * np.sin(2 * np.pi * f * t + ph) * np.exp(-t / dc)
        if battement:
            f2 = f * (1 + battement * R().uniform(0.5, 1.0) * R().choice([-1, 1]))
            ph2 = 0.0 if phase0 else R().random() * 2 * np.pi
            ir += jumeau * a * np.sin(2 * np.pi * f2 * t + ph2) * np.exp(-t / (dc * 0.9))
    return ir


def excitation(coups, d, excit=0.00015):
    """Les coups (instant, force) : un minuscule coup de bruit (excit s) pour chacun, ou une impulsion pure (excit 0)."""
    ex = piste(d)
    for t, a in coups:
        if excit <= 0:
            i = N(t)
            if 0 <= i < len(ex):
                ex[i] += a
        else:
            poser(ex, bruit(0.002) * env(N(0.002), 0.00002, excit), t, a)
    return ex


def sonner(ir, coups, d, excit=0.00015):
    """Fait sonner un objet (sa réponse ir) à chacun des coups."""
    ex = excitation(coups, d, excit)
    return convol(ex, ir)[:len(ex)]


def impulsions(lam, puiss=1.3):
    """Flux de micro-impulsions (Poisson inhomogène : densité lam par seconde, un tableau), amplitudes très inégales
    (quelques grosses, beaucoup de petites) : grains de neige, tics de piquants, accrocs."""
    n = len(lam)
    out = np.zeros(n)
    tot = float(np.sum(lam))
    if tot <= 0:
        return out
    k = int(R().poisson(tot / SR))
    if k == 0:
        return out
    idx = R().choice(n, k, p=lam / tot)
    np.add.at(out, idx, R().exponential(1.0, k) ** puiss * R().choice([-1.0, 1.0], k))
    return out


class Mix:
    """Une piste : on y pose les couches (comme ws.poser) en gardant la trace de chacune (ligne du code, instant, gain,
    crête, énergie totale et énergie des 150 premières ms) : c'est ce qui sert à équilibrer (option --couches)."""

    def __init__(self, d):
        self.x = piste(d)
        self.couches = []

    def __call__(self, src, t0=0.0, gain=1.0):
        y = piste(len(self.x) / SR)
        poser(y, src, t0, gain)
        self.x += y
        self.couches.append((sys._getframe(1).f_lineno, t0, gain, np.max(np.abs(y)), np.sum(y ** 2),
                             np.sum(y[:N(0.15)] ** 2)))
        return self

    def rapport(self):
        e = sum(c[4] for c in self.couches) + 1e-12
        e150 = sum(c[5] for c in self.couches) + 1e-12
        crete = np.max(np.abs(self.x)) + 1e-12
        lignes = []
        for ligne, t0, gain, pk, en, en150 in sorted(self.couches, key=lambda c: -c[4]):
            lignes.append("    l.%4d  t=%.3f  gain %.3f  crête %6.1f dB  énergie %5.1f %%  (150 ms : %5.1f %%)"
                          % (ligne, t0, gain, db(pk / crete), 100 * en / e, 100 * en150 / e150))
        return "\n".join(lignes)


def lisse(e, fen=0.015):
    k = max(1, N(fen))
    return np.convolve(e, np.ones(k) / k, mode="same")


def souffle_cale(d, f0, f1, f2, pic, g, corps_grave=0.25, raideur=12.0):
    """Souffle de geste de bs (bande qui monte puis redescend), dont l'enveloppe est recalée sur une cloche qui culmine
    EXACTEMENT à pic x d (le bruit filtré, lui, a des bosses au hasard qui déplaceraient le sommet perçu) : on mesure
    l'enveloppe (lissée sur 20 ms, comme à la vérification, bande 150-4000 Hz), on corrige 3 fois, puis on décale de
    quelques ms pour que le maximum mesuré tombe pile."""
    x = bs.souffle_geste(d, f0, f1, f2, pic, g, corps_grave)
    n = len(x)
    cible = forme_cloche(n, pic, raideur)
    for _ in range(3):
        e = lisse(env_bande(x, (150, 4000)), 0.02)
        gain = np.clip(cible / (e / (e.max() + 1e-12) + 1e-3), 0, 4)
        x = x * lisse(gain, 0.008)
    return norm(caler_sommet(x, pic * d, (150, 4000)))      # le haut reste un peu plat : on finit par un décalage


def ralenti(t0, t1, n, acc):
    """n instants de t0 à t1, l'écart grandit de acc à chaque fois (quelque chose qui tourne et ralentit)."""
    if n < 2:
        return (round(t0, 4),)
    dt0 = (t1 - t0) * (acc - 1) / (acc ** (n - 1) - 1)
    out, t, dt = [], t0, dt0
    for _ in range(n):
        out.append(round(t, 4))
        t += dt
        dt *= acc
    return tuple(out)


# ============================================================ TIMBRES D'HIVER
# ---- grelots de traîneau
GRELOT = ([1.0, 1.53, 2.11, 2.74, 3.41],            # coque sphérique fendue : modes inharmoniques
          [0.20, 0.13, 0.09, 0.06, 0.04],
          [1.0, 0.85, 0.6, 0.42, 0.28])


def billes(t, force, n_min=2, n_max=5):
    """La bille qui rebondit dans le grelot après une secousse : 2 à 5 coups, de plus en plus rapprochés et faibles."""
    coups, dt, a = [], R().uniform(0.007, 0.018), force
    for _ in range(int(R().integers(n_min, n_max + 1))):
        coups.append((t, a))
        t += dt
        dt *= R().uniform(0.55, 0.85)
        a *= R().uniform(0.35, 0.7)
    return coups


def ir_grelot(f0, d=0.6, longueur=1.0):
    return ir_modes([f0 * r for r in GRELOT[0]], [dc * longueur for dc in GRELOT[1]], GRELOT[2], d,
                    battement=0.004, jumeau=0.5)


def grelots(d, secousses, n=6, f_lo=2300.0, f_hi=3600.0, g=3001, longueur=1.0, dispersion=0.008, presence=0.92,
            rebonds=(2, 5)):
    """Une grappe de n grelots secouée : secousses = [(instant, force)]. Chaque grelot (sa taille = sa hauteur) reçoit
    sa bille à chaque secousse, avec un petit retard au hasard ; + les micro-chocs des anneaux et de la lanière."""
    graine(g)
    out = piste(d)
    fs = np.sort(R().uniform(f_lo, f_hi, n))
    for k in range(n):
        coups = []
        for t, force in secousses:
            if R().random() > presence:
                continue
            coups += billes(t + abs(R().normal(0, dispersion)), force * R().uniform(0.45, 1.0), *rebonds)
        if coups:
            poser(out, sonner(ir_grelot(fs[k], min(0.8, d), longueur), coups, d))
    tics = piste(d)
    for t, force in secousses:
        for _ in range(3 + int(4 * force)):
            poser(tics, etincelle(3000, 9000, 0.0002, 0.003), t + abs(R().normal(0, dispersion * 1.5)),
                  force * R().uniform(0.2, 0.6))
    return norm(norm(out) + 0.12 * norm(tics))


# ---- cloches cristallines, glockenspiel, boîte à musique
CRISTAL = ([1.0, 2.012, 3.03, 4.16, 5.43, 6.79],     # presque harmonique, légèrement étiré (verre / petite cloche)
           [1.0, 0.5, 0.33, 0.2, 0.13, 0.09],
           [1.0, 0.16, 0.38, 0.14, 0.07, 0.04])


def cloche_cristal(f, d=1.2, dec=0.55, g=None, brillance=1.0, chaleur=0.0, frappe=0.25):
    """Cloche cristalline accordée sur f : partiels qui battent lentement + petit « tic » de frappe ;
    chaleur > 0 : l'octave grave (bourdon) dessous ; brillance : poids des partiels aigus."""
    if g is not None:
        graine(g)
    fs = [f * r for r in CRISTAL[0]]
    decs = [dec * k for k in CRISTAL[1]]
    amps = [a * (brillance if i else 1.0) for i, a in enumerate(CRISTAL[2])]
    x = norm(ir_modes(fs, decs, amps, d, battement=0.0012, jumeau=0.55, phase0=True))
    if chaleur:
        x += chaleur * norm(ir_modes([f * 0.5, f * 1.5], [dec * 1.5, dec * 0.6], [1.0, 0.3], d, 0.0008, 0.5,
                                     phase0=True))
    poser(x, etincelle(1800, 9000, 0.0003), 0, frappe)
    return norm(x)


GLOCK = ([1.0, 2.756, 5.404], [1.0, 0.28, 0.1], [1.0, 0.3, 0.1])     # lame libre aux deux bouts


def glock(f, d=0.8, dec=0.4, g=None, maillet=0.22):
    if g is not None:
        graine(g)
    x = norm(ir_modes([f * r for r in GLOCK[0]], [dec * k for k in GLOCK[1]], GLOCK[2], d, battement=0.0006,
                      jumeau=0.3, phase0=True))
    poser(x, etincelle(1500, 8000, 0.0003), 0, maillet)
    poser(x, mat(500, 2500, 0.002, 0.02), 0, maillet * 0.5)
    return norm(x)


BOITE = ([1.0, 2.0, 6.27], [1.0, 0.35, 0.08], [1.0, 0.07, 0.12])    # lame de peigne (encastrée à un bout)
CAISSE = ([262, 449, 718, 1093], [0.022, 0.016, 0.011, 0.008], [1.0, 0.8, 0.55, 0.35])   # la boîte en bois


def boite(f, d=0.8, dec=0.45, g=None):
    """Une note de boîte à musique : la goupille racle puis lâche la lame (petit « tic » + raclement de 4 ms),
    la lame sonne presque pure, la caisse en bois résonne un instant dessous."""
    if g is not None:
        graine(g)
    x = norm(ir_modes([f * r for r in BOITE[0]], [dec * k for k in BOITE[1]], BOITE[2], d, battement=0.0005,
                      jumeau=0.35, phase0=True))
    poser(x, etincelle(2500, 8500, 0.00025), 0, 0.2)
    poser(x, norm(bande(bruit(0.004), 1500, 5000, 0.3) * env(N(0.004), 0.0002, 0.0008)), 0, 0.10)
    poser(x, norm(ir_modes(*CAISSE, 0.1)), 0.0003, 0.10)
    return norm(x)


def eclat_cristal(f, dec=0.06, d=0.3):
    """Tout petit tintement cristallin (la touche « précieuse » d'une pièce mécanique)."""
    return norm(ir_modes([f, f * 2.012, f * 3.03], [dec, dec * 0.5, dec * 0.33], [1.0, 0.2, 0.25], d, 0.0012, 0.5,
                         phase0=True))


PAILLETTES = ("C7", "D7", "E7", "G7", "A7", "C8")


def paillettes(g, d, n=20, t_moy=0.2, t0=0.0, accorde=0.6, f_lo=3200.0, f_hi=7200.0, dec=(0.03, 0.10),
               uniforme=False, decroit=0.7):
    """Éclats dorés / paillettes / scintillement : petites notes brillantes très courtes (accordées dans la gamme,
    ou frottis 3-7 kHz), de plus en plus rares (loi exponentielle) et faibles."""
    graine(g)
    out = piste(d)
    for _ in range(n):
        t = t0 + (R().uniform(0, max(d - t0 - 0.06, 0.01)) if uniforme else R().exponential(t_moy))
        if t > d - 0.06:
            continue
        f = hz(PAILLETTES[int(R().integers(len(PAILLETTES)))]) if R().random() < accorde else R().uniform(f_lo, f_hi)
        dc = R().uniform(*dec)
        tin = ir_modes([f, f * 2.012, f * 2.76], [dc, dc * 0.4, dc * 0.3], [1.0, 0.12, 0.18], min(0.5, dc * 6),
                       0.0015, 0.4, phase0=True)
        a = R().uniform(0.35, 1.0) * max(0.05, 1 - decroit * (t - t0) / max(d - t0, 1e-3))
        poser(out, norm(tin), t, a)
    return norm(out)


def scintillement(g, d=0.3, notes=("C7", "E7", "G7"), ecart=0.03, dec=0.12, grains=0.4):
    """Petit scintillement : quelques notes de glockenspiel très rapprochées + des paillettes."""
    graine(g)
    out = piste(d)
    for i, nm in enumerate(notes):
        poser(out, glock(hz(nm), min(d, 0.6), dec, maillet=0.1), i * ecart, 1.0 - 0.15 * i)
    poser(out, paillettes(g + 1, d, 8, d * 0.4), 0, grains)
    return norm(out)


# ---- neige, gel, glace
def poudreuse(g, d=0.6, att=0.005, dec=0.12, clarte=1.0, grains=1.0, corps_=0.3, tenue=0.0):
    """Bouffée de neige poudreuse : souffle 0,9-5 kHz + air plus clair + micro-cristaux (impulsions dont la densité
    suit l'enveloppe) + la masse de neige (grave doux)."""
    graine(g)
    n = N(d)
    e = env(n, att, dec, tenue)
    s = bande(bruit(d), 900 * clarte, 5200 * clarte, 0.25) * e
    air = bande(bruit(d), 2800, 8000, 0.3) * env(n, att * 0.6, dec * 0.55, tenue)
    cris = bande(impulsions(2500.0 * e), 2500, 8000, 0.3)
    bas = bande(bruit(d), 160, 800, 0.3) * env(n, att * 1.5, dec * 0.6, tenue)
    return norm(norm(s) + 0.45 * norm(air) + 0.35 * grains * norm(cris) + corps_ * norm(bas))


def crissement(g, d, taux0=35.0, taux1=150.0, lo=900.0, hi=4200.0, grains=0.6):
    """Crissement de gel (la glace qui prend, la neige tassée) : stick-slip, une suite d'accrocs dont la cadence monte
    de taux0 à taux1 par seconde (on l'entend comme un grincement qui monte), chacun faisant sonner de petites
    résonances, + le grain de la neige tassée."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    taux = taux0 * (taux1 / taux0) ** (t / d)
    imp = np.zeros(n)
    tt = 0.0
    while True:
        i = int(tt * SR)
        if i >= n:
            break
        imp[i] += R().lognormal(0, 0.5)
        tt += (1.0 / taux[i]) * R().uniform(0.7, 1.3)
    fs = np.sort(R().uniform(lo, hi, 4))
    ir = ir_modes(fs, R().uniform(0.002, 0.006, 4), [1.0, 0.8, 0.6, 0.4], 0.03)
    cri = convol(imp, ir)[:n]
    gr = bande(impulsions(1800.0 * np.ones(n)), 1500, 6000, 0.3)
    forme = np.clip(t / 0.03, 0, 1) * np.clip((d - t) / 0.03, 0, 1)
    return norm((norm(cri) + grains * norm(gr)) * forme)


def craquement_glace(g, n=7, etale=0.030, pew=0.3, corps_=0.5, clarte=1.0, d=0.35):
    """Glace qui craque : claquement très sec (la fissure part), fractures secondaires dans les « etale » s qui font
    sonner de petites résonances vitreuses, « piou » dispersif de la plaque de glace, petit choc du bloc."""
    graine(g)
    out = piste(d)
    poser(out, etincelle(900, 9500, 0.00035, 0.006), 0, 1.0)
    coups = [(0.0, 1.0)] + [(float(min(R().exponential(etale / 2.5), etale * 1.5)), R().uniform(0.15, 0.6) * 0.8 ** i)
                            for i in range(n)]
    fs = np.sort(R().uniform(1700, 6800, 6)) * clarte
    ir = ir_modes(fs, R().uniform(0.004, 0.02, 6), R().uniform(0.4, 1.0, 6), 0.12)
    poser(out, norm(sonner(ir, coups, d, 0.00015)), 0, 0.75)
    for t, a in coups[1:]:
        poser(out, etincelle(1200, 9000, 0.0003, 0.004), t, 0.5 * a)
    tt = T(0.06)
    piou = ws.balayage_sin(5200 * clarte, 1100 * clarte, 0.06) * np.exp(-tt / 0.014) * (1 - np.exp(-tt / 0.0005))
    poser(out, piou, 0.001, pew)
    poser(out, corps(520, 260, 0.010, 0.06), 0, corps_)
    poser(out, mat(400, 2400, 0.004), 0, 0.4)
    return norm(out)


def glace_brisee(g, d=1.0, n=60, t_moy=0.12, f_lo=1800.0, f_hi=7000.0):
    """Glace qui se brise : le craquement, puis des dizaines d'éclats (3 modes vitreux courts chacun, moins « verre »
    que du verre : plus amortis), denses au début, + le souffle de l'éclatement."""
    graine(g)
    out = piste(d)
    eclats = []
    for _ in range(n):
        t = float(R().exponential(t_moy))
        if t > d - 0.08:
            continue
        f = R().uniform(f_lo, f_hi)
        ir = ir_modes([f, f * R().uniform(1.38, 1.62), f * R().uniform(2.05, 2.5)],
                      [R().uniform(0.008, 0.04), 0.012, 0.007], [1.0, 0.6, 0.35], 0.12)
        eclats.append((t, norm(ir), R().uniform(0.2, 1.0) * np.exp(-t / (d * 0.35))))
    bruit_ = bande(bruit(d), 1500, 8000, 0.3) * env(N(d), 0.001, 0.05)
    for t, ir, a in eclats:
        poser(out, ir, t, a)
    poser(out, norm(bruit_), 0, 0.5)
    poser(out, craquement_glace(g + 1, 5, 0.02, 0.2), 0, 1.0)
    return norm(out)


def plouf_neige(g):
    """Une douille qui tombe dans la neige : « pff » mat (petit choc étouffé + grains qui s'écrasent), sans tintement."""
    graine(g)
    d = 0.16
    out = piste(d)
    poser(out, mat(220, 1400, 0.014, 0.1, 0.0012), 0, 1.0)
    poser(out, corps(240, 130, 0.014, 0.08), 0, 0.45)
    poser(out, norm(bande(impulsions(4000.0 * env(N(0.06), 0.0005, 0.012)), 1200, 5500, 0.3)), 0, 0.35)
    poser(out, etincelle(2000, 6000, 0.0003, 0.004), 0, 0.12)
    return norm(out)


# ---- piquants, bois de pomme de pin
AIGUILLES = ([2950, 4210, 5480, 6900], [0.0016, 0.0012, 0.0009, 0.0007], [1.0, 0.8, 0.55, 0.35])


def piquants(g, d, profil, densite=3000.0, clarte=1.0, frot=0.35):
    """Froissement de piquants (aiguilles de pin sèches secouées) : un flux de micro-tics (densité = densite x profil,
    profil = tableau 0..1 qui suit le geste), chaque piquant qui en heurte un autre faisant sonner de minuscules modes
    aigus très amortis (3 longueurs d'aiguilles) ; + un frottement sec qui suit le même profil."""
    graine(g)
    n = N(d)
    p = np.zeros(n)
    m = min(n, len(profil))
    p[:m] = np.clip(profil[:m], 0, None)
    imp = impulsions(densite * p)
    choix = R().integers(0, 3, n)
    cl = np.zeros(n)
    for k in range(3):
        h = clarte * (0.85 + 0.15 * k)
        ir = ir_modes([f * h for f in AIGUILLES[0]], AIGUILLES[1], AIGUILLES[2], 0.012)
        cl += convol(imp * (choix == k), ir)[:n]
    cl += 0.4 * bande(imp, 2200, 8000, 0.3)
    mod = 0.6 + 0.4 * norm(bande(bruit(d), 0, 25, 0.5))
    fr = bande(bruit(d), 1300 * clarte, 6200, 0.3) * p * mod
    return norm(norm(cl) + frot * norm(fr))


def profil(d, f):
    """Tableau de profil (n échantillons) : f(u) avec u = 0..1 sur la durée."""
    return f(np.linspace(0, 1, N(d)))


POMME = ([768, 1312, 2047, 2954, 3870], [0.011, 0.0075, 0.005, 0.0035, 0.0025], [0.8, 1.0, 0.7, 0.45, 0.25])


def cliquet_bois(g, hauteur=1.0, or_=0.18):
    """Un cliquet du barillet « pomme de pin » : l'écaille de bois accroche puis lâche (2 coups à 2,4 ms), modes de bois
    courts, petit corps, un soupçon d'or (la pomme de pin est dorée)."""
    graine(g)
    d = 0.09
    out = piste(d)
    poser(out, etincelle(1500, 8000, 0.0003, 0.004), 0, 0.55)
    ir = ir_modes([f * hauteur for f in POMME[0]], POMME[1], POMME[2], d)
    poser(out, norm(sonner(ir, [(0.0, 1.0), (0.0024, 0.35)], d)), 0, 1.0)
    poser(out, corps(420 * hauteur, 260 * hauteur, 0.006, 0.04), 0, 0.22)
    if or_:
        poser(out, resonance(PETITES_HQ, 0.05, 0.8, hauteur=hauteur), 0.0003, or_)
    return norm(out)


# ============================================================ LE REVOLVER HOLLYQUILL (laque rouge, garnitures d'or)
# mêmes recettes que audio/basique_sons.py (tic d'attaque + modes de chaque pièce + masse), modes propres à cette
# arme (un peu plus longs et plus clairs : laque et or), + une touche cristalline à peine audible.
CARCASSE_HQ = ([771, 1139, 1602, 2243, 2952, 3790, 4668],
               [0.095, 0.080, 0.066, 0.050, 0.036, 0.026, 0.017],
               [0.70, 1.00, 0.90, 0.75, 0.55, 0.40, 0.28])
BARILLET_HQ = ([1318, 2029, 2811, 3702, 5021], [0.060, 0.046, 0.035, 0.024, 0.015], [0.80, 1.00, 0.80, 0.55, 0.35])
CHIEN_HQ = ([2934, 4012, 5281, 6412], [0.011, 0.0082, 0.006, 0.0044], [1.00, 0.85, 0.60, 0.40])
PETITES_HQ = ([3452, 4706, 5961], [0.006, 0.0046, 0.0033], [1.00, 0.75, 0.50])
LAITON = ([1153, 1862, 2964, 4391, 5810], [0.10, 0.21, 0.13, 0.075, 0.045], [0.35, 1.00, 0.60, 0.38, 0.18])


def chien_abattu_hq(g):
    """Le chien s'abat : clac sec, carcasse qui sonne, masse ; la garniture d'or tinte à peine (sol aigu)."""
    graine(g)
    d = 0.30
    out = piste(d)
    poser(out, etincelle(1500, 9500, 0.0005), 0, 0.85)
    poser(out, resonance(CHIEN_HQ, 0.08, excit=0.0003), 0.0003, 0.75)
    poser(out, resonance(CARCASSE_HQ, d, 0.9, -0.15), 0.0005, 0.42)
    poser(out, mat(250, 1600, 0.006), 0, 0.5)
    poser(out, corps(260, 115, 0.018, 0.12), 0, 0.45)
    poser(out, eclat_cristal(hz("G7"), 0.07), 0.0008, 0.16)
    return norm(out)


def chien_vide_hq(g):
    """Le chien s'abat sur une chambre vide : clic sec et creux, sans masse."""
    graine(g)
    d = 0.25
    out = piste(d)
    poser(out, etincelle(1600, 9500, 0.0004), 0, 0.95)
    poser(out, resonance(CHIEN_HQ, 0.07, 0.9, hauteur=1.04), 0.0003, 0.45)
    poser(out, resonance(([628, 981, 1442], [0.022, 0.016, 0.011], [1.0, 0.7, 0.45]), 0.12, battement=0.002),
          0.0004, 0.22)
    poser(out, resonance(CARCASSE_HQ, d, 0.4), 0.0005, 0.10)
    poser(out, mat(500, 2400, 0.004), 0, 0.35)
    return norm(out)


def index_hq(g, hauteur=1.0, cristal=0.10):
    """L'arrêtoir tombe dans son cran (le barillet indexe) : « tk » net + tintement cristallin minuscule."""
    graine(g)
    d = 0.12
    out = piste(d)
    poser(out, etincelle(2400 * hauteur, 10000, 0.00035), 0, 0.8)
    poser(out, resonance(PETITES_HQ, 0.06, 1.2, hauteur=0.95 * hauteur), 0.0003, 0.6)
    poser(out, resonance(BARILLET_HQ, d, 0.45, hauteur=hauteur), 0.0005, 0.22)
    poser(out, corps(420 * hauteur, 210 * hauteur, 0.006, 0.04), 0, 0.18)
    if cristal:
        poser(out, eclat_cristal(hz("C8") * hauteur, 0.04, 0.1), 0.0006, cristal)
    return norm(out)


CHIEN_ARME_C2 = 0.022          # dans chien_arme_hq, le clic principal (le chien se bloque) arrive 22 ms après le 1er


def chien_arme_hq(g):
    """Armement au pouce : petit clic (0) puis le clic principal (CHIEN_ARME_C2), avec la carcasse et un éclat de mi."""
    graine(g)
    d = 0.28
    out = piste(d)
    poser(out, etincelle(2200, 9500, 0.0004), 0, 0.5)
    poser(out, resonance(PETITES_HQ, 0.05, 1.1, hauteur=0.92), 0.0003, 0.42)
    fr = bande(bruit(0.02), 2200, 6500, 0.3) * np.linspace(0.3, 1.0, N(0.02)) ** 1.2
    poser(out, norm(fr), 0.002, 0.07)
    c2 = CHIEN_ARME_C2
    poser(out, etincelle(1500, 9500, 0.0006), c2, 0.85)
    poser(out, resonance(CHIEN_HQ, 0.08, 1.1, hauteur=0.95), c2 + 0.0003, 0.7)
    poser(out, resonance(CARCASSE_HQ, d - c2, 0.8, -0.1), c2 + 0.0005, 0.32)
    poser(out, mat(300, 1800, 0.006), c2, 0.4)
    poser(out, corps(240, 115, 0.014, 0.1), c2, 0.4)
    poser(out, eclat_cristal(hz("E7"), 0.05), c2 + 0.0008, 0.10)
    return norm(out)


def fermeture_hq(g):
    """Le barillet se referme : CLAC franc (la grue frappe, le verrou claque 4 ms après), acier massif + or."""
    graine(g)
    d = 0.45
    out = piste(d)
    poser(out, etincelle(1000, 9500, 0.0008), 0, 1.0)
    poser(out, resonance(BARILLET_HQ, 0.3, 1.0, 0.2), 0.0005, 0.72)
    poser(out, resonance(CARCASSE_HQ, d, 1.0, 0.0), 0.0008, 0.5)
    poser(out, mat(220, 1900, 0.008), 0, 0.55)
    poser(out, corps(240, 112, 0.028, 0.2), 0, 0.5)
    poser(out, etincelle(2500, 9000, 0.0004), 0.004, 0.6)
    poser(out, resonance(CHIEN_HQ, 0.08, 1.2, hauteur=1.05, excit=0.0003), 0.0042, 0.8)
    poser(out, resonance(PETITES_HQ, 0.04, hauteur=0.9), 0.009, 0.12)
    poser(out, eclat_cristal(hz("C7"), 0.12, 0.4), 0.001, 0.10)
    return norm(out)


def paume_hq(g, metal=1.0):
    """L'arme se cale dans la main : choc sourd (la paume) + franc petit clac métallique + cliquetis des pièces."""
    graine(g)
    d = 0.25
    out = piste(d)
    poser(out, corps(160, 78, 0.022, 0.15), 0, 0.6)
    poser(out, mat(100, 800, 0.014, 0.1, 0.0012), 0, 1.0)
    poser(out, etincelle(1400, 9000, 0.0005), 0, 0.45 * metal)
    poser(out, mat(800, 3200, 0.005, 0.05, 0.0006), 0, 0.3 * metal)
    poser(out, resonance(PETITES_HQ, 0.05, 1.3, hauteur=0.85), 0.006, 0.22 * metal)
    poser(out, resonance(CARCASSE_HQ, 0.15, 0.45, -0.3), 0.002, 0.14 * metal)
    poser(out, resonance(PETITES_HQ, 0.05, 1.0), 0.018, 0.12 * metal)
    return norm(out)


def tintement_laiton(g, f0=None, longue=1.0):
    """Une douille de laiton qui tinte (légère)."""
    graine(g)
    d = 0.3
    f0 = f0 if f0 else R().uniform(2900, 3800)
    ir = ir_modes([f0, f0 * R().uniform(1.34, 1.42), f0 * R().uniform(1.80, 1.90), f0 * 2.43],
                  [0.05 * longue, 0.034, 0.02, 0.012], [1.0, 0.6, 0.4, 0.2], d, 0.003, 0.4)
    out = norm(sonner(ir, [(0, 1.0)], d, 0.0002))
    poser(out, etincelle(2500, 8000, 0.0003), 0, 0.35)
    return norm(out)


def ejection_hq(g):
    """La tige pousse les 6 douilles : départ net, « shhk » du laiton qui glisse, cliquetis de laiton (les douilles
    s'entrechoquent), fin de course à 85 ms."""
    graine(g)
    d = 0.30
    out = piste(d)
    poser(out, etincelle(1800, 8500, 0.0005), 0, 0.8)
    poser(out, resonance(PETITES_HQ, 0.04, hauteur=0.8), 0.0003, 0.45)
    poser(out, mat(400, 2200, 0.006), 0, 0.3)
    gl = piste(d)
    for _ in range(6):
        t0 = R().uniform(0.0005, 0.006)
        L = R().uniform(0.05, 0.08)
        u = np.arange(N(L)) / (L * SR)
        poser(gl, bande(bruit(L), 1800, 6500, 0.2) * np.clip(u / 0.03, 0, 1) * (1 - u) ** 1.6, t0,
              R().uniform(0.6, 1.0))
    poser(out, norm(gl), 0.0005, 0.35)
    for i, t in enumerate((0.012, 0.031, 0.047, 0.066)):           # les douilles s'entrechoquent
        poser(out, tintement_laiton(g + 10 + i, longue=0.6), t, 0.42 - 0.06 * i)
    poser(out, resonance(BARILLET_HQ, 0.12, 0.5), 0.085, 0.25)
    poser(out, etincelle(2500, 8000, 0.0004), 0.085, 0.2)
    return norm(out)


CART_PRE = 0.030   # dans cartouche_hq, le clic arrive 30 ms après le début (le glissement le précède)


def cartouche_hq(g):
    """Une cartouche entre dans sa chambre : glissement court (30 ms) puis clic NET (le culot bute)."""
    graine(g)
    d = 0.15
    out = piste(d)
    poser(out, norm(bande(bruit(CART_PRE), 1500, 6000, 0.3) * np.linspace(0, 1, N(CART_PRE)) ** 1.5), 0, 0.2)
    c = CART_PRE
    poser(out, etincelle(1800, 9000, 0.0004), c, 0.55)
    poser(out, mat(350, 2600, 0.004), c, 0.65)
    poser(out, resonance(([1480, 2310, 3390], [0.009, 0.007, 0.005], [1.0, 0.7, 0.5]), 0.06), c, 0.4)
    poser(out, resonance(PETITES_HQ, 0.04, 0.9, hauteur=1.02), c + 0.0003, 0.3)
    poser(out, corps(320, 160, 0.008, 0.05), c, 0.35)
    return norm(out)


def glisse_metal(g, d):
    """Le barillet bascule : glissé métallique (frottement 2-6,5 kHz + micro-accrocs qui font sonner le barillet)."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    forme = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.2
    fr = bande(bruit(d), 2000, 6500, 0.3) * forme
    acc = convol(impulsions(900.0 * forme), ir_modes(*BARILLET_HQ, 0.06))[:n]
    return norm(norm(fr) + 0.5 * norm(acc))


# ============================================================ LE COUTEAU HOLLYQUILL (acier givré, grelot au pommeau)
LAME_HQ = ([2215, 3460, 4870, 6240, 7480], [0.30, 0.22, 0.14, 0.09, 0.06], [1.0, 0.8, 0.55, 0.35, 0.2])
GRELOT_POMMEAU = 2960.0        # le grelot du pommeau : toujours le même (identité du couteau)


def grelot_pommeau(g, rebonds=(3, 5), d=0.5):
    """Le grelot du pommeau tinte : sa bille rebondit 3 à 5 fois."""
    graine(g)
    out = piste(d)
    poser(out, norm(sonner(ir_grelot(GRELOT_POMMEAU, d), billes(0.0, 1.0, *rebonds), d)), 0, 1.0)
    poser(out, etincelle(3000, 9000, 0.0002, 0.003), 0, 0.15)
    return norm(out)


def shing_glace(g, d=0.6):
    """La lame apparaît : « shing » glacé. Un raclement de 45 ms (bruit dont la bande monte) fait sonner les modes de la
    lame (acier : longs, qui frémissent), + le raclement lui-même et quelques éclats de givre."""
    graine(g)
    rac = filtre_mobile(bruit(0.045), lambda t: 1800 + 3e4 * max(t, 0), lambda t: 5000 + 8e4 * max(t, 0))
    rac = rac * env(N(0.045), 0.002, 0.012)
    out = piste(d)
    lame = (LAME_HQ[0], [dc * 0.5 for dc in LAME_HQ[1]], LAME_HQ[2])
    poser(out, norm(convol(rac, ir_modes(*lame, d, battement=0.002, jumeau=0.5))[:N(d)]), 0, 0.6)
    poser(out, norm(rac), 0, 0.5)
    poser(out, etincelle(2500, 9000, 0.0004), 0, 0.5)
    poser(out, paillettes(g + 1, min(d, 0.25), 6, 0.06, 0.01, accorde=0.8), 0, 0.16)
    return norm(out)


def swish_hq(g, d=0.45, pic=0.04, f_pic=1150.0, givre=1.0, grave=1.0, tau=0.055):
    """Le couteau fend l'air, DOUX : souffle grave-médium (la bande monte jusqu'au sommet puis redescend), montée en
    sin² jusqu'au sommet « pic », retombée exponentielle ; + une fine traînée de givre (frottis très doux et
    micro-cristaux 3-7 kHz) qui s'éteint en 0,3 s."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    mont = np.sin(0.5 * np.pi * np.clip(t / pic, 0, 1)) ** 2
    desc = 0.85 * np.exp(-np.maximum(t - pic, 0) / tau) + 0.15 * np.exp(-np.maximum(t - pic, 0) / (tau * 3))
    e = mont * desc

    def fc(tt):
        if tt < pic:
            return f_pic * (0.45 + 0.55 * min(max(tt / pic, 0.0), 1.0))
        return f_pic * max(0.4, np.exp(-(tt - pic) / 0.25))
    x = norm(filtre_mobile(bruit(d), lambda tt: fc(tt) / 2.0, lambda tt: fc(tt) * 1.8) * e)
    x = norm(x + 0.25 * grave * norm(bande(bruit(d), 90, 400, 0.4) * e))
    eg = np.clip((t - pic * 0.5) / 0.03, 0, 1) * np.exp(-np.maximum(t - pic, 0) / 0.14)
    gv = bande(bruit(d), 3000, 7000, 0.3) * eg
    gr = bande(impulsions(1200.0 * eg), 3000, 7500, 0.3)
    y = x + givre * (0.06 * norm(gv) + 0.05 * norm(gr))
    poser(y, paillettes(g + 1, d, 3, 0.08, pic, accorde=1.0, dec=(0.04, 0.08)), 0, 0.035 * givre)
    return norm(y)


def glissando_givre(g, d=0.45):
    """Un éclat de givre court le long de la lame : glissando cristallin (la gamme de do de C6 à C8, 15 petites notes
    qui accélèrent un peu en montant) + un frottis de givre très doux qui suit la hauteur + des paillettes."""
    graine(g)
    gamme = ("C6", "D6", "E6", "F6", "G6", "A6", "B6", "C7", "D7", "E7", "F7", "G7", "A7", "B7", "C8")
    out = piste(d + 0.5)
    k = len(gamme)
    for i, nm in enumerate(gamme):
        u = i / (k - 1)
        poser(out, glock(hz(nm), 0.5, 0.20 + 0.10 * (1 - u), maillet=0.06), d * u ** 0.85,
              (0.55 + 0.45 * np.sin(np.pi * u)) * (1.0 - 0.3 * u))
    n = N(d)
    tt = np.arange(n) / SR

    def fcg(t):
        u = min(max(t / d, 0.0), 1.0)
        return hz("C7") * 2 ** (2 * u)
    fr = filtre_mobile(bruit(d), lambda t: fcg(t) * 0.8, lambda t: min(fcg(t) * 1.6, 8500)) * forme_cloche(n, 0.6, 3)
    poser(out, norm(fr), 0, 0.12)
    poser(out, paillettes(g + 1, d + 0.4, 10, 0.0, 0.0, accorde=1.0, uniforme=True, decroit=0.3), 0, 0.25)
    return norm(out)


# ============================================================ LES SONS DU SHERIFF
BALLES = ("C6", "D6", "E6", "G6", "A6", "C7")     # les 6 ampoules = les 6 balles : do ré mi sol la do


# ---------------- TIR : couche d'hiver (sous la détonation licenciée)
TIR = {"coup": 0.000, "index": 0.075}


def tir_couche():
    """Craquement de glace sec + bouffée de neige poudreuse (avec sa masse grave) + grelots qui retombent + éclats dorés."""
    d = 0.80
    out = Mix(d)
    out(craquement_glace(2101, n=6, etale=0.025, pew=0.35, corps_=0.6), TIR["coup"], 0.78)
    out(poudreuse(2102, 0.70, att=0.004, dec=0.10, corps_=0.55), TIR["coup"], 0.70)
    out(grelots(0.78, [(0.014, 1.0), (0.085, 0.45), (0.17, 0.22), (0.27, 0.10)], n=6, g=2103), 0.0, 0.25)
    out(paillettes(2104, 0.75, n=16, t_moy=0.16, t0=0.03), 0.0, 0.13)
    return out


# ---------------- TIR : mécanique (le chien s'abat + le barillet indexe)
def tir_meca():
    d = 0.16
    out = Mix(d)
    out(chien_abattu_hq(2201), TIR["coup"], 1.0)
    out(norm(bs.rotation(0.11, 2202)), 0.015, 0.03)
    out(index_hq(2203), TIR["index"], 0.45)
    return out


# ---------------- TIR À VIDE
VIDE = {"clic": 0.000, "tintement": 0.008, "index": 0.075}


def vide():
    d = 0.30
    out = Mix(d)
    out(chien_vide_hq(2301), VIDE["clic"], 1.0)
    out(grelots(0.29, [(0.0, 1.0)], n=1, f_lo=3300, f_hi=3400, g=2302, longueur=0.6, dispersion=0.0,
                       presence=1.0, rebonds=(2, 2)), VIDE["tintement"], 0.08)
    out(norm(bs.rotation(0.10, 2303)), 0.015, 0.02)
    out(index_hq(2304, cristal=0.0), VIDE["index"], 0.30)
    return out


# ---------------- SORTIE (0,80 s)
SORTIE_T = {"depart": 0.00, "tour": 0.22, "cale": 0.34, "arme": 0.40,
            "ampoules": (0.44, 0.48, 0.52, 0.56, 0.60, 0.64), "herisse": (0.42, 0.62)}


def sortie():
    d = 0.80
    out = Mix(d)
    S = SORTIE_T
    out(piquants(2401, 0.24, profil(0.24, lambda u: forme_cloche(len(u), 0.2, 3.0)), 2600, frot=0.4),
          S["depart"], 0.20)                                                              # départ : les piquants frottent
    out(souffle_cale(0.36, 320, 1250, 600, S["tour"] / 0.36, g=2402), S["depart"], 0.15)   # le tour
    out(paume_hq(2403), S["cale"], 0.42)                                           # calé : clac franc
    out(grelots(0.42, [(0.0, 1.0), (0.05, 0.3)], n=5, g=2404), S["cale"] + 0.002, 0.11)    # + grelots
    out(chien_arme_hq(2405), S["arme"] - CHIEN_ARME_C2, 0.75)                      # chien armé
    a, b = S["herisse"]                                                                   # les piquants se hérissent
    out(piquants(2406, b - a, profil(b - a, lambda u: u ** 1.6 * np.clip((1 - u) / 0.04, 0, 1)), 3200,
                        clarte=1.05, frot=0.3), a, 0.22)
    for i, (t, nm) in enumerate(zip(S["ampoules"], BALLES)):                             # les 6 ampoules s'allument
        out(glock(hz(nm), 0.5, 0.22, g=2410 + i), t, 0.044 + 0.003 * i)
    return out


# ---------------- RECHARGE (2,00 s)
RECH = {"loquet": 0.10, "glisse": (0.105, 0.21), "tige": 0.36, "douilles": (0.405, 0.44, 0.47, 0.515, 0.56),
        "neige": (0.62, 0.70), "cartouches": (0.80, 0.90, 1.00, 1.10, 1.20, 1.30), "fermeture": 1.36,
        "secousse": (1.50, 1.70), "chien": 1.72, "pret": 1.80}


def recharge():
    d = 2.00
    out = Mix(d)
    Q = RECH
    k = 0.78                     # tout ce qui n'est pas le CLAC (2e passe d'équilibrage : -1,4 dB de RMS)
    out(souffle_cale(0.16, 380, 1400, 700, 0.35, g=2501), 0.0, 0.13 * k)                 # coup de poignet
    out(index_hq(2502, 0.85, cristal=0.0), Q["loquet"], 0.38 * k)                        # loquet : clic
    a, b = Q["glisse"]
    out(glisse_metal(2503, b - a), a, 0.085 * k)                                          # le barillet bascule
    out(ejection_hq(2504), Q["tige"], 0.40 * k)                                           # la tige : cliquetis de laiton
    out(piquants(2505, 0.18, profil(0.18, lambda u: forme_cloche(len(u), 0.25, 3.0)), 2600), Q["tige"], 0.10 * k)
    for i, t in enumerate(Q["douilles"]):                                                # les douilles tombent
        out(tintement_laiton(2510 + i, longue=0.8), t, 0.17 * (1 - 0.12 * i) * k)
    for i, t in enumerate(Q["neige"]):                                                   # ... mat dans la neige
        out(plouf_neige(2520 + i), t, (0.27 - 0.04 * i) * k)
    for i, (t, nm) in enumerate(zip(Q["cartouches"], BALLES)):                           # 6 cartouches + 6 notes
        out(cartouche_hq(2530 + i), t - CART_PRE, 0.48 * k)
        out(boite(hz(nm), 0.5, 0.24, g=2540 + i), t + 0.002, (0.075 + 0.004 * i) * k)
    out(fermeture_hq(2550), Q["fermeture"], 1.0)                                         # CLAC
    out(grelots(0.5, [(0, 1.0), (0.06, 0.35), (0.13, 0.15)], n=6, g=2551), Q["fermeture"] + 0.003, 0.18 * k)
    a, b = Q["secousse"]                                                                 # secousse des piquants
    out(piquants(2552, b - a, profil(b - a, lambda u: forme_cloche(len(u), 0.3, 3.0)
                                     * (0.4 + 0.6 * np.abs(np.sin(np.pi * 3 * u)))), 3000), a, 0.19 * k)
    out(poudreuse(2553, 0.45, att=0.03, dec=0.12, clarte=0.9, grains=1.4, corps_=0.1), a + 0.03, 0.11 * k)
    out(chien_arme_hq(2554), Q["chien"] - CHIEN_ARME_C2, 0.45 * k)                       # chien armé
    out(scintillement(2555, 0.2), Q["pret"], 0.10 * k)                                   # « prêt »
    return out


# ---------------- INSPECTION (3,60 s)
ARPEGE = ("G5", "C6", "E6", "G6", "C7", "E7", "G7", "C8")
INSP = {"leve": (0.00, 0.30, 0.12), "vague": (0.45, 0.95), "arpege": tuple(round(0.46 + 0.064 * k, 3) for k in range(8)),
        "pomme": ralenti(1.05, 1.65, 12, 1.12), "bascule": (1.85, 2.10, 1.97), "secousse": 2.35,
        "tour": (2.95, 3.20, 3.08), "cale": 3.28, "recouche": (3.30, 3.45)}


def inspect():
    d = 3.60
    out = Mix(d)
    I = INSP
    t0, t1, tp = I["leve"]
    out(souffle_cale(t1 - t0 + 0.04, 280, 1050, 520, (tp - t0) / (t1 - t0 + 0.04), g=2601), t0, 0.28)
    a, b = I["vague"]                                                                    # les crêtes se hérissent en vague
    out(piquants(2602, b - a + 0.04, profil(b - a + 0.04, lambda u: np.clip(u / 0.04, 0, 1) * (0.4 + 0.6 * u ** 1.3)
                                            * (0.72 + 0.28 * np.sin(2 * np.pi * 3 * u - np.pi / 2))
                                            * np.clip((1 - u) / 0.08, 0, 1)), 3400, frot=0.4), a, 0.30)
    for k, (t, nm) in enumerate(zip(I["arpege"], ARPEGE)):                              # les ampoules scintillent
        out(cloche_cristal(hz(nm), 0.9, 0.42, g=2610 + k, frappe=0.2), t, 0.13 + 0.006 * k)
    pm = I["pomme"]                                                                      # la pomme de pin tourne
    out(norm(bs.rotation(pm[-1] - pm[0] + 0.03, 2620, True)), pm[0], 0.025)
    for k, t in enumerate(pm):
        out(cliquet_bois(2621, 1.0 - 0.008 * k), t, 0.52 - 0.018 * k)
    t0, t1, tp = I["bascule"]                                                            # bascule sur l'autre flanc
    out(souffle_cale(t1 - t0, 300, 1150, 560, (tp - t0) / (t1 - t0), g=2630), t0, 0.26)
    ts = I["secousse"]                                                                   # la neige tombe des piquants
    out(poudreuse(2631, 0.6, att=0.004, dec=0.12, grains=1.3, corps_=0.25), ts, 0.38)
    out(grelots(0.6, [(0.0, 1.0), (0.07, 0.5), (0.14, 0.2)], n=6, g=2632), ts + 0.002, 0.30)
    out(piquants(2633, 0.12, profil(0.12, lambda u: np.exp(-u * 4)), 5000), ts, 0.18)
    t0, t1, tp = I["tour"]                                                               # tour pour revenir en main
    out(souffle_cale(t1 - t0, 320, 1200, 560, (tp - t0) / (t1 - t0), g=2640, raideur=20.0), t0, 0.28)  # passage vif
    out(paume_hq(2641), I["cale"], 0.65)                                          # calé : clac
    out(eclat_cristal(hz("C7"), 0.14, 0.5), I["cale"] + 0.003, 0.10)              # + tintement
    a, b = I["recouche"]                                                                 # les piquants se recouchent
    out(piquants(2642, b - a + 0.05, profil(b - a + 0.05, lambda u: forme_cloche(len(u), 0.25, 3.0)), 2000,
                        clarte=0.9, frot=0.5), a, 0.13)
    return out


# ---------------- ATTENTE : le hérisson s'ébroue (1,60 s)
EBROUE = {"tremble": (0.10, 0.60), "grelots": 0.35, "neige": 0.70, "clic": 1.20}


def attente_ebroue():
    d = 1.60
    out = Mix(d)
    E = EBROUE
    a, b = E["tremble"]
    n = N(b - a)
    tt = np.arange(n) / SR
    prof = forme_cloche(n, 0.4, 3.0) * (0.3 + 0.7 * (0.5 + 0.5 * np.sin(2 * np.pi * 15 * tt)) ** 2)
    out(piquants(2701, b - a, prof, 3800, frot=0.45), a, 0.42)                    # tremblement
    out(norm(bande(bruit(b - a), 150, 700, 0.3) * prof), a, 0.06)
    tg = E["grelots"]
    out(grelots(0.6, [(0.0, 1.0), (0.067, 0.7), (0.133, 0.45), (0.2, 0.25)], n=6, g=2702), tg, 0.22)
    out(poudreuse(2703, 0.6, att=0.010, dec=0.15, clarte=0.9, grains=1.2, corps_=0.2), E["neige"], 0.24)
    out(index_hq(2704, 1.1, cristal=0.12), E["clic"], 0.30)                       # petit clic de fin
    return out


# ---------------- ATTENTE : le barillet tourne (1,40 s)
ATT_BAR = {"cliquets": ralenti(0.12, 0.95, 10, 1.12), "arret": 1.05}


def attente_barillet():
    d = 1.40
    out = Mix(d)
    cq = ATT_BAR["cliquets"]
    out(norm(bs.rotation(cq[-1] - cq[0] + 0.05, 2801, True)), cq[0], 0.025)
    for k, t in enumerate(cq):
        out(cliquet_bois(2802, 1.0 - 0.008 * k), t, 0.55 - 0.02 * k)
    ta = ATT_BAR["arret"]
    out(index_hq(2803, 1.0, cristal=0.0), ta, 0.55)                               # arrêt : clic
    out(cliquet_bois(2804, 0.92), ta, 0.35)
    out(cloche_cristal(hz("G6"), 0.35, 0.22, g=2805, frappe=0.15), ta + 0.003, 0.20)   # + petite cloche
    return out


# ---------------- SÉRIE DE KILLS 1 -> 5 (au-delà de 5, le jeu rejoue le 5 un peu plus aigu)
# Un carillon qui monte : chaque kill rejoue le même départ (sol) et AJOUTE une note de l'arpège de do (sol-do-mi-sol) ;
# sous chaque kill : les piquants se hérissent d'un coup (« tchk » dense) + un tic de givre + un petit poids.
KILL = {
    # (2026-12-15, crescendo marqué 1 -> 4 -> 5) : chaque palier démarre PLUS HAUT dès la 1re note
    # (C6 -> E6 -> G6 -> C7), ajoute une note bien détachée qui enfle à chaque frappe, enrichit l'orchestration
    # (boîte à musique -> grelots -> corps chaud + glockenspiel + 3 grelots + paillettes -> boum grave + accord chaud
    # + glockenspiel complet + cascade de grelots + pluie de paillettes) et grimpe de +2,2 dB par kill (+ VOL_KILL).
    1: {"d": 0.65, "notes": (("C6", 0.000),), "boite": ("C6",)},
    2: {"d": 0.90, "notes": (("E6", 0.000), ("G6", 0.130)),
        "grelots": ((0.130, 0.72),)},
    3: {"d": 1.18, "notes": (("G6", 0.000), ("A6", 0.110), ("C7", 0.220)),
        "grelots": ((0.00, 0.48), (0.11, 0.68), (0.22, 0.92), (0.36, 0.35)),
        "dessous": (("C6", 0.004, 0.34), ("C6", 0.220, 0.26)),
        "glock": ("C7",), "scintille": (0.22, 0.55, 7, 0.18)},
    4: {"d": 1.48, "notes": (("C7", 0.000), ("D7", 0.095), ("E7", 0.190), ("G7", 0.290)),
        "grelots": ((0.00, 0.55), (0.095, 0.68), (0.190, 0.82), (0.290, 1.00), (0.43, 0.50), (0.58, 0.25)),
        "grave": 0.000,
        "dessous": (("C5", 0.002, 0.30), ("G5", 0.006, 0.24), ("C6", 0.010, 0.26), ("G6", 0.290, 0.40)),
        "glock": ("C7", "D7", "E7", "G7"),
        "scintille": (0.28, 0.85, 22, 0.34)},
    5: {"d": 1.70, "accord": (("C5", 0.000), ("G5", 0.004), ("C6", 0.008), ("E6", 0.016), ("G6", 0.024),
                              ("C7", 0.034), ("E7", 0.046), ("G7", 0.060)),
        "reprise": (("A6", 0.23), ("C7", 0.24), ("E7", 0.250), ("G7", 0.260)),
        "grelots": ((0.05, 0.75), (0.15, 0.9), (0.25, 0.75), (0.35, 0.85), (0.45, 0.6), (0.55, 0.55), (0.65, 0.4),
                    (0.75, 0.25)),
        "grave": 0.000, "scintille": (0.12, 1.5)},
}


def herisse_kill(g, d=0.5, force=1.0):
    """Les piquants se hérissent d'un coup (« tchk » dense, attaque nette) puis se recouchent (petit froissement)."""
    n = N(d)
    t = np.arange(n) / SR
    prof = np.exp(-t / 0.035) + 0.22 * np.exp(-((t - 0.26) / 0.08) ** 2)
    return piquants(g, d, prof, 9000 * force, clarte=1.1, frot=0.35)


KILL_DEC = {1: 0.24, 2: 0.30, 3: 0.38, 4: 0.46}         # tenue des cloches (s) : plus longue à chaque palier
KILL_ATTAQUE = {1: (0.34, 0.22, 0.32), 2: (0.42, 0.28, 0.42), 3: (0.50, 0.33, 0.52), 4: (0.56, 0.36, 0.56),
                5: (0.465, 0.27, 0.50)}                 # (piquants, givre, corps) : attaque progressive
KILL_NOTES_GAIN = {1: (0.80,), 2: (0.56, 0.84), 3: (0.48, 0.64, 0.88), 4: (0.44, 0.64, 0.78, 0.96)}


def kill(nk):
    K = KILL[nk]
    d = K["d"]
    out = Mix(d)
    g_piq, g_giv, g_cor = KILL_ATTAQUE[nk]
    out(herisse_kill(2900 + nk, min(d, 0.6), 0.8 + 0.08 * nk), 0, g_piq)                 # « tchk » des piquants
    out(craquement_glace(2910 + nk, n=4, etale=0.012, pew=0.15, corps_=0.3), 0, g_giv)   # tic de givre
    f_cor = (210, 110, 0.022, 0.12) if nk == 1 else ((195, 95, 0.028, 0.18) if nk == 2 else
                                                     ((175, 82, 0.040, 0.26) if nk == 3 else (200, 100, 0.025, 0.15)))
    out(corps(*f_cor), 0, g_cor)                                                         # corps / poids progressif
    if nk == 3:
        out(mat(180, 1200, 0.010, 0.06, 0.001), 0, 0.28)                                 # premier vrai punch (kill 3)
    notes_g = KILL_NOTES_GAIN.get(nk, ())
    for i, (nm, t) in enumerate(K.get("notes", ())):                                     # le carillon en crescendo
        gn = notes_g[i] if i < len(notes_g) else 0.65
        out(cloche_cristal(hz(nm), d - t, KILL_DEC[nk] * (0.88 + 0.12 * i), g=2920 + 10 * nk + i,
                           frappe=0.28 + 0.03 * nk, brillance=0.88 + 0.10 * nk), t, gn)
    for i, nm in enumerate(K.get("boite", ())):                                          # boîte à musique intime (kill 1)
        out(boite(hz(nm), d, 0.26, g=2945 + i), 0.001, 0.36)
    for i, (nm, t, gn) in enumerate(K.get("dessous", ())):                               # notes graves chaudes (3, 4)
        out(cloche_cristal(hz(nm), d - t, KILL_DEC[nk] + 0.10, g=2950 + 10 * nk + i, frappe=0.18, chaleur=0.36), t, gn)
    if "grelots" in K:                                                                   # grelots (2 à 5)
        if nk == 5:
            out(grelots(d, K["grelots"], n=11, g=2935), 0, 0.90)                         # (le 5 : inchangé)
        else:
            nb_g = {2: 5, 3: 7, 4: 9}[nk]
            gn_g = {2: 0.44, 3: 0.56, 4: 0.72}[nk]
            out(grelots(d, K["grelots"], n=nb_g, g=2930 + nk), 0, gn_g)
    if "grave" in K and nk == 4:                                                         # boum + grosse caisse (kill 4)
        out(ws.boum_grave(0.68, 92, 48, 1.0, 0.17), K["grave"], 0.26)
        out(corps(145, 65, 0.065, 0.42), K["grave"], 0.62)
        out(mat(150, 1100, 0.013, 0.09, 0.001), K["grave"], 0.48)
    for i, nm in enumerate(K.get("glock", ())) if nk < 5 else ():                        # glockenspiel (3, 4)
        t = dict(K["notes"])[nm]
        gn_gl = 0.34 if nk == 3 else (0.22 + 0.06 * i + (0.04 if i == 3 else 0.0))
        out(glock(hz(nm), d - t, 0.34 + 0.05 * nk, g=2990 + 10 * nk + i, maillet=0.28), t + 0.002, gn_gl)
    if "scintille" in K and nk in (3, 4):                                                # paillettes (3 léger, 4 pluie)
        a, b, nb_p, gn_p = K["scintille"]
        out(paillettes(2990 + nk, d - a, nb_p, 0.0, 0.01, uniforme=True, decroit=b), a, gn_p)
    if nk == 5:                                                                          # grand accord de fête
        out(ws.boum_grave(1.0, 88, 46, 1.0, 0.22), 0, 0.36)
        out(corps(150, 70, 0.08, 0.5), 0, 0.36)
        out(mat(150, 1100, 0.016, 0.10, 0.001), 0, 0.55)                                 # coup de grosse caisse feutré
        for i, (nm, t) in enumerate(K["accord"]):
            out(cloche_cristal(hz(nm), d, 0.55 if nm == "C5" else 0.38, g=2960 + i, frappe=0.35,
                               chaleur=0.25 if nm in ("C5", "C6") else 0.0), t,
                {"C5": 0.46, "G5": 0.30}.get(nm, 0.50 if i < 4 else 0.42))
        for i, (nm, t) in enumerate(K["reprise"]):                                       # les cloches repartent
            out(cloche_cristal(hz(nm), d - t, 0.36, g=2970 + i, frappe=0.25), t, 0.34)
        out(grelots(d, K["grelots"], n=10, g=2935, longueur=0.8, dispersion=0.005), 0, 0.85)              # grelots secoués
        a, b = K["scintille"]
        out(paillettes(2936, d, 34, 0.0, a, uniforme=True, decroit=0.85), 0, 0.40)     # scintillement
    return out


# ---------------- FINISHER (2,60 s) : gel -> boule de piquants -> elle tourne -> POP -> neige et paillettes
FIN = {"gel": 0.00, "roule": (0.10, 0.80), "tourne": (0.80, 1.45),
       "motif": (0.84, 0.95, 1.06, 1.17, 1.28, 1.39), "pop": 1.50, "fin": 2.60}
MOTIF = ("E6", "G6", "C7", "D7", "C7", "G6")
POP = ("C6", "E6", "G6", "C7", "E7", "G7")


def finisher():
    d = 2.60
    out = Mix(d)
    F = FIN
    t0 = F["gel"]                                                                         # le corps gèle
    out(craquement_glace(3001, n=8, etale=0.04, pew=0.4, corps_=0.6), t0, 1.0)
    out(cloche_cristal(hz("C6"), 1.0, 0.30, g=3002, frappe=0.4, chaleur=0.3), t0, 0.36)
    out(cloche_cristal(hz("G6"), 0.8, 0.25, g=3003, frappe=0.2), t0 + 0.003, 0.20)
    out(corps(150, 70, 0.06, 0.4), t0, 0.5)
    a, b = F["roule"]                                                                     # il se roule en boule
    out(crissement(3004, b - a, 30, 140), a, 0.34)
    out(piquants(3005, b - a, profil(b - a, lambda u: u ** 1.5 * np.clip((1 - u) / 0.05, 0, 1)), 4200), a, 0.40)
    out(norm(ws.montee(b - a, 600, 4000, 1.0)), a, 0.12)
    a, b = F["tourne"]                                                                    # la boule tourne
    n = N(b - a + 0.05)
    tt = np.arange(n) / SR
    rot = (0.5 + 0.5 * np.sin(2 * np.pi * 6 * tt)) ** 2 * forme_cloche(n, 0.5, 2.0)
    out(piquants(3006, b - a + 0.05, rot, 2600, clarte=0.95), a, 0.16)
    out(norm(bande(bruit(b - a + 0.05), 80, 400, 0.3) * rot), a, 0.10)
    for i, (t, nm) in enumerate(zip(F["motif"], MOTIF)):                                 # lumières : boîte à musique
        out(boite(hz(nm), 0.8, 0.42, g=3010 + i), t, 0.30)
    tp = F["pop"]                                                                         # POP : la boule éclate
    out(craquement_glace(3020, n=6, etale=0.02, pew=0.25, corps_=0.5), tp, 0.8)
    out(ws.boum_grave(0.8, 92, 46, 1.0, 0.16), tp, 0.55)
    for i, nm in enumerate(POP):
        out(cloche_cristal(hz(nm), d - tp, 0.55, g=3021 + i, frappe=0.3, chaleur=0.2 if i == 0 else 0.0),
              tp + 0.004 * i, 0.42)
    out(poudreuse(3030, d - tp, att=0.003, dec=0.22, corps_=0.4), tp, 0.90)
    out(grelots(d - tp, [(0.0, 1.0), (0.08, 0.6), (0.16, 0.35), (0.26, 0.2)], n=8, g=3031), tp, 0.36)
    out(paillettes(3032, d - tp, 45, 0.35, 0.02), tp, 0.45)                        # paillettes qui retombent
    out(poudreuse(3033, d - tp - 0.1, att=0.15, dec=0.35, clarte=1.1, grains=1.6, corps_=0.05), tp + 0.1, 0.25)
    return out


# ---------------- FINISHER SPÉCIAL « YULE STORM » (3,60 s)
FIN_S = {"eclair": 0.00, "sapin": (0.15, 1.20), "guirlande": tuple(round(1.22 + 0.115 * k, 3) for k in range(8)),
         "etoile": 2.10, "eclat": 2.45, "fin": 3.60}
GUIRLANDE = ("C6", "D6", "E6", "G6", "A6", "C7", "D7", "E7")
ETOILE = ("C5", "G5", "C6", "E6", "G6", "C7", "E7", "G7")
GRAPPE = ("C6", "E6", "G6", "A6", "C7", "D7", "E7", "G7", "A7", "C8", "E6", "G6", "C7", "E7")


def finisher_special():
    d = 3.60
    out = Mix(d)
    F = FIN_S
    t0 = F["eclair"]                                                                      # éclair de givre
    out(craquement_glace(3101, n=9, etale=0.05, pew=0.45, corps_=0.6), t0, 1.0)
    out(ws.boum_grave(0.9, 70, 40, 1.0, 0.25), t0, 0.5)
    out(eclat_cristal(hz("C8"), 0.3, 0.6), t0 + 0.002, 0.30)                              # l'éclair : un éclat vif
    out(scintillement(3105, 0.3, ("C8", "G7", "E7"), 0.025, 0.10, 0.5), t0 + 0.01, 0.25)
    out(paillettes(3102, 0.5, 10, 0.08, 0.01), t0, 0.15)
    a, b = F["sapin"]                                                                     # le sapin jaillit en spirale
    L = b - a + 0.05
    n = N(L)
    u = np.linspace(0, 1, n)
    spir = u ** 1.4 * (0.7 + 0.3 * np.sin(2 * np.pi * np.cumsum(3 + 9 * u) / SR)) * np.clip((1 - u) / 0.05, 0, 1)
    wh = filtre_mobile(bruit(L), lambda t: 250 * (14.0 ** min(max(t / L, 0), 1)),
                       lambda t: min(900 * (9.0 ** min(max(t / L, 0), 1)), 8500)) * spir
    out(norm(wh), a, 0.50)
    out(piquants(3103, L, spir, 4500), a, 0.30)
    sec, t, dt, f = [], 0.05, 0.13, 0.2
    while t < b - a:
        sec.append((t, f))
        t += dt
        dt = max(0.045, dt * 0.88)
        f = min(1.0, f * 1.12)
    out(grelots(L + 0.3, sec, n=10, g=3104), a, 0.40)                              # grelots en crescendo
    for i, (t, nm) in enumerate(zip(F["guirlande"], GUIRLANDE)):                         # la guirlande monte
        out(glock(hz(nm), 0.8, 0.45, g=3110 + i, maillet=0.3), t, 0.30 + 0.015 * i)
        out(cloche_cristal(hz(nm) * 2, 0.5, 0.2, g=3120 + i, frappe=0.0), t + 0.002, 0.08)
    te = F["etoile"]                                                                      # l'étoile s'allume
    for i, nm in enumerate(ETOILE):
        out(cloche_cristal(hz(nm), d - te, 0.7, g=3130 + i, frappe=0.45, chaleur=0.25 if i < 2 else 0.0),
              te + 0.006 * i, 0.5)
    out(scintillement(3135, 0.5, ("C8", "G7", "E7", "C7"), 0.012, 0.2, 0.6), te, 0.35)
    out(paillettes(3140, F["eclat"] - te + 0.3, 26, 0.0, 0.01, uniforme=True, decroit=0.2), te, 0.24)
    tx = F["eclat"]                                                                       # le sapin éclate
    out(ws.boum_grave(1.15, 80, 38, 1.0, 0.30), tx, 1.0)
    out(glace_brisee(3150, d - tx, 70, 0.14), tx, 0.9)
    graine(3160)
    for i, nm in enumerate(GRAPPE):                                                       # grappe de cloches
        out(cloche_cristal(hz(nm), d - tx, R().uniform(0.35, 0.7), g=3161 + i, frappe=0.25),
              tx + float(R().uniform(0, 0.12)), float(R().uniform(0.25, 0.5)))
    out(grelots(d - tx, [(0.0, 1.0), (0.07, 0.9), (0.15, 0.7), (0.24, 0.5), (0.34, 0.3), (0.45, 0.15)],
                       n=10, g=3180, longueur=1.2), tx, 0.30)
    L = d - tx                                                                            # tourbillon de neige
    n = N(L)
    tt = np.arange(n) / SR
    vent = filtre_mobile(bruit(L), lambda t: 450 + 250 * np.sin(2 * np.pi * 1.3 * t),
                         lambda t: 1600 + 700 * np.sin(2 * np.pi * 1.3 * t + 0.8))
    vent *= np.clip(tt / 0.05, 0, 1) * np.exp(-tt / 0.55) * (0.75 + 0.25 * np.sin(2 * np.pi * 2.1 * tt))
    out(norm(vent), tx, 0.42)
    out(poudreuse(3190, L, att=0.004, dec=0.45, grains=1.5, corps_=0.4), tx, 0.5)
    out(paillettes(3191, L, 50, 0.4, 0.05), tx, 0.25)
    return out


# ============================================================ LES SONS DU COUTEAU
K_SORTIE = {"souffle": (0.00, 0.14), "shing": 0.12, "tour": (0.16, 0.36, 0.26), "rattrape": 0.38, "tic": 0.50}


def k_sortie():
    d = 0.65
    out = Mix(d)
    S = K_SORTIE
    a, b = S["souffle"]                                                                   # souffle givré
    out(souffle_cale(b - a, 500, 1600, 900, 0.5, g=3201), a, 0.24)
    out(norm(bande(bruit(b - a), 3000, 7000, 0.3) * forme_cloche(N(b - a), 0.5, 3)), a, 0.04)
    out(shing_glace(3202, 0.5), S["shing"], 0.48)                                 # « shing » glacé
    t0, t1, tp = S["tour"]                                                                # le tour dans la main
    out(souffle_cale(t1 - t0, 380, 1400, 650, (tp - t0) / (t1 - t0), g=3203), t0, 0.28)
    out(paume_hq(3204, metal=0.6), S["rattrape"], 0.65)                           # rattrapé : clac
    out(grelot_pommeau(3205), S["rattrape"] + 0.004, 0.26)                        # + grelot
    out(index_hq(3206, 1.15, cristal=0.0), S["tic"], 0.40)                        # petit tic
    return out


K_INSP = {"swish": (0.02, 0.85, 1.30), "givre": (0.30, 0.75), "rattrape": 1.60}


def k_inspect():
    d = 1.80
    out = Mix(d)
    S = K_INSP
    for i, (t, h) in enumerate(zip(S["swish"], (1.0, 0.92, 1.08))):                     # swishs (pics à 0,02 / 0,85 / 1,30)
        pic = min(0.03, t) if t < 0.03 else 0.03
        out(swish_hq(3301 + i, 0.32, pic, 1000 * h, givre=0.6, tau=0.045), t - pic, 0.30)
    a, b = S["givre"]                                                                     # éclat de givre le long de la lame
    out(glissando_givre(3310, b - a), a, 0.24)
    out(paume_hq(3320, metal=0.5), S["rattrape"], 0.55)                           # rattrapé : clic
    out(index_hq(3321, 1.1, cristal=0.0), S["rattrape"] + 0.002, 0.3)
    out(grelot_pommeau(3322), S["rattrape"] + 0.005, 0.24)                        # + grelot
    return out


K_ATT = {"roule": (0.20, 0.80), "grelot": 0.85}


def k_attente():
    d = 1.20
    out = Mix(d)
    a, b = K_ATT["roule"]                                                                 # roulé dans les doigts
    n = N(b - a)
    tt = np.arange(n) / SR
    out(souffle_cale(b - a, 300, 900, 500, 0.5, g=3401, corps_grave=0.15, raideur=3.0)        # houle large (0,2-0,8)
          * (0.75 + 0.25 * np.cos(2 * np.pi * 4 * (tt - 0.30))), a, 0.30)                # 4 tours de doigts / s
    out(bs.frottement(b - a, 500, 800, 3500, g=3402), a, 0.05)
    out(grelot_pommeau(3403, rebonds=(4, 5)), K_ATT["grelot"], 0.45)             # le grelot tinte
    return out


def k_swish(v):
    """Deux variantes proches : même geste, souffle un peu plus grave et plus long pour le coup 2."""
    d = 0.45
    if v == 1:
        return caler_sommet(swish_hq(3501, d, 0.040, 1150.0, givre=1.0, tau=0.055), 0.040)
    return caler_sommet(swish_hq(3502, d, 0.040, 1020.0, givre=1.0, tau=0.065), 0.040)


def caler_sommet(y, t, bande_=(200, 1600)):
    """Le sommet PERÇU d'un souffle (enveloppe lissée sur 20 ms, comme à la vérification) tombe un peu avant le
    sommet de sa forme (la retombée est plus raide que la montée) : on décale le son pour qu'il tombe à t."""
    pad = N(0.02)
    e = lisse(env_bande(np.concatenate([np.zeros(pad), y]), bande_), 0.02)
    dt = t - (np.argmax(e) - pad) / SR
    k = N(abs(dt))
    if dt > 0:
        return np.concatenate([np.zeros(k), y])[:len(y)]
    return np.concatenate([y[k:], np.zeros(k)])


K_KILL = {"coupe": 0.000, "grelots": 0.045}


def k_kill():
    """La lame tranche (souffle court qui culmine à 12 ms) + craquement de glace + coup sourd (le poids) + une petite
    signature de grelots qui CLAQUE (toutes les billes en même temps, sonnent court) + l'anneau givré de la lame."""
    d = 1.0
    out = Mix(d)
    n = N(0.06)
    tt = np.arange(n) / SR
    sl = bande(bruit(0.06), 900, 6000, 0.3) * np.sin(0.5 * np.pi * np.clip(tt / 0.012, 0, 1)) ** 2 * np.exp(
        -np.maximum(tt - 0.012, 0) / 0.012)
    out(norm(sl), 0, 0.30)
    out(craquement_glace(3601, n=6, etale=0.02, pew=0.35, corps_=0.5), K_KILL["coupe"], 0.85)
    out(ws.coup_sourd(110, 45, 0.3, 0.075), K_KILL["coupe"], 0.9)
    out(mat(300, 2500, 0.006), K_KILL["coupe"], 0.5)
    tg = K_KILL["grelots"]
    out(grelots(d - tg, [(0.0, 1.0)], n=5, f_lo=2600, f_hi=3700, g=3602, longueur=0.7, dispersion=0.0015,
                       presence=1.0, rebonds=(2, 3)), tg, 0.65)
    out(grelot_pommeau(3603, rebonds=(2, 3)), tg, 0.3)
    out(cloche_cristal(hz("E7"), 0.8, 0.28, g=3604, frappe=0.0), 0.004, 0.18)    # le mi du couteau, givré
    out(paillettes(3605, d, 10, 0.12, 0.05), 0, 0.10)
    return out


# ---------------- FINISHER DU COUTEAU « LA BOÎTE À SURPRISE » (3,50 s) : HQK_Finisher, et HQK_Finisher_Special à 5
# kills et plus (la boîte dorée). Moments = BS dans ReplicatedStorage.FinisherHollyquill (changer les deux ensemble) :
# gel -> la lame laisse un ruban doré -> il s'enroule -> 4 parois qui claquent -> le couvercle tombe -> la boîte tremble
# (manivelle de boîte à musique qui accélère, piquants qui percent, deux sauts) -> POP (bouchon + ressort doré + accord)
# -> le hérisson tourne la tête, cligne des yeux -> se roule en boule -> ÉCLAT (comme le finisher du Sheriff).
BOITE_T = {"gel": 0.00, "ruban": (0.44, 0.54), "enroule": (0.54, 0.98), "murs": (0.905, 0.960, 1.015, 1.070),
         "ferme": 1.12, "couvercle": 1.24, "secoue": (1.28, 1.86), "atterrit": (1.64, 1.84),
         "pointes": tuple(round(1.33 + 0.0383 * k, 3) for k in range(12)), "pop": 1.90, "tourne": 2.18,
         "clin": (2.30, 2.37), "roule": (2.50, 2.74), "eclat": 2.76, "fin": 3.50}
MANIVELLE = ("C6", "D6", "E6", "F6", "G6", "A6", "B6", "C7", "D7", "E7", "F7", "G7")


def temps_manivelle(t0, t1, n, acc=0.86):
    """n instants de t0 à t1 dont l'écart RACCOURCIT (la manivelle s'emballe)."""
    ecarts = [acc ** k for k in range(n - 1)]
    s = sum(ecarts)
    out, t = [t0], t0
    for e in ecarts:
        t += (t1 - t0) * e / s
        out.append(round(t, 3))
    return tuple(out)


BOITE_T["manivelle"] = temps_manivelle(1.28, 1.84, len(MANIVELLE))


def ruban_satin(g, d, rot=4.0, lo=700.0, hi=5200.0):
    """Un ruban de satin qui file et s'enroule : souffle froissé (bruit filtré qui monte) battu par la rotation."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    x = filtre_mobile(bruit(d), lambda s: lo * (1.8 ** min(s / d, 1)), lambda s: min(hi * (1.4 ** min(s / d, 1)), 8500))
    batt = 0.55 + 0.45 * np.sin(2 * np.pi * np.cumsum(rot + 6 * t / d) / SR) ** 2
    froiss = impulsions(np.full(n, 900.0), 1.6)
    froiss = bande(froiss, 1500, 6500, 0.3)
    env_ = forme_cloche(n, 0.55, 2.5)
    return norm(norm(x) * batt * env_ + 0.35 * norm(froiss) * env_)


def tok_carton(g, hauteur=1.0):
    """Une paroi de la boîte qui claque en se dressant : coup mat de carton laqué + petit corps creux."""
    graine(g)
    out = Mix(0.25)
    out(mat(260 * hauteur, 1900 * hauteur, 0.012, 0.08, 0.0004), 0, 0.9)
    out(corps(190 * hauteur, 120 * hauteur, 0.035, 0.18), 0, 0.6)
    out(cliquet_bois(g + 1, hauteur, or_=0.05), 0, 0.35)
    return norm(out.x)


def bouchon(g):
    """POP de la boîte : bouchon (claquement creux bref) + coup sourd."""
    graine(g)
    d = 0.3
    n = N(d)
    t = np.arange(n) / SR
    f = 950 * np.exp(-t / 0.012) + 420
    creux = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.018)
    souffle = bande(bruit(d), 600, 4000, 0.3) * np.exp(-t / 0.008)
    return norm(norm(creux) + 0.6 * norm(souffle) + 0.5 * norm(ws.coup_sourd(150, 70, d, 0.05)))


def ressort_or(g, d=1.0, f0=196.0):
    """Le ressort doré qui se détend et oscille (diable en boîte), en métal : une note qui ondule en s'amortissant
    (au rythme du ressort, 16 rad/s ≈ 2,5 Hz) + les partiels inharmoniques d'une spire d'acier qui sonne."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    osc = np.exp(-7 * t) * np.cos(16 * t)
    f = f0 * (1 + 0.45 * osc) * (1 + 0.5 * np.exp(-t / 0.03))
    ph = 2 * np.pi * np.cumsum(f) / SR
    a = np.exp(-t / 0.42) * (1 - np.exp(-t / 0.003))
    x = np.sin(ph) + 0.35 * np.sin(2.76 * ph) + 0.18 * np.sin(5.40 * ph) + 0.08 * np.sin(8.93 * ph)
    return norm(x * a)


def k_finisher(special=False):
    d = BOITE_T["fin"]
    out = Mix(d)
    B = BOITE_T
    gs = 4300 if special else 4000
    out(craquement_glace(gs + 1, n=6, etale=0.03, pew=0.35, corps_=0.45), B["gel"], 0.75)              # il gèle
    out(cloche_cristal(hz("G6"), 0.8, 0.22, g=gs + 2, frappe=0.3), B["gel"] + 0.003, 0.22)
    a, b = B["ruban"]                                                                          # la lame : ruban doré
    out(swish_hq(gs + 3, 0.45, pic=0.04, f_pic=1300, givre=0.6), a + 0.02, 0.45)
    out(ruban_satin(gs + 4, b - a + 0.12, rot=2.0), a, 0.30)
    out(scintillement(gs + 5, 0.35, ("G7", "C8", "E7"), 0.02, 0.12, 0.6), 0.50, 0.22)
    a, b = B["enroule"]                                                                        # il s'enroule
    out(ruban_satin(gs + 6, b - a + 0.06, rot=5.0), a, 0.48)
    out(grelots(b - a + 0.3, [(0.05, 0.3), (0.16, 0.45), (0.26, 0.6), (0.35, 0.7)], n=6, g=gs + 7), a, 0.25)
    for k, t in enumerate(B["murs"]):                                                          # 4 parois qui claquent
        out(tok_carton(gs + 10 + 2 * k, 1.0 + 0.06 * k), t, 0.55 + 0.05 * k)
    out(poudreuse(gs + 20, 0.5, att=0.01, dec=0.12, corps_=0.2), B["ferme"], 0.30)
    tc = B["couvercle"]                                                                        # le couvercle tombe
    out(norm(ws.montee(0.12, 900, 3000, 1.0)), tc - 0.12, 0.10)
    out(ws.coup_sourd(120, 55, 0.3, 0.07), tc, 0.9)
    out(mat(200, 1600, 0.014, 0.08, 0.0004), tc, 0.6)
    out(grelots(0.8, [(0.0, 1.0), (0.09, 0.5), (0.17, 0.25)], n=7, g=gs + 21), tc + 0.005, 0.45)
    if special:
        out(scintillement(gs + 22, 0.6, ("C8", "G7", "E7", "C7"), 0.015, 0.22, 0.6), tc, 0.30)
    a, b = B["secoue"]                                                                         # la boîte tremble
    L = b - a + 0.05
    n = N(L)
    u = np.linspace(0, 1, n)
    dens = 25 + 140 * u ** 1.5
    cogne = impulsions(dens, 1.8)
    cogne = bande(cogne, 180, 2600, 0.3)
    k_ = np.exp(-np.arange(N(0.012)) / N(0.004))
    cogne = np.convolve(cogne, k_)[:n] * (0.4 + 0.6 * u)
    out(norm(cogne), a, 0.30)
    for i, (t, nm) in enumerate(zip(B["manivelle"], MANIVELLE)):                               # manivelle qui s'emballe
        out(boite(hz(nm), 0.5, 0.20 + 0.012 * i, g=gs + 30 + i), t, 0.20 + 0.012 * i)
    for i, t in enumerate(B["pointes"]):                                                       # piquants qui percent
        out(herisse_kill(gs + 50 + i, 0.12, 0.6), t, 0.16)
    for i, t in enumerate(B["atterrit"]):                                                      # les deux sauts
        out(tok_carton(gs + 70 + i, 0.85), t, 0.45 + 0.1 * i)
        out(grelots(0.5, [(0.0, 0.7)], n=5, g=gs + 72 + i), t + 0.004, 0.25)
    tp = B["pop"]                                                                              # POP !
    out(bouchon(gs + 80), tp, 0.95)
    out(ressort_or(gs + 81, 1.2, 196.0), tp + 0.006, 0.42)
    for i, nm in enumerate(ETOILE if special else POP):
        out(cloche_cristal(hz(nm), 1.4, 0.5, g=gs + 82 + i, frappe=0.3, chaleur=0.2 if i == 0 else 0.0),
              tp + 0.01 + 0.006 * i, 0.30 if special else 0.32)
    out(grelots(1.0, [(0.0, 1.0), (0.08, 0.7), (0.16, 0.45), (0.26, 0.25)], n=8, g=gs + 95), tp, 0.40)
    out(paillettes(gs + 96, 1.0, 30, 0.25, 0.02), tp, 0.38)
    out(poudreuse(gs + 97, 0.7, att=0.004, dec=0.15, corps_=0.3), tp, 0.35)
    out(swish_hq(gs + 98, 0.4, pic=0.04, f_pic=900, givre=0.2, grave=0.6), B["tourne"] - 0.04, 0.16)   # il tourne la tête
    for i, t in enumerate(B["clin"]):                                                          # il cligne des yeux
        out(glock(hz("C8" if i == 0 else "G7"), 0.4, 0.12, g=gs + 99 + i, maillet=0.15), t, 0.20)
    a, b = B["roule"]                                                                          # il se roule en boule
    out(piquants(gs + 110, b - a + 0.03, profil(b - a + 0.03, lambda v: v ** 1.3), 5200), a, 0.42)
    out(norm(ws.montee(b - a + 0.03, 700, 5000, 1.0)), a, 0.16)
    out(crissement(gs + 111, b - a, 40, 170), a, 0.22)
    tx = B["eclat"]                                                                            # ÉCLAT
    out(craquement_glace(gs + 120, n=7, etale=0.02, pew=0.25, corps_=0.5), tx, 0.85)
    out(ws.boum_grave(0.8, 92, 46, 1.0, 0.16 if not special else 0.26), tx, 0.6 if not special else 0.85)
    accord = GRAPPE if special else POP
    graine(gs + 121)
    for i, nm in enumerate(accord):
        out(cloche_cristal(hz(nm), d - tx, 0.55, g=gs + 122 + i, frappe=0.3, chaleur=0.2 if i == 0 else 0.0),
              tx + (float(R().uniform(0, 0.10)) if special else 0.004 * i), 0.30 if special else 0.40)
    out(poudreuse(gs + 140, d - tx, att=0.003, dec=0.22, corps_=0.4), tx, 0.85)
    out(grelots(d - tx, [(0.0, 1.0), (0.08, 0.6), (0.16, 0.35), (0.26, 0.2)], n=8, g=gs + 141), tx, 0.34)
    out(paillettes(gs + 142, d - tx, 45, 0.35, 0.02), tx, 0.42)
    if special:
        out(glace_brisee(gs + 143, d - tx, 55, 0.12), tx, 0.6)
        LL = d - tx
        nn = N(LL)
        tt = np.arange(nn) / SR
        vent = filtre_mobile(bruit(LL), lambda s: 450 + 250 * np.sin(2 * np.pi * 1.3 * s),
                             lambda s: 1600 + 700 * np.sin(2 * np.pi * 1.3 * s + 0.8))
        vent *= np.clip(tt / 0.05, 0, 1) * np.exp(-tt / 0.5)
        out(norm(vent), tx, 0.30)
    return out


# ============================================================ NIVEAUX (référence de chaque rôle) ET MASTERING
# cible : ("rms", dB) = RMS du fichier entier ; ("r150", dB) = RMS des 150 premières ms. Le limiteur à anticipation de
# bs ne fait que MONTER le niveau (gain d'entrée cherché de 0 à drive_max dB, crête fixe) : si le mélange est déjà au-
# dessus, on le laisse (et on corrige le mélange).
PIECE_ARME = (0.4, 0.07, 0.10, 300, 7500)        # l'arme tenue près de soi : petite pièce
PIECE_KILL = (0.9, 0.18, 0.18, 300, 7500)        # carillon : un peu d'espace (l'hiver dehors)
PIECE_FIN = (1.1, 0.22, 0.22, 250, 7500)

NIVEAUX = {
    "HQ_Tir_Couche": dict(crete=-8.0, cible=("r150", -18.9), piece=(0.6, 0.12, 0.16, 400, 7500), queue=0.10,
                          ref="8 dB sous une détonation normalisée (proxy WG_Tir : crête -1, RMS150 -10,9) -> crête -8, "
                              "RMS150 -18,9"),
    "HQ_Tir_Meca": dict(crete=-1.0, cible=("r150", -17.1), piece=PIECE_ARME, queue=0.025, drive_max=3.0,
                        ref="Basique_Tir_Meca (crête -1, RMS150 -17,1 ; fichier plus court : 0,16 s contre 0,35 s, on compare les 150 premières ms)"),
    "HQ_Vide": dict(crete=-1.0, cible=("r150", -20.2), piece=PIECE_ARME, queue=0.04, drive_max=3.0,
                    ref="Basique_Vide (crête -1, RMS150 -20,2, RMS -23,3)"),
    "HQ_Sortie": dict(crete=-1.0, cible=("rms", -21.0), piece=PIECE_ARME, queue=0.05,
                      ref="Basique_Sortie (crête -1, RMS -21,0)"),
    "HQ_Recharge": dict(crete=-1.0, cible=("rms", -24.0), piece=PIECE_ARME, queue=0.06,
                        ref="Basique_Recharge (crête -1, RMS -24,6)"),
    "HQ_Inspect": dict(crete=-2.0, cible=("rms", -20.5), piece=PIECE_ARME, queue=0.10,
                       ref="WG_Inspect (même durée 3,6 s ; crête -2, RMS -19,8)"),
    "HQ_Attente_Ebroue": dict(crete=-2.0, cible=("rms", -21.5), piece=PIECE_ARME, queue=0.10, baisser=True,
                              ref="pas de rôle existant : gestes d'arme comme WG_Inspect (crête -2, RMS -19,8), -1,5 dB"),
    "HQ_Attente_Barillet": dict(crete=-2.0, cible=("rms", -23.0), piece=PIECE_ARME, queue=0.10,
                                ref="pas de rôle existant : gestes d'arme, entre Basique_Inspect et WG_Inspect"),
    "HQ_Kill_1": dict(crete=-2.5, cible=("s400", -13.5), piece=PIECE_KILL, queue=0.10, satur=1.1, drive_max=3.0,
                      baisser=True, ref="crescendo Hollyquill 1/5 (crête -2,5, sonie 400 ms -13,5 — discret, 1 note C6)"),
    "HQ_Kill_2": dict(crete=-1.8, cible=("s400", -11.3), piece=PIECE_KILL, queue=0.10, satur=1.2, drive_max=3.5,
                      baisser=True, ref="crescendo Hollyquill 2/5 (crête -1,8, sonie 400 ms -11,3 : +2,2 dB, 2 notes E6->G6 + grelot)"),
    "HQ_Kill_3": dict(crete=-1.2, cible=("s400", -9.1), piece=PIECE_KILL, queue=0.12, satur=1.35, drive_max=4.0,
                      baisser=True, ref="crescendo Hollyquill 3/5 (crête -1,2, sonie 400 ms -9,1 : +2,2 dB, 3 notes G6->A6->C7 + corps + glock)"),
    "HQ_Kill_4": dict(crete=-1.0, cible=("s400", -7.4), piece=PIECE_KILL, queue=0.15, satur=1.45, drive_max=4.5,
                      baisser=True, ref="crescendo Hollyquill 4/5 (crête -1,0, sonie 400 ms -7,4 : +1,7 dB vs Kill 3, 1,0 dB sous Kill 5)"),
    "HQ_Kill_5": dict(crete=-1.0, cible=("s400", -6.3), piece=PIECE_KILL, queue=0.20, satur=1.7, drive_max=5.0,
                      ref="Basique_Kill_5 (crête -1, RMS150 -7,0, RMS -13,6, sonie 400 ms -7,5) : sonie +1,2 dB, le plus "
                          "fort de la série"),
    "HQ_Finisher": dict(crete=-1.0, cible=("rms", -18.7), piece=PIECE_FIN, queue=0.15,
                        ref="WG_Finisher (crête -1, RMS -18,7)"),
    "HQ_Finisher_Special": dict(crete=-1.0, cible=("rms", -17.6), piece=PIECE_FIN, queue=0.15,
                                ref="WG_Finisher_Special + 1,5 dB (réf. : crête -1, RMS -19,1)"),
    "HQK_Sortie": dict(crete=-1.0, cible=("rms", -21.0), piece=PIECE_ARME, queue=0.05, baisser=True,
                       ref="Basique_Sortie (RMS -21,0 ; le « shing » sonne longtemps : on baisse le tout jusqu'au RMS, la crête descend)"),
    "HQK_Inspect": dict(crete=-2.0, cible=("rms", -21.5), piece=PIECE_ARME, queue=0.10, baisser=True,
                        ref="gestes d'arme comme HQ_Inspect / WG_Inspect (crête -2, RMS -19,8), -1,7 dB"),
    "HQK_Attente": dict(crete=-2.0, cible=("rms", -23.0), piece=PIECE_ARME, queue=0.10, baisser=True,
                        ref="comme HQ_Attente_Barillet"),
    "HQK_Swish_1": dict(crete=-3.0, cible=None, piece=(0.4, 0.06, 0.08, 300, 7500), queue=0.08,
                        ref="crête -3 dBFS, timbre doux (centre < 1,5 kHz), comme les swishs « Paddle Soft » du jeu"),
    "HQK_Swish_2": dict(crete=-3.0, cible=None, piece=(0.4, 0.06, 0.08, 300, 7500), queue=0.08,
                        ref="crête -3 dBFS, timbre doux (centre < 1,5 kHz), comme les swishs « Paddle Soft » du jeu"),
    "HQK_Kill": dict(crete=-1.0, cible=("r150", -10.2), piece=(0.6, 0.12, 0.15, 400, 7500), queue=0.08, satur=1.4,
                     ref="kill_couteau (crête -1, RMS150 -10,2, RMS -16,8)"),
    "HQK_Finisher": dict(crete=-1.0, cible=("rms", -18.7), piece=PIECE_FIN, queue=0.15, baisser=True,
                         ref="comme HQ_Finisher / WG_Finisher (crête -1, RMS -18,7)"),
    "HQK_Finisher_Special": dict(crete=-1.0, cible=("rms", -17.6), piece=PIECE_FIN, queue=0.15,
                                 ref="comme HQ_Finisher_Special (crête -1, RMS -17,6)"),
}

DRIVE = {}


def niveau(y, quoi):
    """rms : fichier entier ; r150 : RMS des 150 premières ms ; s400 : sonie (pondération K) des 400 premières ms,
    ce que l'oreille retient d'un son de kill, indépendamment de la longueur de sa queue."""
    if quoi == "s400":
        return sonie(y[:N(0.4)])
    return db(np.sqrt(np.mean((y[:N(0.15)] if quoi == "r150" else y) ** 2)))


def finaliser(out, nom, crete=-1.0, cible=None, piece=PIECE_ARME, queue=0.03, satur=1.0, drive_max=4.0, ref="", g=None,
              baisser=False):
    """Pièce (réverbération courte de ws), retrait des aigus > 9 kHz, puis limiteur à anticipation (si besoin, pour
    atteindre la cible de niveau) et le mastering de bs (saturation douce, crête, 0,2 ms de montée, fondu de fin).
    baisser : si le mélange est au-dessus de la cible, on baisse le tout jusqu'à elle (la crête descend sous « crete »)."""
    graine(g if g is not None else 9000 + sum(map(ord, nom)))
    if piece:
        out = ws.reverb(out, *piece)
    x = norm(bs.adoucir(out - np.mean(out)))

    def essai(gdb):
        return bs.master(bs.limiteur(x * 10 ** (gdb / 20)) if gdb > 0 else x, crete, satur, queue)
    y, gdb = essai(0.0), 0.0
    if cible and niveau(y, cible[0]) < cible[1]:
        lo, hi = 0.0, drive_max
        if niveau(essai(hi), cible[0]) < cible[1]:
            lo = hi
        else:
            for _ in range(9):
                mi = 0.5 * (lo + hi)
                if niveau(essai(mi), cible[0]) < cible[1]:
                    lo = mi
                else:
                    hi = mi
        gdb = hi
        y = essai(gdb)
    elif cible and baisser and niveau(y, cible[0]) > cible[1]:
        y = y * 10 ** ((cible[1] - niveau(y, cible[0])) / 20)     # son d'attente : RMS du rôle, crête plus basse
    DRIVE[nom] = gdb
    return y


SONS = {
    "HQ_Tir_Couche": tir_couche,
    "HQ_Tir_Meca": tir_meca,
    "HQ_Vide": vide,
    "HQ_Sortie": sortie,
    "HQ_Recharge": recharge,
    "HQ_Inspect": inspect,
    "HQ_Attente_Ebroue": attente_ebroue,
    "HQ_Attente_Barillet": attente_barillet,
    "HQ_Kill_1": lambda: kill(1),
    "HQ_Kill_2": lambda: kill(2),
    "HQ_Kill_3": lambda: kill(3),
    "HQ_Kill_4": lambda: kill(4),
    "HQ_Kill_5": lambda: kill(5),
    "HQ_Finisher": finisher,
    "HQ_Finisher_Special": finisher_special,
    "HQK_Sortie": k_sortie,
    "HQK_Inspect": k_inspect,
    "HQK_Attente": k_attente,
    "HQK_Swish_1": lambda: k_swish(1),
    "HQK_Swish_2": lambda: k_swish(2),
    "HQK_Kill": k_kill,
    "HQK_Finisher": k_finisher,
    "HQK_Finisher_Special": lambda: k_finisher(True),
}


MIXES = {}


def fabriquer(nom):
    p = dict(NIVEAUX[nom])
    p.pop("ref", None)
    m = SONS[nom]()
    MIXES[nom] = m
    return finaliser(m.x if isinstance(m, Mix) else m, nom, **p)


# ============================================================ MESURES (pour SONS.md)
# événements : ("A", libellé, instant prévu, (lo, hi) bande écoutée ou None, contrat?, avant, après, première)
#              ("M", libellé, instant prévu, (lo, hi), contrat?, demi-fenêtre)  : maximum d'un souffle (whoosh)
#              ("Z", libellé, début, fin, (lo, hi))                            : zone continue (début / max / fin mesurés)
def A(lib, t, bande_=None, contrat=True, avant=0.012, apres=0.020, premiere=True):
    return ("A", lib, t, bande_, contrat, avant, apres, premiere)


def M(lib, t, bande_=(150, 4000), contrat=True, demi=0.06):
    return ("M", lib, t, bande_, contrat, demi)


def Z(lib, t0, t1, bande_=None):
    return ("Z", lib, t0, t1, bande_)


def autour(nm, k=0.05):
    f = hz(nm)
    return (f * (1 - k), f * (1 + k))


def evenements():
    E = {}
    E["HQ_Tir_Couche"] = [A("craquement de glace (poser la détonation ici)", 0.000, (1500, None)),
                          A("grelots (1re secousse)", 0.014, (2300, 3700), False, 0.006, 0.020, False),
                          Z("souffle de neige + grelots qui retombent", 0.0, 0.6, (2000, None))]
    E["HQ_Tir_Meca"] = [A("le chien s'abat", TIR["coup"], (1500, None)),
                        A("le barillet indexe", TIR["index"], (2500, None), False)]
    E["HQ_Vide"] = [A("clic sec", VIDE["clic"], (1500, None)),
                    A("minuscule tintement (grelot)", VIDE["tintement"], (3200, 3500), False, 0.006, 0.012, False),
                    A("index", VIDE["index"], (2500, None), False)]
    S = SORTIE_T
    ev = [Z("départ : froissement de piquants + souffle", 0.0, 0.24, (1500, None)),
          M("sommet du tour (whoosh)", S["tour"], (150, 4000)),
          A("calé : clac franc", S["cale"], None, True, 0.012, 0.006),
          A("grelots", S["cale"] + 0.002, (2300, 3700), False, 0.004, 0.015, False),
          A("chien armé (clic)", S["arme"], (1500, None), True, 0.010, 0.010)]
    ev += [A("ampoule %d (%s)" % (i + 1, nm), t, autour(nm), True, 0.010, 0.012, False)
           for i, (t, nm) in enumerate(zip(S["ampoules"], BALLES))]
    ev += [Z("les piquants se hérissent", S["herisse"][0], S["herisse"][1], (4500, None))]
    E["HQ_Sortie"] = ev
    Q = RECH
    ev = [A("loquet (clic)", Q["loquet"], (1500, None)), Z("le barillet bascule (glissé)", *Q["glisse"], (2000, 7000)),
          A("la tige pousse les douilles (cliquetis)", Q["tige"], (1500, None)),
          Z("les douilles tombent (tintements légers)", 0.40, 0.60, (2800, 5000)),
          A("douille dans la neige 1 (mat)", Q["neige"][0], (150, 1500), True, 0.010, 0.010, False),
          A("douille dans la neige 2 (mat)", Q["neige"][1], (150, 1500), True, 0.010, 0.010, False)]
    for i, (t, nm) in enumerate(zip(Q["cartouches"], BALLES)):
        ev.append(A("cartouche %d : clic net" % (i + 1), t, (1500, None), True, 0.008, 0.008))
        ev.append(A("cartouche %d : note de boîte à musique (%s)" % (i + 1, nm), t + 0.002, autour(nm, 0.03), False,
                    0.008, 0.010, False))
    ev += [A("FERMETURE (CLAC, le plus fort)", Q["fermeture"], (1500, None)),
           A("grelots", Q["fermeture"] + 0.003, (2300, 3700), False, 0.004, 0.015, False),
           Z("secousse des piquants + neige qui tombe", *Q["secousse"], (4500, None)),
           A("chien armé (clic)", Q["chien"], (1500, None), True, 0.010, 0.010),
           A("scintillement « prêt »", Q["pret"], autour("C7", 0.04), True, 0.010, 0.010)]
    E["HQ_Recharge"] = ev
    I = INSP
    ev = [M("on lève l'arme (souffle, max)", I["leve"][2], (150, 4000), True, 0.1),
          Z("les crêtes se hérissent en vague", *I["vague"], (4500, None))]
    ev += [A("arpège %d (%s)" % (k + 1, nm), t, autour(nm, 0.04), True, 0.010, 0.012, False)
           for k, (t, nm) in enumerate(zip(I["arpege"], ARPEGE))]
    ev += [A("cliquet de bois %d" % (k + 1), t, (600, 4500), True, 0.008, 0.010, False)
           for k, t in enumerate(I["pomme"])]
    ev += [M("bascule sur l'autre flanc (souffle, max)", I["bascule"][2], (150, 4000), True, 0.1),
           A("secousse : bouffée de neige + grelots", I["secousse"], (1500, None)),
           M("tour pour revenir en main (souffle, max)", I["tour"][2], (150, 4000), True, 0.1),
           A("calé (clac + tintement)", I["cale"], None, True, 0.012, 0.008),
           Z("les piquants se recouchent", *I["recouche"], (4500, None))]
    E["HQ_Inspect"] = ev
    Eb = EBROUE
    E["HQ_Attente_Ebroue"] = [Z("tremblement (froissement vibrant)", *Eb["tremble"], (4500, None)),
                              A("grelots", Eb["grelots"], (2300, 3700), True, 0.010, 0.015, False),
                              A("bouffée de neige douce", Eb["neige"], (900, 5000), True, 0.010, 0.015),
                              A("petit clic de fin", Eb["clic"], (1500, None))]
    ev = [A("cliquet de bois %d" % (k + 1), t, (600, 4500), True, 0.008, 0.010, False)
          for k, t in enumerate(ATT_BAR["cliquets"])]
    ev += [A("arrêt (clic + petite cloche)", ATT_BAR["arret"], (1500, None))]
    E["HQ_Attente_Barillet"] = ev
    for nk in range(1, 6):
        K = KILL[nk]
        ev = [A("le kill (piquants hérissés + tic de givre + cloche)", 0.000, (1500, None))]
        for i, (nm, t) in enumerate(K.get("notes", ())):
            if i:
                ev.append(A("note %d (%s)" % (i + 1, nm), t, autour(nm, 0.03), False, 0.008, 0.012, False))
        if nk == 5:
            ev.append(A("reprise des cloches (la-do-mi-sol, mesurée sur le do)", K["reprise"][1][1], autour("C7", 0.03),
                        False, 0.008, 0.012, False))
        E["HQ_Kill_%d" % nk] = ev
    F = FIN
    ev = [A("le corps gèle (craquement + coup cristallin)", F["gel"], (1500, None)),
          Z("il se roule en boule (crissement + froissement qui monte)", *F["roule"], (900, None))]
    ev += [A("motif %d (%s)" % (i + 1, nm), t, autour(nm, 0.03), True, 0.008, 0.012, False)
           for i, (t, nm) in enumerate(zip(F["motif"], MOTIF))]
    ev += [A("POP : la boule éclate (craquement, > 1,5 kHz)", F["pop"], (1500, None), True, 0.012, 0.010),
           A("POP : la boule éclate (boum, 30-180 Hz)", F["pop"], (30, 180), False, 0.012, 0.010),
           Z("neige et paillettes qui retombent", F["pop"], F["fin"], (3000, None))]
    E["HQ_Finisher"] = ev
    F = FIN_S
    ev = [A("éclair de givre", F["eclair"], (1500, None)),
          Z("le sapin jaillit (whoosh qui monte + grelots en crescendo)", *F["sapin"], (2300, 3700))]
    ev += [A("guirlande %d (%s)" % (i + 1, nm), t, autour(nm, 0.03), True, 0.008, 0.012, False)
           for i, (t, nm) in enumerate(zip(F["guirlande"], GUIRLANDE))]
    ev += [A("l'étoile s'allume (accord ; mesuré sur do5-sol5, absents avant)", F["etoile"], (450, 900), True, 0.012,
             0.010),
           A("le sapin éclate (mesuré sur le boum, 30-180 Hz)", F["eclat"], (30, 180), True, 0.012, 0.010),
           A("le sapin éclate (glace qui se brise, > 1,5 kHz)", F["eclat"], (1500, None), False, 0.006, 0.012, False),
           Z("tourbillon de neige", F["eclat"], F["fin"], (300, None))]
    E["HQ_Finisher_Special"] = ev
    S = K_SORTIE
    E["HQK_Sortie"] = [Z("souffle givré", *S["souffle"], (300, 2000)),
                       A("« shing » glacé", S["shing"], (2000, None), True, 0.010, 0.010),
                       M("tour dans la main (whoosh, sommet)", S["tour"][2], (150, 4000), True, 0.06),
                       A("rattrapé (clac + grelot)", S["rattrape"], None, True, 0.012, 0.008),
                       A("petit tic", S["tic"], (1500, None))]
    S = K_INSP
    E["HQK_Inspect"] = [M("swish 1 (sommet)", S["swish"][0], (200, 1100), True, 0.03),
                        A("éclat de givre : 1re note (glissando)", S["givre"][0], autour("C6", 0.04), True, 0.010,
                          0.012, False),
                        Z("glissando cristallin", *S["givre"], (1000, None)),
                        M("swish 2 (sommet)", S["swish"][1], (200, 1100), True, 0.06),
                        M("swish 3 (sommet)", S["swish"][2], (200, 1100), True, 0.06),
                        A("rattrapé (clic + grelot)", S["rattrape"], None, True, 0.012, 0.008)]
    E["HQK_Attente"] = [M("roulé dans les doigts (souffle, max)", 0.50, (150, 4000), False, 0.3),
                        Z("roulé dans les doigts", *K_ATT["roule"], (150, 4000)),
                        A("le grelot tinte", K_ATT["grelot"], (2300, 3700))]
    for v in (1, 2):
        E["HQK_Swish_%d" % v] = [M("sommet du whoosh", 0.040, (200, 1600), True, 0.04)]
    E["HQK_Kill"] = [A("le kill (lame + craquement de glace)", K_KILL["coupe"], (1500, None)),
                     A("signature de grelots qui claque", K_KILL["grelots"], (2600, 3700), False, 0.006, 0.012, False)]
    for nom in ("HQK_Finisher", "HQK_Finisher_Special"):
        B = BOITE_T
        ev = [A("il gèle (craquement de glace)", B["gel"], (1500, None)),
              Z("la lame laisse le ruban (souffle de satin)", *B["ruban"], (700, 6000)),
              Z("le ruban s'enroule", *B["enroule"], (700, 6000))]
        ev += [A("paroi %d qui claque" % (k + 1), t, (150, 2000), True, 0.010, 0.010, False) for k, t in enumerate(B["murs"])]
        ev += [A("le couvercle tombe (coup sourd, 30-180 Hz)", B["couvercle"], (30, 180), True, 0.012, 0.010),
               Z("la boîte tremble (manivelle + piquants)", *B["secoue"], (150, None)),
               A("POP (bouchon)", B["pop"], (300, 2000), True, 0.012, 0.010),
               A("clin d'oeil (tink)", B["clin"][0], autour("C8", 0.03), True, 0.010, 0.012, False),
               A("ÉCLAT (coup grave, 30-180 Hz)", B["eclat"], (30, 180), True, 0.012, 0.010),
               Z("neige et paillettes qui retombent", B["eclat"], B["fin"], (3000, None))]
        E[nom] = ev
    return E


DESCRIPTIONS = {
    "HQ_Tir_Couche": "Couche d'hiver du tir, SOUS la détonation licenciée : craquement de glace sec (fractures en 25 ms "
                     "+ « piou » de glace), bouffée de neige poudreuse avec sa masse grave, grelots qui retombent "
                     "(4 secousses de plus en plus faibles), éclats dorés.",
    "HQ_Tir_Meca": "Le chien s'abat (clac sec + carcasse laquée qui sonne + masse ; la garniture d'or tinte à peine) et "
                   "le barillet indexe à 0,075 (« tk » + éclat cristallin minuscule). Aucune détonation.",
    "HQ_Vide": "Tir à vide : clic sec et creux + un grelot minuscule (une bille, deux rebonds) + petit index.",
    "HQ_Sortie": "Sortie : froissement de piquants + souffle du tour (sommet 0,22), calé dans la main (clac + grelots), "
                 "chien armé, les piquants se hérissent pendant que les 6 ampoules s'allument (glockenspiel do ré mi "
                 "sol la do).",
    "HQ_Recharge": "Recharge : loquet + glissé du barillet, éjection (cliquetis de laiton) + froissement, douilles qui "
                   "tintent puis tombent mat dans la neige, 6 cartouches (clic net + boîte à musique do ré mi sol la do), "
                   "CLAC + grelots, secousse des piquants (neige qui tombe), chien armé, scintillement « prêt ».",
    "HQ_Inspect": "Inspection : souffle, crêtes qui se hérissent en vague + arpège cristallin (8 cloches de sol à do "
                  "aigu), 12 cliquets de bois de la pomme de pin qui ralentissent, bascule, secousse (neige + grelots), "
                  "retour en main, calé (clac + tintement), piquants qui se recouchent.",
    "HQ_Attente_Ebroue": "Attente « le hérisson s'ébroue » : piquants qui tremblent (15 Hz), grelots secoués au même "
                         "rythme, bouffée de neige douce, petit clic de fin.",
    "HQ_Attente_Barillet": "Attente : le barillet pomme de pin tourne (10 cliquets de bois qui ralentissent), s'arrête "
                           "(clic + petite cloche en sol).",
    "HQ_Kill_1": "Kill 1 (le plus discret et grave) : léger « tchk » de piquants + givre fin + UNE cloche cristalline chaude (do C6) doublée boîte à musique.",
    "HQ_Kill_2": "Kill 2 (plus haut et plus fort) : DEUX cloches détachées en crescendo (mi E6 -> sol G6, 0,13 s) + première secousse de grelots sur le sol.",
    "HQ_Kill_3": "Kill 3 (plus large et rythmé) : TROIS cloches montantes (sol G6 -> la A6 -> do C7, 0,11 s) + do chaud C6 dessous + glockenspiel sur le C7 + 4 secousses de grelots + 7 paillettes.",
    "HQ_Kill_4": "Kill 4 (grand crescendo pré-Ace) : boum grave + grosse caisse feutrée + accord chaud C5-G5-C6 + QUATRE cloches fanfare montantes (do C7 -> ré D7 -> mi E7 -> sol G7, 0,095 s) doublées glockenspiel + couronne G6 + 6 secousses de grelots + pluie de 22 paillettes.",
    "HQ_Kill_5": "Kill 5 (le plus fort ; 6+ = le même un peu plus aigu) : coup grave + grosse caisse feutrée + accord "
                 "de fête de 8 cloches (do grave à sol aigu, égrené en 60 ms) qui repart à 0,23 (la-do-mi-sol), "
                 "10 grelots secoués 8 fois en rythme, pluie de paillettes jusqu'à 1,5 s.",
    "HQ_Finisher": "Finisher : craquement de glace + coup cristallin (le corps gèle), crissement de gel + froissement "
                   "qui monte (il se roule en boule), la boule tourne (piquants en rotation + motif de boîte à musique "
                   "mi sol do ré do sol), POP (craquement + boum + accord de 6 cloches + bouffée de neige + grelots), "
                   "paillettes et neige qui retombent.",
    "HQ_Finisher_Special": "YULE STORM : éclair de givre (craquement + éclat cristallin + coup grave doux), sapin en spirale (whoosh qui "
                           "monte en tournoyant + piquants + grelots en crescendo), guirlande (8 notes montantes do ré mi "
                           "sol la do ré mi), l'étoile (accord de 8 cloches + scintillement), le sapin éclate (boum + "
                           "glace brisée + grappe de 14 cloches + grelots), tourbillon de vent et de neige.",
    "HQK_Sortie": "Couteau, sortie : souffle givré, « shing » glacé (raclement qui fait sonner la lame + éclats), "
                  "tour (sommet 0,26), rattrapé (clac + grelot du pommeau), petit tic.",
    "HQK_Inspect": "Couteau, inspection : 3 swishs doux, glissando cristallin le long de la lame (15 notes de do à do "
                   "aigu + frottis de givre), rattrapé (clic + grelot).",
    "HQK_Attente": "Couteau, attente : roulé dans les doigts (souffle doux), le grelot du pommeau tinte.",
    "HQK_Swish_1": "Coup de couteau 1 : souffle doux (bande 0,5-2 kHz), sommet à 0,04, fine traînée de givre.",
    "HQK_Swish_2": "Coup de couteau 2 : la même famille, un peu plus grave et plus long.",
    "HQK_Finisher": "Finisher du couteau « la boîte à surprise » : craquement de glace (il gèle), swish + souffle de satin "
                    "(la lame laisse un ruban doré) qui s'enroule en battant, 4 parois de carton laqué qui claquent, le "
                    "couvercle qui tombe (coup sourd + grelots du nœud), la boîte qui tremble (cognements de plus en plus "
                    "serrés + manivelle de boîte à musique qui s'emballe sur 12 notes de do à sol + piquants qui percent), "
                    "POP (bouchon + ressort doré qui ondule + accord de cloches + grelots + paillettes), 2 « tink » du clin "
                    "d'oeil, froissement qui monte (il se roule en boule), ÉCLAT comme le finisher du Sheriff.",
    "HQK_Finisher_Special": "Le même à 5 kills et plus (boîte dorée) : scintillement d'étoile quand le couvercle tombe, "
                            "accord de l'étoile au POP, éclat plus gros (grappe de 14 cloches, glace brisée, vent).",
    "HQK_Kill": "Kill au couteau : la lame tranche + craquement de glace + coup sourd, signature de grelots qui claque "
                "à 0,045, mi givré de la lame, quelques paillettes.",
}


def env_bande(x, bande_):
    lo, hi = bande_ if bande_ else (None, None)
    y = bande(x, lo or 0.0, hi or SR / 2, 0.25) if (lo or hi) else x
    n = len(y)
    Nf = 1 << int(np.ceil(np.log2(n)))
    h = np.zeros(Nf)
    h[0] = 1
    h[1:Nf // 2] = 2
    h[Nf // 2] = 1
    e = np.abs(np.fft.ifft(np.fft.fft(y, Nf) * h)[:n])
    return np.convolve(e, np.ones(9) / 9, mode="same")


def sonie(x):
    """Sonie approchée (pondération K simplifiée, sans porte) : pour comparer des timbres différents (cloches contre
    coups graves) à RMS égal."""
    Nf = 1 << int(np.ceil(np.log2(len(x))))
    X = np.fft.rfft(x, Nf)
    f = np.maximum(np.fft.rfftfreq(Nf, 1 / SR), 1.0)
    w = 1 / np.sqrt(1 + (38.0 / f) ** 4) * (1 + (10 ** (4 / 20) - 1) / (1 + (1500 / f) ** 2))
    y = np.fft.irfft(X * w, Nf)[:len(x)]
    return -0.691 + 10 * np.log10(np.mean(y ** 2) + 1e-12)


def richesse(x):
    """Nombre de tiers d'octave (200 Hz - 9 kHz) à moins de 24 dB du plus fort : la « largeur » du spectre."""
    X = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    bords = 200 * 2 ** (np.arange(0, 17) / 3)
    e = np.array([X[(f >= a) & (f < b)].sum() for a, b in zip(bords[:-1], bords[1:])])
    return int(np.sum(e > e.max() * 10 ** (-24 / 10)))


def diagnostic(x):
    X = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    s = X.sum() + 1e-12
    return 100 * X[f > 8000].sum() / s, 100 * X[f > 10000].sum() / s, (f * X).sum() / s


def mesurer(nom, x):
    """Renvoie les lignes de SONS.md pour un son + la liste des écarts (contrat)."""
    P = N(0.010)
    xp = np.concatenate([np.zeros(P), x])
    cache = {}
    lignes, ecarts = [], []
    for ev in evenements().get(nom, []):
        if ev[0] == "A":
            _, lib, t, b, contrat, avant, apres, premiere = ev
            if b not in cache:
                cache[b] = env_bande(xp, b)
            tm, cr = bs.attaque(xp, cache[b], t + P / SR, avant, apres, premiere)
            tm = max(tm - P / SR, 0.0)
            ecart = (tm - t) * 1000
            if contrat:
                ecarts.append((nom, lib, t, tm))
            lignes.append("  - %s : **%.3f** (demandé %.3f, écart %+.0f ms)%s — crête locale %.1f dBFS"
                          % (lib, tm, t, ecart, "" if contrat else " [repère interne]", cr))
        elif ev[0] == "M":
            _, lib, t, b, contrat, demi = ev
            e = lisse(env_bande(x, b), 0.020)
            i0, i1 = max(N(t - demi), 0), min(N(t + demi), len(e) - 1)
            tm = (i0 + int(np.argmax(e[i0:i1]))) / SR
            if contrat:
                ecarts.append((nom, lib, t, tm))
            lignes.append("  - %s : **%.3f** (demandé %.3f, écart %+.0f ms)%s" % (lib, tm, t, (tm - t) * 1000,
                                                                               "" if contrat else " [repère interne]"))
        else:
            _, lib, t0, t1, b = ev
            e = lisse(env_bande(x, b), 0.02)
            i0, i1 = max(N(t0 - 0.05), 0), min(N(t1 + 0.05), len(e) - 1)
            seg = e[i0:i1]
            m = seg.max()
            k = np.nonzero(seg > 0.25 * m)[0]
            lignes.append("  - %s : demandé %.2f -> %.2f s ; mesuré (bande %s) : début %.2f, max %.2f, fin %.2f s"
                          % (lib, t0, t1, "%s-%s Hz" % (b[0] or 0, b[1] or "") if b else "pleine",
                             (i0 + k[0]) / SR, (i0 + int(np.argmax(seg))) / SR, (i0 + k[-1]) / SR))
    return lignes, ecarts


def ecrire_sons_md():
    L = ["# Sons du bundle « HOLLYQUILL » (Sheriff + couteau) — synthèse : audio/hollyquill/hollyquill_sons.py", "",
         "Mono 44,1 kHz 16 bits, faits maison (numpy), aucun enregistrement. Instants en secondes depuis le début du",
         "fichier (= début de l'action en jeu), MESURÉS dans le .wav : attaque = passage à 30 % de la montée de",
         "l'enveloppe dans la bande indiquée (bs.attaque) ; souffles = maximum de l'enveloppe lissée (20 ms) ; zones =",
         "début / maximum / fin de l'énergie (seuil 25 %) dans la bande. « Repère interne » = pas un moment du contrat.",
         "Sonie = pondération K simplifiée sans porte (pour comparer des timbres différents à RMS égal) ; richesse =",
         "nombre de tiers d'octave 200 Hz-9 kHz à moins de 24 dB du plus fort.", "",
         "## Pour caler et équilibrer",
         "- **Tir** : lancer la détonation licenciée, HQ_Tir_Couche et HQ_Tir_Meca au même instant (attaques à 0,000).",
         "  HQ_Tir_Couche est déjà 8 dB sous une détonation normalisée (crête -8 dBFS) : le jouer au MÊME Volume que la",
         "  détonation. HQ_Tir_Meca est au niveau de Basique_Tir_Meca (même Volume que lui, ≈ 0,45 x la détonation).",
         "- **Série de kills HQ_Kill_1..5** : fort crescendo dans les fichiers (sonie des 400 premières ms %s ;"
         % " -> ".join("%.1f" % sonie(bs.lire_wav(os.path.join(SORTIE, "HQ_Kill_%d.wav" % k))[:N(0.4)]) for k in range(1, 6)),
         "  richesse %s) renforcé par VOL_KILL progressif dans AnimsHollyquill (1,15 -> 1,72)."
         % " -> ".join(str(richesse(bs.lire_wav(os.path.join(SORTIE, "HQ_Kill_%d.wav" % k)))) for k in range(1, 6)),
         "  6e et plus : rejouer le 5 un peu plus aigu (PlaybackSpeed 1,03 / 1,06 / 1,09…).",
         "- **Swishs du couteau** : sommet à 0,040 s ; les lancer 40 ms AVANT l'instant où la lame passe (ou au milieu",
         "  du geste, comme aujourd'hui) ; crête -3 dBFS, à régler à l'oreille contre les swishs actuels.",
         "- Si une animation est accélérée, régler PlaybackSpeed dans le même rapport.", ""]
    ecarts = []
    for nom in SONS:
        chemin = os.path.join(SORTIE, nom + ".wav")
        if not os.path.exists(chemin):
            continue
        x = bs.lire_wav(chemin)
        c, r, r150 = ws.stats(x)
        hf8, hf10, centre = diagnostic(x)
        L.append("## %s.wav" % nom)
        L.append("- durée %.2f s ; crête %.1f dBFS ; RMS %.1f dBFS (RMS des 150 premières ms %.1f dBFS) ; sonie %.1f ; "
                 "richesse %d ; centre %d Hz ; > 8 kHz %.2f %% ; > 10 kHz %.3f %%"
                 % (len(x) / SR, c, r, r150, sonie(x), richesse(x), centre, hf8, hf10))
        L.append("- référence de niveau : " + NIVEAUX[nom]["ref"])
        L.append("- " + DESCRIPTIONS[nom])
        lignes, ec = mesurer(nom, x)
        L += lignes
        ecarts += ec
        L.append("")
    open(os.path.join(SORTIE, "SONS.md"), "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")
    return ecarts


if __name__ == "__main__":
    noms = [a for a in sys.argv[1:] if a in SONS] or list(SONS)
    for nom in noms:
        x = fabriquer(nom)
        ws.ecrire_wav(os.path.join(SORTIE, nom + ".wav"), x)
        ws.image(x, os.path.join(SORTIE, nom + ".png"))
        c, r, r150 = ws.stats(x)
        hf8, hf10, centre = diagnostic(x)
        print("%-20s %.2f s crête %5.1f RMS %5.1f R150 %5.1f sonie %5.1f rich %2d centre %4d >8k %.2f%% >10k %.3f%% "
              "bords %.4f/%.4f limiteur %.1f dB"
              % (nom, len(x) / SR, c, r, r150, sonie(x), richesse(x), centre, hf8, hf10, abs(x[0]), abs(x[-1]),
                 DRIVE.get(nom, 0.0)))
        if "--couches" in sys.argv and isinstance(MIXES.get(nom), Mix):
            print(MIXES[nom].rapport())
    for nom, lib, t, tm in ecrire_sons_md():
        if abs(tm - t) > 0.010:
            print("  /!\\ %s : %s mesuré à %.3f s (demandé %.3f s)" % (nom, lib, tm, t))
    print("SONS.md écrit.")
