# -*- coding: utf-8 -*-
"""
SIX SHOTS : tous les sons du LAST TRAIN, le grand Bowie MYTHIC forgé dans la dernière locomotive.
100 % synthèse numpy, faits maison. Aucun enregistrement, aucun son repris d'un clip, d'un film, d'un jeu ou d'un artiste.

  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I audio/couteaux/lasttrain/lasttrain_sons.py [noms...] [--couches]

Écrit ici : <nom>.wav (mono, 44,1 kHz, 16 bits), <nom>.png (enveloppe + spectrogramme), et SONS.md (toutes les mesures).
Outils : ../monarch/outils_sons.py. Commande : docs/couteaux/DIRECTION_ARTISTIQUE.md §4.4 à §4.8.

POUR DÉPLACER UN CONTACT : changer INSTANTS (secondes depuis le début du fichier) et relancer. Rien d'autre.
Le script compare INSTANTS à blender/couteaux/lasttrain/gestes/contacts.json dès qu'il existe.

Trois règles : aucune vapeur continue (chaque bouffée dure moins de 0,20 s, mesuré) ; le sifflet n'existe que dans LT_Kill_5 et
LT_EndOfLine ; le train EMMÈNE la victime, il ne la heurte pas : aucun bruit d'impact dans les deux finishers.
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("outils_sons", os.path.join(os.path.dirname(ICI), "monarch", "outils_sons.py"))
o = importlib.util.module_from_spec(_s)
_s.loader.exec_module(o)
CONTACTS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(ICI))), "blender", "couteaux", "lasttrain", "gestes", "contacts.json")

# ============================================================ LES INSTANTS (secondes depuis le début du fichier)
INSTANTS = {
    "LT_Sortie": dict(cuir=0.04, grince=0.20, CHOC=0.36, bouffee=0.38, cliquet=0.62),
    "LT_Swish_1": dict(sommet=0.04),
    "LT_Swish_2": dict(sommet=0.04),
    "LT_Tchouf_1": dict(tchouf=0.0),
    "LT_Tchouf_2": dict(tchouf=0.0),
    "LT_Tchouf_3": dict(tchouf=0.0),
    "LT_Inspect": dict(tchouf=(0.50, 0.78, 1.00, 1.16), frein=1.30, tintement=1.65, CHOC=2.05),
    # le choc du son de kill commun est à 0,050 dans son fichier : les bouffées partent juste après, de plus en plus serrées
    "LT_Kill_1": dict(tchouf=(0.130,)),
    "LT_Kill_2": dict(tchouf=(0.130, 0.235)),
    "LT_Kill_3": dict(tchouf=(0.130, 0.230, 0.320)),
    "LT_Kill_4": dict(tchouf=(0.130, 0.225, 0.310, 0.385)),
    "LT_Kill_5": dict(tchouf=(0.130, 0.225, 0.310, 0.385), SIFFLET=0.47),
    "LT_AllAboard": dict(vapeur=0.36, tchouf=(0.42, 0.52, 0.72, 0.80), CLOCHE=0.62, porte=0.85, bouffees=(1.03, 1.18, 1.35, 1.54, 1.75)),
    "LT_EndOfLine": dict(rails=0.30, traverses=(0.34, 0.41, 0.475, 0.535, 0.59, 0.64, 0.685, 0.725, 0.76, 0.79), SIFFLET=0.70, ding=(1.00, 1.12),
                         PASSAGE=(1.20, 1.65), porte=1.68, loin=1.90),
}
DUREES = {"LT_Sortie": 0.80, "LT_Swish_1": 0.45, "LT_Swish_2": 0.45, "LT_Tchouf_1": 0.18, "LT_Tchouf_2": 0.18, "LT_Tchouf_3": 0.18, "LT_Inspect": 2.30,
          "LT_Kill_1": 0.50, "LT_Kill_2": 0.55, "LT_Kill_3": 0.62, "LT_Kill_4": 0.70, "LT_Kill_5": 1.00, "LT_AllAboard": 2.00, "LT_EndOfLine": 3.20}
VOIX = (330.0, 392.0, 466.0, 554.0)                            # la voix des quatre bouffées : la cheminée chante un peu plus haut à chaque coup
SIFFLET = (587.33, 739.99)                                     # ré 5 et fa dièse 5, ensemble

# ============================================================ LES MATIÈRES : (fréquence Hz, constante de temps s, poids)
# fonte : elle sonne sourd et court, sauf un mode à 640 Hz qui tinte ; acier : le cliquet, le rail
FONTE = [(248, .020, .50), (412, .018, .55), (640, .046, 1.00), (873, .016, .50), (1190, .014, .50), (1680, .010, .36), (2350, .0065, .24), (3300, .0035, .10)] \
    + o.nuee_modes(131, 10, 380, 3000, .0065, .22)
LOQUET = [(780, .008, .7), (1240, .007, 1.0), (1910, .006, .75), (2820, .004, .35), (4100, .0025, .15)] + o.nuee_modes(132, 7, 800, 4200, .003, .22)
RAIL = [(392, .050, .25), (1080, .115, 1.0), (2117, .070, .42), (3480, .035, .14)]
G_FONTE, G_LOQUET = 21, 9                                      # une graine par pièce : le même objet dans tous les fichiers


def bouffee(g, f=392.0, d=0.17, clair=1.0, poids=1.0, long=1.0, voix=1.0):
    """Une bouffée de vapeur : « tch » (la soupape s'ouvre) puis « ouf » (la cheminée répond, à la hauteur f, et s'éteint en baissant).
    La vapeur est poussée par le piston : elle part d'un coup et s'arrête d'elle-même, bien avant 0,20 s."""
    r = o.alea(g)
    n = o.N(d)
    t = o.T(d)
    k = long
    p = o.Piste(d)
    tch = o.bande(r.standard_normal(n), 1300, 4300, 0.35) * (1 - np.exp(-t / .0012)) * np.exp(-t / (.0105 * k))
    p.poser(o.norm(tch), 0, 0.40 * clair, "tch")
    ouf = o.bruit_mobile(r, d, lambda u: f * (1.0 + 1.5 * np.exp(-u / .020)) * (1 - 0.9 * max(u, 0)), 0.75)
    p.poser(o.norm(o.regler_forme(ouf, (1 - np.exp(-t / .0035)) * np.exp(-t / (.026 * k)), 0.008)), 0, 1.0, "ouf")
    cor = o.bande(r.standard_normal(n), f * 0.93, f * 1.08, 0.05)                 # la cheminée : une bande étroite, pas une note tenue
    p.poser(o.norm(cor * (1 - np.exp(-t / .005)) * np.exp(-t / (.030 * k))), 0, 0.42 * voix, "cheminée")
    p.poser(o.masse(150, 88, .017, min(d, 0.12), 0.012), 0, 0.42 * poids, "piston")
    x = p.x * np.clip((n - np.arange(n)) / o.N(0.03), 0, 1)
    return o.tasser(x, 4)


def choc_fonte(g, h=1.0, poids=1.0):
    """Le choc : tout le poids du couteau s'arrête. 120 Hz dessous, la fonte qui tinte à 640 Hz, deux pièces rivetées qui butent."""
    r, v = o.alea(G_FONTE), o.alea(g)
    M = o.varier(FONTE, v)
    p = o.Piste(0.24)
    for t, a, hh, c in ((0.0, 1.0, 1.0, .00025), (0.0046, 0.50, 1.03, .00022)):
        p.poser(o.frappe(M, 0.22, r, c, 0.30, hauteur=h * hh), t, a, "fonte")
        p.poser(o.tic_bruit(r, 700, 3600, .0009), t, 0.36 * a, "pointe")
    p.poser(o.masse(178 * h, 120 * h, .024, 0.22, 0.012), 0, 0.40 * poids, "masse 120 Hz")
    p.poser(o.paume(r, 0.10, .013, 140, 800), 0.0006, 0.26 * poids, "la main encaisse")
    return o.tasser(p.x, 6)


def loquet(g, h=1.0):
    """Le cliquet de la roue qui s'arrête : petit, rond, en acier."""
    r = o.alea(G_LOQUET)
    p = o.Piste(0.07)
    p.poser(o.frappe(o.varier(LOQUET, o.alea(g)), 0.06, r, .00022, 0.35, hauteur=h), 0, 1.0, "cliquet")
    p.poser(o.tic_bruit(r, 900, 3800, .0005), 0, 0.30, "pointe")
    p.poser(o.frappe(LOQUET[:4], 0.04, r, .0003, 0.2, hauteur=h * 1.06, duree=0.6), 0.011, 0.20, "rebond")
    return o.tasser(p.x, 5)


def grincement(g, d=0.085, n0=58, n1=104):
    """Le levier d'aiguillage : le métal accroche et lâche, de plus en plus vite. Des accrocs, pas une note."""
    r = o.alea(g)
    p = o.Piste(d + 0.03)
    t = 0.0
    while t < d:
        u = t / d
        p.poser(o.frappe([(430, .005, .8), (760, .006, 1), (1210, .004, .7), (1790, .003, .4)], 0.03, r, .0004, 0.3, hauteur=1 + 0.16 * u),
                t, np.sin(np.pi * (0.12 + 0.80 * u)) * r.uniform(0.75, 1.0))
        t += 1 / (n0 + (n1 - n0) * u) * r.uniform(0.92, 1.08)
    return o.norm(p.x)


def souffle(g, d, pic, f0, f1, f2, chute=None, largeur=0.9):
    """L'air du geste : la bande monte jusqu'au sommet, puis redescend."""
    r = o.alea(g)
    n = o.N(d)

    def c(t):
        u, k = min(max(t / d, 0), 1), pic / d
        return f0 * (f1 / f0) ** (u / k) if u < k else f1 * (f2 / f1) ** ((u - k) / (1 - k))
    y = o.regler_forme(o.bruit_mobile(r, d, c, largeur), o.cloche(n, pic, pic, chute or (d - pic) * 0.3))
    return y * np.clip((n - np.arange(n)) / o.N(min(0.03, d * 0.2)), 0, 1)


def cloche(g, f, d, tenue=1.0, doux=1.0):
    """Une petite cloche de gare en bronze : le bourdon à l'octave dessous, la note, la tierce mineure, la quinte, le nominal.
    Battant garni : pas de coup de cymbale."""
    r = o.alea(g)
    t = o.T(d)
    y = np.zeros_like(t)
    for h, tau, a in ((0.5, .42, .30), (1.0, .34, 1.0), (1.19, .24, .46), (1.5, .17, .22), (2.0, .20, .62), (2.51, .10, .20), (3.01, .075, .16), (4.17, .040, .07)):
        for dh, q in ((1.0, 1.0), (1 + 0.0016 * r.uniform(.6, 1.4), 0.5)):
            y += q * a * np.sin(2 * np.pi * f * h * dh * t + r.uniform(0, .5)) * np.exp(-t / (tau * tenue))
    y = o.norm(y * (1 - np.exp(-t / (.0008 * doux))))
    y[:o.N(0.012)] += 0.16 * o.tic_bruit(r, 800, 3600, .0011)
    return o.norm(y)


def sifflet(g, d, tenue, souffle_=1.0, loin=False):
    """Le sifflet : deux notes ensemble (587 et 740 Hz). La vapeur arrive avant la note : « f-fouuu ». La hauteur monte d'un ton et
    demi pendant que la pression s'installe, tient, puis retombe un peu quand on lâche la corde. tenue : durée du son plein."""
    r = o.alea(g)
    n = o.N(d)
    t = o.T(d)
    att = np.clip((t - 0.012) / 0.060, 0, 1)
    fin = np.maximum(t - tenue, 0)
    env = np.sin(0.5 * np.pi * att) ** 2 * np.exp(-fin / .060)
    ton = -1.5 * np.exp(-t / .030) - 1.1 * (1 - np.exp(-fin / .10))                        # demi-tons
    tremble = 1 + 0.045 * np.sin(2 * np.pi * 6.1 * t + r.uniform(0, 6)) + 0.03 * o.norm(o.bande(r.standard_normal(n), 8, 40, .3))
    y = np.zeros(n)
    for f, a in zip(SIFFLET, (1.0, 0.86)):
        for dh, q in ((1.0, 1.0), (1.0035, 0.55), (0.9972, 0.45)):                        # trois tuyaux à peine désaccordés : jamais un bip
            ph = 2 * np.pi * np.cumsum(f * dh * 2 ** (ton / 12)) / o.SR + r.uniform(0, 6.28)
            y += a * q * (np.sin(ph) + 0.20 * np.sin(2 * ph + .4) + 0.085 * np.sin(3 * ph + 1.1) + 0.02 * np.sin(4 * ph))
    y = o.norm(y * env * tremble)
    # la vapeur : devant la note, puis collée à elle (autour de ses harmoniques)
    v = o.norm(o.bande(r.standard_normal(n), 700, 3000, .35)) * (0.75 * np.exp(-((t - .022) / .020) ** 2) + 0.20 * env)
    y = o.norm(y + 0.55 * souffle_ * v)
    if loin:                                                                              # loin : plus d'aigus, et la vallée qui répond
        y = o.bande(y, 260, 1500, 0.35)
        y = o.salle(np.pad(y, (0, o.N(0.05))), o.alea(g + 1), 0.6, 0.15, 0.55, 300, 1800, 0.022)[:n]
        y *= np.clip((n - np.arange(n)) / o.N(0.12), 0, 1)
    return o.norm(y)


# ---- niveaux entre les événements d'un même fichier (1 = le choc)
G_TCHOUF, G_AIR = 0.30, 0.060


def sortie():
    """Le levier d'aiguillage."""
    I = INSTANTS["LT_Sortie"]
    p = o.Piste(DUREES["LT_Sortie"])
    r = o.alea(100)
    n = o.N(0.12)
    cuir = o.regler_forme(o.bande(r.standard_normal(n), 260, 1500, 0.35), o.cloche(n, 0.012, 0.011, 0.024)) \
        * (1 + 0.6 * np.sin(2 * np.pi * np.cumsum(np.linspace(75, 40, n)) / o.SR))                 # le cuir craque un peu
    p.poser(o.norm(cuir), I["cuir"], 0.13, "cuir")
    p.poser(loquet(101, 0.80), I["cuir"] + 0.004, 0.085, "métal de l'étui")
    p.poser(grincement(103), I["grince"], 0.160, "grincement")
    d = I["CHOC"] - 0.13
    p.poser(souffle(105, d + 0.01, d * 0.88, 170, 520, 380, 0.02), 0.13, G_AIR * 1.7, "la lame bascule")
    p.poser(choc_fonte(107), I["CHOC"], 1.0, "CHOC")
    p.poser(bouffee(109, 360, 0.17, 0.9, 0.3), I["bouffee"], 0.26, "bouffée")
    p.poser(choc_fonte(111, 1.08, 0.4), I["CHOC"] + 0.115, 0.055, "un seul rebond")
    p.poser(loquet(113), I["cliquet"], 0.15, "cliquet")
    return p


def swish(v):
    """Une grande lame large pousse l'air : plus grave que le Classic, pas plus fort. Un seul corps, une fin qui s'éloigne."""
    nom = "LT_Swish_%d" % v
    d, s = DUREES[nom], INSTANTS[nom]["sommet"]
    r = o.alea(700 + 10 * v)
    n = o.N(d)
    fc = (520, 490)[v - 1]
    p = o.Piste(d)
    forme = o.cloche(n, s, s * 0.98, (0.043, 0.046)[v - 1])
    corps = o.bruit_mobile(r, d, lambda t: fc * (0.66 + 0.34 * min(max(t / s, 0), 1)) * max(0.58, np.exp(-max(t - s, 0) / 0.20)), 0.50, 0.24)
    p.poser(o.regler_forme(corps, forme), 0, 1.0, "corps")
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), 900, 2300, 0.4), forme), 0, 0.085, "présence")
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), 4200, 10000, 0.4), o.cloche(n, s * 0.95, s * 0.9, 0.028)), 0, (0.82, 0.74)[v - 1], "fil")
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), 180, 520, 0.4), o.cloche(n, s + 0.075, 0.07, 0.075)), 0, 0.10, "traînée")
    return p


def tchouf(v):
    p = o.Piste(DUREES["LT_Tchouf_%d" % v])
    p.poser(bouffee(300 + v, (370, 340, 400)[v - 1], 0.17, (1.0, 0.85, 1.1)[v - 1]), 0, 1.0, "tchouf")
    return p


def inspect():
    I = INSTANTS["LT_Inspect"]
    p = o.Piste(DUREES["LT_Inspect"])
    p.poser(souffle(401, 0.34, 0.20, 200, 430, 260), 0.04, G_AIR, "on lève")
    for i, t in enumerate(I["tchouf"]):
        p.poser(bouffee(403 + i, (320, 345, 372, 402)[i], 0.17, 0.85 + 0.08 * i), t, 0.40 + 0.035 * i, "tchouf")
        p.poser(loquet(411 + i, 0.86), t + 0.004, 0.050, "bielle")
    # le frein : fonte contre fonte, doux, tout sous 3 kHz, 0,17 s ; une petite bouffée l'accompagne
    r = o.alea(421)
    n = o.N(0.19)
    t = np.arange(n) / o.SR
    ph = 2 * np.pi * np.cumsum(np.linspace(905, 690, n) * (1 + 0.012 * o.norm(o.bande(r.standard_normal(n), 30, 160, .3)))) / o.SR
    crisse = (np.sin(ph) + 0.55 * np.sin(1.513 * ph + 1) + 0.25 * np.sin(2.21 * ph + 2)) * (0.72 + 0.28 * np.sin(2 * np.pi * 61 * t))
    env = o.cloche(n, 0.022, 0.020, 0.048) * np.clip((n - np.arange(n)) / o.N(0.03), 0, 1)
    y = o.norm(crisse * env) * 0.55 + o.regler_forme(o.bande(r.standard_normal(n), 500, 2300, 0.3), env) * 0.80
    p.poser(o.norm(y), I["frein"], 0.17, "frein")
    p.poser(bouffee(423, 300, 0.17, 0.7, 0.8), I["frein"], 0.20, "frein : l'air")
    p.poser(souffle(425, 0.40, 0.20, 220, 560, 300), 1.45, G_AIR, "demi-tour")
    p.poser(o.frappe(RAIL, 0.38, o.alea(427), .00030, 0.15), I["tintement"], 0.115, "le rail tinte")
    d = 0.16
    p.poser(souffle(429, d, d * 0.85, 190, 430, 330, 0.02), I["CHOC"] - d, G_AIR * 1.2, "la pointe retombe")
    p.poser(choc_fonte(431, 1.02, 0.95), I["CHOC"], 1.0, "CHOC")
    return p


def kill(k):
    """La pression monte : une, deux, trois, quatre bouffées, chacune plus haute. Le 5 : les quatre, et un sifflet, très loin."""
    nom = "LT_Kill_%d" % k
    I = INSTANTS[nom]
    d = DUREES[nom]
    p = o.Piste(d)
    ts = I["tchouf"]
    for i, t in enumerate(ts):
        der = i == len(ts) - 1
        p.poser(bouffee(800 + 20 * k + i, VOIX[i], 0.18 if der else 0.13, 0.75 + 0.09 * i, 0.12, 1.25 if der else 0.85, 1.7), t, 1.0 if der else 0.74 + 0.06 * i, "tchouf %d" % (i + 1))
        p.poser(loquet(810 + 20 * k + i, 0.80 + 0.07 * i), t, 0.12, "bielle")
    if "SIFFLET" in I:
        S = I["SIFFLET"]
        p.poser(sifflet(890, d - S, 0.26, 0.8, True), S, 0.36, "SIFFLET lointain")
    return p


def lame_passe(p, t, g, gain=0.20):
    """Le geste coupFinisher n'a pas de son : la grande lame passe devant la victime à 0,50 s."""
    p.poser(souffle(g, 0.26, 0.17, 220, 620, 300, 0.028), t - 0.17, gain, "la lame passe")


def passage(d, tb, r, f0, f1, dop=0.10):
    """Le roulement d'un train qui passe : grave et rond. La bande glisse vers le bas quand il s'éloigne (Doppler)."""
    n = o.N(d)
    return o.bruit_mobile(r, d, lambda t: f0 * (1 + dop * np.tanh((tb - t) / 0.12)) * (f1 / f0) ** max((t - tb) / max(d - tb, .01), 0), 0.95)


def all_aboard():
    """Une petite locomotive passe : quatre tchouf très rapides, une cloche de gare quand la victime est assise à l'avant ; pouf ; cinq ronds."""
    nom = "LT_AllAboard"
    I = INSTANTS[nom]
    d = DUREES[nom]
    p = o.Piste(d)
    lame_passe(p, 0.50, 901)
    p.poser(bouffee(903, 250, 0.18, 0.5, 0.6, 1.4), I["vapeur"], 0.26, "le rond de vapeur s'ouvre")
    a, b = I["vapeur"], I["porte"]
    r = o.alea(905)
    n = o.N(b - a + 0.05)
    t = np.arange(n) / o.SR
    m = I["CLOCHE"] - a                                                      # au plus près quand elle cueille la victime
    env = np.exp(-((t - m) / np.where(t < m, 0.13, 0.15)) ** 2) * np.clip((n - np.arange(n)) / o.N(0.05), 0, 1) * np.clip(t / .02, 0, 1)
    p.poser(o.regler_forme(passage(n / o.SR, m, r, 330, 230), env, 0.02), a, 0.24, "elle roule")
    for i, t in enumerate(I["tchouf"]):                                      # de gauche à droite : plus haut en arrivant, plus bas en partant
        c = I["CLOCHE"]
        p.poser(bouffee(907 + i, (420, 432, 372, 356)[i], 0.13, (0.9, 1.1, 0.9, 0.7)[i], 0.7, 0.70, 1.2), t, (0.72, 0.92, 0.88, 0.70)[i], "tchouf")
    p.poser(cloche(915, 740, 0.95, 0.62), I["CLOCHE"], 1.10, "CLOCHE de gare")
    p.poser(bouffee(917, 230, 0.19, 0.7, 1.0, 1.15), I["porte"], 0.80, "pouf")
    for i, t in enumerate(I["bouffees"]):                                    # cinq ronds montent et s'effacent
        p.poser(bouffee(921 + i, 300 * 1.10 ** i, 0.16, 0.35, 0.2, 1.1, 1.5), t, (0.24, 0.17, 0.12, 0.085, 0.060)[i], "un rond")
    return p


def end_of_line():
    """Les rails chantent, les traverses se posent, le sifflet, ding ding ; le train entier passe ; un dernier tchouf au loin."""
    nom = "LT_EndOfLine"
    I = INSTANTS[nom]
    d = DUREES[nom]
    p = o.Piste(d)
    A, B = I["PASSAGE"]
    lame_passe(p, 0.50, 931, 0.13)
    # ---- les rails chantent : l'acier répond au train qui arrive. Il monte, il frémit de plus en plus vite, il s'arrête quand le train est là
    n = o.N(A - I["rails"] + 0.06)
    t = np.arange(n) / o.SR
    u = np.clip(t / (A - I["rails"]), 0, 1)
    r = o.alea(933)
    y = np.zeros(n)
    for f, a in ((310, 1.0), (487, .8), (742, .75), (1105, .45), (1530, .22)):
        for q in (1.0, 1.006):
            ph = 2 * np.pi * np.cumsum(f * q * (1 + 0.42 * u ** 1.6) * (1 + 0.004 * o.norm(o.bande(r.standard_normal(n), 4, 30, .3)))) / o.SR
            y += a * np.sin(ph + r.uniform(0, 6.28)) * (1 + 0.30 * np.sin(2 * np.pi * np.cumsum(9 + 16 * u) / o.SR + r.uniform(0, 6.28)))
    env = (0.10 + 0.90 * u ** 1.5) * np.clip(t / 0.06, 0, 1) * np.clip((n - np.arange(n)) / o.N(0.09), 0, 1)
    p.poser(o.norm(y * env), I["rails"], 0.21, "les rails chantent")
    for i, t in enumerate(I["traverses"]):                                   # les traverses : du bois, de plus en plus serré
        p.poser(o.frappe([(290 + 9 * i, .012, 1), (520 + 14 * i, .009, .7), (930, .005, .4), (1500, .003, .15)], 0.07, o.alea(941 + i), .0005, 0.2), t, 0.28 + 0.008 * i, "traverse")
    p.poser(sifflet(951, 0.72, 0.44), I["SIFFLET"], 0.66, "SIFFLET")
    for i, t in enumerate(I["ding"]):
        p.poser(cloche(953 + i, 880, 0.42, 0.22), t, 0.60 + 0.08 * i, "ding")
    # ---- le passage : il gonfle avant 1,20 (rien ne heurte), les roues battent sous chaque wagon, il baisse en s'éloignant
    a = A - 0.22
    n = o.N(B + 0.20 - a)
    t = np.arange(n) / o.SR
    m0, m1 = A + 0.06 - a, B - 0.08 - a
    env = np.where(t < m0, np.sin(0.5 * np.pi * np.clip(t / m0, 0, 1)) ** 3, np.where(t > m1, np.exp(-((t - m1) / 0.115) ** 2), 1.0)) * np.clip((n - np.arange(n)) / o.N(0.06), 0, 1)
    r = o.alea(961)
    longueurs = (9, 7, 7, 7)                                                 # studs : la locomotive et trois wagons, à 70 studs/s
    joints = A - a + np.cumsum((0,) + longueurs) / 30 * (B - A)
    creux = 1 - 0.62 * np.max([np.exp(-((t - j + 0.006) / 0.020) ** 2) for j in joints[1:-1]], axis=0)   # entre deux wagons, l'air s'ouvre
    p.poser(o.regler_forme(passage(n / o.SR, m0 + 0.10, r, 250, 165, 0.14), env * creux, 0.012), a, 0.80, "le train : roulement")
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), 60, 150, 0.3), env, 0.05), a, 0.32, "le train : grave")
    p.poser(o.regler_forme(passage(n / o.SR, m0 + 0.10, r, 1000, 620, 0.14), env * creux, 0.012), a, 0.22, "le train : l'air déplacé")
    t = A
    for i, L in enumerate(longueurs + (0,)):                                 # « ta-tac » à chaque jonction
        for j, (dt, q) in enumerate(((0.0, 0.80), (0.031, 1.0))):
            h = (1.06, 1.03, 1.0, 0.96, 0.92)[i]
            p.poser(o.frappe([(168 * h, .016, 1), (322 * h, .013, .8), (640 * h, .012, .5), (1130 * h, .007, .30), (1900 * h, .004, .12)], 0.10, o.alea(971 + 2 * i + j), .0006, 0.2),
                    t + dt, (0.55, 0.95, 1.00, 0.92, 0.55)[i] * q, "ta-tac")
            p.poser(o.tic_bruit(o.alea(991 + 2 * i + j), 700, 2800, .0024, 0.02), t + dt, (0.18, 0.36, 0.38, 0.34, 0.16)[i] * q, "ta-tac : la pointe")
        t += L / 70 * (B - A) / (30 / 70)
    for i, (dt, q) in enumerate(((0.0, 0.62), (0.062, 0.66), (0.124, 0.52))):   # la locomotive souffle en passant
        p.poser(bouffee(981 + i, (392, 380, 350)[i], 0.13, 0.9, 0.4, 0.8), A + dt, q, "tchouf")
    p.poser(bouffee(985, 215, 0.19, 0.5, 0.8, 1.5), I["porte"], 0.42, "le dernier wagon s'efface")
    y = o.bande(np.pad(bouffee(987, 330, 0.18, 0.4, 0.5, 1.3, 1.6), (0, o.N(0.45))), 180, 1300, 0.35)
    p.poser(o.norm(o.salle(y, o.alea(989), 0.5, 0.12, 0.6, 250, 1500, 0.025)), I["loin"], 0.17, "un dernier tchouf, loin")
    return p


SONS = {"LT_Sortie": sortie, "LT_Swish_1": lambda: swish(1), "LT_Swish_2": lambda: swish(2),
        "LT_Tchouf_1": lambda: tchouf(1), "LT_Tchouf_2": lambda: tchouf(2), "LT_Tchouf_3": lambda: tchouf(3), "LT_Inspect": inspect,
        "LT_Kill_1": lambda: kill(1), "LT_Kill_2": lambda: kill(2), "LT_Kill_3": lambda: kill(3), "LT_Kill_4": lambda: kill(4), "LT_Kill_5": lambda: kill(5),
        "LT_AllAboard": all_aboard, "LT_EndOfLine": end_of_line}

# ============================================================ NIVEAUX : jeu = sonie voulue en jeu (plus forte fenêtre de fen s, réglage des effets à 1)
JEU = {"LT_Sortie": (-17.0, .1), "LT_Swish_1": (-19.65, .1), "LT_Swish_2": (-19.6, .1), "LT_Tchouf_1": (-25.0, .1), "LT_Tchouf_2": (-25.0, .1), "LT_Tchouf_3": (-25.0, .1),
       "LT_Inspect": (-18.5, .1), "LT_Kill_1": (-18.6, .4), "LT_Kill_2": (-17.8, .4), "LT_Kill_3": (-17.1, .4), "LT_Kill_4": (-16.5, .4), "LT_Kill_5": (-16.1, .4),
       "LT_AllAboard": (-9.9, .4), "LT_EndOfLine": (-9.9, .4)}
FICHIER = {"LT_Tchouf": -14.0}                      # le même volume pour les trois variantes : c'est le fichier qui est réglé
VOL_KILL = 0.85                                     # un seul volume pour les cinq : la montée est dans les fichiers
VOL_MAX = 1.40                                      # finishers : au réglage 0,8 leur crête reste sous 0 dBFS
FINISHERS = ("LT_AllAboard", "LT_EndOfLine")


def fabriquer(nom):
    p = SONS[nom]()
    fam = nom[:-2]
    x = o.salle(p.x, o.alea(5000 + sum(map(ord, nom))), envoi=0.10 if nom in FINISHERS else 0.03 if fam in FICHIER else 0.06)
    if fam in FICHIER:
        return o.finir(x, FICHIER[fam], .1, crete=-1.0, queue=0.03, pointes=2.0), p
    if fam == "LT_Kill":
        return o.finir(x, JEU[nom][0] - o.db(VOL_KILL), .4, crete=-1.0, queue=0.06, pointes=3.0), p
    if nom in FINISHERS:
        return o.finir(x, crete=-1.2, queue=0.12, pointes=5.5 if nom == "LT_EndOfLine" else 3.5), p
    s = "Swish" in nom
    return o.finir(x, crete=-3.0 if s else -1.5, hi=12500 if s else 9500, queue=0.05 if s else 0.02, pointes=0.0 if s else 3.5), p


def volume(nom, x):
    if nom in FINISHERS:
        return min(o.volume_finisher(x), VOL_MAX)
    if "Kill" in nom:
        return VOL_KILL
    cible, fen = JEU[nom]
    return float(np.round(o.lin(cible - (FICHIER.get(nom[:-2]) or o.sonie_max(x, fen))), 2))


# ============================================================ CONTRÔLES ET SONS.md
def duree_bouffee(x, seuil=-20):
    """Combien de temps une bouffée couvre quelque chose : l'enveloppe (8 ms, 150 Hz à 5 kHz) au-dessus de seuil dB sous son sommet."""
    e = np.sqrt(o.lisse(o.bande(x, 150, 5000, .2) ** 2, 0.008))
    return float(np.count_nonzero(e > e.max() * o.lin(seuil))) / o.SR


def mesurer_sifflet(nom, x):
    """Le sifflet n'a pas d'attaque nette (la vapeur vient avant la note) : on donne l'instant où sa note de 740 Hz passe 6 dB sous son plein."""
    t = INSTANTS[nom]["SIFFLET"]
    e = np.sqrt(o.lisse(o.bande(x, 725, 755, .02) ** 2, 0.010))
    a, b = o.N(t - 0.03), o.N(t + 0.35)
    m = e[a:b].max()
    return t, (a + int(np.argmax(e[a:b] > m * o.lin(-6)))) / o.SR


def tableau_pas():
    """Rien ne couvre les pas : la plus longue durée d'affilée où le son dépasse -40 dBFS (en jeu) dans la bande des pas."""
    seules = []                                                             # chaque bouffée des kills, refaite seule : elle aussi sous 0,20 s
    for k in range(1, 6):
        ts = INSTANTS["LT_Kill_%d" % k]["tchouf"]
        for i in range(len(ts)):
            der = i == len(ts) - 1
            seules.append(duree_bouffee(bouffee(800 + 20 * k + i, VOIX[i], 0.18 if der else 0.13, 0.75 + 0.09 * i, 0.12, 1.25 if der else 0.85, 1.7), -30))
    L = ["Bouffées des `LT_Kill`, une par une : de %.3f à %.3f s (30 dB sous leur sommet)." % (min(seules), max(seules)), "",
         "| Fichier | Bouffée (20 dB sous le sommet) | Bouffée (30 dB) | Plus longue présence d'affilée au-dessus de -40 dBFS, 150 Hz à 2 kHz |", "|---|---|---|---|"]
    for nom in ("LT_Tchouf_1", "LT_Tchouf_2", "LT_Tchouf_3", "LT_Inspect", "LT_Sortie"):
        x = o.lire(os.path.join(ICI, nom + ".wav"))
        y = x * volume(nom, x)
        e = np.sqrt(o.lisse(o.bande(y, 150, 2000, .2) ** 2, 0.008)) > o.lin(-40)
        b = np.flatnonzero(np.diff(np.concatenate([[0], e.astype(int), [0]])))
        m = max((b[1::2] - b[::2]), default=0) / o.SR
        t = "Tchouf" in nom
        L.append("| `%s` | %s | %s | %.3f s |" % (nom, "%.3f s" % duree_bouffee(x) if t else "", "%.3f s" % duree_bouffee(x, -30) if t else "", m))
    return L


def melange():
    k = o.lire(o.KILL_COMMUN) * o.KILL_VOLUME * o.REGLAGE
    L = ["| Mélange réel (réglage 0,8) | Crête du kill seul | Crête de la somme | Sonie kill (400 ms) | Sonie signature | Écart | La dernière bouffée ressort de (250 Hz à 1,2 kHz) | Le kill garde (choc / anneau) |",
         "|---|---|---|---|---|---|---|---|"]
    S = {}
    for n in range(1, 6):
        nom = "LT_Kill_%d" % n
        s = S[n] = o.lire(os.path.join(ICI, nom + ".wav")) * VOL_KILL * o.REGLAGE
        t = INSTANTS[nom]["tchouf"][-1]
        L.append("| kill commun + `%s` | %.2f | %.2f | %.1f | %.1f | %.1f dB | %.0f dB | %.0f / %.0f dB |" % (
            nom, o.db(abs(k).max()), o.db(abs(o.additionner(k, s)).max()), o.sonie_max(k, .4), o.sonie_max(s, .4), o.sonie_max(s, .4) - o.sonie_max(k, .4),
            o.niveau(s, t, t + .05, 250, 1200) - o.niveau(k, t, t + .05, 250, 1200), o.niveau(k, .04, .10, 30, 1e4) - o.niveau(s, .04, .10, 30, 1e4),
            o.niveau(k, .06, .5, 2540, 2740) - o.niveau(s, .06, .5, 2540, 2740)))
    t = INSTANTS["LT_Kill_5"]["SIFFLET"]
    tout = ["Le sifflet de `LT_Kill_5` (0,55 à 0,75 s, bande 560 à 780 Hz) : %.0f dB au-dessus du kill commun, %.0f dB sous la dernière bouffée." % (
        o.niveau(S[5], .55, .75, 560, 780) - o.niveau(k, .55, .75, 560, 780), o.niveau(S[5], .375, .42, 200, 4000) - o.niveau(S[5], .55, .75, 200, 4000))]
    c = o.CLASSIC[3]
    for nom, n in (("LT_AllAboard", 4), ("LT_EndOfLine", 5)):
        x = o.lire(os.path.join(ICI, nom + ".wav"))
        f = x * volume(nom, x)
        s = o.additionner(k, S[n], f * o.REGLAGE)
        tout.append("Kill commun + `LT_Kill_%d` + `%s` (réglage 0,8) : crête %.2f dBFS (kill commun seul : %.2f) ; après 0,30 s, %.2f dBFS. Contre le finisher commun (réglage à 1) : "
                    "sonie 400 ms %.1f contre %.1f, sonie 100 ms %.1f contre %.1f." % (n, nom, o.db(abs(s).max()), o.db(abs(k).max()), o.db(abs(s[o.N(.3):]).max()), o.sonie_max(f, .4), c[3], o.sonie_max(f), c[2]))
    return L, tout


def ecrire_md():
    noms = list(SONS)
    T, D, pa, ps, hasard = o.tableau(noms, ICI, TABLE, volume, JEU)
    M, tout = melange()
    lu = {n: o.lire(os.path.join(ICI, n + ".wav")) for n in noms}
    L = ["# Sons du LAST TRAIN", ""] + o.ENTETE + ["", "## Niveaux", ""] + T \
        + ["", "Quand les lancer : tout à 0,000 s du geste (ou du finisher), sauf `LT_Swish_1` à 0,187 s du coup 1, `LT_Swish_2` à 0,189 s du coup 2, et `LT_Tchouf_1` à `_3`"
           " (au hasard) à l'instant où la bouffée sort : 0,560 s au retour du coup 2, 0,400 s dans l'attente B. `LT_Kill_1` à `_5` en même temps que le kill commun, rang = kills de la série (5 et plus : le 5).",
           "`LT_Tchouf` dans une attente : volume x 0,6.",
           "", "Acuité (1 = rond, 3 = perçant ; coup du Classic 2,36, sortie du Classic 3,69) : " + " ; ".join("`%s` %.2f" % (n, o.acuite(lu[n] * volume(n, lu[n]))) for n in noms),
           "", "## Référence : le Classic", ""] + o.tableau_classic() \
        + ["", "## Équité des coups dans l'air", ""] + o.tableau_swishs(("LT_Swish_1", "LT_Swish_2"), ICI, volume) \
        + ["", "Centre du spectre : `LT_Swish_1` %.0f Hz, `LT_Swish_2` %.0f Hz (corps, sous 3 kHz : %.0f et %.0f Hz). Classic : 3316 Hz (corps 814 Hz) : les nôtres sont plus graves, pas plus forts." % (
            o.centre(lu["LT_Swish_1"]), o.centre(lu["LT_Swish_2"]), o.centre(o.bande(lu["LT_Swish_1"], None, 3000, .05)), o.centre(o.bande(lu["LT_Swish_2"], None, 3000, .05)))] \
        + ["", "## La vapeur ne couvre pas les pas", ""] + tableau_pas() \
        + ["", "## Kill et finishers : la somme des fichiers", ""] + M + [""] + tout \
        + ["", "## Instants", "", "Pire écart : attaque %.0f ms (%s), sommet de souffle %.0f ms (%s). Un instant tiré au hasard tomberait juste (à 5 ms) %.0f fois sur 100." % (*pa, *ps, hasard), ""] \
        + o.comparer_contacts(CONTACTS, INSTANTS) \
        + ["`%s` : sifflet lancé à %.3f s (la vapeur d'abord), la note est là (6 dB sous son plein) à %.3f s." % (n, *mesurer_sifflet(n, lu[n])) for n in ("LT_Kill_5", "LT_EndOfLine")] \
        + ["Non mesurés à part : la bouffée de `LT_Sortie` (0,380 s, 20 ms après le choc qui la couvre), les rails et le passage du train (ils gonflent, ils n'attaquent pas), et quatre traverses couvertes : celle de 0,475 s (la lame passe) et les trois d'après 0,70 s (le sifflet)."] + [""] + D + [""]
    open(os.path.join(ICI, "SONS.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L))
    print("SONS.md : pire attaque %.0f ms (%s), pire sommet %.0f ms (%s)" % (*pa, *ps))
    print("\n".join(o.comparer_contacts(CONTACTS, INSTANTS) + tableau_pas() + M + tout))


# PASSAGE est une durée (le train gonfle, il n'attaque pas) et les rails montent de rien : pas d'attaque à chercher
# le sifflet arrive en soufflant : on mesure son départ à part (mesurer_sifflet) ; la bouffée de la sortie part 20 ms après le CHOC, qui la couvre
TABLE = {n: {k: v for k, v in I.items() if k not in ("PASSAGE", "rails", "SIFFLET") and (n, k) != ("LT_Sortie", "bouffee")} for n, I in INSTANTS.items()}
TABLE["LT_EndOfLine"]["traverses"] = tuple(t for t in INSTANTS["LT_EndOfLine"]["traverses"] if t < INSTANTS["LT_EndOfLine"]["SIFFLET"] and t != 0.475)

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
