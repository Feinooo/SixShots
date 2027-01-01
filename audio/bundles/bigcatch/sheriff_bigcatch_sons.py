# -*- coding: utf-8 -*-
"""
SIX SHOTS : tous les sons du Sheriff BIG CATCH (EPIC), le grand frère du couteau : un leurre de pêche verni qui a mordu un canon d'acier.
100 % synthèse numpy, faits maison. Aucun enregistrement, aucune mélodie connue, aucun son repris d'un jeu.

  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B audio/bundles/bigcatch/sheriff_bigcatch_sons.py [noms...]
      --couches   énergie de chaque couche     --md   SONS.md et contacts.json seuls, à partir des .wav
      --verif     en plus : bords, aigus, notes, couleur contre les autres skins, tir sous une détonation simulée

Écrit ici : <nom>.wav (mono, 44,1 kHz, 16 bits), <nom>.png, SONS.md, contacts.json. Les sons sont faits en parallèle (quelques secondes).

LA FAMILLE : les pièces du couteau sont importées telles quelles (../../couteaux/bigcatch/bigcatch_sons.py) : la dent du moulinet, l'arrêt du bois
verni et de l'anneau, la paume, la goutte. Le Sheriff y ajoute le POP, la mâchoire, le chien d'acier et le corps géant du finisher.
Pour déplacer un moment : la table INSTANTS. Pour un niveau : la table CIBLES. Puis relancer. Chaque élément a sa graine.
"""
import importlib.util, json, os, sys
from concurrent.futures import ProcessPoolExecutor
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.dirname(os.path.dirname(ICI))


def _charger(nom, *chemin):
    s = importlib.util.spec_from_file_location(nom, os.path.join(AUDIO, *chemin))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


bc = _charger("bigcatch_couteau", "couteaux", "bigcatch", "bigcatch_sons.py")
o = bc.o
SR, N, T, Piste, alea, norm = o.SR, o.N, o.T, o.Piste, o.alea, o.norm

# ============================================================ LES INSTANTS (secondes depuis le début du fichier)
# clé "s_..." : sommet d'un souffle (pas d'attaque nette) ; "i_..." : repère interne, pas un moment du contrat ; le reste : une attaque
INSTANTS = {
    "SB_Tir_Couche": dict(pop=0.0, machoire=0.090),
    "SB_Tir_Meca": dict(chien_abattu=0.0, chien_arme=0.120),
    "SB_Vide": dict(clic=0.0, pop_rate=0.080),
    "SB_Sortie": dict(s_fretille=(0.08, 0.19, 0.30), CLAC=0.400, nageoires=0.460, chien_arme=0.588),
    "SB_Recharge": dict(loquet=0.10, douilles=(0.36, 0.408, 0.456, 0.504, 0.552, 0.60), cartouches=(0.80, 0.90, 1.00, 1.10, 1.20, 1.30), FERME=1.36,
                        moulinet=1.45, i_cran1=1.523, cran2=1.70, chien_arme=1.80),
    "SB_Inspect": dict(s_leve=0.20, s_nage=(0.62, 1.03, 1.44), CLAC1=2.05, CLAC2=2.25, s_tour=2.80, ARRET=3.10, moulinet=3.25, dernier_cran=3.75, calee=4.05),
    "SB_Attente_Bulle": dict(gueule=0.30, PLOC=0.95, s_nageoires=(1.22, 1.38)),
    "SB_Attente_Sursaut": dict(secousses=(0.60, 0.70, 0.80), i_dent=1.12),
    "SB_Kill_1": dict(KILL=0.0, crans=(0.090,)),
    "SB_Kill_2": dict(KILL=0.0, crans=(0.085, 0.160)),
    "SB_Kill_3": dict(KILL=0.0, crans=(0.080, 0.150, 0.220)),
    "SB_Kill_4": dict(KILL=0.0, crans=(0.080, 0.145, 0.210, 0.275)),
    "SB_Kill_5": dict(KILL=0.0, crans=(0.080, 0.140, 0.200, 0.260, 0.320), PLOC=0.420),
    "SB_Finisher": dict(cercles=(0.0, 0.13, 0.27), JAILLIT=0.45, CLAC=0.70, dedans=(0.82, 0.95), PLOC=1.10, gouttes=(1.20, 1.29, 1.40), bulle=1.50, ROT=1.70),
}
DUREES = {"SB_Tir_Couche": .60, "SB_Tir_Meca": .20, "SB_Vide": .32, "SB_Sortie": .85, "SB_Recharge": 2.00, "SB_Inspect": 4.40, "SB_Attente_Bulle": 2.00,
          "SB_Attente_Sursaut": 1.60, "SB_Kill_1": .50, "SB_Kill_2": .50, "SB_Kill_3": .60, "SB_Kill_4": .70, "SB_Kill_5": 1.10, "SB_Finisher": 2.00}

# la gamme de la maison : le petit bois du moulinet du couteau est à 700 Hz = fa 5. Fa majeur pentatonique, une marche par cartouche / par kill
GAMME = ("F5", "G5", "A5", "C6", "D6", "F6")                               # recharge
GAMME_KILL = ("A5", "C6", "D6", "F6", "G6")                                # la même, plus haut : au combat il faut du clair

# ============================================================ LES MATIÈRES : (fréquence Hz, constante de temps s, poids)
ACIER = [(1180, .0110, .55), (1745, .0095, .80), (2420, .0080, 1.0), (3290, .0055, .60), (4480, .0035, .28)] + o.nuee_modes(191, 7, 1300, 5200, .0035, .20)
CULASSE = [(640, .0120, .70), (1010, .0105, 1.0), (1520, .0085, .85), (2230, .0065, .60), (3180, .0042, .30)] + o.nuee_modes(192, 7, 700, 4200, .0045, .20)
LAITON = [(2140, .020, .55), (2960, .018, 1.0), (4170, .011, .50), (5620, .006, .18)]
CREUX = [(415, .0150, 1.0), (1245, .0075, .42), (2075, .0042, .16)]        # le corps du leurre : un tuyau fermé, 1 - 3 - 5
VERNIS = [(1480, .0062, .70), (2110, .0052, 1.0), (2930, .0040, .80), (3870, .0026, .42), (5050, .0016, .18)]   # la couche dure : ce qui fait « tock »
GEANT = [(f * .43, tau * 3.3, a) for f, tau, a in bc.CORPS[:7]] + o.nuee_modes(193, 8, 210, 1900, .0125, .22)
CAVERNE = [(124, .058, 1.0), (372, .042, .74), (620, .029, .46), (868, .019, .26)]   # l'intérieur du leurre géant : tuyau fermé, 1 - 3 - 5 - 7


def niv(y, L):
    """Un élément posé à sa SONIE (plus forte fenêtre de 100 ms, pondération K) : L = 0 pour l'événement principal du fichier, -6 pour un plus discret...
    Les équilibres se règlent à l'oreille de la norme, pas à la crête."""
    return y * o.lin(L - o.sonie_max(y))


def pop(g, f0=180.0, f1=420.0, d=0.045, corps=0.30, levre=0.26, queue=0.010, vernis=0.34):
    """LE POP : la bouche creuse du leurre de surface claque l'air et l'eau. Une note qui MONTE, coupée net quand la poche se referme. Harmoniques
    impaires (tuyau fermé) : c'est ce qui le rend creux, et c'est ce qu'un téléphone entend. Devant, le « p » : deux lèvres de bois verni."""
    r = alea(g)
    D = d + queue * 7
    t = T(D)
    u = np.clip(t / d, 0, 1)
    ph = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (u ** 0.80)) / SR
    y = np.sin(ph) + .46 * np.sin(3 * ph + .3) + .26 * np.sin(5 * ph + .9) + .11 * np.sin(7 * ph + .2) + .07 * np.sin(2 * ph)
    e = (1 - np.exp(-t / .0007)) * (1 - .18 * u) * np.where(t > d, np.exp(-(t - d) / queue), 1.0)
    p = Piste(D + .03)
    p.poser(norm(y * e), 0, 1.0)
    p.poser(o.frappe(CREUX, .07, r, .00035, .2, hauteur=f1 / 420.0), 0, corps)
    p.poser(o.frappe(VERNIS, .05, r, .00013, .4), 0, vernis)
    p.poser(o.tic_bruit(r, 900, 4200, .0011), 0, levre)
    return norm(p.x)


def machoire(g, h=1.0, creux=0.45, acier=0.20, sec=1.0, vernis=0.35):
    """La mâchoire de bois verni qui claque sur le canon : le même bois que le couteau, sur une bouche vide."""
    v, r = alea(g), alea(bc.G_CORPS)
    p = Piste(.15)
    p.poser(o.frappe(o.varier(bc.CORPS, v), .13, r, .00020, .35, hauteur=h, duree=sec), 0, 1.0)
    p.poser(o.frappe(CREUX, .09, v, .0004, .15, hauteur=h * .93), 0, creux)
    p.poser(o.frappe(VERNIS, .05, v, .00012, .4, hauteur=h), 0, vernis)
    p.poser(o.tic_bruit(v, 900, 4200, .0006), 0, .30)
    p.poser(o.masse(215 * h, 140 * h, .012), 0, .24)
    p.poser(o.frappe(ACIER, .07, v, .00012, .3, hauteur=.94), .0005, acier)
    return o.tasser(p.x, 6)


def chien_arme(g, h=1.0, avant=0.010):
    """Le chien s'arme : deux crans d'acier, précis, montés dans du bois. L'instant est celui du DEUXIÈME ; avant : le premier, plus petit."""
    r = alea(g)
    p = Piste(.10)
    p.poser(o.frappe(bc.CLIQUET, .03, r, .00016, .4, hauteur=.86 * h), 0, .30)
    p.poser(o.frappe(o.varier(ACIER, r), .07, r, .00013, .4, hauteur=h), avant, .90)
    p.poser(o.frappe(bc.BOISERIE, .05, r, .0004, .15, hauteur=.84 * h), avant, .40)
    p.poser(o.masse(230, 150, .008), avant, .22)
    return o.tasser(p.x, 4)


def chien_abattu(g):
    """Le chien tombe : acier lourd sur acier, le moulinet avance d'une dent."""
    r = alea(g)
    p = Piste(.11)
    p.poser(o.frappe(o.varier(CULASSE, r), .09, r, .00016, .4), 0, 1.0)
    p.poser(o.masse(196, 112, .012), 0, .40)
    p.poser(o.tic_bruit(r, 900, 4200, .0007), 0, .36)
    p.poser(bc.dent(3, 1, .92), .0125, .40)
    return o.tasser(p.x, 5)


def cran(f, g, corps=0.5, tenue=1.0):
    """Un clic de moulinet ACCORDÉ : la dent du couteau, l'acier du barillet, et le petit bois (700 Hz) qui devient une note brève et ronde."""
    r = alea(g)
    d = .19
    t = T(d)
    h = (f / 698.5) ** .5
    p = Piste(d)
    p.poser(bc.dent(g, 1, h), 0, 1.0)
    p.poser(o.frappe(ACIER, .07, r, .00011, .35, hauteur=h, duree=1.35), 0, .55)
    g_ = f * (1 + .022 * np.exp(-t / .006))                                  # frappé, le bois part un rien trop haut et retombe : un bip, lui, ne bouge pas
    ph = 2 * np.pi * np.cumsum(g_) / SR
    b = sum(a * np.sin(k * ph) * np.exp(-t / (tau * tenue)) for k, tau, a in ((1, .0230, 1.0), (1.009, .0150, .45), (2.72, .0110, .50), (5.15, .0045, .22)))
    b *= np.clip((d - t) / .04, 0, 1)
    p.poser(norm(b * (1 - np.exp(-t / .0005))), 0, .58)
    p.poser(o.masse(f * .5, f * .36, .010, .06), 0, corps * .36)
    return o.tasser(p.x, 5)


def douille(g, h=1.0):
    """Une douille quitte le barillet : un petit tintement de laiton, mat, deux contacts."""
    r = alea(g)
    p = Piste(.10)
    M = o.varier(LAITON, r, 2.0)
    p.poser(o.frappe(M, .09, r, .00022, .3, hauteur=h, duree=.8), 0, 1.0)
    p.poser(o.frappe(bc.BOISERIE, .04, r, .0004, .2, hauteur=h), 0, .62)
    p.poser(o.frappe(M, .06, r, .0003, .2, hauteur=h * 1.03, duree=.5), .019 + r.uniform(-.003, .003), .30)
    return norm(p.x)


def nageoire(g, force=1.0, d=0.085, pic=0.022):
    """Une nageoire bat : une lame mince qui pousse l'air, et sa charnière de bois."""
    r = alea(g)
    p = Piste(d)
    p.poser(bc.souffle(g, d, pic, 340, 900, 450, d * .22, .8), 0, 1.0)
    p.poser(o.frappe(bc.BOISERIE, .03, r, .0006, .2, hauteur=.9), pic - .002, .40 * force)
    return p.x


def eventail(g):
    """Les nageoires s'ouvrent : un petit éventail verni, cinq nervures, puis la butée."""
    r = alea(g)
    p = Piste(.11)
    for i, t in enumerate((0, .0058, .0112, .0163, .0212)):
        p.poser(o.frappe(bc.CLIQUET, .022, r, .00018, .3, hauteur=.74 + .05 * i), t, .58 - .05 * i)
        p.poser(o.frappe(bc.BOISERIE, .03, r, .0004, .2, hauteur=.98 + .07 * i), t, .58 - .05 * i)
    p.poser(bc.souffle(g, .09, .018, 420, 1250, 600, .018, .8), 0, .34)
    return norm(p.x)


def filer(p, angles, pas, L, h0=1.0, vref=900.0, cale=.5, bord=.030):
    """Le moulinet file : un clic par dent, aux instants où l'angle la passe (comme le couteau). L : sonie de la partie la plus dense."""
    c = o.crans(angles, pas, cale)
    q = Piste(len(p.x) / SR)
    bc.moulinet(q, "", 1.0, c, h0=h0, vref=vref)
    p.poser(niv(q.x, L), 0, 1.0, "moulinet (%d clics)" % len(c))
    return c


# ============================================================ LES SONS
def tir_couche():
    """Sous la détonation : le pop, son poids, puis la mâchoire qui se referme. Aucune note qui dure, rien de pointu : on l'entend cent fois."""
    I = INSTANTS["SB_Tir_Couche"]
    p = Piste(DUREES["SB_Tir_Couche"])
    p.poser(niv(pop(1001), 0), I["pop"], 1.0, "POP")
    p.poser(niv(o.masse(168, 92, .020, .14), -9.5), 0, 1.0, "poids")
    p.poser(niv(bc.arret(1002), -7), 0, 1.0, "bois du couteau")
    p.poser(niv(machoire(1003, 1.10, .45, .18), -3), I["machoire"], 1.0, "mâchoire")
    n = N(.36)
    q = o.bande(alea(1004).standard_normal(n), 120, 440, .35) * (1 - np.exp(-T(.36) / .012)) * np.exp(-T(.36) / .060)
    p.poser(niv(q, -19), .030, 1.0, "queue")
    return p


def tir_meca():
    p = Piste(DUREES["SB_Tir_Meca"])
    p.poser(niv(chien_abattu(1101), 0), 0, 1.0, "chien abattu")
    p.poser(niv(chien_arme(1102), -3), INSTANTS["SB_Tir_Meca"]["chien_arme"] - .010, 1.0, "chien armé")
    return p


def vide():
    """Un clic sec, et le pop raté : il part à l'envers, il descend."""
    r = alea(1201)
    p, q = Piste(DUREES["SB_Vide"]), Piste(.12)
    q.poser(o.frappe(ACIER, .07, r, .00013, .4, hauteur=.92, duree=1.2), 0, .90)
    q.poser(o.frappe(bc.CORPS, .09, r, .0003, .25, hauteur=1.08), 0, .55)
    q.poser(o.tic_bruit(r, 1100, 4400, .0006), 0, .30)
    p.poser(niv(o.tasser(q.x, 4), 0), 0, 1.0, "clic d'acier, bois creux")
    p.poser(niv(pop(1202, 430, 215, .038, .20, .10, .008, .10), -7), INSTANTS["SB_Vide"]["pop_rate"], 1.0, "pop raté")
    return p


def sortie():
    I = INSTANTS["SB_Sortie"]
    p = Piste(DUREES["SB_Sortie"])
    for i, (t, a) in enumerate(zip(I["s_fretille"], (0, -.8, -1.6))):
        p.poser(niv(nageoire(1301 + i, 1.1, .10, .030), -7.5 + a), t - .030, 1.0, "il frétille")
        p.poser(niv(bc.goutte(1311 + i, 520 + 60 * i, 900 + 90 * i, .009, 0), -18 + a), t + .006, 1.0, "il frétille : humide")
    p.poser(niv(bc.souffle(1321, .36, .27, 260, 700, 420, .05), -17), 0, 1.0, "l'arme monte")
    q = Piste(.20)
    q.poser(niv(bc.arret(103), -3.5))
    q.poser(niv(machoire(1331, .94, .6, .26), -3))
    q.poser(niv(pop(1332, d=.036), -8), .001)
    q.poser(niv(bc.choc_mat(1333), -9), .002)
    p.poser(niv(o.tasser(q.x, 3), 0), I["CLAC"], 1.0, "CLAC : bois du couteau, mâchoire, petit pop, paume")
    p.poser(niv(eventail(1341), -5), I["nageoires"], 1.0, "nageoires")
    p.poser(niv(chien_arme(1351), -3), I["chien_arme"] - .010, 1.0, "chien armé")
    return p


def recharge():
    I = INSTANTS["SB_Recharge"]
    p = Piste(DUREES["SB_Recharge"])
    q = Piste(.16)
    q.poser(niv(o.frappe(ACIER, .06, alea(1401), .00014, .4, hauteur=1.06), -3))
    q.poser(niv(machoire(1402, .84, .8, .10, .8), -2), .002)
    p.poser(niv(q.x, -6.5), I["loquet"], 1.0, "loquet, le barillet bascule, la gueule s'ouvre")
    p.poser(niv(bc.souffle(1403, .22, .10, 280, 700, 400, .05), -19), .11, 1.0, "le barillet bascule : air")
    for i, t in enumerate(I["douilles"]):
        p.poser(niv(douille(1411 + i, (1.0, .93, 1.07, .97, 1.11, .90)[i]), -8.5 - (0, 1.2, .4, 1.5, .6, .9)[i]), t, 1.0, "douilles")
    for i, t in enumerate(I["cartouches"]):
        p.poser(niv(cran(o.hz(GAMME[i]), 1421 + i, .8), -5 + .3 * i), t, 1.0, "cartouches")
        p.poser(niv(o.masse(245, 165, .010), -15), t + .001, 1.0, "cartouches : au fond de la chambre")
    q = Piste(.20)
    q.poser(niv(bc.arret(1431, .90), -2))
    q.poser(niv(o.frappe(CULASSE, .09, alea(1432), .00014, .4, duree=1.2), -3.5))
    q.poser(niv(machoire(1433, .86, .7, .2), -5), .001)
    q.poser(niv(o.masse(172, 90, .020), -9))
    p.poser(niv(o.tasser(q.x, 3), 0), I["FERME"], 1.0, "TOUT SE REFERME : bois, acier, mâchoire, poids")
    filer(p, [(I["moulinet"] - .004, 4, "vif"), (I["cran2"], 120)], 10.0, -6, 1.0, 800)
    for t, L in ((I["i_cran1"], -10), (I["cran2"], -7)):
        p.poser(niv(cran(698.5, 1441, .8), L), t, 1.0, "moulinet : crans du barillet")
    p.poser(niv(chien_arme(1451), -5), I["chien_arme"] - .010, 1.0, "chien armé")
    return p


def inspect():
    I = INSTANTS["SB_Inspect"]
    p = Piste(DUREES["SB_Inspect"])
    p.poser(niv(bc.souffle(1501, .40, .20, 280, 760, 380, .07), -8.5), 0, 1.0, "on lève")
    p.poser(niv(o.frappe(bc.BOISERIE, .05, alea(1502), .0006, .2, hauteur=.8), -19), .21, 1.0, "on lève : bois")
    for i, t in enumerate(I["s_nage"]):                                      # il nage : un glissement, une nageoire qui rame, deux perles d'eau
        a, b, c = ((300, 820, 420), (980, 700, 330), (320, 1060, 520))[i]      # il ondule : un flanc monte, l'autre descend, le dernier va plus haut
        p.poser(niv(bc.souffle(1511 + i, .36, .17, a, b, c, .065, .30), -9), t - .17, 1.0, "il nage : glissement")
        p.poser(niv(nageoire(1521 + i, 1.2), -12.5), t - .020, 1.0, "il nage : nageoires")
        for j, dt in enumerate((.055, .100)):
            p.poser(niv(bc.goutte(1531 + 3 * i + j, 560 + 90 * ((i + j) % 3), 1000 + 130 * ((i + 2 * j) % 3), .010, 0), -16.5 - 2.5 * j), t + dt, 1.0, "il nage : perles")
    p.poser(niv(machoire(1541, 1.06, .75, .20), -1.2), I["CLAC1"], 1.0, "CLAC 1")
    q = Piste(.16)
    q.poser(niv(machoire(1542, .95, .85, .24), -1))
    q.poser(niv(pop(1543, d=.034), -7), .001)
    p.poser(niv(o.tasser(q.x, 4), 0), I["CLAC2"], 1.0, "CLAC 2 et petit pop")
    p.poser(niv(bc.souffle(1551, .62, I["s_tour"] - 2.46, 300, 940, 520, .10), -10), 2.46, 1.0, "le tour : air")
    p.poser(niv(bc.souffle(1552, .58, .30, 1500, 2300, 1700, .10, .30), -19), 2.48, 1.0, "le tour : l'anneau glisse")
    filer(p, [(2.45, 0, "lent"), (2.62, 50, "lin"), (I["ARRET"], 360)], 24.0, -9)
    q = Piste(.20)
    q.poser(niv(bc.arret(207), -1))
    q.poser(niv(bc.choc_mat(1553), -8), .012)
    p.poser(niv(o.tasser(q.x, 4), -1), I["ARRET"], 1.0, "ARRÊT : celui du couteau")
    filer(p, [(I["moulinet"] - .004, 7.0, "vif"), (I["dernier_cran"], 300)], 15.0, -3.5, 1.0, 1000)
    p.poser(niv(cran(698.5, 1441, .8), -5), I["dernier_cran"], 1.0, "dernier cran")
    q = Piste(.16)
    q.poser(niv(bc.choc_mat(1561), -2))
    q.poser(niv(machoire(1562, .88, .5, .15, .8), -3))
    p.poser(niv(q.x, -1.5), I["calee"], 1.0, "calée : paume et bois")
    return p


def attente_bulle():
    """Il ouvre la gueule (un petit baiser de bois), rien, puis la bulle éclate : ploc. Deux coups de nageoire, l'air de rien."""
    I = INSTANTS["SB_Attente_Bulle"]
    p = Piste(DUREES["SB_Attente_Bulle"])
    q = Piste(.14)
    q.poser(niv(o.frappe(bc.BOISERIE, .05, alea(1601), .0004, .2, hauteur=.86), -2))
    q.poser(niv(pop(1602, 150, 260, .040, .4, .08, .010, .22), -3), .002)
    p.poser(niv(q.x, -7), I["gueule"], 1.0, "la gueule s'ouvre")
    p.poser(niv(bc.goutte(1603, 420, 690, .012, 0), -20), .43, 1.0, "la bulle se détache")
    q = Piste(.22)
    q.poser(bc.goutte(1604, 480, 1080, .024, .26), 0, 1.0)
    q.poser(bc.goutte(1606, 960, 1900, .008, 0), .002, .22)
    q.poser(o.frappe(CREUX, .05, alea(1605), .0004, .2), 0, .22)
    q.poser(o.frappe(VERNIS, .04, alea(1607), .00014, .4), 0, .16)
    p.poser(niv(q.x, 0), I["PLOC"], 1.0, "PLOC")
    for i, t in enumerate(I["s_nageoires"]):
        p.poser(niv(nageoire(1611 + i, 1.5), -11 - 2 * i), t - .022, 1.0, "il cligne des nageoires")
    return p


def attente_sursaut():
    I = INSTANTS["SB_Attente_Sursaut"]
    p = Piste(DUREES["SB_Attente_Sursaut"])
    for i, (t, L, h) in enumerate(zip(I["secousses"], (0, -2.2, -4.8), (1.0, 1.10, 1.04))):
        q = Piste(.16)
        q.poser(niv(machoire(1701 + i, h, .55, .20, .9), 0))
        q.poser(niv(eventail(1711 + i), -7), .012)
        q.poser(niv(bc.choc_mat(1721 + i), -9), .004)
        p.poser(niv(o.tasser(q.x, 2), L), t, 1.0, "secousses : bois sec, nageoires, main")
    p.poser(niv(bc.dent(5, 1, .95), -13), I["i_dent"], 1.0, "une dent du moulinet, après coup")
    p.poser(niv(bc.souffle(1731, .34, .12, 300, 600, 340, .07), -19), .92, 1.0, "il se calme")
    return p


def kill(n):
    """Un pop franc qui mord, puis n crans de moulinet qui montent. Le 5e finit par un ploc plein."""
    nom = "SB_Kill_%d" % n
    I = INSTANTS[nom]
    p = Piste(DUREES[nom])
    h = 1 + .03 * (min(n, 4) - 1)
    q = Piste(.30)
    q.poser(niv(pop(1801, 180 * h, 420 * h, .056, .40, .42, .018, .80), 0))
    q.poser(niv(bc.arret(1802, 1.10 * h), -2.5), .0006)
    q.poser(niv(o.frappe(ACIER, .08, alea(1803), .00011, .35, hauteur=1.04, duree=1.5), -5), .0017)           # il mord l'acier du canon
    q.poser(niv(o.masse(172, 86, .026, .2), -8 + .5 * n))
    p.poser(niv(o.tasser(q.x, 7), (0, .3, .5, .8, 1.3)[n - 1]), 0, 1.0, "POP qui mord l'acier")
    for i, t in enumerate(I["crans"]):
        q = Piste(.20)
        q.poser(niv(cran(o.hz(GAMME_KILL[i]), 1811 + i, .6, 1.2), 0))
        if n >= 3:
            q.poser(niv(o.masse(225, 145, .014), -19 + .8 * n))
        p.poser(niv(q.x, -2.4 + .2 * n + .25 * i), t, 1.0, "crans")
    if n == 5:
        P = I["PLOC"]
        q = Piste(.50)
        q.poser(niv(bc.goutte(1821, 235, 560, .050, .14), 0))
        q.poser(niv(bc.goutte(1822, 470, 1060, .026, 0), -4), .003)
        q.poser(niv(o.masse(160, 84, .034, .2), -7))
        q.poser(niv(machoire(1823, .90, .8, .15), -5))
        p.poser(niv(o.tasser(q.x, 6), 1.8), P, 1.0, "PLOC plein")
        for dt, f0, L in ((.17, 700, -11), (.29, 880, -15)):
            p.poser(niv(bc.goutte(1824 + int(100 * dt), f0, f0 * 1.75, .015), L), P + dt, 1.0, "gouttes")
    return p


def rond_d_eau(g, f0, f1, tau):
    """L'eau s'ouvre : une grosse bulle grave et ronde, attaque molle ; ses harmoniques la portent jusqu'au téléphone."""
    t = T(tau * 6)
    ph = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * (1 - np.exp(-t / (tau * 1.1)))) / SR
    y = (np.sin(ph) + .46 * np.sin(2 * ph + .5) + .26 * np.sin(3 * ph + 1.1) + .12 * np.sin(4 * ph)) * (1 - np.exp(-t / .003)) * np.exp(-t / tau)
    return norm(y)


def rot(g):
    """Un rot de bulle, minuscule : huit petites bulles qui se bousculent (88 puis 60 par seconde) dans une bouche de bois qui se referme."""
    r = alea(g)
    p = Piste(.20)
    t, cad = .0, 88.0
    for i, a in enumerate((.55, .90, 1.0, 1.0, .92, .76, .54, .30)):
        u = i / 7
        f = 430 - 130 * u
        q = T(.030)
        y = (np.sin(2 * np.pi * f * (1 + .10 * q / .03) * q) + .50 * np.sin(2 * np.pi * (1010 - 330 * u) * q + .4) + .16 * np.sin(2 * np.pi * 1950 * q)) * np.exp(-q / (.0058 + .002 * u))
        p.poser(y * (1 - np.exp(-q / .0006)), t, a * r.uniform(.9, 1.1), "rot")
        t += 1 / (cad * r.uniform(.95, 1.05))
        cad *= .945
    return norm(p.x)


def finisher():
    """GULP. L'eau s'ouvre, trois ronds ; il jaillit, le moulinet s'emballe ; CLAC ; deux petits coups du dedans ; PLOC ; une bulle remonte ; pardon."""
    I, D = INSTANTS["SB_Finisher"], DUREES["SB_Finisher"]
    p = Piste(D)
    for i, (t, f0, f1, L) in enumerate(zip(I["cercles"], (172, 146, 122), (270, 236, 204), (-13, -11, -9.5))):
        p.poser(niv(rond_d_eau(1901 + i, f0, f1, .034 + .006 * i), L), t, 1.0, "l'eau s'ouvre : ronds")
    for i, (t, f0) in enumerate(zip(I["cercles"], (640, 560, 500))):            # une perle au bord de chaque rond
        p.poser(niv(bc.goutte(1906 + i, f0, f0 * 1.5, .012, .05), -19 + 1.5 * i), t + .004, 1.0, "l'eau s'ouvre : perles")
    p.poser(niv(bc.souffle(1905, .44, .34, 130, 330, 220, .04, .8), -17), 0, 1.0, "l'ombre passe")
    J, C = I["JAILLIT"], I["CLAC"]
    r = alea(1912)
    q = Piste(.30)
    q.poser(niv(rond_d_eau(1911, 170, 430, .046), 0))
    q.poser(niv(o.masse(150, 78, .026, .2), -7))
    q.poser(niv(o.causal(r.standard_normal(N(.24)), 450, 3400) * (1 - np.exp(-T(.24) / .0015)) * np.exp(-T(.24) / .030), -4))
    p.poser(niv(o.tasser(q.x, 5), -3.5), J, 1.0, "il jaillit : bosse d'eau et gerbe")
    for i in range(11):
        t = J + .016 + .20 * ((i + r.uniform(0, .7)) / 11) ** 1.25
        f = r.uniform(520, 1250)
        p.poser(niv(bc.goutte(1920 + i, f, f * r.uniform(1.5, 1.9), r.uniform(.008, .014), .05), -15 - .5 * i), t, 1.0, "il jaillit : gouttes")
    filer(p, [(J + .03, 0, "lin"), (J + .10, 70, "lin"), (J + .17, 190, "lin"), (C - .018, 345)], 20.0, -11, .96, 1700)
    p.poser(niv(bc.souffle(1913, C - J - .012, C - J - .045, 260, 1000, 760, .012, .8), -13), J, 1.0, "il monte, gueule ouverte")
    avant = p                                                                # un souffle retenu avant que la gueule se ferme : la pièce aussi se tait
    avant.x = o.salle(avant.x, alea(1915), envoi=.11, tau=.075)
    k, i0 = N(.008), N(C - .016)
    avant.x[i0:i0 + k] *= .5 + .5 * np.cos(np.linspace(0, np.pi, k))
    avant.x[i0 + k:] = 0
    p = Piste(D)
    q = Piste(.40)
    q.poser(niv(o.frappe(GEANT, .30, alea(1931), .00032, .35), 0))
    q.poser(niv(o.frappe(CAVERNE, .34, alea(1932), .0007, .1), -3))
    q.poser(niv(machoire(1933, .74, .5, .0, 1.3, .9), -1.0))
    q.poser(niv(o.frappe(VERNIS, .07, alea(1935), .00014, .4, hauteur=.72, duree=1.8), -7), .0008)
    q.poser(niv(o.masse(158, 66, .034, .26), -8))
    q.poser(niv(o.frappe(GEANT, .16, alea(1934), .0008, .2, hauteur=1.06, duree=.6), -11), .021)
    p.poser(niv(o.tasser(q.x, 8), 1.6), C, 1.0, "CLAC : bois géant, caverne, lèvres, poids")
    for i, t in enumerate(I["dedans"]):                                      # mat : on l'entend à travers la paroi
        y = o.frappe([(172, .021, .6), (318, .015, 1.0), (492, .0110, .95), (770, .0075, .60), (1060, .005, .22)], .12, alea(1941), .0008, .15, hauteur=(1.0, 1.12)[i])
        p.poser(niv(y, (-7, -7.5)[i]), t, 1.0, "du dedans")
    P = I["PLOC"]
    q = Piste(.45)
    q.poser(niv(bc.goutte(1951, 150, 410, .050, .10), 0))
    q.poser(niv(bc.goutte(1952, 310, 780, .032, 0), -3), .003)
    q.poser(niv(bc.goutte(1953, 680, 1450, .016, 0), -10), .046)
    q.poser(niv(o.masse(150, 76, .030, .24), -6))
    q.poser(niv(o.causal(alea(1954).standard_normal(N(.16)), 600, 3600) * np.exp(-T(.16) / .018), -10))
    p.poser(niv(o.tasser(q.x, 6), -.5), P, 1.0, "PLOC")
    for i, (t, f0, L) in enumerate(zip(I["gouttes"], (760, 940, 680), (-12, -14, -17))):
        p.poser(niv(bc.goutte(1961 + i, f0, f0 * 1.7, .015), L), t, 1.0, "gouttes")
    B, R = I["bulle"], I["ROT"]
    for i, dt in enumerate((0, .052, .098, .140)):
        p.poser(niv(bc.goutte(1971 + i, 300 + 75 * i, 450 + 120 * i, .013, .04), -17 + 1.5 * i), B + dt, 1.0, "la bulle remonte")
    q = Piste(.22)
    q.poser(niv(bc.goutte(1981, 760, 1500, .007, .5), -4))
    q.poser(niv(rot(1982), 0), .006)
    p.poser(niv(q.x, -7), R, 1.0, "elle éclate : LE ROT")
    p.x = o.salle(p.x, alea(1985), envoi=.11, tau=.075) + avant.x
    p.couches += avant.couches
    return p


SONS = {"SB_Tir_Couche": tir_couche, "SB_Tir_Meca": tir_meca, "SB_Vide": vide, "SB_Sortie": sortie, "SB_Recharge": recharge, "SB_Inspect": inspect,
        "SB_Attente_Bulle": attente_bulle, "SB_Attente_Sursaut": attente_sursaut, **{"SB_Kill_%d" % k: (lambda k=k: kill(k)) for k in range(1, 6)}, "SB_Finisher": finisher}

# ============================================================ NIVEAUX
MESURES = {"r150": lambda x: o.db(np.sqrt(np.mean(x[:N(.15)] ** 2))), "sonie": o.sonie, "s400": lambda x: o.sonie(x[:N(.4)]), "p400": lambda x: o.sonie_max(x, .4), "p100": o.sonie_max}
# (mesure, valeur visée, crête au plus). Calées sur le Pirate et le Mosquito, rôle par rôle (voir SONS.md)
CIBLES = {"SB_Tir_Couche": ("r150", -18.9, -8.0), "SB_Tir_Meca": ("r150", -17.1, -1.0), "SB_Vide": ("r150", -20.2, -2.3), "SB_Sortie": ("p100", -14.6, -2.5),
          "SB_Recharge": ("p100", -15.6, -3.0), "SB_Inspect": ("p100", -13.7, -2.0), "SB_Attente_Bulle": ("p100", -14.5, -3.5), "SB_Attente_Sursaut": ("p100", -14.0, -3.5),
          "SB_Kill_1": ("s400", -13.6, -1.0), "SB_Kill_2": ("s400", -12.5, -1.0), "SB_Kill_3": ("s400", -11.3, -1.0), "SB_Kill_4": ("s400", -10.4, -1.0),
          "SB_Kill_5": ("p400", -9.5, -1.0), "SB_Finisher": ("sonie", -17.0, -1.1)}
SALLE = {"SB_Finisher": (0.0, .075), "SB_Kill_5": (.10, .065), **{"SB_Kill_%d" % k: (.085, .058) for k in range(1, 5)}}               # (énergie renvoyée, constante de temps) ; sinon .05, .045. Le finisher a déjà la sienne


def finaliser(nom, x):
    """Petite pièce, puis le niveau visé sans dépasser la crête : s'il manque du corps, les pointes sont arrondies juste ce qu'il faut."""
    envoi, tau = SALLE.get(nom, (.05, .045))
    x = o.salle(x, alea(5000 + sum(map(ord, nom))), envoi=envoi, tau=tau)
    m, but, crete = CIBLES[nom]
    faire = lambda pointes: o.finir(x, crete=crete, hi=9000, queue=.03 if DUREES[nom] > .4 else .012, pointes=pointes)
    y, lo, hi = faire(0.0), 0.0, 12.0
    if MESURES[m](y) < but:
        for _ in range(9):
            mi = (lo + hi) / 2
            lo, hi = (mi, hi) if MESURES[m](faire(mi)) < but else (lo, mi)
        y = faire(hi)
    else:
        hi = 0.0
        y = y * o.lin(but - MESURES[m](y))
    return y, hi


# ============================================================ MESURES
BANDES = ((300, 9000), (1500, 9000), (100, 9000, .005), (90, 700, .010))


def instants(nom):
    """[(clé, instant, sorte)] : A = attaque du contrat, S = sommet d'un souffle, I = repère interne."""
    out = []
    for cle, v in INSTANTS[nom].items():
        L = v if isinstance(v, tuple) else (v,)
        for i, t in enumerate(L):
            out.append((cle.replace("s_", "", 1).replace("i_", "", 1) + (" %d" % (i + 1) if len(L) > 1 else ""), t, {"s_": "S", "i_": "I"}.get(cle[:2], "A")))
    return out


def mesurer(nom, x):
    """Chaque instant demandé contre l'attaque la plus proche trouvée à l'aveugle (le détecteur ne connaît pas la table)."""
    trouve = sorted({round(t, 4) for b in BANDES for t, _ in o.attaques(x, *b[:2], **({"ecart": b[2]} if len(b) > 2 else {}))})
    out = []
    for cle, t, s in instants(nom):
        if s == "S":
            m = o.sommet(x, t - .045, t + .045, 200, 6000, .02)
        else:
            m = min(trouve, key=lambda u: abs(u - t)) if trouve else None
            m = None if m is None or abs(m - t) > .03 else max(m, 0.0)
        out.append((cle, t, m, s))
    r = alea(1).uniform(0, len(x) / SR, 3000)
    h = 100 * np.mean(np.abs(np.array(trouve)[None] - r[:, None]).min(1) <= .010) if trouve else 0
    return out, h


def pas_masques(x, seuil=-24.0):
    """La plus longue durée où la bande des pas (100-500 Hz, efficace 50 ms) dépasse le seuil : même mesure que le Pirate."""
    y = o.bande(x, 100, 500, .12)
    k = N(.05)
    r = 10 * np.log10(np.convolve(y ** 2, np.ones(k) / k, mode="same") + 1e-12)
    b = np.flatnonzero(np.diff(np.concatenate([[0], (r > seuil).astype(int), [0]])))
    return max((b[1::2] - b[::2]) / SR) if len(b) else 0.0


def chiffres(x):
    return dict(duree=len(x) / SR, crete=o.db(np.abs(x).max()), rms=o.db(np.sqrt(np.mean(x ** 2))), **{k: f(x) for k, f in MESURES.items()}, acuite=o.acuite(x), centre=o.centre(x),
                bas=o.part(x, 0, 200), fatigue=o.part(x, 2500, 5000), haut=o.part(x, 8000, SR / 2), pas=pas_masques(x))


def wav(nom):
    return os.path.join(ICI, nom + ".wav")


def fabriquer(nom):
    p = SONS[nom]()
    x, pointes = finaliser(nom, p.x)
    assert len(x) == N(DUREES[nom]), nom
    o.ecrire(wav(nom), x)
    x = o.lire(wav(nom))
    o.image(x, os.path.join(ICI, nom + ".png"), [t for _, t, _ in instants(nom)])
    c = chiffres(x)
    return nom, "%-19s %.2f s crete %5.1f rms %5.1f r150 %5.1f sonie %5.1f s400 %5.1f p400 %5.1f p100 %5.1f acuite %.2f centre %4.0f <200 %2.0f %% 2.5-5k %2.0f %% >8k %.2f %% pas %.2f pointes %.1f" % (
        nom, c["duree"], c["crete"], c["rms"], c["r150"], c["sonie"], c["s400"], c["p400"], c["p100"], c["acuite"], c["centre"], c["bas"], c["fatigue"], c["haut"], c["pas"], pointes), p.bilan()


def niveaux(nom, x):
    """La sonie (100 ms) entendue à chaque moment : du moment au suivant, 100 ms au plus."""
    L = instants(nom)
    ts = [t for _, t, _ in L] + [len(x) / SR]
    out = []
    for i, (cle, t, s) in enumerate(L):
        a = max(t - (.05 if s == "S" else .003), 0)
        b = min(a + .10, max(ts[i + 1] - .003, a + .03))
        out.append((cle, o.sonie_max(np.pad(x[N(a):N(b)], (0, N(.01))))))
    return out


def detonation(tau, graine=7):
    """Une détonation de synthèse, pour juger la couche DESSOUS (la vraie, AS_gun_shot-02, n'est pas dans le dépôt) : bruit rose, claquement, grave."""
    r = alea(graine)
    n = N(.60)
    X = np.fft.rfft(r.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    x = norm(np.fft.irfft(X / np.sqrt(np.maximum(f, 60)), n)) * (.85 * np.exp(-T(.60) / (tau * .35)) + .35 * np.exp(-T(.60) / tau))
    x[:N(.16)] += .55 * o.masse(120, 52, .040, .16)
    return norm(np.tanh(2.2 * norm(x)))


def sous_la_detonation(x, tau):
    """Part des cases (10 ms x tiers d'octave, 160 Hz à 6 kHz) où la couche passe à moins de 3 dB de la détonation, pendant le pop et pendant la mâchoire."""
    d = detonation(tau)
    b = 160 * 2 ** (np.arange(0, 17) / 3)

    def cases(y, a, z):
        out = []
        for lo, hi in zip(b[:-1], b[1:]):
            e = o.lisse(o.causal(np.pad(y, (0, 100)), lo, hi) ** 2, .010)
            out.append(10 * np.log10(e[N(a):N(z):N(.005)] + 1e-12))
        return np.array(out)
    return [100 * np.mean(cases(x, a, z) > cases(d, a, z) - 3) for a, z in ((.012, .050), (.090, .130))]


def tiers(x):
    X = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    b = 50 * 2 ** (np.arange(0, 24) / 3)
    return np.maximum(10 * np.log10(np.array([X[(f >= p) & (f < q)].sum() for p, q in zip(b[:-1], b[1:])]) / X.sum() + 1e-6), -45)


AUTRES = (("pirate", "PI_"), ("moustique", "MQ_"), ("reckoning", "RK_"), ("dawnlotus", "DL_"), ("watergun", "WG_"), ("epic_v2", "E_Kraken_"))


ANALYSE = {}                                                                 # nom -> mesures du .wav, faites en parallèle


def analyser(nom):
    x = o.lire(wav(nom))
    M, h = mesurer(nom, x)
    return nom, dict(M=M, h=h, c=chiffres(x), s=dict(niveaux(nom, x)))


def ecrire_contacts():
    """Les instants forts, MESURÉS dans les .wav (repères internes exclus), pour les agents des gestes et du finisher."""
    C = {}
    for nom in SONS:
        M = ANALYSE[nom]["M"]
        C[nom] = sorted({abs(round(float(t if m is None else m), 3)) for _, t, m, s in M if s != "I"})
    L = ["  %s: %s" % (json.dumps(n), json.dumps(v)) for n, v in C.items()]
    open(os.path.join(ICI, "contacts.json"), "w", encoding="utf-8", newline="\n").write("{\n" + ",\n".join(L) + "\n}\n")


REFS = (("Pirate", "pirate", "PI_"), ("Mosquito", "moustique", "MQ_"))
ROLES = {"SB_Attente_Bulle": ("Attente_Piece", "Attente_Visiteuse"), "SB_Attente_Sursaut": ("Attente_Navire", "Attente_Toilette")}
DIT = {
    "SB_Tir_Couche": "Se pose SOUS la détonation : le pop qui monte, puis la mâchoire de bois verni qui se referme sur le canon.",
    "SB_Tir_Meca": "Le chien tombe, le moulinet avance d'une dent ; le chien se réarme.",
    "SB_Vide": "Un clic sec, et un pop raté : le même, à l'envers, qui descend.",
    "SB_Sortie": "Trois frétillements ; CLAC (l'arrêt du couteau, la mâchoire, un petit pop, la paume) ; les nageoires s'ouvrent en éventail ; chien armé.",
    "SB_Recharge": "Loquet, le barillet bascule ; six douilles mates ; six crans de moulinet accordés (fa sol la do ré fa) ; tout se referme ; le moulinet file et ralentit ; chien armé.",
    "SB_Inspect": "On lève ; il nage trois fois ; clac, clac ; un tour par l'anneau (15 dents, comme le couteau) ; arrêt net ; moulinet qui ralentit ; calée.",
    "SB_Attente_Bulle": "La gueule s'ouvre, rien, PLOC ; deux coups de nageoire.",
    "SB_Attente_Sursaut": "Rien, trois secousses de bois sec qui s'amortissent, le calme, et une dent du moulinet qui saute après coup.",
    "SB_Kill_1": "Le pop mord l'acier, un cran (la).", "SB_Kill_2": "Deux crans (la do).", "SB_Kill_3": "Trois crans (la do ré).", "SB_Kill_4": "Quatre crans (la do ré fa).",
    "SB_Kill_5": "Cinq crans (la do ré fa sol), puis un ploc plein et deux gouttes.",
    "SB_Finisher": "GULP : trois ronds d'eau ; il jaillit, le moulinet s'emballe, un souffle retenu ; CLAC de bois géant ; deux petits coups du dedans ; PLOC, trois gouttes ; une bulle remonte ; un rot minuscule.",
}


def ecrire_md():
    L = ["# Sons du Sheriff BIG CATCH", "", "Mono, 44,1 kHz, 16 bits. 100 % synthèse numpy, aucun enregistrement, aucune mélodie connue. **Personne n'a encore écouté** : tout ce qui suit est mesuré dans les .wav.",
         "Écrit par `sheriff_bigcatch_sons.py` à chaque lancement.", "",
         "- **Sonie** : pondération K (BS.1770), sans porte. « 100 ms », « 400 ms » = la plus forte fenêtre ; « s400 » = les 400 premières ms (la mesure des kills).",
         "- **Instants** : détecteur à l'aveugle (il ne connaît pas la table), l'attaque trouvée la plus proche. Un souffle n'a pas d'attaque : c'est son sommet, cherché à 45 ms.",
         "- **Pas masqués** : plus longue durée où la bande des pas (100-500 Hz) dépasse -24 dBFS (limite du contrat : 0,6 s). **Images** : trait vert = instant demandé.", "",
         "## Brancher", "",
         "- **Tir** : détonation, `SB_Tir_Couche` et `SB_Tir_Meca` au même instant. La couche est déjà 8 dB sous une détonation normalisée : même Volume que la détonation. Une vitesse au hasard entre",
         "  0,97 et 1,03 à chaque tir suffit pour que le pop ne lasse pas (au-delà il perd son timbre).",
         "- **Kills** : la montée est dans les fichiers, même Volume pour les cinq. Au-delà de 5 : rejouer le 5 à 1,03 puis 1,06.",
         "- **Tout le reste** : mêmes Volumes que le Pirate. Tous les fichiers partent à 0,000 s du geste.", "",
         "## Pour les gestes : les pièces qui tournent", "",
         "Un clic part quand l'angle passe une dent ; « vif » = 1 - (1 - u)², « lent » = u² (courbes du couteau).", "",
         "- `SB_Recharge`, le barillet après la fermeture : 1,45 à 1,70 s, 120 degrés (deux crans), courbe « vif », une dent tous les 10 degrés ; passage du premier cran (60 degrés) à 1,523 s.",
         "- `SB_Inspect`, le tour par l'anneau : 2,45 s à 0 degré (« lent »), 2,62 s à 50 (linéaire), 3,10 s à 360, arrêt net ; une dent tous les 24 degrés, comme le couteau.",
         "- `SB_Inspect`, le moulinet : 3,25 à 3,75 s, 300 degrés, courbe « vif », une dent tous les 15 degrés.", "",
         "## Niveaux, face aux sons du même rôle", "",
         "| Fichier | Durée | Crête | RMS | RMS 150 ms | Sonie | 100 ms | 400 ms | Pirate (100 / 400 ms) | Mosquito (100 / 400 ms) | Centre | 2,5-5 kHz | > 8 kHz | Pas masqués |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    pas = {}
    for nom in SONS:
        c = ANALYSE[nom]["c"]
        pas[nom] = c["pas"]
        ref = []
        for i, (_, d, p) in enumerate(REFS):
            y = o.lire(os.path.join(AUDIO, d, p + ROLES.get(nom, (nom[3:],) * 2)[i] + ".wav"))
            ref.append("%.1f / %.1f" % (o.sonie_max(y), o.sonie_max(y, .4)))
        L.append("| `%s` | %.2f s | %.1f | %.1f | %s | %.1f | %.1f | %.1f | %s | %s | %.0f Hz | %.0f %% | %.2f %% | %.2f s |" % (
            nom, c["duree"], c["crete"], c["rms"], "%.1f" % c["r150"] if c["r150"] > -90 else "silence", c["sonie"], c["p100"], c["p400"], *ref, c["centre"], c["fatigue"], c["haut"], c["pas"]))
    L += ["", "Nos gestes sont faits de chocs brefs séparés par du silence : à sonie de pointe (100 ms) égale, la sonie moyenne du fichier est plus basse que celle du Pirate. C'est voulu.", "",
          "## La série de kills monte", "", "| | 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|"]
    K = [o.lire(wav("SB_Kill_%d" % k)) for k in range(1, 6)]
    energie = lambda x: 10 * np.log10(np.sum(o.ponderation_k(x) ** 2) / SR)
    for lib, f in (("Durée (s)", lambda x: "%.1f" % (len(x) / SR)), ("Crête", lambda x: "%.1f" % o.db(np.abs(x).max())), ("Sonie s400", lambda x: "%.1f" % o.sonie(x[:N(.4)])), ("Sonie 400 ms, pointe", lambda x: "%.1f" % o.sonie_max(x, .4)),
                   ("Énergie totale (dB)", lambda x: "%.1f" % energie(x)), ("Centre (Hz)", lambda x: "%.0f" % o.centre(x)), ("Part au-dessus de 2 kHz", lambda x: "%.0f %%" % o.part(x, 2000, 9000))):
        L.append("| %s | %s |" % (lib, " | ".join(f(x) for x in K)))
    for nom, d, p in REFS + (("Reckoning", "reckoning", "RK_"), ("Water Gun", "watergun", "WG_")):
        L.append("| %s, s400 | %s |" % (nom, " | ".join("%.1f" % o.sonie(o.lire(os.path.join(AUDIO, d, "%sKill_%d.wav" % (p, k)))[:N(.4)]) for k in range(1, 6))))
    L += ["", "## Instants", ""]
    i0, T_, pire, hasard, n, bons = len(L), [], (0, ""), [], 0, 0
    for nom in SONS:
        M, h, S = (ANALYSE[nom][k] for k in "Mhs")
        hasard.append(h)
        for cle, t, m, s in M:
            if s == "A":
                n += 1
                e = 999 if m is None else abs(m - t) * 1000
                bons += e <= 10
                pire = max(pire, (e, nom + " " + cle))
        T_ += ["### `%s`" % nom, "", DIT[nom], "", "| Moment | Demandé | Mesuré | Sonie (100 ms) |", "|---|---|---|---|"] \
            + ["| %s%s | %.3f | %s | %.1f |" % (cle.replace("_", " "), {"S": " (sommet de souffle)", "I": " (repère interne)"}.get(s, ""), t, "non trouvé" if m is None else "**%.3f**" % m, S[cle]) for cle, t, m, s in M] + [""]
    L[i0:i0] = ["%d attaques sur %d à ±10 ms de l'instant demandé (celui du contrat, ou le nôtre quand le contrat donne une fenêtre : cercles, gouttes, crans des kills, secousses), pire écart %.1f ms (%s). Un instant pris au hasard tomberait juste %.0f fois sur 100." % (bons, n, *pire, np.mean(hasard)), ""]
    L += T_
    open(os.path.join(ICI, "SONS.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L).rstrip() + "\n")
    print("SONS.md : %d / %d attaques à ±10 ms, pire %.1f ms (%s), hasard %.0f %% ; pas masqués hors finisher : %.2f s au plus" % (bons, n, *pire, np.mean(hasard), max(v for k, v in pas.items() if k != "SB_Finisher")))


def verif():
    print("== bords, continu, aigus, durée")
    for nom in SONS:
        x = o.lire(wav(nom))
        print("  %-19s premier %.4f dernier %.4f continu %+.5f > 10 kHz %.4f %% durée %.3f (demandé %.2f)" % (nom, x[0], x[-1], x.mean(), o.part(x, 10000, SR / 2), len(x) / SR, DUREES[nom]))
    print("== écart moyen de couleur (dB, tiers d'octave) avec les autres skins, même rôle")
    for role in ("Tir_Couche", "Tir_Meca", "Vide", "Sortie", "Recharge", "Inspect", "Kill_1", "Kill_2", "Kill_3", "Kill_4", "Kill_5", "Finisher"):
        a = tiers(o.lire(wav("SB_" + role)))
        L = []
        for d, p in AUTRES:
            q = os.path.join(AUDIO, d, p + (role if (d, role) != ("watergun", "Tir_Couche") else "Tir") + ".wav")
            if os.path.exists(q):
                L.append("%s%.1f" % (p, np.sqrt(np.mean((a - tiers(o.lire(q))) ** 2))))
        print("  %-11s %s" % (role, "  ".join(L)))
    print("== sous une détonation simulée : cases où la couche passe (pop / mâchoire)")
    for nom, q in (("SB", wav("SB_Tir_Couche")), ("PI", os.path.join(AUDIO, "pirate", "PI_Tir_Couche.wav")), ("MQ", os.path.join(AUDIO, "moustique", "MQ_Tir_Couche.wav"))):
        x = o.lire(q)
        print("  %s  " % nom + "   ".join("tau %d ms : %2.0f %% / %2.0f %%" % (1000 * tau, *sous_la_detonation(x, tau)) for tau in (.05, .09, .14)))
    print("== sonie 100 ms de chaque moment")
    for nom in SONS:
        print("  %-19s %s" % (nom, "  ".join("%s %.1f" % c for c in ANALYSE[nom]["s"].items())))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    noms = [a for a in args if a in SONS] or ([] if "--md" in args else list(SONS))
    with ProcessPoolExecutor(7) as ex:
        for nom, ligne, couches in ex.map(fabriquer, noms):
            print(ligne)
            if "--couches" in args:
                print(couches)
        faits = [nom for nom in SONS if os.path.exists(wav(nom))]
        ANALYSE.update(ex.map(analyser, sorted(faits, key=lambda n: -DUREES[n])))
    for nom in faits:
        for cle, t, m, s in ANALYSE[nom]["M"]:
            if m is None or abs(m - t) > (.02 if s == "S" else .010):
                print("  /!\\ %s %s (%s) : demandé %.3f, mesuré %s" % (nom, cle, s, t, m))
    if len(faits) == len(SONS):
        ecrire_contacts()
        ecrire_md()
        if "--verif" in args:
            verif()
