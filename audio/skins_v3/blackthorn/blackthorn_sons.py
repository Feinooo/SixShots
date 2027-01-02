# -*- coding: utf-8 -*-
"""
SIX SHOTS : tous les sons du bundle BLACKTHORN (EPIC) : le grand couteau Bowie (KT_) et son Sheriff (ST_). Un seul atelier.
100 % synthèse numpy, faits maison. Aucun enregistrement, aucun son repris d'un clip, d'une vidéo, d'un jeu ou d'un artiste, aucune mélodie.

  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B audio/skins_v3/blackthorn/blackthorn_sons.py [noms...]
      sans nom : tout (7 à la fois), puis SONS.md et contacts.json     [--couches] part de chaque couche
      [--sans-md] seulement .wav et .png                               [--md] seulement SONS.md et contacts.json

Écrit ici : <nom>.wav (mono, 44,1 kHz, 16 bits), <nom>.png, SONS.md, contacts.json. Outils : ../../skins_v2/switchback/outils_v2.py.
POUR DÉPLACER UN MOMENT : les gestes sont relus dans contacts.json ; le reste (kills, finishers, recharge) est dans INSTANTS, la durée dans DUREES. Puis relancer.

LES TIMBRES
  lame     = une grosse barre d'acier tenue à pleine main : 470 à 4 500 Hz, des modes serrés qui se gênent, morts en 40 ms. Lourde, jamais une cloche ;
  micarta  = de la toile dans de la résine : mat, dur, sans note (320 à 2 200 Hz, 20 ms) ; c'est le « toc » de la main sur le manche ;
  bois     = la masse derrière le micarta : 200 à 1 200 Hz ;
  dents    = les dents de scie du dos : un raclement de quelques ms, la dent lâche, la lame répond ; une suite de dents fait « trrrk » ;
  baïonnette = un ressort, un souffle court, puis DEUX contacts à 7 ms : la lame bute, le cran tombe ;
  meule    = le biseau sur la meule : un grain serré passé dans les notes de la lame, qui monte avec elle, et des étincelles. Plus la série monte, plus il dure ;
  forge    = le marteau (ré, fa, sol, la, ré : une barre, pas une enclume de dessin animé) et le soufflet, pour le cinquième kill.
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.dirname(os.path.dirname(ICI))
_s = importlib.util.spec_from_file_location("outils_v2", os.path.join(AUDIO, "skins_v2", "switchback", "outils_v2.py"))
o = importlib.util.module_from_spec(_s)
_s.loader.exec_module(o)
SR, N, T, db, lin, alea, norm, hz = o.SR, o.N, o.T, o.db, o.lin, o.alea, o.norm, o.hz
Piste, frappe = o.Piste, o.frappe
sys.path.insert(0, os.path.dirname(ICI))
import commun  # noqa: E402

# ============================================================ LES INSTANTS (secondes depuis le début du fichier). Clés : s_ = sommet d'un souffle,
# z_ = zone (début, fin), p_ = posé sous plus fort que lui, le reste = une attaque.
DOUILLES, CARTOUCHES = (0.360, 0.402, 0.449, 0.497, 0.551, 0.600), (0.80, 0.90, 1.00, 1.10, 1.20, 1.30)
# LES GESTES : ce qui se passe, dans l'ordre. Lus dans docs/skins_v3/gestes/blackthorn/{couteau,sheriff}/contacts.json (commun.py) ; ces lignes ne servent que si ce fichier manque.
#   ("air", sommet, force)        la lame passe                          ("tour", début, fin, force)   l'arme tourne dans la paume ou autour du doigt
#   ("toile", début, fin, force)  la main glisse sur le micarta          ("dents", (instants), force)  le pouce passe sur les dents de scie
#   ("crans", (instants), force)  le barillet tourne, cran par cran      ("fil", instant, force)       une lumière le long du biseau
#   ("BAION", instant, force, départ)  la baïonnette part et claque, ouverte        ("baion", ...)     elle claque, repliée
#   ("glisse", début, fin, force) comme toile      ("poignet", sommet, force) un petit air      ("dent", instant, force)  une seule dent
#   ("lame", instant, force)      la lame jaillit : l'acier répond, sans choc     ("paume" / "pose", instant, force)  la main touche le manche, doucement
#   (pièce, instant, force)       tic, choc (l'acier bute), prise (la main se referme), CALE (l'arme arrive en main), chien     (force : 1 si on ne dit rien)
GESTES = {
    "KT_Sortie": [("air", .13, .7), ("tour", .16, .36, 1.1), ("choc", .37, .8), ("CALE", .47)],
    "KT_Inspect": [("air", .18, .6), ("tour", .42, .66, 1.0), ("prise", .68), ("fil", 1.0, .8), ("air", 1.45, .7), ("fil", 1.72, 1.0), ("tour", 2.22, 2.48, 1.1), ("CALE", 2.52)],
    "KT_Attente_A": [("tic", .22), ("tour", .26, .66, 1.3), ("prise", .68, 1.3)],
    "KT_Attente_B": [("dents", (.30, .345, .385, .42, .452, .482, .51), 1.0), ("prise", .92, .8)],
    "KT_Coupe": [("air", .05, .5), ("air", .16, 1.0), ("lame", .17, 1.0), ("CALE", .26, 1.0)],
    "ST_Sortie": [("air", .17, .7), ("BAION", .33, 1.0, .25), ("CALE", .40, .8), ("chien", .50, .6)],
    "ST_Inspect": [("air", .16, .6), ("prise", .26, .5), ("BAION", .62, 1.0, .50), ("fil", .95, .9), ("crans", (1.35, 1.40, 1.46, 1.53, 1.61, 1.71), 1.0), ("tour", 1.86, 2.16, 1.0), ("baion", 2.28, .9, .0), ("CALE", 2.50, .8)],
    "ST_Attente_A": [("BAION", .42, 1.0, .30), ("baion", .86, .9, .74)],
    "ST_Attente_B": [("dents", (.30, .345, .385, .42, .452, .482), 1.0), ("prise", .86, .9)],
}


DUREES_GESTES = {"KT_Sortie": .67, "KT_Inspect": 3.00, "KT_Attente_A": 1.30, "KT_Attente_B": 1.30, "KT_Coupe": .46, "ST_Sortie": .62, "ST_Inspect": 2.80, "ST_Attente_A": 1.20, "ST_Attente_B": 1.20}
PIECES = ("air", "poignet", "tour", "toile", "glisse", "paume", "pose", "lame", "dent", "dents", "crans", "fil", "BAION", "baion", "tic", "choc", "prise", "CALE", "chien")


def _sheriff(e):
    """Chez le Sheriff, LAME / lame = la baïonnette qui claque ouverte / se recouche, et fil = [début, fin, force]. (Chez le couteau, lame = la lame jaillit, fil = [instant, force].)"""
    if e[0] == "fil":
        return ("fil", round((e[1] + e[2]) / 2, 3), 1.4 * e[3])
    return ({"LAME": "BAION", "lame": "baion"}.get(e[0], e[0]),) + e[1:]


commun.recopier("blackthorn", "couteau", GESTES, DUREES_GESTES, PIECES)
commun.recopier("blackthorn", "sheriff", GESTES, DUREES_GESTES, PIECES, traduire=_sheriff)


def instants_geste(liste):
    """La table des instants qui va avec (pour les mesures, SONS.md et contacts.json)."""
    def cle(e):
        return {"air": "s_air", "tour": "z_tour", "toile": "z_toile", "glisse": "z_glisse", "poignet": "s_poignet", "fil": "p_fil"}.get(e[0], e[0])
    d, n = {}, {}
    L = [cle(e) for e in liste]
    for e, c in zip(liste, L):
        n[c] = n.get(c, 0) + 1
        nom = c if L.count(c) == 1 else "%s%d" % (c, n[c])
        d[nom] = tuple(e[1:3]) if c[:2] == "z_" else e[1]
    return d


INSTANTS = {
    **{nom: instants_geste(liste) for nom, liste in GESTES.items()},
    "KT_Swish_1": dict(s_sommet=.060),
    "KT_Swish_2": dict(s_sommet=.060, arret=.080),
    "KT_Prise": dict(prise=0.0),
    "KT_Tour": dict(z_tour=(.01, .24), prise=.25),
    "KT_Dents": dict(dents=(0.0, .042, .080, .114, .145)),
    # ---- couteau : kills (le choc du son de kill commun est à 0,050 ; le marteau tombe juste après, puis le biseau file sur la meule)
    "KT_Kill_1": dict(marteau=.140, z_meule=(.150, .265), ting=.265),
    "KT_Kill_2": dict(marteau=.140, z_meule=(.150, .320), ting=.320),
    "KT_Kill_3": dict(marteau=(.140, .195), z_meule=(.205, .390), ting=.390),
    "KT_Kill_4": dict(marteau=(.140, .195), z_meule=(.205, .470), ting=.470),
    "KT_Kill_5": dict(marteau=(.140, .195, .270), z_meule=(.280, .570), ting=.570, z_forge=(.28, 1.08)),
    # PLANTED (docs/skins_v3/finishers/planted/fiche.json) : il tombe du ciel, se plante, elle est soulevée, pouf ; la lame vibre, s'enfonce, s'efface
    "KT_Finisher": dict(z_tombe=(.02, .215), PLANTE=.22, POUF=.40, z_vibre=(.42, 1.09), p_reflet=.70, z_enfonce=(1.10, 1.42)),
    # ---- Sheriff
    "ST_Tir_Meca": dict(chien=0.0, p_lame=.055, arme=.120),
    "ST_Vide": dict(clic=0.0, lame=.060),
    "ST_Recharge": dict(loquet=.10, douilles=DOUILLES, cartouches=CARTOUCHES, FERME=1.36, BAION=1.50, baion=1.70, chien=1.80),
    "ST_Kill_1": dict(KILL=0.0, z_meule=(.015, .175), baion=.20),
    "ST_Kill_2": dict(KILL=0.0, z_meule=(.015, .215), baion=.24),
    "ST_Kill_3": dict(KILL=0.0, marteau=.080, z_meule=(.090, .265), baion=.29),
    "ST_Kill_4": dict(KILL=0.0, marteau=.075, z_meule=(.085, .325), baion=.35),
    "ST_Kill_5": dict(KILL=0.0, marteau=(.075, .150), z_meule=(.160, .395), BAION=.42, z_forge=(.03, 1.08)),
    # ROPED IN (docs/skins_v3/finishers/roped_in/fiche.json) : l'impact, la corde fait quatre tours, le noeud claque, la corde tire (toupie), pop, les boucles tombent
    "ST_Finisher": dict(s_tours=(.125, .20, .275), NOEUD=.35, z_toupie=(.36, .69), POP=.70, boucles=(.92, .98, 1.04, 1.10)),
}
DUREES = {**DUREES_GESTES, "KT_Swish_1": .34, "KT_Swish_2": .34, "KT_Prise": .22, "KT_Tour": .42, "KT_Dents": .30,
          "KT_Kill_1": .55, "KT_Kill_2": .62, "KT_Kill_3": .75, "KT_Kill_4": .85, "KT_Kill_5": 1.30, "KT_Finisher": 1.60,
          "ST_Tir_Meca": .20, "ST_Vide": .32, "ST_Recharge": 2.00,
          "ST_Kill_1": .60, "ST_Kill_2": .68, "ST_Kill_3": .80, "ST_Kill_4": .95, "ST_Kill_5": 1.40, "ST_Finisher": 1.70}

# ============================================================ LA MATIÈRE : (fréquence Hz, constante de temps s, poids)
LAME = [(468, .022, .42), (742, .027, .75), (1020, .024, .62), (1178, .030, 1.0), (1236, .024, .58), (1790, .025, .92), (2510, .018, .62), (3370, .012, .40), (4480, .007, .20)] + o.nuee_modes(811, 16, 650, 5600, .010, .26)
MICARTA = [(318, .017, .80), (472, .015, 1.0), (705, .012, .95), (1046, .0085, .75), (1530, .0055, .50), (2240, .0034, .30)] + o.nuee_modes(812, 8, 400, 2600, .005, .20)
BOIS = [(176, .020, .75), (262, .018, 1.0), (405, .014, .85), (640, .009, .55), (980, .006, .30)]
CRAN = [(1960, .0060, .70), (2740, .0052, 1.0), (3620, .0038, .65), (5050, .0022, .28)] + o.nuee_modes(813, 9, 1500, 5600, .003, .24)       # petites pièces d'acier trempé : crans, arrêtoirs, culots
BLOC = [(214, .020, .80), (342, .018, 1.0), (556, .014, .90), (884, .010, .70), (1390, .0070, .48), (2150, .0042, .28)]                       # la carcasse, pleine
LAITON = [(1290, .015, .72), (1985, .013, 1.0), (2830, .009, .55), (3960, .005, .22)]                                                          # laiton vieilli, épais
NOTES = ("D5", "F5", "G5", "A5", "D6")                                                                                                          # la barre qu'on frappe, un rang plus haut à chaque kill
COUPS = {1: ("D5",), 2: ("F5",), 3: ("D5", "G5"), 4: ("F5", "A5"), 5: ("D5", "A5", "D6")}
ARME, CRAN2 = 0.022, 0.0068                                     # chien : du premier cran au plein cran ; baïonnette : de la butée au cran


# ============================================================ LES PIÈCES
def acier(g, d=.22, h=1.0, tenue=1.0, contact=.00014, rug=.45):
    """La grosse lame frappée, tenue en main : elle répond, elle ne sonne pas."""
    return frappe(LAME, d, alea(g), contact, rug, hauteur=h, duree=tenue)


def tic(g, h=1.0, poids=.25):
    """Une petite pièce d'acier qui tombe à sa place, sur du micarta."""
    r = alea(g)
    p = Piste(.09)
    p.poser(frappe(CRAN, .06, r, .00009, .45, hauteur=h), 0, .95, "acier")
    p.poser(frappe(MICARTA, .08, r, .00020, .3, hauteur=1.25 * h, duree=.7), 0, .60, "micarta")
    p.poser(o.tic_bruit(r, 1600, 6800, .0003), 0, .26, "pointe")
    p.poser(o.masse(260 * h, 170 * h, .0070), 0, poids, "masse")
    return o.tasser(p.x, 4)


def choc(g, h=1.0, poids=1.0, clair=1.0):
    """L'acier lourd bute : la garde contre le doigt, la lame qui s'arrête net."""
    r = alea(g)
    p = Piste(.20)
    p.poser(acier(g + 1, .18, 1.04 * h, .95, .00009, .55), 0, 1.25 * clair, "lame")
    p.poser(frappe(BLOC, .12, r, .00022, .35, hauteur=1.05 * h), 0, .62, "masse d'acier")
    p.poser(o.masse(196 * h, 104 * h, .013), 0, .34 * poids, "poids")
    p.poser(o.tic_bruit(r, 1300, 6200, .0004), 0, .30 * clair, "pointe")
    return o.tasser(p.x, 5)


def prise(g, h=1.0, dur=1.0, lame=.22):
    """La main se referme sur le manche : la chair, le « toc » du micarta, la lame qui frémit à peine."""
    r = alea(g)
    p = Piste(.18)
    p.poser(frappe(MICARTA, .12, r, .00034, .30, hauteur=h), 0, 1.0 * dur, "micarta")
    p.poser(frappe(BOIS, .14, r, .0005, .20, hauteur=h), 0, .62, "bois")
    p.poser(o.paume(r, .10, .010, 130, 1100), 0, .55, "chair")
    p.poser(acier(g + 2, .14, 1.04 * h, .6, .0003, .2), .0012, lame, "la lame frémit")
    p.poser(o.masse(152 * h, 92 * h, .012), 0, .22, "poids")
    return o.tasser(p.x, 5)


def cale(g, h=1.0, grave=1.0, clair=1.0):
    """LA signature : l'arme arrive en main. Le « toc » du micarta et la lame lourde ensemble, et un grave court dessous."""
    r = alea(g)
    p = Piste(.30)
    p.poser(prise(g + 1, h, 1.0, 0), 0, .95, "prise")
    p.poser(acier(g + 4, .28, 1.06 * h, 1.15, .00008, .55), .0004, 1.10 * clair, "la lame répond")
    p.poser(frappe(BLOC, .16, r, .00018, .4, hauteur=.92 * h), 0, .62, "masse d'acier")
    p.poser(o.plongeon(148 * h, 66 * h, .026, .022, .18, .5, .0006), 0, .30 * grave, "grave")
    p.poser(o.tic_bruit(r, 1200, 7000, .0005), 0, .34 * clair, "pointe")
    return o.tasser(p.x, 4)


def air(g, d, pic, f0=330, f1=820, f2=380, chute=None, acier_=.22, lourd=.45):
    """Une lame large fend l'air : rond, avec du poids dessous et un fil d'acier dessus."""
    r = alea(g)
    n = N(d)

    def c(t):
        u, k = min(max(t / d, 0), 1), pic / d
        return f0 * (f1 / f0) ** (u / k) if u < k else f1 * (f2 / f1) ** ((u - k) / (1 - k))
    forme = o.cloche(n, pic, .97 * pic, chute or .30 * (d - pic))
    y = o.regler_forme(o.bruit_mobile(r, d, c, .85), forme)
    y = y + lourd * o.regler_forme(o.bruit_mobile(r, d, lambda t: .42 * c(t), .6), forme)
    s = np.zeros(n)
    for f, a in ((1178, 1.0), (1790, .8), (2510, .45)):
        s += a * o.bruit_mobile(r, d, lambda t, f=f: f * (c(t) / f1) ** .35, .07, .06)
    y = y + acier_ * o.regler_forme(s, forme ** 1.3, .008)
    return norm(y * np.clip((n - np.arange(n)) / N(min(.03, .2 * d)), 0, 1))


def toile(g, d, prof=None, vite=1.0):
    """La main glisse sur la toile du micarta : un frottement sec, dont on entend la trame."""
    r = alea(g)
    n, t = N(d), T(d)
    u = t / d
    e = (prof or (lambda v: np.sin(np.pi * v) ** .8))(u)
    y = o.bruit_mobile(r, d, lambda s: 980 * vite * (.75 + .5 * float(np.interp(s / d, u, e))), .75, .3)
    ph = 2 * np.pi * np.cumsum(170 * vite * (.6 + .8 * e)) / SR
    trame = .45 + .55 * np.maximum(np.sin(ph + .8 * o.lisse(r.standard_normal(n), .004) * np.sqrt(N(.004))), 0) ** 1.5
    return norm(y * trame * e)


def dent(g, h=1.0, lache=1.0, d=.060):
    """Une dent de scie : elle accroche (3 ms de raclement), elle lâche, la lame répond. Le choc est à 0."""
    r = alea(g)
    p = Piste(d)
    p.poser(frappe(CRAN, .03, r, .00010, .5, hauteur=.82 * h), 0, .80, "la dent lâche")
    p.poser(acier(g + 1, d - .002, 1.10 * h, .42), 0, .85 * lache, "la lame répond")
    p.poser(o.tic_bruit(r, 1100, 5600, .0008, .014), 0, .42, "raclement")
    p.poser(o.masse(330 * h, 230 * h, .005), 0, .16)
    return norm(p.x)


def meule(g, d, h0=.9, h1=1.25, tours=41, etincelles=26, traine=.035):
    """Le biseau file sur la meule : un grain serré passé dans les notes de la lame (elles montent vers la pointe), et des étincelles qui retombent."""
    r = alea(g)
    D = d + traine + .06
    n, t = N(D), T(D)
    u = np.clip(t / d, 0, 1)
    h = lambda s: h0 * (h1 / h0) ** (min(max(s / d, 0), 1) ** .9)
    y = np.zeros(n)
    for f, a in ((742, .42), (1178, 1.0), (1790, .95), (2510, .55)):
        y += a * o.bruit_mobile(r, D, lambda s, f=f: f * h(s), .022, .018, 2048, 512)
    y = norm(y) + .16 * norm(o.bruit_mobile(r, D, lambda s: 2100 * h(s), .50, .25)) + .18 * norm(o.bruit_mobile(r, D, lambda s: 560 * h(s), .5, .25))
    grain = np.maximum(1 + .55 * o.lisse(r.standard_normal(n), .0012) * np.sqrt(N(.0012)), 0)           # les grains de la pierre
    tour = .58 + .42 * np.sin(2 * np.pi * np.cumsum(tours * (1.12 - .25 * u)) / SR)                        # la meule n'est jamais tout à fait ronde
    env = (1 - np.exp(-t / .0035)) * (.62 + .38 * u ** 1.5) * np.where(t > d, np.exp(-(t - d) / traine * 2.2), 1)
    p = Piste(D)
    p.poser(norm(y * grain * tour * env), 0, 1.0, "meule")
    for i in range(int(etincelles * d / .2)):                                                                # étincelles : de petits éclats secs, ni verre ni grelot
        a = float(r.uniform(.05, 1.0)) ** .8 * (d + .7 * traine)
        p.poser(frappe([(r.uniform(2100, 4300), .0024, 1), (r.uniform(900, 1700), .003, .6)], .018, r, .00008, .8), a, r.uniform(.10, .34), "étincelle")
    return norm(p.x)


def marteau(g, nom, d=.40, tenue=1.0, grave=.5):
    """Un coup de marteau sur la barre : sa note (1 / 2,76 / 5,40, avec un jumeau qui la fait frémir), la grosse lame et le billot dessous."""
    r = alea(g)
    f, t = hz(nom), T(d)
    y = np.zeros(len(t))
    for k, tau, a in ((1.0, .070, 1.0), (2.0, .030, .20), (2.756, .024, .55), (5.404, .008, .22)):
        for e, b in ((0, 1.0), (r.uniform(.004, .008) * r.choice([-1, 1]), .7)):
            y += a * b * np.sin(2 * np.pi * f * k * (1 + e) * t + r.uniform(0, .7)) * np.exp(-t / (tau * tenue))
    p = Piste(d)
    p.poser(norm(y * (1 - np.exp(-t / .0004))), 0, .74, "la barre " + nom)
    p.poser(acier(g + 1, min(.26, d), min(f / 660, 1.35), 1.1, .00010, .5), 0, .78, "la lame")
    p.poser(frappe(BOIS, .14, r, .0003, .3), 0, .42, "le billot")
    p.poser(o.masse(178, 92, .015), 0, grave, "le marteau")
    p.poser(o.tic_bruit(r, 1300, 7000, .00045), 0, .36, "pointe")
    return o.tasser(p.x, 4)


def forge(g, d):
    """Le biseau rougit : le soufflet pousse, le feu ronfle doucement, puis il s'éteint. Large et chaud, jamais un chuintement."""
    r = alea(g)
    n, t = N(d), T(d)
    e = np.sin(.5 * np.pi * np.clip(t / (.22 * d), 0, 1)) ** 2 * np.exp(-np.maximum(t - .30 * d, 0) / (.24 * d))
    y = norm(o.bruit_mobile(r, d, lambda s: 420 + 560 * np.exp(-((s - .3 * d) / (.25 * d)) ** 2), .8))
    y += .35 * norm(o.bruit_mobile(r, d, lambda s: 1700, .5))
    vif = np.maximum(1 + .45 * o.lisse(r.standard_normal(n), .020) * np.sqrt(N(.020)), .1)
    p = Piste(d)
    p.poser(norm(y * e * vif), 0, 1.0, "le soufflet")
    for i in range(int(16 * d)):                                                                             # le charbon craque
        a = r.uniform(.12, .85) * d
        p.poser(frappe([(r.uniform(700, 1500), .004, 1), (r.uniform(1800, 3000), .0022, .6)], .03, r, .00016, .6), a, r.uniform(.15, .45) * float(np.exp(-a / (.7 * d))), "braise")
    return norm(p.x)


def fil(g, d=.50, h=1.0):
    """Une lumière court le long du biseau : un souffle d'acier sans attaque, très bas."""
    r = alea(g)
    n = N(d)
    y = np.zeros(n)
    for f, a in ((1178, .7), (1790, 1.0), (2510, .6), (3370, .25)):
        y += a * o.bruit_mobile(r, d, lambda s, f=f: f * h * (1 + .16 * s / d), .035, .03)
    u = np.linspace(0, 1, n)
    return norm(y * np.sin(np.pi * u ** .7) ** 1.6)


def baionnette(g, h=1.0, ouvre=True, clair=1.0, poids=.38, butee=.80):
    """Elle claque : la lame bute sur son talon, le cran tombe 7 ms après. Ouverte, elle répond ; repliée, c'est mat."""
    r = alea(g)
    p = Piste(.26)
    p.poser(frappe(BLOC, .14, r, .00016, .40, hauteur=1.12 * h), 0, butee, "butée")
    p.poser(acier(g + 1, .24, (1.16 if ouvre else .98) * h, 1.05 if ouvre else .45, .00010, .5), 0, (1.0 if ouvre else .55) * clair, "la petite lame")
    p.poser(o.masse(232 * h, 118 * h, .011), 0, poids, "poids")
    p.poser(o.tic_bruit(r, 1500, 7600, .00036), 0, .42 * clair, "pointe")
    p.poser(tic(g + 2, 1.02 * h, .2), CRAN2, .62, "le cran")
    if not ouvre:
        p.poser(frappe(MICARTA, .10, r, .00030, .3, hauteur=1.05 * h), 0, .55, "mat")
    return o.tasser(p.x, 5)


def ressort(g, d, n0=230, n1=120, force=1.0):
    """Le ressort de la baïonnette : un grain d'acier très serré qui se détend."""
    r = alea(g)
    p = Piste(d + .03)
    t = 0.0
    while t < d:
        u = t / d
        p.poser(frappe(CRAN[:4], .02, r, .00010, .4, hauteur=r.uniform(.9, 1.1) * (1 + .25 * u), duree=.4), t, r.uniform(.4, 1.0) * force * (1 - .6 * u))
        t += 1 / (n0 + (n1 - n0) * u) * r.uniform(.8, 1.2)
    return p.x


def chien_arme(g, h=1.0):
    """Le chien s'arme : un cran, puis le plein cran (le coup principal : poser à t - ARME)."""
    p = Piste(.16)
    p.poser(tic(g, 1.15 * h, .1), 0, .32, "premier cran")
    p.poser(tic(g + 2, .80 * h, .5), ARME, .90, "plein cran")
    p.poser(frappe(BLOC, .11, alea(g + 3), .00020, .35, hauteur=1.15 * h), ARME, .55, "carcasse")
    return norm(p.x)


def atelier_(x, g, envoi=.07, taille=1.0):
    """Une grange : des planches, un sol de terre. Court et mat."""
    return o.dans(x, o.lieu(alea(g), .26 * taille, [(300, 1100, .032 * taille, 1.0), (1100, 3200, .022 * taille, .7), (3200, 6500, .010 * taille, .22)], .0012, .006), envoi)


G_AIR, G_TOILE, G_TIC, G_CHOC, G_PRISE, G_FIL, G_CHIEN = .20, .11, .34, .56, .50, .055, .46          # niveaux dans un même fichier (1 = la cale, la baïonnette)


# ============================================================ LES GESTES (couteau et Sheriff)
def geste(nom):
    """Un geste, d'après sa liste. Chaque pièce a son propre tirage : deux chocs ne sont jamais le même fichier recopié."""
    d = DUREES[nom]
    p = Piste(d)
    g = 3000 + 200 * list(GESTES).index(nom)
    sheriff = nom.startswith("ST_")
    for i, e in enumerate(GESTES[nom]):
        q = g + 12 * i
        c, t = e[0], e[1]
        k = (e[3] if len(e) > 3 else 1.0) if c in ("tour", "toile", "glisse") else (e[2] if len(e) > 2 else 1.0)
        h = 1 + .03 * ((i * 7) % 5 - 2)
        if c == "poignet":
            m = min(.10, .96 * t)
            p.poser(air(q, m + .12, m, 260, 620, 320, .035, .1), t - m, G_AIR * k, "le poignet")
        elif c == "air":
            m = min(.16, .96 * t)
            p.poser(air(q, m + .22, m, chute=.045), t - m, G_AIR * k, "l'air")
        elif c == "tour":                                       # un passage d'air par tour, au plus vite aux deux tiers ; la toile glisse dans la paume
            b = e[2]
            L = b - t
            p.poser(air(q, L + .05, .62 * L, 300, 900, 480, .16 * L, .30), t, 1.25 * G_AIR * k, "l'air du tour")
            p.poser(toile(q + 1, L, lambda u: np.sin(np.pi * np.clip(u, 0, 1) ** 1.2) ** .7, 1.25), t, G_TOILE * k, "la toile glisse")
        elif c in ("toile", "glisse"):
            p.poser(toile(q, e[2] - t), t, G_TOILE * 1.4 * k, "la toile glisse")
        elif c == "dent":
            j = sum(1 for a in GESTES[nom][:i] if a[0] == "dent")
            p.poser(dent(q, .92 + .05 * j), t, .80 * k, "dent %d" % (j + 1))
        elif c == "lame":
            p.poser(acier(q, .20, h, 1.2, .00030, .5), t, .50 * k, "la lame jaillit")
            p.poser(o.tic_bruit(alea(q + 1), 1500, 5200, .0016, .02), t, .16 * k, "la lame jaillit")
        elif c == "dents":
            for j, tj in enumerate(t):
                p.poser(dent(q + 2 * j, .92 + .045 * j), tj, (.62 + .05 * j) * k, "dent %d" % (j + 1))
            p.poser(toile(q + 40, t[-1] - t[0] + .06, None, .8), t[0] - .03, .10 * k, "le pouce")
        elif c == "crans":
            for j, tj in enumerate(t):
                p.poser(tic(q + j, 1.08 - .03 * j, .45), tj, (.30 + .03 * j) * k, "cran")
        elif c in ("BAION", "baion"):
            ouvre, a = c == "BAION", (e[3] if len(e) > 3 and e[3] else t - .09)
            p.poser(tic(q, 1.12, .1), a, .24 * k, "le ressort lâche")
            p.poser(ressort(q + 1, .6 * (t - a)), a + .003, .07 * k, "ressort")
            p.poser(air(q + 3, t - a + .03, .80 * (t - a), 700, 1500, 1300, .012, .5, .1), a, .15 * k, "elle part")
            p.poser(baionnette(q + 5, 1.0 if ouvre else .96, ouvre), t, (1.0 if ouvre else .74) * k, c)
        else:
            y, a = {"tic": lambda: (tic(q, h), G_TIC), "paume": lambda: (prise(q, .92, .8, .08), G_PRISE), "pose": lambda: (prise(q, 1.08, .7, .05), G_PRISE), "choc": lambda: (choc(q, h), G_CHOC), "prise": lambda: (prise(q, h * (.95 if sheriff else 1)), G_PRISE),
                    "CALE": lambda: (cale(q, .96 if sheriff else 1.0), 1.0), "fil": lambda: (fil(q, .46, h), G_FIL), "chien": lambda: (chien_arme(q), G_CHIEN)}[c]()
            p.poser(y, t - (ARME if c == "chien" else .14 if c == "fil" else 0), a * k, c)
    p.x = atelier_(p.x, g + 199)
    return p


def kt_swish(v):
    """Le coup fend l'air : le corps du swish du Classic, plus bas et plus large ; les dents du dos hachent l'air derrière (frrt)."""
    nom = "KT_Swish_%d" % v
    d, s = DUREES[nom], INSTANTS[nom]["s_sommet"]
    r = alea(4800 + 10 * v)
    n, t = N(d), T(d)
    fc = (640, 560)[v - 1]
    p = Piste(d)
    corps = o.bruit_mobile(r, d, lambda x: fc * (.60 + .40 * min(max(x / s, 0), 1)) * max(.5, np.exp(-max(x - s, 0) / .12)), .58, .24)
    p.poser(o.regler_forme(corps, o.cloche(n, s, s * .97, (.026, .030)[v - 1])), 0, 1.0, "corps")
    dents_ = o.bruit_mobile(r, d, lambda x: (1500, 1350)[v - 1] * (1 - .35 * min(x / d, 1)), .55, .25)
    ph = 2 * np.pi * np.cumsum(118 * np.exp(-np.maximum(t - s, 0) / .10)) / SR
    hache = np.maximum(np.sin(ph), 0) ** 1.2
    p.poser(norm(o.regler_forme(dents_, o.cloche(n, s + .008, s * .9, .032)) * (.15 + .85 * hache)), 0, (.50, .42)[v - 1], "les dents hachent l'air")
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), 3800, 9000, .4), o.cloche(n, s * .95, s * .9, .018)), 0, (.34, .20)[v - 1], "voile")
    if v == 2:                                                      # l'estoc : le poing s'arrête sec au centre, l'acier répond
        c = INSTANTS[nom]["arret"]
        p.x *= 1 - .85 * np.clip((t - c + .006) / .008, 0, 1)
        p.poser(cale(4875, .96, .5, .9), c, 1.05, "l'arrêt sec")
    if v == 2:                                                      # le poing pousse au centre : un souffle plus bas, juste derrière
        p.poser(air(4871, .20, .055, 220, 420, 240, .045, .1, .5), s - .020, .42, "la poussée")
    return p


def kt_prise():
    p = Piste(DUREES["KT_Prise"])
    p.poser(prise(4901), 0, 1.0, "prise")
    p.x = atelier_(p.x, 4903)
    return p


def kt_tour():
    I = INSTANTS["KT_Tour"]
    a, b = I["z_tour"]
    p = Piste(DUREES["KT_Tour"])
    p.poser(air(4911, b - a + .05, .62 * (b - a), 300, 900, 480, .04, .30), a, .44, "l'air du tour")
    p.poser(toile(4912, b - a, None, 1.25), a, .22, "la toile glisse")
    p.poser(prise(4913, 1.0, 1.0, .35), I["prise"], 1.0, "prise")
    p.x = atelier_(p.x, 4915)
    return p


def kt_dents():
    p = Piste(DUREES["KT_Dents"])
    for j, t in enumerate(INSTANTS["KT_Dents"]["dents"]):
        p.poser(dent(4921 + 2 * j, .92 + .05 * j), t, .80 + .05 * j, "dent")
    p.x = atelier_(p.x, 4935)
    return p


# ============================================================ LES KILLS
def tuple_(v):
    return tuple(v) if isinstance(v, (tuple, list)) else (v,)


def serie(p, k, g, ts, zone, base=1.0, tenue=1.0, pierre=1.0, ting=True):
    """La montée, la même pour les deux armes : le marteau (une note plus haute à chaque rang), puis le biseau sur la meule, de plus en plus long."""
    for i, (t, nm) in enumerate(zip(ts, COUPS[k])):
        der = i == len(ts) - 1
        p.poser(marteau(g + 3 * i, nm, .50 * tenue if der else .16, 1.15 * tenue if der else .6), t, base * (1.0 if der else .72), "marteau " + nm)
    a, b = zone
    h = 1.06 + .08 * k
    p.poser(meule(g + 20, b - a, .78 + .02 * k, h, 41, 22 + 5 * k), a, base * pierre * (.34 + .020 * k), "meule")
    if ting:
        p.poser(acier(g + 30, .34, h, 1.7, .00022, .25), b, base * (.46 + .015 * k), "elle quitte la meule : ting")


def kt_kill(k):
    """Un coup de marteau et le biseau sur la meule. Au 5 : trois coups, et la forge s'allume."""
    nom = "KT_Kill_%d" % k
    sens = -1 if k == 4 else 1                                    # à l'envers : sa crête ne tombe plus dans le même sens que PLANTÉ et que le kill commun (rien ne s'entend)
    I, d = INSTANTS[nom], DUREES[nom]
    g = 5000 + 60 * k
    p = Piste(d)
    serie(p, k, g, tuple_(I["marteau"]), I["z_meule"])
    if k == 5:
        a, b = I["z_forge"]
        p.poser(forge(g + 40, b - a), a, .42, "la forge")
    p.x = atelier_(p.x, g + 50, .10, 1.5)
    p.x = p.x * sens
    return p


def st_kill(k):
    """Un gros coup sourd dans du bois et de l'acier, puis la même montée que le couteau. Au 5 : trois coups, la baïonnette claque, le biseau rougit."""
    nom = "ST_Kill_%d" % k
    I, d = INSTANTS[nom], DUREES[nom]
    g = 5400 + 60 * k
    f = .80 + .05 * k
    p = Piste(d)
    p.poser(o.plongeon(158, 66, .042, .030 + .003 * k, .30, .6), 0, .36 * f, "coup")
    p.poser(frappe(BOIS, .20, alea(g), .00026, .35, duree=1.2), 0, .36 * f, "bois")
    p.poser(choc(g + 41, .95, .4, 1.2), 0, .70 * f, "acier")
    ts = (0.0,) + (tuple_(I["marteau"]) if "marteau" in I else ())
    serie(p, k, g + 1, ts, I["z_meule"], .74 * f, 1.9, 1.0, False)
    if k < 5:                                                      # la baïonnette, ouverte par le coup, se recouche : clac
        p.poser(baionnette(g + 45, .92, False, 1.5, .10, .45), I["baion"], .60 - .03 * k, "la baïonnette se recouche")
        p.poser(acier(g + 46, .30, 1.06 + .08 * k, 1.5, .00014, .3), I["baion"], .30 + .03 * k, "l'acier répond")
    else:
        t = I["BAION"]
        p.poser(baionnette(g + 45, .88, True, 1.1), t, .86, "LA BAÏONNETTE")
        p.poser(o.plongeon(168, 62, .050, .045, .30, .6), t, .36, "le poids")
        a, b = I["z_forge"]
        p.poser(forge(g + 48, b - a), a, .30, "le biseau rougit")
    p.x = atelier_(p.x, g + 50, .11, 1.6)
    if k in (1, 5):
        p.x = -p.x                                                        # à l'envers, pour la même raison que KT_Kill_4
    return p


# ============================================================ LE COUTEAU : PLANTED
def vibre(g, d, f0=58.0, bat=(13.0, 8.5), tau=.20, forts=None):
    """Une lame de sept studs plantée qui vibre : une poutre tenue par un bout (1 / 6,27 / 17,5 / 34,4), qui va et vient : sa note bat, de moins en moins vite."""
    r = alea(g)
    t = T(d)
    cad = bat[1] + (bat[0] - bat[1]) * np.exp(-t / .25)
    ph = 2 * np.pi * np.cumsum(cad) / SR
    flex = 1 + .012 * np.sin(ph) * np.exp(-t / .30)
    y = np.zeros(len(t))
    for h, ta, a in ((2.0, 1.1, .34), (3.0, 1.0, .34), (6.27, 1.0, .95), (6.45, .9, .6), (12.1, .9, .80), (12.5, .8, .5), (17.5, .75, .85), (17.9, .7, .55), (26.0, .5, .50), (34.4, .35, .34)):
        y += a * np.sin(2 * np.pi * np.cumsum(f0 * h * flex) / SR + r.uniform(0, 6.28)) * np.exp(-t / (tau * ta))
    if forts:                                                       # (premier temps fort, période, fin) : la grande oscillation qu'on voit, et le frisson à 11 Hz par-dessus
        t0, per, fin = forts
        lent = .18 + .82 * np.cos(np.pi * (t - t0) / per) ** 2
        return norm(y * lent * (.62 + .38 * (.5 + .5 * np.cos(ph))) * np.clip((fin - t) / .10, 0, 1) * (1 - np.exp(-t / .002)))
    return norm(y * (.34 + .66 * (.5 + .5 * np.cos(ph)) ** 1.2) * (1 - np.exp(-t / .002)))


def terre(g, d, tau, lo=120, hi=1500, grains=40):
    """La terre et le bois éclatent : une bouffée mate, et des copeaux qui retombent."""
    r = alea(g)
    t = T(d)
    p = Piste(d)
    p.poser(norm(o.causal(r.standard_normal(len(t)), lo, hi) * np.exp(-t / tau) * (1 - np.exp(-t / .0012))), 0, 1.0, "terre")
    for i in range(grains):
        a = float(r.beta(1.3, 3.2)) * (d - .03)
        p.poser(frappe(MICARTA[1:], .03, r, .0002, .4, hauteur=r.uniform(.9, 2.3), duree=.6), a, r.uniform(.06, .26) * float(np.exp(-a / (.5 * d))), "copeau")
    return norm(p.x)


def kt_finisher():
    """PLANTED. Il tombe du ciel (le souffle descend et grossit), se plante : énorme et mat ; elle disparaît dans la poussière et les copeaux ; la lame vibre ; il s'enfonce."""
    I = INSTANTS["KT_Finisher"]
    d = DUREES["KT_Finisher"]
    p = Piste(d)
    a, b = I["z_tombe"]
    t = I["PLANTE"]
    L = t - a
    n = N(L)
    u = np.linspace(0, 1, n)
    y = o.bruit_mobile(alea(6001), L, lambda s: 1500 * (360 / 1500) ** min(s / L, 1), .7)
    p.poser(norm(y * u ** 3.0 * np.clip((1 - u) / .03, 0, 1)), a, .34, "il tombe")
    p.poser(air(6003, L, .97 * L, 300, 620, 600, .004, .5, .7) * u ** 1.5, a, .24, "la lame fend l'air")
    p.poser(o.plongeon(172, 46, .075, .070, .42, .8), t, 1.0, "PLANTÉ : le poids")
    p.poser(frappe(BOIS, .30, alea(6005), .00030, .4, hauteur=.62, duree=1.8), t, .85, "PLANTÉ : le sol de bois et de terre")
    p.poser(frappe(LAME, .40, alea(6006), .00014, .5, hauteur=.52, duree=2.6), t, 1.15, "PLANTÉ : la grande lame")
    p.poser(choc(6007, .80, .3, 1.2), t, .62, "PLANTÉ : le bord net")
    p.poser(terre(6010, .30, .030), t, .40, "la terre saute")
    c = I["POUF"]
    p.poser(vibre(6013, d - t - .03, 58, (11, 11), .30, (.48 - t - .012, .26, 1.09 - t - .012)), t + .012, .95, "la lame vibre")
    p.poser(fil(6017, .30, .9), I["p_reflet"] - .12, .12, "un reflet au bas du fil")
    p.poser(o.plongeon(210, 96, .030, .030, .18, .4), c, .46, "pouf : elle n'est plus là")
    p.poser(terre(6020, .46, .038, 260, 2200, 46), c, .66, "pouf : poussière et copeaux")
    p.poser(air(6023, .34, .03, 700, 1000, 420, .08, .0, .4), c - .012, .30, "pouf : l'air")
    a, b = I["z_enfonce"]
    L = b - a
    e = lambda v: np.sin(np.pi * np.clip(v, 0, 1) ** .8) ** .9
    p.poser(toile(6031, L, e, .62), a, .26, "il s'enfonce")
    r = alea(6033)
    for i in range(7):
        v = (i + r.uniform(.1, .6)) / 7
        p.poser(dent(6040 + 2 * i, .66 - .03 * i, .7), a + v * (L - .03), .15 * float(e(v)), "les dents raclent le sol")
    p.x = atelier_(p.x, 6060, .13, 2.2)
    p.x = -p.x                                                            # à l'envers : ses crêtes ne s'ajoutent plus à celles des kills (rien ne s'entend)
    return p


# ============================================================ LE SHERIFF
def st_meca():
    """Le chien s'abat dans le bois, le barillet indexe ; à 0,120 le chien se réarme."""
    p = Piste(DUREES["ST_Tir_Meca"])
    p.poser(choc(4101, 1.10, .8, .9), 0, .90, "chien abattu")
    p.poser(frappe(MICARTA, .10, alea(4102), .00022, .35), 0, .55, "micarta")
    p.poser(tic(4103, .90, .3), .0050, .40, "index du barillet")
    p.poser(prise(4107, 1.15, .6, .25), INSTANTS["ST_Tir_Meca"]["p_lame"], .20, "la baïonnette retombe dans sa fente")
    p.poser(chien_arme(4105), INSTANTS["ST_Tir_Meca"]["arme"] - ARME, .74, "chien réarmé")
    p.x = atelier_(p.x, 4109)
    return p


def st_vide():
    """Un clic sec dans du bois ; la baïonnette frémit sur son axe pour rien."""
    p = Piste(DUREES["ST_Vide"])
    p.poser(tic(4201, .90, .35), 0, 1.0, "clic sec")
    p.poser(frappe(MICARTA, .10, alea(4202), .0004, .25, hauteur=1.1), .0003, .50, "chambre vide")
    t = INSTANTS["ST_Vide"]["lame"]
    for i, (dt, a) in enumerate(((0, .30), (.021, .21), (.044, .16), (.068, .12), (.094, .09), (.122, .065), (.152, .045), (.184, .03))):
        p.poser(tic(4203 + i, .84 + .025 * i, .1), t + dt, a, "la baïonnette frémit")
    p.poser(acier(4221, .20, .72, 2.6, .0006, .3), t, .10, "l'acier bourdonne")
    p.x = atelier_(p.x, 4209)
    return p


def st_recharge():
    """Loquet ; six douilles de laiton vieilli ; six cartouches poussées au pouce, un cran plus haut à chaque fois ; FERMÉ ; la baïonnette claque ; le chien."""
    I = INSTANTS["ST_Recharge"]
    p = Piste(DUREES["ST_Recharge"])
    p.poser(choc(4401, 1.06, .6, .9), I["loquet"], .46, "loquet")
    p.poser(toile(4402, .13, None, .9), I["loquet"] + .02, .05, "le barillet bascule")
    p.poser(prise(4403, 1.1, .8, .3), I["loquet"] + .145, .18, "butée du barillet")
    r = alea(4405)
    for i, t in enumerate(I["douilles"]):
        h = (1.0, 1.11, .93, 1.17, 1.05, .97)[i]
        y = Piste(.14)
        y.poser(frappe(LAITON, .12, r, .00014, .4, hauteur=h), 0, 1.0)
        y.poser(tic(4410 + i, h, .3), 0, .40)
        y.poser(frappe(LAITON, .07, r, .00016, .35, hauteur=1.05 * h, duree=.6), .027 + .005 * r.random(), .30)
        p.poser(norm(y.x), t, (.28, .23, .27, .22, .24, .20)[i], "douille")
    for i, t in enumerate(I["cartouches"]):                                 # elle glisse (laiton sur acier), puis « toc » au fond
        h = .90 + .045 * i
        y = Piste(.16)
        y.poser(frappe(MICARTA, .10, r, .00024, .35, hauteur=1.1 * h), .030, .80, "toc")
        y.poser(tic(4420 + i, .86 * h, .5), .030, .85)
        y.poser(frappe(LAITON, .09, r, .00016, .3, hauteur=.95 * h, duree=.7), .030, .50)
        y.poser(norm(o.bruit_mobile(r, .032, lambda s: 1300 * h + 16000 * s, .4) * np.linspace(.2, 1, N(.032)) ** 1.5), 0, .16)
        p.poser(norm(y.x), t - .030, .36 + .014 * i, "cartouche")
    p.poser(cale(4441, .92, 1.1, 1.1), I["FERME"], 1.0, "FERMÉ")
    p.poser(tic(4445, .9, .4), I["FERME"] + .011, .30, "l'arrêtoir")
    if "BAION" in I:
        t = I["BAION"]
        p.poser(tic(4447, 1.12, .1), t - .09, .20, "le ressort lâche")
        p.poser(ressort(4448, .05), t - .087, .06, "ressort")
        p.poser(air(4450, .12, .072, 700, 1500, 1300, .012, .5, .1), t - .09, .14, "elle part")
        p.poser(baionnette(4451, 1.0), t, .80, "la baïonnette")
        t = I["baion"]
        p.poser(air(4453, .085, .060, 600, 1300, 1000, .012, .5, .1), t - .062, .10, "elle se recouche")
        p.poser(baionnette(4455, .96, False), t, .56, "la baïonnette se recouche")
    p.poser(chien_arme(4461), I["chien"] - ARME, .50, "chien armé")
    p.x = atelier_(p.x, 4465, .08)
    return p


def corde(g, d, pic, f=420, grince=.4):
    """La corde passe : un souffle épais, et le chanvre qui grince (des fibres qui accrochent et lâchent)."""
    r = alea(g)
    n, t = N(d), T(d)
    forme = o.cloche(n, pic, .96 * pic, .30 * (d - pic))
    y = o.regler_forme(o.bruit_mobile(r, d, lambda s: f * (.7 + .8 * np.exp(-((s - pic) / (.35 * d)) ** 2)), .8), forme)
    x = (r.random(n) < 260 / SR) * r.exponential(1, n)
    z = norm(o.bande(o.convol(x, np.exp(-T(.012) / .0022) * np.sin(2 * np.pi * 760 * T(.012)))[:n], 420, 2300)) * forme
    return norm(y + grince * z)


def st_finisher():
    """ROPED IN. L'impact ; la corde fait quatre tours, de plus en plus serrés ; le noeud claque ; elle tourne comme une toupie ; pop ; les boucles vides retombent."""
    I = INSTANTS["ST_Finisher"]
    d = DUREES["ST_Finisher"]
    p = Piste(d)
    # (l'impact de la balle est dans ST_Kill, au même instant : ici il ne s'entend que la corde qui part, pour que les deux sons ne s'empilent pas)
    p.poser(tic(6101, .8, .1), 0, .10, "la corde part")
    for i, t in enumerate(I["s_tours"]):
        m = (.075, .052, .044, .038)[i]
        p.poser(corde(6110 + i, m + .05, m, 380 + 90 * i, .5), t - m, .25 + .04 * i, "un tour de corde")
    t = I["NOEUD"]                                                         # le noeud claque : un coup de corde tendue, sec, rond, du bois
    r = alea(6120)
    q = T(.16)
    p.poser(norm(np.sin(2 * np.pi * np.cumsum(190 + 260 * np.exp(-q / .007)) / SR) * np.exp(-q / .030) * (1 - np.exp(-q / .0005))), t, .66, "LE NOEUD : la corde se tend")
    p.poser(frappe(MICARTA, .14, r, .00022, .45, duree=1.2), t, .85, "LE NOEUD")
    p.poser(o.tic_bruit(r, 900, 5600, .0011, .02), t, .60, "LE NOEUD : le claquement")
    a, b = I["z_toupie"]                                                   # la toupie : elle part très vite et ralentit un peu ; la corde siffle grave en se déroulant
    L = b - a
    n = N(L)
    u = np.linspace(0, 1, n)
    cad = 17 - 5 * u
    ph = 2 * np.pi * np.cumsum(cad) / SR
    y = norm(o.bruit_mobile(alea(6131), L, lambda s: 520 * (1 + .9 * min(s / L, 1)), .75))
    p.poser(norm(y * (.20 + .80 * (.5 - .5 * np.cos(ph)) ** 1.2) * np.clip(u / .05, 0, 1) * (.55 + .45 * u) * np.clip((1 - u) / .04, 0, 1)), a, .46, "la toupie")
    f = 150 * 2 ** (1.1 * u)
    bz = sum(np.sin(h * 2 * np.pi * np.cumsum(f) / SR) / h for h in (1, 2, 3, 4, 5))
    p.poser(norm(bz * (.35 + .65 * (.5 - .5 * np.cos(ph))) * np.clip(u / .08, 0, 1) * np.clip((1 - u) / .05, 0, 1)), a, .20, "la toupie ronfle")
    p.poser(corde(6135, L, .5 * L, 640, .9), a, .16, "la corde se déroule")
    t = I["POP"]                                                           # pop : rond, creux, drôle
    q = T(.12)
    p.poser(norm(np.sin(2 * np.pi * np.cumsum(260 * (1 + 1.5 * np.clip(q / .028, 0, 1))) / SR) * np.exp(-q / .020) * (1 - np.exp(-q / .0005))), t, 1.0, "POP")
    p.poser(frappe(BOIS, .12, alea(6141), .0003, .3, hauteur=1.3), t, .55, "POP : le bouchon")
    p.poser(o.masse(190, 84, .022), t, .50, "POP : le poids")
    p.poser(terre(6143, .26, .030, 500, 3000, 8), t, .30, "POP : la poussière")
    for i, t in enumerate(I["boucles"]):                                   # les boucles vides tombent l'une sur l'autre : mou, mat, un peu de chanvre
        y = Piste(.16)
        y.poser(o.paume(alea(6150 + i), .12, .014, 110, 900), 0, 1.0)
        y.poser(corde(6155 + i, .13, .012, 620, 1.2), 0, .55)
        y.poser(frappe(BOIS, .10, alea(6160 + i), .0008, .2, hauteur=1.15 - .1 * i), 0, .45)
        p.poser(norm(y.x), t, (.36, .32, .28, .24)[i % 4], "une boucle tombe")
    p.x = atelier_(p.x, 6170, .12, 2.0)
    p.x = -p.x                                                            # à l'envers : ses crêtes ne s'ajoutent plus à celles des kills (rien ne s'entend)
    return p


SONS = {**{nom: (lambda nom=nom: geste(nom)) for nom in GESTES if nom.startswith("KT_")}, "KT_Swish_1": lambda: kt_swish(1), "KT_Swish_2": lambda: kt_swish(2),
        "KT_Prise": kt_prise, "KT_Tour": kt_tour, "KT_Dents": kt_dents, **{"KT_Kill_%d" % k: (lambda k=k: kt_kill(k)) for k in range(1, 6)}, "KT_Finisher": kt_finisher,
        "ST_Tir_Meca": st_meca, "ST_Vide": st_vide, **{nom: (lambda nom=nom: geste(nom)) for nom in GESTES if nom.startswith("ST_")}, "ST_Recharge": st_recharge,
        **{"ST_Kill_%d" % k: (lambda k=k: st_kill(k)) for k in range(1, 6)}, "ST_Finisher": st_finisher}

# ============================================================ NIVEAUX : les mêmes valeurs, rôle par rôle, que SWITCHBACK
# couteau : crête fixe, et `jeu` = ce qu'on veut entendre en jeu -> volume conseillé ; Sheriff : la sonie visée, et le volume de la table VOL du module
VOL_KILL = 0.85
VOL_SHERIFF = {"ST_Tir_Meca": 1.0, "ST_Vide": .60, "ST_Sortie": .95, "ST_Recharge": 1.0, "ST_Inspect": .95, "ST_Attente_A": .75, "ST_Attente_B": 1.0, **{"ST_Kill_%d" % k: 1.25 for k in range(1, 6)}, "ST_Finisher": .85}
_G = dict(crete=-1.5, pointes=3.5, queue=0.03, hi=9000, clair=3.0)
_S = lambda nom: ("m400", None, VOL_SHERIFF[nom])
NIVEAUX = {
    "KT_Sortie": dict(_G, jeu=("m100", -17.0)), "KT_Inspect": dict(_G, jeu=("m100", -18.5)), "KT_Coupe": dict(_G, jeu=("m100", -17.0)), "KT_Attente_A": dict(_G, jeu=("m100", -28.0)), "KT_Attente_B": dict(_G, jeu=("m100", -28.0)),
    "KT_Swish_1": dict(crete=-3.0, pointes=0, hi=11000, queue=0.06, jeu=("m100", -19.4)), "KT_Swish_2": dict(crete=-3.0, pointes=0, hi=11000, queue=0.06, jeu=("m100", -19.4)),
    "KT_Prise": dict(_G, jeu=("m100", -21.0)), "KT_Tour": dict(_G, jeu=("m100", -21.0)), "KT_Dents": dict(_G, jeu=("m100", -27.0)),
    **{"KT_Kill_%d" % k: dict(mesure="m400", valeur=(-19.5, -18.3, -17.3, -16.6, -16.0)[k - 1] - db(VOL_KILL), crete=-4.0 if k == 2 else -5.0, pointes=3.5, queue=0.10, clair=1.5, hi=9000, jeu=("m400", None, VOL_KILL)) for k in range(1, 6)},
    "KT_Finisher": dict(mesure="m400", valeur=-13.4, crete=-5.0, pointes=7.0, queue=0.14, pousse=9.0, hi=9000, jeu=("m400", None, 1.0)),
    "ST_Tir_Meca": dict(mesure="m100", valeur=-16.7, crete=-1.0, pointes=3.0),
    "ST_Vide": dict(mesure="m100", valeur=-18.1, crete=-1.5, pointes=4.0, queue=0.04),
    "ST_Sortie": dict(mesure="sonie", valeur=-19.4, crete=-1.0, pointes=3.0, pousse=6.0),
    "ST_Recharge": dict(mesure="sonie", valeur=-23.0, crete=-1.0, pointes=3.5),
    "ST_Inspect": dict(mesure="m100", valeur=-14.8, crete=-1.5, pointes=4.0),
    "ST_Attente_A": dict(mesure="m400", valeur=-17.0, crete=-2.0, pointes=4.0, pousse=6.0), "ST_Attente_B": dict(mesure="m400", valeur=-17.0, crete=-2.0, pointes=4.0, pousse=6.0),
    **{"ST_Kill_%d" % k: dict(mesure="m400" if k == 5 else "s400", valeur=(-13.9, -12.7, -11.8, -11.0, -10.2)[k - 1], crete=(-1.8, -1.6, -1.6, -3.1, -2.9)[k - 1], pointes=8.0, queue=0.12, pousse=9.0, clair=1.5, hi=9000) for k in range(1, 6)},
    "ST_Finisher": dict(mesure="m400", valeur=-13.4, crete=-4.5, pointes=7.0, queue=0.12, pousse=9.0, hi=9000),
}
for _n in VOL_SHERIFF:
    NIVEAUX[_n]["jeu"] = _S(_n)
DITS = {
    "KT_Sortie": "La main se retourne, la lame jaillit, CALE : elle est bloquée dans le poing.",
    "KT_Inspect": "Il bascule en prise inversée, CALE ; la main glisse, une lumière sur le fil ; un tour, CALE.",
    "KT_Attente_A": "La lame tourne dans la paume et se recale.", "KT_Attente_B": "Le pouce teste les dents, une par une.", "KT_Coupe": "La coupe après un coup : la lame jaillit, elle est bloquée dans le poing.",
    "KT_Swish_1": "Premier coup : lourd et rond, les dents du dos hachent l'air.", "KT_Swish_2": "L'estoc : plus grave, et le poing s'arrête sec.",
    "KT_Prise": "Isolé : la main se referme sur le manche.", "KT_Tour": "Isolé : un tour dans la paume, et la main se referme.", "KT_Dents": "Isolé : le pouce sur cinq dents.",
    "KT_Kill_1": "Un coup de marteau (ré), le biseau touche la meule.", "KT_Kill_2": "Une note plus haut (fa), la meule plus longtemps.", "KT_Kill_3": "Deux coups (ré, sol), la meule.",
    "KT_Kill_4": "Deux coups (fa, la), une longue gerbe.", "KT_Kill_5": "Trois coups (ré, la, ré), la meule d'un bout à l'autre du biseau, et la forge s'allume.",
    "KT_Finisher": "PLANTED : il tombe du ciel, se plante, pouf de poussière et de copeaux, la lame vibre, il s'enfonce.",
    "ST_Tir_Meca": "Le chien s'abat, le barillet indexe, la baïonnette retombe (très bas) ; le chien se réarme.", "ST_Vide": "Un clic sec, la baïonnette frémit pour rien.",
    "ST_Sortie": "La baïonnette claque ouverte, CALE, elle se recouche, le chien.", "ST_Recharge": "Loquet, six douilles, six cartouches, FERMÉ, la baïonnette claque et se recouche, le chien.",
    "ST_Inspect": "La baïonnette claque, une lumière sur le canon, une sur son fil, six crans du barillet, elle se recouche, CALE.",
    "ST_Attente_A": "Un tour autour de l'index, la baïonnette claque, CALE, elle se recouche.", "ST_Attente_B": "Quatre crans de cliquet, une lumière, la baïonnette se recouche.",
    "ST_Kill_1": "Un coup sourd (bois, acier, ré), la meule, la baïonnette se recouche : clac.", "ST_Kill_2": "Une note plus haut, la meule plus longtemps, clac.", "ST_Kill_3": "Deux coups, la meule, clac.", "ST_Kill_4": "Deux coups, une longue gerbe, clac.",
    "ST_Kill_5": "Trois coups, tout le biseau sur la meule, il rougit, la baïonnette claque.",
    "ST_Finisher": "ROPED IN : la corde part, quatre tours de corde, le noeud claque, la toupie, pop, les boucles vides retombent.",
}


def quand(x):
    return int(np.argmax(np.abs(x))) / SR


def somme(at, X, kill, fin, avant=()):
    """Crête (dBFS) du kill et du finisher ensemble, aux volumes conseillés et au réglage 0,8 du joueur ; la même avec `avant` (le kill commun) ; et après 0,12 s."""
    s = [X[k] * at.volume(k, X[k]) * o.REGLAGE for k in (kill, fin)]
    a, b = o.additionner(*s), o.additionner(*s, *avant)
    return db(np.abs(a).max()), db(np.abs(b).max()), db(np.abs(b[N(.12):]).max()), quand(b)


def fiches(at, X, C):
    L = commun.tableau(at, X, "blackthorn", LANCER)
    ks, ss = ["KT_Kill_%d" % k for k in range(1, 6)], ["ST_Kill_%d" % k for k in range(1, 6)]
    kc = o.lire(o.KILL_COMMUN) * o.KILL_VOLUME * o.REGLAGE
    if all(k in X for k in ks):
        L += ["## Couteau : la signature par-dessus le son de kill commun (volume %.2f pour les cinq, réglage 0,8)" % VOL_KILL, "", "| Rang | Sonie du kill commun (400 ms) | Sonie de la signature | Écart | Crête de la somme | Le dernier coup de marteau ressort de |", "|---|---|---|---|---|---|"]
        for k in range(1, 6):
            s = X[ks[k - 1]] * VOL_KILL * o.REGLAGE
            t, f = tuple_(INSTANTS[ks[k - 1]]["marteau"])[-1], hz(COUPS[k][-1])
            L.append("| %d | %.1f | %.1f | %.1f dB | %.1f | %.0f dB |" % (k, o.sonie_max(kc, .4), o.sonie_max(s, .4), o.sonie_max(s, .4) - o.sonie_max(kc, .4), db(np.abs(o.additionner(kc, s)).max()),
                     o.niveau(s, t, t + .06, .95 * f, 1.05 * f) - o.niveau(kc, t, t + .06, .95 * f, 1.05 * f)))
        L.append("")
    if all(k in X for k in ss):
        L += ["## Sheriff : la série de kills monte", "", "| | 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|"]
        for lib, fn in (("sonie des 400 premières ms", lambda x: "%.1f" % o.MESURES["s400"](x)), ("400 ms les plus fortes", lambda x: "%.1f" % o.sonie_max(x, .4)), ("énergie totale", lambda x: "%.1f" % o.energie_k(x)),
                        ("centre du spectre (Hz)", lambda x: "%d" % o.centre(x))):
            L.append("| %s | %s |" % (lib, " | ".join(fn(X[k]) for k in ss)))
        L.append("")
    if all(k in X for k in ks + ss + ["KT_Finisher", "ST_Finisher"]):
        L += ["## Kill et finisher ensemble, aux volumes conseillés (réglage 0,8) : crête en dBFS", "",
              "| Rang | `ST_Kill` + `ST_Finisher` | `KT_Kill` + `KT_Finisher` | les mêmes + le kill commun du couteau | dont après 0,12 s |", "|---|---|---|---|---|"]
        for k in range(1, 6):
            a = somme(at, X, ss[k - 1], "ST_Finisher")
            b = somme(at, X, ks[k - 1], "KT_Finisher", (kc,))
            L.append("| %d | %.1f (à %.3f s) | %.1f | %.1f (à %.3f s) | %.1f |" % (k, a[0], a[3], b[0], b[1], b[3], b[2]))
        L += ["", "Le kill commun du couteau (déjà dans le jeu, volume 1,5) fait %.1f dBFS de crête à lui tout seul, à 0,050 s." % db(np.abs(kc).max()), ""]
    return L + BRANCHER


LANCER = {"KT_Swish_1": "0,030 s du coup 1", "KT_Swish_2": "0,050 s du coup 2", "KT_Coupe": "0,340 s après le clic, par-dessus la fin de KT_Swish_1",
          **{n: "au contact (facultatif : aucun geste ne s'en sert)" for n in ("KT_Prise", "KT_Tour", "KT_Dents")},
          **{"KT_Kill_%d" % k: "0,000 s du kill, avec le son de kill commun" for k in range(1, 6)}, **{"ST_Kill_%d" % k: "0,000 s du kill" for k in range(1, 6)},
          "KT_Finisher": "0,000 s du finisher PLANTED", "ST_Finisher": "0,000 s du finisher ROPED IN", "ST_Tir_Meca": "0,000 s du tir", "ST_Vide": "0,000 s du clic à vide", "ST_Recharge": "0,000 s de la recharge"}
BRANCHER = """## Pour brancher

- **Un fichier par geste, lancé à 0,000 s** du geste, du kill ou du finisher ; seuls les deux souffles partent plus tard (tableau du haut).
- **Finishers** : `VOLUME` = 1.00 pour `KT_Finisher`, 0.85 pour `ST_Finisher` (les deux modules ont 1.15). Plus fort, la somme avec le kill dépasse 0 dB.
- **Attente B du Sheriff** : `attenteB` = 1.00 dans la table VOL (le module a 0.70) : ce sont quatre petits crans, ils se perdraient.
- **Kills du Sheriff** : le coup de la balle est DANS `ST_Kill_n`. `ST_Finisher` ne le refait pas : un finisher joué sans son kill commencerait presque en silence.
- **Étincelles de la série** (secondes après le kill). Couteau : elles peuvent partir tout de suite, le son de la meule finit avec elles (0,24 à 0,55 s) ; le marteau tombe à 0,140 (puis 0,195 dès le rang 3, et 0,270 au 5), la gerbe suit la zone « meule » de chaque rang. Sheriff : la meule part dès 0,015
  aux rangs 1 et 2, à 0,090 aux 3 et 4, à 0,160 au 5, et finit juste avant le clac de la baïonnette qui se recouche (0,20 / 0,24 / 0,29 / 0,35 / 0,42). Les instants exacts sont plus bas et dans contacts.json.
- **Tir** : `../tir/Tir_Blackthorn.wav`, avec `../tir/reglages_tir.json`. `ST_Tir_Meca` passe par-dessus, comme pour les autres Sheriffs.""".split("\n")
AT = o.Atelier(ICI, SONS, DUREES, INSTANTS, NIVEAUX, DITS, "Sons de BLACKTHORN (couteau KT_, Sheriff ST_) : `audio/skins_v3/blackthorn/blackthorn_sons.py`", fiches=fiches)

if __name__ == "__main__":
    AT.lancer(sys.argv[1:], os.path.abspath(__file__))
    if not [a for a in sys.argv[1:] if not a.startswith("--")]:        # tout a été refait : on note avec quels moments
        import json
        json.dump(commun.empreinte(sys.modules[__name__]), open(os.path.join(ICI, "moments_utilises.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
