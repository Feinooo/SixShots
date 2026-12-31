# -*- coding: utf-8 -*-
"""
SIX SHOTS : tous les sons du MONARCH (nom affiché : WINGBEAT), le couteau papillon LEGENDARY.
100 % synthèse numpy, faits maison. Aucun enregistrement, aucun son repris d'un clip, d'un film, d'un jeu ou d'un artiste.

  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I audio/couteaux/monarch/monarch_sons.py [noms...] [--couches]

Écrit ici : <nom>.wav (mono, 44,1 kHz, 16 bits), <nom>.png (enveloppe + spectrogramme), et SONS.md (toutes les mesures).
Commande : docs/couteaux/DIRECTION_ARTISTIQUE.md §1.4 à §1.6.

POUR DÉPLACER UN CONTACT : changer INSTANTS (secondes depuis le début du geste) et relancer. Rien d'autre.
Si l'agent des gestes a livré blender/couteaux/monarch/gestes/contacts.json, comparer avec lui (voir JOURNAL_SONS_MN_QD.md).

Les timbres :
  ouverture = le talon claque dans les deux manches : contact très court, modes clairs (2,6 et 5,1 kHz devant), sec ;
  fermeture = les deux ailes se rejoignent : contact mou, modes graves (900 Hz devant), un peu d'air chassé ;
  tic       = une aile touche la lame ; choc mat = le manche rentre dans la paume ;
  aile      = une bouffée d'air (170 à 950 Hz) et, 20 dB dessous, un froissement de 2 à 5 kHz ;
  notes     = lame moitié bois, moitié verre, maillet de feutre : ré5, mi5, fa#5, la5, si5. Le son de kill commun n'a presque
              rien entre 200 et 1 200 Hz : c'est là qu'elles se posent, sans le couvrir.
"""
import importlib.util, json, os, sys
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("outils_sons", os.path.join(ICI, "outils_sons.py"))
o = importlib.util.module_from_spec(_s)
_s.loader.exec_module(o)
KILL_COMMUN = os.path.join(os.path.dirname(os.path.dirname(ICI)), "couteau_baril", "kill_couteau.wav")

# ============================================================ LES INSTANTS (secondes depuis le début du geste = du fichier)
INSTANTS = {
    "MN_Sortie": dict(depart=0.02, aile1=0.24, aile2=0.335, tic=0.40, avant_CLAC=0.555, CLAC=0.57, paume=0.63),
    "MN_InspectA": dict(tic=0.30, aile=0.61, avant_ferme=0.885, ferme=0.90, souffle=1.06, pose=1.22, avant_CLAC=1.555, CLAC=1.58, tinte=1.72, paume=1.95),
    "MN_InspectB": dict(tic=0.26, ferme1=0.42, fremit1=0.65, touche1=0.69, fremit2=0.76, touche2=0.80, aile=1.05, avant_clac=1.305, clac=1.32, tic2=1.48, ferme2=1.64,
                        CLAC=1.86, paume=2.23),
    "MN_AttenteA": dict(tic1=0.46, tic2=0.86),
    "MN_AttenteB": dict(tic1=0.42, tic2=1.08),
    "MN_Retour_1": dict(tic=0.0),
    "MN_Retour_2": dict(tic=0.0),
    "MN_Swish_1": dict(sommet=0.04),
    "MN_Swish_2": dict(sommet=0.04),
    # avant_X : la lame se cale sur le premier manche juste avant que le second claque (choregraphie.py de l'agent des gestes) ;
    # c'est le petit « ka » de « ka-CLAC ». Mettre la même valeur que X, ou enlever la clé, pour un contact unique.
    # le choc du son de kill commun est à 0,050 dans son fichier ; les notes partent juste après, jamais dessus
    "MN_Kill_1": dict(notes=(0.110,)),
    "MN_Kill_2": dict(notes=(0.110, 0.190)),
    "MN_Kill_3": dict(notes=(0.110, 0.185, 0.260)),
    "MN_Kill_4": dict(notes=(0.110, 0.180, 0.250, 0.325)),
    "MN_Kill_5": dict(notes=(0.110, 0.175, 0.240, 0.305, 0.380)),
    "MN_Finisher": dict(lame=0.50, cloche=0.50, ailes=(0.55, 0.70, 0.85), pose=0.95, silence=(1.00, 1.50), FLAP=1.50,
                        ecailles=(1.70, 2.40)),
}
DUREES = {"MN_Sortie": 0.75, "MN_InspectA": 2.10, "MN_InspectB": 2.38, "MN_AttenteA": 0.95, "MN_AttenteB": 1.15,
          "MN_Retour_1": 0.15, "MN_Retour_2": 0.15, "MN_Swish_1": 0.40, "MN_Swish_2": 0.40,
          "MN_Kill_1": 0.60, "MN_Kill_2": 0.68, "MN_Kill_3": 0.75, "MN_Kill_4": 0.82, "MN_Kill_5": 0.90, "MN_Finisher": 2.60}
GAMME = ("D5", "E5", "F#5", "A5", "B5")

# ============================================================ LE MÉTAL DU MONARCH : (fréquence Hz, constante de temps s, poids)
# (les petits modes serrés viennent de graines fixes : la pièce est toujours la même)
OUVRE = [(742, .010, .34), (1185, .010, .48), (1730, .010, .55), (2300, .008, .42), (2610, .0130, 1.00), (2950, .008, .42), (3560, .006, .28),
         (4170, .006, .28), (5130, .0110, .80), (6380, .005, .26), (7560, .0035, .15)] + o.nuee_modes(71, 16, 1500, 7800, .0045, .26)
FERME = [(415, .010, .45), (640, .011, .70), (905, .012, 1.00), (1130, .008, .40), (1390, .008, .50), (1980, .005, .28),
         (2840, .0035, .11)] + o.nuee_modes(72, 9, 480, 2400, .0055, .24)
TIC = [(980, .005, .40), (1340, .005, .45), (1610, .006, .66), (2380, .0062, .90), (2760, .0045, .42), (3480, .0045, .42),
       (4720, .004, .32), (6150, .0025, .15)] + o.nuee_modes(73, 12, 1200, 6500, .0035, .28)


# La rugosité du contact est un tirage au sort : elle change le timbre d'une graine à l'autre. Chaque pièce garde donc SA graine
# (choisie parmi 80 en comparant le spectre mesuré au timbre voulu) ; d'un fichier à l'autre, seuls bougent la hauteur, le poids
# de chaque mode (1 dB) et le moment du rebond : c'est toujours le même couteau, jamais le même coup.
G_OUVRE, G_CLOS, G_TOUCHE = 55, 50, 5


def clac_ouvre(g, h=1.0, rebond=1.0, piece=None):
    """CLAC d'ouverture. Les deux manches ne butent jamais ensemble : 2,3 ms d'écart. Puis un tout petit rebond."""
    r, v = o.alea(piece or G_OUVRE), o.alea(g)
    M = o.varier(OUVRE, v)
    d = 0.16
    p = o.Piste(d)
    for t, a, hh, c in ((0.0, 1.0, 1.0, .00011), (0.0023, 0.62, 1.035, .00013)):
        p.poser(o.frappe(M, d, r, c, 0.55, hauteur=h * hh), t, 1.00 * a, "modes")
        p.poser(o.tic_bruit(r, 1500, 7800, .00032), t, 0.42 * a, "pointe")
    p.poser(o.tic_bruit(r, 420, 1900, .0026, 0.03), 0, 0.22, "épaisseur")
    p.poser(o.masse(265 * h, 172 * h, .011), 0, 0.19, "masse")
    for t, a, hh in ((0.0128 + v.uniform(-.001, .001), 0.20, 1.06), (0.0205 + v.uniform(-.001, .001), 0.085, 1.10)):
        p.poser(o.frappe(M[2:], 0.09, r, .00016, 0.4, hauteur=h * hh, duree=0.7), t, a * rebond, "rebond")
    return o.tasser(p.x, 6)


def clac_ferme(g, h=1.0, air=1.0, piece=None):
    """Clac sourd de fermeture : contact mou, pas d'aigus, l'air chassé entre les deux ailes, un rebond étouffé."""
    r, v = o.alea(piece or G_CLOS), o.alea(g)
    M = o.varier(FERME, v)
    d = 0.14
    p = o.Piste(d)
    p.poser(o.frappe(M, d, r, .00050, 0.22, hauteur=h), 0, 1.00, "modes")
    p.poser(o.tic_bruit(r, 600, 2600, .0009), 0, 0.30, "pointe")
    p.poser(o.masse(215 * h, 150 * h, .011), 0, 0.27, "masse")
    p.poser(o.paume(r, 0.08, .009, 240, 1100), 0.0004, 0.34 * air, "air chassé")
    p.poser(o.frappe(M, 0.08, r, .0006, 0.15, hauteur=h * 1.05, duree=0.7), 0.0145 + v.uniform(-.001, .001), 0.14, "rebond")
    return o.tasser(p.x, 6)


def tic(g, h=1.0, poids=0.10, piece=None):
    """Une aile touche la lame : petit, net, léger."""
    r, v = o.alea(piece or G_TOUCHE), o.alea(g)
    M = o.varier(TIC, v, 1.5)
    d = 0.09
    p = o.Piste(d)
    p.poser(o.frappe(M, d, r, .00016, 0.45, hauteur=h), 0, 0.85, "modes")
    p.poser(o.tic_bruit(r, 1300, 6000, .00035), 0, 0.42, "pointe")
    p.poser(o.masse(330 * h, 230 * h, .007), 0, poids, "masse")
    p.poser(o.frappe(M, 0.05, r, .0002, 0.3, hauteur=h * 1.04, duree=0.6), 0.0095 + v.uniform(-.001, .001), 0.13, "rebond")
    return o.tasser(p.x, 6)


def choc_mat(g):
    """Le manche rentre dans la paume : chair, un peu de poids, à peine de métal."""
    r = o.alea(g)
    p = o.Piste(0.13)
    p.poser(o.paume(r, 0.11, .012, 120, 820), 0, 1.0, "chair")
    p.poser(o.masse(168, 112, .014), 0, 0.50, "masse")
    p.poser(o.frappe(FERME[:4], 0.08, r, .0007, 0.15, duree=0.6), 0.0006, 0.20, "manche")
    return o.norm(p.x)


def souffle(g, d, pic, f0, f1, f2, chute=None):
    """L'air du geste : bande qui monte jusqu'au sommet puis redescend."""
    r = o.alea(g)
    n = o.N(d)

    def c(t):
        u = min(max(t / d, 0), 1)
        k = pic / d
        return f0 * (f1 / f0) ** (u / k) if u < k else f1 * (f2 / f1) ** ((u - k) / (1 - k))
    y = o.regler_forme(o.bruit_mobile(r, d, c, 0.9), o.cloche(n, pic, pic, chute or (d - pic) * 0.3))
    return y * np.clip((n - np.arange(n)) / o.N(min(0.03, d * 0.2)), 0, 1)


def pivot(g, d, n0, n1, force=1.0):
    """Le cliquetis des axes pendant que les manches tournent : de tout petits accrocs, dont la cadence suit la vitesse."""
    r = o.alea(g)
    p = o.Piste(d + 0.04)
    t = 0.0
    while t < d:
        u = t / d
        p.poser(o.frappe(TIC[1:5], 0.03, r, .00020, 0.4, hauteur=r.uniform(0.94, 1.08), duree=0.45), t, r.uniform(0.35, 1.0) * force)
        t += 1 / (n0 + (n1 - n0) * u) * r.uniform(0.7, 1.3)
    return p.x


# ---- les niveaux entre les événements d'un même fichier (1 = le CLAC)
G_TIC, G_FERME, G_PAUME, G_AILE, G_SOIE, G_AIR, G_PIVOT = 0.36, 0.80, 0.34, 0.064, 0.034, 0.055, 0.026


def battement(p, t, g, k=1.0):
    """Un battement du monarque : l'aile dont le sommet tombe à t."""
    p.poser(o.aile(o.alea(g), 0.10, 0.030, 1.2, 0.10), t - 0.030, G_AILE * k, "aile")
    p.poser(o.soie(o.alea(g + 1), 0.085, 0.030), t - 0.030, G_SOIE * k, "froissement")


def avant(p, I, cle, g, ouvre=True, k=1.0):
    """Le petit contact qui précède le grand, s'il y en a un."""
    if I.get("avant_" + cle, I[cle]) < I[cle]:
        y = clac_ouvre(g, 0.95, 0.0) if ouvre else clac_ferme(g, 1.10, 0.5)
        p.poser(y, I["avant_" + cle], 0.24 * k, "premier contact")


# ============================================================ LES GESTES
def sortie():
    I = INSTANTS["MN_Sortie"]
    p = o.Piste(DUREES["MN_Sortie"])
    p.poser(souffle(101, 0.20, 0.050, 380, 900, 420), I["depart"] - 0.006, G_AIR, "souffle")
    battement(p, I["aile1"], 103)
    battement(p, I["aile2"], 105, 1.1)
    p.poser(tic(107), I["tic"], G_TIC, "tic")
    d = I["CLAC"] - I["tic"] - 0.02                                        # le grand fouet : l'air et les axes, jusqu'au CLAC
    p.poser(souffle(109, d + 0.02, d * 0.82, 420, 1300, 900, 0.02), I["tic"] + 0.02, G_AIR * 1.15, "fouet")
    p.poser(pivot(111, d - 0.02, 45, 110), I["tic"] + 0.025, G_PIVOT, "axes")
    avant(p, I, "CLAC", 112)
    p.poser(clac_ouvre(113), I["CLAC"], 1.0, "CLAC")
    p.poser(choc_mat(115), I["paume"], G_PAUME, "paume")
    return p


def inspect_a():
    I = INSTANTS["MN_InspectA"]
    p = o.Piste(DUREES["MN_InspectA"])
    p.poser(souffle(201, I["tic"] - 0.12, 0.10, 380, 850, 600), 0.12, G_AIR * 0.8, "souffle")
    p.poser(pivot(202, 0.13, 40, 90), I["tic"] - 0.14, G_PIVOT, "axes")
    p.poser(tic(203, 0.97), I["tic"], G_TIC, "tic")
    battement(p, I["aile"], 205, 1.2)
    p.poser(souffle(207, 0.14, 0.11, 380, 800, 600, 0.02), I["ferme"] - 0.145, G_AIR * 0.8, "souffle")
    avant(p, I, "ferme", 208, False)
    p.poser(clac_ferme(209), I["ferme"], G_FERME, "clac sourd")
    p.poser(souffle(211, 0.32, 0.15, 340, 980, 380), I["souffle"] - 0.15, G_AIR * 1.5, "tour")
    p.poser(choc_mat(212), I["pose"], G_PAUME * 0.30, "il retombe dans la main")
    d = 0.30
    p.poser(souffle(213, d, d * 0.88, 380, 1300, 900, 0.02), I["CLAC"] - d - 0.004, G_AIR * 1.25, "fouet")
    p.poser(pivot(215, d - 0.03, 35, 115), I["CLAC"] - d, G_PIVOT, "axes")
    avant(p, I, "CLAC", 216)
    p.poser(clac_ouvre(217), I["CLAC"], 1.0, "CLAC")
    p.poser(tinte(219), I["tinte"], 0.065, "tintement")
    p.poser(souffle(221, 0.24, 0.12, 420, 1050, 500), I["CLAC"] + 0.02, G_AIR * 0.7, "roulis")
    p.poser(choc_mat(223), I["paume"], G_PAUME, "paume")
    return p


def tinte(g):
    """Léger tintement : l'or et l'acier passent dans la lumière. Deux petites lames de verre, attaque douce, court."""
    r = o.alea(g)
    p = o.Piste(0.22)
    p.poser(o.lame_bois_verre(o.hz("D6"), 0.22, r, 0.40, 1.3, 0.7), 0, 0.8)
    p.poser(o.lame_bois_verre(o.hz("A6"), 0.20, r, 0.35, 1.3, 0.1), 0.022, 0.5)
    return o.norm(p.x)


def inspect_b():
    I = INSTANTS["MN_InspectB"]
    p = o.Piste(DUREES["MN_InspectB"])
    p.poser(souffle(301, 0.15, 0.11, 380, 850, 600, 0.02), I["tic"] - 0.155, G_AIR * 0.8, "souffle")
    p.poser(pivot(302, 0.12, 40, 90), I["tic"] - 0.13, G_PIVOT, "axes")
    p.poser(tic(303, 1.02), I["tic"], G_TIC, "tic")
    p.poser(clac_ferme(305, 1.03), I["ferme1"], G_FERME * 0.9, "clac sourd")
    for i, k in ((1, 0.9), (2, 1.15)):                                     # la chrysalide frémit : deux petits coups d'aile fermée
        t = I["fremit%d" % i]
        p.poser(o.aile(o.alea(307 + i), 0.07, 0.020, 0.8, 0.14), t - 0.020, G_AILE * k, "frémissement")
    for i, k in ((1, 0.85), (2, 1.0)):
        p.poser(tic(309 + i, 0.90, 0.3), I["touche%d" % i], 0.055 * k, "les ailes se retouchent")
    battement(p, I["aile"], 313, 1.2)
    p.poser(souffle(315, 0.15, 0.12, 400, 1100, 800, 0.02), I["clac"] - 0.155, G_AIR, "fouet")
    avant(p, I, "clac", 316, True, 0.66)
    p.poser(clac_ouvre(317, 1.03), I["clac"], 0.66, "clac")
    p.poser(tic(319, 1.0), I["tic2"], G_TIC, "tic")
    p.poser(clac_ferme(321, 0.97), I["ferme2"], G_FERME * 0.9, "clac sourd")
    d = I["CLAC"] - I["ferme2"] - 0.045
    p.poser(souffle(323, d, d * 0.86, 420, 1350, 900, 0.02), I["CLAC"] - d - 0.004, G_AIR * 1.25, "fouet")
    p.poser(pivot(325, d - 0.03, 45, 120), I["CLAC"] - d, G_PIVOT, "axes")
    p.poser(clac_ouvre(327), I["CLAC"], 1.0, "CLAC")
    p.poser(souffle(329, 0.26, 0.13, 420, 1050, 480), I["CLAC"] + 0.02, G_AIR * 0.9, "roulis")
    p.poser(choc_mat(331), I["paume"], G_PAUME, "paume")
    return p


def attente(v):
    I = INSTANTS["MN_Attente" + v]
    p = o.Piste(DUREES["MN_Attente" + v])
    r0 = 401 if v == "A" else 501
    if v == "A":
        p.poser(o.aile(o.alea(r0), 0.12, 0.05, 1.0, 0.12), I["tic1"] - 0.27, 0.10, "aile")
        p.poser(tic(r0 + 1, 0.95), I["tic1"], 0.9, "tic")
        p.poser(o.aile(o.alea(r0 + 2), 0.12, 0.05, 1.0, 0.12), I["tic2"] - 0.27, 0.09, "aile")
        p.poser(tic(r0 + 3, 1.01), I["tic2"], 0.74, "tic")
    else:
        p.poser(souffle(r0, 0.24, 0.13, 320, 620, 400), I["tic1"] - 0.25, 0.06, "aile qui se ferme")
        p.poser(tic(r0 + 1, 0.88, 0.3), I["tic1"], 0.80, "tic")
        p.poser(souffle(r0 + 2, 0.34, 0.17, 300, 560, 340), I["tic1"] + 0.06, 0.05, "la lame plonge")
        p.poser(tic(r0 + 3, 1.05), I["tic2"], 0.85, "tic")
    return p


def retour(v):
    p = o.Piste(DUREES["MN_Retour_%d" % v])
    p.poser(tic(601 + v, 1.0 if v == 1 else 1.05, 0.25), 0, 0.75, "tic")
    p.poser(clac_ouvre(611 + v, 1.04 if v == 1 else 1.09, 0.5), 0, 0.42, "clac léger")
    return p


def swish(v):
    """Le coup fend l'air. Même corps que le swish du Classic (400 à 1 100 Hz devant, un voile clair), puis un souffle d'aile."""
    I = INSTANTS["MN_Swish_%d" % v]
    d, s = DUREES["MN_Swish_%d" % v], I["sommet"]
    r = o.alea(700 + 10 * v)
    n = o.N(d)
    fc = (760, 715)[v - 1]
    p = o.Piste(d)
    forme = o.cloche(n, s, s * 0.98, (0.026, 0.029)[v - 1])
    corps = o.bruit_mobile(r, d, lambda t: fc * (0.62 + 0.38 * min(max(t / s, 0), 1)) * max(0.55, np.exp(-max(t - s, 0) / 0.16)), 0.50, 0.22)
    p.poser(o.regler_forme(corps, forme), 0, 1.0, "corps")
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), 1300, 3000, 0.4), forme), 0, 0.045, "présence")
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), 4800, 11000, 0.4), o.cloche(n, s * 0.95, s * 0.9, 0.026)), 0, 0.62, "voile")
    t = s + 0.085                                                           # la traînée : un battement d'aile, puis de la soie
    p.poser(o.aile(o.alea(705 + 10 * v), 0.15, 0.045, 1.4, 0.10), t, 0.105, "aile")
    p.poser(o.soie(o.alea(706 + 10 * v), 0.20, 0.07), t + 0.01, 0.035, "froissement")
    return p


def kill(k):
    """La signature du rang k : k notes qui montent, chacune portée par un battement d'aile. La dernière tient."""
    I = INSTANTS["MN_Kill_%d" % k]
    d = DUREES["MN_Kill_%d" % k]
    p = o.Piste(d)
    ts = I["notes"]
    for i, t in enumerate(ts):
        der = i == len(ts) - 1
        r = o.alea(800 + 20 * k + i)
        f = o.hz(GAMME[i])
        a = 1.0 if der else 0.60 + 0.06 * i
        p.poser(o.lame_bois_verre(f, d - t, r, 1.15 if der else 0.32, 0.85), t, a, "note " + GAMME[i])
        if der and k >= 3:                                                  # l'octave grave arrondit la fin, sans l'alourdir
            p.poser(o.lame_bois_verre(f / 2, d - t, r, 0.9, 0.2, 0.0), t, 0.10 * (k - 2), "octave grave")
        p.poser(o.aile(o.alea(810 + 20 * k + i), 0.085, 0.024, 1.0, 0.10), t - 0.003, 0.26 if der else 0.20, "aile")
    if k == 5:                                                              # le 5 : l'accord reste ouvert un instant (ré, la)
        p.poser(o.lame_bois_verre(o.hz("D5"), d - ts[-1], o.alea(899), 1.0, 0.5, 0.0), ts[-1] + 0.004, 0.30, "accord ré")
        p.poser(o.lame_bois_verre(o.hz("A5"), d - ts[-1], o.alea(898), 1.0, 0.5, 0.0), ts[-1] + 0.008, 0.26, "accord la")
    return p


def finisher():
    """BUTTERFLY EFFECT. Tout petit papillon ; un vrai silence (des zéros) ; un seul flap ; un souffle énorme et rond."""
    I = INSTANTS["MN_Finisher"]
    d = DUREES["MN_Finisher"]
    p = o.Piste(d)
    # la lame passe devant (le geste coupFinisher n'a pas de son à lui) : un souffle fin, qui s'arrête au tintement
    p.poser(souffle(901, 0.24, 0.17, 380, 1000, 500, 0.022), I["lame"] - 0.17, 0.085, "la lame passe")
    p.poser(o.lame_bois_verre(o.hz("A5"), 0.30, o.alea(903), 0.22, 0.22, 1.2), I["cloche"], 0.150, "cloche de bois")
    for i, t in enumerate(I["ailes"]):
        p.poser(o.aile(o.alea(905 + i), 0.075, 0.020, 0.45, 0.16), t - 0.020, (0.190, 0.160, 0.165)[i], "petite aile")
    r = o.alea(909)
    p.poser(o.frappe([(520, .006, 1), (830, .005, .6), (1340, .003, .3)], 0.04, r, .0006, 0.2), I["pose"], 0.100, "il se pose")
    a, b = I["silence"]
    na, nf = o.N(a), o.N(0.022)
    p.x[na - nf:na] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, nf))
    p.x[na:] = 0.0                                                         # tout ce qui traîne est coupé : le vrai silence
    # ---- LE FLAP
    F = I["FLAP"]
    q = o.Piste(d - F)
    r = o.alea(921)
    n = len(q.x)
    t = np.arange(n) / o.SR
    q.poser(o.masse(158, 74, .070, 0.45, 0.030), 0, 0.85, "flap : poids")
    q.poser(o.norm(o.causal(r.standard_normal(n), 130, 900, 2) * (1 - np.exp(-t / .0022)) * np.exp(-t / .034)), 0, 0.95, "flap : toile")
    q.poser(o.norm(o.causal(r.standard_normal(n), 900, 3400, 2) * (1 - np.exp(-t / .0012)) * np.exp(-t / .013)), 0, 0.30, "flap : claquement")
    # ---- LE SOUFFLE : il gonfle derrière le flap, puis il s'éloigne (il baisse, et il s'assombrit)
    mont = np.clip((t - 0.015) / 0.11, 0, 1)
    env = np.sin(0.5 * np.pi * mont) ** 2 * np.exp(-np.maximum(t - 0.16, 0) / 0.30)
    houle = 1 + 0.14 * np.sin(2 * np.pi * 4.3 * t + 0.6) * np.clip((t - 0.2) / 0.2, 0, 1)

    def c(tt):
        return 360 + 380 * np.exp(-((tt - 0.13) / 0.10) ** 2) if tt < 0.13 else 210 + 530 * np.exp(-(tt - 0.13) / 0.34)
    q.poser(o.regler_forme(o.bruit_mobile(r, n / o.SR, c, 1.05), env * houle, 0.03), 0, 1.35, "souffle rond")
    q.poser(o.regler_forme(o.bande(r.standard_normal(n), 55, 150, 0.3), env, 0.05), 0, 0.40, "souffle grave")
    q.poser(o.regler_forme(o.bande(r.standard_normal(n), 900, 2600, 0.4), env * np.exp(-t / 0.22), 0.03), 0, 0.24, "souffle clair")
    q.poser(o.soie(o.alea(925), 0.5, 0.12, 2200, 5000), 0.0, 0.050, "froissement")
    # ---- LES ÉCAILLES : elles tintent très bas, de moins en moins
    e0, e1 = I["ecailles"]
    r = o.alea(931)
    notes = [o.hz(x) for x in ("D6", "E6", "F#6", "A6", "B6", "D7")]
    for i in range(24):
        u = (i + r.uniform(0, 0.9)) / 24
        q.poser(o.lame_bois_verre(notes[int(r.integers(0, 6))], 0.16, r, 0.28, 1.4, 0.05), e0 - F + (e1 - e0) * u ** 1.25,
                0.034 * (1 - 0.65 * u) * r.uniform(0.5, 1.0), "écaille")
    p.poser(q.x, F, 1.0, "FLAP et suite")
    p.detail = q
    return p


SONS = {"MN_Sortie": sortie, "MN_Swish_1": lambda: swish(1), "MN_Swish_2": lambda: swish(2),
        "MN_Retour_1": lambda: retour(1), "MN_Retour_2": lambda: retour(2), "MN_InspectA": inspect_a, "MN_InspectB": inspect_b,
        "MN_AttenteA": lambda: attente("A"), "MN_AttenteB": lambda: attente("B"),
        "MN_Kill_1": lambda: kill(1), "MN_Kill_2": lambda: kill(2), "MN_Kill_3": lambda: kill(3), "MN_Kill_4": lambda: kill(4),
        "MN_Kill_5": lambda: kill(5), "MN_Finisher": finisher}

# ============================================================ NIVEAUX. jeu = ce qu'on veut entendre en jeu (sonie de la plus forte
# fenêtre de `fen` s, réglage des effets à 1, comme les mesures du Classic) ; crete = crête du fichier. Le volume conseillé s'en déduit.
JEU = {"MN_Sortie": (-17.0, .1), "MN_InspectA": (-18.5, .1), "MN_InspectB": (-18.5, .1), "MN_Swish_1": (-19.6, .1), "MN_Swish_2": (-19.6, .1),
       "MN_Retour_1": (-25.0, .1), "MN_Retour_2": (-25.0, .1), "MN_AttenteA": (-29.0, .1), "MN_AttenteB": (-29.0, .1),
       "MN_Kill_1": (-19.0, .4), "MN_Kill_2": (-18.1, .4), "MN_Kill_3": (-17.3, .4), "MN_Kill_4": (-16.6, .4), "MN_Kill_5": (-16.0, .4),
       "MN_Finisher": (-10.4, .4)}
VOL_KILL = 0.85                                    # un seul volume pour les cinq : la montée est dans les fichiers
SALLE = {"MN_Finisher": None}                      # (sa queue remplirait le silence)


def fabriquer(nom):
    p = SONS[nom]()
    x = p.x
    if nom not in SALLE:
        x = o.salle(x, o.alea(5000 + sum(map(ord, nom))), envoi=0.10 if "Kill" in nom else 0.06)
    if "Kill" in nom:
        cible, fen = JEU[nom]
        y = o.finir(x, cible - o.db(VOL_KILL), fen, crete=-1.0, queue=0.10)
    elif nom == "MN_Finisher":
        y = o.finir(x, crete=-1.0, queue=0.12, pointes=2.0)
        a, b = INSTANTS[nom]["silence"]
        y[o.N(a):o.N(b)] = 0.0                                             # les filtres à phase nulle ne doivent rien y laisser
    else:
        y = o.finir(x, crete=-3.0 if "Swish" in nom else -1.5, hi=12500 if "Swish" in nom else 9500, queue=0.05 if "Swish" in nom else 0.02,
                    pointes=0.0 if "Swish" in nom else 3.5)
    return y, p


def volume(nom, x):
    if "Kill" in nom:
        return VOL_KILL
    cible, fen = JEU[nom]
    return float(np.round(o.lin(cible - o.sonie_max(x, fen)), 2))


# ============================================================ CONTRÔLES ET SONS.md
CONTACTS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(ICI))), "blender", "couteaux", "monarch", "gestes", "contacts.json")
LANCER = {"MN_Sortie": "0,000 s de la sortie", "MN_InspectA": "0,000 s de l'inspection A", "MN_InspectB": "0,000 s de l'inspection B",
          "MN_AttenteA": "0,000 s de l'attente A", "MN_AttenteB": "0,000 s de l'attente B", "MN_Swish_1": "0,187 s du coup 1",
          "MN_Swish_2": "0,189 s du coup 2", "MN_Retour_1": "0,670 s du coup 1", "MN_Retour_2": "0,660 s du coup 2",
          "MN_Finisher": "0,000 s du finisher (l'instant du kill)"}


def comparer_contacts():
    """contacts.json (agent des gestes) contre INSTANTS : chaque contact doit avoir le sien, à 5 ms près."""
    if not os.path.exists(CONTACTS):
        return ["contacts.json n'existe pas : instants de la direction artistique."], 0
    C = json.load(open(CONTACTS, encoding="utf-8"))
    L, mauvais = [], 0
    for nom, liste in C.items():
        if nom.startswith("_") or nom not in INSTANTS:
            continue
        dits = [t for v in INSTANTS[nom].values() for t in (v if isinstance(v, tuple) else (v,))]
        for t, quoi in liste:
            e = min(dits, key=lambda u: abs(u - t)) - t
            if abs(e) > 0.005:
                mauvais += 1
                L.append("%s : « %s » à %.3f s, le plus proche chez nous est à %+.0f ms" % (nom, quoi, t, e * 1000))
    n = sum(len(v) for k, v in C.items() if k in INSTANTS)
    return ["contacts.json : %d contacts sur %d à 5 ms près." % (n - mauvais, n)] + L, mauvais


def melange():
    """Le son de kill commun et la signature, additionnés aux volumes du jeu (réglage des effets : 0,8)."""
    k = o.lire(KILL_COMMUN) * 1.5 * 0.8
    L = ["| Mélange réel | Crête du kill seul | Crête de la somme | Sonie kill (400 ms) | Sonie signature | Écart | La note ressort de | Le kill garde (choc / anneau) |",
         "|---|---|---|---|---|---|---|---|"]

    def nv(x, a, b, lo, hi):
        return 10 * np.log10(np.mean(o.bande(x, lo, hi, .06)[o.N(a):o.N(b)] ** 2) + 1e-12)
    for n in range(1, 6):
        s = np.pad(o.lire(os.path.join(ICI, "MN_Kill_%d.wav" % n)) * VOL_KILL * 0.8, (0, len(k)))[:len(k)]
        t, f = INSTANTS["MN_Kill_%d" % n]["notes"][-1], o.hz(GAMME[n - 1])
        L.append("| kill commun + `MN_Kill_%d` | %.2f | %.2f | %.1f | %.1f | %.1f dB | %.0f dB | %.0f / %.0f dB |" % (
            n, o.db(abs(k).max()), o.db(abs(k + s).max()), o.sonie_max(k, .4), o.sonie_max(s, .4), o.sonie_max(s, .4) - o.sonie_max(k, .4),
            nv(s, t, t + .05, f * .96, f * 1.04) - nv(k, t, t + .05, f * .96, f * 1.04), nv(k, .04, .10, 30, 1e4) - nv(s, .04, .10, 30, 1e4),
            nv(k, .06, .5, 2540, 2740) - nv(s, .06, .5, 2540, 2740)))
    f = o.lire(os.path.join(ICI, "MN_Finisher.wav"))
    f = f * volume("MN_Finisher", f) * 0.8
    tout = f.copy()
    s = o.lire(os.path.join(ICI, "MN_Kill_5.wav")) * VOL_KILL * 0.8
    tout[:len(k)] += k
    tout[:len(s)] += s
    a, b = INSTANTS["MN_Finisher"]["silence"]
    return L, ["Tout ensemble (kill commun + `MN_Kill_5` + `MN_Finisher`, réglage 0,8) : crête %.2f dBFS, soit celle du kill commun seul ; au flap %.2f dBFS ; "
               "dans le silence (%.2f à %.2f s) le plus fort échantillon vaut %g." % (o.db(abs(tout).max()), o.db(abs(tout[o.N(1.5):]).max()), a, b, abs(tout[o.N(a):o.N(b) - 1]).max())]


def ecrire_md():
    noms = list(SONS)
    T, D, pa, ps, hasard = o.tableau(noms, ICI, INSTANTS, volume, JEU)
    M, tout = melange()
    C, _ = comparer_contacts()
    L = ["# Sons du WINGBEAT (id interne : Monarch)", ""] + o.ENTETE + ["", "## Niveaux", ""] + T \
        + ["", "Quand les lancer : " + " ; ".join("`%s` à %s" % kv for kv in LANCER.items()) + " ; `MN_Kill_1` à `_5` en même temps que le kill commun,"
           " rang = kills de la série (5 et plus : le 5).", "", "## Référence : le Classic", ""] + o.tableau_classic() \
        + ["", "## Équité des coups dans l'air", ""] + o.tableau_swishs(("MN_Swish_1", "MN_Swish_2"), ICI, volume) \
        + ["", "## Kill : la somme des deux fichiers", ""] + M + [""] + tout \
        + ["", "## Instants", "", "Pire écart : attaque %.0f ms (%s), sommet de souffle %.0f ms (%s). Un instant tiré au hasard tomberait juste (à 5 ms) %.0f fois sur 100." % (*pa, *ps, hasard),
           ""] + C + [""] + D + [""]
    open(os.path.join(ICI, "SONS.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L))
    print("SONS.md : pire attaque %.0f ms (%s), pire sommet %.0f ms (%s)" % (*pa, *ps))
    print("\n".join(C))


if __name__ == "__main__":
    noms = [a for a in sys.argv[1:] if a in SONS] or list(SONS)
    for nom in noms:
        x, p = fabriquer(nom)
        o.ecrire(os.path.join(ICI, nom + ".wav"), x)
        x = o.lire(os.path.join(ICI, nom + ".wav"))
        ts = []
        for k, v in INSTANTS[nom].items():
            ts += list(v) if isinstance(v, tuple) else [v]
        o.image(x, os.path.join(ICI, nom + ".png"), ts)
        si = o.sifflement(x)
        print("%-12s %.2f s crete %5.1f rms %6.1f smax100 %6.1f smax400 %6.1f | <200 %3.0f 200-1k %3.0f 1-2.5k %3.0f 2.5-5k %3.0f 5-8k %3.0f >8k %5.2f %% centre %4.0f | siffl %2.0f dB %4.0f Hz %.3f s | volume %.2f"
              % (nom, len(x) / o.SR, o.db(abs(x).max()), o.db(np.sqrt(np.mean(x ** 2))), o.sonie_max(x), o.sonie_max(x, .4), o.part(x, 0, 200),
                 o.part(x, 200, 1000), o.part(x, 1000, 2500), o.part(x, 2500, 5000), o.part(x, 5000, 8000), o.part(x, 8000, 22050), o.centre(x), *si, volume(nom, x)))
        print("      attaques à l'aveugle : " + "  ".join("%.3f(%.0f)" % a for a in o.attaques(x, 300, 9000)))
        if "--couches" in sys.argv:
            print(p.bilan())
            if hasattr(p, "detail"):
                print("      -- le flap et la suite"), print(p.detail.bilan())
    if all(os.path.exists(os.path.join(ICI, n + ".wav")) for n in SONS):
        ecrire_md()
