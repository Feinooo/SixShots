# -*- coding: utf-8 -*-
"""
SIX SHOTS : Sheriff « WINGBEAT » (revolver papillon, LEGENDARY), ses 14 sons, fabriqués ici.
Synthèse numpy faite maison : aucun enregistrement, aucun son repris d'un clip, d'un jeu ou d'un artiste, aucune mélodie connue.

    "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B audio/bundles/wingbeat/wingbeat_sons.py [noms...]
        sans nom : tout (un processus par son), puis SONS.md et contacts.json
        [--sans-md] seulement les .wav et .png   [--md] seulement SONS.md et contacts.json   [--couches] part de chaque couche   [--verif] contrôles

Le même atelier que le couteau WINGBEAT : ses pièces sont IMPORTÉES, pas imitées (audio/couteaux/monarch/monarch_sons.py : le métal de
clac_ouvre, clac_ferme, tic ; les ailes ; les lames de bois et de verre). Rien n'est modifié là-bas. Mesures : celles des autres Sheriffs
(audio/dawnlotus, audio/basique_sons.py, audio/moustique), pour comparer les mêmes chiffres.

Ce que le Sheriff ajoute au couteau (« une taille au-dessus ») :
  CLAC      = le claquement du couteau (2,6 et 5,1 kHz, inchangé) + le canon-lame et la carcasse laquée qui répondent dessous + les ailes
              arrière qui claquent 13 ms après les ailes avant + un reflet de verre (ré, la) très bas : c'est LUI qu'on veut réentendre ;
  CLAC MAT  = la fermeture du couteau (900 Hz) + l'air chassé entre les ailes, plus large ;
  ÉMAIL     = le barillet-chrysalide et les coques du finisher : du verre fondu sur de l'acier, il sonne court et rond ;
  BATTEMENT = une claque de toile fine, de la soie (1,5 à 5 kHz) qui se froisse par petits plis, jamais un souffle lisse ;
  NOTES     = ré, mi, fa dièse, la, si (ré) : une chambre du barillet, une note, toujours la même.

POUR DÉPLACER UN MOMENT : changer la table en MAJUSCULES, relancer. contacts.json est remesuré à chaque fois.
"""
import importlib.util, json, os, subprocess, sys, time
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.dirname(os.path.dirname(ICI))


def _charger(nom, *chemin):
    s = importlib.util.spec_from_file_location(nom, os.path.join(AUDIO, *chemin))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


mn = _charger("monarch_sons", "couteaux", "monarch", "monarch_sons.py")
mq = _charger("moustique_sons", "moustique", "moustique_sons.py")
o, dl, bs, ws = mn.o, mq.dl, mq.bs, mq.ws
SR, N, T, db, lin, alea, norm, hz = o.SR, o.N, o.T, o.db, o.lin, o.alea, o.norm, o.hz
Piste = o.Piste

# ============================================================ LES MOMENTS (secondes depuis le début du geste = du fichier)
TIR = dict(coup=0.0, retour=0.108, fin=0.445)
MECA = dict(chien=0.0, arme=0.120)
VIDE = dict(clic=0.0, aile1=0.060, aile2=0.108)
SORTIE = dict(monte=0.06, aile1=0.16, aile2=0.28, CLAC=0.40, retour=0.53, chien=0.588)
RECHARGE = dict(loquet=0.10, soie=0.21, douilles=(0.360, 0.402, 0.449, 0.497, 0.551, 0.600), cartouches=(0.80, 0.90, 1.00, 1.10, 1.20, 1.30),
                ferme=1.36, aile=1.50, chien=1.80)
INSPECT = dict(silences=((1.140, 1.186), (1.465, 1.543)), leve=0.20, soie=(0.55, 1.05), ferme=1.05, fremit1=1.20, fremit2=1.38, CLAC=1.60, aile1=1.95, aile2=2.35, tour=(2.60, 3.20), paume=3.20,
               crans=(3.450, 3.498, 3.553, 3.619, 3.700, 3.800), clac=4.00, cale=4.30)
VISITE = dict(ailes=(0.36, 0.60, 0.80), pose=0.95, reponse=1.20, bat=1.45, part=(1.72, 1.83, 1.95))
SOLEIL = dict(ouvre=(0.20, 0.90), lumiere=0.98, ferme=(1.50, 1.90), tic=1.90)
KILL = {1: dict(notes=(0.0,)), 2: dict(notes=(0.0, 0.090)), 3: dict(notes=(0.0, 0.085, 0.170)), 4: dict(notes=(0.0, 0.080, 0.160, 0.245)),
        5: dict(notes=(0.0, 0.070, 0.140, 0.210, 0.285), FLAP=0.385)}
FINISHER = dict(soie=(0.08, 0.50), coques=(0.30, 0.42, 0.54), silence=(0.655, 0.797), toc=(0.80, 0.92), silence2=(1.005, 1.047), fend=1.05,
                poussiere=(1.10, 1.55), FLAP=1.38, battements=(1.80, 1.97), ENVOL=2.12, monte=(2.15, 2.40), eclat=2.40)
GAMME = ("D5", "E5", "F#5", "A5", "B5", "D6")
DUREES = {"SW_Tir_Couche": 0.60, "SW_Tir_Meca": 0.20, "SW_Vide": 0.32, "SW_Sortie": 0.85, "SW_Recharge": 2.00, "SW_Inspect": 4.60,
          "SW_Attente_Visite": 2.40, "SW_Attente_Soleil": 2.20, "SW_Kill_1": 0.60, "SW_Kill_2": 0.70, "SW_Kill_3": 0.80, "SW_Kill_4": 1.00,
          "SW_Kill_5": 1.60, "SW_Finisher": 2.80}

# ============================================================ LA MATIÈRE : (fréquence Hz, constante de temps s, poids)
CANON = [(547, .026, .50), (874, .021, .80), (1318, .017, 1.00), (1937, .012, .70), (2710, .008, .40), (3590, .006, .22)]       # le canon-lame
LAQUE = [(196, .020, .70), (312, .018, 1.00), (473, .014, .95), (706, .010, .75), (1060, .007, .50), (1590, .0045, .28)]         # la carcasse-thorax, creuse et laquée
EMAIL = [(584, .044, .62), (903, .040, 1.00), (1372, .033, .92), (2034, .024, .66), (2827, .017, .46), (3870, .011, .28), (5240, .006, .15)] \
    + o.nuee_modes(81, 10, 800, 5200, .010, .16)                                                                              # le jade : verre fondu sur acier
ACIER = [(1265, .0085, .60), (1830, .0075, .90), (2540, .0062, 1.00), (3420, .0048, .66), (4630, .0034, .36)] \
    + o.nuee_modes(82, 9, 1100, 5600, .0040, .24)                                                                             # chien, loquet, arrêtoir
LAITON = [(1480, .016, .70), (2290, .0135, 1.00), (3160, .010, .62), (4380, .0065, .30)]                                        # douille vide
BOIS = [(168, .030, 1.00), (281, .024, .86), (446, .016, .62), (731, .010, .40), (1170, .006, .22)]                              # le petit coup grave du tir


# ============================================================ LES GESTES SONORES
def plis(r, n, cadence, creux=0.55, chute=0.0045):
    """La soie ne souffle pas, elle se froisse : une suite de petits plis (cadence par seconde) qui modulent le bruit. Moyenne 1."""
    k = max(int(cadence * n / SR), 1)
    x = np.zeros(n)
    x[np.minimum((np.arange(k) + r.uniform(0, 0.9, k)) * n / k, n - 1).astype(int)] = r.uniform(0.3, 1.0, k)
    e = o.convol(x, np.exp(-T(0.03) / chute) * (1 - np.exp(-T(0.03) / 0.0006)))[:n]
    e = o.lisse(e, 0.0012)
    return (1 - creux) + creux * e / (np.mean(e) + 1e-9)


def soie(g, d, pic, lo=1700, hi=4900, chute=None, creux=0.55, cadence=150, montee=None):
    """Froissement d'aile : sommet à `pic`, fait de petits plis."""
    r = alea(g)
    n = N(d)
    y = o.regler_forme(o.bande(r.standard_normal(n), lo, hi, 0.3), o.cloche(n, pic, montee or pic * 0.98, chute or (d - pic) * 0.35))
    return norm(y * plis(r, n, cadence, creux) * np.clip((n - np.arange(n)) / N(min(0.02, d * 0.2)), 0, 1))


def glisse(g, d, f0, f1, prof, largeur=0.8, creux=0.45, cadence=130):
    """Un frottement dont la couleur va de f0 à f1 ; prof(u) : son volume (u de 0 à 1)."""
    r = alea(g)
    n = N(d)
    y = o.bruit_mobile(r, d, lambda t: f0 * (f1 / f0) ** min(max(t / d, 0), 1), largeur)
    return norm(o.regler_forme(y, np.maximum(prof(np.linspace(0, 1, n)), 0), 0.014) * plis(r, n, cadence, creux))


def claque(g, toile=1.0, clair=1.0, soie_=1.0, tau=0.020, d=0.16, lo=300, hi=4700):
    """Le battement SEC, attaque franche à 0 : la toile (300 à 1 500 Hz), le claquement soyeux (1,5 à 5 kHz, 60 ms), un reste de froissement."""
    r = alea(g)
    n = N(d)
    t = np.arange(n) / SR
    p = Piste(d)
    p.poser(norm(o.causal(r.standard_normal(n), lo, 1500) * (1 - np.exp(-t / .0009)) * np.exp(-(t / (1.3 * tau)) ** 1.3)), 0, 0.85 * toile, "toile")
    e = (1 - np.exp(-t / .0006)) * np.exp(-(t / (1.5 * tau)) ** 1.7)
    p.poser(norm(o.causal(r.standard_normal(n), 1500, hi) * e * plis(r, n, 210, 0.40)), 0, 0.62 * clair, "claquement")
    p.poser(soie(g + 1, d, 0.034, 1900, 4800, 0.022), 0, 0.13 * soie_, "froissement")
    return o.tasser(p.x * np.clip((n - np.arange(n)) / N(0.02), 0, 1), 5)


def battement(g, ampleur=1.0, soyeux=1.0, d=0.17, pic=0.016, tau=0.030):
    """Le battement DOUX : une bouffée d'air qui monte en 16 ms, et la soie par-dessus. ampleur > 1 : aile plus grande, plus grave.
    Son sommet tombe à `pic` : poser à t - pic + 0,003."""
    r = alea(g)
    n = N(d)
    corps = o.bande(r.standard_normal(n), 210 / ampleur ** 0.6, 1150 / ampleur ** 0.7, 0.35)
    y = o.regler_forme(corps, o.cloche(n, pic, pic * 0.95, tau))
    s = soie(g + 1, d, pic * 1.3, 1700, 4700, tau * 0.8, 0.5, 170)
    return o.tasser((y + 0.34 * soyeux * s) * np.clip((n - np.arange(n)) / N(0.03), 0, 1), 5)


def poser_battement(p, t, g, gain, ampleur=1.0, soyeux=1.0, nom="battement", **k):
    pic = k.get("pic", 0.016)
    p.poser(battement(g, ampleur, soyeux, **k), t - pic + 0.003, gain, nom)


def CLAC(g, h=1.0, corps=1.0, lustre=1.0, arriere=1.0, paume=0.0):
    """LA signature claire. Le claquement du couteau, tel quel ; dessous, le canon et la carcasse ; 13 ms après, les ailes arrière ;
    derrière, un reflet de verre (ré, la) qui reste une demi-seconde au fond."""
    r = alea(g)
    d = 0.60
    p = Piste(d)
    p.poser(mn.clac_ouvre(g, h), 0, 1.15, "claquement du couteau")
    p.poser(o.frappe(CANON, 0.20, r, .00020, 0.45, hauteur=h, duree=1.25), 0, 0.46 * corps, "canon")
    p.poser(o.frappe(LAQUE, 0.20, r, .00042, 0.30, hauteur=h, duree=1.2), 0.0003, 0.55 * corps, "carcasse")
    p.poser(o.masse(205 * h, 104 * h, .020), 0, 0.46 * corps, "masse")
    p.poser(mn.clac_ouvre(g + 1, h * 1.075, 0.0), 0.0132, 0.38 * arriere, "ailes arrière")
    p.poser(claque(g + 2, 0.5, 0.9, 1.0, 0.016), 0.0006, 0.15, "air claqué")
    if lustre:
        for i, (nm, a) in enumerate((("D6", 1.0), ("A6", 0.62), ("F#7", 0.20))):
            p.poser(lame(hz(nm), d - 0.02, r, 1.5, 1.5, 0.0) * (1 - np.exp(-T(d - 0.02) / 0.005)), 0.010 + 0.004 * i, 0.075 * a * lustre, "reflet de verre")
    if paume:
        p.poser(mn.choc_mat(g + 3), 0.0012, paume, "paume")
    return o.tasser(p.x, 3)


def CLAC_MAT(g, h=1.0, air=1.0, email=0.0):
    """LA signature feutrée : les ailes se rejoignent. Mou, rond, 900 Hz, l'air chassé, et rien derrière."""
    r = alea(g)
    p = Piste(0.20)
    p.poser(mn.clac_ferme(g, h, 1.1), 0, 1.0, "fermeture du couteau")
    p.poser(o.frappe(LAQUE, 0.14, r, .00060, 0.18, hauteur=0.92 * h), 0.0004, 0.42, "carcasse")
    p.poser(o.masse(176 * h, 104 * h, .016), 0, 0.36, "masse")
    p.poser(mn.clac_ferme(g + 1, h * 1.09, 0.4), 0.0155, 0.26, "ailes arrière")
    p.poser(soie(g + 2, 0.11, 0.012, 1100, 3400, 0.018, 0.4), 0, 0.13 * air, "air chassé")
    if email:
        p.poser(o.frappe(EMAIL, 0.16, r, .00045, 0.2, hauteur=h, duree=0.5), 0, 0.30 * email, "émail étouffé")
    return o.tasser(p.x, 5)


def paume(g):
    """L'arme se pose dans la main : le choc mat du couteau, sans sa pointe."""
    return o.tasser(mn.choc_mat(g), 6)


def coque(g, h=1.0, tenue=1.0):
    """Une coque de la chrysalide se verrouille : émail sur acier, CLAC de coffre précieux."""
    r = alea(g)
    d = 0.30
    p = Piste(d)
    p.poser(o.frappe(EMAIL, d, r, .00017, 0.40, hauteur=h, duree=tenue), 0, 1.0, "émail")
    p.poser(mn.clac_ouvre(g, 0.55 + 0.35 * h, 0.5), 0, 0.72, "métal")
    p.poser(o.frappe(LAQUE, 0.20, r, .00040, 0.3, hauteur=0.95 * h), 0, 0.62, "coque creuse")
    p.poser(o.masse(215 * h, 96 * h, .026), 0, 0.72, "masse")
    p.poser(o.tic_bruit(r, 900, 6000, .0008), 0, 0.50, "pointe")
    p.poser(mn.tic(g + 1, 0.95 * h), 0.0062, 0.42, "verrou")
    return o.tasser(p.x, 4)


def lame(f, d, r, tenue=0.5, verre=0.8, maillet=0.6, frisson=0.40, cadence=11.0, attaque=0.0):
    """La lame de bois et de verre du couteau (mêmes partiels, mêmes durées), mais chaque partiel de verre a un jumeau à peine désaccordé, et le
    verre frissonne 11 fois par seconde, de moins en moins : la note bat des ailes. Sans ça, une lame de synthèse sonne comme un jouet."""
    t = T(d)
    k = (f / 660.0) ** -0.35
    y = np.zeros_like(t)
    for h, tau, a in ((1.0, .130, 1.0), (3.98, .042, .34), (9.2, .012, .10)):                     # le bois
        if f * h < 8000:
            y += a * np.sin(2 * np.pi * f * h * t) * np.exp(-t / (tau * tenue * k))
    v = np.zeros_like(t)
    for h, tau, a in ((1.0, .165, .60), (2.0, .120, .34), (2.756, .110, .30), (5.404, .045, .12)):  # le verre (l'octave arrondit la raie 2,756)
        if f * h < 8000:
            e = r.uniform(.0013, .0024) * r.choice([-1, 1])
            v += a * np.exp(-t / (tau * tenue * k)) * (np.sin(2 * np.pi * f * h * t) + 0.55 * np.sin(2 * np.pi * f * h * (1 + e) * t + r.uniform(-.6, .6)))
    v *= 1 - frisson * (0.5 - 0.5 * np.cos(2 * np.pi * cadence * t)) * np.exp(-t / 0.5)
    y = (y + verre * v) * (1 - np.exp(-t / 0.0010))
    if attaque:
        y *= np.sin(0.5 * np.pi * np.clip(t / attaque, 0, 1)) ** 2
    if maillet:
        y += maillet * (0.16 * o.masse(330, 210, .007, d, .006) + 0.13 * o.tic_bruit(r, 700, 4200, .0012, d))
    return norm(y)


def note(g, nom, d, tenue=0.5, brille=0.35, maillet=0.6):
    """Une note du couteau, et son octave de verre au-dessus."""
    r = alea(g)
    f = hz(nom)
    y = lame(f, d, r, tenue, 0.8, maillet)
    if brille:
        y = y + brille * lame(2 * f, d, r, 0.85 * tenue, 1.3, 0.0)
    return norm(y)


def meca(g, h=1.0, poids=1.0, d=0.11, clair=1.0):
    """Petite pièce d'acier bien ajustée (chien, loquet, arrêtoir) qui tombe à sa place."""
    r = alea(g)
    p = Piste(d)
    p.poser(o.frappe(ACIER, d, r, .00014, 0.45, hauteur=h), 0, 0.80 * clair, "acier")
    p.poser(o.tic_bruit(r, 1500, 7000, .0004), 0, 0.40 * clair, "pointe")
    p.poser(o.frappe(LAQUE, d, r, .00035, 0.3, hauteur=1.12 * h, duree=0.7), 0.0002, 0.58 * poids, "carcasse")
    p.poser(o.masse(232 * h, 128 * h, .0105, d), 0, 0.42 * poids, "masse")
    return o.tasser(p.x, 4)


ARME = 0.027


def chien_arme(g, h=1.0, poids=1.0):
    """Le chien s'arme en deux temps : un petit cran, le ressort, le plein cran 27 ms plus tard (le coup principal : poser à t - ARME)."""
    r = alea(g)
    p = Piste(0.17)
    p.poser(meca(g, 1.24 * h, 0.35 * poids, 0.05), 0, 0.27, "premier cran")
    p.poser(mn.pivot(g + 1, 0.020, 130, 260, 1.0), 0.004, 0.050, "ressort")
    p.poser(meca(g + 2, 1.02 * h, 0.62 * poids, clair=1.15), ARME, 1.0, "plein cran")
    p.poser(o.frappe(CANON, 0.12, r, .00030, 0.3, hauteur=1.1 * h, duree=0.6), ARME + 0.0002, 0.24, "canon")
    return norm(p.x)


def toc(g, h=1.0):
    """On toque de l'intérieur : des phalanges sur la coque, mat, sans aucun aigu ; la coque répond à peine."""
    r = alea(g)
    d = 0.11
    p = Piste(d)
    p.poser(o.frappe([(228, .016, .55), (372, .0145, .90), (588, .0115, 1.0), (846, .0085, .80), (1215, .0055, .42)], d, r, .00075, 0.15, hauteur=h), 0, 1.0, "phalange")
    p.poser(o.masse(190 * h, 138 * h, .014, d), 0, 0.30, "masse")
    p.poser(o.causal(o.frappe(EMAIL[:4], d, r, .0008, 0.1, hauteur=0.72 * h, duree=0.5), None, 1300), 0.0005, 0.30, "coque qui répond")
    return norm(p.x)


def eclats(g, a, b, n, notes, grand=1.0, chute=1.4, email=0.5, court=1.0):
    """Des éclats qui tombent en poussière : n petits morceaux entre a et b (secondes), de plus en plus rares, aigus et faibles."""
    r = alea(g)
    p = Piste(b + 0.25)
    for i in range(n):
        u = (i + r.uniform(0, 0.9)) / n
        t = a + (b - a) * u ** chute
        f = hz(notes[int(r.integers(len(notes)))]) * (1 + 0.5 * u * grand * 0)
        am = (1 - 0.80 * u) * r.uniform(0.35, 1.0)
        if r.random() < email:
            y = o.frappe([(f, .011 * court, 1.0), (1.62 * f, .008 * court, .7), (2.71 * f, .005 * court, .4)], 0.07, r, .00013, 0.4)
        else:
            y = lame(f, 0.20, r, 0.22 * court, 1.5, 0.05)
        p.poser(y, t, am, "éclat")
    return norm(p.x)


def grand_flap(g, d=0.55, f0=150, f1=72, tau=0.060, toile=0.95, clair=0.34, queue=0.16, grave=0.85, souffle=0.55):
    """Le battement des grandes ailes : le poids de l'air, la toile qui se tend, le claquement, puis la bouffée qui s'éloigne."""
    r = alea(g)
    n = N(d)
    t = np.arange(n) / SR
    p = Piste(d)
    p.poser(o.masse(f0, f1, tau, d, 0.026), 0, grave, "poids")
    p.poser(norm(o.causal(r.standard_normal(n), 150, 950) * (1 - np.exp(-t / .0016)) * np.exp(-t / (0.62 * tau))), 0, toile, "toile")
    p.poser(norm(o.causal(r.standard_normal(n), 950, 3900) * (1 - np.exp(-t / .0009)) * np.exp(-t / .015)), 0, clair, "claquement")
    e = np.sin(0.5 * np.pi * np.clip((t - 0.010) / 0.055, 0, 1)) ** 2 * np.exp(-np.maximum(t - 0.065, 0) / queue) * np.clip((d - t) / 0.06, 0, 1)
    p.poser(o.regler_forme(o.bruit_mobile(r, d, lambda s: 230 + 420 * np.exp(-max(s, 0) / 0.20), 1.0), e, 0.02), 0, souffle, "bouffée")
    p.poser(soie(g + 1, d, 0.045, 1700, 4600, 0.5 * queue, 0.55, 140), 0, 0.15 + 0.3 * clair, "soie")
    return norm(p.x)


# ============================================================ LES SONS
def tir_couche():
    """Un battement sec et soyeux sur un petit coup de bois grave ; l'aile revient (0,115), très bas ; rien après 0,45."""
    p = Piste(DUREES["SW_Tir_Couche"])
    r = alea(1001)
    p.poser(claque(1002, 1.10, 0.78, 0.9, 0.022, hi=3300), 0, 1.00, "battement")
    p.poser(o.frappe(BOIS, 0.25, r, .00055, 0.25, duree=1.15), 0, 0.72, "bois grave")
    p.poser(o.masse(178, 88, .021, 0.25, 0.010), 0, 0.50, "poids")
    p.poser(mn.clac_ouvre(1003, 0.92, 0.0), 0, 0.20, "métal des ailes")
    poser_battement(p, TIR["retour"], 1004, 0.230, 1.05, 1.3, "l'aile revient", pic=0.045, tau=0.045, d=0.24)
    n = N(0.45)
    t = np.arange(n) / SR
    p.poser(norm(o.causal(r.standard_normal(n), 85, 380) * np.exp(-t / .075) * (1 - np.exp(-t / .004))), 0, 0.085, "queue grave")
    f = np.clip((TIR["fin"] - np.arange(len(p.x)) / SR) / 0.10, 0, 1)
    p.x *= f ** 2 * (3 - 2 * f)
    return p


def tir_meca():
    """Le chien s'abat et le barillet indexe 3 ms après ; à 0,120 le chien se réarme. Fin et précis, sans ferraille."""
    p = Piste(DUREES["SW_Tir_Meca"])
    p.poser(meca(1101, 0.97, 0.66, 0.11, 1.25), 0, 1.0, "chien abattu")
    p.poser(meca(1102, 1.20, 0.25, 0.06), 0.0034, 0.42, "index du barillet")
    p.poser(o.frappe(EMAIL, 0.10, alea(1103), .00030, 0.2, duree=0.45), 0.0034, 0.13, "barillet d'émail")
    p.poser(chien_arme(1104, 1.0, 1.0), MECA["arme"] - ARME, 0.72, "chien réarmé")
    return p


def vide():
    """Le chien tombe sur rien. Les ailes ont un petit sursaut pour rien, qui retombe."""
    p = Piste(DUREES["SW_Vide"])
    p.poser(meca(1201, 1.06, 0.22, 0.10, 1.1), 0, 1.0, "clic sec")
    p.poser(o.frappe(LAQUE, 0.09, alea(1202), .0004, 0.2, hauteur=1.5, duree=0.8), 0.0004, 0.28, "chambre vide")
    poser_battement(p, VIDE["aile1"], 1203, 0.155, 0.75, 1.3, "ailes pour rien", pic=0.010, tau=0.013, d=0.07)
    poser_battement(p, VIDE["aile2"], 1205, 0.085, 0.95, 1.1, "ailes pour rien", pic=0.011, tau=0.014, d=0.07)
    return p


def sortie():
    I = SORTIE
    p = Piste(DUREES["SW_Sortie"])
    p.poser(mn.souffle(1301, 0.17, 0.075, 330, 780, 420), I["monte"] - 0.055, 0.050, "l'arme monte")
    poser_battement(p, I["aile1"], 1303, 0.120, 1.15, 1.0)
    poser_battement(p, I["aile2"], 1305, 0.155, 1.0, 1.15)
    d = 0.092                                                              # l'air aspiré juste avant : c'est lui qui fait claquer le CLAC
    p.poser(glisse(1307, d, 700, 2500, lambda u: u ** 2.2 * np.clip((1 - u) / 0.06, 0, 1), 0.8), I["CLAC"] - d - 0.006, 0.120, "l'air aspiré")
    p.poser(CLAC(1309, 1.0, 1.0, 1.0, 1.0, 0.40), I["CLAC"], 1.0, "CLAC")
    p.poser(soie(1311, 0.19, 0.060, 1600, 4600, 0.040, 0.6, 120), I["retour"] - 0.060, 0.060, "les ailes reviennent")
    p.poser(battement(1313, 1.3, 0.3, pic=0.055, tau=0.040, d=0.18), I["retour"] - 0.055, 0.042, "air du retour")
    p.poser(chien_arme(1315), I["chien"] - ARME, 0.34, "chien armé")
    return p


def recharge():
    I = RECHARGE
    p = Piste(DUREES["SW_Recharge"])
    p.poser(meca(1401, 0.95, 0.9), I["loquet"], 0.52, "loquet")
    p.poser(o.frappe(EMAIL, 0.16, alea(1402), .00040, 0.25, duree=0.5), I["loquet"] + 0.022, 0.16, "le barillet bascule")
    p.poser(soie(1403, 0.25, 0.10, 1600, 4600, 0.050, 0.6, 130), I["soie"] - 0.10, 0.095, "les ailes se lèvent")
    p.poser(battement(1404, 1.35, 0.3, pic=0.085, tau=0.05, d=0.24), I["soie"] - 0.085, 0.085, "air des ailes")
    r = alea(1405)
    for i, t in enumerate(I["douilles"]):                                  # six douilles légères, chacune sa hauteur, un rebond
        h = (1.0, 1.13, 0.94, 1.21, 1.05, 0.97)[i]
        y = Piste(0.14)
        y.poser(o.frappe(LAITON, 0.12, r, .00016, 0.35, hauteur=h), 0, 1.0)
        y.poser(mn.tic(1410 + i, 1.1 * h, 0.2), 0, 0.5)
        y.poser(o.frappe(LAITON, 0.07, r, .00016, 0.35, hauteur=h * 1.03, duree=0.6), 0.027 + 0.004 * r.random(), 0.30)
        p.poser(norm(y.x), t, (0.24, 0.20, 0.23, 0.19, 0.20, 0.17)[i], "douille")
    for i, t in enumerate(I["cartouches"]):                                # une chambre, une note
        p.poser(note(1420 + i, GAMME[i], 0.34, 0.34 + 0.03 * i, 0.34, 0.9), t, 0.25 + 0.010 * i, "note " + GAMME[i])
        p.poser(meca(1430 + i, 1.12 + 0.02 * i, 0.6, 0.07), t, 0.18, "la balle se pose")
    y = Piste(0.30)                                                        # CLAC : émail et acier, le barillet de jade rentre chez lui
    y.poser(mn.clac_ouvre(1441, 0.90), 0, 0.72)
    y.poser(coque(1442, 1.10, 0.55), 0, 0.80)
    y.poser(mn.clac_ferme(1443, 0.95, 0.6), 0.0008, 0.50)
    p.poser(o.tasser(y.x, 4), I["ferme"], 1.0, "CLAC du barillet")
    poser_battement(p, I["aile"], 1445, 0.135, 1.5, 0.85, "battement lent", pic=0.055, tau=0.050, d=0.26)
    p.poser(chien_arme(1447), I["chien"] - ARME, 0.56, "chien armé")
    return p


def inspect():
    I = INSPECT
    p = Piste(DUREES["SW_Inspect"])
    p.poser(mn.souffle(1501, 0.38, 0.17, 300, 820, 380), I["leve"] - 0.17, 0.115, "on lève")
    p.poser(meca(1502, 1.1, 0.9, 0.08), I["leve"], 0.11, "l'arme tourne dans la main")
    a, b = I["soie"]                                                       # la soie monte, de plus en plus serrée
    L = b - a
    p.poser(glisse(1503, L, 1350, 3500, lambda u: (0.20 + 0.80 * u ** 1.2) * np.clip(u / 0.15, 0, 1) * np.clip((1 - u) / 0.05, 0, 1), 0.75, 0.6, 95), a, 0.150, "soie qui monte")
    p.poser(glisse(1504, L, 260, 760, lambda u: u ** 0.8 * np.clip(u / 0.2, 0, 1) * np.clip((1 - u) / 0.06, 0, 1), 0.9, 0.2), a, 0.085, "air des ailes")
    p.poser(mn.pivot(1505, L - 0.03, 20, 60), a + 0.01, 0.030, "charnières d'or")
    p.poser(CLAC_MAT(1507), I["ferme"], 0.30, "clac feutré")
    for i, k in ((1, 0.85), (2, 1.0)):                                     # deux frémissements : des ailes fermées qui se retouchent
        t = I["fremit%d" % i]
        poser_battement(p, t, 1509 + 2 * i, 0.140 * k, 0.85, 1.3, "frémissement", pic=0.011, tau=0.016, d=0.08)
        p.poser(mn.tic(1515 + i, 0.88, 0.25), t + 0.032, 0.085 * k, "elles se retouchent")
    d = 0.050
    p.poser(glisse(1517, d, 900, 2900, lambda u: u ** 2 * np.clip((1 - u) / 0.08, 0, 1), 0.8), I["CLAC"] - d - 0.005, 0.105, "l'air aspiré")
    p.poser(CLAC(1519, 1.0, 1.1, 1.0), I["CLAC"], 1.0, "CLAC")
    r = alea(1520)                                                         # l'accord de verre, très doux : il apparaît derrière le CLAC
    for i, (nm, k) in enumerate((("D5", 0.55), ("A5", 0.80), ("D6", 1.0), ("F#6", 0.70), ("A6", 0.45))):
        y = lame(hz(nm), 0.95, r, 2.6, 1.0, 0.0) * (1 - np.exp(-T(0.95) / 0.022))
        p.poser(y * np.clip((0.95 - T(0.95)) / 0.3, 0, 1), I["CLAC"] + 0.018 + 0.016 * i, 0.095 * k, "accord de verre")
    for i, (t, k) in enumerate(((I["aile1"], 1.0), (I["aile2"], 0.88))):
        poser_battement(p, t, 1525 + 2 * i, 0.145 * k, 1.55, 0.8, "battement lent", pic=0.040, tau=0.055, d=0.30)
    a, b = I["tour"]
    L = b - a
    p.poser(mn.souffle(1531, L - 0.02, 0.33, 260, 900, 340), a, 0.22, "souffle du tour")
    p.poser(soie(1532, L - 0.05, 0.32, 1700, 4200, 0.10, 0.5), a, 0.040, "soie du tour")
    p.poser(paume(1533), I["paume"], 0.17, "paume")
    p.poser(meca(1534, 0.9, 1.0), I["paume"], 0.13, "paume, métal")
    for i, t in enumerate(I["crans"]):                                     # six crans qui ralentissent : chaque chambre a SA note, tout bas
        y = Piste(0.20)
        y.poser(meca(1540 + i, 1.10 - 0.02 * i, 0.9, 0.08), 0, 1.0)
        y.poser(o.frappe(EMAIL, 0.12, r, .00035, 0.2, hauteur=1.1, duree=0.45), 0, 0.26)
        y.poser(note(1550 + i, GAMME[i], 0.20, 0.30, 0.25, 0.1), 0.001, 0.30)
        p.poser(norm(y.x), t, 0.20 + 0.024 * i, "cran")
    p.poser(glisse(1559, 0.10, 2300, 900, lambda u: u * np.clip((1 - u) / 0.1, 0, 1), 0.8), I["clac"] - 0.103, 0.075, "elles se plaquent")
    p.poser(CLAC_MAT(1561, 0.97), I["clac"], 0.36, "clac feutré")
    p.poser(soie(1563, 0.20, 0.07, 1500, 4000, 0.04), I["clac"] + 0.06, 0.040, "elles s'entrouvrent")
    p.poser(paume(1565), I["cale"], 0.21, "calée")
    p.poser(meca(1566, 1.0, 1.0), I["cale"], 0.17, "calée, métal")
    return p


def attente_visite():
    I = VISITE
    p = Piste(DUREES["SW_Attente_Visite"])
    for i, t in enumerate(I["ailes"]):                                     # il approche : de loin (mat, faible) à près (clair)
        y = battement(1601 + 2 * i, 0.72 - 0.04 * i, 0.5 + 0.45 * i, 0.09, 0.011, 0.014)
        p.poser(o.bande(y, None, (1500, 2800, 6000)[i], 0.4), t - 0.008, (0.13, 0.22, 0.32)[i], "il approche")
        p.poser(battement(1611 + 2 * i, 0.66, 0.6, 0.07, 0.009, 0.010), t + 0.044, (0.06, 0.10, 0.14)[i], "l'autre temps")
    r = alea(1620)
    y = Piste(0.28)                                                        # il se pose sur le guidon : six petites pattes sur de l'acier
    y.poser(mn.tic(1621, 1.22, 0.10), 0, 1.0)
    y.poser(mn.tic(1622, 1.34, 0.05), 0.011, 0.35)
    y.poser(lame(hz("D6"), 0.28, r, 0.42, 1.4, 0.0), 0.001, 0.30)
    p.poser(norm(y.x), I["pose"], 0.30, "il se pose")
    poser_battement(p, I["reponse"], 1625, 0.36, 1.55, 0.75, "l'arme répond", pic=0.022, tau=0.042, d=0.24)
    p.poser(mn.clac_ferme(1627, 0.92, 0.6), I["reponse"] + 0.088, 0.17, "ses ailes se reposent")
    p.poser(battement(1629, 0.68, 1.1, 0.09, 0.011, 0.014), I["bat"] - 0.008, 0.34, "il bat une fois")
    p.poser(battement(1631, 0.64, 0.8, 0.07, 0.009, 0.010), I["bat"] + 0.046, 0.15, "l'autre temps")
    for i, t in enumerate(I["part"]):
        y = battement(1641 + 2 * i, 0.66 - 0.03 * i, 1.0 - 0.3 * i, 0.08, 0.010, 0.013)
        p.poser(o.bande(y, None, (5500, 2600, 1500)[i], 0.4), t - 0.007, (0.30, 0.18, 0.10)[i], "il s'en va")
    return p


def attente_soleil():
    I = SOLEIL
    p = Piste(DUREES["SW_Attente_Soleil"])
    a, b = I["ouvre"]
    L = b - a
    bosse = lambda u: np.sin(np.pi * np.clip(u, 0, 1)) ** 1.3
    p.poser(glisse(1701, L, 1500, 3000, bosse, 0.75, 0.80, 46), a, 0.42, "soie lente")
    p.poser(glisse(1702, L, 300, 700, bosse, 0.8, 0.5, 40), a, 0.20, "air des ailes")
    p.poser(mn.pivot(1703, L * 0.8, 9, 16), a + 0.07, 0.085, "charnières d'or")
    r = alea(1704)                                                         # la lumière : trois verres qui s'allument sans attaque
    for i, (nm, k) in enumerate((("D6", 1.0), ("A6", 0.6), ("F#6", 0.5))):
        d = 0.62
        y = lame(hz(nm), d, r, 2.4, 1.2, 0.0) * np.sin(0.5 * np.pi * np.clip(T(d) / 0.07, 0, 1)) ** 2 * np.clip((d - T(d)) / 0.25, 0, 1)
        p.poser(y * (1 - 0.45 * (0.5 - 0.5 * np.cos(2 * np.pi * (7.0 + 1.7 * i) * T(d)))), I["lumiere"] - 0.07 + 0.05 * i, 0.15 * k, "la lumière")
    p.poser(eclats(1705, 0.0, 0.42, 11, ("D6", "F#6", "A6", "D7"), email=0.0, chute=0.9, court=1.2), I["lumiere"] + 0.07, 0.10, "elle joue dans les écailles")
    a, b = I["ferme"]
    L = b - a
    p.poser(glisse(1706, L, 2700, 1350, bosse, 0.75, 0.80, 58), a, 0.34, "elle se referme")
    p.poser(glisse(1707, L, 620, 300, bosse, 0.8, 0.5, 45), a, 0.17, "air des ailes")
    p.poser(mn.tic(1709, 0.94, 0.35), I["tic"], 0.56, "tic")
    p.poser(CLAC_MAT(1711, 1.05, 0.5), I["tic"], 0.26, "fermeture")
    return p


def kill(k):
    """Le kill : un coup de bois et d'acier, le claquement des ailes, et k notes qui montent, chacune sur un battement. Chaque rang est plus
    fort, plus long, plus haut. Le 5 : les cinq notes d'un trait, le grand FLAP, l'accord de ré qui s'ouvre, des écailles."""
    I, nom = KILL[k], "SW_Kill_%d" % k
    d = DUREES[nom]
    g = 2000 + 100 * k
    r = alea(g)
    p = Piste(d)
    f = 1 + 0.12 * (k - 1)                                                 # le claquement des ailes prend de la place à chaque rang
    c = 1 + 0.07 * (k - 1)                                                 # le coup aussi, pour rester devant des notes de plus en plus nombreuses
    p.poser(o.frappe(LAQUE, 0.22, r, .00036, 0.35, hauteur=1.04), 0, 0.64 * c, "coup : carcasse")
    p.poser(o.frappe(CANON, 0.22, r, .00018, 0.4), 0, 0.46 * c, "coup : canon")
    p.poser(o.masse(196, 88, .022 + .002 * k, 0.25, 0.012), 0, 0.74 * c, "coup : poids")
    p.poser(mn.clac_ouvre(g + 1), 0, 0.62 * f, "coup : claquement des ailes")
    p.poser(claque(g + 2, 1.0, 1.15, 1.0, 0.019), 0, 0.66 * c, "coup : battement")
    ts = I["notes"]
    for i, t in enumerate(ts):
        der = i == len(ts) - 1 and k < 5
        p.poser(note(g + 10 + i, GAMME[i], d - t, 1.05 + 0.07 * k if der else 0.50, 0.78 if k == 1 else 0.58 + 0.05 * i, 0.9), t, (0.86 if der else 0.70 + 0.02 * k) + 0.03 * i, "note " + GAMME[i])
        if i:
            p.poser(claque(g + 20 + 2 * i, 0.9, 1.1, 1.0, 0.014, 0.11), t, 0.46 + 0.03 * i, "battement")
            p.poser(mn.tic(g + 40 + i, 1.0 + 0.05 * i), t, 0.28, "aile")
        if der and k >= 3:
            p.poser(lame(hz(GAMME[i]) / 2, d - t, r, 0.9, 0.2, 0.0), t, 0.06 * (k - 2), "octave grave")
    if k < 5:
        if k >= 2:                                                         # quelques écailles derrière, de plus en plus
            p.poser(eclats(g + 60, 0.0, 0.16 + 0.07 * k, 3 * (k - 1), ("D6", "F#6", "A6", "D7"), court=1.2), ts[-1] + 0.05, 0.13 + 0.02 * k, "écailles")
        return p
    t = I["FLAP"]
    p.poser(glisse(g + 51, 0.075, 800, 2600, lambda u: u ** 2 * np.clip((1 - u) / 0.07, 0, 1), 0.8), t - 0.080, 0.16, "l'air aspiré")
    p.poser(grand_flap(g + 52, 0.50, 172, 84, 0.046, 1.25, 0.72, 0.13, 0.64, 0.46), t, 1.10, "GRAND FLAP")
    p.poser(claque(g + 56, 1.0, 1.2, 1.2, 0.030, 0.20), t, 0.62, "la soie claque")
    p.poser(CLAC(g + 54, 1.0, 1.0, 0.0), t, 0.66, "CLAC")
    for i, (nm, a) in enumerate((("D5", 0.70), ("A5", 0.66), ("D6", 0.62), ("F#6", 0.50), ("A6", 0.34), ("D7", 0.20))):
        q = t + 0.006 + 0.013 * i                                          # l'accord s'ouvre comme une aile, du grave à l'aigu
        y = lame(hz(nm), d - q, r, 1.55 - 0.06 * i, 1.0, 0.35 if i == 0 else 0.1)
        p.poser(y, q, 1.05 * a, "accord " + nm)
    p.poser(lame(hz("D4"), d - t, r, 1.3, 0.2, 0.0), t, 0.15, "octave grave")
    p.poser(eclats(g + 60, 0.0, 0.85, 30, ("D6", "E6", "F#6", "A6", "B6", "D7"), court=1.3, chute=1.25), t + 0.07, 0.24, "écailles")
    return p


def finisher():
    """METAMORPHOSIS. Le fil de soie s'enroule ; trois coques, de plus en plus graves ; un vrai silence ; toc toc ; elle se fend ; FLAP ;
    deux battements de débutant ; un battement énorme ; elle file ; elle devient des écailles de lumière."""
    I = FINISHER
    p = Piste(DUREES["SW_Finisher"])
    a, b = I["soie"]                                                       # le fil tourne autour d'elle, de plus en plus vite et de plus en plus haut
    L = b - a
    n = N(L)
    u = np.linspace(0, 1, n)
    tour = 0.5 - 0.5 * np.cos(2 * np.pi * (4.0 * u + 3.2 * u ** 2))
    y = glisse(3001, L, 800, 3900, lambda v: (0.25 + 0.75 * v) * np.clip(v / 0.06, 0, 1) * np.clip((1 - v) / 0.08, 0, 1), 0.60, 0.55, 190)
    p.poser(norm(y * (0.22 + 0.78 * tour)), a, 0.30, "fil de soie")
    y = glisse(3002, L, 240, 760, lambda v: (0.3 + 0.7 * v) * np.clip(v / 0.06, 0, 1) * np.clip((1 - v) / 0.08, 0, 1), 0.8, 0.2)
    p.poser(norm(y * (0.30 + 0.70 * tour)), a, 0.12, "le fil tourne")
    for i, t in enumerate(I["coques"]):
        p.poser(coque(3010 + 3 * i, (1.16, 0.94, 0.76)[i], (0.75, 0.85, 1.0)[i]), t, (0.70, 0.86, 1.12)[i], "coque %d" % (i + 1))
    for i, t in enumerate(I["toc"]):
        p.poser(toc(3020 + i, (1.0, 1.035)[i]), t, (0.58, 0.64)[i], "toc")
    t = I["fend"]                                                          # la coque se fend : trois fêlures en 24 ms puis l'émail qui s'ouvre
    r = alea(3030)
    for dt, k, h in ((0.0, 1.0, 1.36), (0.0105, 0.52, 1.62), (0.0235, 0.66, 1.18), (0.041, 0.30, 1.85)):
        p.poser(o.frappe(EMAIL, 0.20, r, .00010, 0.55, hauteur=h, duree=0.62), t + dt, 0.56 * k, "fêlure")
        p.poser(o.tic_bruit(r, 1700, 6500, .0016, 0.02), t + dt, 0.34 * k, "fêlure, grain")
    p.poser(o.frappe(LAQUE, 0.16, r, .0004, 0.3), t, 0.36, "la coque lâche")
    p.poser(o.masse(200, 110, .018), t, 0.24, "masse")
    p.poser(claque(3034, 0.5, 1.1, 0.8, 0.012, 0.10, 900, 5200), t, 0.30, "l'air de la fente")
    a, b = I["poussiere"]
    p.poser(eclats(3035, 0.0, b - a, 46, ("A5", "D6", "E6", "F#6", "A6", "B6", "D7"), email=0.65, chute=1.15), a, 0.24, "éclats de jade")
    for i, (dt, h) in enumerate(((0.015, 0.95), (0.085, 1.12), (0.150, 1.28))):
        p.poser(o.frappe(EMAIL, 0.12, r, .0003, 0.25, hauteur=h, duree=0.4), a + dt, 0.20 - 0.05 * i, "gros morceaux")
    p.poser(glisse(3037, 0.24, 900, 2600, lambda v: v ** 1.3 * np.clip((1 - v) / 0.05, 0, 1), 0.8, 0.6, 110), I["FLAP"] - 0.245, 0.12, "les ailes se déplient")
    p.poser(grand_flap(3040, 0.42, 168, 96, 0.034, 1.1, 0.62, 0.070, 0.55, 0.32), I["FLAP"], 0.92, "FLAP")
    p.poser(claque(3042, 1.0, 1.1, 1.2, 0.022, 0.16), I["FLAP"], 0.44, "la soie claque")
    # deux battements de débutant : les deux ailes ne sont pas d'accord (24 puis 31 ms d'écart), l'air part vers le haut puis retombe
    for i, (t, dt, k, f0, f1) in enumerate(((I["battements"][0], 0.024, 0.50, 330, 640), (I["battements"][1], 0.031, 0.56, 620, 290))):
        p.poser(grand_flap(3050 + 4 * i, 0.16, 190 - 26 * i, 118 - 20 * i, 0.022, 1.0, 0.42, 0.03, 0.55, 0.15), t, k, "battement maladroit")
        p.poser(claque(3052 + 4 * i, 0.9, 0.8, 1.0, 0.012, 0.09), t + dt, 0.52 * k, "l'autre aile, en retard")
        p.poser(glisse(3053 + 4 * i, 0.13, f0, f1, lambda v: np.sin(np.pi * v ** 0.7) ** 1.2, 0.30, 0.1), t + 0.014, 0.30 * k, "houp")
    t = I["ENVOL"]
    p.poser(grand_flap(3070, 0.60, 150, 62, 0.066, 1.25, 0.46, 0.11, 0.84, 0.66), t, 1.36, "BATTEMENT ÉNORME")
    p.poser(claque(3072, 1.0, 0.9, 1.0, 0.024, 0.16), t, 0.36, "la soie claque")
    a, b = I["monte"]
    p.poser(glisse(3074, b - a, 420, 3100, lambda v: (0.30 + 0.70 * v ** 0.8) * np.clip(v / 0.25, 0, 1) * np.clip((1 - v) / 0.05, 0, 1), 0.75, 0.35, 120), a, 0.42, "elle file vers le ciel")
    t = I["eclat"]
    d = DUREES["SW_Finisher"] - t
    p.poser(claque(3080, 0.3, 1.0, 1.0, 0.012, 0.12, 700), t, 0.26, "éclat")
    for i, (nm, k) in enumerate((("D6", 1.0), ("F#6", 0.8), ("A6", 0.7), ("D7", 0.45))):
        p.poser(lame(hz(nm), d - 0.011 * i, r, 1.0, 1.2, 0.2), t + 0.011 * i, 0.20 * k, "accord de lumière")
    p.poser(eclats(3085, 0.0, d - 0.06, 40, ("D6", "E6", "F#6", "A6", "B6", "D7"), email=0.25, chute=1.1, court=1.1), t + 0.012, 0.50, "écailles qui tintent")
    return p


SONS = {"SW_Tir_Couche": tir_couche, "SW_Tir_Meca": tir_meca, "SW_Vide": vide, "SW_Sortie": sortie, "SW_Recharge": recharge, "SW_Inspect": inspect,
        "SW_Attente_Visite": attente_visite, "SW_Attente_Soleil": attente_soleil, **{"SW_Kill_%d" % k: (lambda k=k: kill(k)) for k in range(1, 6)},
        "SW_Finisher": finisher}

# ============================================================ NIVEAUX : les mêmes rôles que le Pirate et le Mosquito
NIVEAUX = {  # crete, cible (mesure, valeur), salle (envoi, longueur), pointes arrondies (dB), presence (dB au-dessus de 1,3 kHz), queue (s)
    "SW_Tir_Couche": dict(crete=-8.0, cible=("r150", -19.8), salle=(0.05, 0.05), pointes=5.0, queue=0.10, ref="8 dB sous une détonation normalisée, comme PI et MQ (crête -8,0 / -8,2 ; s100 -18,0 / -17,8 : à RMS égal il sonnerait plus fort qu'eux, il est plus clair)"),
    "SW_Tir_Meca": dict(crete=-1.0, cible=("r150", -17.1), salle=(0.06, 0.05), pointes=3.0, queue=0.02, ref="PI / MQ_Tir_Meca : RMS150 -17,1"),
    "SW_Vide": dict(crete=-1.5, cible=("r150", -20.2), salle=(0.06, 0.05), pointes=4.0, queue=0.04, ref="PI / MQ_Vide : RMS150 -20,2"),
    "SW_Sortie": dict(crete=-1.0, cible=("sonie", -20.4), salle=(0.09, 0.06), pointes=3.0, queue=0.05, drive=6.0, ref="PI / MQ_Sortie : sonie -19,8"),
    "SW_Recharge": dict(crete=-1.0, cible=("sonie", -22.7), salle=(0.08, 0.06), pointes=3.5, queue=0.03, ref="PI / MQ_Recharge : sonie -22,7"),
    "SW_Inspect": dict(crete=-1.0, cible=("sonie", -21.8), salle=(0.10, 0.08), pointes=4.0, queue=0.10, drive=3.0, ref="PI / MQ_Inspect : s100 -14,3 / -11,9 (le CLAC) ; la sonie du fichier est plus basse qu'eux (-18,9) exprès : ici il y a de vrais silences"),
    "SW_Attente_Visite": dict(crete=-2.0, cible=("sonie", -22.0), salle=(0.09, 0.07), pointes=5.0, queue=0.08, drive=5.0, ref="PI / MQ_Attente_* : sonie -20,8 (ici 1,2 dB dessous : un petit papillon)"),
    "SW_Attente_Soleil": dict(crete=-2.0, cible=("sonie", -22.0), salle=(0.09, 0.07), pointes=3.0, queue=0.08, ref="PI / MQ_Attente_* : sonie -20,8 (ici 1,2 dB dessous : de la soie)"),
    "SW_Kill_1": dict(crete=-1.8, cible=("s400", -12.9), salle=(0.08, 0.07), pointes=6.0, queue=0.10, drive=7.0, ref="entre MQ (-13,7) et PI (-11,8), sonie des 400 premières ms"),
    "SW_Kill_2": dict(crete=-1.6, cible=("s400", -11.6), salle=(0.08, 0.07), pointes=6.0, queue=0.12, drive=7.0, ref="entre MQ (-12,2) et PI (-11,0)"),
    "SW_Kill_3": dict(crete=-1.4, cible=("s400", -10.8), salle=(0.09, 0.07), pointes=6.0, queue=0.14, drive=7.0, ref="entre MQ (-10,8) et PI (-10,2)"),
    "SW_Kill_4": dict(crete=-1.2, cible=("s400", -10.0), salle=(0.09, 0.08), pointes=6.0, queue=0.18, drive=7.0, ref="entre MQ (-10,3) et PI (-9,4)"),
    "SW_Kill_5": dict(crete=-1.0, cible=("pointe", -8.6), salle=(0.11, 0.10), pointes=7.0, queue=0.30, drive=7.0, ref="entre MQ (-8,9) et PI (-8,4), les 400 ms les plus fortes"),
    "SW_Finisher": dict(crete=-1.0, cible=("sonie", -17.8), salle=(0.10, 0.09), pointes=3.0, queue=0.12, drive=6.0, ref="PI / MQ_Finisher : sonie -17,8"),
}
SILENCES = {"SW_Finisher": (FINISHER["silence"], FINISHER["silence2"]), "SW_Inspect": INSPECT["silences"]}        # de vrais zéros
APRES = {"SW_Tir_Couche": TIR["fin"]}                                            # plus rien après
DRIVE = {}


def niveau(x, quoi):
    return mq.glissante(x) if quoi == "pointe" else dl.niveau(x, quoi)


def porte(n, trous):
    """Volume qui descend à zéro en 60 ms avant chaque silence, et repart d'un coup après."""
    t = np.arange(n) / SR
    g = np.ones(n)
    for a, b in trous:
        v = np.clip((a - t) / min(0.06, 0.5 * (b - a) + 0.03), 0, 1)
        g *= np.where(t < b, v * v * (3 - 2 * v), 1.0)
    return g


def finaliser(p, nom, crete, cible, salle, pointes=2.0, queue=0.03, drive=4.0, presence=0.0, satur=0.7, ref=""):
    x = o.salle(p.x, alea(7000 + sum(map(ord, nom))), 0.45, salle[1], salle[0])
    trous = SILENCES.get(nom, ())
    x = x * porte(len(x), trous)
    x = o.biquad(x, *o._rbj("hp", 34.0))
    if presence:
        x = dl.etagere_haute(x, 1300.0, presence)
    x = norm(dl.arrondi(norm(bs.adoucir(x)), pointes))

    def essai(gdb):
        return bs.master(bs.limiteur(x * lin(gdb)) if gdb > 0 else x, crete, satur, queue)
    y, gdb = essai(0.0), 0.0
    if niveau(y, cible[0]) < cible[1]:
        bas, haut = 0.0, drive
        if niveau(essai(haut), cible[0]) >= cible[1]:
            for _ in range(8):
                mi = 0.5 * (bas + haut)
                bas, haut = (mi, haut) if niveau(essai(mi), cible[0]) < cible[1] else (bas, mi)
        gdb = haut
        y = essai(gdb)
    else:
        y = y * lin(cible[1] - niveau(y, cible[0]))
    for a, b in trous:
        y[N(a):N(b)] = 0.0
    if nom in APRES:
        y[N(APRES[nom]):] = 0.0
    DRIVE[nom] = gdb
    return y


# ============================================================ CE QU'ON MESURE (dans les .wav finis)
# ("A", libellé, t, bande) : attaque ; ("S", libellé, t, bande) : sommet d'un battement doux ; ("Z", libellé, a, b, bande) : zone.
CLIC, MED, AIR = (1500, None), (300, 3000), (200, 1200)


def evenements():
    E = {}
    E["SW_Tir_Couche"] = [("A", "LE BATTEMENT (poser la détonation ici)", 0.0, None), ("Z", "claquement soyeux", 0.0, 0.12, (1500, 5000)), ("Z", "l'aile revient", 0.07, 0.24, (1500, 5000)),
                          ("Z", "queue grave", 0.05, 0.45, (60, 400))]
    E["SW_Tir_Meca"] = [("A", "le chien s'abat", 0.0, CLIC), ("A", "le chien se réarme", MECA["arme"], CLIC)]
    E["SW_Vide"] = [("A", "clic sec", 0.0, CLIC), ("S", "les ailes sursautent pour rien", VIDE["aile1"], (300, 5000)), ("S", "et retombent", VIDE["aile2"], (300, 5000))]
    I = SORTIE
    E["SW_Sortie"] = [("S", "petit battement 1", I["aile1"], AIR), ("S", "petit battement 2", I["aile2"], AIR), ("A", "CLAC, calée en main", I["CLAC"], None),
                      ("Z", "les ailes reviennent", 0.47, 0.585, (1500, 5000)), ("A", "chien armé", I["chien"], CLIC)]
    I = RECHARGE
    E["SW_Recharge"] = [("A", "loquet, le barillet bascule", I["loquet"], CLIC), ("Z", "les ailes se lèvent", 0.12, 0.33, (1500, 5000))] \
        + [("A", "douille %d" % (i + 1), t, CLIC) for i, t in enumerate(I["douilles"])] \
        + [("A", "cartouche %d (%s)" % (i + 1, GAMME[i]), t, CLIC) for i, t in enumerate(I["cartouches"])] \
        + [("A", "CLAC du barillet", I["ferme"], None), ("S", "battement lent", I["aile"], AIR), ("A", "chien armé", I["chien"], CLIC)]
    I = INSPECT
    E["SW_Inspect"] = [("A", "on lève l'arme", I["leve"], CLIC), ("Z", "les ailes montent (soie)", *I["soie"], (1200, 5500)), ("A", "clac feutré : fermées", I["ferme"], None),
                       ("S", "frémissement 1", I["fremit1"], MED), ("S", "frémissement 2", I["fremit2"], MED), ("A", "CLAC CLAIR : le monarque entier", I["CLAC"], None),
                       ("S", "battement lent 1", I["aile1"], AIR), ("S", "battement lent 2", I["aile2"], AIR), ("Z", "souffle du tour", *I["tour"], AIR),
                       ("A", "paume", I["paume"], None)] + [("A", "cran %d" % (i + 1), t, CLIC) for i, t in enumerate(I["crans"])] \
        + [("A", "clac feutré : plaquées", I["clac"], None), ("A", "calée", I["cale"], None)]
    I = VISITE
    E["SW_Attente_Visite"] = [("S", "il approche %d" % (i + 1), t, MED) for i, t in enumerate(I["ailes"])] + [("A", "il se pose", I["pose"], CLIC), ("S", "l'arme répond", I["reponse"], AIR),
                              ("S", "il bat une fois", I["bat"], MED)] + [("S", "il s'en va %d" % (i + 1), t, MED) for i, t in enumerate(I["part"])]
    I = SOLEIL
    E["SW_Attente_Soleil"] = [("Z", "soie lente", *I["ouvre"], (1200, 5000)), ("Z", "elle se referme", *I["ferme"], (1200, 5000)), ("Z", "la lumière", 0.92, 1.45, (1000, 6000)), ("A", "tic", I["tic"], CLIC)]
    for k in range(1, 6):
        ts = KILL[k]["notes"]
        E["SW_Kill_%d" % k] = [("A", "LE KILL + note 1 (D5)", 0.0, None)] + [("A", "note %d (%s)" % (i + 1, GAMME[i]), t, CLIC) for i, t in enumerate(ts) if i]
    E["SW_Kill_5"].append(("A", "GRAND FLAP, l'accord s'ouvre", KILL[5]["FLAP"], None))
    I = FINISHER
    E["SW_Finisher"] = [("Z", "le fil de soie s'enroule", *I["soie"], (900, 5500))] + [("A", "coque %d : CLAC" % (i + 1), t, None) for i, t in enumerate(I["coques"])] \
        + [("A", "toc", I["toc"][0], None), ("A", "toc ", I["toc"][1], None), ("A", "LA COQUE SE FEND", I["fend"], None), ("Z", "éclats, poussière de jade", *I["poussiere"], (900, 6500)),
           ("A", "FLAP : les ailes", I["FLAP"], None), ("A", "battement maladroit 1", I["battements"][0], None), ("A", "battement maladroit 2", I["battements"][1], None),
           ("A", "LE BATTEMENT ÉNORME", I["ENVOL"], None), ("Z", "elle file vers le ciel", *I["monte"], (500, 4500)), ("A", "éclat, écailles", I["eclat"], CLIC)]
    return E


DESCRIPTIONS = {
    "SW_Tir_Couche": "Sous la détonation : un battement d'ailes sec et soyeux sur un petit coup de bois grave ; l'aile revient, à peine.",
    "SW_Tir_Meca": "Le chien s'abat, le barillet d'émail indexe 3 ms après ; le chien se réarme.",
    "SW_Vide": "Un clic sec, et les ailes qui sursautent pour rien.",
    "SW_Sortie": "Deux petits battements, l'air aspiré, LE CLAC (celui du couteau, une taille au-dessus), la soie qui revient, le chien.",
    "SW_Recharge": "Loquet, soie, six douilles légères, six chambres = six notes (ré mi fa dièse la si ré), CLAC d'émail et d'acier, battement lent, chien.",
    "SW_Inspect": "La soie monte, clac feutré, deux frémissements dans le silence, LE CLAC et son accord de verre, deux battements lents, le tour, la paume, six crans (les notes de la recharge, tout bas), clac "
                  "feutré, calée.",
    "SW_Attente_Visite": "Un petit monarque approche, se pose sur le guidon, l'arme lui répond plus grave, il bat une fois, il s'en va.",
    "SW_Attente_Soleil": "Les ailes s'ouvrent lentement, la lumière (trois verres sans attaque), elles se referment, tic.",
    "SW_Kill_1": "Le coup et une note (ré).", "SW_Kill_2": "Le coup et deux notes (ré mi).", "SW_Kill_3": "Le coup et trois notes (ré mi fa dièse), des écailles.",
    "SW_Kill_4": "Le coup et quatre notes (ré mi fa dièse la), plus d'écailles.",
    "SW_Kill_5": "Les cinq notes d'un trait, l'air aspiré, LE GRAND FLAP, l'accord de ré qui s'ouvre du grave à l'aigu, une pluie d'écailles.",
    "SW_Finisher": "METAMORPHOSIS : le fil de soie, trois coques de plus en plus graves, un vrai silence, toc toc, la coque se fend, FLAP, deux battements de débutant, le battement énorme, le ciel, les écailles.",
}


def pas_masques(x, seuil=-24.0):
    """La plus longue durée où la bande des pas (100-500 Hz, RMS sur 50 ms) dépasse le seuil : le même test que le Pirate."""
    k = N(0.05)
    v = 10 * np.log10(np.convolve(ws.bande(x, 100, 500, 0.12) ** 2, np.ones(k) / k, mode="same") + 1e-12)
    b = np.flatnonzero(np.diff(np.concatenate([[0], (v > seuil).astype(int), [0]])))
    return (max(b[1::2] - b[::2]) / SR if len(b) else 0.0), float(v.max())


def mesurer(nom, x):
    """Rend [(sorte, libellé, demandé, mesuré, à l'aveugle ou None, crête locale)] et les zones."""
    P = N(0.012)
    xp = np.concatenate([np.zeros(P), x])
    tp = dl.attaques_aveugles(x)
    out, zones = [], []
    for ev in evenements()[nom]:
        if ev[0] == "Z":
            _, lib, a, b, bd = ev
            e = np.sqrt(o.lisse(o.bande(x, *bd, 0.15) ** 2, 0.015))
            s = e[N(a):min(N(b), len(e))]
            k = np.nonzero(s > 0.25 * s.max())[0]
            zones.append((lib, a, b, bd, a + k[0] / SR, a + int(np.argmax(s)) / SR, a + k[-1] / SR))
            continue
        sorte, lib, t, bd = ev
        ta = max(float(tp[int(np.argmin(np.abs(tp - t)))]), 0.0) if len(tp) else None
        if sorte == "A":
            tm, cr = bs.attaque(xp, dl.env_bande(xp, bd), t + P / SR, 0.010, 0.012, t == 0)
            tm = max(tm - P / SR, 0.0)
        else:
            tm = o.sommet(x, t - 0.030, t + 0.030, *bd, 0.010)
            cr = db(np.max(np.abs(x[max(N(tm) - N(.01), 0):N(tm) + N(.01)])))
        out.append((sorte, lib, t, tm, ta, float(cr)))
    return out, zones


def ligne(nom, x):
    c, r, r150 = ws.stats(x)
    h8, h10, ce, ba = dl.diagnostic(x)
    return ("%-18s %.2f s crête %5.1f RMS %5.1f R150 %5.1f sonie %5.1f s400 %5.1f pointe %5.1f s100 %5.1f centre %4d <200 %2.0f%% 2,5-5k %2.0f%% >8k %.2f%% pas %.2f/%.2f acuité %.2f lim %.1f"
            % (nom, len(x) / SR, c, r, r150, dl.sonie(x), dl.sonie(x[:N(.4)]), mq.glissante(x), o.sonie_max(x), ce, ba, o.part(x, 2500, 5000), h8, pas_masques(x)[0], pas_masques(x, -30)[0], o.acuite(x),
               DRIVE.get(nom, -1)))


def fabriquer(nom, couches=False):
    p = SONS[nom]()
    x = finaliser(p, nom, **NIVEAUX[nom])
    assert len(x) == N(DUREES[nom]), nom
    ws.ecrire_wav(os.path.join(ICI, nom + ".wav"), x)
    x = bs.lire_wav(os.path.join(ICI, nom + ".wav"))
    o.image(x, os.path.join(ICI, nom + ".png"), [e[2] for e in evenements()[nom] if e[0] != "Z"])
    print(ligne(nom, x), flush=True)
    M, Zs = mesurer(nom, x)
    print("      " + "  ".join("%s%.3f>%.3f/%.3f" % (s, t, tm, ta) + ("!" if abs(tm - t) > .010 or abs(ta - t) > .010 else "") for s, _, t, tm, ta, _ in M), flush=True)
    for z in Zs:
        print("      zone %-28s %.2f-%.2f : début %.2f max %.2f fin %.2f" % (z[0], z[1], z[2], *z[4:]), flush=True)
    if couches:
        print(p.bilan(), flush=True)


def ecrire_fiches():
    """SONS.md et contacts.json, relus dans les .wav."""
    noms = [n for n in SONS if os.path.exists(os.path.join(ICI, n + ".wav"))]
    X = {n: bs.lire_wav(os.path.join(ICI, n + ".wav")) for n in noms}
    M = {n: mesurer(n, X[n]) for n in noms}
    C = {n: [round(tm, 3) for _, _, _, tm, _, _ in M[n][0]] for n in noms}
    with open(os.path.join(ICI, "contacts.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write("{\n" + ",\n".join('  "%s": %s' % (n, json.dumps(v)) for n, v in C.items()) + "\n}\n")
    att = [(n, *m) for n in noms for m in M[n][0]]
    A = [m for m in att if m[1] == "A"]
    S = [m for m in att if m[1] == "S"]
    hasard = np.mean([np.mean(np.abs(dl.attaques_aveugles(X[n])[None] - np.random.default_rng(1).uniform(0, len(X[n]) / SR, 2000)[:, None]).min(1) <= 0.010) for n in noms])
    pa, pb, ps = (max(L, key=lambda m: abs(m[i] - m[3])) for L, i in ((A, 4), (A, 5), (S, 4)))
    L = ["# Sons du Sheriff « WINGBEAT » : audio/bundles/wingbeat/wingbeat_sons.py", "",
         "Mono, 44,1 kHz, 16 bits. Faits maison (synthèse numpy), aucun enregistrement, aucune mélodie connue. **Personne ne les a encore écoutés** : tout est mesuré.",
         "Écrit par le script, à partir des .wav finis.", "",
         "- **Mesuré** : attaque dans sa bande (cherchée à ±10 ms de l'instant demandé) ou, pour un battement doux, sommet de son enveloppe (à ±30 ms).",
         "- **À l'aveugle** : l'attaque la plus proche trouvée par un détecteur qui ne connaît pas les instants demandés (le même que pour le Pirate et le Mosquito ; il lit 2 ms trop tôt).",
         "- **Sonie** : pondération K simplifiée, la même que les autres Sheriffs. s400 = 400 premières ms ; pointe = les 400 ms les plus fortes ; s100 = les 100 ms les plus fortes.",
         "- **Pas** : la plus longue durée où la bande des pas (100-500 Hz) dépasse -24 dBFS (et -30 dBFS). Le contrat demande moins de 0,6 s hors du finisher.",
         "- **Images** : traits verts = instants demandés ; repère rouge à droite = 2,5 à 5 kHz, la zone qui fatigue l'oreille.", "",
         "**Moments** : %d attaques sur %d à ±10 ms à l'aveugle (pire écart %.0f ms : %s, %s), pire écart dans sa bande %.0f ms ; %d battements doux sur %d à ±10 ms (pire %.0f ms : %s, %s)."
         % (sum(abs(m[5] - m[3]) <= .010 for m in A), len(A), 1000 * abs(pb[5] - pb[3]), pb[0], pb[2].strip(), 1000 * abs(pa[4] - pa[3]), sum(abs(m[4] - m[3]) <= .010 for m in S), len(S),
            1000 * abs(ps[4] - ps[3]), ps[0], ps[2].strip()),
         "Un instant tiré au hasard tomberait à ±10 ms d'une attaque dans %.0f %% des cas." % (100 * hasard), "",
         "## Niveaux, rôle par rôle", "",
         "| Fichier | Durée | Crête | RMS | Sonie | s400 | Pointe | s100 | Centre | 2,5-5 kHz | > 8 kHz | Pas -24 / -30 | Pirate (sonie, pointe) | Mosquito (sonie, pointe) |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    def autre(d, f):
        q = os.path.join(AUDIO, d, f + ".wav")
        if not os.path.exists(q):
            return "-"
        y = bs.lire_wav(q)
        return "%.1f / %.1f" % (dl.sonie(y), mq.glissante(y))
    AUTRES = {"SW_Attente_Visite": ("PI_Attente_Piece", "MQ_Attente_Visiteuse"), "SW_Attente_Soleil": ("PI_Attente_Navire", "MQ_Attente_Toilette")}
    for n in noms:
        x = X[n]
        c, r, r150 = ws.stats(x)
        pi, mo = AUTRES.get(n, (n.replace("SW_", "PI_"), n.replace("SW_", "MQ_")))
        L.append("| `%s` | %.2f s | %.1f | %.1f | **%.1f** | %.1f | %.1f | %.1f | %d Hz | %.0f %% | %.2f %% | %.2f / %.2f s | %s | %s |" % (
            n, len(x) / SR, c, r, dl.sonie(x), dl.sonie(x[:N(.4)]), mq.glissante(x), o.sonie_max(x), o.centre(x), o.part(x, 2500, 5000), o.part(x, 8000, SR / 2), pas_masques(x)[0], pas_masques(x, -30)[0],
            autre("pirate", pi), autre("moustique", mo)))
    ks = ["SW_Kill_%d" % k for k in range(1, 6)]
    if all(k in X for k in ks):
        L += ["", "## La série de kills monte", "", "| | 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|"]
        for lib, fn in (("durée (s)", lambda x: "%.1f" % (len(x) / SR)), ("crête (dBFS)", lambda x: "%.1f" % ws.stats(x)[0]), ("RMS (dBFS)", lambda x: "%.1f" % ws.stats(x)[1]),
                        ("sonie s400", lambda x: "%.1f" % dl.sonie(x[:N(.4)])), ("sonie, pointe", lambda x: "%.1f" % mq.glissante(x)),
                        ("énergie totale (dB)", lambda x: "%.1f" % (10 * np.log10(np.sum(x ** 2) / SR))), ("surface sonore (s de spectre plein)", lambda x: "%.2f" % mq.surface(x)),
                        ("centre du spectre (Hz)", lambda x: "%d" % o.centre(x)), ("acuité (1 rond, 2 clair, 3 perçant)", lambda x: "%.2f" % o.acuite(x))):
            L.append("| %s | %s |" % (lib, " | ".join(fn(X[k]) for k in ks)))
        for d, p_, lib in (("pirate", "PI", "Pirate, s400"), ("moustique", "MQ", "Mosquito, s400")):
            L.append("| %s | %s |" % (lib, " | ".join("%.1f" % dl.sonie(bs.lire_wav(os.path.join(AUDIO, d, "%s_Kill_%d.wav" % (p_, k)))[:N(.4)]) for k in range(1, 6))))
    if "SW_Finisher" in X:
        x = X["SW_Finisher"]
        L += ["", "## Les vrais silences", ""] + ["- `%s`, %.3f à %.3f s : plus fort échantillon %g" % (n, a, b, np.max(np.abs(X[n][N(a) + 1:N(b) - 1]))) for n in SILENCES if n in X for a, b in SILENCES[n]]
        L.append("- finisher, juste avant le silence (0,62 à 0,65 s) : crête %.0f dBFS ; entre les deux « toc » (0,88 à 0,915 s) : %.0f dBFS" % (db(np.max(np.abs(x[N(.62):N(.65)]))), db(np.max(np.abs(x[N(.88):N(.915)])))))
    L += ["", "## Pour caler", "",
          "- **Tir** : détonation, `SW_Tir_Couche` et `SW_Tir_Meca` au même instant, mêmes volumes que ceux du Pirate (la couche est déjà 8 dB sous une détonation normalisée).",
          "- **Kills** : un seul volume pour les cinq, la montée est dans les fichiers. 6 et plus : le 5, un peu plus aigu (1,03 puis 1,06).",
          "- **Kill 5 et finisher ensemble** : l'accord du kill 5 remplirait le silence de METAMORPHOSIS et couvrirait « toc toc ». Couper la piste du kill à 0,60 s en 0,08 s (`B.couper`) quand le",
          "  finisher joue ; rangs 1 à 3 : rien à faire ; rang 4 : à 0,62 s, pour un silence parfait.",
          "- **Le reste** : mêmes volumes que le Pirate et le Mosquito.", "", "## Moments", ""]
    for n in noms:
        L += ["### %s" % n, "", DESCRIPTIONS[n], "", "Niveau de référence : %s." % NIVEAUX[n]["ref"], "", "| Moment | Demandé | Mesuré | Écart | À l'aveugle | Crête locale |", "|---|---|---|---|---|---|"]
        L += ["| %s%s | %.3f | **%.3f** | %+.0f ms | %.3f | %.1f dBFS |" % (lib.strip(), " (sommet)" if s == "S" else "", t, tm, 1000 * (tm - t), ta, cr) for s, lib, t, tm, ta, cr in M[n][0]]
        for lib, a, b, bd, z0, zm, z1 in M[n][1]:
            L.append("| %s (zone, %s-%s Hz) | %.2f à %.2f | %.2f à %.2f, sommet %.2f | | | |" % (lib, bd[0], bd[1], a, b, z0, z1, zm))
        L.append("")
    with open(os.path.join(ICI, "SONS.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L).rstrip() + "\n")
    print("SONS.md et contacts.json écrits. " + L[11])
    for n, s, lib, t, tm, ta, _ in att:
        if abs(tm - t) > .010 or (s == "A" and abs(ta - t) > .010):
            print("  /!\\ %s %s : demandé %.3f, mesuré %.3f, à l'aveugle %.3f" % (n, lib, t, tm, ta))


def verif():
    print("== bords, continu, aigus, sifflement")
    for n in SONS:
        x = bs.lire_wav(os.path.join(ICI, n + ".wav"))
        print("%-18s 1er %+.4f dernier %+.4f continu %+.5f >9k %.3f %% >10k %.4f %% sifflement %s" % (n, x[0], x[-1], x.mean(), o.part(x, 9000, SR / 2), o.part(x, 10000, SR / 2),
                                                                                                   "%.0f dB %.0f Hz %.3f s" % o.sifflement(x)))
    print("== écart de couleur (dB, tiers d'octave) avec les autres Sheriffs")
    for role in ("Tir_Couche", "Tir_Meca", "Vide", "Sortie", "Recharge", "Inspect", "Kill_1", "Kill_2", "Kill_3", "Kill_4", "Kill_5", "Finisher"):
        a = np.maximum(mq.tiers(bs.lire_wav(os.path.join(ICI, "SW_%s.wav" % role))), -45)
        s = []
        for d, p in (("pirate", "PI_"), ("moustique", "MQ_"), ("reckoning", "RK_"), ("dawnlotus", "DL_"), ("watergun", "WG_"), ("requiem", "RQ_")):
            q = os.path.join(AUDIO, d, p + role + ".wav")
            if os.path.exists(q):
                s.append("%s%.1f" % (p, np.sqrt(np.mean((a - np.maximum(mq.tiers(bs.lire_wav(q)), -45)) ** 2))))
        print("%-12s %s" % (role, "  ".join(s)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    noms = [a for a in args if a in SONS]
    t0 = time.time()
    if not noms and "--md" not in args and "--verif" not in args:             # tout : un processus par son
        L = [(n, subprocess.Popen([sys.executable, "-I", "-B", os.path.abspath(__file__), n, "--sans-md"] + [a for a in args if a == "--couches"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)) for n in SONS]
        for n, q in L:
            print(q.communicate()[0].decode("utf-8", "replace").rstrip(), flush=True)
            assert q.returncode == 0, n
    for n in noms:
        fabriquer(n, "--couches" in args)
    if "--sans-md" not in args and "--verif" not in args:
        ecrire_fiches()
    if "--verif" in args:
        verif()
    print("(%.1f s)" % (time.time() - t0)) if "--sans-md" not in args else None
