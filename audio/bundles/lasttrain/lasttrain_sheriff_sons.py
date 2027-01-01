# -*- coding: utf-8 -*-
"""
SIX SHOTS : les 15 sons du Sheriff LAST TRAIN (MYTHIC), le revolver-locomotive, frère du couteau du même nom.
100 % synthèse numpy, faits maison. Aucun enregistrement, aucun son repris d'un clip, d'un film, d'un jeu ou d'un artiste, aucune mélodie connue.

  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B audio/bundles/lasttrain/lasttrain_sheriff_sons.py [noms...]
      sans nom : les 15 sons (en parallèle), puis SONS.md et contacts.json   [--couches] part d'énergie de chaque couche
      [--md] réécrit seulement SONS.md et contacts.json                      [--verif] contrôles : niveaux, graves, vapeur, pas, notes

Écrit ici : <nom>.wav (mono, 44,1 kHz, 16 bits), <nom>.png (enveloppe + spectrogramme), SONS.md, contacts.json.
Contrat : docs/bundles/CONTRAT_SONS.md. Direction : docs/bundles/DIRECTION_ARTISTIQUE.md §3.4 à §3.8.

MÊME ATELIER QUE LE COUTEAU : les timbres de base (bouffée, choc de fonte, cliquet, rail, cloche de gare, sifflet, passage du train) sont ceux de
audio/couteaux/lasttrain/lasttrain_sons.py, importés tels quels (jamais modifiés), avec ses outils (../couteaux/monarch/outils_sons.py).

POUR DÉPLACER UN MOMENT : changer INSTANTS et relancer. Rien d'autre.

Les règles : chaque bouffée dure moins de 0,20 s (mesuré) ; le sifflet (587 et 740 Hz) n'existe que dans SL_Kill_5 et SL_Finisher_Special ; dans
NIGHT EXPRESS le train EMMÈNE : aucun bruit de choc ; les notes sont toutes dans ré majeur / si mineur, autour des deux notes du sifflet.
"""
import importlib.util, json, os, sys
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.dirname(os.path.dirname(ICI))
_s = importlib.util.spec_from_file_location("lasttrain_couteau", os.path.join(AUDIO, "couteaux", "lasttrain", "lasttrain_sons.py"))
lt = importlib.util.module_from_spec(_s)
_s.loader.exec_module(lt)
o = lt.o
SR, N, T = o.SR, o.N, o.T

# ============================================================ LES INSTANTS (secondes depuis le début du fichier)
DOUILLES = (0.360, 0.404, 0.452, 0.497, 0.551, 0.600)
CARTOUCHES = (0.80, 0.90, 1.00, 1.10, 1.20, 1.30)
INSTANTS = {
    "SL_Tir_Couche": dict(COUP=0.0),
    "SL_Tir_Meca": dict(mecanique=0.0, chien=0.120),
    "SL_Vide": dict(clic=0.0, vapeur=0.060),
    "SL_Sortie": dict(roues=(0.05, 0.38), CHOC=0.40, bouffee=0.42, frein=(0.50, 0.66), chien=0.588),
    "SL_Recharge": dict(loquet=0.10, douilles=DOUILLES, pelletee=CARTOUCHES, PORTE=1.36, tchouf=(1.42, 1.60), chien=1.80),
    "SL_Inspect": dict(leve=0.20, rails=0.50, tchouf=(0.70, 1.00, 1.24, 1.42, 1.57), regime=(1.57, 2.20), frein=(2.20, 2.60), tour=(2.80, 3.40), paume=3.40,
                       levier=3.65, jet=3.70, CALEE=4.35),
    "SL_Attente_Soupape": dict(tension=(0.30, 0.90), PSCHIT=0.90, retombe=1.15),
    "SL_Attente_Gare": dict(rond=0.40, CLOCHE=0.45, cran=(1.20, 1.55)),
    "SL_Kill_1": dict(tchouf=(0.0,)),
    "SL_Kill_2": dict(tchouf=(0.0, 0.115)),
    "SL_Kill_3": dict(tchouf=(0.0, 0.110, 0.205)),
    "SL_Kill_4": dict(tchouf=(0.0, 0.105, 0.195, 0.270)),
    "SL_Kill_5": dict(tchouf=(0.0, 0.090, 0.168, 0.234), FONTE=0.310, SIFFLET=0.350),
    "SL_Finisher": dict(tac=(0.18, 0.32, 0.46), TAMPON=0.62, ressort=(1.05, 1.20), PINCE=1.25, confettis=1.28, cloche=1.40, train=(1.45, 1.95)),
    "SL_Finisher_Special": dict(rails=(0.25, 0.95), traverses=tuple(round(0.25 + 0.70 * (i / 11) ** 0.94, 3) for i in range(12)), sifflet=(0.90, 1.11), train=(1.10, 2.00),
                                DING=(2.00, 2.12), loin=(2.00, 3.10), ETOILE=3.15),
}
DUREES = {"SL_Tir_Couche": 0.60, "SL_Tir_Meca": 0.20, "SL_Vide": 0.32, "SL_Sortie": 0.85, "SL_Recharge": 2.00, "SL_Inspect": 4.80, "SL_Attente_Soupape": 1.80,
          "SL_Attente_Gare": 2.40, "SL_Kill_1": 0.50, "SL_Kill_2": 0.60, "SL_Kill_3": 0.70, "SL_Kill_4": 0.90, "SL_Kill_5": 1.80, "SL_Finisher": 2.30, "SL_Finisher_Special": 3.90}

# ============================================================ LES MATIÈRES : (fréquence Hz, constante de temps s, poids)
ACIER_PELLE = [(520, .012, .45), (905, .015, .8), (1430, .013, 1.0), (2280, .008, .55), (3350, .005, .25)]
CHARBON = [(430, .0050, .55), (1150, .0036, .75), (1730, .0030, 1.0), (2600, .0021, .6), (3900, .0013, .28)]
DOUILLE = [(610, .010, .40), (985, .021, .85), (1640, .019, 1.0), (2590, .012, .55), (3720, .007, .28)]          # grosse douille de laiton, lourde : elle tinte bas
DISTRIBUTEUR = [(310, .014, .8), (540, .012, 1.0), (930, .009, .8), (1560, .006, .5), (2500, .0035, .25)]
BOIS_TAMPON = [(142, .030, .9), (228, .026, 1.0), (365, .020, .95), (590, .013, .65), (940, .008, .38), (1500, .004, .20)]
PINCE = [(690, .018, .45), (1180, .034, 1.0), (1790, .030, .85), (2740, .019, .6), (3980, .010, .32), (5300, .005, .14)] + o.nuee_modes(231, 8, 800, 4600, .006, .25)
REGULATEUR = [(1320, .030, .55), (2210, .016, .35), (3080, .010, .20)]                                           # la boule de laiton au bout du levier
PELLETEES = ("D5", "E5", "F#5", "A5", "B5", "D6")              # la fonte du foyer répond un degré plus haut à chaque pelletée
BIELLES = ("D6", "F#6", "A6", "D7")                            # l'accord de ré, une note par bouffée : le sifflet du 5e kill arrive dessus
VOIX = ("F#4", "A4", "B4", "D5")                               # la cheminée, plus haut à chaque bouffée


# ============================================================ LES TIMBRES NEUFS
VAPEUR = []                                                    # la durée de chaque bouffée et de chaque jet posés (30 dB sous leur sommet) : SONS.md le vérifie


def bouffee(*a):
    """La bouffée du couteau, telle quelle ; on note combien de temps elle dure."""
    y = lt.bouffee(*a)
    VAPEUR.append(lt.duree_bouffee(y, -30))
    return y


def grave(f0, f1, tau, d, glisse=0.010, riche=1.0):
    """Le poids, audible aussi sur un téléphone : la fondamentale et ses harmoniques 2, 3 et 4, plus brèves."""
    y = o.masse(f0, f1, tau, d, glisse)
    for h, a, k in ((2, .55, .80), (3, .34, .62), (4, .18, .48)):
        y = y + riche * a * o.masse(f0 * h, f1 * h, tau * k, d, glisse)
    return o.norm(y)


def doux(y, fin=.05):
    """Éteint les dernières millisecondes d'un son qui sonne encore : aucune coupure audible."""
    n = min(N(fin), len(y))
    y = y.copy()
    y[len(y) - n:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, n))
    return y


def egal(y, cible=-11.0, d=.08):
    """Même force à l'oreille (sonie des 80 premières ms) pour toutes les bouffées, pelletées ou crans d'une série : seuls les gains font la montée."""
    k = o.ponderation_k(y)[:N(d)]
    return y * o.lin(cible + .691 - 10 * np.log10(np.sum(k ** 2) / N(d) + 1e-12))


def gros_choc(g, h=1.0, force=1.0, sec=1.0, d=0.42):
    """La machine entière encaisse : la fonte du couteau, une taille au-dessus. Trois contacts en 14 ms (tôles et rivets), 120 Hz dessous, 640 Hz qui tinte."""
    r, v = o.alea(lt.G_FONTE), o.alea(g)
    M = o.varier(lt.FONTE, v)
    p = o.Piste(d)
    for t, a, hh, c in ((0.0, 1.0, 1.0, .00022), (0.0052, 0.55, 1.04, .00022), (0.0138, 0.26 * force, 0.93, .00030)):
        p.poser(o.frappe(M, min(d, 0.34), r, c, 0.32, hauteur=h * hh, duree=1.25 / sec), t, a, "fonte")
        p.poser(o.tic_bruit(r, 700, 4600, .0011), t, 0.42 * a, "pointe")
    p.poser(grave(185 * h, 118 * h, .030 * (0.8 + 0.3 * force) / sec, min(d, 0.34), 0.012), 0, 0.62 + 0.14 * force, "masse 120 Hz")
    if force > 0.8:
        p.poser(grave(105, 58, .050 * force / sec, d, 0.020, 0.7), 0.001, 0.34 * force, "le sol")
    n = N(min(d, 0.25))
    t = np.arange(n) / SR
    p.poser(o.norm(o.causal(r.standard_normal(n) * np.exp(-t / (.020 * force / sec)), 160, 1100)), 0.0004, 0.34, "la tôle souffle")
    return o.tasser(p.x, 6) * np.clip((len(p.x) - np.arange(len(p.x))) / N(0.05), 0, 1)


def rail(g, note, d=0.30, duree=1.0):
    """Le rail du couteau (barre d'acier libre), accordé : sa raie principale est la note demandée."""
    f = o.hz(note) if isinstance(note, str) else note
    M = [(q * f / 1080, tau * duree, a) for q, tau, a in lt.RAIL] + [(f * 1.51, .050 * duree, .26), (f * 2.83, .030 * duree, .22)]
    return doux(o.frappe(M, d, o.alea(g), .00022, 0.25, frisson=.0042, jumeau=.60), .4 * d)


def levier(g, h=1.0, lourd=1.0):
    """Le chien est un levier de régulateur : le cran d'acier tombe, la boule de laiton répond, le bras bute 15 ms après."""
    r = o.alea(g)
    p = o.Piste(0.16)
    p.poser(lt.loquet(g, 0.92 * h), 0, 1.0, "cran")
    p.poser(o.frappe(REGULATEUR, 0.14, r, .00015, .2, hauteur=h), 0, 0.30, "boule de laiton")
    p.poser(o.frappe(lt.FONTE[:6], 0.10, r, .00035, 0.2, hauteur=1.18 * h, duree=.55), 0.0150, 0.42 * lourd, "butée")
    p.poser(grave(210, 145, .012, 0.10, .006), 0.0005, 0.34 * lourd, "poids")
    return doux(o.tasser(p.x, 4))


def cran_roue(g, h=1.0, fer=0.5):
    """Une grande roue passe un rayon : cliquet et jante."""
    r = o.alea(g)
    p = o.Piste(0.09)
    p.poser(lt.loquet(g, h), 0, 1.0)
    p.poser(o.frappe([(420, .010, 1), (735, .009, .8), (1210, .006, .5)], 0.08, r, .0004, .2, hauteur=h), 0, fer)
    return doux(o.norm(p.x), .02)


def frein(g, d, f0=905.0, f1=520.0, doux=1.0):
    """Le frein du couteau, à la durée voulue : fonte contre fonte, tout sous 3 kHz, le grain ralentit avec la roue."""
    r = o.alea(g)
    n = N(d)
    t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(np.linspace(f0, f1, n) * (1 + 0.012 * o.norm(o.bande(r.standard_normal(n), 30, 160, .3)))) / SR
    grain = 0.66 + 0.34 * np.sin(2 * np.pi * np.cumsum(np.linspace(64, 22, n)) / SR)
    crisse = (np.sin(ph) + 0.55 * np.sin(1.513 * ph + 1) + 0.25 * np.sin(2.21 * ph + 2)) * grain
    env = o.cloche(n, 0.22 * d, 0.20 * d, 0.36 * d) * np.clip((n - np.arange(n)) / N(0.25 * d), 0, 1)
    y = o.norm(crisse * env) * 0.50 / doux + o.regler_forme(o.bande(r.standard_normal(n), 420, 2200, 0.3) * (0.5 + grain), env) * 0.85
    return o.norm(o.bande(y, None, 2600, .25))


def jet(g, d=0.18, lo=800, hi=4200, f=700.0, vif=1.0):
    """La soupape : « pschit ». Elle s'ouvre d'un coup, le souffle s'éclaircit en s'épuisant et se referme net, avant 0,20 s."""
    r = o.alea(g)
    n = N(d)
    t = np.arange(n) / SR
    env = (1 - np.exp(-t / .0015)) * np.exp(-t / (.060 * d / .18)) * np.clip((d - t) / (0.30 * d), 0, 1) ** 1.3
    p = o.Piste(d)
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), lo, hi, 0.35), env, 0.006), 0, 0.66 * vif, "souffle")
    p.poser(o.regler_forme(o.bruit_mobile(r, d, lambda u: f * (1.7 - 0.8 * np.clip(u / d, 0, 1)), 0.7), env, 0.006), 0, 1.0, "corps")
    p.poser(o.tic_bruit(r, 900, 5000, .0008), 0, 0.45, "le clapet")
    p.poser(o.frappe(lt.LOQUET, 0.05, r, .0002, .3, hauteur=1.15), 0, 0.30, "le clapet")
    VAPEUR.append(lt.duree_bouffee(p.x, -30))
    return o.tasser(p.x, 3)


def feu(r, d, f, forme, vie=0.35):
    """Le feu attisé : un souffle rond qui danse (pas un chuintement)."""
    n = N(d)
    y = o.bruit_mobile(r, d, f if callable(f) else (lambda u: f), 0.75)
    danse = 1 + vie * o.norm(o.bande(r.standard_normal(n), 9, 30, .3))
    return o.norm(o.regler_forme(y, forme, 0.010) * danse)


def pelletee(g, k):
    """Une pelletée : la pelle cogne le bord du foyer, une poignée de charbon roule, la fonte répond (un degré plus haut), le feu reprend « fouf »."""
    r = o.alea(g)
    p = o.Piste(0.16)
    p.poser(o.frappe(ACIER_PELLE, 0.08, r, .00020, .35, hauteur=1 + 0.02 * k), 0, 0.62, "pelle")
    p.poser(o.tic_bruit(r, 900, 4800, .0009), 0, 0.34, "pelle : la pointe")
    p.poser(grave(200, 128, .014, 0.10, .007), 0, 0.50, "pelle : le poids")
    for i in range(13):                                                        # le charbon : des morceaux, pas un bruit blanc
        t = 0.003 + r.exponential(0.016)
        if t < 0.060:
            p.poser(o.frappe(CHARBON, 0.03, r, .00018, .5, hauteur=float(r.uniform(.72, 1.35))), t, float(r.uniform(.18, .42)) * (1 - 0.5 * t / .06), "charbon")
    n = N(0.055)
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), 900, 3600, .35), o.cloche(n, .010, .009, .014)), 0.001, 0.22, "le charbon roule")
    p.poser(rail(g + 1, PELLETEES[k], 0.14, 0.42), 0.0005, 0.26, "la fonte répond")
    n = N(0.13)
    p.poser(feu(r, 0.13, lambda u: (300 + 62 * k) * (1 + 0.5 * np.clip(u / .05, 0, 1)), o.cloche(n, .034, .030, .026) * np.clip((n - np.arange(n)) / N(.03), 0, 1)),
            0.008, 0.30 + 0.075 * k, "le feu reprend")
    return o.tasser(p.x, 4)


def douille(g, h=1.0):
    """Une douille lourde tombe sur la tôle de la cabine, puis rebondit une fois."""
    r = o.alea(g)
    p = o.Piste(0.20)
    M = o.varier(DOUILLE, r, 2)
    p.poser(o.frappe(M, 0.14, r, .00016, .25, hauteur=h), 0, 1.0, "douille")
    p.poser(o.frappe(lt.FONTE[:6], 0.07, r, .0005, .2, hauteur=1.1, duree=.5), 0, 0.42, "tôle")
    p.poser(o.frappe(M, 0.10, r, .00018, .25, hauteur=h * 1.05, duree=.6), float(r.uniform(.021, .029)), 0.34, "rebond")
    return doux(o.norm(p.x))


def chanter(g, d, notes, env, glisse=None, vibre=(5.0, 9.0), eclat=0.12):
    """L'acier du rail chante : des partiels doublés (ils battent), jamais un bip. notes : [(Hz, poids)] ; glisse(u) : facteur de hauteur (u de 0 à 1)."""
    r = o.alea(g)
    n = N(d)
    u = np.arange(n) / max(n - 1, 1)
    k = glisse(u) if glisse else np.ones(n)
    y = np.zeros(n)
    for f, a in notes:
        for q, b in ((1.0, 1.0), (1.0045, .7), (0.9968, .5)):
            ph = 2 * np.pi * np.cumsum(f * q * k * (1 + 0.0025 * o.norm(o.bande(r.standard_normal(n), 2, 14, .3)))) / SR + r.uniform(0, 6.28)
            am = 1 + 0.25 * np.sin(2 * np.pi * np.cumsum(vibre[0] + (vibre[1] - vibre[0]) * u) / SR + r.uniform(0, 6.28))
            y += a * b * am * (np.sin(ph) + eclat * np.sin(2.756 * ph + 1))
    return o.norm(y * env(u))


def traverse(g, note):
    """Une traverse se pose : du chêne accordé (partiels 1 / 4 / 9,2 d'une lame de bois), un soupçon d'acier."""
    f = o.hz(note)
    r = o.alea(g)
    p = o.Piste(0.26)
    p.poser(o.lame_bois_verre(f, 0.25, r, 0.55, 0.20, 0.9), 0, 1.0)
    p.poser(o.frappe([(300, .012, 1), (560, .009, .7), (980, .005, .4)], 0.07, r, .0005, .2), 0, 0.45)
    p.poser(o.tic_bruit(r, 700, 3000, .0008), 0, 0.14)
    return doux(o.norm(p.x), .08)


def papier(r, d, pic, lo=1100, hi=5200, grain=0.0, chute=None):
    """Du papier épais qui glisse. grain : fréquence des dents du rouleau (0 = lisse)."""
    n = N(d)
    y = o.bande(r.standard_normal(n), lo, hi, .35)
    if grain:
        y = y * (0.35 + np.abs(np.sin(np.pi * grain * np.arange(n) / SR)) ** 3)
    return o.regler_forme(y, o.cloche(n, pic, pic * .96, chute or (d - pic) * .3) * np.clip((n - np.arange(n)) / N(min(.012, d * .2)), 0, 1))


def tac(g, h=1.0):
    """Le distributeur sort le billet d'un cran : le rouleau pousse, la butée tombe."""
    r = o.alea(g)
    p = o.Piste(0.16)
    p.poser(o.frappe(DISTRIBUTEUR, 0.12, r, .00022, .3, hauteur=h), 0, 1.0, "butée")
    p.poser(o.tic_bruit(r, 900, 4200, .0009), 0, 0.42, "pointe")
    p.poser(lt.loquet(g, 1.05 * h), 0.0045, 0.34, "cliquet")
    p.poser(grave(205 * h, 140 * h, .018, 0.12, .007), 0, 0.50, "poids")
    return o.tasser(p.x, 5)


def tampon(g):
    """LE coup de tampon : un gros bloc de bois sur une liasse de papier, sur un bureau de chêne. Gros, mat, aucune résonance de métal."""
    r = o.alea(g)
    p = o.Piste(0.40)
    p.poser(o.frappe(BOIS_TAMPON, 0.30, r, .00036, .35, hauteur=1.15), 0, 1.60, "bois")
    p.poser(o.frappe(BOIS_TAMPON, 0.22, r, .00055, .30, hauteur=0.83, duree=.8), 0.0060, 0.55, "le bloc s'assoit")
    n = N(0.06)
    t = np.arange(n) / SR
    p.poser(o.norm(o.causal(r.standard_normal(n) * np.exp(-t / .0052), 420, 4300)), 0, 0.90, "papier : la claque")
    p.poser(o.norm(o.causal(r.standard_normal(n) * (1 - np.exp(-t / .002)) * np.exp(-t / .015), 240, 1200)), 0.001, 1.05, "papier : l'épaisseur")
    p.poser(grave(178, 96, .046, 0.38, .014, 1.5), 0, 0.62, "le bureau")
    p.poser(grave(92, 54, .070, 0.40, .020, .5), 0.001, 0.26, "le sol")
    return o.tasser(p.x, 7) * np.clip((len(p.x) - np.arange(len(p.x))) / N(.08), 0, 1)


def pince(g):
    """LE CLAC de la pince de contrôleur : le poinçon traverse le carton, les mâchoires de laiton se referment 9 ms après, le ressort les rouvre."""
    r = o.alea(g)
    p = o.Piste(0.34)
    p.poser(o.tic_bruit(r, 1200, 6500, .0008), 0, 0.80, "poinçon")
    p.poser(o.frappe([(1510, .006, .8), (2380, .006, 1), (3620, .004, .7), (5100, .0025, .3)], 0.05, r, .00010, .4), 0, 0.70, "poinçon : acier")
    n = N(0.016)
    p.poser(o.norm(o.causal(r.standard_normal(n) * np.exp(-np.arange(n) / SR / .0034), 1300, 5600)), 0.0004, 0.45, "le carton cède")
    M = o.varier(PINCE, r, .8)
    p.poser(o.frappe(M, 0.26, r, .00014, .3), 0.0002, 0.55, "mâchoires (elles vibrent déjà)")
    p.poser(o.frappe(M, 0.26, r, .00018, .3, hauteur=.985), 0.0092, 0.95, "mâchoires")
    p.poser(grave(225, 148, .022, 0.20, .007), 0.0088, 0.72, "la poigne")
    p.poser(grave(240, 170, .010, 0.10, .005), 0, 0.42, "le poinçon pousse")
    p.poser(o.frappe(PINCE[:4], 0.12, r, .0003, .2, hauteur=1.12, duree=.5), 0.082, 0.085, "le ressort rouvre")
    return doux(o.tasser(p.x, 5), .08)


def ressort(g, d):
    """Le ressort de la pince se bande : des spires d'acier qui montent, cran après cran."""
    r = o.alea(g)
    p = o.Piste(d + 0.05)
    t, i = 0.0, 0
    while t < d:
        u = t / d
        p.poser(o.frappe([(880, .012, .8), (1410, .010, 1), (2190, .007, .6), (3300, .004, .3)], 0.05, r, .00022, .3, hauteur=0.80 + 0.55 * u), t, 0.35 + 0.65 * u)
        t += 0.021 - 0.009 * u
        i += 1
    return o.norm(p.x)


def etoile(g, f, d):
    """Une seule note de verre : l'étoile. Attaque douce, trois partiels de verre, elle scintille une fois et s'éteint."""
    r = o.alea(g)
    t = T(d)
    y = np.zeros_like(t)
    for h, tau, a in ((0.5, .16, .10), (1.0, .30, 1.0), (2.756, .13, .17), (5.404, .05, .035)):
        for q, b in ((1.0, 1.0), (1.0016, .18)):
            y += a * b * np.sin(2 * np.pi * f * h * q * t + r.uniform(0, .6)) * np.exp(-t / tau)
    y = o.norm(y * (1 - np.exp(-t / .0016)))
    y[:N(.012)] += 0.07 * o.tic_bruit(r, 1500, 5000, .0008)
    return o.norm(y) * np.clip((d - t) / .15, 0, 1)


def vallee(x, g, envoi=0.5, tau=0.22, duree=0.9, lo=260, hi=2200, retard=0.030):
    """La vallée, la nuit : ce qui est loin revient en écho doux."""
    y = o.salle(x, o.alea(g), duree, tau, 1.0, lo, hi, retard) - x
    return x + envoi * y * np.sqrt(np.sum(x ** 2) / (np.sum(y ** 2) + 1e-12))                     # envoi : l'écho face au son direct (en efficace)


def pad(y, d):
    return np.pad(doux(y), (0, max(N(d) - len(y), 0)))


# ============================================================ LE TIR
def tir_couche():
    """Sous la détonation : un coup de fonte (120 Hz, 640 Hz) et un « tchouf » très court. Lourd, sec."""
    p = o.Piste(DUREES["SL_Tir_Couche"])
    p.poser(o.bande(gros_choc(1001, 1.0, 0.8, 1.35, 0.30), 95, None, .5), 0, 1.0, "fonte")
    p.poser(o.frappe([(640, .050, 1), (873, .020, .6), (1190, .018, .7), (1680, .012, .5), (2350, .008, .35)], 0.30, o.alea(1002), .00016, .3), 0, 0.50, "640 Hz qui tinte")
    p.poser(bouffee(1003, 430, 0.13, 1.6, 0.6, 0.80, 0.9), 0.006, 0.80, "tchouf")
    n = N(0.36)
    t = np.arange(n) / SR
    r = o.alea(1005)
    y = o.norm(o.causal(r.standard_normal(n), 70, 240)) * (1 - np.exp(-t / .006)) * np.exp(-t / .075) * np.clip((n - np.arange(n)) / N(.08), 0, 1)
    p.poser(o.norm(y), 0.010, 0.42, "queue grave")
    return p


def tir_meca():
    p = o.Piste(DUREES["SL_Tir_Meca"])
    p.poser(gros_choc(1011, 1.22, 0.5, 1.7, 0.11), 0, 1.0, "le levier s'abat")
    p.poser(lt.loquet(1012, 0.88), 0, 0.50, "le cran lâche")
    p.poser(cran_roue(1014, 0.80), 0.046, 0.24, "quart de tour : la bielle")
    p.poser(cran_roue(1015, 0.90), 0.078, 0.15, "quart de tour : la bielle")
    p.poser(levier(1016, 1.0), 0.120, 0.80, "levier armé")
    return p


def vide():
    p = o.Piste(DUREES["SL_Vide"])
    p.poser(levier(1021, 1.10, 0.5), 0, 1.0, "clic sec")
    p.poser(bouffee(1023, 300, 0.10, 0.5, 0.05, 0.75, 1.4), 0.060, 0.20, "plus de pression : un souffle maigre")
    p.poser(o.frappe([(640, .030, 1), (1290, .012, .3)], 0.16, o.alea(1025), .0004, .1), 0.060, 0.10, "la fonte vide")
    return p


# ============================================================ LES GESTES
def sortie():
    I = INSTANTS["SL_Sortie"]
    p = o.Piste(DUREES["SL_Sortie"])
    a, b = I["roues"]
    ts = a + (b - 0.012 - a) * (np.arange(8) / 7)                                                  # un tour et demi de roue à 5 rayons
    for i, t in enumerate(ts):
        p.poser(cran_roue(1101 + i, 0.84 + 0.030 * i), float(t), 0.135 + 0.020 * i, "roues")
    d = I["CHOC"] - 0.04
    p.poser(lt.souffle(1110, d + 0.01, d * 0.90, 170, 560, 400, 0.02), 0.04, 0.13, "l'arme monte")
    p.poser(gros_choc(1111, 1.0, 1.15, 1.0), I["CHOC"], 1.0, "CHOC")
    p.poser(bouffee(1113, 370, 0.17, 1.2, 0.3, 1.0, 1.2), I["bouffee"], 0.46, "bouffée")
    a, b = I["frein"]
    p.poser(frein(1115, b - a, 820, 500), a, 0.11, "frein doux")
    for i, (t, q) in enumerate(((0.505, .12), (0.555, .10))):
        p.poser(cran_roue(1117 + i, 0.88 - 0.05 * i), t, q, "les roues ralentissent")
    p.poser(levier(1119), I["chien"], 0.40, "levier armé")
    p.poser(cran_roue(1121, 0.72, 0.9), b, 0.17, "les roues s'arrêtent")
    return p


def recharge():
    I = INSTANTS["SL_Recharge"]
    p = o.Piste(DUREES["SL_Recharge"])
    p.poser(levier(1201, 0.95, 1.2), I["loquet"], 0.52, "loquet")
    p.poser(lt.grincement(1203, 0.070, 50, 82), I["loquet"] + 0.030, 0.12, "la charnière")
    p.poser(gros_choc(1205, 1.20, 0.4, 1.9, 0.14), I["loquet"] + 0.118, 0.20, "le barillet bute")
    for i, t in enumerate(I["douilles"]):
        p.poser(douille(1211 + i, (1.0, 1.09, 0.94, 1.14, 1.03, 0.90)[i]), t, (0.34, 0.30, 0.36, 0.30, 0.34, 0.38)[i], "douilles")
    for k, t in enumerate(I["pelletee"]):
        p.poser(egal(pelletee(1221 + 3 * k, k)), t, 0.40 * 1.10 ** k, "pelletées")
    a, b = I["pelletee"][0] + 0.03, I["PORTE"]                                                      # le feu : il ronfle un peu plus à chaque pelletée, la porte le coupe net
    n = N(b - a)
    u = np.arange(n) / n
    p.poser(feu(o.alea(1245), b - a, lambda t: 380 + 330 * np.clip(t / (b - a), 0, 1), (0.16 + 0.84 * u ** 1.5) * np.clip((1 - u) * (b - a) / .006, 0, 1), 0.5), a, 0.105, "le feu")
    p.poser(gros_choc(1251, 1.06, 1.1, 1.15), I["PORTE"], 1.0, "PORTE de foyer")
    p.poser(lt.loquet(1253, 0.78), I["PORTE"] + 0.021, 0.42, "le verrou de la porte")
    for i, t in enumerate(I["tchouf"]):
        p.poser(bouffee(1255 + i, (392, 466)[i], 0.16, 1.15, 0.9, 1.0, 1.3), t, (0.62, 0.50)[i], "tchouf")
        p.poser(cran_roue(1257 + i, 0.86 + .06 * i), t, 0.16, "bielle")
    p.poser(levier(1259), I["chien"], 0.46, "levier armé")
    return p


def inspect():
    I = INSTANTS["SL_Inspect"]
    p = o.Piste(DUREES["SL_Inspect"])
    p.poser(lt.souffle(1301, 0.40, I["leve"], 200, 470, 260), 0.0, 0.10, "on lève")
    p.poser(cran_roue(1302, 0.80), I["leve"], 0.16, "on lève : une bielle")
    d = I["tchouf"][0] + 0.35 - I["rails"]
    p.poser(chanter(1303, d, [(587.3, 1), (880, .55), (1174.7, .35)], lambda u: np.sin(np.pi * np.clip(u, 0, 1) ** .55) ** 1.4), I["rails"] - 0.01, 0.055, "les rails chantent")
    for i, t in enumerate(I["rails"] + np.array([0.0, 0.055])):
        p.poser(rail(1305 + i, ("D6", "A6")[i], 0.30), float(t), (0.13, 0.10)[i], "les rails s'allument")
    for i, t in enumerate(I["tchouf"]):
        p.poser(egal(bouffee(1311 + i, (330, 360, 392, 430, 470)[i], 0.18, 1.1 + 0.09 * i, 1.0, 1.10 - 0.07 * i, 1.2)), t, 0.56 * 1.09 ** i, "tchouf")
        p.poser(cran_roue(1321 + i, 0.80 + 0.03 * i), t + 0.002, 0.15, "bielle")
    a, b = I["regime"]                                                                              # plein régime : quatre temps par tour, le premier appuyé
    t, i = a + 0.125, 0
    while t < b - 0.03:
        fort = (1.0, .62, .80, .62)[(i + 1) % 4]
        p.poser(egal(bouffee(1331 + i, (480, 440, 500, 455)[i % 4], 0.085, 1.1, 0.5, 0.58, 1.1)), t, 0.52 * fort, "régime : souffle")
        p.poser(cran_roue(1351 + i, 0.92 + 0.05 * (i % 2)), t + 0.001, 0.19 * fort, "régime : bielle")
        p.poser(cran_roue(1371 + i, 1.10), t + 0.036, 0.075 * fort, "régime : ta-tac")
        t += max(0.108 - 0.006 * i, 0.078)
        i += 1
    a, b = I["frein"]
    p.poser(frein(1381, b - a, 905, 470), a, 0.30, "frein")
    p.poser(bouffee(1383, 300, 0.17, 0.7, 0.9), a, 0.42, "frein : l'air")
    for i, t in enumerate((2.265, 2.345, 2.45)):
        p.poser(cran_roue(1385 + i, 0.92 - 0.06 * i), t, 0.15, "les roues ralentissent")
    p.poser(cran_roue(1389, 0.70, 1.0), b, 0.24, "les roues s'arrêtent")
    a, b = I["tour"]
    p.poser(lt.souffle(1391, b - a, 0.62 * (b - a), 200, 640, 320, 0.08), a, 0.15, "le tour")
    p.poser(cran_roue(1392, 0.9), a + 0.03, 0.12, "l'index dans le pontet")
    p.poser(o.paume(o.alea(1393), 0.12, .016, 120, 900), I["paume"], 0.40, "paume")
    p.poser(gros_choc(1394, 1.15, 0.5, 1.8, 0.16), I["paume"], 0.34, "paume : l'arme revient")
    p.poser(levier(1395, 0.90, 1.2), I["levier"], 0.50, "levier")
    p.poser(jet(1396, 0.18), I["jet"], 0.46, "jet de vapeur")
    p.poser(lt.souffle(1397, 0.17, 0.145, 190, 440, 330, 0.02), I["CALEE"] - 0.17, 0.08, "elle retombe")
    p.poser(gros_choc(1398, 1.02, 1.0, 1.1), I["CALEE"], 0.95, "CALÉE")
    return p


def attente_soupape():
    I = INSTANTS["SL_Attente_Soupape"]
    p = o.Piste(DUREES["SL_Attente_Soupape"])
    a, b = I["tension"]
    p.poser(chanter(1401, b - a, [(493.9, 1), (740, .5), (1108.7, .45)], lambda u: np.clip(u / .15, 0, 1) * (0.15 + 0.85 * u ** 1.6) * np.clip((1 - u) / .012, 0, 1),
                    lambda u: 1 + 0.10 * u ** 2, (7, 19)), a, 0.24, "le métal chante à peine")
    t, i = a, 0                                                                                     # la fonte se dilate : tic ... tic .. tic . tic
    while t < b - 0.03:
        u = (t - a) / (b - a)
        p.poser(o.frappe([(1620, .009, 1), (2480, .006, .6), (870, .008, .5)], 0.06, o.alea(1411 + i), .00012, .3, hauteur=0.9 + 0.3 * u), t, 0.26 + 0.30 * u, "la fonte travaille")
        t += 0.155 * (1 - u) ** 0.8 + 0.035
        i += 1
    p.poser(jet(1431, 0.18, 850, 4600, 760, 1.0), I["PSCHIT"], 0.84, "PSCHIT")
    p.poser(grave(190, 120, .020, .12), I["PSCHIT"], 0.24, "le clapet")
    p.poser(gros_choc(1433, 1.10, 0.6, 1.5, 0.22), I["retombe"], 0.66, "tout retombe")
    p.poser(cran_roue(1435, 0.78, .9), I["retombe"] + 0.085, 0.22, "une bielle se repose")
    return p


def attente_gare():
    I = INSTANTS["SL_Attente_Gare"]
    p = o.Piste(DUREES["SL_Attente_Gare"])
    p.poser(bouffee(1501, 250, 0.18, 0.35, 0.5, 1.3, 1.8), I["rond"], 0.36, "le rond de vapeur")
    d = DUREES["SL_Attente_Gare"] - I["CLOCHE"]
    y = o.bande(pad(lt.cloche(1503, 740, 1.95, 1.5, 2.0) * np.linspace(1, 0, N(1.95)) ** .7, d), 330, 3600, .4)
    p.poser(o.norm(vallee(y, 1504, 0.60, 0.26, 1.1, 300, 2600)), I["CLOCHE"], 0.90, "CLOCHE de gare, loin")
    for i, t in enumerate(I["cran"]):
        p.poser(cran_roue(1511 + i, (0.74, 0.86)[i], 1.0), t, 0.66, "cran de roue")
        p.poser(gros_choc(1513 + i, 1.15, 0.4, 2.0, 0.12), t, 0.40, "cran : la jante")
    return p


# ============================================================ LES KILLS
def kill(k):
    """La pression monte : 1, 2, 3, 4 bouffées de plus en plus hautes, lancées par un coup de fonte ; le 5 : les quatre, LE coup, et le sifflet, tout près."""
    nom = "SL_Kill_%d" % k
    I, d = INSTANTS[nom], DUREES[nom]
    p = o.Piste(d)
    ts = I["tchouf"]
    q5 = .62 if k == 5 else 1.0                                                                    # au 5e, l'élan reste sous LE coup
    p.poser(gros_choc(1600 + k, 1.0, 0.75 + 0.12 * min(k, 4), 1.35 - 0.06 * k, min(0.34 + 0.02 * k, d)), 0, {2: 1.12, 3: 1.22}.get(k, 1.0) * q5, "le coup de fonte")
    for i, t in enumerate(ts):
        der = i == len(ts) - 1 and k < 5
        L = d - t if k < 5 else 0.30
        p.poser(egal(bouffee(1610 + 20 * k + i, o.hz(VOIX[i]), 0.19 if der else 0.115, 1.9 + 0.12 * i, 0.5 if i else 0.2, 1.42 if der else 0.72, 1.3)), t,
                ({2: .66, 3: .72}.get(k, .58) if i == 0 else 0.62 * 1.12 ** i * (1.30 if k == 3 and not der else 1.0)) * (1.12 if der else 1.0) * q5, "tchouf %d" % (i + 1))
        p.poser(rail(1615 + 20 * k + i, BIELLES[i], min(0.50, L), 1.15 * (1174.7 / o.hz(BIELLES[i])) ** .6 if der else 0.50), t, ((0.60 if der else 0.50) + 0.05 * i) * q5, "bielle accordée")
        p.poser(rail(1616 + 20 * k + i, o.hz(BIELLES[i]) / 2, min(0.40, L), 0.9 if der else 0.45), t, 0.22 * q5, "bielle : l'octave dessous")
        if i:
            p.poser(grave(200 + 14 * i, 138 + 8 * i, .017, .10, .007), t, 0.42 * q5, "piston")
            p.poser(lt.loquet(1617 + 20 * k + i, 0.84 + 0.06 * i), t, 0.24 * q5, "cliquet")
    if "FONTE" in I:
        F, S = I["FONTE"], I["SIFFLET"]
        c = o.Piste(0.75)                                                                           # LE COUP : toute la machine, tassée en un seul bloc
        c.poser(gros_choc(1690, 0.92, 1.3, 0.85, 0.60), 0, 1.0)
        c.poser(gros_choc(1695, 1.46, 0.6, 1.0, 0.40), 0, 0.90)
        c.poser(bouffee(1692, 400, 0.19, 2.2, 0.6, 1.3, 1.2), 0, 0.80)
        c.poser(rail(1691, "D6", 0.7, 1.3), 0, 0.55)
        c.poser(rail(1696, "A6", 0.6, 0.9), .004, 0.26)
        p.poser(o.norm(vallee(pad(o.tasser(c.x, 7), d - F), 1697, .30, .24, .9, 90, 1800, .035)), F, 1.30, "LE COUP DE FONTE")
        y = pad(lt.sifflet(1693, 0.82, 0.36, 1.0), d - S)
        p.poser(o.norm(vallee(y, 1694, 0.50, 0.28, 1.1)), S, 0.86, "SIFFLET")
    return p


# ============================================================ ONE WAY TICKET
def finisher():
    I = INSTANTS["SL_Finisher"]
    d = DUREES["SL_Finisher"]
    p = o.Piste(d)
    r = o.alea(1700)
    # ---- le distributeur : il s'arme, puis trois crans, chacun plus haut
    for i, t in enumerate((0.045, 0.075, 0.103, 0.128)):
        p.poser(lt.loquet(1701 + i, 0.90 + 0.05 * i), t, 0.13 + 0.02 * i, "le distributeur s'arme")
    for i, t in enumerate(I["tac"]):
        h = (1.0, 1.19, 1.41)[i]
        p.poser(papier(r, 0.085, 0.075, 1000 * h, 4800, 150, .006), t - 0.080, 0.20 + 0.03 * i, "le billet sort")
        p.poser(egal(tac(1711 + i, h)), t, 0.70 * 1.14 ** i, "tac")
    # ---- le tampon
    t = I["TAMPON"]
    p.poser(lt.souffle(1721, 0.115, 0.100, 210, 700, 500, .008), t - 0.108, 0.17, "le bras tombe")
    p.poser(tampon(1723), t, 2.10, "TAMPON")
    p.poser(papier(r, 0.07, 0.012, 700, 2800, 0, .016), t + 0.105, 0.085, "le tampon se décolle")
    p.poser(o.frappe(BOIS_TAMPON[1:], 0.08, r, .0005, .2, hauteur=1.25, duree=.6), t + 0.125, 0.10, "le tampon se décolle : le bois")
    # ---- la pince : le ressort se bande, un souffle de silence, CLAC
    a, b = I["ressort"]
    p.poser(ressort(1731, b - a - 0.02), a, 0.20, "ressort")
    p.poser(lt.souffle(1733, b - a, 0.8 * (b - a), 220, 600, 420, .02), a, 0.07, "la pince arrive")
    p.poser(pince(1735), I["PINCE"], 1.42, "PINCE")
    for i in range(8):                                                                              # huit confettis
        tt = I["confettis"] + 0.012 + 0.135 * (i / 7) ** 1.25
        p.poser(o.frappe([(1900, .0030, 1), (3100, .0022, .8), (4600, .0014, .4)], 0.02, r, .0002, .8, hauteur=float(r.uniform(.8, 1.35))), tt, 0.30 * (1 - 0.06 * i), "confettis")
    # ---- la cloche, une note
    y = pad(lt.cloche(1741, 740, 0.9, 0.95), d - I["cloche"])
    p.poser(vallee(y, 1742, .25, .16, .7), I["cloche"], 0.62, "cloche de gare")
    # ---- un train passe sans qu'on le voie : il gonfle, il bat, il s'éloigne ; le billet se plie et tourne deux fois
    a, b = I["train"]
    m = a + 0.22 - (a - 0.05)
    n = N(b - a + 0.33)
    t = np.arange(n) / SR
    env = np.where(t < m, np.sin(.5 * np.pi * np.clip(t / m, 0, 1)) ** 2.4, np.exp(-((t - m) / 0.17) ** 2)) * np.clip((n - np.arange(n)) / N(.08), 0, 1)
    rt = o.alea(1751)
    p.poser(o.regler_forme(lt.passage(n / SR, m, rt, 340, 210, .16), env, .012), a - 0.05, 0.42, "le train invisible : roulement")
    p.poser(o.regler_forme(o.bande(rt.standard_normal(n), 65, 170, .3), env, .04), a - 0.05, 0.20, "le train invisible : grave")
    p.poser(o.regler_forme(lt.passage(n / SR, m, rt, 1300, 760, .16), env ** 1.3, .012), a - 0.05, 0.15, "le train invisible : l'air")
    for i in range(5):                                                                              # « ta-tac », cinq fois
        tt = a + 0.035 + 0.100 * i
        q = float(np.interp(tt, [a, a + .20, b], [.35, 1, .30]))
        for dt, w in ((0.0, .8), (0.030, 1.0)):
            p.poser(o.frappe([(176, .016, 1), (338, .013, .9), (660, .012, .6), (1150, .007, .35), (1950, .004, .14)], .10, o.alea(1761 + 2 * i), .0005, .2, hauteur=1.06 - .03 * i), tt + dt, 0.58 * q * w, "ta-tac")
    for i, (tt, q) in enumerate(((1.56, .30), (1.74, .26))):
        p.poser(papier(r, 0.10, 0.026, 500, 3600, 0, .020), tt, q, "le billet s'envole")
    p.poser(bouffee(1781, 330, 0.18, 0.5, 0.3, 1.3, 1.6), b + 0.01, 0.20, "il se défait en vapeur")
    return p


# ============================================================ NIGHT EXPRESS
def finisher_special():
    I = INSTANTS["SL_Finisher_Special"]
    d = DUREES["SL_Finisher_Special"]
    p = o.Piste(d)
    # ---- la nuit tombe : un souffle grave, très doux
    n = N(0.42)
    t = np.arange(n) / SR
    p.poser(o.regler_forme(o.bruit_mobile(o.alea(1801), 0.42, lambda u: 300 - 260 * u, .8), o.cloche(n, .10, .10, .10) * np.clip((n - np.arange(n)) / N(.1), 0, 1)), 0, 0.14, "la nuit tombe")
    # ---- les rails montent en chantant, une traverse de bois après l'autre
    a, b = I["rails"]
    L = b - a + 0.25
    p.poser(chanter(1803, L, [(293.7, 1), (440, .8), (587.3, .6), (880, .35)], lambda u: np.clip(u / .08, 0, 1) * (0.25 + 0.75 * np.clip(u / .74, 0, 1) ** 1.3) * np.clip((1 - u) / .25, 0, 1),
                    lambda u: 2 ** (np.clip(u / .74, 0, 1) ** 1.2), (6, 15)), a, 0.20, "les rails chantent")
    for i, t in enumerate(I["traverses"]):
        p.poser(traverse(1811 + i, ("D4", "F#4", "A4", "B4", "D5", "E5", "F#5", "A5", "B5", "D6", "E6", "F#6")[i]), t, 0.24 + 0.020 * i, "traverses")
    # ---- le sifflet : loin, puis plus près
    s0, s1 = I["sifflet"]
    y = o.bande(pad(lt.sifflet(1831, 0.46, 0.17, .6), 0.9), 300, 1900, .35)
    p.poser(o.norm(vallee(y, 1832, .7, .22, .9)), s0, 0.50, "sifflet au loin")
    y = pad(lt.sifflet(1833, 0.62, 0.25, .9), 1.3)
    p.poser(o.norm(vallee(y, 1834, .35, .24, .9)), s1, 0.52, "SIFFLET plus près")
    # ---- la locomotive monte en tournant : deux tours, elle passe devant puis derrière ; les bouffées se serrent, la voix monte
    a, b = I["train"]
    c = I["loin"][1]
    t, i, dt = a, 0, 0.150
    while t < c - 0.10:
        u = (t - a) / (b - a)
        if u < 1:                                                                                   # dans l'hélice
            pres = 0.80 + 0.20 * np.cos(2 * np.pi * 2 * (u - 0.12))
            g, f, clair, dist = (0.74 + 0.66 * u) * pres, (300 + 150 * u) * (1 - 0.05 * np.sin(4 * np.pi * (u - 0.12))), 1.0 + 0.7 * u * pres, 0.0
        else:                                                                                       # vers les étoiles
            v = (t - b) / (c - b)
            g, f, clair, dist = 1.30 * 10 ** (-1.35 * v), 450 + 110 * v, 1.5, v
        y = egal(bouffee(1840 + i, f, 0.14, clair, 0.8 * max(1 - 1.5 * dist, 0), 0.85, 1.3))
        if dist:                                                                                    # de plus en plus fine : le grave part d'abord, puis les aigus
            y = o.bande(pad(y, .7), 120 + 620 * dist, 5200 - 3000 * dist, .35)
            y = vallee(y, 1839, 0.25 + 0.75 * dist, .15, .6, 400, 2600)
        p.poser(y, t, g * (1.0 if i % 4 == 0 else 0.80), "tchouf")
        if t < b + 0.45:
            p.poser(cran_roue(1880 + i, 1.05 + 0.10 * min(u, 1.3)), t + 0.5 * dt, 0.42 * g, "bielles")
        t += dt
        dt = max(dt * 0.93, 0.078)
        i += 1
    # ---- le poids du train, sans aucun choc : un roulement rond qui tourne avec lui, et l'acier qui chante si mineur puis ré majeur
    L = b - a + 0.60
    n = N(L)
    t = np.arange(n) / SR
    u = t / (b - a)
    tour = 0.78 + 0.22 * np.cos(2 * np.pi * 2 * (u - 0.12))
    env = np.clip(t / .22, 0, 1) ** 1.5 * (0.50 + 0.50 * np.clip(u, 0, 1)) * np.where(u < 1, tour, tour[min(N(b - a), n - 1)] * np.exp(-(t - (b - a)) / .16)) * np.clip((n - np.arange(n)) / N(.12), 0, 1)
    r = o.alea(1901)
    p.poser(o.regler_forme(o.bruit_mobile(r, L, lambda x: 210 + 90 * np.clip(x / (b - a), 0, 1), .8), env, .05), a - .04, 0.40, "le train : roulement")
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), 62, 150, .3), env, .06), a - .04, 0.36, "le train : grave")
    for i, (t0, t1, notes, q) in enumerate(((a, a + .33, (123.5, 246.9, 293.7, 370, 493.9), .46), (a + .30, a + .63, (98, 196, 293.7, 392, 493.9), .54), (a + .60, b + .02, (110, 220, 329.6, 440, 554.4), .64))):
        L = t1 - t0 + .06                                                                            # l'acier chante : si mineur, sol, la... et ré majeur quand elle monte à bord
        p.poser(chanter(1903 + 10 * i, L, list(zip(notes, (.6, 1, .7, .8, .6))) + [(2 * notes[3], .22), (2 * notes[4], .14)],
                        lambda u: np.sin(.5 * np.pi * np.clip(u * L / .09, 0, 1)) ** 2 * np.sin(.5 * np.pi * np.clip((1 - u) * L / .09, 0, 1)) ** 2, None, (5, 9), .03), t0, q, "l'acier chante : " + ("si mineur", "sol", "la")[i])
    for notes, tau, q, g in (([(146.8, .8), (220, .6), (293.7, 1)], .11, 0.40, 1905), ([(440, .8), (587.3, 1), (740, .5)], .28, 0.34, 1906), ([(880, .7), (1174.7, .8), (1480, .4)], .30, 0.15, 1907)):
        p.poser(chanter(g, 1.0, notes, lambda u: np.clip(u / .05, 0, 1) * np.exp(-u / tau) * np.clip((1 - u) / .3, 0, 1), None, (5, 9), .03), b - .02, 1.15 * q, "ré majeur : à bord")      # le grave part d'abord
    # ---- ding ding : à bord
    for i, t in enumerate(I["DING"]):
        y = pad(lt.cloche(1911 + i, 880, 0.7, 0.55), 1.0)
        p.poser(vallee(y, 1913, .25, .18, .7), t, (0.92, 1.16)[i], "DING")
    # ---- un dernier appel, minuscule, derrière les nuages
    y = o.bande(pad(lt.sifflet(1921, 0.40, 0.14, .4), .75), 420, 1500, .3)
    y = vallee(y, 1922, 1.0, .12, .5, 400, 1600, .02)
    p.poser(o.norm(y) * np.clip((len(y) - np.arange(len(y))) / N(.25), 0, 1), 2.46, 0.20, "un dernier appel, très loin")
    # ---- silence, puis l'étoile : la note haute du sifflet, une octave plus haut
    L = d - I["ETOILE"]
    p.coupe = (3.06, .20)                                                                           # tout s'éteint (écho compris) : 90 ms de vrai silence
    p.fin = (I["ETOILE"], o.norm(vallee(etoile(1931, o.hz("F#6"), L), 1932, .14, .20, .7, 600, 5000, .02)) * 0.42)
    return p


SONS = {"SL_Tir_Couche": tir_couche, "SL_Tir_Meca": tir_meca, "SL_Vide": vide, "SL_Sortie": sortie, "SL_Recharge": recharge, "SL_Inspect": inspect,
        "SL_Attente_Soupape": attente_soupape, "SL_Attente_Gare": attente_gare, "SL_Kill_1": lambda: kill(1), "SL_Kill_2": lambda: kill(2), "SL_Kill_3": lambda: kill(3),
        "SL_Kill_4": lambda: kill(4), "SL_Kill_5": lambda: kill(5), "SL_Finisher": finisher, "SL_Finisher_Special": finisher_special}

# ============================================================ NIVEAUX : la mesure, la cible (celle du même rôle chez Reckoning et Pirate), la crête au plus, l'arrondi des pointes au plus (dB)
NIVEAUX = {
    "SL_Tir_Couche": ("r150", -18.9, -8.0, 9.0), "SL_Tir_Meca": ("r150", -17.1, -1.0, 6.0), "SL_Vide": ("r150", -20.2, -2.0, 6.0),
    "SL_Sortie": ("sonie", -20.1, -1.5, 8.0), "SL_Recharge": ("sonie", -23.0, -1.5, 6.0), "SL_Inspect": ("sonie", -19.6, -1.5, 9.0),
    "SL_Attente_Soupape": ("sonie", -22.4, -2.5, 6.0), "SL_Attente_Gare": ("sonie", -21.8, -2.5, 6.0),
    "SL_Kill_1": ("s400", -14.2, -1.0, 9.0), "SL_Kill_2": ("s400", -12.1, -1.0, 9.0), "SL_Kill_3": ("s400", -10.9, -1.0, 9.0), "SL_Kill_4": ("s400", -9.9, -1.0, 9.0),
    "SL_Kill_5": ("sm400", -8.5, -1.0, 9.0), "SL_Finisher": ("sonie", -18.3, -1.0, 7.0), "SL_Finisher_Special": ("sonie", -17.7, -1.0, 8.0)}
FINISHERS = ("SL_Finisher", "SL_Finisher_Special")


def s400(x):
    return o.sonie(x[:N(.4)]) if len(x) > N(.4) else o.sonie(x)


def mesure(x, quoi):
    return {"r150": lambda: float(o.db(np.sqrt(np.mean(x[:N(.15)] ** 2)))), "sonie": lambda: float(o.sonie(x)), "s400": lambda: float(s400(x)),
            "sm400": lambda: float(o.sonie_max(x, .4))}[quoi]()


def fabriquer(nom):
    """Une petite salle, puis le niveau : on arrondit les pointes juste ce qu'il faut pour atteindre la cible sous la crête permise."""
    p = SONS[nom]()
    x = o.salle(p.x, o.alea(5000 + sum(map(ord, nom))), envoi=0.10 if nom in FINISHERS else 0.06)
    if hasattr(p, "fin"):
        t0, y = p.fin
        fin, fondu = p.coupe
        x *= np.clip((fin - np.arange(len(x)) / SR) / fondu, 0, 1) ** 1.5
        x[N(t0):] += y[:len(x) - N(t0)]
    quoi, cible, crete, pmax = NIVEAUX[nom]
    queue = {"SL_Tir_Couche": .15, "SL_Tir_Meca": .02, "SL_Vide": .05, "SL_Kill_5": .30, "SL_Finisher": .15, "SL_Finisher_Special": .20}.get(nom, .06)

    def essai(pointes):
        return o.finir(x, None, crete=crete, hi=9500, queue=queue, pointes=pointes)
    bas, haut = 0.0, pmax
    y = essai(0.0)
    if mesure(y, quoi) < cible:
        for _ in range(9):
            mi = .5 * (bas + haut)
            bas, haut = (mi, haut) if mesure(essai(mi), quoi) < cible else (bas, mi)
        y = essai(haut)
    p.pointes = haut if haut != pmax or mesure(y, quoi) < cible else 0.0
    return y * min(1.0, o.lin(cible - mesure(y, quoi))), p


# ============================================================ MESURES
# Ce qu'on cherche dans chaque .wav. "A" : une attaque, trouvée À L'AVEUGLE (le détecteur ne connaît pas les instants demandés) ; "S" : le sommet d'un
# souffle, cherché à 50 ms près ; "B" : l'entrée d'une note dans sa bande, cherchée à 40 ms près ; "Z" : une durée, du début à la fin de l'énergie.
# Dans contacts.json : tous les instants de sorte A (mesurés), N et P (posés).
B_SIFFLET = (725, 755)
EVENEMENTS = {
    "SL_Tir_Couche": [("A", "COUP", "fonte et « tchouf » (poser la détonation ici)")],
    "SL_Tir_Meca": [("A", "mecanique", "le levier s'abat"), ("A", "chien", "levier armé")],
    "SL_Vide": [("A", "clic", "clic sec"), ("A", "vapeur", "un souffle maigre, la fonte vide")],
    "SL_Sortie": [("Z", "roues", "roues lancées (8 rayons)", (900, 6000)), ("A", "CHOC", "calée en main : CHOC de fonte"), ("P", "bouffee", "bouffée (20 ms après le choc, qui la couvre)"),
                  ("Z", "frein", "frein doux", (400, 2600)), ("A", "chien", "levier armé"), ("F", "frein", "les roues s'arrêtent")],
    "SL_Recharge": [("A", "loquet", "loquet, le barillet bascule"), ("A", "douilles", "douille"), ("A", "pelletee", "pelletée"), ("A", "PORTE", "CLAC de la porte du foyer"),
                    ("A", "tchouf", "tchouf"), ("A", "chien", "levier armé")],
    "SL_Inspect": [("S", "leve", "on lève (sommet du souffle)"), ("A", "rails", "les rails s'allument"), ("A", "tchouf", "tchouf"), ("Z", "regime", "plein régime", (300, 6000)),
                   ("A", "frein0", "le frein mord"), ("F", "frein", "les roues s'arrêtent"), ("Z", "tour", "souffle du tour", (200, 2000)), ("A", "paume", "dans la paume"), ("A", "levier", "levier"),
                   ("A", "jet", "jet de vapeur"), ("A", "CALEE", "CALÉE")],
    "SL_Attente_Soupape": [("Z", "tension", "la pression monte", (400, 6000)), ("A", "PSCHIT", "PSCHIT"), ("A", "retombe", "tout retombe")],
    "SL_Attente_Gare": [("A", "rond", "le rond de vapeur sort"), ("A", "CLOCHE", "cloche de gare, loin"), ("A", "cran", "cran de roue")],
    **{"SL_Kill_%d" % k: [("A", "tchouf", "tchouf")] for k in range(1, 5)},
    "SL_Kill_5": [("A", "tchouf", "tchouf"), ("A", "FONTE", "LE COUP DE FONTE"), ("N", "SIFFLET", "sifflet : la vapeur part")],
    "SL_Finisher": [("A", "tac", "tac du distributeur"), ("A", "TAMPON", "COUP DE TAMPON"), ("Z", "ressort", "le ressort de la pince se bande", (700, 6000)), ("A", "PINCE", "CLAC de la pince"),
                    ("P", "confettis", "confettis (dans la queue du CLAC)"), ("A", "cloche", "cloche de gare"), ("Z", "train", "le train invisible", (150, 600))],
    "SL_Finisher_Special": [("A", "traverses", "traverse"), ("N", "sifflet", "sifflet : la vapeur part"), ("Z", "train", "elle monte en tournant", (150, 3000)), ("A", "DING", "ding"),
                            ("Z", "loin", "elle s'éloigne", (300, 4000)), ("A", "ETOILE", "L'ÉTOILE")],
}
DESCRIPTIONS = {
    "SL_Tir_Couche": "Se pose SOUS la détonation : la fonte encaisse (120 Hz et 640 Hz), un « tchouf » très court, une petite queue grave.",
    "SL_Tir_Meca": "Le levier de régulateur s'abat, les bielles font un quart de tour (0,046 et 0,078), le levier se réarme.",
    "SL_Vide": "Le levier claque à sec ; il n'y a plus de pression : un souffle maigre.",
    "SL_Sortie": "Les roues cliquettent et arrivent, CHOC de fonte, bouffée, frein, levier armé, les roues s'arrêtent.",
    "SL_Recharge": "Loquet et charnière, six douilles lourdes sur la tôle, six pelletées (la fonte répond ré mi fa dièse la si ré, le feu grandit), la porte CLAQUE et coupe le feu net, deux « tchouf », levier.",
    "SL_Inspect": "On lève, les rails s'allument, cinq « tchouf » qui se serrent, plein régime à quatre temps, frein, le tour, la paume, le levier, le jet, calée.",
    "SL_Attente_Soupape": "La fonte se dilate (tic... tic.. tic.tic), l'acier chante à peine, PSCHIT de 0,18 s, tout retombe.",
    "SL_Attente_Gare": "Un « pouf » très doux, une cloche au fond de la vallée, deux crans de roue (en arrière, en avant).",
    "SL_Kill_1": "Un coup de fonte, une bouffée, la bielle tinte (ré).",
    "SL_Kill_2": "Deux bouffées qui montent (ré, fa dièse).",
    "SL_Kill_3": "Trois bouffées qui montent (ré, fa dièse, la).",
    "SL_Kill_4": "Quatre bouffées qui montent (ré, fa dièse, la, ré).",
    "SL_Kill_5": "Les quatre, d'un trait, LE COUP DE FONTE, et le sifflet, court, tout près.",
    "SL_Finisher": "ONE WAY TICKET : le distributeur s'arme, trois « tac » qui montent, le coup de tampon, un silence, le ressort, CLAC, confettis, cloche, un train passe sans qu'on le voie.",
    "SL_Finisher_Special": "NIGHT EXPRESS : douze traverses montent deux octaves pendant que les rails chantent, le sifflet loin puis plus près, la locomotive tourne deux fois, ding ding, elle s'affine vers le ciel, silence, l'étoile.",
}


def regime_inspect():
    """Les instants des bouffées du plein régime de l'inspection (secondaires : pour caler les bielles)."""
    a, b = INSTANTS["SL_Inspect"]["regime"]
    t, i, out = a + 0.125, 0, []
    while t < b - 0.03:
        out.append(round(t, 3))
        t += max(0.108 - 0.006 * i, 0.078)
        i += 1
    return out


def bouffees_train():
    """Les instants des bouffées de la locomotive de NIGHT EXPRESS (secondaires : pour caler la fumée)."""
    a, c = INSTANTS["SL_Finisher_Special"]["train"][0], INSTANTS["SL_Finisher_Special"]["loin"][1]
    t, dt, out = a, 0.150, []
    while t < c - 0.10:
        out.append(round(t, 3))
        t += dt
        dt = max(dt * 0.93, 0.078)
    return out


def attaques(x):
    """Toutes les attaques du fichier, à l'aveugle, mêmes réglages partout (trois bandes ; écart au moins 12 ms)."""
    return sorted({round(t, 4) for b in ((300, 9000), (1500, 9000), (900, 2500)) for t, _ in o.attaques(x, *b)})


def zone(x, t0, t1, b, seuil=-16):
    e = np.sqrt(o.lisse(o.bande(x, *b, .12) ** 2, .015))
    i0, i1 = max(N(t0 - .04), 0), min(N(t1 + .04), len(e))
    k = np.nonzero(e[i0:i1] > e[i0:i1].max() * o.lin(seuil))[0]
    return (i0 + k[0]) / SR, (i0 + int(np.argmax(e[i0:i1]))) / SR, (i0 + k[-1]) / SR


def mesurer(nom, x):
    """Rend [(sorte, texte, demandé, mesuré)] et le temps couvert par ±10 ms autour de toutes les attaques (la part du hasard)."""
    I, at = INSTANTS[nom], attaques(x)
    L = []
    for ev in EVENEMENTS[nom]:
        s, cle, txt = ev[:3]
        v = I["frein"][0] if cle == "frein0" else I[cle]
        if s == "Z":
            L.append((s, txt, v, zone(x, *v, ev[3])))
            continue
        if s == "F":
            s, v = "A", v[1]
        ts = v if isinstance(v, tuple) else (v,)
        for i, t in enumerate(ts):
            lib = txt + (" %d" % (i + 1) if len(ts) > 1 else "")
            if s == "A":
                m = min(at, key=lambda u: abs(u - t)) if at else None
                m = max(m, 0.0) if m is not None and abs(m - t) < .03 else None
            elif s == "S":
                m = o.sommet(x, t - .05, t + .05, 200, 6000, .02)
            elif s == "N":                                                          # le sifflet arrive en soufflant : on donne l'instant où sa note haute passe 6 dB sous son plein
                e = np.sqrt(o.lisse(o.bande(x, *B_SIFFLET, .02) ** 2, .010))
                a, b = N(t), N(t + .16)
                m = (a + int(np.argmax(e[a:b] > e[a:b].max() * .5))) / SR
            else:
                m = None
            L.append((s, lib, t, m))
    c = np.zeros(len(x), bool)
    for t in at:
        c[max(N(t - .01), 0):N(t + .01)] = True
    return L, 100 * c.mean()


def pas_couverts(x, seuil=-24.0):
    """Les pas : plus longue durée d'affilée où la bande 100-500 Hz (efficace 20 ms) dépasse -24 dBFS (même règle que le Pirate)."""
    e = np.concatenate([[0], (np.sqrt(o.lisse(o.bande(x, 100, 500, .1) ** 2, .02)) > o.lin(seuil)).astype(int), [0]])
    k = np.flatnonzero(np.diff(e))
    return max((k[1::2] - k[::2]), default=0) / SR


def force(x, t, d=.08, hp=None):
    """Sonie (pondération K) des d secondes qui suivent t. hp : entendue sur une petite enceinte (rien sous hp Hz)."""
    y = o.ponderation_k(o.bande(x, hp, None, .05) if hp else x)[N(t):N(t + d)]
    return float(-.691 + 10 * np.log10(np.mean(y ** 2) + 1e-12))


REFERENCES = (("Reckoning", "reckoning", "RK"), ("Pirate", "pirate", "PI"), ("Mosquito", "moustique", "MQ"))
ROLE = {"SL_Attente_Soupape": ("Attente_Balance", "Attente_Piece", "Attente_Toilette"), "SL_Attente_Gare": ("Attente_Oeil", "Attente_Navire", "Attente_Visiteuse")}


def references(nom, quoi):
    L = []
    for i, (qui, dos, pre) in enumerate(REFERENCES):
        f = os.path.join(AUDIO, dos, "%s_%s.wav" % (pre, ROLE.get(nom, (nom[3:],) * 3)[i]))
        L.append("%s %.1f" % (qui, mesure(o.lire(f), quoi)) if os.path.exists(f) else "")
    return " ; ".join(v for v in L if v)


def dose(x):
    return float(-.691 + 10 * np.log10(np.sum(o.ponderation_k(x) ** 2) / SR + 1e-12))


def relire(nom):
    """Mesure le .wav écrit ; refait les couches une fois, seulement pour connaître la durée de chaque bouffée."""
    VAPEUR.clear()
    SONS[nom]()
    return (*mesurer(nom, o.lire(os.path.join(ICI, nom + ".wav"))), max(VAPEUR, default=0.0), len(VAPEUR))


def ecrire_md(ex):
    X = {n: o.lire(os.path.join(ICI, n + ".wav")) for n in SONS}
    M = dict(zip(SONS, ex.map(relire, SONS)))
    at = [(abs(m - t) if m is not None else 9, n, l) for n in SONS for s, l, t, m in M[n][0] if s == "A"]
    bons = [a for a in at if a[0] <= .0101]
    pire = max((a for a in at if a[0] < 9), default=(0, "", ""))
    contacts = {}
    for n in SONS:
        contacts[n] = sorted(round(m if s in "A" and m is not None else t, 3) for s, l, t, m in M[n][0] if s in "APN" and not (t is None))
    txt = ",\n".join("  %s: [%s]" % (json.dumps(n), ", ".join("%.3f" % abs(t) for t in contacts[n])) for n in SONS)
    open(os.path.join(ICI, "contacts.json"), "w", encoding="utf-8", newline="\n").write("{\n" + txt + "\n}\n")
    K = ["SL_Kill_%d" % k for k in range(1, 6)]
    vap = max((M[n][2], n) for n in SONS)
    L = ["# Sons du Sheriff LAST TRAIN : `audio/bundles/lasttrain/lasttrain_sheriff_sons.py`", "",
         "Mono, 44,1 kHz, 16 bits. 100 % synthèse numpy, aucun enregistrement. **Personne n'a encore écouté** : tout est mesuré dans les .wav finis, par le script.", "",
         "- **Attaque** : trouvée à l'aveugle (le détecteur ne connaît pas les instants demandés, mêmes réglages partout) ; on prend la plus proche.",
         "- **Durée** : début / sommet / fin de l'énergie dans sa bande (16 dB sous son sommet), cherchés à 40 ms autour de la fenêtre demandée.",
         "- **Sonie** : pondération K de la norme BS.1770, sans porte. s400 = les 400 premières ms ; 100 ms, 400 ms = la plus forte fenêtre.",
         "- **Petite enceinte** : la plus forte fenêtre de 100 ms quand on retire tout ce qui est sous 220 Hz.",
         "- **Images** : traits verts = instants demandés ; repère rouge = 2,5 à 5 kHz, la zone qui fatigue.", "",
         "**Moments** : %d attaques sur %d à ±10 ms, pire écart %.0f ms (%s, %s). Un instant tiré au hasard tomberait juste dans %.0f %% des cas." % (
             len(bons), len(at), 1000 * pire[0], pire[1], pire[2], float(np.mean([M[n][1] for n in SONS]))), "",
         "**Vapeur** : %d bouffées et jets posés, le plus long dure %.3f s (%s ; 30 dB sous son sommet, avant l'écho). Aucun chuintement tenu." % (sum(M[n][3] for n in SONS), *vap), "",
         "## Niveaux", "", "| Fichier | Durée | Crête | RMS | RMS 150 ms | Sonie | s400 | 100 ms | 400 ms | Petite enceinte | < 200 Hz | > 8 kHz | Pas couverts |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n in SONS:
        x = X[n]
        L.append("| `%s` | %.2f s | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.0f %% | %.2f %% | %.2f s |" % (
            n, len(x) / SR, o.db(abs(x).max()), o.db(np.sqrt(np.mean(x ** 2))), max(mesure(x, "r150"), -99), o.sonie(x), max(s400(x), -99), o.sonie_max(x), o.sonie_max(x, min(.4, len(x) / SR)),
            o.sonie_max(o.bande(x, 220, None, .05)), o.part(x, 0, 200), o.part(x, 8000, SR / 2), pas_couverts(x)))
    L += ["", "« Pas couverts » : plus longue durée d'affilée où 100-500 Hz dépasse -24 dBFS (limite du contrat : 0,6 s hors finisher).", "", "## La série de kills monte", "", "| | 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|"]
    for lib, f in (("RMS", lambda x: o.db(np.sqrt(np.mean(x ** 2)))), ("sonie s400", s400), ("sonie, 100 ms les plus fortes", o.sonie_max), ("sonie, 400 ms les plus fortes", lambda x: o.sonie_max(x, .4)),
                   ("énergie totale (pondérée K)", dose), ("centre du spectre (Hz)", o.centre)):
        L.append("| %s | %s |" % (lib, " | ".join(("%.0f" if "Hz" in lib else "%.1f") % f(X[n]) for n in K)))
    for qui, dos, pre in REFERENCES:
        R_ = [o.lire(os.path.join(AUDIO, dos, "%s_Kill_%d.wav" % (pre, k))) for k in range(1, 6)]
        L.append("| %s : s400 / 400 ms | %s |" % (qui, " | ".join("%.1f / %.1f" % (s400(x), o.sonie_max(x, .4)) for x in R_)))
    L += ["", "## Pour caler et équilibrer", "",
          "- **Tir** : détonation, `SL_Tir_Couche` et `SL_Tir_Meca` au même instant. La couche est déjà 8 dB sous une détonation normalisée : même Volume que la détonation.",
          "- **Kills** : la montée est DANS les fichiers, même Volume pour les 5. 6 et plus : rejouer le 5 un peu plus aigu (PlaybackSpeed 1,03 / 1,06).",
          "- **Tout le reste** : même Volume que les mêmes rôles du Reckoning et du Pirate.",
          "- Instants secondaires, pour caler bielles et fumée : plein régime de l'inspection %s ; bouffées de la locomotive de NIGHT EXPRESS %s." % (
              " ".join("%.3f" % t for t in regime_inspect()), " ".join("%.3f" % t for t in bouffees_train())), ""]
    for n in SONS:
        x = X[n]
        quoi, cible, crete, _ = NIVEAUX[n]
        nomq = {"r150": "RMS des 150 premières ms", "sonie": "sonie", "s400": "s400", "sm400": "sonie, 400 ms les plus fortes"}[quoi]
        L += ["## %s.wav" % n, "", DESCRIPTIONS[n], "", "- %s : **%.1f** (visé %.1f). Références : %s. Centre du spectre %.0f Hz." % (nomq, mesure(x, quoi), cible, references(n, quoi), o.centre(x))]
        for s, l, t, m in M[n][0]:
            if s == "Z":
                L.append("- %s : demandé %.2f -> %.2f s ; mesuré %.2f -> %.2f s, sommet à %.2f" % (l, *t, m[0], m[2], m[1]))
            elif s == "P":
                L.append("- %s : posé à %.3f s, pas mesurable à part" % (l, t))
            elif s == "N":
                L.append("- %s à %.3f s ; sa note est là (6 dB sous son plein) à **%.3f** s" % (l, t, m))
            else:
                L.append("- %s : demandé %.3f -> %s" % (l, t, "**%.3f** s (%+.0f ms)" % (m, 1000 * (m - t)) if m is not None else "non trouvé à l'aveugle"))
        L.append("")
    open(os.path.join(ICI, "SONS.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L))
    print("moments : %d / %d à ±10 ms, pire %.0f ms (%s, %s) ; ratés : %s" % (len(bons), len(at), 1000 * pire[0], pire[1], pire[2], [(a[1], a[2], "%.0f ms" % (1000 * a[0])) for a in at if a not in bons]))


def verif():
    """Contrôles : force de chaque instant fort (entière / petite enceinte), pas couverts, bords, notes du sifflet, silence de NIGHT EXPRESS, durée des bouffées."""
    for n in SONS:
        x = o.lire(os.path.join(ICI, n + ".wav"))
        print("%-20s pas %.2f s | bords %.5f %.5f | %s" % (n, pas_couverts(x), abs(x[0]), abs(x[-1]), "  ".join(
            "%.2f:%.0f/%.0f" % (t, force(x, t), force(x, t, hp=220)) for t in json.load(open(os.path.join(ICI, "contacts.json")))[n])))
    for n in SONS:                                                                                  # une attaque que personne n'a demandée = une coupure, un clic
        x = o.lire(os.path.join(ICI, n + ".wav"))
        I = [t for v in INSTANTS[n].values() for t in (v if isinstance(v, tuple) else (v,))]
        print("%-20s raie de plus de 12 dB (1,5-9 kHz) : %2.0f dB à %4.0f Hz pendant %.2f s | attaques hors contrat : %s" % (
            n, *o.sifflement(x), " ".join("%.3f" % t for t in attaques(x) if min(abs(t - u) for u in I) > .012)))
    for n in ("SL_Finisher", "SL_Finisher_Special", "SL_Kill_5", "SL_Kill_4"):
        x = o.lire(os.path.join(ICI, n + ".wav"))
        print("%-20s sonie par 0,1 s : %s" % (n, " ".join("%.0f" % max(force(x, t, .1), -99) for t in np.arange(0, len(x) / SR - .05, .1))))
    for f in ("reckoning/RK_Finisher_Special", "moustique/MQ_Finisher_Special", "reckoning/RK_Finisher", "pirate/PI_Finisher", "reckoning/RK_Kill_5", "pirate/PI_Kill_5"):
        x = o.lire(os.path.join(AUDIO, f + ".wav"))
        print("   %-32s %s" % (f, " ".join("%.0f" % max(force(x, t, .1), -99) for t in np.arange(0, len(x) / SR - .05, .1))))
    x = o.lire(os.path.join(ICI, "SL_Finisher_Special.wav"))
    print("silence avant l'étoile : %.1f dBFS au plus de 3,07 à 3,14 s ; %.1f dBFS à 3,00" % (o.db(abs(x[N(3.07):N(3.14)]).max()), o.db(np.sqrt(np.mean(x[N(2.98):N(3.02)] ** 2)))))
    for n, a, b in (("SL_Kill_5", .45, .65), ("SL_Finisher_Special", 1.20, 1.36)):
        y = o.lire(os.path.join(ICI, n + ".wav"))[N(a):N(b)]
        S = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 18))
        f = np.arange(len(S)) * SR / (1 << 18)
        print(n, "sifflet :", " ".join("%.1f Hz" % f[(f > c * .96) & (f < c * 1.04)][np.argmax(S[(f > c * .96) & (f < c * 1.04)])] for c in lt.SIFFLET))
    durees = [(lt.duree_bouffee(bouffee(1, f, d, 1.5, .6, k, 1.3), s)) for f, d, k in ((370, .19, 1.42), (587, .19, 1.42), (250, .18, 1.3), (370, .19, 1.3), (392, .17, 1.1)) for s in (-20, -30)]
    print("bouffées (20 / 30 dB sous le sommet) :", " ".join("%.3f" % v for v in durees), "| jets :", " ".join("%.3f" % lt.duree_bouffee(jet(1431, .18), s) for s in (-20, -30)))


def faire(nom, couches=False):
    x, p = fabriquer(nom)
    o.ecrire(os.path.join(ICI, nom + ".wav"), x)
    x = o.lire(os.path.join(ICI, nom + ".wav"))
    ts = [t for v in INSTANTS[nom].values() for t in (v if isinstance(v, tuple) else (v,))]
    o.image(x, os.path.join(ICI, nom + ".png"), ts)
    hp = o.bande(x, 220, None, .05)
    l = "%-20s cr %5.1f rms %6.1f r150 %6.1f son %6.1f s400 %6.1f sm100 %6.1f sm400 %6.1f hp220 %6.1f | <120 %2.0f -250 %2.0f -500 %2.0f -1k %2.0f -2.5k %2.0f -5k %2.0f >5k %4.1f | centre %4.0f acu %.2f | pointes %.1f" % (
        nom, o.db(abs(x).max()), o.db(np.sqrt(np.mean(x ** 2))), mesure(x, "r150"), o.sonie(x), s400(x), o.sonie_max(x), o.sonie_max(x, min(.4, len(x) / SR)), o.sonie_max(hp),
        o.part(x, 0, 120), o.part(x, 120, 250), o.part(x, 250, 500), o.part(x, 500, 1000), o.part(x, 1000, 2500), o.part(x, 2500, 5000), o.part(x, 5000, 22050), o.centre(x), o.acuite(x), p.pointes)
    return l + ("\n" + p.bilan() if couches else "")


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    sys.stdout.reconfigure(encoding="utf-8")
    noms = [a for a in sys.argv[1:] if a in SONS] or list(SONS)
    with ProcessPoolExecutor(max((os.cpu_count() or 4) - 2, 1)) as ex:
        if "--md" not in sys.argv and "--verif" not in sys.argv:
            for l in ex.map(faire, noms, ["--couches" in sys.argv] * len(noms)):
                print(l, flush=True)
        if all(os.path.exists(os.path.join(ICI, n + ".wav")) for n in SONS):
            ecrire_md(ex)
    if "--verif" in sys.argv:
        verif()
