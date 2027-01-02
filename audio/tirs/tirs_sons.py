# -*- coding: utf-8 -*-
"""
SIX SHOTS : un tir par revolver (docs/skins_v2/CONTRAT_TIRS.md). Tout est synthétisé ici, rien n'est enregistré ni repris.

    PY="C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
    "$PY" -I -B audio/tirs/tirs_sons.py                 # les 44, en parallèle (moins d'une minute)
    "$PY" -I -B audio/tirs/tirs_sons.py Ronin Gaia      # un ou plusieurs
    "$PY" -I -B audio/tirs/mesures.py                   # contrôle du contrat, distances, images

Sortie : Tir_<Id>.wav (44,1 kHz, 16 bits, mono) et Tir_<Id>.png (forme d'onde, zoom de l'attaque, spectrogramme).
moteur.py : la physique du coup de feu. Ici : une fonction par skin, qui pose des couches dans une Piste (instant s, niveau dB PERÇU).

Le jeu joue au même instant une vraie détonation (-5 dB) et souvent une vraie matière (-7 dB) : ces fichiers poussent donc ce que les
enregistrements n'ont pas (hauteur, résonances, mécanique, évolution, rythme), sur une attaque et un grave à eux.
"""
import os
import sys
import time
import wave
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from moteur import *  # noqa: E402,F401,F403
from moteur import SR, N, ICI  # noqa: E402

TIRS = {}


def tir(rarete):
    def deco(f):
        TIRS[f.__name__] = (rarete, f)
        return f
    return deco


# ------------------------------------------------------------------ COMMON : de vraies armes, aucune magie
@tir("COMMON")
def Service():
    """9 mm de service : net, clair, droit. Une petite onde, un claquement propre, l'acier bleui qui répond à peine, un mur à 5 m."""
    r = alea(11, 1)
    p = Piste(0.52)
    p.vise = (30, 42)
    p(onde(0.00050, rebond=-0.35), 0, -1, "onde")
    p(claque(r, 0.0030, 1500, 9000), 0, -2, "claquement")
    p(gaz(r, 0.34, [(80, -8), (220, -4), (700, 0), (1800, 1), (4000, -1), (8000, -8)], [(80, .045), (500, .026), (2000, .019), (7000, .012)], queue=(.22, 3.2), clair=2), 0, 1, "gaz")
    p(masse(215, 104, .010, .032), 0, -1, "corps")
    p(modes([(1108, .034, .7), (1563, .030, 1), (2187, .024, .9), (2871, .017, .6), (3694, .010, .4)], 0.16, r), 0.0006, -8, "acier bleui")
    p(modes([(2890, .006, 1), (4130, .004, .7)], 0.03, r), 0.071, -15, "index du barillet")
    return p.sur(lambda x, r: piece(x, r, [(29, -8, 3600), (47, -12, 2400), (88, -17, 1500)], -15, ((100, .06), (1000, .065), (6000, .035)), lo=300))


@tir("COMMON")
def Frontier():
    """Gros calibre à poudre noire : ça pousse plus que ça claque. Un grave lent et rond, les grains qui finissent de brûler, la fumée, la vallée qui rend le coup."""
    r = alea(12, 1)
    p = Piste(0.92)
    p.vise = (48, 16)
    p(onde(0.0030, montee=.00016, rebond=-0.25), 0, 1, "onde longue")
    p(claque(r, 0.0030, 500, 3800), 0, -5, "claquement gras")
    p(gaz(r, 0.50, [(60, -3), (140, 1), (350, 1), (800, -1), (1800, -5), (4500, -14)], [(60, .075), (300, .034), (1500, .020), (4000, .012)], [(60, .0005), (3000, .0015)], grain=1.5), 0, 0, "poudre noire")
    p(masse(132, 50, .034, .075, sat=2.8), 0, 1, "poussée")
    x = poisson(r, .34, 1100 * np.exp(-T(.34) / .075), 1.8)
    p(resonne(x, [(640, .0030, .8), (1150, .0020, 1), (2100, .0012, .9), (3600, .0007, .6)]), .002, -2, "grains qui brûlent")
    t = T(0.62)
    f = courbe(t, [(0, 900), (0.12, 620), (0.62, 260)])
    e = (1 - np.exp(-(t / .030) ** 2)) * np.exp(-t / .105)
    p(bruit_q(r, 0.62, f, 1.3) * e * (1 + 0.55 * lent(r, len(t), 16, 4)).clip(0.05), 0.012, -8, "fumée qui roule")
    p(modes([(236, .060, 1), (388, .045, .8), (611, .030, .5)], 0.25, r, contact=.0006), 0.001, -10, "noyer et laiton")
    return p.sur(lambda x, r: piece(x, r, [(141, -4, 1100), (236, -9, 750), (342, -15, 480)], -22, ((80, .10), (600, .08), (3000, .03)), lo=160, hi=1800, pre=0.020))


@tir("COMMON")
def Marshal():
    """.38 de shérif : sec, mat, boisé. La crosse de noyer encaisse : on entend du bois dur, pas de l'acier, dans une pièce en planches."""
    r = alea(13, 1)
    p = Piste(0.47)
    p.vise = (30, 28)
    p.sonie = -14.6
    p.creux = 1.0
    p(onde(0.00065), 0, 0, "onde")
    p(claque(r, 0.0022, 900, 5200), 0, -3, "claquement mat")
    p(gaz(r, 0.20, [(90, -6), (300, 0), (900, 0), (2200, -3), (5000, -12)], [(90, .034), (500, .018), (2000, .012)], queue=(.15, 3)), 0, -1, "gaz court")
    p(detente(r, 900, 0.014), 0, 1, "gaz")
    p(masse(168, 122, .012, .027), 0, -1, "corps court")
    noyer = [(352, .034, .8), (548, .030, 1), (873, .024, 1), (1290, .017, .9), (1815, .011, .6), (2610, .007, .4)]
    p(modes(noyer, 0.20, r, contact=.00030, jumeau=.25, ecart=.011), 0.0003, 2, "noyer")
    p(modes(noyer, 0.14, r, contact=.0004, jumeau=.25, ecart=.011, h=1.21, dec=.7), 0.037, -7, "la crosse dans la paume")
    return p.sur(lambda x, r: piece(x, r, [(6.5, -9, 2600), (11.5, -11, 2100), (17, -13, 1700), (24, -16, 1400)], -17, ((100, .03), (400, .05), (1000, .045), (6000, .015)), lo=280, hi=2600, pre=.006))


@tir("COMMON")
def Ironclad():
    """Un bloc d'acier de deux kilos : CLANG, c'est le bloc entier qui sonne et bat, puis un second contact à 47 ms."""
    r = alea(14, 1)
    p = Piste(0.78)
    p.vise = (32, 34)
    p(onde(0.0013, rebond=-0.3), 0, -1, "onde")
    p(claque(r, 0.0020, 900, 6000), 0, -4, "claquement")
    p(gaz(r, 0.26, [(70, -3), (200, 0), (600, 0), (1600, -4), (4000, -10), (8000, -20)], [(70, .06), (400, .030), (2000, .014), (6000, .008)], clair=2.5), 0, -2, "gaz")
    p(detente(r, 1500, .012), 0, 0, "gaz")
    p(masse(128, 60, .020, .060, sat=2.0), 0, 0, "corps")
    bloc = [(286, .20, .8), (431, .19, .9), (667, .17, 1), (918, .14, .9), (1287, .105, .75), (1744, .075, .55), (2395, .046, .36), (3180, .026, .22)]
    p(modes(bloc, 0.70, r, contact=.00025, jumeau=.95, ecart=.022, dec=.85), 0.0004, 1, "le bloc sonne")
    clac = [(1180, .020, .8), (1735, .018, 1), (2610, .013, .9), (3720, .008, .5)]
    p(modes(clac, .12, r, contact=.00012, jumeau=.5, ecart=.013), 0.0004, 1, "acier sur acier")
    p(modes(bloc, 0.30, r, contact=.0003, jumeau=.6, dec=.35, h=1.06), 0.047, -2, "deuxième contact")
    p(modes(clac, .12, r, contact=.00012, jumeau=.5, ecart=.013, h=1.07), 0.047, 0, "deuxième contact")
    return p.sur(lambda x, r: piece(x, r, [(44, -16, 1800), (71, -19, 1200)], -18, ((100, .08), (1000, .07), (6000, .03))))


@tir("COMMON")
def Tactical():
    """Compensateur : le souffle est coupé net à 40 ms. Il ne reste que la mécanique, très lisible : clac (la culasse recule), CLAC (elle ferme)."""
    r = alea(15, 1)
    p = Piste(0.46)
    p.vise = (34, 35)
    p(filtre(onde(0.0011, montee=.00012), None, 3200, 2), 0, -2, "onde étouffée")
    t = T(0.060)
    g = gaz(r, 0.060, [(90, -4), (250, 0), (800, 2), (1700, 0), (3500, -9), (7000, -24)], [(90, .05), (600, .022), (3000, .010)]) * np.clip((0.041 - t) / 0.006, 0, 1)
    p(g, 0, 1, "souffle coupé")
    p(masse(176, 92, .009, .020, sat=1.3), 0, 0, "corps")
    p(bruit_q(r, 0.05, courbe(T(.05), [(0, 1500), (.05, 700)]), 1.6) * np.exp(-T(.05) / .012), 0.006, -6, "évents")
    cul = [(742, .018, .6), (1291, .022, 1), (1987, .017, .9), (2764, .010, .6), (3941, .006, .4)]
    for i, (t0, db, h) in enumerate(((0.056, -6, 1.07), (0.097, -3, 0.93))):
        p(claque(r, 0.0006, 1400, 7000, 0.008), t0, db - 9, "contact")
        p(modes(cul, 0.14, r, h=h, contact=.00016), t0, db, "culasse")
        p(masse(240 * h, 130 * h, .006, .012, sat=0), t0, db - 5, "masse de la culasse")
    return p.sur(lambda x, r: piece(x, r, [(12, -17, 2000)], -24, ((100, .03), (1000, .03), (6000, .02)), lo=300))


# ------------------------------------------------------------------ UNCOMMON : une matière par arme
@tir("UNCOMMON")
def Sovereign():
    """Bronze royal : un grand bronze frappé (octave et quinte, presque juste), dont les aigus fleurissent juste APRÈS le coup, comme une gerbe d'or."""
    r = alea(21, 1)
    p = Piste(0.82)
    p.vise = (26, 26)
    p(onde(0.0011, rebond=-0.3), 0, 0, "onde")
    p(claque(r, .0020, 1000, 6000), 0, -6, "claquement")
    p(gaz(r, 0.16, [(80, -4), (250, 0), (900, 0), (2500, -4), (6000, -14)], [(80, .05), (500, .018), (3000, .010)], clair=2.5), 0, -4, "gaz")
    p(masse(147, 65, .018, .052, sat=2.0), 0, 0, "corps")
    bas = [(98, .16, .4), (196.5, .19, .7), (295, .18, .8), (393, .17, .8), (495, .14, .7), (661, .12, .8), (789, .10, .7)]
    or_ = [(996, .105, .9), (1185, .10, 1), (1332, .09, .9), (1583, .08, 1), (1689, .075, .8), (1987, .065, .9), (2130, .06, .8), (2510, .050, .7), (2760, .045, .6), (3330, .034, .5), (4020, .024, .35)]
    p(modes(bas, 0.78, r, contact=.0007, jumeau=.7, ecart=.0055, tire=.003), 0, 1, "bronze")
    p(modes(or_, 0.60, r, contact=.0005, jumeau=.9, ecart=.007, monte=.017, tire=.004), 0.002, 2, "gerbe d'or")
    p(modes([(1180, .010, 1), (1890, .007, .7)], 0.05, r), 0, -9, "le battant")
    return p.sur(lambda x, r: piece(x, r, [(38, -15, 2600), (66, -18, 1800)], -16, ((100, .09), (1000, .09), (6000, .04)), lo=300))


@tir("UNCOMMON")
def Glacier():
    """La banquise se fend : quatre fissures en 86 ms, chacune une chute très rapide (dans la glace, les aigus arrivent avant les graves), et la plaque gronde en s'affaissant."""
    r = alea(22, 1)
    p = Piste(0.66)
    p.vise = (28, 42)
    p(onde(0.00050), 0, -3, "onde")
    p(claque(r, 0.0016, 2000, 9000), 0, -3, "claquement froid")
    for i, (t0, db, fh, tc) in enumerate(((0.0, 2, 5600, .0085), (0.0190, 0, 7400, .0060), (0.0480, 1, 4300, .0110), (0.0860, -3, 6200, .0070))):
        p(chirp_glace(r, fh, 210, tc, .017 - .002 * i), t0, db, "fissure")
    p(detente(r, 2800, 0.010), 0, -3, "gaz")
    p(masse(118, 76, .020, .055, sat=1.3), 0, 1, "la banquise")
    p(modes([(171, .15, .7), (243, .13, 1), (377, .10, .8), (592, .06, .5)], 0.5, r, contact=.0012, glisse=.45, tg=.07), 0.002, 1, "la plaque gronde")
    ec = tirage(r, 16, 0.045, 0.33, lambda u: np.exp(-3.2 * u))
    p(grains(0.5, ec, lambda i, t0: modes([(r.uniform(1500, 2300), .010, 1), (r.uniform(3200, 4600), .005, .6)], .04, r) * r.uniform(.2, 1) * np.exp(-t0 / .13)), 0, -9, "givre")
    return p.sur(lambda x, r: piece(x, r, [(61, -13, 2800), (102, -19, 1900)], -19, ((100, .07), (1000, .08), (6000, .03))))


@tir("UNCOMMON")
def Venom():
    """Une valve s'ouvre, un jet épais gicle en crachotant (il bat à 34 Hz), des bulles visqueuses crèvent derrière, l'acide ronge."""
    r = alea(23, 1)
    p = Piste(0.70)
    p.vise = (26, 30)
    p(onde(0.0009, montee=.00009), 0, -3, "onde")
    p(modes([(720, .008, 1), (1340, .006, .8), (2450, .004, .5)], 0.04, r), 0, -6, "valve")
    t = T(0.34)
    f = courbe(t, [(0, 620), (0.055, 1750), (0.34, 820)])
    bat = 0.62 + 0.38 * np.sign(np.sin(2 * np.pi * np.cumsum(courbe(t, [(0, 46), (.34, 24)])) / SR)) * np.clip(t / .02, 0, 1)
    bat = np.convolve(bat, np.hanning(N(.004)) / np.hanning(N(.004)).sum(), "same")
    p(bruit_q(r, 0.34, f, 1.5, poids2=.25) * bat * np.exp(-t / .085) * (1 - np.exp(-t / .0015)), 0, 1, "jet épais")
    p(masse(138, 66, .022, .048), 0, 1, "corps")
    bl = tirage(r, 17, 0.030, 0.40, lambda u: np.exp(-2.2 * u))
    p(grains(0.62, bl, lambda i, t0: bulle(r.uniform(190, 560), r, .55) * r.uniform(.35, 1) * np.exp(-t0 / .20)), 0, 0, "bulles visqueuses")
    x = poisson(r, 0.45, 1500 * np.exp(-T(.45) / .12))
    p(filtre(x, 2600, 6500, 1), 0.02, -14, "l'acide ronge")
    return p.sur(lambda x, r: piece(x, r, [(14, -15, 1600)], -20, ((100, .05), (1000, .05), (6000, .02)), hi=3500))


@tir("UNCOMMON")
def Solaris():
    """Un souffle de four : la porte s'ouvre (le souffle monte de 320 à 2700 Hz en 85 ms, puis retombe), lisse et chaud, et l'air tremble ensuite à 13 Hz."""
    r = alea(24, 1)
    p = Piste(0.78)
    p.vise = (32, 34)
    p(onde(0.0022, montee=.00012), 0, 1, "onde")
    p(claque(r, 0.0022, 700, 4000), 0, -6, "claquement")
    d = 0.60
    t = T(d)
    trem = 1 + 0.62 * np.sin(2 * np.pi * 13 * t - 1.1) * np.clip((t - .075) / .05, 0, 1)
    e = (1 - np.exp(-(t / .012) ** 1.3)) * np.exp(-np.maximum(t - .05, 0) / .115)
    f = courbe(t, [(0, 320), (.085, 2700), (.24, 1500), (d, 520)])
    p(bruit_q(r, d, f, 1.7, poids2=.20) * e * trem, 0, 3, "la porte du four")
    p(gaz(r, d, [(60, -1), (150, 1), (400, 0), (900, -6), (1800, -14)], [(60, .10), (400, .085), (1200, .05)], [(60, .002), (200, .006), (600, .018)], grain=1.0) * trem, 0, -8, "souffle grave")
    p(detente(r, 750, 0.020), 0, 1, "gaz")
    p(masse(104, 68, .030, .070, sat=2.2), 0, 1, "chaleur")
    p(modes([(447, .09, .9), (612, .08, 1), (853, .07, .9), (1190, .06, .8), (1640, .045, .6), (2290, .03, .4)], 0.45, r, contact=.002, ecart=.02, jumeau=.95, monte=.025), 0.004, -7, "cuivre chaud")
    return p.sur(lambda x, r: piece(x, r, [(52, -18, 1500)], -20, ((100, .07), (1000, .07), (4000, .02)), lo=250, hi=2600))


@tir("UNCOMMON")
def Crimsonite():
    """Un gros cristal sous tension qui éclate : trois ruptures (0, 34, 74 ms), et des morceaux de plus en plus petits, donc de plus en plus aigus, accordés entre eux."""
    r = alea(25, 1)
    p = Piste(0.66)
    p.vise = (24, 38)
    p(onde(0.00070), 0, -2, "onde")
    p(claque(r, 0.0018, 1000, 6000), 0, -4, "claquement")
    p(detente(r, 1500, 0.014), 0, 0, "gaz")
    p(masse(184, 80, .014, .038), 0, 0, "corps")
    cri = [(1.0, 1), (1.63, .8), (2.42, .55), (3.18, .3)]

    def eclat(f, ta, a):
        return a * modes([(f * k, ta / k ** .7, w) for k, w in cri], min(.35, ta * 6), r, contact=.00012, fmax=5200)
    for t0, f, ta, db in ((0.0, 412, .034, 1), (0.034, 585, .030, 1), (0.074, 830, .028, 0)):
        p(eclat(f, ta, 1), t0, db, "rupture")
        p(claque(r, 0.0009, 1200, 5500, .012), t0, db - 10, "rupture sèche")
    ec = tirage(r, 22, 0.055, 0.36, lambda u: np.exp(-2.6 * u))
    p(grains(0.6, ec, lambda i, t0: eclat(700 * 2 ** (1.55 * (t0 - .05) / .31) * r.choice([1, 1.19, 1.5]), .024, r.uniform(.3, 1) * np.exp(-t0 / .15))), 0, 0, "morceaux qui montent")
    return p.sur(lambda x, r: piece(x, r, [(23, -16, 3000)], -19, ((100, .06), (1000, .07), (6000, .03))))


@tir("UNCOMMON")
def Sakura():
    """Deux planchettes de cerisier claquent, une corde de soie part avec elles (son frisé, court), la peau résonne ; un souffle de pétales."""
    r = alea(26, 1)
    p = Piste(0.68)
    p.vise = (28, 32)
    p(onde(0.00055), 0, -4, "onde")
    p(modes([(905, .019, .8), (1480, .015, 1), (2290, .010, .8), (3350, .006, .5)], 0.14, r, contact=.00012, jumeau=.3, ecart=.008), 0, 0, "cerisier")
    p(corde(196.0, 0.55, .15, r, pos=.11, clair=1.15, tend=.022, plectre=.3, frise=.35), 0.0006, 1, "corde de soie")
    p(corde(293.7, 0.45, .11, r, pos=.14, clair=1.05, tend=.016, plectre=.2, frise=.25), 0.0125, -5, "corde de soie")
    p(modes([(168, .045, 1), (262, .032, .8), (391, .020, .5)], 0.25, r, contact=.0009, glisse=.10, tg=.02), 0, -2, "la peau")
    p(masse(162, 96, .012, .034), 0, 0, "corps")
    p(gaz(r, 0.09, [(150, -4), (600, 0), (2000, -2), (5000, -10)], [(150, .025), (1000, .010), (5000, .005)], clair=2.5), 0, -6, "gaz")
    ec = tirage(r, 9, 0.07, 0.34)
    p(grains(0.5, ec, lambda i, t0: bruit_q(r, .05, r.uniform(1900, 3000), 1.6) * np.hanning(N(.05)) * r.uniform(.4, 1)), 0, -17, "pétales")
    return p.sur(lambda x, r: piece(x, r, [(17, -15, 2500), (29, -19, 1800)], -19, ((100, .06), (1000, .06), (6000, .03))))


@tir("UNCOMMON")
def Cobalt():
    """Deux tubes d'acier bleui, frappés l'un après l'autre : tchling, puis le plus grave répond. Le cuivre les fait battre."""
    r = alea(27, 1)
    p = Piste(0.74)
    p.vise = (22, 38)
    p(onde(0.00048, rebond=-0.3), 0, -3, "onde")
    p(claque(r, 0.0014, 1500, 8000), 0, -4, "claquement")
    p(gaz(r, 0.14, [(90, -4), (300, 0), (1200, 0), (3000, -3), (7000, -12)], [(90, .035), (600, .014), (3000, .008)], clair=2.5), 0, -4, "gaz")
    p(masse(166, 84, .012, .034), 0, 0, "corps")
    tube = [(1.0, .24, .9), (2.756, .15, 1), (5.404, .055, .5), (8.933, .018, .25)]
    p(modes([(512 * k, ta, a) for k, ta, a in tube], 0.66, r, contact=.00014, jumeau=.85, ecart=.012, fmax=5200), 0.0004, 1, "tube bleu")
    p(modes([(384 * k, ta * 1.1, a) for k, ta, a in tube], 0.60, r, contact=.00022, jumeau=.85, ecart=.014, fmax=5200), 0.056, 0, "tube de cuivre")
    return p.sur(lambda x, r: piece(x, r, [(27, -17, 2600)], -20, ((100, .06), (1000, .06), (6000, .03))))


@tir("UNCOMMON")
def Viper():
    """Un fouet : deux ondes minuscules qui claquent plus haut que tout le monde, puis la sonnette du serpent, sèche, qui ralentit."""
    r = alea(28, 1)
    p = Piste(0.64)
    p.vise = (28, 48)
    p.sonie = -14.6
    p(onde(0.00022, montee=.00003), 0, -2, "fouet")
    p(onde(0.00030, montee=.00003), 0.0042, -6, "retour du fouet")
    p(claque(r, 0.0010, 2200, 11000, brut=1.7), 0, 1, "déchirure")
    p(gaz(r, 0.08, [(120, -4), (400, 0), (1500, -1), (4000, 0), (9000, -7)], [(120, .025), (800, .008), (4000, .004)], clair=2.5), 0, -5, "gaz")
    p(detente(r, 2600, 0.011), 0, 1, "gaz")
    p(masse(205, 78, .014, .032), 0, 1, "corps")
    tt, k = [], 0.052
    while k < 0.40:
        tt.append(k)
        k += 1 / (64 - 78 * (k - .05))
    graine = [(1480, .0042, .9), (2210, .0034, 1), (3380, .0022, .6)]
    p(filtre(grains(0.5, tt, lambda i, t0: modes(graine, .030, r, h=r.uniform(.93, 1.08), contact=.0004, jumeau=.4, ecart=.02) * np.sin(np.pi * np.clip((t0 - .035) / .40, 0, 1)) ** .8 * np.exp(-t0 / .30) * r.uniform(.75, 1)), 900), 0, -3, "sonnette")
    return p.sur(lambda x, r: piece(x, r, [(11, -15, 4000)], -24, ((100, .03), (1000, .035), (6000, .02)), lo=400))


@tir("UNCOMMON")
def Nebula():
    """Le vide : pas de claquement sec, une poussée ronde et longue, et un souffle qui enfle à 150 ms et dont la couleur glisse vers le bas, comme un astre qui passe."""
    r = alea(29, 1)
    d = 0.70
    p = Piste(0.86)
    p.vise = (42, 16)
    p.coup = 2.8
    p(filtre(onde(0.0024, montee=.00012), None, 2600, 1), 0, 1, "onde ronde")
    t = T(d)
    b = gaz(r, d, [(120, -8), (350, -2), (900, 0), (2200, 0), (5000, -8)], [(120, .08), (700, .10), (2500, .085), (5000, .05)], [(120, .002), (900, .008), (4000, .020)], grain=1.0)
    ret = courbe(t, [(0, .00062), (.10, .00115), (.34, .0030), (d, .0052)])
    b = peigne(b, ret, .88)
    b = b + .5 * peigne(b, ret * 1.34, .55)
    p(b * (.30 + np.exp(-0.5 * ((t - .15) / .070) ** 2) * 2.0), 0, -1, "souffle en phase")
    s = sum(a * bruit_q(r, d, courbe(t, [(0, f0), (.34, f0 * .46), (d, f0 * .25)]), 6) for f0, a in ((3000, .8), (1500, 1), (750, .8)))
    p(s * np.exp(-0.5 * ((t - .15) / .085) ** 2), 0, 3, "l'astre qui passe")
    p(detente(r, 620, 0.022), 0, 2, "gaz")
    p(masse(88, 43, .060, .095, sat=2.8), 0, 2, "poussée longue")
    g = courbe(t, [(0, 1.0), (d, .72)])
    y = sum(a * np.sin(2 * np.pi * np.cumsum(f * g * (1 + .003 * np.sin(2 * np.pi * (4 + k) * t))) / SR + k) for k, (f, a) in enumerate(((349, 1), (353, 1), (523, .7), (529, .7), (784, .4), (1046, .2))))
    p(y * (1 - np.exp(-(t / .05) ** 2)) * np.exp(-t / .16), 0, -9, "nappe qui descend")
    return p.sur(lambda x, r: piece(x, r, [], -14, ((100, .09), (1000, .13), (5000, .06)), pre=0.03, lo=350, hi=4000))


@tir("UNCOMMON")
def Aegis():
    """Un bouclier de bronze encaisse le coup : plaque large, hauteur qui s'affaisse, le bord qui vibre, puis la balle qui glisse dessus."""
    r = alea(30, 1)
    p = Piste(0.66)
    p.vise = (34, 26)
    p.sonie = -14.6
    p(onde(0.0012, rebond=-0.3), 0, -1, "onde")
    p(claque(r, 0.0013, 900, 5000), 0, -9, "contact")
    p(detente(r, 700, 0.017), 0, 2, "gaz")
    p(masse(126, 68, .018, .050, sat=1.8), 0, 1, "corps")
    pl = [(136, .13, .9), (283, .17, 1), (451, .15, 1), (560, .11, .8), (679, .10, .8), (812, .05, .7), (1003, .042, .6), (1195, .034, .5), (1560, .024, .4), (2040, .015, .3)]
    p(modes(pl, 0.5, r, contact=.0006, jumeau=.6, ecart=.016, glisse=.24, tg=.045), 0, 2, "plaque qui s'affaisse")
    p(modes(pl[2:], 0.25, r, contact=.0003, jumeau=.6, ecart=.02, dec=.55, h=1.24), 0.036, -5, "le bord répond")
    t = T(0.24)
    p(bruit_q(r, 0.24, courbe(t, [(0, 2700), (.24, 1150)]), 3.5, grain=1.5) * np.sin(np.pi * np.clip(t / .24, 0, 1)) ** .6 * np.exp(-t / .10), 0.022, -6, "la balle glisse")
    return p.sur(lambda x, r: piece(x, r, [(20, -15, 1600)], -19, ((100, .07), (1000, .06), (6000, .02))))


# ------------------------------------------------------------------ RARE : un mouvement dans chaque tir
@tir("RARE")
def Valkyrie():
    """L'aile d'acier s'ouvre : six plumes claquent en éventail, de plus en plus aiguës, et fendent l'air (le souffle passe devant vous et s'en va)."""
    r = alea(31, 1)
    p = Piste(0.76)
    p.vise = (20, 38)
    p(onde(0.00050), 0, -3, "onde")
    p(claque(r, 0.0014, 1500, 8500), 0, -4, "claquement")
    p(gaz(r, 0.12, [(90, -4), (400, 0), (1500, 0), (4000, -5)], [(90, .03), (800, .012), (4000, .006)], clair=2.5), 0, -5, "gaz")
    p(detente(r, 1700, 0.014), 0, 1, "gaz")
    p(masse(158, 74, .014, .038), 0, 1, "corps")
    for i in range(6):
        h = 2 ** (i * 2.2 / 12)
        t0 = 0.016 + 0.0155 * i - 0.0007 * i * i
        p(modes([(980 * h, .020, .9), (1610 * h, .016, 1), (2530 * h, .010, .6), (3650 * h, .006, .3)], 0.12, r, contact=.00016, ecart=.008, fmax=6500), t0, -5 + .5 * i, "plume")
    t = T(0.46)
    f = courbe(t, [(0, 420), (0.105, 1750), (0.23, 760), (0.46, 300)])
    e = np.sin(np.pi * np.clip(t / .46, 0, 1) ** .55) ** 1.5
    fl = 1 + .5 * np.sin(2 * np.pi * np.cumsum(courbe(t, [(0, 38), (.46, 13)])) / SR)
    p(bruit_q(r, 0.46, f, 1.9) * e * fl, 0.008, 1, "l'aile fend l'air")
    p(modes([(1240, .10, 1), (1866, .08, .7), (2790, .045, .4)], 0.5, r, contact=.001, ecart=.004, monte=.02), 0.095, -10, "l'acier chante")
    return p.sur(lambda x, r: piece(x, r, [(33, -17, 3000)], -18, ((100, .07), (1000, .08), (6000, .04))))


@tir("RARE")
def Tempest():
    """La foudre tombe à dix mètres : pas un coup, une déchirure (une cinquantaine d'ondes de choc en 130 ms, sèches et claires), puis le roulement, par vagues."""
    r = alea(32, 1)
    p = Piste(1.00)
    p.vise = (38, 34)
    p.coup = 3.0
    p(onde(0.0012, rebond=-0.4), 0, 1, "premier coup")
    p(claque(r, .0030, 1200, 9000), 0, -1, "claquement")
    tt = tirage(r, 54, 0.0030, 0.135, lambda u: np.exp(-.7 * u))

    def coup(i, t0):
        y = onde(r.uniform(.00012, .0007), .02, montee=.00003)
        y[:N(.006)] += .35 * r.standard_normal(N(.006)) * np.exp(-T(.006) / .0008)
        return y * r.lognormal(0, .65) * np.exp(-t0 / .085) * r.choice([1, 1, -1])
    p(filtre(grains(0.18, tt, coup), None, 6800, 2), 0, 5, "la déchirure")
    p(detente(r, 1600, 0.016), 0, 2, "gaz")
    p(masse(96, 52, .030, .070, sat=2.8), 0, 1, "sol")
    d = 0.9
    t = T(d)
    vag = sum(a * np.exp(-0.5 * ((t - c) / l) ** 2) for c, a, l in ((.075, .7, .022), (.165, 1.0, .024), (.262, .70, .028), (.37, .34, .04), (.52, .12, .07)))
    g = gaz(r, d, [(50, 0), (90, 2), (180, 2), (400, 0), (900, -4), (2000, -12)], [(50, 2), (4000, 2)], grain=1.6)
    p(filtre(g, 40, 1100, 1) * vag, 0, -1, "roulement")
    return p.sur(lambda x, r: piece(x, r, [(83, -17, 1200), (167, -20, 700)], -18, ((80, .12), (600, .09), (4000, .04)), lo=140, hi=2400, pre=.02))


@tir("RARE")
def Phantom():
    """Le son à l'envers : un coup étouffé, l'air est ravalé (il monte, il enfle), plus rien... et un claquement creux, comme une porte qui n'existe pas."""
    r = alea(33, 1)
    p = Piste(0.72)
    p.vise = (38, 20)
    p(filtre(onde(0.0012, montee=.00010), None, 2600, 1), 0, 0, "onde étouffée")
    p(gaz(r, 0.05, [(90, -3), (300, 0), (900, -2), (2500, -12)], [(90, .02), (1000, .008)]), 0, -3, "gaz étouffé")
    p(detente(r, 620, 0.012), 0, 1, "gaz")
    p(masse(142, 84, .010, .020, sat=1.4), 0, 1, "corps court")
    d1 = 0.100
    t = T(d1)
    e = np.exp((t - d1) / .030) * np.clip((d1 - t) / .0025, 0, 1)
    b = bruit_q(r, d1, courbe(t, [(0, 230), (d1, 2100)]), 1.5)
    ret = courbe(t, [(0, .0040), (d1, .0007)]) * SR
    b = b + .9 * np.interp(np.arange(len(b)) - ret, np.arange(len(b)), b, left=0)
    p(b * e, 0.020, -1, "l'air ravalé")
    ton = sum(a * np.sin(2 * np.pi * np.cumsum(courbe(t, [(0, f * .55), (d1, f)])) / SR) for f, a in ((207, 1), (311, .7), (466, .5)))
    p(ton * e, 0.020, -4, "la note ravalée")
    t2 = 0.126
    creux = [(214, .060, .9), (338, .050, 1), (637, .030, .7), (1010, .018, .4), (1490, .010, .25)]
    p(modes(creux, 0.42, r, contact=.0007, jumeau=.6, ecart=.012, glisse=-.05, tg=.05), t2, 1, "claquement creux")
    p(masse(104, 58, .020, .055, sat=1.8), t2, 0, "grave creux")
    p(claque(r, .0009, 700, 3800, .01), t2, -11, "contact")
    return p.sur(lambda x, r: piece(x, r, [], -14, ((100, .12), (1000, .11), (5000, .04)), pre=.016, lo=250, hi=2600))


@tir("RARE")
def Inferno():
    """Une boule de feu : elle s'allume, se rallume à 78 ms, et la flamme claque comme un drapeau, par bouffées au départ franc ; quelques gros pops de braise."""
    r = alea(34, 1)
    p = Piste(0.84)
    p.vise = (46, 14)
    p(onde(0.0018, montee=.00010), 0, 1, "onde")
    p(claque(r, .0020, 600, 4500), 0, -5, "claquement")
    d = 0.7
    t = T(d)
    g = gaz(r, d, [(50, -6), (110, -1), (260, 2), (600, 3), (1300, 0), (3000, -6), (6000, -16)], [(50, .10), (300, .11), (1200, .10), (3000, .07)], [(50, .002), (400, .008), (3000, .022)], grain=1.7)
    coup = .6 + .5 * np.exp(-t / .03) + 1.1 * np.exp(-0.5 * ((t - .078) / .017) ** 2) + .5 * np.exp(-0.5 * ((t - .170) / .025) ** 2)
    bat = tirage(r, 17, .012, .50)                             # la flamme claque au vent : des bouffées au départ franc
    ronfle = .10 + sum(r.uniform(.5, 1.5) * np.where(t > b, (1 - np.exp(-np.maximum(t - b, 0) / .0022)) * np.exp(-np.maximum(t - b, 0) / .017), 0) for b in bat)
    y = g * coup * ronfle
    p(sature(norm(y) * 3.2, 1.0, .35), 0, 3, "le feu ronfle")
    p(detente(r, 850, 0.018), 0, 1, "gaz")
    p(masse(114, 50, .034, .070, sat=3.0), 0, 1, "corps")
    p(masse(92, 54, .03, .040, sat=2.4, att=.006), 0.066, -3, "il se rallume")
    tt = tirage(r, 13, 0.05, 0.46, lambda u: np.exp(-1.4 * u))
    p(grains(0.65, tt[::2], lambda i, t0: (modes([(r.uniform(520, 980), .007, 1), (r.uniform(1300, 2400), .005, 1)], .05, r, contact=.0002)) * r.uniform(.25, 1) * np.exp(-t0 / .28)), 0, -1, "pops")
    return p.sur(lambda x, r: piece(x, r, [(47, -18, 1300)], -21, ((100, .07), (1000, .06), (4000, .03)), lo=220, hi=3000))


@tir("RARE")
def Chronos():
    """Le coup part, puis le temps le répète, exactement à l'heure (105 ms) : tic, tac, tic, de plus en plus loin, sur le ressort-timbre d'une pendule."""
    r = alea(35, 1)
    p = Piste(0.80)
    p.vise = (34, 36)
    p.sonie = -14.6
    p(onde(0.00060), 0, -2, "onde")
    p(claque(r, 0.0013, 1200, 7500), 0, -4, "claquement")
    p(gaz(r, 0.08, [(90, -4), (400, 0), (1500, 0), (4000, -6)], [(90, .025), (800, .009), (4000, .005)], clair=2.5), 0, -4, "gaz")
    p(detente(r, 1500, 0.014), 0, 2, "gaz")
    p(masse(152, 82, .012, .032), 0, 1, "corps")
    tic = [(1630, .0075, 1), (2440, .0060, .9), (3720, .0040, .5)]
    tac = [(1120, .0090, 1), (1790, .0070, .9), (2760, .0045, .45)]
    for i, (db, h) in enumerate(((-4, 1.0), (-7, 1.0), (-12, 1.0))):
        t0 = 0.105 * (i + 1)
        m = tac if i % 2 else tic
        p(modes(m, 0.06, r, h=h, contact=.00014), t0, db, "échappement")
        p(masse(150 - 12 * i, 88, .008, .018, sat=.8), t0, db - 3, "le coup revient")
        p(claque(r, .0006, 1200, 5000 - 1000 * i, .008), t0, db - 9, "échappement")
    gong = [(173, .22, .7), (259, .22, 1), (346, .20, .7), (487, .17, .8), (652, .13, .7), (868, .10, .6), (1125, .075, .45), (1438, .05, .3)]
    p(modes(gong, 0.75, r, contact=.0006, jumeau=.8, ecart=.007), 0.0006, -2, "ressort-timbre")
    return p.sur(lambda x, r: piece(x, r, [], -21, ((100, .07), (1000, .07), (6000, .03))))


@tir("RARE")
def Ronin():
    """Le sabre sort du fourreau avec la balle : l'acier frotte en montant, la lame se met à chanter, et l'air s'ouvre dans la coupe."""
    r = alea(36, 1)
    p = Piste(0.74)
    p.vise = (26, 40)
    p(onde(0.00080), 0, -2, "onde")
    p(modes([(620, .010, 1), (1040, .008, .8), (1760, .005, .5)], 0.05, r, contact=.0003), 0, -5, "la garde")
    p(gaz(r, 0.10, [(90, -4), (400, 0), (1400, 0), (4000, -7)], [(90, .03), (800, .011), (4000, .005)], clair=2.5), 0, -4, "gaz")
    p(detente(r, 1700, 0.014), 0, 1, "gaz")
    p(masse(140, 66, .016, .046), 0, 1, "corps")
    d = 0.105
    t = T(d)
    fr = bruit_q(r, d, courbe(t, [(0, 1050), (d, 2900)]), 3.2, grain=1.5)
    grat = 1 + .8 * np.sign(np.sin(2 * np.pi * np.cumsum(courbe(t, [(0, 260), (d, 620)])) / SR))
    p(fr * grat * (t / d) ** .5 * np.clip((d - t) / .012, 0, 1), 0.006, -1, "l'acier frotte")
    lame = [(871, .10, .5), (1395, .115, 1), (2013, .085, .9), (2710, .050, .55), (3540, .028, .3)]
    p(modes(lame, 0.5, r, contact=.0008, jumeau=.75, ecart=.0055, glisse=-.14, tg=.022, monte=.006), 0.060, 0, "la lame chante")
    t = T(0.30)
    p(bruit_q(r, 0.30, courbe(t, [(0, 950), (.08, 520), (.30, 210)]), 1.5) * np.sin(np.pi * np.clip(t / .30, 0, 1) ** .6) ** 2, 0.095, -4, "la coupe")
    return p.sur(lambda x, r: piece(x, r, [(26, -17, 3200)], -19, ((100, .07), (1000, .08), (6000, .03))))


@tir("RARE")
def Pulse():
    """Une décharge en rafale : six impulsions électriques carrées qui accélèrent (brrap), tout s'arrête net à 130 ms, un relais retombe."""
    r = alea(37, 1)
    p = Piste(0.52)
    p.vise = (36, 34)
    p.sonie = -14.6
    p(onde(0.00060), 0, -2, "onde")
    tt = [0, .0330, .0610, .0845, .1040, .1200]
    for i, t0 in enumerate(tt):
        db = 1 - 1.5 * i
        tl = T(0.032)
        f = 132 * 1.09 ** i
        car = np.tanh(4 * np.sin(2 * np.pi * f * tl)) * np.exp(-tl / .0085)
        p(filtre(car, 60, 2400, 2), t0, db + 1, "impulsion carrée")
        b = bruit_q(r, .026, 900 * 1.12 ** i, 1.1, grain=1.6) * np.exp(-T(.026) / .0055) * (1 + .8 * np.sign(np.sin(2 * np.pi * 410 * 1.09 ** i * T(.026))))
        p(b, t0, db - 2, "décharge")
        p(claque(r, .0005, 2000, 5600, .006), t0, db - 11, "contact")
    p(detente(r, 1300, 0.014), 0, 1, "gaz")
    p(masse(150, 88, .010, .026, sat=1.5), 0, 1, "corps")
    p(modes([(1370, .007, 1), (2240, .005, .8), (3300, .003, .4)], .05, r, contact=.0002), 0.168, -6, "relais")
    p(masse(190, 120, .006, .012, sat=0), 0.168, -9, "relais")
    return p.sur(lambda x, r: piece(x, r, [(8, -14, 2600)], None))


@tir("RARE")
def Eclipse():
    """La lumière s'éteint : en 50 ms le son perd tous ses aigus, et le sol tombe de trois octaves, avec toutes ses harmoniques. Après, un souffle noir."""
    r = alea(38, 1)
    p = Piste(0.96)
    p.vise = (52, 14)
    p(onde(0.0014, rebond=-.3), 0, 2, "onde")
    p(claque(r, 0.0024, 1000, 8000), 0, 0, "dernière lumière")
    p(gaz(r, 0.20, [(80, -2), (250, 1), (800, 2), (2200, 2), (5000, 0)], [(80, .050), (250, .032), (800, .018), (2500, .010), (6000, .006)], clair=1), 0, 1, "le noir se ferme")
    t = T(0.80)
    f = 29 + 205 * np.exp(-t / .088)
    ph = 2 * np.pi * np.cumsum(f) / SR
    fc = courbe(t, [(0, 2600), (.05, 900), (.20, 300), (.80, 110)])
    y = sum(np.sin(h * ph) / h ** .8 / (1 + (h * f / fc) ** 4) for h in range(1, 22))
    y *= np.exp(-t / .140) * (1 - np.exp(-t / .0006))
    p(fin(np.tanh(2.2 * norm(y)), .1), 0, 5, "la chute")
    p(bruit_q(r, 0.55, courbe(T(.55), [(0, 190), (.2, 420), (.55, 150)]), 1.6) * np.sin(np.pi * np.clip(T(.55) / .55, 0, 1) ** .6) ** 2, 0.06, -5, "souffle noir")
    return p.sur(lambda x, r: piece(x, r, [], -19, ((80, .10), (500, .09), (2500, .03)), pre=.03, lo=150, hi=1100))


@tir("RARE")
def Zenith():
    """Canon sur rails : double bang, puis le projectile file entre les deux rails ; son écho bat de plus en plus vite (zzzip), et le courant retombe."""
    r = alea(39, 1)
    p = Piste(0.70)
    p.vise = (32, 40)
    p(onde(0.00035, montee=.00003), 0, -2, "bang")
    p(onde(0.0014), 0.0034, -2, "bang")
    p(claque(r, 0.0012, 1500, 9000), 0, -3, "déchirure")
    p(detente(r, 1800, 0.014), 0, 1, "gaz")
    p(masse(172, 64, .016, .046, sat=2.0), 0, 1, "corps")
    tt, k, pas = [], 0.010, .0086
    while k < 0.24:
        tt.append(k)
        k += pas
        pas = max(.0019, pas * .948)
    p(grains(0.33, tt, lambda i, t0: fin(filtre(onde(.00042, .012) + .22 * r.standard_normal(N(.012)) * np.exp(-T(.012) / .0009), 350, 5200 * np.exp(-t0 / .16)), .003) * np.exp(-t0 / .085)), 0, 2, "l'écho des rails")
    rail = [(742, .070, 1), (1118, .060, .8), (1866, .042, .6), (2610, .026, .35)]
    p(modes(rail, 0.35, r, contact=.0002, ecart=.006, glisse=.10, tg=.05), 0.003, -5, "rails")
    t = T(0.34)
    b = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(courbe(t, [(0, 128), (.34, 62)])) / SR)) * np.exp(-t / .070)
    p(filtre(b, 50, 900, 2), 0.002, -3, "le courant retombe")
    return p.sur(lambda x, r: piece(x, r, [(39, -16, 2600)], -20, ((100, .07), (1000, .07), (6000, .03))))


@tir("RARE")
def Vortex():
    """L'air s'engouffre : après le coup, un vide, puis le souffle revient en tournant, de plus en plus vite (il passe d'une oreille à l'autre, en mono)."""
    r = alea(40, 1)
    p = Piste(0.86)
    p.vise = (30, 22)
    p.sonie = -14.6
    p(onde(0.00090, rebond=-.3), 0, -1, "onde")
    p(gaz(r, 0.10, [(90, -3), (350, 0), (1200, 0), (4000, -6)], [(90, .03), (800, .010), (4000, .005)], clair=2.5), 0, -3, "gaz")
    p(detente(r, 1000, 0.017), 0, 2, "gaz")
    p(masse(116, 60, .020, .052, sat=1.8), 0, 1, "corps")
    d = 0.68
    t = T(d)
    tours = 2 * np.pi * np.cumsum(courbe(t, [(0, 5.5), (.30, 13), (.68, 19)])) / SR
    f = 520 * 2 ** (1.05 * np.sin(tours - 1.2)) * courbe(t, [(0, .75), (.15, 1.15), (.68, .55)])
    e = (1 - np.exp(-(t / .040) ** 2)) * np.exp(-t / .135) * (1 + .6 * np.sin(tours + .6))
    p(bruit_q(r, d, f, 3.0, poids2=.18) * e, 0.006, 3, "l'air tourne")
    p(bruit_q(r, d, f * .5, 2.2) * e, 0.006, -2, "l'air tourne, grave")
    u = T(0.20)
    p(np.sin(2 * np.pi * np.cumsum(courbe(u, [(0, 58), (.20, 118)])) / SR) * np.sin(np.pi * np.clip(u / .20, 0, 1)) ** 1.5, 0.055, -3, "aspiration")
    return p.sur(lambda x, r: piece(x, r, [], -18, ((100, .09), (1000, .08), (5000, .03)), pre=.02, hi=3000))


# ------------------------------------------------------------------ EPIC : plusieurs couches qui évoluent
@tir("EPIC")
def Astral():
    """Une cloche de verre, là-haut : ré, la, fa dièse, qui battent lentement, avec la fine horlogerie de l'astrolabe ; le coup tombe une octave dessous."""
    r = alea(41, 1)
    p = Piste(0.96)
    p.vise = (22, 34)
    p(onde(0.00060), 0, -2, "onde")
    p(claque(r, 0.0012, 1500, 8000), 0, -5, "claquement")
    p(gaz(r, 0.10, [(90, -4), (400, 0), (1500, 0), (4500, -5)], [(90, .03), (800, .011), (4000, .006)], clair=2.5), 0, -5, "gaz")
    p(masse(147, 73.4, .020, .065), 0, 1, "corps en ré")
    for f, t0, db, ta in ((587.3, 0.0005, 0, .24), (880.0, 0.0060, -2, .20), (740.0, 0.0150, -6, .22)):
        v = [(f, ta * .8, .8), (f * 2.32, ta * .45, 1), (f * 4.25, ta * .16, .7), (f * 6.63, ta * .07, .35)]
        p(modes(v, 0.85, r, contact=.00022, jumeau=.95, ecart=.0042, tire=.0008, fmax=6000), t0, db, "cloche de verre")
    p(modes([(293.7, .22, 1), (440, .17, .6)], 0.8, r, contact=.003, jumeau=.9, ecart=.006, monte=.06), 0.004, -5, "le fond du ciel")
    for i, t0 in enumerate((0.070, 0.092, 0.112, 0.130)):
        p(modes([(2060, .005, .8), (2940, .004, 1), (4290, .003, .5)], .03, r, h=1 + .04 * i), t0, -15 - i, "astrolabe")
    return p.sur(lambda x, r: piece(x, r, [(41, -19, 3000)], -11, ((100, .12), (1000, .17), (5000, .07)), pre=.018, lo=400, hi=5000))


@tir("EPIC")
def Obsidian():
    """Un bloc de verre volcanique se casse : épais, sourd, tranchant. Une fente de haut en bas, trois pans qui lâchent (82, 148, 236 ms), la braise qui souffle."""
    r = alea(42, 1)
    p = Piste(0.86)
    p.vise = (34, 28)
    p.coup = 3.0
    p(onde(0.0017, rebond=-.3), 0, 0, "onde")
    p(claque(r, 0.0016, 800, 5000), 0, -7, "fente")
    p(detente(r, 1100, 0.018), 0, 1, "gaz")
    p(masse(108, 54, .022, .060, sat=2.2), 0, 1, "corps")
    bloc = [(187, .034, .8), (304, .032, 1), (467, .028, 1), (702, .022, .8), (1065, .015, .6), (1620, .010, .4)]
    p(modes(bloc, 0.22, r, contact=.0005, jumeau=.5, ecart=.014), 0, 1, "basalte")
    # la fente : une chute de chocs très serrés, de l'aigu vers le grave
    tt = np.cumsum(np.concatenate([[.002], .0012 * 1.16 ** np.arange(18)]))
    p(grains(0.20, tt, lambda i, t0: modes([(2600 * .92 ** i, .006 + .0008 * i, 1), (4100 * .92 ** i, .004, .5)], .05, r, contact=.0001, ecart=.02) * np.exp(-i / 11)), 0, 0, "la fente court")
    for t0, h, db in ((0.082, 1.0, 2), (0.148, 1.27, 0), (0.236, .84, -4)):
        p(modes([(633 * h, .050, 1), (948 * h, .044, .9), (1487 * h, .032, .8), (2203 * h, .018, .5), (3050 * h, .010, .3)], 0.28, r, contact=.0002, jumeau=.7, ecart=.011), t0, db, "pan de verre noir")
        p(modes([(171 * h, .018, 1), (268 * h, .014, .7)], .1, r, contact=.001), t0, db - 5, "pan : poids")
    t = T(.42)
    p(bruit_q(r, .42, courbe(t, [(0, 640), (.42, 260)]), 1.2) * np.sin(np.pi * np.clip(t / .42, 0, 1) ** .5) ** 2 * (1 + .4 * lent(r, len(t), 24, 6)).clip(.1), 0.05, -12, "braise")
    return p.sur(lambda x, r: piece(x, r, [(29, -16, 1600), (51, -19, 1100)], -18, ((100, .08), (1000, .07), (6000, .02)), lo=120))


@tir("EPIC")
def Seraph():
    """La lumière expire : un souffle blanc qui monte et s'ouvre (620 à 3000 Hz), un accord caché dedans (do, sol, si, mi), des cordes d'or très brèves égrenées dans l'air."""
    r = alea(43, 1)
    p = Piste(0.98)
    p.vise = (22, 36)
    p(onde(0.00080, montee=.00006), 0, 0, "onde")
    p(claque(r, .0018, 1500, 9000), 0, -6, "claquement")
    p(detente(r, 2200, 0.015), 0, 0, "gaz")
    p(masse(131, 65.4, .024, .060), 0, 1, "corps en do")
    d = 0.66
    t = T(d)
    e = (.35 * np.exp(-t / .012) + (1 - np.exp(-(t / .045) ** 1.8))) * np.exp(-np.maximum(t - .05, 0) / .105)
    f = courbe(t, [(0, 620), (.115, 3000), (.30, 1900), (d, 1200)])
    p(bruit_q(r, d, f, 1.5) * e, 0, 2, "souffle de lumière")
    s = sum(a * bruit_q(r, d, fa, 16) for fa, a in ((523.3, 1), (784.0, 1), (987.8, .9), (1318.5, .8), (1568.0, .6)))
    p(s * e, 0, 0, "accord dans le souffle")
    for fa, t0, db in ((523.3, .0006, -1), (784.0, .026, -3), (987.8, .049, -4), (1318.5, .070, -5), (1568.0, .090, -8)):
        p(corde(fa, 0.55, .13, r, pos=.28, clair=1.0, tend=.002, plectre=.12), t0, db, "harpe d'or")
    tt = tirage(r, 9, .12, .42)
    p(grains(.6, tt, lambda i, t0: bruit_q(r, .06, courbe(T(.06), [(0, 1500), (.06, 2900)]), 1.6) * np.hanning(N(.06)) * r.uniform(.4, 1)), 0, -11, "plumes")
    return p.sur(lambda x, r: piece(x, r, [], -12, ((300, .07), (1000, .15), (5000, .08)), pre=.022, lo=500, hi=6000))


@tir("EPIC")
def Specter():
    """Silencieux... et quelqu'un souffle dans votre oreille : une voix sans mot (ou, a, ou), glacée, qui glisse vers le bas et se dédouble en s'éloignant."""
    r = alea(44, 1)
    p = Piste(0.96)
    p.vise = (26, 18)
    p.creux = -5.0
    p(filtre(onde(0.0012, montee=.00010), None, 3600, 1), 0, 1, "onde étouffée")
    p(gaz(r, 0.07, [(90, -2), (300, 0), (900, 0), (2500, -6), (6000, -18)], [(90, .02), (1000, .011)]), 0, -1, "gaz étouffé")
    p(modes([(1180, .006, 1), (1890, .005, .8), (2790, .004, .6)], .03, r), 0, -8, "titane")
    p(masse(112, 52, .024, .052, sat=1.8), 0, 1, "corps")
    d = 0.74
    t = T(d)
    e = (1 - np.exp(-(t / .030) ** 1.8)) * np.exp(-np.maximum(t - .07, 0) / .115)
    for k, (dt, desac, db) in enumerate(((0, 1.0, 4), (.034, 1.027, 1), (.072, .976, -4))):
        f0 = courbe(t, [(0, 277 * desac), (.09, 262 * desac), (.28, 196 * desac), (d, 131 * desac)])
        F = [(courbe(t, [(0, 340), (.10, 760), (.26, 420), (d, 320)]), 70, 1.0), (courbe(t, [(0, 720), (.10, 1320), (.26, 820), (d, 640)]), 90, .9), (courbe(t, [(0, 2350), (.10, 2750), (d, 2300)]), 160, .45)]
        p(voix(r, d, f0, F, souffle=.55, rude=.06, pente=.75) * e, .004 + dt, db, "voix sans mot")
    p(bruit_q(r, d, courbe(t, [(0, 2600), (.10, 4300), (d, 2700)]), 3.0) * e, .01, -12, "le froid dans la voix")
    return p.sur(lambda x, r: piece(x, r, [], -13, ((200, .06), (1000, .14), (5000, .08)), pre=.03, lo=420, hi=4200))


@tir("EPIC")
def Plasma():
    """Un arc gras : il s'accroche, il bave, il saute. Étincelles irrégulières autour de 90 Hz dans une gorge de cuivre, et un deuxième accrochage."""
    r = alea(45, 1)
    p = Piste(0.78)
    p.vise = (38, 28)
    p(onde(0.00085), 0, -2, "onde")
    p(claque(r, 0.0016, 1000, 7000), 0, -7, "amorçage")
    p(detente(r, 1300, 0.015), 0, 1, "gaz")
    p(masse(140, 62, .018, .050, sat=2.4), 0, 1, "corps")
    d = 0.56
    t = T(d)
    tt, k = [], 0.0
    while k < .50:
        tt.append(k)
        cad = 104 - 92 * min(k, .36) if k < .135 or k > .165 else 190
        k += (1 / cad) * r.uniform(.62, 1.42)
    def env_arc(u):
        return np.exp(-u / .075) + .75 * np.exp(-max(u - .150, 0) / .070) * (u > .148)
    x = np.zeros(N(d))
    for t0 in tt:
        a = N(t0)
        x[a] += r.uniform(.5, 1.2) * env_arc(t0)
        for _ in range(3):
            b = a + int(r.exponential(.0011 * SR))
            if b < len(x):
                x[b] += r.uniform(-.7, .7) * env_arc(t0)
    gorge = [(310, .0060, 1), (560, .0050, 1), (930, .0036, .9), (1540, .0024, .8), (2350, .0016, .6), (3600, .0010, .5)]
    a = resonne(x, gorge)
    p(filtre(sature(norm(a) * 3.0, 1.0, .25), 90, 6000, 1), 0, 3, "arc gras")
    e = np.array([env_arc(u) for u in t[::64]]).repeat(64)[:len(t)]
    bz = np.tanh(5 * np.sin(2 * np.pi * np.cumsum(courbe(t, [(0, 122), (.145, 92), (.155, 128), (d, 74)]) * (1 + .03 * lent(r, len(t), 60))) / SR))
    p(filtre(bz * e, 60, 1100, 2), 0, -1, "bobines")
    p(bruit_q(r, d, 2600, 1.2, grain=1.8) * e * np.abs(bz + .3), 0, -10, "couronne")
    return p.sur(lambda x, r: piece(x, r, [(15, -15, 2400)], -23, ((100, .05), (1000, .05), (6000, .02))))


@tir("EPIC")
def Kitsune():
    """Un feu follet : deux claquements de bois laqué (0 et 78 ms), une petite flamme qui tremble comme une voix, et trois grelots de sanctuaire."""
    r = alea(46, 1)
    p = Piste(0.88)
    p.vise = (24, 28)
    p(onde(0.00055), 0, 0, "onde")
    p(claque(r, .0014, 1200, 7000), 0, -7, "claquement")
    p(modes([(780, .016, 1), (1290, .014, 1), (2040, .009, .8), (3080, .006, .5)], 0.1, r, contact=.00014, jumeau=.3, ecart=.01), 0, 1, "bois laqué")
    p(modes([(740, .016, 1), (1225, .014, 1), (1940, .009, .8), (2930, .006, .5)], 0.1, r, contact=.00014, jumeau=.3, ecart=.01), 0.078, 2, "bois laqué, deuxième coup")
    p(detente(r, 1700, 0.013), 0, 0, "gaz")
    p(masse(164, 88, .014, .036), 0, 1, "corps")
    d = 0.50
    t = T(d)
    vac = 2 * np.pi * np.cumsum(courbe(t, [(0, 19), (.5, 11)])) / SR
    f = courbe(t, [(0, 330), (.13, 980), (.26, 640), (d, 1250)]) * 2 ** (.46 * np.sin(vac))
    e = (1 - np.exp(-(t / .012) ** 1.4)) * np.exp(-t / .135) * np.clip(.5 + .75 * np.sin(vac + .8), .05, 2)
    p((bruit_q(r, d, f, 6.0) + .5 * bruit_q(r, d, f * 2.02, 5.0)) * e, 0.002, 2, "feu follet")
    gr = (1865, 2217, 1661)
    for t0, k, db in ((.030, 0, -5), (.150, 1, -3), (.262, 2, -7)):
        fg = gr[k]
        p(modes([(fg * .62, .020, .5), (fg, .042, 1), (fg * 1.51, .028, .7), (fg * 2.26, .013, .4)], .25, r, contact=.00016, jumeau=.95, ecart=.012, fmax=5600), t0, db, "grelot")
        p(modes([(540, .006, 1), (910, .005, .7)], .03, r), t0, db - 7, "grelot : bille")
    p(corde(293.7, .4, .09, r, pos=.2, clair=.9, plectre=.1), 0.001, -6, "corde")
    return p.sur(lambda x, r: piece(x, r, [], -17, ((100, .05), (1000, .09), (6000, .06)), pre=.016, lo=500, hi=6000))


@tir("EPIC")
def Kraken():
    """Une explosion sous l'eau : la bulle de gaz gonfle, s'écrase, regonfle (quatre coups de plus en plus serrés), l'acier du scaphandre geint, un sonar répond."""
    r = alea(47, 1)
    p = Piste(1.02)
    p.vise = (44, 10)
    p.sonie = -14.6
    p(onde(0.0010, montee=.00005), 0, -2, "onde")
    p(claque(r, .0010, 700, 4000, .012), 0, -10, "coque")
    for i, (t0, db, f) in enumerate(((0.0, 3, 92), (0.098, 0, 84), (0.170, -4, 90), (0.226, -8, 98))):
        p(filtre(masse(f * 1.7, f * .62, .022, .044 - .006 * i, sat=2.4, att=.0008 if i == 0 else .008), None, 700, 1), t0, db, "bulle de gaz")
        if i:
            m = T(.06)
            p(filtre(bruit_q(r, .06, courbe(m, [(0, 260), (.03, 620), (.06, 240)]), 1.2) * np.hanning(len(m)), None, 900), t0 - .022, db - 2, "bulle qui s'écrase")
    bl = tirage(r, 34, 0.035, 0.62, lambda u: np.exp(-2.0 * u))
    p(filtre(grains(0.9, bl, lambda i, t0: bulle(r.uniform(130, 300) * 2 ** (2.3 * r.random() ** 1.5), r, .16) * r.uniform(.3, 1) * np.exp(-t0 / .24)), None, 2200), 0, 1, "bulles")
    p(modes([(93, .16, .8), (185, .18, 1), (277, .14, .8), (415, .11, .8), (612, .08, .7), (905, .05, .5)], 0.7, r, contact=.0015, jumeau=.8, ecart=.012, glisse=.10, tg=.10), 0, -3, "scaphandre")
    t = T(.5)
    so = np.sin(2 * np.pi * 740 * t) + .35 * np.sin(2 * np.pi * 744.2 * t)
    p(so * (1 - np.exp(-t / .006)) * np.exp(-t / .11), 0.052, -12, "sonar")
    p(filtre(so * (1 - np.exp(-t / .008)) * np.exp(-t / .09), None, 800), 0.235, -19, "sonar, retour")
    return p.sur(lambda x, r: piece(filtre(x, None, 4800, 1), r, [(67, -14, 500)], -12, ((80, .16), (500, .14), (2500, .03)), pre=.02, lo=120, hi=900))


@tir("EPIC")
def Titan():
    """Un marteau-pilon : la masse tombe sur l'acier (THUNK), rebondit à 52 ms, puis le vérin se vide (pssh) et la valve retombe."""
    r = alea(48, 1)
    p = Piste(0.92)
    p.vise = (50, 22)
    p(onde(0.0024, rebond=-.35), 0, 1, "onde")
    p(detente(r, 620, 0.018), 0, 1, "gaz")
    p(masse(98, 46, .024, .085, sat=3.0), 0, 3, "le pilon")
    ac = [(163, .050, .9), (238, .052, 1), (379, .046, 1), (563, .036, .9), (824, .026, .7), (1210, .017, .5), (1830, .010, .35)]
    p(modes(ac, 0.34, r, contact=.0005, jumeau=.6, ecart=.016), 0, 1, "acier épais")
    p(gaz(r, .14, [(80, 0), (250, 1), (700, 0), (1800, -6), (4500, -16)], [(80, .05), (600, .018), (4000, .006)], clair=2.5), 0, -2, "gaz")
    p(modes(ac, 0.20, r, contact=.0006, jumeau=.6, ecart=.02, dec=.55, h=1.13), 0.052, -2, "rebond")
    p(masse(110, 64, .012, .030, sat=2.0), 0.052, -1, "rebond")
    d = .26
    t = T(d)
    e = (1 - np.exp(-t / .0035)) * np.exp(-t / .060) * np.clip((d - t) / .05, 0, 1)
    p(bruit_q(r, d, courbe(t, [(0, 2500), (d, 1250)]), 1.1, poids2=.3) * e, .102, -3, "vérin : pssh")
    p(bruit_q(r, d, courbe(t, [(0, 560), (d, 300)]), 1.3) * e, .102, -5, "vérin : corps")
    p(modes([(620, .012, 1), (1020, .010, .9), (1790, .006, .5)], .08, r, contact=.0003), .288, -7, "valve")
    p(masse(170, 105, .008, .016, sat=0), .288, -8, "valve")
    return p.sur(lambda x, r: piece(x, r, [(36, -16, 1100), (62, -18, 800)], -19, ((100, .08), (1000, .06), (6000, .02)), lo=100))


@tir("EPIC")
def Nova():
    """Une étoile s'effondre puis explose : l'éclair d'abord, tout est aspiré vers le centre en 80 ms (ça descend, ça se serre), et LA détonation arrive."""
    r = alea(49, 1)
    p = Piste(1.00)
    p.vise = (48, 24)
    p(onde(0.00060, montee=.00003), 0, 2, "éclair")
    p(claque(r, 0.0016, 1200, 9000), 0, -2, "éclair")
    p(detente(r, 1900, 0.014), 0, 3, "gaz")
    p(masse(170, 110, .006, .014, sat=1), 0, 0, "éclair : corps")
    d1 = .078
    t = T(d1)
    e = (.25 + .75 * (t / d1) ** 1.6) * np.clip((d1 - t) / .004, 0, 1) * np.clip(t / .004, 0, 1)
    p(bruit_q(r, d1, courbe(t, [(0, 3400), (d1, 320)]), 3.0) * e, .006, -2, "effondrement")
    ton = sum(a * np.sin(2 * np.pi * np.cumsum(courbe(t, [(0, f * 2.6), (d1, f)])) / SR) for f, a in ((155.6, 1), (233.1, .8), (311.1, .5)))
    p(ton * e, .006, -3, "effondrement")
    t2 = .090
    p(onde(0.0038, montee=.0006), t2, 1, "explosion")
    p(gaz(r, .5, [(60, 0), (150, 2), (400, 1), (1100, -2), (2800, -8), (6000, -18)], [(60, .10), (400, .060), (1500, .032), (5000, .012)], [(60, .001), (5000, .002)]), t2, 1, "explosion")
    p(masse(118, 41, .034, .095, sat=2.8), t2, 4, "explosion : corps")
    for i, (f, a) in enumerate(((622.3, 0), (784.0, -1), (932.3, -2), (1174.7, -4))):
        p(modes([(f, .15, 1), (f * 2.01, .07, .5), (f * 2.99, .03, .25)], .6, r, contact=.0006, jumeau=.9, ecart=.006, glisse=.03, tg=.03, tire=.001), t2 + .006 + .009 * i, -6 + a, "prisme")
    return p.sur(lambda x, r: piece(x, r, [], -15, ((80, .13), (800, .13), (5000, .05)), pre=.02, lo=150, hi=4000))


@tir("EPIC")
def Frostwyrm():
    """Le dragon de glace souffle : la glace cède, un blizzard sort de sa gorge en raclant lentement (34 à 52 fois par seconde), et tout craque entre ses dents."""
    r = alea(50, 1)
    p = Piste(0.98)
    p.vise = (30, 40)
    p(onde(0.0010, rebond=-.3), 0, 0, "onde")
    for t0, fh, tc, db in ((0.0, 5200, .0080, 1), (.013, 6600, .0058, -3), (.031, 4400, .0095, -3)):
        p(chirp_glace(r, fh, 240, tc, .015), t0, db, "la glace cède")
    p(detente(r, 2200, 0.016), 0, 1, "gaz")
    p(masse(120, 56, .022, .054, sat=2.0), 0, 1, "corps")
    d = 0.66
    t = T(d)
    e = (1 - np.exp(-(t / .016) ** 1.5)) * np.exp(-np.maximum(t - .10, 0) / .100)
    racle = np.clip(.30 + 1.0 * np.sin(2 * np.pi * np.cumsum(courbe(t, [(0, 34), (.10, 52), (d, 26)]) * (1 + .12 * lent(r, len(t), 30))) / SR), 0, 2) ** 1.5
    b = sum(a * bruit_q(r, d, courbe(t, c), q, grain=1.4) for c, q, a in (([(0, 620), (.10, 1150), (d, 560)], 5, .8), ([(0, 1500), (.10, 2500), (d, 1400)], 4, 1), ([(0, 3000), (.10, 4400), (d, 2900)], 3, .7)))
    p(b * e * racle, .002, 3, "blizzard raclé")
    f0 = courbe(t, [(0, 78), (.10, 118), (d, 52)])
    p(voix(r, d, f0, [(courbe(t, [(0, 300), (.10, 520), (d, 300)]), 120, 1)], souffle=.3, rude=.6, sub=.6, pente=.95) * e, .002, 1, "poitrine")
    tt = tirage(r, 24, .03, .46, lambda u: np.exp(-1.4 * u))
    p(grains(.7, tt, lambda i, t0: modes([(r.uniform(1300, 2300), .013, 1), (r.uniform(2900, 4300), .008, .8)], .06, r, contact=.00010) * r.uniform(.25, 1) * np.exp(-t0 / .22)), 0, 0, "glace entre les dents")
    return p.sur(lambda x, r: piece(x, r, [(58, -17, 2800)], -17, ((100, .07), (1000, .10), (6000, .05)), pre=.02, lo=350))


# ------------------------------------------------------------------ LEGENDARY, MYTHIC, événement
@tir("LEGENDARY")
def Gaia():
    """La terre s'ouvre : un rocher se fend, des pierres roulent et se posent ; cinq lames de pierre sonnante (un lithophone) répondent, graves et chaudes."""
    r = alea(61, 1)
    p = Piste(1.06)
    p.vise = (34, 22)
    p.creux = -5.0
    p(onde(0.0020, rebond=-.3), 0, 1, "onde")
    p(claque(r, .0022, 700, 5000), 0, -5, "claquement")
    roc = [(123, .030, .6), (207, .030, .9), (331, .028, 1), (502, .024, 1), (768, .019, .9), (1190, .014, .8), (1870, .009, .7), (2900, .006, .5)]
    p(modes(roc, .2, r, contact=.0003, jumeau=.5, ecart=.02), 0, 2, "le rocher")
    p(modes(roc, .18, r, contact=.0003, jumeau=.5, ecart=.02, h=1.3, dec=.8), .024, 0, "il se fend")
    p(detente(r, 900, 0.018), 0, 1, "gaz")
    p(masse(104, 47, .030, .080, sat=2.8), 0, 2, "la terre")
    litho = [(1.0, .095, 1), (2.76, .055, .8), (5.40, .022, .5)]
    for f, t0, db in ((329.6, .0012, 0), (493.9, .058, 2), (659.3, .112, 1), (740.0, .172, 0), (987.8, .240, -4)):
        p(modes([(f * k, ta, a) for k, ta, a in litho], .70, r, contact=.0003, jumeau=.8, ecart=.0055, tire=.001, fmax=5200), t0, db, "pierre sonnante")
        p(modes([(f * 1.53, .006, .8), (f * 2.2, .006, 1), (f * 3.7, .004, .8)], .03, r, contact=.0003), t0, db - 3, "le choc de la pierre")
    tt = tirage(r, 30, .05, .60, lambda u: np.exp(-1.8 * u))
    p(grains(.8, tt, lambda i, t0: modes([(r.uniform(480, 1100), .008, .8), (r.uniform(1300, 2700), .005, 1)], .05, r, contact=.0002) * r.uniform(.2, 1) * np.exp(-t0 / .24)), 0, 2, "pierres qui roulent")
    return p.sur(lambda x, r: piece(x, r, [(49, -17, 2000)], -20, ((80, .08), (800, .12), (5000, .05)), pre=.022, lo=350, hi=3600))


@tir("LEGENDARY")
def Pirate():
    """Un canon de bord : le silex, le tonnerre dans le tube de bronze (ré grave), la coque qui encaisse, trois doublons qui sautent, et la mer qui rend le coup."""
    r = alea(62, 1)
    p = Piste(1.10)
    p.vise = (58, 18)
    p(onde(0.0052, montee=.00014, b=1.0), 0, 2, "onde de canon")
    p(modes([(1480, .0045, .8), (2310, .0036, 1), (3370, .0026, .7)], .04, r, contact=.0001), 0, -9, "silex")
    p(gaz(r, .62, [(60, 0), (130, 2), (320, 1), (800, -3), (1800, -9), (4500, -17)], [(60, .12), (300, .060), (1200, .035), (4500, .014)], grain=1.5), 0, 0, "tonnerre")
    s = [(73.4, .125, 1), (110.6, .10, .8), (147.5, .085, .7), (222, .06, .6), (296, .045, .4), (446, .03, .3)]
    p(modes(s, .8, r, contact=.0014, jumeau=.35, ecart=.006), 0, 3, "le tube (ré)")
    coque = [(94, .060, .6), (146, .055, .8), (213, .046, 1), (304, .036, 1), (431, .026, .9), (611, .018, .7), (868, .012, .5)]
    p(modes(coque, .3, r, contact=.0012, jumeau=.5, ecart=.015), .014, -1, "la coque")
    p(modes(coque, .25, r, contact=.0012, jumeau=.5, ecart=.015, h=1.18, dec=.8), .088, -7, "l'affût recule")
    for t0, h, db in ((.118, 1.0, -8), (.157, 1.19, -9), (.212, .89, -11), (.262, 1.06, -15)):
        p(modes([(1046 * h, .050, 1), (1655 * h, .042, .9), (2380 * h, .026, .5)], .25, r, contact=.0003, jumeau=.8, ecart=.009), t0, db, "doublon")
    return p.sur(lambda x, r: piece(x, r, [(226, -13, 480), (352, -20, 330)], -16, ((80, .15), (600, .10), (3000, .03)), pre=.02, lo=90, hi=1500))


@tir("MYTHIC")
def Mosquito():
    """Une piqûre : le dard (fin, dur), l'ampoule qui tinte, le sérum qui remonte l'aiguille bulle après bulle, et deux battements d'ailes graves."""
    r = alea(63, 1)
    p = Piste(0.86)
    p.vise = (28, 36)
    p(onde(0.00030, montee=.00003), 0, -2, "dard")
    p(modes([(2310, .0060, 1), (3480, .0042, .8), (1420, .0070, .6)], .05, r, contact=.00008), 0, -3, "aiguille")
    p(bruit_q(r, .03, courbe(T(.03), [(0, 3600), (.03, 1500)]), 1.8) * np.exp(-T(.03) / .006), 0, -5, "piqûre")
    p(detente(r, 2300, 0.012), 0, 0, "gaz")
    p(masse(184, 69, .016, .040), 0, 1, "corps")
    for f, t0, db in ((932.3, .008, -3), (1396.9, .027, -5), (1108.7, .050, -7)):
        p(modes([(f, .050, 1), (f * 2.32, .020, .5), (f * 4.25, .007, .2)], .3, r, contact=.00014, jumeau=.8, ecart=.007, fmax=5200), t0, db, "ampoule")
    bl = .058 + np.cumsum(.030 * .90 ** np.arange(11)) - .030
    p(grains(.5, bl, lambda i, t0: bulle(310 * 2 ** (i * 1.7 / 12), r, .28) * (1 - i / 16)), 0, -2, "le sérum monte")
    d = .46
    t = T(d)
    fa = courbe(t, [(0, 96), (.16, 78), (d, 47)])
    ph = 2 * np.pi * np.cumsum(fa) / SR
    bat = (.5 + .5 * np.sin(ph)) ** 3
    e = np.exp(-t / .060) * .9 + np.exp(-0.5 * ((t - .17) / .040) ** 2) * .9 + np.exp(-0.5 * ((t - .30) / .045) ** 2) * .42
    w = bruit_q(r, d, courbe(t, [(0, 880), (d, 420)]), 1.2) * bat + .55 * np.tanh(2 * np.sin(ph))
    p(w * e, .004, 2, "ailes")
    return p.sur(lambda x, r: piece(x, r, [(13, -17, 3000)], -18, ((100, .07), (1000, .09), (6000, .04)), lo=300))


@tir("MYTHIC")
def Dawnlotus():
    """Le couvercle de laque claque, trois cordes de koto se suivent (0, 56, 112 ms), la quatrième est tirée vers le haut, une goutte tombe dans la jarre, les pétales frémissent."""
    r = alea(64, 1)
    p = Piste(1.04)
    p.vise = (22, 38)
    p(onde(0.00060), 0, -3, "onde")
    p(modes([(496, .013, .9), (742, .011, 1), (1180, .008, .8), (1910, .005, .5)], .09, r, contact=.0002, jumeau=.3, ecart=.012), 0, 0, "laque")
    p(gaz(r, .09, [(90, -3), (400, 0), (1400, -1), (4000, -8)], [(90, .03), (800, .010), (4000, .005)], clair=2.5), 0, -6, "gaz")
    p(masse(147, 73.4, .018, .055), 0, 1, "corps en ré")
    for f, t0, db, ta in ((220.0, .0005, 1, .11), (329.6, .0560, 2, .10), (440.0, .1120, 2, .11)):
        p(corde(f, .85, ta, r, pos=.09, clair=1.5, tend=.014, plectre=.55), t0, db, "koto")
    d = .5
    t = T(d)                                                   # la corde pressée derrière le chevalet : elle monte d'un ton, vibre, se tait
    k = courbe(t, [(0, 1), (.030, 1.0), (.085, 1.1225), (d, 1.1225)], log=False) * (1 + .006 * np.sin(2 * np.pi * 6.5 * t) * np.clip((t - .1) / .1, 0, 1))
    y = sum(np.sin(2 * np.pi * np.cumsum(k * 587.3 * n) / SR) * np.exp(-t / (.17 / n ** .8)) / n ** 1.15 for n in range(1, 7))
    p(y * (1 - np.exp(-t / .0008)), .160, -2, "corde pressée")
    def goutte(f):
        return resonne(np.pad(bulle(f, r, .5), (0, N(.25))), [(f * 1.02, .050, 1), (f * 2.9, .018, .5), (f * 4.7, .010, .3)])
    p(goutte(392.0), .226, -3, "goutte dans la jarre")
    p(goutte(523.3), .330, -9, "goutte dans la jarre")
    tp = T(.42)
    bt = (.5 + .5 * np.sin(2 * np.pi * np.cumsum(courbe(tp, [(0, 31), (.42, 15)])) / SR)) ** 2
    p(bruit_q(r, .42, courbe(tp, [(0, 1500), (.10, 2300), (.42, 1200)]), 1.4) * bt * np.sin(np.pi * np.clip(tp / .42, 0, 1) ** .6), .030, -13, "pétales")
    p(modes([(293.7, .26, 1), (589, .18, .5), (1180, .08, .15)], .9, r, contact=.004, jumeau=.95, ecart=.006, monte=.10), .02, -14, "bol")
    return p.sur(lambda x, r: piece(x, r, [], -20, ((100, .11), (1000, .14), (6000, .05)), pre=.02, lo=250, hi=4500))


@tir("MYTHIC")
def Requiem():
    """Le glas : une cloche fêlée à tierce mineure, le tombeau qui pousse par-dessous, et la crypte qui rend le coup trois fois (92, 184, 276 ms)."""
    r = alea(65, 1)
    p = Piste(1.10)
    p.vise = (38, 18)
    p.creux = -6.0
    p(onde(0.0015, rebond=-.3), 0, 1, "onde")
    p(claque(r, .0022, 900, 6000), 0, -4, "fer forgé")
    p(gaz(r, .14, [(80, -2), (250, 0), (800, 0), (2400, -5)], [(80, .04), (600, .016), (3000, .008)], clair=2), 0, -4, "gaz")
    p(masse(112, 40, .032, .080, sat=2.8), 0, 2, "le tombeau")
    f = 261.6
    glas = [(.5, .30, .55), (1.0, .24, .8), (1.189, .24, .9), (1.506, .17, .7), (2.0, .19, 1), (2.514, .12, .8), (3.011, .11, .8), (4.166, .075, .7), (5.43, .05, .55), (6.8, .034, .4), (8.5, .02, .25)]
    p(modes([(f * k, ta, a) for k, ta, a in glas], 1.05, r, contact=.0003, jumeau=.9, ecart=.0045, tire=.0015, dec=.7), 0, 4, "le glas")
    p(modes([(f * 1.97 * k, ta * .35, a) for k, ta, a in glas[2:9]], .35, r, contact=.0002, jumeau=.95, ecart=.035), .002, -5, "la fêlure")
    t = T(.62)
    p(bruit_q(r, .62, courbe(t, [(0, 260), (.22, 820), (.62, 240)]), 2.2) * np.sin(np.pi * np.clip(t / .62, 0, 1) ** .55) ** 2, .035, -7, "souffle d'ombre")
    return p.sur(lambda x, r: piece(x, r, [(92, -7, 1900), (184, -11, 1300), (276, -16, 900)], -12, ((80, .08), (500, .15), (2500, .09)), pre=.03, lo=330, hi=2600))


@tir("MYTHIC")
def Reckoning():
    """La sentence : le maillet de buis tombe sur le marbre, et retombe deux fois (112, 186 ms) ; la salle immense répond, des cuivres graves soutiennent, à peine."""
    r = alea(66, 1)
    p = Piste(1.10)
    p.vise = (32, 30)
    p.creux = -5.0
    p(onde(0.0012, rebond=-.3), 0, 0, "onde")
    buis = [(438, .020, .8), (693, .019, 1), (1085, .016, 1), (1640, .011, .9), (2420, .007, .6)]
    marbre = [(871, .034, .9), (1388, .030, 1), (2105, .022, .9), (2960, .014, .7), (4020, .008, .5)]
    for t0, db, h in ((0.0, 5, 1.0), (.112, 3, 1.05), (.186, -2, 1.10)):
        p(claque(r, .0012, 1000, 7000, .012), t0, db - 7, "contact")
        p(modes(buis, .15, r, contact=.00018, jumeau=.25, ecart=.01, h=h), t0, db, "maillet")
        p(modes(marbre, .22, r, contact=.00012, jumeau=.5, ecart=.012, h=h), t0, db - 1, "marbre")
        p(masse(158 * h, 84, .010, .024, sat=1), t0, db - 4, "le socle")
    p(detente(r, 1000, 0.013), 0, 1, "gaz")
    p(masse(118, 54, .026, .072, sat=2.8), 0, 3, "le poids")
    d = .58
    t = T(d)
    e = (1 - np.exp(-(t / .040) ** 2)) * np.exp(-np.maximum(t - .07, 0) / .110)
    cu = np.zeros(len(t))
    for f, a in ((146.8, .8), (220.0, 1), (293.7, .9), (370.0, .7), (440.0, .5)):
        fv = f * (1 + .004 * lent(r, len(t), 6)) * (1 - .012 * np.exp(-t / .03))
        ph = 2 * np.pi * np.cumsum(fv) / SR
        for h in range(1, int(4200 / f) + 1):
            cu += a * np.sin(h * ph + r.uniform(0, 6.28)) / h ** .45 * np.clip(e, 0, 1) ** (1 + .16 * h) * np.exp(-h * f / 2200)
    p(cu, .012, -10, "cuivres")
    return p.sur(lambda x, r: piece(x, r, [(53, -9, 3600), (86, -12, 2800), (131, -14, 2200), (188, -17, 1600)], -15, ((200, .07), (700, .14), (4000, .10)), pre=.034, lo=380, hi=4200))


@tir("SEASON 1")
def Wyrmfire():
    """Le dragon rugit dans le canon : une vraie gorge qui roule (24 à 33 battements par seconde), enfle jusqu'à 120 ms, tient, s'effondre ; la mâchoire reclaque."""
    r = alea(67, 1)
    p = Piste(1.06)
    p.vise = (34, 22)
    p.coup = 2.8
    p(onde(0.0022, montee=.0001, rebond=-.25), 0, 1, "onde")
    p(claque(r, .0020, 600, 4500), 0, -6, "claquement")
    p(detente(r, 800, 0.020), 0, 2, "gaz")
    p(masse(114, 47, .032, .075, sat=3.0), 0, 1, "corps")
    d = .74
    t = T(d)
    f0 = courbe(t, [(0, 84), (.120, 178), (.22, 150), (.40, 74), (d, 46)])
    e = (.35 + .65 * np.sin(np.pi / 2 * np.clip(t / .12, 0, 1)) ** 2) * np.exp(-np.maximum(t - .22, 0) / .075)
    roule = np.clip(.62 + .46 * np.sin(2 * np.pi * np.cumsum(courbe(t, [(0, 24), (.14, 33), (d, 19)]) * (1 + .10 * lent(r, len(t), 14))) / SR), .03, 2)
    ouv = courbe(t, [(0, .05), (.130, 1), (.26, .6), (d, .02)], log=False)
    F = [(300 + 480 * ouv, 130, 1.0), (760 + 720 * ouv, 170, 1.0), (1900 + 700 * ouv, 320, .6)]
    v = voix(r, d, f0, F, souffle=.25, rude=.60, sub=.9, pente=.70)
    p(sature(norm(v * e * roule) * 2.6, 1.0, .25), .001, 6, "rugissement")
    g = gaz(r, d, [(60, -6), (160, 0), (400, 1), (900, -2), (2200, -8), (4500, -16)], [(60, .10), (400, .10), (3000, .06)], [(60, .003), (600, .02), (4000, .04)], grain=1.6)
    p(g * roule, 0, -7, "le feu dans la gorge")
    os_ = [(286, .020, .9), (471, .018, 1), (803, .013, 1), (1340, .009, .8), (2150, .006, .6)]
    p(modes(os_, .12, r, contact=.0003, jumeau=.4, ecart=.015), .312, 0, "la mâchoire")
    p(masse(150, 92, .010, .020, sat=.8), .312, -4, "la mâchoire")
    return p.sur(lambda x, r: piece(x, r, [(57, -17, 1600), (96, -20, 1100)], -18, ((80, .07), (800, .09), (4000, .04)), pre=.02, lo=260, hi=3200))


@tir("ÉVÉNEMENT")
def Hollyquill():
    """Le traîneau démarre : la neige gelée crisse (crrch), quatre secousses de grelots bien en rythme, les piquants frémissent, le froid claque."""
    r = alea(68, 1)
    p = Piste(0.92)
    p.vise = (24, 50)
    p(onde(0.00050), 0, -3, "onde")
    p(claque(r, .0014, 1500, 8000), 0, -4, "froid")
    p(detente(r, 1900, 0.014), 0, 1, "gaz")
    p(masse(150, 74, .014, .044), 0, 1, "corps")
    # la neige : des milliers de petits grains qui cèdent par paquets
    d = .20
    t = T(d)
    pas = (.5 + .5 * np.sign(np.sin(2 * np.pi * np.cumsum(courbe(t, [(0, 88), (d, 40)])) / SR))) * .85 + .15
    x = poisson(r, d, 5200 * np.exp(-t / .060), 1.2) * pas
    p(resonne(x, [(540, .0030, .8), (930, .0024, 1), (1650, .0015, .9), (2700, .0009, .6)]), 0, 2, "neige qui crisse")
    bal = [1568, 1760, 1976, 2093, 2349, 2637]                    # six grelots de tailles différentes, jamais une mélodie : tous ensemble
    for t0, db, n in ((.012, 0, 9), (.108, 0, 9), (.204, -5, 8), (.300, -11, 6)):
        def sec(i, u):
            f = bal[i % 6] * 1.02
            return (modes([(f, .034, 1), (f * 1.34, .026, .7), (f * 2.18, .012, .35)], .2, r, contact=.0002, jumeau=.9, ecart=.014, fmax=6200)
                    + .35 * modes([(620, .004, 1), (1010, .003, .7)], .2, r)) * r.uniform(.5, 1)
        p(grains(.26, np.sort(r.uniform(0, .020, n)), sec), t0, db, "grelots")
        p(masse(190, 120, .008, .014, sat=0), t0, db - 7, "secousse")
    tt = tirage(r, 24, .03, .34, lambda u: np.exp(-1.2 * u))
    p(grains(.5, tt, lambda i, t0: modes([(r.uniform(1100, 2600), .0035, 1)], .02, r, contact=.0002) * r.uniform(.3, 1)), 0, -10, "piquants")
    return p.sur(lambda x, r: piece(x, r, [(31, -17, 2800)], -17, ((100, .07), (1000, .10), (6000, .05)), pre=.016, lo=300))


@tir("MYTHIC")
def LastTrain():
    """La locomotive encaisse : trois contacts de fonte en 14 ms, 640 Hz qui tinte, et la soupape lâche deux « tchouf », le second en repartant."""
    r = alea(69, 1)
    p = Piste(1.00)
    p.vise = (44, 24)
    p(onde(0.0018, rebond=-.35), 0, 1, "onde")
    fonte = [(118, .070, .8), (203, .065, .9), (334, .060, 1), (498, .050, .8), (641, .13, 1.5), (873, .038, .7), (1190, .030, .6), (1683, .018, .4), (2350, .010, .28)]
    for t0, db, h in ((0, 2, 1.0), (.0052, -3, 1.04), (.0138, -8, .93)):
        p(modes(fonte, .5, r, contact=.0004, jumeau=.6, ecart=.010, h=h), t0, db, "fonte")
        p(claque(r, .0010, 700, 4600, .012), t0, db - 11, "contact")
    p(detente(r, 800, 0.018), 0, 1, "gaz")
    p(masse(118, 56, .020, .072, sat=2.6), 0, 3, "la machine")

    def tchouf(t0, db, h, tau):
        d = tau * 5
        t = T(d)
        e = (1 - np.exp(-(t / .007) ** 1.3)) * np.exp(-t / tau)
        b = bruit_q(r, d, courbe(t, [(0, 430 * h), (.030, 760 * h), (d, 330 * h)]), 1.5) + .55 * bruit_q(r, d, courbe(t, [(0, 1100 * h), (.03, 2300 * h), (d, 1400 * h)]), 1.3)
        p(b * e, t0, db, "tchouf")
        p(masse(120 * h, 74 * h, .02, .030, sat=1.2, att=.004), t0, db - 3, "tchouf : piston")
    tchouf(.050, 3, 1.0, .038)
    tchouf(.178, 0, 1.13, .034)
    p(modes([(352, .016, 1), (587, .014, .9), (1010, .009, .6), (1720, .005, .3)], .1, r, contact=.0004), .170, -8, "la bielle")
    return p.sur(lambda x, r: piece(x, r, [(63, -16, 1000), (104, -19, 700)], -16, ((80, .11), (800, .10), (4000, .03)), pre=.02, lo=110, hi=2600))


# ============================================================ sorties
def ecrire_wav(chemin, x):
    b = np.clip(np.round(x * 32767 + alea(7).uniform(-.5, .5, len(x)) * (np.abs(x) > 0)), -32768, 32767).astype("<i2")
    with wave.open(chemin, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b.tobytes())


def fabriquer(nom):
    from images import fiche
    t0 = time.time()
    rarete, f = TIRS[nom]
    p = f()
    y, att, sat, gr, cl, co = finir(p)
    ecrire_wav(os.path.join(ICI, "Tir_%s.wav" % nom), y)
    fiche(y, os.path.join(ICI, "Tir_%s.png" % nom), nom, rarete)
    return nom, rarete, len(y) / SR, att, sat, gr, cl, co, time.time() - t0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    noms = [a for a in sys.argv[1:] if a in TIRS] or list(TIRS)
    inconnus = [a for a in sys.argv[1:] if a not in TIRS and not a.startswith("-")]
    if inconnus:
        sys.exit("inconnu : " + ", ".join(inconnus) + "\nconnus : " + ", ".join(TIRS))
    t0 = time.time()
    if len(noms) > 2:
        from concurrent.futures import ProcessPoolExecutor
        os.environ["OPENBLAS_NUM_THREADS"] = "1"
        with ProcessPoolExecutor(min(8, len(noms))) as ex:
            res = list(ex.map(fabriquer, noms))
    else:
        res = [fabriquer(n) for n in noms]
    for nom, ra, d, a, g, gr, cl, co, s in res:
        print("%-11s %-10s %.2f s  attaque %+5.1f  saturation %+5.1f  grave %+5.1f  clair %+5.1f  coup %+5.1f dB  (%.1f s)" % (nom, ra, d, a, g, gr, cl, co, s))
    print("%d sons en %.0f s" % (len(res), time.time() - t0))


if __name__ == "__main__":
    main()
