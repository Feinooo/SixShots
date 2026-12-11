# -*- coding: utf-8 -*-
"""
SIX SHOTS (« SixShot Revolvers ») — tous les sons du LOBBY : caisses de skins, passe, récompenses du jour, boutique,
classé, interface. Fabriqués ici, de zéro : synthèse numpy faite maison, aucun enregistrement, aucun son repris d'un
jeu, d'un clip ou d'un artiste. Contrat : docs/lobby/CONTRAT_SONS.md.

    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I audio/lobby_sons.py [noms...] [--couches]

Sortie (audio/lobby/) : <nom>.wav (44,1 kHz, 16 bits, mono, crête <= -1 dBFS) + <nom>.png (enveloppe + spectrogramme)
+ SONS.md (durée, crête, RMS, sonie, instants MESURÉS), réécrit à chaque lancement à partir de tous les .wav présents
(on peut ne refaire qu'un son).

Outils : audio/watergun_sons.py (ws), audio/basique_sons.py (bs), audio/hollyquill/hollyquill_sons.py (hq), importés
tels quels par leur chemin (jamais modifiés) : cloches cristallines, glockenspiel, boîte à musique, grelots, chocs
(tic d'attaque + modes + masse), souffles, réverbération courte, limiteur, mastering.
Timbres ajoutés ici (modèles simples) :
  - pupitre de cuivres (fanfare) : harmoniques dont les aiguës montent plus vite que le volume, attaque « attrapée »
    par en dessous, vibrato tardif, 3 voix à peine désaccordées ;
  - chœur doux : 4 voix par note (vibrato et dérive lente propres), harmoniques passées dans les formants d'une voyelle ;
  - grosse cloche d'église à tierce MAJEURE (bourdon, prime, tierce, quinte, nominale...) : festive, pas triste ;
  - pièces de monnaie (modes d'un disque mince libre), caisse en bois et ses ferrures, loquet, gong court, marimba,
    « bonk » feutré, « pop » de bouchon, nappe et basse chaudes (harmoniques qui s'assombrissent).
Gamme : RÉ MAJEUR partout (ré fa# la : la « signature » du lobby). Public jeune : rien d'agressif, rien au-dessus de
~9 kHz (modes plafonnés à 8,6 kHz, adoucissement de bs.master), grave coupé sous 70 Hz (petits haut-parleurs).
Niveaux : la hiérarchie est DANS les fichiers (cible de sonie M400 par son, table NIVEAUX) : tous se jouent au même
Volume. Une graine par élément (reproductible).
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True          # n'écrit rien dans audio/__pycache__ (on ne touche qu'à audio/lobby)
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("hollyquill_sons", os.path.join(ICI, "hollyquill", "hollyquill_sons.py"))
hq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hq)
bs, ws = hq.bs, hq.ws                    # les mêmes modules d'outils (même hasard)

SR = ws.SR
T, piste, poser, bande, env, bruit = ws.T, ws.piste, ws.poser, ws.bande, ws.env, ws.bruit
norm, convol, forme_cloche, filtre_mobile = bs.norm, bs.convol, bs.forme_cloche, bs.filtre_mobile
etincelle, mat, corps, resonance = bs.etincelle, bs.mat, bs.corps, bs.resonance
ir_modes, sonner, impulsions, N, Mix = hq.ir_modes, hq.sonner, hq.impulsions, hq.N, hq.Mix

SORTIE = os.path.join(ICI, "lobby")
os.makedirs(SORTIE, exist_ok=True)


def graine(g):
    hq.graine(g)


def R():
    return ws.rng


def f_(nm):
    """'D6' -> 1174,7 Hz ('#' pour un dièse) ; un nombre passe tel quel."""
    return hq.hz(nm) if isinstance(nm, str) else float(nm)


def db(v):
    return 20 * np.log10(v + 1e-12)


# ============================================================ TIMBRES : cloches, lames, paillettes (ré majeur)
def note_cloche(nm, d=1.2, dec=0.4, g=1, brillance=1.0, chaleur=0.0, frappe=0.25, glock_=0.3):
    """LA cloche du lobby (le timbre de la « signature ») : cloche cristalline + une lame de glockenspiel à l'unisson
    (la lame donne une attaque nette et lisible sur un téléphone, la cloche la tenue qui chatoie)."""
    f = f_(nm)
    x = hq.cloche_cristal(f, d, dec, g=g, brillance=brillance, chaleur=chaleur, frappe=frappe)
    if glock_:
        x = norm(x) + glock_ * hq.glock(f, d, dec * 0.7, g=g + 500, maillet=0.25)
    return norm(x)


PAILL = ("D7", "E7", "F#7", "A7", "B7", "D8")


def paillettes(g, d, n=20, t_moy=0.2, t0=0.0, accorde=0.6, f_lo=3200.0, f_hi=7000.0, dec=(0.03, 0.10),
               uniforme=False, decroit=0.7, gamme=PAILL):
    """Paillettes / scintillement (comme hq.paillettes, accordées en ré majeur) : petites notes brillantes très courtes,
    de plus en plus rares (loi exponentielle) ou réparties (uniforme), et de plus en plus faibles."""
    graine(g)
    out = piste(d)
    for _ in range(n):
        t = t0 + (R().uniform(0, max(d - t0 - 0.06, 0.01)) if uniforme else R().exponential(t_moy))
        if t > d - 0.06:
            continue
        f = f_(gamme[int(R().integers(len(gamme)))]) if R().random() < accorde else R().uniform(f_lo, f_hi)
        dc = R().uniform(*dec)
        tin = ir_modes([f, f * 2.012, f * 2.76], [dc, dc * 0.4, dc * 0.3], [1.0, 0.12, 0.18], min(0.5, dc * 6),
                       0.0015, 0.4, phase0=True)
        a = R().uniform(0.35, 1.0) * max(0.05, 1 - decroit * (t - t0) / max(d - t0, 1e-3))
        poser(out, norm(tin), t, a)
    return norm(out)


def trille(g, notes, t0, t1, n, acc=1.0, d=None, dec=0.12, gain0=1.0, gain1=1.0, maillet=0.15):
    """Une suite de notes de glockenspiel (notes reprises en boucle) de t0 à t1 : acc < 1 = de plus en plus serrées
    (tension, roulement), acc > 1 = de plus en plus lentes. Gain qui glisse de gain0 à gain1. Posé à 0."""
    ts = hq.ralenti(t0, t1, n, acc) if acc != 1.0 else tuple(np.linspace(t0, t1, n))
    d = d or (t1 + 0.6)
    out = piste(d)
    for k, t in enumerate(ts):
        u = k / max(n - 1, 1)
        nm = notes[k % len(notes)]
        poser(out, hq.glock(f_(nm), min(0.6, d - t), dec, g=g + k, maillet=maillet), t, gain0 + (gain1 - gain0) * u)
    return out, ts


def montee_notes(g, notes, t0, t1, acc=0.9, d=None, dec=0.16, gain0=0.4, gain1=1.0, cloche_=0.35):
    """Glissando de notes qui monte (notes dans l'ordre) : glockenspiel + un soupçon de cloche cristalline."""
    n = len(notes)
    ts = hq.ralenti(t0, t1, n, acc) if n > 1 else (t0,)
    d = d or (t1 + 0.8)
    out = piste(d)
    for k, (t, nm) in enumerate(zip(ts, notes)):
        u = k / max(n - 1, 1)
        a = gain0 + (gain1 - gain0) * u
        poser(out, hq.glock(f_(nm), min(0.8, d - t), dec, g=g + k, maillet=0.2), t, a)
        if cloche_:
            poser(out, hq.cloche_cristal(f_(nm), min(0.8, d - t), dec * 1.2, g=g + 50 + k, frappe=0.1), t + 0.001,
                  a * cloche_)
    return out, ts


MARIMBA = ([1.0, 3.93, 9.24], [1.0, 0.30, 0.10], [1.0, 0.26, 0.05])


def marimba(nm, d=0.9, dec=0.35, g=1, maillet=0.12):
    """Lame de bois accordée (marimba) : fondamentale ronde + harmoniques 3,93 et 9,24 vite éteintes + maillet doux."""
    graine(g)
    f = f_(nm)
    x = norm(ir_modes([f * r for r in MARIMBA[0]], [dec * k for k in MARIMBA[1]], MARIMBA[2], d, 0.0008, 0.3,
                      phase0=True))
    t = T(d)
    x *= 1 - np.exp(-t / 0.0015)                       # maillet feutré : attaque arrondie
    poser(x, mat(250, 1800, 0.003, 0.03, 0.0005), 0, maillet)
    return norm(x)


# ============================================================ TIMBRES : cuivres, chœur, nappe, basse
def cuivre(nm, d, att=0.035, tenue=0.25, rel=0.18, g=1, eclat=0.8, voix=3, fmax=5500.0, vibrato=0.0035):
    """Un pupitre de cuivres (fanfare) : chaque voix = des harmoniques dont les aiguës montent plus vite que le volume
    (le « bwaa » d'un cuivre : plus il souffle, plus il brille), attaque attrapée par en dessous (1,8 % en 22 ms),
    petite surbrillance au début puis tenue à 80 %, vibrato qui arrive après 0,15 s ; voix désaccordées de ±4 cents.
    Harmoniques plafonnées à fmax et pente douce (fanfare ronde, jamais criarde)."""
    graine(g)
    f = f_(nm)
    n = N(d)
    t = np.arange(n) / SR
    e = np.where(t < att, np.sin(0.5 * np.pi * np.clip(t / att, 0, 1)) ** 2, 1.0)
    e = e * (0.80 + 0.20 * np.exp(-np.maximum(t - att, 0) / 0.07))
    e = e * np.exp(-np.maximum(t - att - tenue, 0) / rel)
    out = np.zeros(n)
    K = max(1, int(fmax // f))
    for v in range(voix):
        det = 1 + (v - (voix - 1) / 2) * 0.0023
        vib = 1 + vibrato * np.sin(2 * np.pi * R().uniform(5.0, 6.0) * t + R().random() * 6.283) \
            * np.clip((t - 0.15) / 0.2, 0, 1)
        scoop = 1 - 0.018 * np.exp(-t / 0.022)
        ph = 2 * np.pi * np.cumsum(f * det * vib * scoop) / SR + R().random() * 6.283
        for k in range(1, K + 1):
            out += k ** -0.95 * e ** (1 + eclat * 0.45 * (k - 1)) * np.sin(k * ph)
    out = norm(out)
    da = min(0.03, d)
    poser(out, norm(bande(bruit(da), 700, 3500, 0.3) * env(N(da), 0.002, 0.008)), 0, 0.05)   # le « t » du souffle
    return norm(out)


def cuivres(notes, d, g, **k):
    """Accord de cuivres (une voix de pupitre par note), même enveloppe."""
    out = piste(d)
    for i, nm in enumerate(notes):
        poser(out, cuivre(nm, d, g=g + 17 * i, **k), 0, 1.0 / (1 + 0.12 * i))
    return norm(out)


VOYELLES = {"a": ((730, 90, 1.0), (1090, 110, 0.5), (2440, 160, 0.16), (3300, 250, 0.07)),
            "o": ((500, 80, 1.0), (850, 100, 0.45), (2500, 160, 0.09), (3300, 250, 0.04)),
            "u": ((330, 60, 1.0), (750, 90, 0.22), (2400, 160, 0.04), (3300, 250, 0.02))}


def choeur(notes, d, att=0.3, tenue=1.0, rel=0.6, g=1, voyelle="a", voix=4, fmax=5000.0):
    """Chœur synthétique doux : pour chaque note, 4 voix (léger désaccord, vibrato et dérive lente propres à chacune),
    source riche (harmoniques en 1/k) dont chaque harmonique est pondérée par les formants de la voyelle (« a » ouvert,
    « o », « u » fermé) ; attaque lente en sin², tenue, extinction ; + un filet de souffle."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    e = np.where(t < att, np.sin(0.5 * np.pi * np.clip(t / att, 0, 1)) ** 2, 1.0)
    e = e * np.exp(-np.maximum(t - att - tenue, 0) / rel)
    F = VOYELLES[voyelle]

    def gain(fr):
        return 0.012 + sum(a / (1 + ((fr - fc) / bw) ** 2) for fc, bw, a in F)
    out = np.zeros(n)
    for nm in notes:
        f = f_(nm)
        K = max(1, int(fmax // f))
        for v in range(voix):
            det = 1 + R().uniform(-0.0035, 0.0035)
            derive = 1 + 0.0025 * norm(bande(bruit(d), 0, 4, 0.5))
            vib = 1 + 0.004 * np.sin(2 * np.pi * R().uniform(4.6, 5.8) * t + R().random() * 6.283) \
                * np.clip((t - 0.2) / 0.4, 0, 1)
            ph = 2 * np.pi * np.cumsum(f * det * derive * vib) / SR + R().random() * 6.283
            for k in range(1, K + 1):
                out += k ** -1.0 * gain(k * f) * np.sin(k * ph + R().random() * 6.283)
    out = norm(out) * e
    poser(out, norm(bande(bruit(d), 500, 3000, 0.3) * e), 0, 0.025)
    return norm(out)


def nappe(notes, d, att=0.15, tenue=0.5, rel=0.5, g=1, coupure=2200.0, voix=3, pente=1.4):
    """Nappe chaude (accord tenu) : dents de scie douces désaccordées, harmoniques au-dessus de « coupure » éteintes."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    e = np.where(t < att, np.sin(0.5 * np.pi * np.clip(t / att, 0, 1)) ** 2, 1.0)
    e = e * np.exp(-np.maximum(t - att - tenue, 0) / rel)
    out = np.zeros(n)
    for nm in notes:
        f = f_(nm)
        K = max(1, int(min(4 * coupure, 6000) // f))
        for v in range(voix):
            det = 1 + (v - (voix - 1) / 2) * 0.003
            ph = 2 * np.pi * f * det * t + R().random() * 6.283
            for k in range(1, K + 1):
                out += k ** -pente / (1 + (k * f / coupure) ** 4) * np.sin(k * ph + R().random() * 6.283)
    return norm(norm(out) * e)


def basse_chaude(nm, d, dec=1.0, g=1, coupure=900.0, att=0.006):
    """Basse chaude « pincée » : harmoniques douces dont la coupure descend (coupure -> 40 %) en 0,25 s : ronde, et
    ses harmoniques 2-5 la rendent audible sur un téléphone sans pousser l'infra-grave."""
    graine(g)
    f = f_(nm)
    n = N(d)
    t = np.arange(n) / SR
    e = (1 - np.exp(-t / att)) * np.exp(-t / dec)
    fc = coupure * (0.4 + 0.6 * np.exp(-t / 0.25))
    out = np.zeros(n)
    for k in range(1, int(4 * coupure // f) + 1):
        out += k ** -1.1 / (1 + (k * f / fc) ** 4) * np.sin(2 * np.pi * k * f * t + R().random() * 6.283)
    return norm(out * e)


GROSSE = ([0.5, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.04, 6.0],       # bourdon, prime, tierce MAJEURE, quinte,
          [3.0, 2.0, 1.6, 1.1, 1.5, 0.85, 0.65, 0.45, 0.30, 0.20],     # nominale, ... (cloche d'église « joyeuse »)
          [0.35, 0.55, 0.50, 0.20, 1.0, 0.38, 0.30, 0.20, 0.10, 0.06])


def grosse_cloche(nm, d, g, dec=1.0):
    """Grosse cloche (prime = nm ; on entend la nominale, une octave au-dessus) : partiels qui battent lentement
    (jumeaux désaccordés), coup du battant (choc médium + tic)."""
    graine(g)
    f = f_(nm)
    x = norm(ir_modes([f * r for r in GROSSE[0]], [dc * dec for dc in GROSSE[1]], GROSSE[2], d, battement=0.0012,
                      jumeau=0.6, phase0=True))
    poser(x, mat(250, 2500, 0.004, 0.05, 0.0008), 0, 0.30)
    poser(x, etincelle(900, 6000, 0.0007), 0, 0.20)
    return norm(x)


def bip_doux(nm, d=0.25, tenue=0.07, rel=0.04, g=1, fmax=5000.0):
    """Note d'alerte NETTE mais ronde : onde « carrée adoucie » (harmoniques impaires en 1/k^1.4, plafonnées), attaque
    de 2 ms, tenue courte, extinction rapide : on l'entend par-dessus un match sans qu'elle pique."""
    graine(g)
    f = f_(nm)
    n = N(d)
    t = np.arange(n) / SR
    e = np.clip(t / 0.002, 0, 1) * np.exp(-np.maximum(t - 0.002 - tenue, 0) / rel)
    out = np.zeros(n)
    for k in range(1, int(fmax // f) + 1, 2):
        out += k ** -1.4 * np.sin(2 * np.pi * k * f * t)
    return norm(out * e)


# ============================================================ TIMBRES : objets (caisse, loquet, pièces, gong...)
BOIS_CAISSE = ([212, 337, 528, 771, 1093, 1552, 2186],                   # la caisse : planches et volume d'air
               [0.034, 0.027, 0.021, 0.015, 0.011, 0.008, 0.0055],         # (dans le médium : un « toc » de bois qui
               [0.70, 1.00, 0.90, 0.70, 0.50, 0.32, 0.18])                 # passe sur un téléphone, pas un « boum »)
FERRURES = ([1873, 2741, 3628, 4807], [0.030, 0.022, 0.016, 0.010], [1.0, 0.8, 0.55, 0.35])   # coins en métal
LOQUET = ([2214, 3305, 4592, 5940], [0.045, 0.032, 0.022, 0.014], [1.0, 0.85, 0.6, 0.35])


def coup_caisse(g, force=1.0, d=0.35):
    """La caisse retombe sur son socle : coup de bois (modes de la caisse, assourdis) + masse + les ferrures."""
    graine(g)
    out = piste(d)
    poser(out, etincelle(900, 6500, 0.0006), 0, 0.30)
    poser(out, resonance(BOIS_CAISSE, d, 0.9 + 0.3 * force, -0.3, battement=0.0, excit=0.0012), 0.0003, 1.0)
    poser(out, mat(200, 1800, 0.008 + 0.005 * force, 0.08, 0.0008), 0, 0.8)
    poser(out, corps(230, 125, 0.020 + 0.010 * force, 0.2), 0, 0.5)
    poser(out, resonance(FERRURES, 0.15, 0.8), 0.002, 0.18)
    return norm(out)


def secousse(g, force):
    """Une secousse de la caisse : elle retombe (coup principal à 0), rebondit 28 ms après, le loquet et les
    ferrures cliquettent (3 à 6 petits chocs dans les 80 ms), l'objet enfermé cogne la paroi à 45 ms."""
    graine(g)
    nb = 3 + int(round(3 * force))
    cliq = [(0.004 + float(R().exponential(0.03)), float(R().uniform(0.95, 1.08)), float(R().uniform(0.10, 0.25)))
            for _ in range(nb)]
    reb = 0.028 + float(R().uniform(-0.004, 0.004))
    d = 0.45
    out = piste(d)
    poser(out, coup_caisse(g + 1, force), 0, 1.0)
    poser(out, coup_caisse(g + 2, force * 0.5), reb, 0.38)
    for i, (t, h, a) in enumerate(cliq):
        graine(g + 10 + i)
        poser(out, resonance(LOQUET, 0.08, 0.5, hauteur=h), t, a * force)
        poser(out, etincelle(2000, 8000, 0.0003), t, 0.08 * force)
    graine(g + 30)
    poser(out, mat(200, 1200, 0.006), 0.045, 0.25)
    poser(out, corps(260, 150, 0.012, 0.06), 0.045, 0.2)
    return norm(out)


def clac_loquet(g):
    """Le loquet saute : « CLAC » métallique franc (tic large bande + modes du loquet + petite masse)."""
    graine(g)
    d = 0.3
    out = piste(d)
    poser(out, etincelle(1200, 9000, 0.0006), 0, 0.9)
    poser(out, resonance(LOQUET, 0.25, 1.0, 0.1), 0.0003, 0.8)
    poser(out, mat(250, 2000, 0.006), 0, 0.5)
    poser(out, corps(260, 120, 0.020, 0.12), 0, 0.5)
    poser(out, resonance(FERRURES, 0.15, 0.6, hauteur=1.05), 0.006, 0.2)       # petit rebond du loquet
    return norm(out)


PIECE = ([1.0, 1.73, 2.33, 3.18, 3.91], [0.085, 0.06, 0.045, 0.032, 0.024], [1.0, 0.7, 0.5, 0.25, 0.15])


def piece(g, f0, longue=1.0, d=0.35):
    """Une pièce de monnaie qui tinte : modes d'un disque mince libre (1 / 1,73 / 2,33 / 3,18 / 3,91), chacun doublé
    d'un jumeau désaccordé (elle « frémit »), coup très bref + petit tic : « tchink » clair."""
    graine(g)
    ir = ir_modes([f0 * r for r in PIECE[0]], [dc * longue for dc in PIECE[1]], PIECE[2], d, battement=0.0025,
                  jumeau=0.45)
    x = norm(sonner(ir, [(0.0, 1.0)], d, 0.00012))
    poser(x, etincelle(2500, 8500, 0.00025), 0, 0.45)
    return norm(x)


def pieces(g, chutes, f_lo=1700.0, f_hi=2500.0, d=None):
    """Des pièces qui tombent sur un tas : chutes = [(instant, force)]. Chaque pièce tinte, frappe une pièce du tas
    (2e tintement, 1-4 ms après) et rebondit une fois (30-60 ms après). Posé à 0."""
    graine(g)
    P = [(t, a, float(R().uniform(f_lo, f_hi)), float(R().uniform(f_lo, f_hi)), float(R().uniform(0.7, 1.2)),
          float(R().uniform(0.001, 0.004)), float(R().uniform(0.25, 0.5)), float(R().uniform(0.03, 0.06)))
         for t, a in chutes]
    d = d or (max(c[0] for c in chutes) + 0.4)
    out = piste(d)
    for i, (t, a, f1, f2, lg, dt2, a2, dtr) in enumerate(P):
        poser(out, piece(g + 10 + i, f1, lg), t, a)
        poser(out, piece(g + 200 + i, f2, 0.6), t + dt2, a * a2)
        poser(out, piece(g + 400 + i, f1, 0.5), t + dtr, a * 0.3)
    return out


def pop(g, f0=380.0, f1=1250.0, d=0.12):
    """« Pop » de bouchon / bulle : une note qui grimpe très vite (f0 -> f1 en ~25 ms) et s'éteint, + petit tic."""
    graine(g)
    t = T(d)
    f = f1 + (f0 - f1) * np.exp(-t / 0.012)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = (np.sin(ph) + 0.2 * np.sin(2 * ph)) * np.exp(-t / 0.03) * (1 - np.exp(-t / 0.0008))
    x = norm(x)
    poser(x, etincelle(1500, 6500, 0.0003), 0, 0.25)
    poser(x, mat(500, 3000, 0.002, 0.02), 0, 0.25)
    return norm(x)


def bonk(g, f0=290.0, d=0.3, dec=0.07):
    """« Bonk » doux : petit tambour de bois creux frappé au maillet feutré (la note tombe de 30 % en 15 ms)."""
    graine(g)
    t = T(d)
    f = f0 * (1 + 0.3 * np.exp(-t / 0.015))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t / dec) + 0.55 * np.sin(2.0 * ph + 0.5) * np.exp(-t / (dec * 0.6)) \
        + 0.30 * np.sin(3.0 * ph + 1.1) * np.exp(-t / (dec * 0.35)) + 0.12 * np.sin(4.1 * ph + 2.0) * np.exp(-t / (dec * 0.2))
    x = norm(x * (1 - np.exp(-t / 0.0012)))
    poser(x, norm(ir_modes([f0 * 3.6, f0 * 5.2], [0.012, 0.008], [1.0, 0.5], min(d, 0.1), phase0=True)), 0.0005, 0.22)
    poser(x, mat(250, 1800, 0.003, 0.03, 0.0005), 0, 0.2)
    return norm(x)


GONG = ([1.0, 1.51, 1.94, 2.37, 2.88, 3.41, 4.02, 4.67],
        [1.0, 0.85, 0.75, 0.60, 0.50, 0.40, 0.32, 0.25],
        [1.0, 0.75, 0.85, 0.60, 0.50, 0.38, 0.28, 0.18])


def gong(g, f0=220.0, dec=0.22, d=0.6):
    """Petit gong frappé au maillet feutré : modes inharmoniques qui frémissent (jumeaux à 0,6 %), coup sourd."""
    graine(g)
    ir = ir_modes([f0 * r for r in GONG[0]], [dec * k for k in GONG[1]], GONG[2], d, battement=0.006, jumeau=0.7)
    x = norm(sonner(ir, [(0.0, 1.0)], d, 0.0012))
    poser(x, corps(f0 * 1.1, f0 * 0.8, 0.04, 0.2), 0, 0.35)
    poser(x, mat(150, 1500, 0.006), 0, 0.30)
    poser(x, etincelle(800, 5000, 0.0006), 0, 0.15)
    return norm(x)


# ============================================================ TIMBRES : souffles, lumière
def eclat_lumiere(g, d=0.5, taille=1.0):
    """La lumière qui jaillit : bouffée d'air clair dont la bande monte (1,5 -> 5,5 kHz en 80 ms) puis s'éteint,
    micro-scintillements, et (taille > 0,5) un « fwoum » médium-grave doux dessous."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    e = (1 - np.exp(-t / 0.004)) * np.exp(-t / (0.05 + 0.10 * taille))
    x = filtre_mobile(bruit(d), lambda tt: 1500 + 4000 * min(max(tt, 0) / 0.08, 1),
                      lambda tt: min(4000 + 4500 * min(max(tt, 0) / 0.08, 1), 8500)) * e
    x = norm(x)
    poser(x, norm(bande(impulsions(1500.0 * taille * e), 3000, 8000, 0.3)), 0, 0.25)
    if taille > 0.5:
        ew = (1 - np.exp(-t / 0.01)) * np.exp(-t / (0.08 + 0.08 * taille))
        poser(x, norm(bande(bruit(d), 120, 700, 0.3) * ew), 0, 0.5 * (taille - 0.4))
    return norm(x)


def aspiration(g, d=0.62, f0=300.0, f1=3600.0):
    """Aspiration (portail) : un souffle qui grossit de plus en plus vite et dont la bande monte (f0 -> f1), qui
    tourbillonne (modulation qui accélère), avec un « vwoum » grave qui monte dessous ; coupé net à la fin."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    u = t / d
    tourb = 0.78 + 0.22 * np.sin(2 * np.pi * np.cumsum(5 + 12 * u) / SR)
    e = (0.18 + 0.82 * u ** 2.0) * tourb * np.clip(t / 0.015, 0, 1)      # présente dès le début, puis elle grossit
    k = N(0.03)
    e[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2

    def fc(tt):
        return f0 * (f1 / f0) ** min(max(tt / d, 0), 1)
    x = norm(filtre_mobile(bruit(d), lambda tt: fc(tt) / 1.8, lambda tt: min(fc(tt) * 1.8, 8000)) * e)
    vw = ws.balayage_sin(75, 190, d) * (0.1 + 0.9 * u ** 2.5) * np.clip(t / 0.015, 0, 1)
    vw[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2
    poser(x, norm(vw), 0, 0.30)
    return norm(x)


def souffle_bref(g, d, f0, f1, f2, pic, grave=0.1):
    """Souffle de geste court (bs.souffle_geste) : la bande va de f0 à f1 (sommet à pic x d) puis vers f2."""
    return norm(bs.souffle_geste(d, f0, f1, f2, pic, g, grave))


def riser(g, d, lo0=300.0, lo1=4500.0):
    """Montée de souffle (ws.montee) : bande de bruit qui monte en grossissant."""
    graine(g)
    return norm(ws.montee(d, lo0, lo1, 1.0))


def coupe(x, t_fin, fondu=0.02):
    """Coupe un son à t_fin (fondu en cos² sur les « fondu » s qui précèdent) : une montée qui s'arrête pile sur
    l'accord."""
    x = x.copy()
    i1 = min(N(t_fin), len(x))
    i0 = max(i1 - N(fondu), 0)
    x[i0:i1] *= np.cos(np.linspace(0, np.pi / 2, i1 - i0)) ** 2
    x[i1:] = 0.0
    return x


def boum(g, d=0.9, f0=95, f1=48, dec=0.25):
    graine(g)
    return norm(ws.boum_grave(d, f0, f1, 1.0, dec))


def accord_cloches(out, t0, notes, d, dec, g, gain=0.5, brillance=1.0, chaleur=0.0, ecart=0.0, glock_=0.25,
                   frappe=0.3):
    """Accord de cloches du lobby posé dans un Mix (les notes graves un peu plus fortes, l'aigu un peu moins)."""
    for i, nm in enumerate(notes):
        out(note_cloche(nm, d - t0 - i * ecart, dec, g + i, brillance, chaleur, frappe, glock_), t0 + i * ecart,
            gain * (1.0 - 0.06 * i))


# ============================================================ LES SONS
# Les tables en MAJUSCULES donnent les moments (s depuis le début du fichier) : ce sont eux qu'on cale dans les
# animations (SONS.md donne les instants MESURÉS dans les .wav).

# ---------------- CAISSE : 3 secousses (0,00 / 0,45 / 0,85) + tension qui monte (1,20 s)
SECOUSSE = {"coups": (0.00, 0.45, 0.85), "forces": (0.55, 0.75, 1.00), "gains": (0.62, 0.80, 1.00), "d": 1.20}


def caisse_secousse():
    S = SECOUSSE
    d = S["d"]
    out = Mix(d)
    for i, (t, f, a) in enumerate(zip(S["coups"], S["forces"], S["gains"])):
        out(secousse(4001 + 50 * i, f), t, a)
    out(riser(4200, d, 350, 4200), 0, 0.10)                                             # tension : souffle qui monte
    tr, _ = trille(4210, ("A6", "D7"), 0.06, 1.14, 18, 0.93, d, 0.10, 0.10, 0.45, 0.12)  # roulement magique qui serre
    out(tr, 0, 0.32)
    for i, t in enumerate(S["coups"]):                                                   # la lumière s'échappe
        out(paillettes(4230 + i, 0.35, 3 + 3 * i, 0.08, 0.0, accorde=0.8), t + 0.01, 0.08 + 0.05 * i)
    return out


# ---------------- CAISSE : ouverture (1,00 s) : CLAC du loquet à 0,000, whoosh lumineux (sommet 0,15), souffle
OUVERTURE = {"clac": 0.000, "couvercle": 0.010, "whoosh": (0.025, 0.50, 0.27), "retombe": 0.300, "d": 1.00}


def caisse_ouverture():
    O = OUVERTURE
    d = O["d"]
    out = Mix(d)
    out(clac_loquet(4301), O["clac"], 1.0)                                               # CLAC
    out(coup_caisse(4302, 0.8), O["couvercle"], 0.55)                                    # le couvercle saute
    out(coup_caisse(4303, 0.35), O["retombe"], 0.22)                                     # il retombe, ouvert
    t0, dw, pic = O["whoosh"]                                                            # whoosh lumineux
    nw = N(dw)
    wh = filtre_mobile(bruit(dw), lambda tt: 700 * 6 ** min(max(tt / (pic * dw), 0), 1),
                       lambda tt: min(2400 * 2.7 ** min(max(tt / (pic * dw), 0), 1), 6500)) * forme_cloche(nw, pic, 4.5)
    out(norm(wh), t0, 0.26)
    out(eclat_lumiere(4305, 0.6, 0.6), 0.10, 0.20)
    gl, _ = montee_notes(4310, ("D6", "F#6", "A6", "D7", "F#7", "A7"), 0.03, 0.20, 0.85, d, 0.16, 0.25, 0.6, 0.3)
    out(gl, 0, 0.40)                                                                     # la lumière « chante »
    out(nappe(("D5", "A5", "D6"), d - 0.04, 0.12, 0.10, 0.35, 4320, 3000), 0.04, 0.16)
    out(norm(bande(bruit(d), 250, 2500, 0.3) * env(N(d), 0.01, 0.22)), 0.008, 0.18)    # souffle
    out(paillettes(4330, d - 0.05, 14, 0.18, 0.0), 0.05, 0.16)
    return out


# ---------------- RÉVÉLATIONS : la même signature (ré - fa# - la en cloches), de plus en plus grande
REV = {
    "Standard": {"d": 1.20, "notes": (("D6", 0.000),), "accord": 0.000},
    "Uncommon": {"d": 1.50, "notes": (("A5", 0.000), ("D6", 0.080)), "accord": 0.080},
    "Rare": {"d": 1.80, "notes": (("D6", 0.000), ("F#6", 0.045), ("A6", 0.090)), "accord": 0.140},
    "Epic": {"d": 2.10, "notes": (("A5", 0.000), ("D6", 0.040), ("F#6", 0.080), ("A6", 0.120)), "accord": 0.165},
    "Legendary": {"d": 2.50, "fanfare": (0.000, 0.110), "accord": 0.220, "carillon": (0.50, 0.085)},
    "Mythic": {"d": 3.00, "montee": (0.00, 0.60), "accord": 0.600},
    "Limited": {"d": 4.00, "montee": (0.00, 0.80), "accord": 0.800,
                "melodie": (("A6", 1.10), ("B6", 1.24), ("A6", 1.38), ("F#6", 1.52), ("D7", 1.70), ("E7", 1.88),
                            ("F#7", 2.06)),
                "cloche": 2.45},
}


def revele_standard():
    R_ = REV["Standard"]
    d = R_["d"]
    out = Mix(d)
    out(eclat_lumiere(5001, 0.4, 0.2), 0, 0.14)
    out(note_cloche("D6", d, 0.32, 5002, 0.8, 0.15, 0.2, 0.25), 0, 0.9)                 # « ding » sobre
    return out


def revele_uncommon():
    R_ = REV["Uncommon"]
    d = R_["d"]
    out = Mix(d)
    out(eclat_lumiere(5101, 0.45, 0.35), 0, 0.18)
    (n1, t1), (n2, t2) = R_["notes"]
    out(note_cloche(n1, d, 0.22, 5102, 0.9, 0.1, 0.25, 0.3), t1, 0.55)                  # « ti- »
    out(note_cloche(n2, d - t2, 0.40, 5103, 1.0, 0.15, 0.25, 0.3), t2, 0.85)            # « -ding »
    out(paillettes(5104, d - t2, 5, 0.12, 0.02, accorde=0.9), t2, 0.10)
    return out


def revele_rare():
    R_ = REV["Rare"]
    d = R_["d"]
    out = Mix(d)
    out(eclat_lumiere(5201, 0.5, 0.5), 0, 0.24)
    for i, (nm, t) in enumerate(R_["notes"]):                                            # arpège ré fa# la
        out(note_cloche(nm, 0.6, 0.16, 5210 + i, 1.0, 0.0, 0.25, 0.35), t, 0.48)
    ta = R_["accord"]                                                                    # accord brillant
    accord_cloches(out, ta, ("D6", "F#6", "A6", "D7"), d, 0.48, 5220, 0.48, 1.1, 0.0, 0.004)
    out(note_cloche("D5", d - ta, 0.6, 5230, 0.6, 0.35, 0.15, 0.0), ta, 0.30)           # le grave chaud
    out(paillettes(5240, d - ta, 10, 0.18, 0.02), ta, 0.15)
    return out


def revele_epic():
    R_ = REV["Epic"]
    d = R_["d"]
    out = Mix(d)
    out(eclat_lumiere(5301, 0.6, 0.7), 0, 0.30)
    for i, (nm, t) in enumerate(R_["notes"]):                                            # arpège la ré fa# la
        out(note_cloche(nm, 0.6, 0.15, 5310 + i, 1.0, 0.0, 0.25, 0.35), t, 0.46)
    ta = R_["accord"]
    accord_cloches(out, ta, ("D6", "F#6", "A6", "D7", "F#7"), d, 0.58, 5320, 0.46, 1.15, 0.0, 0.004)
    out(note_cloche("D5", d - ta, 0.75, 5330, 0.6, 0.4, 0.15, 0.0), ta, 0.36)
    out(note_cloche("A4", d - ta, 0.75, 5331, 0.5, 0.3, 0.1, 0.0), ta + 0.003, 0.24)
    out(corps(150, 72, 0.06, 0.4), ta, 0.30)                                             # petit poids
    tr, _ = trille(5340, ("D7", "F#7", "A7", "F#7"), ta + 0.05, ta + 0.95, 22, 1.0, d, 0.09, 0.55, 0.12, 0.1)
    out(tr, 0, 0.26)                                                                     # scintillement (trémolo)
    out(paillettes(5350, d - ta, 22, 0.0, 0.05, uniforme=True, decroit=0.8), ta, 0.22)
    return out


def revele_legendary():
    R_ = REV["Legendary"]
    d = R_["d"]
    out = Mix(d)
    p1, p2 = R_["fanfare"]
    ta = R_["accord"]
    for i, t in enumerate((p1, p2)):                                                     # « ta-ta- »
        out(cuivres(("A4", "A5"), 0.30, 5400 + 10 * i, att=0.012, tenue=0.045, rel=0.035), t, 0.42)
        out(note_cloche("A6", 0.5, 0.10, 5420 + i, 0.9, 0.0, 0.2, 0.3), t, 0.20)
    out(cuivres(("D5", "F#5", "A5", "D6"), d - ta, 5430, att=0.03, tenue=0.45, rel=0.32), ta, 0.55)   # « TAAA »
    accord_cloches(out, ta, ("D6", "F#6", "A6", "D7", "F#7", "A7"), d, 0.7, 5440, 0.42, 1.15, 0.0, 0.004)
    out(note_cloche("D5", d - ta, 0.9, 5450, 0.6, 0.4, 0.15, 0.0), ta, 0.34)
    out(boum(5455, 0.9, 95, 48, 0.25), ta, 0.40)
    out(eclat_lumiere(5456, 0.7, 0.9), ta, 0.30)
    tc, ec = R_["carillon"]                                                              # les cloches sonnent
    for i, nm in enumerate(("D7", "A6", "F#6", "D6", "A6", "D7")):
        out(note_cloche(nm, d - tc - i * ec, 0.35, 5460 + i, 1.0, 0.0, 0.3, 0.3), tc + i * ec, 0.30 - 0.02 * i)
    out(paillettes(5470, d - ta, 26, 0.0, 0.03, uniforme=True, decroit=0.8), ta, 0.24)
    return out


def revele_mythic():
    R_ = REV["Mythic"]
    d = R_["d"]
    out = Mix(d)
    a, ta = R_["montee"]
    out(coupe(riser(5501, ta, 250, 5000), ta), a, 0.40)
    gl, _ = montee_notes(5510, ("A5", "D6", "F#6", "A6", "D7", "F#7", "A7", "D8", "A7", "D8", "A7", "D8"),
                         0.02, ta - 0.05, 0.86, ta + 0.3, 0.10, 0.35, 0.75, 0.25)
    out(gl, a, 0.40)                                                                     # roulement de cloches qui monte
    nr = N(ta)
    gronde = bande(bruit(ta), 70, 300, 0.3) * np.linspace(0, 1, nr) ** 2.5
    out(norm(gronde), a, 0.22)                                                           # le sol gronde
    # EXPLOSION DE CLOCHES : 3 octaves de ré majeur, chaque cloche frappée un peu au hasard dans les 90 ms
    graine(5520)
    grappe = ("D5", "A5", "D6", "F#6", "A6", "D7", "F#7", "A7", "D8", "F#6", "A6", "D7", "F#7", "A7")
    offs = [float(R().uniform(0, 0.09)) if i > 4 else 0.002 * i for i in range(len(grappe))]
    decs = [float(R().uniform(0.7, 1.15)) for _ in grappe]
    gns = [float(R().uniform(0.28, 0.42)) for _ in grappe]
    for i, nm in enumerate(grappe):
        out(note_cloche(nm, d - ta - offs[i], decs[i], 5530 + i, 1.15, 0.25 if i < 2 else 0.0, 0.3, 0.25),
            ta + offs[i], gns[i])
    out(cuivres(("D4", "A4", "D5", "F#5"), d - ta, 5560, att=0.025, tenue=1.0, rel=0.6, eclat=0.7), ta, 0.40)
    out(basse_chaude("D3", d - ta, 1.3, 5570, 1000), ta, 0.45)                            # basse chaude
    out(basse_chaude("D2", d - ta, 0.9, 5571, 500), ta, 0.07)
    out(boum(5572, 1.2, 100, 55, 0.28), ta, 0.45)
    out(eclat_lumiere(5573, 0.9, 1.0), ta, 0.36)
    tr, _ = trille(5574, ("D8", "A7", "F#7", "A7"), ta + 0.12, ta + 1.6, 30, 1.0, d, 0.08, 0.6, 0.08, 0.1)
    out(tr, 0, 0.20)
    out(paillettes(5580, d - ta, 55, 0.0, 0.04, uniforme=True, decroit=0.85), ta, 0.34)  # pluie d'étincelles
    return out


def revele_limited():
    R_ = REV["Limited"]
    d = R_["d"]
    out = Mix(d)
    a, ta = R_["montee"]
    sec, t, f = [], 0.0, 0.40                                                            # grelots en crescendo
    while t < ta - 0.03:
        sec.append((t, f))
        t += 0.085
        f = min(1.0, f * 1.17)
    out(hq.grelots(ta + 0.4, sec, n=10, g=5601), 0, 0.34)
    gl, _ = montee_notes(5610, ("D6", "E6", "F#6", "G6", "A6", "B6", "C#7", "D7", "E7", "F#7", "A7", "D8"),
                         0.05, ta - 0.06, 0.9, ta + 0.4, 0.14, 0.32, 0.62, 0.3)
    out(gl, 0, 0.36)                                                                     # carillon qui monte
    out(choeur(("A4", "D5", "F#5"), ta + 0.12, 0.62, 0.0, 0.08, 5620, "u"), 0.10, 0.20)  # le chœur s'éveille (« ou »)
    out(coupe(riser(5625, ta, 400, 4200), ta), 0, 0.14)
    # LA RÉVÉLATION (accord) : cloches + chœur « a » + basse + grelots secoués fort + lumière
    accord_cloches(out, ta, ("D6", "F#6", "A6", "D7", "F#7"), d, 0.75, 5630, 0.40, 1.1, 0.0, 0.004)
    out(note_cloche("D5", d - ta, 1.0, 5640, 0.6, 0.45, 0.2, 0.0), ta, 0.34)
    out(choeur(("D4", "F#4", "A4", "D5", "F#5"), d - ta, 0.10, 0.9, 0.6, 5641, "a"), ta, 0.28)
    out(basse_chaude("D3", d - ta, 1.0, 5650, 800), ta, 0.30)
    out(boum(5651, 1.0, 85, 44, 0.26), ta, 0.30)
    out(eclat_lumiere(5652, 0.8, 0.9), ta, 0.30)
    out(hq.grelots(d - ta, [(0.0, 1.0), (0.09, 0.8), (0.18, 0.6), (0.29, 0.45), (0.40, 0.3)], n=12, g=5653), ta, 0.36)
    out(paillettes(5654, 1.2, 30, 0.25, 0.02), ta, 0.22)
    # LE CARILLON (motif maison en ré majeur), grelots légers sur chaque note
    for i, (nm, t) in enumerate(R_["melodie"]):
        out(note_cloche(nm, d - t, 0.38, 5660 + i, 1.0, 0.0, 0.3, 0.4), t, 0.28 if nm != "D7" else 0.34)
    out(hq.grelots(d - 1.05, [(t - 1.05, 0.45) for _, t in R_["melodie"]], n=6, g=5670, longueur=0.7), 1.05, 0.12)
    # LA GROSSE CLOCHE FINALE (+ cloches, chœur qui s'ouvre, basse, pluie d'étincelles)
    tc = R_["cloche"]
    out(grosse_cloche("D4", d - tc, 5680, 1.0), tc, 0.75)
    out(note_cloche("D5", d - tc, 1.2, 5681, 0.7, 0.4, 0.25, 0.0), tc + 0.002, 0.30)
    accord_cloches(out, tc + 0.004, ("A6", "D7", "F#7"), d, 0.8, 5682, 0.26, 1.0, 0.0, 0.006)
    out(choeur(("D5", "F#5", "A5", "D6"), d - tc, 0.15, 0.7, 0.6, 5690, "a"), tc, 0.24)
    out(basse_chaude("D3", d - tc, 1.2, 5691, 700), tc, 0.22)
    out(paillettes(5692, d - tc, 40, 0.0, 0.03, uniforme=True, decroit=0.85), tc, 0.24)
    out(hq.grelots(d - tc, [(0.0, 0.8), (0.1, 0.5), (0.22, 0.3)], n=8, g=5693), tc, 0.18)
    return out


# ---------------- DOUBLON (0,90 s) : l'objet se change en pièces (petit « pouf » doré), cascade de pièces
DOUBLON = {"pouf": 0.000, "pieces": (0.06, 0.66), "n": 14, "d": 0.90}


def doublon():
    D = DOUBLON
    d = D["d"]
    out = Mix(d)
    out(eclat_lumiere(6001, 0.35, 0.35), 0, 0.30)                                       # pouf
    out(note_cloche("A6", 0.5, 0.12, 6002, 1.0, 0.0, 0.2, 0.4), 0.0, 0.40)               # « bling » (la -> ré)
    out(note_cloche("D7", 0.5, 0.14, 6003, 1.0, 0.0, 0.2, 0.4), 0.035, 0.42)
    a, b = D["pieces"]
    n = D["n"]
    graine(6010)
    chutes = [(a + (b - a) * (k / (n - 1)) ** 1.25 + (float(R().uniform(-0.008, 0.008)) if k else 0.0),
               (0.75 + 0.25 * float(R().random())) * (1 - 0.45 * k / n)) for k in range(n)]
    out(pieces(6020, chutes, d=d), 0, 0.72)                                             # la cascade
    nb = N(b - a + 0.1)
    out(norm(bande(bruit(b - a + 0.1), 2200, 6500, 0.3) * forme_cloche(nb, 0.3, 3.0)), a, 0.04)   # le tas qui bouge
    return out


# ---------------- ACHAT (0,70 s) : « ka » (le tiroir) à 0,000, « tching » (la clochette) à 0,070, pièces
ACHAT = {"ka": 0.000, "tching": 0.070, "d": 0.70}


def achat():
    A = ACHAT
    d = A["d"]
    out = Mix(d)
    graine(6101)                                                                         # « ka » : levier + tiroir
    ka = piste(0.2)
    poser(ka, etincelle(1100, 8000, 0.0005), 0, 0.7)
    poser(ka, resonance(FERRURES, 0.12, 0.7, hauteur=0.8), 0.0003, 0.6)
    poser(ka, mat(250, 2200, 0.007), 0, 0.6)
    poser(ka, corps(240, 120, 0.02, 0.12), 0, 0.55)
    poser(ka, etincelle(2000, 8000, 0.0004), 0.018, 0.35)
    poser(ka, resonance(LOQUET, 0.08, 0.6, hauteur=1.1), 0.0183, 0.3)
    out(norm(ka), A["ka"], 0.85)
    tc = A["tching"]                                                                     # « tching » joyeux
    out(note_cloche("A6", d - tc, 0.30, 6110, 1.1, 0.0, 0.35, 0.5), tc, 0.62)
    out(note_cloche("D7", d - tc, 0.36, 6111, 1.1, 0.0, 0.3, 0.5), tc + 0.003, 0.62)
    out(note_cloche("F#7", d - tc, 0.28, 6112, 1.0, 0.0, 0.2, 0.3), tc + 0.006, 0.30)
    out(pieces(6120, [(0.085, 0.8), (0.13, 0.6), (0.19, 0.5), (0.26, 0.35)], d=d), 0, 0.42)
    out(paillettes(6130, d - tc, 8, 0.1, 0.02), tc, 0.12)
    return out


# ---------------- REFUS (0,35 s) : petit « bonk » doux + petit rebond
REFUS = {"bonk": 0.000, "rebond": 0.085, "d": 0.35}


def refus():
    F = REFUS
    out = Mix(F["d"])
    out(bonk(6201, 330, F["d"], 0.07), F["bonk"], 1.0)
    out(bonk(6202, 294, F["d"] - F["rebond"], 0.05), F["rebond"], 0.30)
    return out


# ---------------- RÉCLAMER (0,80 s) : « pop » à 0,000 + paillettes qui montent + petit « ting » final
RECLAMER = {"pop": 0.000, "paillettes": (0.035, 0.42), "ting": 0.46, "d": 0.80}


def reclamer():
    C = RECLAMER
    d = C["d"]
    out = Mix(d)
    out(pop(6301), C["pop"], 1.0)
    a, b = C["paillettes"]
    gl, _ = montee_notes(6310, ("D6", "F#6", "A6", "B6", "D7", "E7", "F#7", "A7", "B7"), a, b, 0.92, d, 0.10,
                         0.35, 0.75, 0.25)
    out(gl, 0, 0.55)
    nb = N(b - a + 0.1)
    fr = filtre_mobile(bruit(b - a + 0.1), lambda tt: 2000 * 2.6 ** min(max(tt / (b - a), 0), 1),
                       lambda tt: min(4500 * 1.8 ** min(max(tt / (b - a), 0), 1), 8500)) * forme_cloche(nb, 0.7, 3.0)
    out(norm(fr), a, 0.08)                                                               # frottis qui monte
    out(note_cloche("D7", d - C["ting"], 0.26, 6320, 1.0, 0.0, 0.25, 0.4), C["ting"], 0.42)
    out(note_cloche("A7", d - C["ting"], 0.22, 6321, 0.9, 0.0, 0.2, 0.3), C["ting"] + 0.004, 0.22)
    out(paillettes(6330, d - a, 10, 0.15, 0.03, accorde=0.8), a, 0.14)
    return out


# ---------------- PALIER (1,40 s) : montée rapide (0,00 -> 0,30) + ACCORD MAJEUR à 0,32
PALIER = {"montee": (0.00, 0.28), "accord": 0.320, "d": 1.40}


def palier():
    P = PALIER
    d = P["d"]
    out = Mix(d)
    a, b = P["montee"]
    ta = P["accord"]
    out(coupe(riser(6401, ta, 500, 5000), ta), 0, 0.28)
    gl, _ = montee_notes(6410, ("D5", "F#5", "A5", "D6", "F#6", "A6", "D7"), a, b, 0.85, d, 0.12, 0.3, 0.65, 0.2)
    out(gl, 0, 0.42)
    accord_cloches(out, ta, ("D6", "F#6", "A6", "D7"), d, 0.55, 6420, 0.45, 1.1, 0.0, 0.004)
    out(cuivres(("D5", "F#5", "A5"), d - ta, 6430, att=0.02, tenue=0.25, rel=0.35, eclat=0.7), ta, 0.40)
    out(note_cloche("D5", d - ta, 0.7, 6440, 0.6, 0.35, 0.15, 0.0), ta, 0.30)
    out(corps(150, 72, 0.06, 0.4), ta, 0.30)
    out(eclat_lumiere(6441, 0.6, 0.6), ta, 0.24)
    out(paillettes(6450, d - ta, 16, 0.0, 0.03, uniforme=True, decroit=0.8), ta, 0.18)
    return out


# ---------------- JOUR (1,20 s) : carillon d'accueil chaleureux (la ré fa# la, boîte à musique + cloches chaudes)
JOUR = {"motif": (("A5", 0.00), ("D6", 0.12), ("F#6", 0.24), ("A6", 0.36)), "d": 1.20}


def carillon_accueil(out, d, g, gain=1.0, octave=False):
    for i, (nm, t) in enumerate(JOUR["motif"]):
        out(hq.boite(f_(nm), d - t, 0.55, g=g + i), t, 0.55 * gain)
        out(note_cloche(nm, d - t, 0.45, g + 10 + i, 0.7, 0.3, 0.2, 0.2), t + 0.002, 0.42 * gain)
        if octave:
            out(hq.glock(f_(nm) * 2, min(0.8, d - t), 0.25, g=g + 20 + i, maillet=0.2), t + 0.003, 0.22 * gain)


def jour():
    d = JOUR["d"]
    out = Mix(d)
    carillon_accueil(out, d, 6501)
    out(nappe(("D4", "A4", "D5", "F#5"), d - 0.30, 0.18, 0.25, 0.4, 6520, 1800), 0.30, 0.20)   # chaleur dessous
    out(paillettes(6530, d - 0.36, 6, 0.15, 0.02, accorde=1.0), 0.36, 0.08)
    return out


# ---------------- JOUR 10 (2,50 s) : le même carillon, en grand : accord plein à 0,50, écho à l'octave, étincelles
JOUR10 = {"accord": 0.500, "echo": (("A6", 0.86), ("D7", 0.96), ("F#7", 1.06), ("A7", 1.16)), "final": 1.30,
          "d": 2.50}


def jour10():
    J = JOUR10
    d = J["d"]
    out = Mix(d)
    carillon_accueil(out, d, 6601, 1.0, octave=True)
    ta = J["accord"]
    accord_cloches(out, ta, ("D6", "F#6", "A6", "D7", "F#7"), d, 0.75, 6620, 0.40, 1.05, 0.15, 0.004)
    out(note_cloche("D5", d - ta, 0.9, 6630, 0.6, 0.45, 0.2, 0.0), ta, 0.34)
    out(cuivres(("D5", "F#5", "A5", "D6"), d - ta, 6631, att=0.04, tenue=0.5, rel=0.45, eclat=0.6), ta, 0.30)
    out(nappe(("D4", "A4", "D5"), d - ta, 0.1, 0.8, 0.6, 6632, 1600), ta, 0.22)
    out(boum(6633, 0.9, 90, 46, 0.22), ta, 0.26)
    out(eclat_lumiere(6634, 0.7, 0.8), ta, 0.26)
    for i, (nm, t) in enumerate(J["echo"]):                                              # écho à l'octave
        out(hq.boite(f_(nm), d - t, 0.4, g=6640 + i), t, 0.30)
        out(hq.glock(f_(nm), min(0.8, d - t), 0.3, g=6650 + i, maillet=0.2), t + 0.002, 0.20)
    tf = J["final"]
    accord_cloches(out, tf, ("D7", "A7"), d, 0.6, 6660, 0.24, 1.0, 0.0, 0.01)
    out(paillettes(6670, d - ta, 34, 0.0, 0.03, uniforme=True, decroit=0.85), ta, 0.22)
    return out


# ---------------- CLASSÉ : adversaire trouvé (1,20 s) : 2 notes nettes (0,000 / 0,150) + IMPACT à 0,330
TROUVE = {"notes": (("A5", 0.000), ("E6", 0.150)), "impact": 0.330, "d": 1.20}


def classe_trouve():
    C = TROUVE
    d = C["d"]
    out = Mix(d)
    for i, (nm, t) in enumerate(C["notes"]):
        out(bip_doux(nm, 0.3, 0.075, 0.045, 6701 + i), t, 0.38)                          # « ding » d'alerte
        out(note_cloche(nm, d - t, 0.25, 6710 + i, 1.0, 0.0, 0.3, 0.4), t, 0.60)
        out(bip_doux(f_(nm) * 0.5, 0.3, 0.075, 0.045, 6705 + i), t, 0.25)                # l'octave grave : du corps
    ti = C["impact"]
    ns = N(ti - 0.17)
    swell = bande(bruit(ti - 0.17), 600, 5000, 0.3) * np.linspace(0, 1, ns) ** 3
    out(norm(swell), 0.17, 0.22)                                                         # aspiration avant l'impact
    out(boum(6720, 0.9, 110, 50, 0.22), ti, 0.75)                                        # IMPACT
    out(mat(150, 1800, 0.014, 0.1, 0.0006), ti, 0.55)
    out(etincelle(800, 7000, 0.0008), ti, 0.50)
    out(cuivres(("A3", "E4", "A4", "E5"), d - ti, 6730, att=0.01, tenue=0.12, rel=0.22, eclat=0.75), ti, 0.42)
    accord_cloches(out, ti, ("A5", "E6", "A6"), d, 0.4, 6740, 0.32, 1.0, 0.2, 0.003)
    graine(6750)
    out(resonance(([2380, 3420, 4170, 5260], [0.12, 0.09, 0.07, 0.05], [1.0, 0.8, 0.6, 0.4]), 0.5, 1.0, -0.2,
                  battement=0.006, excit=0.0006), ti + 0.001, 0.16)                       # « shing » métallique doux
    return out


# ---------------- CLASSÉ : on monte de rang (2,20 s) : fanfare héroïque ré (0,00) - la (0,12) - RÉ (0,24)
MONTE = {"notes": (("D5", 0.000), ("A5", 0.120), ("D6", 0.240)), "accord": 0.240, "envol": (0.62, 0.95), "d": 2.20}


def classe_monte():
    M = MONTE
    d = M["d"]
    out = Mix(d)
    ta = M["accord"]
    out(coupe(riser(6801, ta, 400, 3500), ta), 0, 0.16)
    for i, (nm, t) in enumerate(M["notes"][:2]):                                         # « ta - ta - »
        out(cuivres((nm, f_(nm) / 2), 0.3, 6810 + 10 * i, att=0.015, tenue=0.06, rel=0.04), t, 0.48)
        out(note_cloche(nm, 0.5, 0.12, 6830 + i, 0.9, 0.0, 0.2, 0.3), t, 0.18)
    out(cuivres(("D6", "A5", "F#5", "D5"), d - ta, 6840, att=0.03, tenue=0.75, rel=0.4, eclat=0.85), ta, 0.60)  # TAAA
    accord_cloches(out, ta, ("D6", "F#6", "A6", "D7"), d, 0.7, 6850, 0.36, 1.1, 0.0, 0.004)
    out(boum(6860, 1.0, 100, 50, 0.28), ta, 0.45)                                        # timbale
    out(eclat_lumiere(6861, 0.6, 0.8), ta, 0.22)
    a, b = M["envol"]                                                                    # envol final
    gl, _ = montee_notes(6870, ("D7", "E7", "F#7", "A7", "B7", "D8"), a, b, 0.9, d, 0.16, 0.25, 0.55, 0.3)
    out(gl, 0, 0.30)
    out(paillettes(6880, d - ta, 22, 0.0, 0.05, uniforme=True, decroit=0.8), ta, 0.18)
    return out


# ---------------- CLASSÉ : on descend de rang (1,50 s) : la - fa# - ré - si (marimba doux) puis si mineur feutré
DESCEND = {"notes": (("A5", 0.000), ("F#5", 0.160), ("D5", 0.320), ("B4", 0.480)), "nappe": 0.470, "d": 1.50}


def classe_descend():
    C = DESCEND
    d = C["d"]
    out = Mix(d)
    for i, (nm, t) in enumerate(C["notes"]):
        out(marimba(nm, d - t, 0.30 + 0.06 * i, 6901 + i, 0.12), t, 0.62 - 0.07 * i)
        out(note_cloche(nm, d - t, 0.3, 6910 + i, 0.5, 0.2, 0.1, 0.0), t + 0.002, 0.16)
    tn = C["nappe"]
    out(nappe(("B3", "F#4", "B4", "D5"), d - tn, 0.12, 0.35, 0.45, 6920, 1300), tn, 0.22)
    out(souffle_bref(6930, 0.55, 2400, 1200, 450, 0.25, 0.1), 0.0, 0.10)               # souffle qui descend
    return out


# ---------------- CLASSÉ : victoire (2,00 s) : TA (0,00) - ta (0,15) - TAAA (0,30) + cloches et étincelles
VICTOIRE = {"coups": (0.000, 0.150, 0.300), "d": 2.00}


def classe_victoire():
    V = VICTOIRE
    d = V["d"]
    out = Mix(d)
    t1, t2, t3 = V["coups"]
    out(cuivres(("D5", "F#5", "A5", "D6"), 0.35, 7001, att=0.012, tenue=0.07, rel=0.05), t1, 0.52)   # TA
    out(note_cloche("D7", 0.6, 0.16, 7010, 1.0, 0.0, 0.3, 0.4), t1, 0.24)
    out(boum(7011, 0.5, 110, 60, 0.10), t1, 0.32)
    out(eclat_lumiere(7012, 0.4, 0.6), t1, 0.20)
    out(cuivres(("G5", "B5", "D6"), 0.3, 7020, att=0.012, tenue=0.06, rel=0.05), t2, 0.56)          # ta
    out(note_cloche("B6", 0.5, 0.14, 7021, 1.0, 0.0, 0.25, 0.4), t2, 0.20)
    out(cuivres(("D5", "F#5", "A5", "D6", "F#6"), d - t3, 7030, att=0.03, tenue=0.6, rel=0.45, eclat=0.9), t3, 0.62)
    accord_cloches(out, t3, ("D6", "F#6", "A6", "D7", "F#7", "A7"), d, 0.7, 7040, 0.40, 1.15, 0.0, 0.004)
    out(note_cloche("D5", d - t3, 0.9, 7050, 0.6, 0.4, 0.15, 0.0), t3, 0.34)
    out(boum(7051, 1.0, 95, 46, 0.28), t3, 0.55)
    out(eclat_lumiere(7052, 0.7, 1.0), t3, 0.30)
    gl, _ = montee_notes(7060, ("D8", "A7", "F#7", "D7", "A6", "F#6", "D6"), t3 + 0.25, t3 + 0.85, 1.12, d, 0.18,
                         0.5, 0.25, 0.3)
    out(gl, 0, 0.26)                                                                     # cascade d'étincelles qui retombe
    out(paillettes(7070, d - t3, 34, 0.0, 0.03, uniforme=True, decroit=0.8), t3, 0.24)
    return out


# ---------------- CLASSÉ : défaite (1,60 s) : ré (0,00) -> la grave (0,24), nappe feutrée de ré mineur
DEFAITE = {"notes": (("D5", 0.000), ("A4", 0.240)), "nappe": 0.230, "d": 1.60}


def classe_defaite():
    C = DEFAITE
    d = C["d"]
    out = Mix(d)
    for i, (nm, t) in enumerate(C["notes"]):
        out(marimba(nm, d - t, 0.45 + 0.15 * i, 7101 + i, 0.10), t, 0.65 - 0.05 * i)
        out(note_cloche(nm, d - t, 0.4, 7110 + i, 0.4, 0.3, 0.05, 0.0), t + 0.002, 0.14)
    tn = C["nappe"]
    out(nappe(("D3", "A3", "D4", "F4", "A4"), d - tn, 0.15, 0.45, 0.5, 7120, 1100), tn, 0.36)
    out(corps(140, 80, 0.05, 0.3), C["notes"][1][1], 0.14)
    return out


# ---------------- MANCHE (0,60 s) : coup de gong court et sec, neutre
MANCHE = {"gong": 0.000, "d": 0.60}


def manche():
    d = MANCHE["d"]
    out = Mix(d)
    out(gong(7201, 293.7, 0.13, d), 0, 1.0)                                              # (ré : jamais faux avec le lobby)
    out(gong(7202, 293.7 * 2.03, 0.07, d), 0.001, 0.30)                                 # éclat du bord du gong
    return out


# ---------------- PORTAIL (1,00 s) : aspiration (0,00 -> 0,60) + « fwoump » d'entrée à 0,60 + scintillement
PORTAIL = {"aspiration": (0.00, 0.45), "entree": 0.450, "scintille": (("D7", 0.460), ("A7", 0.495), ("D8", 0.530)),
           "d": 1.00}


def portail():
    P = PORTAIL
    d = P["d"]
    out = Mix(d)
    a, b = P["aspiration"]
    out(aspiration(7301, b - a + 0.01, 300, 3600), a, 0.85)
    te = P["entree"]
    out(mat(150, 900, 0.03, 0.15, 0.002), te, 0.40)                                     # « fwoump »
    out(corps(190, 90, 0.03, 0.2), te, 0.30)
    for i, (nm, t) in enumerate(P["scintille"]):
        out(hq.glock(f_(nm), d - t, 0.2, g=7310 + i, maillet=0.15), t, 0.30 - 0.04 * i)
    out(paillettes(7320, d - te, 12, 0.12, 0.02, accorde=0.9), te, 0.18)
    return out


# ---------------- OUVRIR / FERMER un panneau (0,25 s) : souffle court qui monte / qui descend, très discret
def ouvrir():
    d = 0.25
    out = Mix(d)
    out(souffle_bref(7401, 0.22, 450, 2200, 2600, 0.72, 0.08), 0.0, 1.0)
    graine(7402)
    t = T(0.08)
    bl = ws.balayage_sin(620, 1050, 0.08) * np.sin(np.pi * t / 0.08) ** 2
    out(norm(bl), 0.10, 0.14)                                                            # petite bulle qui monte
    return out


def fermer():
    d = 0.25
    out = Mix(d)
    out(souffle_bref(7501, 0.22, 2400, 1500, 450, 0.30, 0.08), 0.0, 1.0)
    graine(7502)
    t = T(0.08)
    bl = ws.balayage_sin(1000, 600, 0.08) * np.sin(np.pi * t / 0.08) ** 2
    out(norm(bl), 0.04, 0.14)                                                            # petite bulle qui descend
    return out


# ---------------- ROULETTE : un « tic » de cliquet (0,06 s), à jouer jusqu'à 20 fois par seconde
def roulette_tic():
    d = 0.06
    out = Mix(d)
    graine(7601)
    out(etincelle(1500, 8000, 0.00025, 0.004), 0, 0.55)
    out(norm(ir_modes([2140, 3360, 4710], [0.006, 0.004, 0.0025], [1.0, 0.6, 0.3], d)), 0.0002, 0.7)   # la languette
    out(norm(ir_modes([930, 1460], [0.005, 0.0035], [1.0, 0.6], d)), 0.0002, 0.35)                     # le moyeu
    return out


# ============================================================ NIVEAUX, PIÈCES, MASTERING
PIECE_UI = (0.3, 0.05, 0.07, 400, 7000)           # interface : sec, tout près
PIECE_SALLE = (0.8, 0.15, 0.15, 250, 7500)        # lobby : un peu d'espace
PIECE_GRANDE = (1.3, 0.26, 0.20, 250, 7000)       # les grands moments

# cible = sonie M400 (pondération K, maximum sur 400 ms glissantes, comme la « sonie momentanée » EBU, sans porte) :
# repères du jeu : Basique_Kill_1 -10,7 ; HQ_Kill_1 -11,5 -> HQ_Kill_5 -6,3 ; finishers -9,8 à -11,9 ; WG_Tir -13,4 ;
# Basique_Sortie -18,2 ; Basique_Vide -22,8.
NIVEAUX = {
    "LB_Caisse_Secousse": dict(cible=-14.0, piece=PIECE_SALLE, queue=0.10, satur=1.2, drive_max=3.0, hp=100.0),
    "LB_Caisse_Ouverture": dict(cible=-10.5, piece=PIECE_SALLE, queue=0.15, satur=1.2),
    "LB_Revele_Standard": dict(cible=-15.0, piece=PIECE_SALLE, queue=0.20),
    "LB_Revele_Uncommon": dict(cible=-13.5, piece=PIECE_SALLE, queue=0.25),
    "LB_Revele_Rare": dict(cible=-12.0, piece=PIECE_SALLE, queue=0.30),
    "LB_Revele_Epic": dict(cible=-10.5, piece=PIECE_GRANDE, queue=0.35),
    "LB_Revele_Legendary": dict(cible=-9.0, piece=PIECE_GRANDE, queue=0.40, satur=1.2),
    "LB_Revele_Mythic": dict(cible=-8.2, piece=PIECE_GRANDE, queue=0.45, satur=1.3, hp=90.0),
    "LB_Revele_Limited": dict(cible=-7.4, piece=PIECE_GRANDE, queue=0.50, satur=1.3, hp=90.0),
    "LB_Doublon": dict(cible=-13.0, piece=PIECE_SALLE, queue=0.12),
    "LB_Achat": dict(cible=-12.0, piece=PIECE_SALLE, queue=0.15, satur=1.2),
    "LB_Refus": dict(cible=-17.0, piece=PIECE_UI, queue=0.08),
    "LB_Reclamer": dict(cible=-13.0, piece=PIECE_SALLE, queue=0.15),
    "LB_Palier": dict(cible=-11.0, piece=PIECE_GRANDE, queue=0.25, satur=1.2),
    "LB_Jour": dict(cible=-13.0, piece=PIECE_SALLE, queue=0.25),
    "LB_Jour10": dict(cible=-10.0, piece=PIECE_GRANDE, queue=0.40, satur=1.2),
    "LB_Classe_Trouve": dict(cible=-9.0, piece=PIECE_SALLE, queue=0.20, satur=1.3),
    "LB_Classe_Monte": dict(cible=-9.5, piece=PIECE_GRANDE, queue=0.35, satur=1.2),
    "LB_Classe_Descend": dict(cible=-14.0, piece=PIECE_SALLE, queue=0.30),
    "LB_Classe_Victoire": dict(cible=-8.5, piece=PIECE_GRANDE, queue=0.35, satur=1.3),
    "LB_Classe_Defaite": dict(cible=-14.0, piece=PIECE_SALLE, queue=0.30),
    "LB_Manche": dict(cible=-13.0, piece=PIECE_SALLE, queue=0.12, drive_max=2.0),
    "LB_Portail": dict(cible=-13.0, piece=PIECE_SALLE, queue=0.15),
    "LB_Ouvrir": dict(cible=-24.0, piece=PIECE_UI, queue=0.04),
    "LB_Fermer": dict(cible=-25.0, piece=PIECE_UI, queue=0.04),
    "LB_Roulette_Tic": dict(cible=-27.0, piece=None, queue=0.01, drive_max=2.0),
}


def kpond(x):
    """Pondération K simplifiée (comme hq.sonie) : coupe le très grave, +4 dB au-dessus de ~1,5 kHz."""
    Nf = 1 << int(np.ceil(np.log2(len(x) + 16)))
    X = np.fft.rfft(x, Nf)
    f = np.maximum(np.fft.rfftfreq(Nf, 1 / SR), 1.0)
    w = 1 / np.sqrt(1 + (38.0 / f) ** 4) * (1 + (10 ** (4 / 20) - 1) / (1 + (1500 / f) ** 2))
    return np.fft.irfft(X * w, Nf)[:len(x)]


def m400(x, courbe=False):
    """Sonie momentanée maximale : moyenne pondérée K sur 400 ms glissantes (le fichier est prolongé de silence :
    un son de 60 ms compte pour 60 ms dans sa fenêtre, comme pour l'oreille). courbe=True : toute la courbe."""
    L = N(0.4)
    y = kpond(np.concatenate([x, np.zeros(L)]))
    c = np.concatenate([[0.0], np.cumsum(y ** 2)])
    ms = -0.691 + 10 * np.log10((c[L:] - c[:-L]) / L + 1e-12)
    return ms if courbe else float(ms.max())


DRIVE = {}


def finaliser(x, nom, cible, piece=PIECE_SALLE, queue=0.1, satur=1.0, drive_max=6.0, hp=70.0):
    """Pièce (réverbération courte de ws), grave coupé sous hp Hz, aigus > 9 kHz retirés, puis : si le son est trop
    faible pour sa cible, limiteur à anticipation (bs.limiteur) avec un gain d'entrée cherché pour l'atteindre
    (au plus drive_max dB) ; s'il est trop fort, on le baisse simplement (la crête descend sous -1 dBFS).
    Mastering de bs (saturation douce, crête -1 dBFS, 0,2 ms de montée, fondu de fin)."""
    graine(9000 + sum(map(ord, nom)))
    if piece:
        x = ws.reverb(x, *piece)
    x = bande(x - np.mean(x), hp, SR / 2, 0.25)
    x = norm(bs.adoucir(x))

    def essai(gdb):
        return bs.master(bs.limiteur(x * 10 ** (gdb / 20)) if gdb > 0 else x, -1.0, satur, queue)
    y, gdb = essai(0.0), 0.0
    if m400(y) < cible:
        lo, hi = 0.0, drive_max
        if m400(essai(hi)) < cible:
            lo = hi
        else:
            for _ in range(10):
                mi = 0.5 * (lo + hi)
                if m400(essai(mi)) < cible:
                    lo = mi
                else:
                    hi = mi
        gdb = hi
        y = essai(gdb)
    else:
        y = y * 10 ** ((cible - m400(y)) / 20)
    DRIVE[nom] = gdb
    return y


SONS = {
    "LB_Caisse_Secousse": caisse_secousse,
    "LB_Caisse_Ouverture": caisse_ouverture,
    "LB_Revele_Standard": revele_standard,
    "LB_Revele_Uncommon": revele_uncommon,
    "LB_Revele_Rare": revele_rare,
    "LB_Revele_Epic": revele_epic,
    "LB_Revele_Legendary": revele_legendary,
    "LB_Revele_Mythic": revele_mythic,
    "LB_Revele_Limited": revele_limited,
    "LB_Doublon": doublon,
    "LB_Achat": achat,
    "LB_Refus": refus,
    "LB_Reclamer": reclamer,
    "LB_Palier": palier,
    "LB_Jour": jour,
    "LB_Jour10": jour10,
    "LB_Classe_Trouve": classe_trouve,
    "LB_Classe_Monte": classe_monte,
    "LB_Classe_Descend": classe_descend,
    "LB_Classe_Victoire": classe_victoire,
    "LB_Classe_Defaite": classe_defaite,
    "LB_Manche": manche,
    "LB_Portail": portail,
    "LB_Ouvrir": ouvrir,
    "LB_Fermer": fermer,
    "LB_Roulette_Tic": roulette_tic,
}
MIXES = {}


def fabriquer(nom):
    m = SONS[nom]()
    MIXES[nom] = m
    return finaliser(m.x if isinstance(m, Mix) else m, nom, **NIVEAUX[nom])


# ============================================================ MESURES (pour SONS.md)
# ("A", libellé, instant prévu, bande (lo, hi) ou None, avant, après, première) : attaque (bs.attaque)
# ("M", libellé, instant prévu, bande, demi-fenêtre)                          : sommet d'un souffle
# ("Z", libellé, début, fin, bande)                                           : zone (début / max / fin mesurés)
def A(lib, t, b=None, avant=0.012, apres=0.020, premiere=True):
    return ("A", lib, t, b, avant, apres, premiere)


def evenements():
    E = {}
    S = SECOUSSE
    E["LB_Caisse_Secousse"] = [A("secousse %d" % (i + 1), t, (80, 2500), 0.012, 0.012) for i, t in enumerate(S["coups"])] \
        + [("Z", "tension (souffle + roulement de cloches qui serre)", 0.0, 1.2, (2500, None))]
    O = OUVERTURE
    E["LB_Caisse_Ouverture"] = [A("CLAC du loquet (le couvercle saute)", O["clac"], (1500, None)),
                                ("M", "sommet du whoosh lumineux (la lumière à son maximum)",
                                 O["whoosh"][0] + O["whoosh"][1] * O["whoosh"][2], (1500, 8000), 0.08),
                                A("le couvercle retombe ouvert", O["retombe"], (80, 1000), 0.012, 0.015, False),
                                ("Z", "souffle", 0.0, 1.0, (250, 2500))]
    for niv in ("Standard", "Uncommon", "Rare", "Epic"):
        R_ = REV[niv]
        ev = [A("note %d (%s)" % (i + 1, nm), t, (1000, None), 0.010, 0.012, i == 0)
              for i, (nm, t) in enumerate(R_["notes"])]
        if R_["accord"] > R_["notes"][-1][1]:
            ev.append(A("ACCORD", R_["accord"], (1000, None), 0.008, 0.012, False))
        E["LB_Revele_" + niv] = ev
    R_ = REV["Legendary"]
    E["LB_Revele_Legendary"] = [A("fanfare « ta »", R_["fanfare"][0], (1500, None)),
                                A("fanfare « ta »", R_["fanfare"][1], (1500, None), 0.01, 0.012, False),
                                A("ACCORD « TAAA » + cloches", R_["accord"], None, 0.01, 0.012, False)] \
        + [A("cloche %d" % (i + 1), R_["carillon"][0] + i * R_["carillon"][1], (3000, None), 0.008, 0.012, False)
           for i in range(6)]
    R_ = REV["Mythic"]
    E["LB_Revele_Mythic"] = [("Z", "grande montée", 0.0, R_["accord"], (2000, None)),
                             A("EXPLOSION DE CLOCHES + basse", R_["accord"], (1000, None), 0.012, 0.012, False)]
    R_ = REV["Limited"]
    E["LB_Revele_Limited"] = [("Z", "grelots + carillon qui monte + chœur qui s'éveille", 0.0, R_["accord"], (2000, None)),
                              A("ACCORD (cloches, chœur, basse)", R_["accord"], None, 0.012, 0.012, False)] \
        + [A("carillon %d (%s)" % (i + 1, nm), t, (2500, None), 0.008, 0.012, False)
           for i, (nm, t) in enumerate(R_["melodie"])] \
        + [A("GROSSE CLOCHE finale", R_["cloche"], (200, 1500), 0.012, 0.012, False)]
    D = DOUBLON
    E["LB_Doublon"] = [A("« pouf » + bling", D["pouf"], (1000, None)),
                       ("Z", "cascade de pièces (%d)" % D["n"], D["pieces"][0], D["pieces"][1], (1500, None))]
    E["LB_Achat"] = [A("« ka » (tiroir)", ACHAT["ka"], None), A("« tching » (clochette)", ACHAT["tching"], (1500, None),
                                                                0.01, 0.012, False)]
    E["LB_Refus"] = [A("bonk", REFUS["bonk"], None), A("petit rebond", REFUS["rebond"], None, 0.01, 0.012, False)]
    C = RECLAMER
    E["LB_Reclamer"] = [A("pop", C["pop"], None), ("Z", "paillettes qui montent", C["paillettes"][0],
                                                   C["paillettes"][1], (2000, None)),
                        A("« ting » final", C["ting"], (2000, None), 0.01, 0.012, False)]
    P = PALIER
    E["LB_Palier"] = [("Z", "montée rapide", P["montee"][0], P["montee"][1], (1000, None)),
                      A("ACCORD MAJEUR", P["accord"], None, 0.012, 0.012, False)]
    E["LB_Jour"] = [A("carillon %d (%s)" % (i + 1, nm), t, (400, None), 0.01, 0.012, i == 0)
                    for i, (nm, t) in enumerate(JOUR["motif"])]
    J = JOUR10
    E["LB_Jour10"] = [A("carillon %d (%s)" % (i + 1, nm), t, (400, None), 0.01, 0.012, i == 0)
                      for i, (nm, t) in enumerate(JOUR["motif"])] \
        + [A("ACCORD plein", J["accord"], None, 0.012, 0.012, False)] \
        + [A("écho %d (%s)" % (i + 1, nm), t, (1500, None), 0.008, 0.012, False) for i, (nm, t) in enumerate(J["echo"])]
    C = TROUVE
    E["LB_Classe_Trouve"] = [A("note d'alerte 1 (%s)" % C["notes"][0][0], C["notes"][0][1], None),
                             A("note d'alerte 2 (%s)" % C["notes"][1][0], C["notes"][1][1], None, 0.01, 0.012, False),
                             A("IMPACT", C["impact"], (1500, None), 0.012, 0.012, False)]
    M = MONTE
    E["LB_Classe_Monte"] = [A("fanfare « ta » (%s)" % nm, t, None, 0.01, 0.012, i == 0)
                            for i, (nm, t) in enumerate(M["notes"])] \
        + [("Z", "envol (glissando de cloches)", M["envol"][0], M["envol"][1], (3000, None))]
    C = DESCEND
    E["LB_Classe_Descend"] = [A("note %d (%s)" % (i + 1, nm), t, (300, None), 0.01, 0.012, i == 0)
                              for i, (nm, t) in enumerate(C["notes"])]
    V = VICTOIRE
    E["LB_Classe_Victoire"] = [A(lib, t, None, 0.01, 0.012, i == 0)
                               for i, (lib, t) in enumerate(zip(("« TA »", "« ta »", "« TAAA » + cloches"), V["coups"]))]
    C = DEFAITE
    E["LB_Classe_Defaite"] = [A("note %d (%s)" % (i + 1, nm), t, (300, None), 0.01, 0.012, i == 0)
                              for i, (nm, t) in enumerate(C["notes"])]
    E["LB_Manche"] = [A("gong", MANCHE["gong"], None)]
    P = PORTAIL
    E["LB_Portail"] = [("Z", "aspiration", P["aspiration"][0], P["aspiration"][1], (300, 6000)),
                       A("entrée (« fwoump »)", P["entree"], (80, 1200), 0.02, 0.012, False)] \
        + [A("scintillement %d (%s)" % (i + 1, nm), t, (2500, None), 0.008, 0.012, False)
           for i, (nm, t) in enumerate(P["scintille"])]
    E["LB_Ouvrir"] = [("M", "sommet du souffle", 0.72 * 0.22, (300, 6000), 0.08)]
    E["LB_Fermer"] = [("M", "sommet du souffle", 0.30 * 0.22, (300, 6000), 0.08)]
    E["LB_Roulette_Tic"] = [A("tic", 0.000, None)]
    return E


DESCRIPTIONS = {
    "LB_Caisse_Secousse": "La caisse tremble 3 fois (bois + ferrures + loquet qui cliquette + l'objet qui cogne "
                          "dedans), de plus en plus fort ; dessous, la tension monte : souffle qui monte et roulement "
                          "de cloches (la ré) qui se resserre ; un peu de lumière s'échappe à chaque secousse.",
    "LB_Caisse_Ouverture": "Le loquet saute (CLAC), le couvercle part et retombe ouvert ; whoosh lumineux qui monte "
                           "(+ glissando ré fa# la ré fa# la), lumière qui jaillit, souffle, paillettes.",
    "LB_Revele_Standard": "1 note : « ding » sobre (ré), petit éclat de lumière.",
    "LB_Revele_Uncommon": "2 notes : « ti-ding » (la -> ré), quelques paillettes.",
    "LB_Revele_Rare": "Arpège ré fa# la puis ACCORD brillant (ré fa# la ré) + grave chaud.",
    "LB_Revele_Epic": "Arpège la ré fa# la, ACCORD plus large (jusqu'au fa# aigu) + graves chauds + petit poids, "
                      "puis scintillement (trémolo de cloches aiguës) et paillettes.",
    "LB_Revele_Legendary": "Fanfare « ta-ta-TAAA » (cuivres) avec l'accord de cloches sur le TAAA, timbale douce, "
                           "puis les cloches sonnent (ré la fa# ré la ré), étincelles.",
    "LB_Revele_Mythic": "Grande montée (souffle + roulement de cloches qui grimpe + grondement) puis EXPLOSION DE "
                        "CLOCHES sur 3 octaves + cuivres graves + basse chaude + timbale, trémolo aigu et pluie "
                        "d'étincelles.",
    "LB_Revele_Limited": "HOLLYQUILL : grelots en crescendo + carillon qui monte + chœur qui s'éveille, ACCORD "
                         "(cloches, chœur « a », basse, grelots secoués), carillon de Noël (motif maison en ré), "
                         "GROSSE CLOCHE finale (tierce majeure) + chœur qui s'ouvre + pluie d'étincelles.",
    "LB_Doublon": "Petit « pouf » doré + « bling » (la -> ré), puis cascade de 14 pièces (« tchink », chacune "
                  "frappe le tas et rebondit).",
    "LB_Achat": "« Ka » (levier + tiroir) puis « tching » (clochette la + ré + fa#), 4 pièces, paillettes.",
    "LB_Refus": "Petit « bonk » doux (tambour de bois creux, maillet feutré) + petit rebond plus grave.",
    "LB_Reclamer": "« Pop » de bouchon puis paillettes qui montent (ré -> si aigu) et petit « ting » (ré + la).",
    "LB_Palier": "Montée rapide (souffle + 7 notes ré -> ré, 2 octaves) puis ACCORD MAJEUR (cloches + cuivres + "
                 "grave chaud), lumière, paillettes.",
    "LB_Jour": "Carillon d'accueil : la ré fa# la (boîte à musique + cloches chaudes), nappe chaude dessous.",
    "LB_Jour10": "Le même carillon (doublé à l'octave), ACCORD plein (cloches, cuivres doux, nappe, timbale "
                 "douce), écho du motif une octave plus haut, petit accord final, étincelles.",
    "LB_Classe_Trouve": "2 notes d'alerte nettes et rondes (la -> mi : quinte), aspiration, IMPACT (timbale, "
                        "cuivres en quinte la-mi, cloches, « shing » doux).",
    "LB_Classe_Monte": "Fanfare héroïque ré - la - RÉ (cuivres, timbale, cloches), envol final (glissando de "
                       "cloches), étincelles.",
    "LB_Classe_Descend": "Marimba doux qui descend la - fa# - ré - si, nappe feutrée de si mineur : un peu triste, "
                         "pas moqueur.",
    "LB_Classe_Victoire": "Fanfare I-IV-I « TA - ta - TAAA » (cuivres), accord de cloches, timbale, éclat de "
                          "lumière, étincelles qui retombent.",
    "LB_Classe_Defaite": "Deux notes de marimba (ré -> la grave), nappe feutrée de ré mineur : sobre.",
    "LB_Manche": "Petit gong frappé au maillet feutré, court et sec, neutre.",
    "LB_Portail": "Aspiration (souffle présent dès 0,000 qui grossit et monte en tourbillonnant + « vwoum » "
                  "grave), « fwoump » d'entrée à 0,45, 3 notes qui scintillent (ré la ré).",
    "LB_Ouvrir": "Souffle très court qui monte + petite bulle qui monte : très discret.",
    "LB_Fermer": "Souffle très court qui descend + petite bulle qui descend : très discret.",
    "LB_Roulette_Tic": "Un tic de languette de roue (« tk » net, 1-5 kHz, éteint en ~20 ms) : utilisable 20 fois/s.",
}


def diag(x):
    """Part d'énergie > 8 kHz, > 10 kHz, < 150 Hz (%), centre de gravité du spectre (Hz)."""
    X = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    s = X.sum() + 1e-12
    return 100 * X[f > 8000].sum() / s, 100 * X[f > 10000].sum() / s, 100 * X[f < 150].sum() / s, (f * X).sum() / s


def mesurer(nom, x):
    P = N(0.010)
    xp = np.concatenate([np.zeros(P), x])
    cache = {}
    lignes, ecarts = [], []
    for ev in evenements().get(nom, []):
        if ev[0] == "A":
            _, lib, t, b, avant, apres, premiere = ev
            if b not in cache:
                cache[b] = hq.env_bande(xp, b)
            tm, cr = bs.attaque(xp, cache[b], t + P / SR, avant, apres, premiere)
            tm = max(tm - P / SR, 0.0)
            ecarts.append((nom, lib, t, tm))
            lignes.append("  - %s : **%.3f** (prévu %.3f, écart %+.0f ms) — crête locale %.1f dBFS"
                          % (lib, tm, t, (tm - t) * 1000, cr))
        elif ev[0] == "M":
            _, lib, t, b, demi = ev
            e = hq.lisse(hq.env_bande(x, b), 0.020)
            i0, i1 = max(N(t - demi), 0), min(N(t + demi), len(e) - 1)
            tm = (i0 + int(np.argmax(e[i0:i1]))) / SR
            lignes.append("  - %s : **%.3f** (prévu %.3f)" % (lib, tm, t))
        else:
            _, lib, t0, t1, b = ev
            e = hq.lisse(hq.env_bande(x, b), 0.02)
            i0, i1 = max(N(t0 - 0.05), 0), min(N(t1 + 0.05), len(e) - 1)
            seg = e[i0:i1]
            k = np.nonzero(seg > 0.25 * seg.max())[0]
            lignes.append("  - %s : prévu %.2f -> %.2f s ; mesuré (bande %s) : début %.2f, max %.2f, fin %.2f s"
                          % (lib, t0, t1, "%s-%s Hz" % (b[0] or 0, b[1] or "") if b else "pleine",
                             (i0 + k[0]) / SR, (i0 + int(np.argmax(seg))) / SR, (i0 + k[-1]) / SR))
    return lignes, ecarts


def ligne_mesures(x):
    c, r, r150 = ws.stats(x)
    hf8, hf10, bas, centre = diag(x)
    return c, r, r150, m400(x), hq.sonie(x), hq.richesse(x), centre, hf8, hf10, bas


def ecrire_sons_md():
    revs = [n for n in SONS if n.startswith("LB_Revele_")]
    m_revs = []
    for n in revs:
        p = os.path.join(SORTIE, n + ".wav")
        if os.path.exists(p):
            xx = bs.lire_wav(p)
            m_revs.append("%s %.1f / %.1f" % (n[10:], m400(xx), hq.sonie(xx)))
    L = ["# Sons du LOBBY — synthèse : audio/lobby_sons.py", "",
         "Mono 44,1 kHz 16 bits, faits maison (numpy), aucun enregistrement. Instants en secondes depuis le début du",
         "fichier, MESURÉS dans le .wav : attaque = passage à 30 % de la montée de l'enveloppe dans la bande indiquée",
         "(bs.attaque) ; souffles = maximum de l'enveloppe lissée (20 ms) ; zones = début / maximum / fin de l'énergie",
         "(seuil 25 %). M400 = sonie momentanée maximale (pondération K, 400 ms glissantes, sans porte) : c'est la",
         "cible de niveau de chaque son ; sonie = même pondération sur tout le fichier ; richesse = nombre de tiers",
         "d'octave 200 Hz-9 kHz à moins de 24 dB du plus fort ; < 150 Hz = part d'énergie que les petits haut-parleurs",
         "ne rendent pas.", "",
         "## Pour caler et équilibrer",
         "- **Tous les LB_ se jouent au MÊME Volume** (point de départ 0,6) : la hiérarchie est dans les fichiers",
         "  (M400 de %.0f pour le tic seul à %.1f pour Limited). Repères du jeu en M400 : Basique_Kill_1 -10,7 ;"
         % (min(NIVEAUX[n]["cible"] for n in NIVEAUX), max(NIVEAUX[n]["cible"] for n in NIVEAUX)),
         "  HQ_Kill_1..5 -11,5 -> -6,3 ; finishers -9,8 à -11,9 ; WG_Tir -13,4 ; Basique_Sortie -18,2.",
         "- **Révélations** (M400 / sonie du fichier) : " + " ; ".join(m_revs) + ".",
         "  Standard à Epic : la 1re note tombe à 0,000 = l'instant où l'objet apparaît. Legendary : l'objet peut",
         "  apparaître à 0,000 (1er « ta ») ou sur le « TAAA » (0,22). Mythic et Limited ont une montée AVANT l'accord :",
         "  lancer le son 0,60 s (Mythic) / 0,80 s (Limited) AVANT l'apparition, ou faire briller la caisse pendant la",
         "  montée et faire jaillir l'objet sur l'accord.",
         "- **Caisse** : Secousse calée sur les tremblements à 0,00 / 0,45 / 0,85 (la tension monte jusqu'à 1,20) ;",
         "  enchaîner Ouverture à la fin (CLAC à 0,000 = le couvercle saute) ; la révélation peut partir vers 0,15-0,30",
         "  dans l'Ouverture (quand la lumière jaillit), par-dessus sa queue.",
         "- **Roulette_Tic** : 0,06 s, attaque à 0,000 ; -32 dB à 20 ms, -46 dB à 30 ms : à 20 tics/s (un toutes les",
         "  50 ms) ils ne se chevauchent pas. Rafale mesurée : M400 -21 à 10/s, -19 à 15/s, -18 à 20/s (le niveau de",
         "  Basique_Sortie : un fond de suspense, pas une mitraillette). PlaybackSpeed au hasard 0,96-1,04 par tic (ou",
         "  qui baisse doucement quand la roue ralentit) évite l'effet « copier-coller ».",
         "- **Ouvrir / Fermer** : M400 -24 / -25, crête vers -10 dBFS ; ils ne couvrent jamais un autre son du lobby.",
         "- **Classe_Trouve** est le plus « perçant » de l'interface (notes nettes à 0,000 et 0,150, médium fort) :",
         "  fait pour s'entendre par-dessus un match ; IMPACT à 0,330.", ""]
    ecarts = []
    for nom in SONS:
        chemin = os.path.join(SORTIE, nom + ".wav")
        if not os.path.exists(chemin):
            continue
        x = bs.lire_wav(chemin)
        c, r, r150, mm, so, ri, centre, hf8, hf10, bas = ligne_mesures(x)
        L.append("## %s.wav" % nom)
        L.append("- durée %.2f s ; crête %.1f dBFS ; RMS %.1f dBFS (150 premières ms %.1f) ; **M400 %.1f** (cible %.1f) ; "
                 "sonie %.1f ; richesse %d ; centre %d Hz ; > 8 kHz %.2f %% ; > 10 kHz %.3f %% ; < 150 Hz %.1f %%"
                 % (len(x) / SR, c, r, r150, mm, NIVEAUX[nom]["cible"], so, ri, centre, hf8, hf10, bas))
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
        c, r, r150, mm, so, ri, centre, hf8, hf10, bas = ligne_mesures(x)
        print("%-20s %.2f s crête %5.1f RMS %5.1f R150 %5.1f M400 %5.1f (cible %5.1f) sonie %5.1f rich %2d centre %4d "
              ">8k %.2f%% >10k %.3f%% <150 %.1f%% bords %.4f/%.4f limiteur %.1f dB"
              % (nom, len(x) / SR, c, r, r150, mm, NIVEAUX[nom]["cible"], so, ri, centre, hf8, hf10, bas, abs(x[0]),
                 abs(x[-1]), DRIVE.get(nom, 0.0)))
        if "--couches" in sys.argv and isinstance(MIXES.get(nom), Mix):
            print(MIXES[nom].rapport())
    for nom, lib, t, tm in ecrire_sons_md():
        if abs(tm - t) > 0.010:
            print("  /!\\ %s : %s mesuré à %.3f s (prévu %.3f s)" % (nom, lib, tm, t))
    print("SONS.md écrit.")
