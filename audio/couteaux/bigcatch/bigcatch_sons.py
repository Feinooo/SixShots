# -*- coding: utf-8 -*-
"""
SIX SHOTS : tous les sons du BIG CATCH, le karambit EPIC (un leurre de pêche verni, un anneau, une griffe d'acier).
100 % synthèse numpy, faits maison. Aucun enregistrement, aucun son repris d'un clip, d'un film, d'un jeu ou d'un artiste.

  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I audio/couteaux/bigcatch/bigcatch_sons.py [noms...] [--couches]

Écrit ici : <nom>.wav (mono, 44,1 kHz, 16 bits), <nom>.png (enveloppe + spectrogramme), et SONS.md (toutes les mesures).
Outils : ../monarch/outils_sons.py. Commande : docs/couteaux/DIRECTION_ARTISTIQUE.md §2.4 à §2.6. Le son de kill est le commun, sans rien de plus.

LE MOULINET SUIT L'ANGLE, PAS LE TEMPS. ANGLES contient les clés de l'articulation « Tour » (T) telles qu'elles sont dans le geste :
(seconde, degrés [, courbe "lin" | "vif" | "lent" | "doux"]). Un clic part chaque fois que l'angle passe une dent (15 dents par tour).
Si blender/couteaux/bigcatch/gestes/contacts.json donne ses propres clés T pour un son, ce sont ELLES qui comptent :
  {"BC_Sortie": {"T": [[0, 450, "lin"], [0.04, 430, "lin"], [0.40, 0]], "contacts": [[0.40, "arret"], [0.49, "choc mat"]]}, ...}
Sinon : changer ANGLES ci-dessous. Pour déplacer un choc : INSTANTS. Puis relancer. Rien d'autre.
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("outils_sons", os.path.join(os.path.dirname(ICI), "monarch", "outils_sons.py"))
o = importlib.util.module_from_spec(_s)
_s.loader.exec_module(o)
CONTACTS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(ICI))), "blender", "couteaux", "bigcatch", "gestes", "contacts.json")

# ============================================================ LES INSTANTS (secondes depuis le début du fichier)
INSTANTS = {
    "BC_Sortie": dict(ARRET=0.40, choc=0.49, goutte=0.64),
    "BC_Sortie_b": dict(ARRET=0.40, choc=0.49),
    "BC_Swish_1": dict(sommet=0.04),
    "BC_Swish_2": dict(sommet=0.04),
    "BC_Inspect": dict(ARRET1=0.80, ARRET2=1.60, choc=1.72),
    "BC_AttenteA": dict(),
    "BC_AttenteB": dict(ARRET=1.18),
    # la lame passe devant la victime à 0,50 ; le moulinet de la montée se tait un instant avant le ploc : c'est ce trou qui le rend drôle
    "BC_Finisher": dict(souffle_fil=0.40, TWANG=0.50, PLOC=1.00, gouttes=(1.17, 1.29, 1.44)),
}
DUREES = {"BC_Sortie": 0.75, "BC_Sortie_b": 0.75, "BC_Swish_1": 0.35, "BC_Swish_2": 0.35, "BC_Inspect": 1.80,
          "BC_AttenteA": 1.10, "BC_AttenteB": 1.30, "BC_Finisher": 1.60}
PAS = 24.0                                                     # degrés par dent
ANGLES = {
    "BC_Sortie": [(0, 450, "lin"), (0.04, 430, "lin"), (0.40, 0, "vif"), (0.44, -7), (0.52, 0)],
    "BC_Inspect": [(0, 0, "lin"), (0.10, 0, "lent"), (0.24, 60, "lin"), (0.80, 720, "vif"), (0.84, 728), (0.90, 720, "lin"),
                   (1.00, 720, "lent"), (1.14, 660, "lin"), (1.60, 0, "vif"), (1.64, -7), (1.72, 0)],
    "BC_AttenteA": [(0, 0, "lin"), (0.14, 0), (0.36, 34), (0.58, -10), (0.80, 20), (1.02, 0)],
    "BC_AttenteB": [(0, 0, "lin"), (0.16, 0), (1.18, 360)],
    # le moulinet du finisher n'est pas le couteau : c'est la ligne qui remonte. Il s'emballe de 36 à 96 clics par seconde.
    "BC_Finisher": [(0.62, 0, "lin"), (0.70, 70, "lin"), (0.78, 170, "lin"), (0.86, 300, "lin"), (0.92, 420, "lin"), (0.965, 523)],
}
ANGLES["BC_Sortie_b"] = ANGLES["BC_Sortie"]
_K, _A = o.lire_contacts(CONTACTS)
SOURCE_T = {n: "contacts.json" if n in _A else "direction artistique" for n in ANGLES}
ANGLES.update({n: c for n, c in _A.items() if n in ANGLES})
CLICS = {n: o.crans(c, PAS) for n, c in ANGLES.items()}
AIGU = {"BC_Inspect": {1: 1.0, -1: 1.13}}                      # au retour le cliquet prend l'autre flanc des dents : un peu plus aigu

# ============================================================ LES MATIÈRES : (fréquence Hz, constante de temps s, poids)
CLIQUET = [(1160, .0030, .35), (1840, .0026, .60), (2720, .0024, .85), (3350, .0018, .45), (4600, .0012, .18)] + o.nuee_modes(91, 6, 1300, 5200, .0014, .22)
BOISERIE = [(700, .0050, 1.0), (1120, .0032, .45), (1540, .0022, .20)]
# un corps de bois plein sous dix couches de vernis, et l'anneau d'acier qui bute sur le doigt : ça fait « tok », pas « clac »
CORPS = [(365, .013, .55), (590, .012, .85), (905, .0105, 1.00), (1330, .0075, .60), (1960, .0060, .45), (2840, .0040, .28), (3900, .0022, .10)] \
    + o.nuee_modes(92, 9, 480, 3400, .0045, .22)
ANNEAU = [(2230, .017, .8), (3610, .012, .5), (5240, .008, .3)]
G_CORPS, G_ANNEAU = 12, 7                                      # une graine par pièce : le même objet dans tous les fichiers


def dent(k, sens, h=1.0, vite=1.0):
    """Le clic d'une dent. Chaque dent (15 par tour) a sa voix : un moulinet n'est pas un métronome, il se répète à chaque tour.
    8 ms de bruit vers 3 kHz, l'acier du cliquet, et le petit bois à 700 Hz. Plus ça tourne vite, plus c'est clair."""
    r = o.alea(9100 + int(k) % 15 + (20 if sens < 0 else 0))
    v = r.uniform(-1, 1, 2)
    p = o.Piste(0.034)
    hh = h * (1 + 0.025 * v[0])
    p.poser(o.frappe(CLIQUET, 0.030, r, .00016 + .00016 * (1 - vite), 0.4, hauteur=hh), 0, 0.62, "cliquet")
    p.poser(o.tic_bruit(r, 1700, 4300, .0015, 0.010), 0, 0.42, "bruit 3 kHz")
    p.poser(o.frappe(BOISERIE, 0.032, r, .00035, 0.15, hauteur=hh ** 0.5), 0, 0.40, "bois")
    return o.tasser(o.causal(p.x, 420), 3) * o.lin(1.3 * v[1])                 # (rien sous 400 Hz : le poids est gardé pour l'arrêt)


def moulinet(p, nom, gain, clics=None, h0=1.0, montee=0.0, vref=1300.0):
    """Tous les clics d'un geste. La vitesse de l'angle règle la force ; montee : la hauteur grimpe avec la vitesse (en octaves)."""
    clics = CLICS[nom] if clics is None else clics
    for t, k, s, v in clics:
        u = min(v / vref, 1.5)
        h = h0 * AIGU.get(nom, {}).get(s, 1.0) * 2 ** (montee * (u - 1))
        p.poser(dent(k, s, h, min(u, 1)), t, gain * (0.50 + 0.50 * min(u, 1.2)), "moulinet")


def arret(g, h=1.0, anneau=1.0):
    """L'arrêt sec : l'anneau se bloque sur le doigt, tout le poisson verni s'arrête derrière lui. Court, plein, sans traîne."""
    r, v = o.alea(G_CORPS), o.alea(g)
    M = o.varier(CORPS, v)
    p = o.Piste(0.15)
    p.poser(o.frappe(M, 0.14, r, .00024, 0.35, hauteur=h), 0, 1.0, "bois verni")
    p.poser(o.tic_bruit(r, 900, 4200, .0006), 0, 0.36, "pointe")
    p.poser(o.masse(236 * h, 158 * h, .0125), 0, 0.30, "masse")
    p.poser(o.frappe(ANNEAU, 0.10, o.alea(G_ANNEAU), .00012, 0.3, hauteur=h), 0.0004, 0.15 * anneau, "anneau d'acier")
    p.poser(o.frappe(M, 0.08, r, .0004, 0.2, hauteur=h * 1.05, duree=0.6), 0.0135 + v.uniform(-.001, .001), 0.12, "rebond")
    return o.tasser(p.x, 6)


def choc_mat(g):
    """Le manche verni rentre dans la paume : chair, un peu de bois."""
    r = o.alea(g)
    p = o.Piste(0.12)
    p.poser(o.paume(r, 0.10, .011, 130, 900), 0, 1.0, "chair")
    p.poser(o.masse(182, 122, .013), 0, 0.46, "masse")
    p.poser(o.frappe(CORPS[:4], 0.08, r, .0007, 0.15, duree=0.6), 0.0005, 0.26, "bois")
    return o.norm(p.x)


def goutte(g, f0, f1, tau, choc=0.12, d=None, glisse=0.55):
    """Une goutte dans l'eau. Ce qu'on entend n'est pas le choc mais la bulle qu'il enferme : une note pure, brève, qui MONTE
    pendant que la bulle remonte et se referme. f0 -> f1 en Hz, tau : extinction."""
    r = o.alea(g)
    d = d or tau * 7
    t = o.T(d)
    f = f0 + (f1 - f0) * (1 - np.exp(-t / (tau * glisse * 2)))
    ph = 2 * np.pi * np.cumsum(f) / o.SR
    y = (np.sin(ph) + 0.10 * np.sin(2 * ph + 0.7)) * (1 - np.exp(-t / .0009)) * np.exp(-t / tau)
    y = o.norm(y)
    y[:o.N(0.012)] += choc * o.tic_bruit(r, 900, 4200, .0012)[:len(y)]
    return o.norm(y)


def souffle(g, d, pic, f0, f1, f2, chute=None, largeur=0.9):
    """L'air du geste : la bande monte jusqu'au sommet, puis redescend."""
    r = o.alea(g)
    n = o.N(d)

    def c(t):
        u, k = min(max(t / d, 0), 1), pic / d
        return f0 * (f1 / f0) ** (u / k) if u < k else f1 * (f2 / f1) ** ((u - k) / (1 - k))
    y = o.regler_forme(o.bruit_mobile(r, d, c, largeur), o.cloche(n, pic, pic, chute or (d - pic) * 0.3))
    return y * np.clip((n - np.arange(n)) / o.N(min(0.03, d * 0.2)), 0, 1)


# ---- niveaux entre les événements d'un même fichier (1 = l'arrêt sec)
G_CLIC, G_PAUME, G_GOUTTE, G_AIR = 0.26, 0.32, 0.20, 0.050


def sortie(nom):
    I = INSTANTS[nom]
    p = o.Piste(DUREES[nom])
    p.poser(souffle(101, I["ARRET"], I["ARRET"] * 0.72, 380, 900, 700, 0.05), 0, G_AIR, "la griffe tourne")
    moulinet(p, nom, G_CLIC)
    p.poser(arret(103), I["ARRET"], 1.0, "ARRÊT")
    p.poser(choc_mat(105), I["choc"], G_PAUME, "paume")
    if "goutte" in I:
        p.poser(goutte(107, 640, 1180, .017), I["goutte"], G_GOUTTE, "goutte")
    return p


def inspect():
    nom = "BC_Inspect"
    I = INSTANTS[nom]
    p = o.Piste(DUREES[nom])
    p.poser(souffle(201, I["ARRET1"] - 0.12, 0.50, 340, 900, 700, 0.06), 0.12, G_AIR * 1.1, "deux tours")
    p.poser(souffle(203, I["ARRET2"] - 1.02, 0.30, 380, 980, 640, 0.10), 1.02, G_AIR * 1.1, "deux tours, retour")
    moulinet(p, nom, G_CLIC)
    p.poser(arret(205), I["ARRET1"], 0.92, "ARRÊT")
    p.poser(arret(207, 1.05), I["ARRET2"], 1.0, "ARRÊT")
    p.poser(choc_mat(209), I["choc"], G_PAUME, "paume")
    return p


def attente(v):
    nom = "BC_Attente" + v
    p = o.Piste(DUREES[nom])
    if v == "A":                                                            # il nage : quatre clics, un filet d'air
        moulinet(p, nom, 1.0, h0=0.94, vref=330)
        for t in (0.25, 0.47, 0.69):
            p.poser(souffle(301 + int(t * 100), 0.20, 0.10, 300, 560, 340), t - 0.10, 0.045, "il nage")
    else:
        moulinet(p, nom, 0.62, h0=0.96, vref=560)
        p.poser(souffle(321, 0.95, 0.50, 300, 620, 380, 0.16), 0.18, 0.05, "un tour lent")
        p.poser(arret(323, 0.94, 0.5), INSTANTS[nom]["ARRET"], 0.30, "il se pose")
    return p


def swish(v):
    """Une griffure : plus courte et plus haute que le coup du Classic, à la même force. Un seul geste d'air, une fin nette."""
    nom = "BC_Swish_%d" % v
    d, s = DUREES[nom], INSTANTS[nom]["sommet"]
    r = o.alea(700 + 10 * v)
    n = o.N(d)
    fc = (1120, 1060)[v - 1]
    p = o.Piste(d)
    forme = o.cloche(n, s, s * 0.98, (0.019, 0.021)[v - 1])
    corps = o.bruit_mobile(r, d, lambda t: fc * (0.60 + 0.40 * min(max(t / s, 0), 1)) * max(0.62, np.exp(-max(t - s, 0) / 0.13)), 0.42, 0.22)
    p.poser(o.regler_forme(corps, forme), 0, 1.0, "corps")
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), 300, 640, 0.3), forme), 0, 0.10, "poids")
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), 5000, 11500, 0.4), o.cloche(n, s * 0.95, s * 0.9, 0.020)), 0, 0.66, "fil de la griffe")
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), 800, 2300, 0.4), o.cloche(n, s + 0.045, 0.045, 0.045)), 0, 0.050, "traînée")
    return p


def twang(g, d, f=196.0):
    """La ligne se tend d'un coup : une corde pincée près du bout. Elle part trop haut (la tension), retombe sur sa note, et tremble."""
    r = o.alea(g)
    t = o.T(d)
    trem = 1 + 0.020 * np.sin(2 * np.pi * 15 * t) * np.exp(-t / .10)
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.32 * np.exp(-t / .020)) * trem) / o.SR
    y = np.zeros_like(t)
    for k in range(1, 15):
        b = k * np.sqrt(1 + 0.0006 * k * k)
        if f * b < 5200:
            y += np.sin(np.pi * k * 0.13) / k ** 0.75 * np.sin(b * ph + r.uniform(0, 0.4)) * np.exp(-t / (0.115 / (1 + 0.16 * k)))
    y = o.norm(y * (1 - np.exp(-t / .0006)))
    y[:o.N(0.012)] += 0.35 * o.tic_bruit(r, 700, 3800, .0009)
    return o.norm(y)


def finisher():
    """REELED IN. La ligne descend, la boucle se serre, TWANG ; un instant suspendu ; le moulinet s'emballe ; ploc ; trois gouttes."""
    nom = "BC_Finisher"
    I = INSTANTS[nom]
    d = DUREES[nom]
    p = o.Piste(d)
    # 0,30 : le fil file. Un bruit fin qui descend avec lui (large d'un tiers d'octave : de l'air, pas une note)
    p.poser(souffle(901, 0.17, 0.10, 2300, 1700, 1150, 0.030, 0.42), I["souffle_fil"] - 0.10, 0.17, "le fil file")
    p.poser(souffle(903, 0.24, 0.17, 380, 1050, 500, 0.022), I["TWANG"] - 0.17, 0.12, "la lame passe")
    for i, t in enumerate((0.452, 0.465, 0.476, 0.486)):                    # la boucle se serre : quatre petits crans
        p.poser(dent(i, 1, 0.80 + 0.05 * i, 0.4), t, 0.08 + 0.02 * i, "la boucle se serre")
    T = I["TWANG"]
    fin = ANGLES[nom][0][0]
    y = twang(905, 0.40)
    y *= np.where(o.T(0.40) < fin - T, 1.0, np.exp(-np.maximum(o.T(0.40) - (fin - T), 0) / .018))   # étouffé quand elle s'envole
    p.poser(o.tasser(y, 7), T, 0.86, "TWANG")
    p.poser(o.masse(205, 112, .030, 0.2, 0.014), T, 0.42, "ferrage : poids")
    # 0,62 : elle monte. Clics, engrenage, air : tout grimpe ensemble, puis plus rien
    a, b = ANGLES[nom][0][0], ANGLES[nom][-1][0]
    moulinet(p, nom, 0.60, h0=1.0, montee=0.55, vref=1500)
    n = o.N(b - a)
    u = np.arange(n) / n
    ph = 2 * np.pi * np.cumsum(230 * (820 / 230) ** (u ** 1.15)) / o.SR
    eng = sum(q * np.sin(k * ph + k) for k, q in ((1, 1.0), (2, .5), (3, .30), (4.02, .14)))
    bord = np.clip(u / 0.12, 0, 1) * np.clip((1 - u) / 0.03, 0, 1)
    p.poser(o.norm(eng * (1 + 0.5 * np.sin(2 * np.pi * np.cumsum(30 + 66 * u) / o.SR)) * (0.35 + 0.65 * u) * bord), a, 0.50, "engrenage")
    r = o.alea(909)
    air = o.bruit_mobile(r, b - a, lambda t: 380 * (1500 / 380) ** min(max(t / (b - a), 0), 1), 0.75)
    p.poser(o.norm(o.regler_forme(air, 0.12 + 0.88 * u ** 1.5, 0.02) * bord), a, 0.95, "aspirée")
    p.x = o.salle(p.x, o.alea(931), envoi=0.07)
    k = o.N(0.010)                                                          # le trou d'air avant le ploc : la pièce elle-même se tait
    i = o.N(b + 0.003)
    p.x[i:i + k] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, k))
    p.x[i + k:] = 0.0
    avant_ploc = p
    p = o.Piste(d)
    P = I["PLOC"]
    p.poser(o.tasser(goutte(911, 330, 720, .034, 0.16), 4), P, 1.0, "PLOC")
    p.poser(goutte(913, 560, 1240, .016, 0.0), P + 0.052, 0.26, "PLOC : la petite bulle")
    p.poser(o.masse(170, 105, .020, 0.12), P, 0.34, "PLOC : rond d'eau")
    for i, (t, f0, f1, a) in enumerate(zip(I["gouttes"], (760, 940, 620), (1320, 1560, 1100), (0.22, 0.15, 0.10))):
        p.poser(goutte(921 + i, f0, f1, .016), t, a, "goutte")
    p.x = 0.92 * o.salle(p.x, o.alea(933), envoi=0.10, tau=0.075) + avant_ploc.x
    p.couches += avant_ploc.couches
    return p


SONS = {"BC_Sortie": lambda: sortie("BC_Sortie"), "BC_Sortie_b": lambda: sortie("BC_Sortie_b"), "BC_Swish_1": lambda: swish(1), "BC_Swish_2": lambda: swish(2),
        "BC_Inspect": inspect, "BC_AttenteA": lambda: attente("A"), "BC_AttenteB": lambda: attente("B"), "BC_Finisher": finisher}

# ============================================================ NIVEAUX : jeu = sonie voulue en jeu (plus forte fenêtre de fen s, réglage des effets à 1)
JEU = {"BC_Sortie": (-17.0, .1), "BC_Sortie_b": (-17.0, .1), "BC_Swish_1": (-19.4, .1), "BC_Swish_2": (-19.4, .1), "BC_Inspect": (-18.5, .1),
       "BC_AttenteA": (-29.0, .1), "BC_AttenteB": (-29.0, .1), "BC_Finisher": (-9.9, .4)}
SALLE = {"BC_Finisher": 0.0}                        # (le finisher a déjà la sienne, coupée net dans le trou)
VOL_MAX = 1.40                                      # finisher : au réglage 0,8 sa crête reste sous 0 dBFS


def fabriquer(nom):
    p = SONS[nom]()
    x = o.salle(p.x, o.alea(5000 + sum(map(ord, nom))), envoi=SALLE.get(nom, 0.05))
    if nom == "BC_Finisher":
        return o.finir(x, crete=-1.2, queue=0.10, pointes=4.0), p
    s = "Swish" in nom
    return o.finir(x, crete=-3.0 if s else -1.5, hi=12500 if s else 9500, queue=0.05 if s else 0.02, pointes=0.0 if s else 3.5), p


def volume(nom, x):
    if nom == "BC_Finisher":
        return min(o.volume_finisher(x), VOL_MAX)
    cible, fen = JEU[nom]
    return float(np.round(o.lin(cible - o.sonie_max(x, fen)), 2))


# ============================================================ CONTRÔLES ET SONS.md
def verifier_clics(nom, x):
    """Les clics demandés par la courbe contre les attaques trouvées à l'aveugle (bande du cliquet, 5 ms entre deux). Un choc plus
    fort (arrêt, twang) couvre les clics à moins de 12 ms de lui : ils ne comptent pas."""
    trouve = [t for t, _ in o.attaques(x, 1500, 7000, seuil_db=-46, monte_db=3.0, ecart=0.004)]
    gros = [t for k, v in INSTANTS[nom].items() if k.isupper() or k == "choc" for t in (v if isinstance(v, tuple) else (v,))]
    ts = [c[0] for c in CLICS[nom] if not any(-0.004 < c[0] - g < 0.012 for g in gros)]
    e = [min((abs(t - u) for u in trouve), default=9) for t in ts]
    ok = [v for v in e if v < 0.003]
    a, b = CLICS[nom][0][0], CLICS[nom][-1][0]                            # témoin : 2 000 instants au hasard dans la même durée
    h = np.mean([min((abs(t - u) for u in trouve), default=9) < 0.003 for t in o.alea(1).uniform(a, b, 2000)])
    return len(CLICS[nom]), len(ts), len(ok), 1000 * max(ok, default=0), 100 * h


def tableau_clics():
    L = ["| Fichier | Clés T prises dans | Clics | Du premier au dernier | Cadence (clics/s) | Retrouvés à l'aveugle, à 3 ms près | Pire écart | Au hasard |", "|---|---|---|---|---|---|---|---|"]
    for nom in ANGLES:
        x = o.lire(os.path.join(ICI, nom + ".wav"))
        n, vus, ok, pire, h = verifier_clics(nom, x)
        C = CLICS[nom]
        v = [c[3] / PAS for c in C]
        L.append("| `%s` | %s | %d | %.3f à %.3f s | %.0f à %.0f | %d sur %d | %.1f ms | %.0f %% |" % (nom, SOURCE_T[nom], n, C[0][0], C[-1][0], min(v), max(v), ok, vus, pire, h))
    return L


def melange():
    k = o.lire(o.KILL_COMMUN) * o.KILL_VOLUME * o.REGLAGE
    f = o.lire(os.path.join(ICI, "BC_Finisher.wav"))
    f = f * volume("BC_Finisher", f) * o.REGLAGE
    s = o.additionner(k, f)
    brut = lambda a, b: o.db(np.sqrt(np.mean(f[o.N(a):o.N(b)] ** 2)))
    c = o.CLASSIC[3]
    g = f / o.REGLAGE
    return ["Kill commun + `BC_Finisher`, réglage des effets 0,8 : crête de la somme %.2f dBFS, celle du kill commun seul %.2f dBFS ; après 0,30 s, crête %.2f dBFS." % (
        o.db(abs(s).max()), o.db(abs(k).max()), o.db(abs(s[o.N(0.3):]).max())),
        "Au moment du kill (0,04 à 0,30 s), le finisher est %.0f dB sous le kill commun : il ne le touche pas. Le trou avant le ploc (0,980 à 0,996 s) est %.0f dB sous le ploc." % (
            o.niveau(k, .04, .30, 30, 9000) - o.niveau(f, .04, .30, 30, 9000), brut(1.0, 1.05) - brut(.980, .996)),
        "Contre le finisher commun du couteau (réglage à 1) : sonie 400 ms %.1f contre %.1f, sonie 100 ms %.1f contre %.1f." % (o.sonie_max(g, .4), c[3], o.sonie_max(g), c[2])]


def ecrire_md():
    noms = list(SONS)
    T, D, pa, ps, hasard = o.tableau(noms, ICI, INSTANTS, volume, JEU, bandes=((300, 9000), (1500, 9000), (100, 9000, .005)))   # (5 ms : un clic peut précéder l'arrêt de 8 ms)
    L = ["# Sons du BIG CATCH", ""] + o.ENTETE + ["", "## Niveaux", ""] + T \
        + ["", "Quand les lancer : tout à 0,000 s du geste (ou du finisher), sauf `BC_Swish_1` à 0,187 s du coup 1 et `BC_Swish_2` à 0,189 s du coup 2.",
           "Sortie : `BC_Sortie` (avec la goutte) une fois sur trois, `BC_Sortie_b` deux fois sur trois. Son de kill : le commun, sans rien de plus.",
           "", "Acuité (1 = rond, 3 = perçant ; coup du Classic 2,36, sortie du Classic 3,69) : " + " ; ".join(
               "`%s` %.2f" % (n, o.acuite(o.lire(os.path.join(ICI, n + ".wav")) * volume(n, o.lire(os.path.join(ICI, n + ".wav"))))) for n in noms),
           "", "## Référence : le Classic", ""] + o.tableau_classic() \
        + ["", "## Équité des coups dans l'air", ""] + o.tableau_swishs(("BC_Swish_1", "BC_Swish_2"), ICI, volume) \
        + ["", "## Le finisher avec le kill commun", ""] + melange() \
        + ["", "## Le moulinet : les clics suivent l'angle", "", "Une dent tous les %.0f degrés, au milieu d'un creux au repos : les petits dépassements d'après l'arrêt ne cliquent pas." % PAS, ""] + tableau_clics() \
        + ["", "## Instants", "", "Pire écart : attaque %.0f ms (%s), sommet de souffle %.0f ms (%s). Un instant tiré au hasard tomberait juste (à 5 ms) %.0f fois sur 100." % (*pa, *ps, hasard), ""] \
        + o.comparer_contacts(CONTACTS, INSTANTS) + [""] + D + [""]
    open(os.path.join(ICI, "SONS.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L))
    print("SONS.md : pire attaque %.0f ms (%s), pire sommet %.0f ms (%s)" % (*pa, *ps))
    print("\n".join(o.comparer_contacts(CONTACTS, INSTANTS) + melange() + tableau_clics()))


if __name__ == "__main__":
    noms = [a for a in sys.argv[1:] if a in SONS] or list(SONS)
    for nom in noms:
        x, p = fabriquer(nom)
        o.ecrire(os.path.join(ICI, nom + ".wav"), x)
        x = o.lire(os.path.join(ICI, nom + ".wav"))
        ts = [t for v in INSTANTS[nom].values() for t in (v if isinstance(v, tuple) else (v,))]
        o.image(x, os.path.join(ICI, nom + ".png"), ts)
        si = o.sifflement(x)
        print("%-12s %.2f s crete %5.1f rms %6.1f smax100 %6.1f smax400 %6.1f | <200 %3.0f 200-1k %3.0f 1-2.5k %3.0f 2.5-5k %3.0f 5-8k %3.0f >8k %5.2f %% centre %4.0f acuite %.2f | siffl %2.0f dB %4.0f Hz %.3f s | volume %.2f"
              % (nom, len(x) / o.SR, o.db(abs(x).max()), o.db(np.sqrt(np.mean(x ** 2))), o.sonie_max(x), o.sonie_max(x, .4), o.part(x, 0, 200),
                 o.part(x, 200, 1000), o.part(x, 1000, 2500), o.part(x, 2500, 5000), o.part(x, 5000, 8000), o.part(x, 8000, 22050), o.centre(x), o.acuite(x * volume(nom, x)), *si, volume(nom, x)))
        if "--couches" in sys.argv:
            print(p.bilan())
    if all(os.path.exists(os.path.join(ICI, n + ".wav")) for n in SONS):
        ecrire_md()
