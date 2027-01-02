# -*- coding: utf-8 -*-
"""
SIX SHOTS : tous les sons du bundle ANDROMEDA (MYTHIC) : le karambit de la galaxie (KA_) et son Sheriff (SA_). Un seul atelier.
100 % synthèse numpy, faits maison. Aucun enregistrement, aucun son repris d'un clip, d'une vidéo, d'un jeu ou d'un artiste, aucune mélodie.

  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B audio/skins_v2/andromeda/andromeda_sons.py [noms...]
      sans nom : tout (7 à la fois), puis SONS.md et contacts.json     [--couches] part de chaque couche
      [--sans-md] seulement .wav et .png                               [--md] seulement SONS.md et contacts.json

Écrit ici : <nom>.wav (mono, 44,1 kHz, 16 bits), <nom>.png, SONS.md, contacts.json. Outils : ../switchback/outils_v2.py.
POUR DÉPLACER UN MOMENT : changer GESTES (le couteau) ou INSTANTS (le reste) et relancer. Rien d'autre.

LES TIMBRES
  verre   = une note de verre à pied (1 / 2,32 / 4,25 / 6,63), chaque partiel avec son jumeau : elle scintille. Toutes les notes sont en mi bémol
            lydien (mi b, fa, sol, LA bécarre, si b, do, ré) : le la haut, c'est l'étoile ;
  chant   = le doigt mouillé sur le bord du verre : c'est le bruit des anneaux qui tournent. Pas de roulement, pas de cliquet : ils flottent ;
  or      = un anneau d'or qui se pose, mat et chaud (900 à 3 000 Hz, 35 ms) ;
  noyau   = le grand grave, très court (mi b 1 et 2), qui plonge ;
  ciel    = une réverbération immense mais douce : rien sous 500 Hz (les pas restent nets), elle fleurit en 30 ms, teintée de mi bémol lydien ;
  souffle = l'air, large et rond, jamais un chuintement.
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("outils_v2", os.path.join(os.path.dirname(ICI), "switchback", "outils_v2.py"))
o = importlib.util.module_from_spec(_s)
_s.loader.exec_module(o)
SR, N, T, db, lin, alea, norm, hz = o.SR, o.N, o.T, o.db, o.lin, o.alea, o.norm, o.hz
Piste, frappe = o.Piste, o.frappe

# ============================================================ LES INSTANTS (secondes depuis le début du fichier). Clés : s_ = sommet d'un souffle,
# z_ = zone (début, fin), p_ = posé sous plus fort que lui, silence = de vrais zéros, le reste = une attaque.
DOUILLES, CARTOUCHES = (0.360, 0.402, 0.449, 0.497, 0.551, 0.600), (0.80, 0.90, 1.00, 1.10, 1.20, 1.30)
PLAQUES = tuple(round(0.20 + 0.30 * (i / 13) ** 0.75, 3) for i in range(0, 13, 2))        # une plaque sur deux s'entend : la dernière est la boule
# LES GESTES DU COUTEAU : la liste de ce qui se passe, dans l'ordre. C'est ICI qu'on recopie blender/skins_v2/andromeda/gestes/contacts.json.
#   ("tour", début, fin, force)  le karambit tourne autour de l'index : l'anneau chante, l'air passe       ("lent", début, fin, force)  la même chose, sans élan
#   ("air", sommet, force)       la main se déplace
#   (pièce, instant, force)      cale (il s'arrête, ouvert), CALE (il se pose dans la paume), pose, or, planete, etoile        (force : 1 si on ne dit rien)
# Recopié le 2027-01-02 (version de 3 h 16).
GESTES = {
    "KA_Sortie": [("air", 0.05, 0.6), ("tour", 0.097, 0.392, 1.35), ("CALE", 0.51), ("etoile", 0.62)],
    "KA_Inspect": [("air", 0.243, 0.5), ("air", 0.76, 0.7), ("tour", 0.898, 1.852, 1.2), ("cale", 1.984), ("pose", 2.45), ("etoile", 2.55, 0.6), ("etoile", 2.85, 0.6), ("etoile", 3.15, 0.6), ("etoile", 3.45, 0.6), ("air", 4.096, 0.6), ("tour", 4.556, 5.444, 1.35), ("CALE", 5.848), ("etoile", 6.05)],
    "KA_Attente_A": [("planete", 0.55, 0.75), ("planete", 0.95, 0.9), ("planete", 1.5)],
    "KA_Attente_B": [("air", 0.4, 0.5), ("lent", 1.065, 1.953, 1.0), ("or", 2.357), ("etoile", 2.42, 3.1), ("etoile", 2.53, 2.85), ("etoile", 2.64, 2.6), ("etoile", 2.75, 2.35)],
}
VOISINES = ("Bb5", "D6", "F6", "A6")                              # plusieurs étoiles de suite : elles montent ; seule : si b 6


def instants_geste(liste):
    """La table des instants qui va avec (pour les mesures, SONS.md et contacts.json)."""
    d, n = {}, {}
    for e in liste:
        nom = {"tour": "z_tour", "lent": "z_tour", "air": "s_air"}.get(e[0], e[0])
        n[nom] = n.get(nom, 0) + 1
        seul = sum({"tour": "z_tour", "lent": "z_tour", "air": "s_air"}.get(x[0], x[0]) == nom for x in liste) == 1
        d[nom if seul else "%s%d" % (nom, n[nom])] = tuple(e[1:3]) if nom == "z_tour" else e[1]
    return d


INSTANTS = {
    **{nom: instants_geste(liste) for nom, liste in GESTES.items()},
    "KA_Swish_1": dict(s_sommet=0.045),
    "KA_Swish_2": dict(s_sommet=0.045),
    "KA_Tour": dict(z_tour=(0.02, 0.32), cale=0.38),
    "KA_Cale": dict(CALE=0.0),
    "KA_Etoile": dict(etoile=0.0),
    # ---- couteau : kills (le choc du son de kill commun est à 0,050 ; les notes partent juste après)
    "KA_Kill_1": dict(notes=(0.110,)),
    "KA_Kill_2": dict(notes=(0.110, 0.185)),
    "KA_Kill_3": dict(notes=(0.110, 0.180, 0.250)),
    "KA_Kill_4": dict(notes=(0.110, 0.175, 0.240, 0.305), constellation=(0.435, 0.48, 0.525, 0.57)),
    "KA_Kill_5": dict(notes=(0.110, 0.170, 0.230, 0.290, 0.350), z_tourne=(0.40, 1.15)),
    # EVENT HORIZON (calé sur docs/skins_v2/finishers/event_horizon/FinisherAndromeda.lua) : un point noir, la spirale qui accélère, avalée, la bille rote ;
    # presque rien ; l'anneau de lumière ; l'étoile qui reste scintille
    "KA_Finisher": dict(point=0.0, z_spirale=(0.10, 0.69), AVALEE=0.70, s_rot=0.835, ANNEAU=0.95, etoile=1.22),
    # MILKY WAY : une étoile sur son coeur, elle se lève, devient poussière d'étoiles, la galaxie s'ouvre et tourne, le noyau bat deux fois, tout se
    # replie en un trait qui monte ; l'étoile, tout en haut
    "KA_Finisher_Special": dict(germe=0.04, s_leve=0.35, z_poussiere=(0.55, 1.45), z_galaxie=(1.15, 2.58), NOYAU=(2.60, 2.76), REPLI=2.90, z_trait=(3.02, 3.31), etoile=3.32),
    # ---- Sheriff
    "SA_Tir": dict(COUP=0.0, etincelles=(0.290, 0.358, 0.430)),
    "SA_Tir_Meca": dict(chien=0.0, arme=0.120),
    "SA_Vide": dict(clic=0.0, p_verre=0.055),
    "SA_Sortie": dict(z_anneaux=(0.08, 0.38), CALE=0.40, chien=0.588),
    "SA_Recharge": dict(loquet=0.10, douilles=DOUILLES, planetes=CARTOUCHES, FERME=1.36, s_ciel=1.52, chien=1.80),
    "SA_Inspect": dict(leve=0.20, z_anneaux=(0.50, 1.30), cale1=1.32, etoiles=(1.60, 1.78, 1.94, 2.08), s_galaxie=2.35, planetes=(2.75, 2.82, 2.90, 2.99, 3.10, 3.24), s_tour=3.70, paume=3.95, CALE=4.25),
    "SA_Attente_A": dict(passes=(0.45, 1.00, 1.50), cale=1.95),
    "SA_Attente_B": dict(z_anneaux=(0.30, 1.35), or1=0.70, or2=1.38),
    "SA_Kill_1": dict(KILL=0.0),
    "SA_Kill_2": dict(KILL=0.0, note=0.075),
    "SA_Kill_3": dict(KILL=0.0, notes=(0.070, 0.140)),
    "SA_Kill_4": dict(KILL=0.0, notes=(0.065, 0.130, 0.195), constellation=(0.30, 0.35, 0.40, 0.45)),
    "SA_Kill_5": dict(KILL=0.0, notes=(0.060, 0.120, 0.180, 0.240), GALAXIE=0.330, z_tourne=(0.45, 1.60)),
    # CONSTELLATION : neuf étoiles, les traits d'or, le corps s'efface, elle salue (deux fois), elle file, une étoile de plus dans le ciel
    "SA_Finisher": dict(etoiles=(0.02, 0.08, 0.14, 0.19, 0.24, 0.285, 0.33, 0.37, 0.41), p_efface=0.53, visage=0.66, salut=(0.83, 1.03), z_monte=(1.27, 1.65), ETOILE=1.67),
    # NEW PLANET : quatorze plaques se referment (0,20 à 0,50) ; la croûte, la roche, les océans, l'herbe, les nuages ; la voilà, minuscule, au pôle ;
    # l'anneau d'or, ding ; la lune ; elle fait signe en partant ; une étoile
    "SA_Finisher_Special": dict(COUP=0.0, plaques=PLAQUES, BOULE=0.50, croute=(0.86, 0.98, 1.10), roche=(1.17, 1.25, 1.34), s_oceans=1.49, pousses=(1.66, 1.75, 1.84), s_nuages=2.02, pop=2.065, DING=2.30, lune=2.46,
                                salut=(2.72, 3.00), z_loin=(2.95, 3.56), ETOILE=3.58),
}
DUREES = {"KA_Sortie": 0.85, "KA_Inspect": 6.45, "KA_Attente_A": 2.30, "KA_Attente_B": 3.00, "KA_Swish_1": 0.46, "KA_Swish_2": 0.46, "KA_Tour": 0.65, "KA_Cale": 0.40, "KA_Etoile": 0.50,
          "KA_Kill_1": 0.75, "KA_Kill_2": 0.85, "KA_Kill_3": 0.95, "KA_Kill_4": 1.10, "KA_Kill_5": 1.35, "KA_Finisher": 1.70, "KA_Finisher_Special": 3.80,
          "SA_Tir": 1.00, "SA_Tir_Meca": 0.20, "SA_Vide": 0.32, "SA_Sortie": 0.85, "SA_Recharge": 2.00, "SA_Inspect": 4.80, "SA_Attente_A": 2.40, "SA_Attente_B": 2.00,
          "SA_Kill_1": 0.80, "SA_Kill_2": 0.90, "SA_Kill_3": 1.10, "SA_Kill_4": 1.40, "SA_Kill_5": 2.20, "SA_Finisher": 2.10, "SA_Finisher_Special": 4.10}        # (le jeu laisse 0,5 s de plus que l'image : l'étoile a le temps de s'éteindre)

# ============================================================ LA MATIÈRE : (fréquence Hz, constante de temps s, poids)
OR = [(932, .027, .70), (1402, .025, 1.00), (2150, .018, .72), (3020, .012, .48), (4120, .008, .28)] + o.nuee_modes(401, 8, 800, 4200, .009, .14)        # l'anneau d'or : mat, chaud
SATIN = [(352, .013, .80), (563, .012, 1.00), (871, .010, .88), (1340, .0072, .55), (2060, .0045, .30), (3100, .0028, .15)] + o.nuee_modes(402, 8, 500, 3600, .004, .20)   # laque noire, pleine
ACIER = [(2390, .0066, .85), (3310, .0054, 1.00), (4480, .0038, .62), (5900, .0024, .28)] + o.nuee_modes(403, 8, 1900, 6400, .003, .22)
LAITON = [(1510, .016, .70), (2330, .0135, 1.00), (3190, .0095, .55), (4460, .006, .25)]
ROCHE = [(190, .010, .8), (310, .009, 1.0), (520, .007, .9), (860, .005, .6), (1450, .003, .35)]
SERIE = {1: ("Eb5",), 2: ("Eb5", "Bb5"), 3: ("Eb5", "Bb5", "F6"), 4: ("Eb5", "G5", "Bb5", "F6"), 5: ("Eb5", "Bb5", "F6", "A6", "D7")}                 # des quintes empilées : le noyau, les bras, le ciel
PLANETES = ("Eb5", "F5", "G5", "A5", "Bb5", "D6")                                                                                                          # une chambre, une planète, une note


# ============================================================ LE VERRE
VERRE = ((1.0, .24, 1.0), (2.32, .090, .38), (4.25, .034, .20), (6.63, .014, .09))      # un verre à pied : 1 / 2,32 / 4,25 / 6,63


def verre(f, d, r, tenue=1.0, doux=0.0, tic=0.25, clair=1.0, fmax=7500):
    """Une note de verre : partiels d'un verre à pied, chacun avec son jumeau désaccordé (il scintille). doux : montée en secondes (0 = touché net : les deux
    tiers de la note s'éteignent tout de suite, il reste un fil ; sans ça, dix notes font une nappe)."""
    t = T(d)
    k = (f / 900.0) ** -0.4
    y = np.zeros_like(t)
    for i, (h, tau, a) in enumerate(VERRE):
        if f * h > fmax:
            continue
        for e, b in ((0.0, 1.0), (r.uniform(.0016, .0030) * r.choice([-1, 1]), 0.6)):
            y += a * b * (clair if i else 1) * np.sin(2 * np.pi * f * h * (1 + e) * t + r.uniform(0, 1.0)) * (np.exp(-t / (tau * tenue * k)) if doux > .01 else .62 * np.exp(-t / (.11 * tau * max(tenue, .6) * k)) + .38 * np.exp(-t / (tau * tenue * k)))
    y *= np.sin(0.5 * np.pi * np.clip(t / doux, 0, 1)) ** 2 if doux else 1 - np.exp(-t / .0006)
    if tic:
        y = norm(y) + tic * (o.tic_bruit(r, 2200, 7600, .0007, d) + .7 * frappe(ACIER[:4], d, r, .00007, .4, hauteur=1.15, duree=.6))
    return norm(y)


def glisse_verre(g, d, f0, f1, duree, grain=0.6, chute=0.045):
    """Le « laser de verre » : rien d'un « piou ». Une poignée d'éclats, chacun un peu plus bas que le précédent, sur un fil de verre désaccordé qui tombe avec eux."""
    r = alea(g)
    t = T(d)
    u = np.clip(t / duree, 0, 1) ** 0.85
    f = f0 * (f1 / f0) ** u
    fil = np.zeros_like(t)
    for h, a in ((1.0, 1.0), (1.018, .7), (1.52, .45), (2.32, .38), (2.37, .22)):
        fm = 1 + 0.012 * o.lisse(r.standard_normal(len(t)), .0012) / 0.13
        fil += a * np.sin(2 * np.pi * np.cumsum(f * h * np.clip(fm, .9, 1.1)) / SR + r.uniform(0, 6.28)) * (f * h < 7500)
    env = (1 - np.exp(-t / .0008)) * np.exp(-t / chute)
    p = Piste(d)
    p.poser(norm(fil * env), 0, 1 - grain, "fil")
    s = 0.0
    q = Piste(d)
    while s < duree * 1.15:
        fi = f0 * (f1 / f0) ** (min(s / duree, 1) ** 0.85) * r.uniform(0.94, 1.06) * r.choice([1, 1, 1.52, 2.32])
        if fi < 7000:
            q.poser(frappe([(fi, .0075, 1), (fi * 2.32, .004, .4)], 0.05, r, .00008, 0.25), s, np.exp(-s / (1.4 * chute)) * r.uniform(.6, 1))
        s += r.uniform(.0022, .0048)
    p.poser(norm(q.x), 0, grain, "éclats")
    return norm(p.x)


CIEL_NOTES = [hz(n) for n in ("Eb5", "G5", "A5", "Bb5", "D6", "F6")]


def ciel(g, duree=0.9, tau=0.24, part=0.35, att=0.030):
    """Le ciel d'ANDROMEDA : il ne renvoie rien sous 500 Hz, il fleurit en 30 ms et il est teinté de mi bémol lydien."""
    return o.lieu(alea(g), duree, [(540, 1200, tau, 1.0), (1200, 2600, .72 * tau, .80), (2600, 5200, .42 * tau, .42)], att, .010, CIEL_NOTES, 1.1 * tau, part)


def sous_le_ciel(x, g, envoi=0.16, duree=0.9, tau=0.20, part=0.35):
    return o.dans(x, ciel(g, duree, tau, part), envoi) if envoi else x


def chant(g, d, notes, prof, rugueux=0.30, souffle=0.30, clair=0.30):
    """Le doigt mouillé sur le bord d'un verre : l'anneau tourne. notes : [(u, note)] (u de 0 à 1) : la hauteur glisse de l'une à l'autre, et suit la vitesse.
    Le son accroche un peu (rugueux), il respire (souffle) : sans ça c'est un sifflet."""
    r = alea(g)
    n, t = N(d), T(d)
    u = t / d
    lf = np.interp(u, [a for a, _ in notes], [np.log2(hz(b)) for _, b in notes])
    lf = o.lisse(np.pad(lf, N(.03), mode="edge"), .05)[N(.03):N(.03) + n]
    f = 2 ** lf * (1 + .0035 * o.lisse(r.standard_normal(n), .012) * np.sqrt(N(.012)))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) + .55 * np.sin(1.0032 * ph + 1) + clair * np.sin(2 * ph + .5) + .7 * clair * np.sin(2.32 * ph) + .35 * clair * np.sin(3.01 * ph)
    accroche = np.maximum(o.lisse(r.standard_normal(n), .006) * np.sqrt(N(.006)) * .6 + 1, 0)
    y = norm(y) * (1 - rugueux + rugueux * accroche)
    b = o.bruit_mobile(r, d, lambda s: 2.1 * 2 ** lf[min(max(N(s), 0), n - 1)], 0.35, 0.2)
    e = np.maximum(prof(u), 0)
    return norm((y + souffle * b / 3) * e)


def vole(u, montee=0.35, chute=0.12):
    """Le profil d'un tour lancé : il enfle avec la vitesse, et s'arrête net (la main le rattrape)."""
    return np.sin(0.5 * np.pi * np.clip(u / montee, 0, 1)) ** 2 * np.clip((1 - u) / chute, 0, 1) ** 0.5 * (0.55 + 0.45 * u)


def souffle(g, d, pic, f0, f1, f2, chute=None, largeur=0.95):
    """L'air, large et rond."""
    r = alea(g)
    n = N(d)

    def c(t):
        u, k = min(max(t / d, 0), 1), pic / d
        return f0 * (f1 / f0) ** (u / k) if u < k else f1 * (f2 / f1) ** ((u - k) / (1 - k))
    y = o.regler_forme(o.bruit_mobile(r, d, c, largeur), o.cloche(n, pic, 0.98 * pic, chute or (d - pic) * 0.32))
    return y * np.clip((n - np.arange(n)) / N(min(0.05, d * 0.25)), 0, 1)


def noyau(g, d=0.5, f0=116, f1=38.9, tau=0.09, chaleur=0.6, glisse=0.07):
    """Le grand grave : il plonge, court. chaleur : ce qu'un téléphone peut rendre."""
    r = alea(g)
    p = Piste(d)
    p.poser(o.plongeon(f0, f1, glisse, tau, d, chaleur, .0015), 0, 1.0)
    p.poser(norm(o.causal(r.standard_normal(N(d)), 90, 420) * np.exp(-T(d) / .030) * (1 - np.exp(-T(d) / .0012))), 0, 0.22)
    return norm(p.x)


def poussiere(g, d, n, densite, notes, tenue=0.22, amp=None, haut=1.0):
    """De la poussière d'étoiles : n grains de verre tirés selon densite(u), chacun sur une note de la gamme."""
    r = alea(g)
    p = Piste(d)
    U = np.linspace(0, 1, 400)
    c = np.cumsum(np.maximum(densite(U), 0))
    c /= c[-1]
    for i in range(n):
        u = float(np.interp((i + r.uniform(0, 1)) / n, c, U))
        f = hz(notes[int(r.integers(len(notes)))]) * haut
        y = verre(f, 0.22, r, tenue * r.uniform(.6, 1.3), tic=.12, clair=.8)
        p.poser(y, u * (d - .08), r.uniform(.3, 1.0) * (amp(u) if amp else 1))
    return norm(p.x)


def filante(g, d, f0, f1, prof, notes=("Bb5", "D6", "F6", "A6", "Bb6", "D7"), eclats=14):
    """Un trait de lumière : un fil de souffle accordé qui file de f0 à f1, et les éclats qu'il laisse."""
    r = alea(g)
    n = N(d)
    u = np.linspace(0, 1, n)
    y = o.bruit_mobile(r, d, lambda s: f0 * (f1 / f0) ** min(max(s / d, 0), 1), 0.10, 0.08) + 0.7 * o.bruit_mobile(r, d, lambda s: 1.5 * f0 * (f1 / f0) ** min(max(s / d, 0), 1), 0.10, 0.08)
    f = f0 * (f1 / f0) ** u
    ph = 2 * np.pi * np.cumsum(f) / SR
    fil = (np.sin(ph) + .6 * np.sin(1.004 * ph) + .3 * np.sin(1.5 * ph)) * (1 + .5 * o.lisse(r.standard_normal(n), .005) * np.sqrt(N(.005)))
    z = (norm(y) + 0.45 * norm(fil)) * np.maximum(prof(u), 0)
    p = Piste(d)
    p.poser(norm(z), 0, 1.0)
    for i in range(eclats):
        v = (i + r.uniform(0, .9)) / eclats
        fv = f0 * (f1 / f0) ** v
        nm = min(notes, key=lambda q: abs(np.log2(hz(q) / fv)))
        p.poser(verre(hz(nm), .2, r, .25, tic=.1), v * d, .35 * float(np.maximum(prof(np.array([v])), 0)[0]) * r.uniform(.5, 1))
    return norm(p.x)


# ============================================================ L'OR, LA LAQUE, L'ACIER
def or_(g, h=1.0, tenue=1.0, doux=.00030):
    """Un anneau d'or se pose : mat, chaud, avec un rien de verre derrière."""
    r = alea(g)
    p = Piste(0.26)
    p.poser(frappe(OR, 0.24, r, doux, 0.25, hauteur=h, duree=tenue), 0, 1.0, "or")
    p.poser(frappe(SATIN, 0.10, r, doux, 0.25, hauteur=1.2 * h), 0, 0.40, "laque")
    p.poser(o.tic_bruit(r, 1500, 5200, .0004), 0, 0.34, "pointe")
    return o.tasser(p.x, 3)


def meca(g, h=1.0, poids=0.5, clair=1.0):
    """Une pièce du mécanisme : acier sur laque, un filet d'or."""
    r = alea(g)
    p = Piste(0.12)
    p.poser(frappe(ACIER, 0.07, r, .00010, 0.45, hauteur=h), 0, 0.80 * clair, "acier")
    p.poser(frappe(SATIN, 0.11, r, .00022, 0.35, hauteur=1.1 * h), 0, 0.85, "laque")
    p.poser(frappe(OR, 0.12, r, .00025, 0.25, hauteur=1.1 * h, duree=.5), 0.0002, 0.30, "or")
    p.poser(o.tic_bruit(r, 1700, 6500, .00032), 0, 0.30 * clair, "pointe")
    p.poser(o.masse(214 * h, 118 * h, .011), 0, 0.42 * poids, "masse")
    return o.tasser(p.x, 4)


def cale(g, h=1.0, grave=0.42, verre_=0.15, or__=0.46, clair=1.0):
    """LA signature : l'arme se cale. Un coup de laque plein, l'anneau d'or par-dessus, le grand grave dessous, et le verre qui répond (mi b, si b)."""
    r = alea(g)
    d = 0.55
    p = Piste(d)
    p.poser(frappe(SATIN, 0.16, r, .00020, 0.42, hauteur=h, duree=.95), 0, 1.0, "laque")
    p.poser(frappe(ACIER, 0.08, r, .00010, 0.5, hauteur=h), 0, 0.80 * clair, "acier")
    p.poser(o.tic_bruit(r, 1500, 7600, .00045), 0, 0.50 * clair, "pointe")
    p.poser(or_(g + 1, h, .9), 0.0026, or__, "or")
    p.poser(o.plongeon(154 * h, 58 * h, .036, .030, 0.24, .6, .0006), 0, grave, "grave")
    for i, (nm, a) in enumerate((("Eb5", 1.0), ("Bb5", .7), ("F6", .35))):
        p.poser(verre(hz(nm), d - .01, r, .75, 0.004, 0), 0.003 + 0.005 * i, verre_ * a, "verre")
    return o.tasser(p.x, 3)


def paume(g):
    r = alea(g)
    p = Piste(0.13)
    p.poser(o.paume(r, 0.11, .012, 120, 820), 0, 1.0, "chair")
    p.poser(o.masse(160, 104, .014), 0, 0.5, "masse")
    p.poser(frappe(SATIN[:4], 0.08, r, .0006, 0.15), 0.0005, 0.25, "laque")
    return norm(p.x)


ARME = 0.026


def chien_arme(g, h=1.0):
    """Un cran, puis le plein cran 26 ms après (le coup principal : poser à t - ARME)."""
    p = Piste(0.16)
    p.poser(meca(g, 1.25 * h, .1, .8), 0, 0.28, "premier cran")
    p.poser(meca(g + 1, 1.0 * h, .9, 1.1), ARME, 1.0, "plein cran")
    return norm(p.x)


def tourne(x, c0, c1, creux=0.55, doppler=0.004):
    """Le son tourne sur lui-même (de c0 à c1 tours par seconde) : il passe devant, il passe derrière, et sa hauteur suit à peine."""
    t = np.arange(len(x)) / SR
    d = len(x) / SR
    ph = 2 * np.pi * (c0 * t + 0.5 * (c1 - c0) * t ** 2 / d)
    ret = doppler / (2 * np.pi * max(c0, 1)) * (1 - np.cos(ph))
    y = np.interp(t - ret, t, x)
    return y * (1 - creux * (0.5 - 0.5 * np.cos(ph)))


G_CHANT, G_AIR, G_PAUME, G_ETOILE = 0.13, 0.13, 0.24, 0.20       # niveaux dans un même fichier (1 = la cale)
ETOILES = ("Bb6", "G6", "D7", "F6", "A6", "Eb7", "D6", "Bb5", "G5")


# ============================================================ LE COUTEAU : gestes
def tour(p, a, b, g, k=1.0, notes=((0, "Eb5"), (.45, "Bb5"), (.85, "D6"), (1, "C6")), air=1.0):
    """Un tour complet autour de l'anneau : le bord du verre chante, l'air passe une fois par tour, et l'or accroche à peine à chaque demi-tour."""
    d = b - a
    p.poser(chant(g, d, notes, vole), a, G_CHANT * k, "l'anneau chante")
    p.poser(souffle(g + 1, d + .02, .62 * d, 480, 1250, 700, .22 * d), a, G_AIR * air * k, "l'air du tour")


def ka_geste(nom):
    """Un geste du couteau, d'après sa liste."""
    p = Piste(DUREES[nom])
    g, L = 100 + 100 * list(GESTES).index(nom), GESTES[nom]
    et = [e[1] for e in L if e[0] == "etoile"]
    for i, e in enumerate(L):
        q = g + 4 * i
        k = e[-1] if len(e) > (3 if e[0] in ("tour", "lent") else 2) else 1.0
        if e[0] == "tour":
            tour(p, e[1], e[2], q, k)
        elif e[0] == "lent":
            p.poser(chant(q, e[2] - e[1], ((0, "Eb5"), (.6, "G5"), (1, "F5")), lambda u: np.sin(np.pi * u) ** 1.2), e[1], .30 * k, "l'anneau chante")
        elif e[0] == "air":
            m = min(.30, e[1])                                              # il n'a pas toujours le temps de monter
            p.poser(souffle(q, .4 + m, m, 430, 820, 460), e[1] - m, G_AIR * k, "la main bouge")
        elif e[0] == "cale":
            p.poser(cale(q, 1.05, .35, .14), e[1], .70 * k, "il s'arrête, ouvert")
        elif e[0] == "CALE":
            p.poser(cale(q), e[1], k, "CALE")
            p.poser(paume(q + 3), e[1] + .002, .28 * k, "paume")
        elif e[0] == "pose":
            p.poser(paume(q), e[1], .12 * k, "pose")
        elif e[0] == "or":
            p.poser(or_(q, .95), e[1], .9 * k, "l'or se pose")
        elif e[0] == "planete":
            j = [x[1] for x in L if x[0] == "planete"].index(e[1])
            p.poser(passe(q, ("Bb5", "D6", "F6")[j % 3]), e[1], k, "la planète passe")
        elif e[0] == "etoile":
            groupe = [t for t in et if any(abs(t - u) < .5 for u in et if u != t)]
            nm = VOISINES[groupe.index(e[1]) % 4] if e[1] in groupe else "Bb6"
            p.poser(verre(hz(nm), .35, alea(q), .45, tic=.5 if e[1] in groupe else .35), e[1], G_ETOILE * k, "étoile " + nm)
    p.x = sous_le_ciel(p.x, g + 99, .11, .75, .15)
    return p


def respire(g, d, notes=("Eb5", "Bb5", "D6", "F6"), att=0.35, tourne_=(0.7, 0.9)):
    """La galaxie du plat de la lame : un accord de verre sans attaque, très bas, qui tourne sur lui-même. Jamais une nappe : il s'éteint tout de suite."""
    r = alea(g)
    y = np.zeros(N(d))
    for i, nm in enumerate(notes):
        k = .05 * i
        z = verre(hz(nm), d - k, r, 3.0, att, 0, .6)
        y[N(k):N(k) + len(z)] += z[:len(y) - N(k)] * (1, .8, .5, .4, .3, .3)[i]
    return norm(tourne(y, *tourne_, .45) * np.sin(np.pi * np.clip(np.linspace(0, 1, len(y)), 0, 1)) ** .8)


def passe(g, nm, k=1.0):
    """La planète passe devant l'oeil : une note qui enfle en 60 ms, brille, et s'éloigne un cheveu plus bas."""
    r = alea(g)
    d = .42
    t = T(d)
    f = hz(nm) * (1 + .006 * np.tanh((.08 - t) / .05))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = (np.sin(ph) + .6 * np.sin(1.0025 * ph + .7) + .3 * np.sin(2.32 * ph) * np.exp(-t / .08)) * np.sin(.5 * np.pi * np.clip(t / .012, 0, 1)) ** 2 * np.exp(-np.maximum(t - .03, 0) / .060)
    p = Piste(d)
    z = (np.sin(1.4983 * ph) + .6 * np.sin(1.5021 * ph + .7)) * np.sin(.5 * np.pi * np.clip(t / .016, 0, 1)) ** 2 * np.exp(-np.maximum(t - .03, 0) / .062)
    p.poser(norm(y), 0, .74 * k, "la planète")
    p.poser(norm(z), 0, .58 * k, "sa quinte")
    p.poser(or_(g + 1, 1.35, .7), .004, .46 * k, "or")
    p.poser(souffle(g + 2, .26, .06, 900, 1700, 800, .05), 0, .24 * k, "elle fend l'air")
    return norm(p.x) * k


def ka_swish(v):
    """Le coup fend l'air : le corps du swish du Classic, puis un souffle plus large et un fil de verre qui descend, très loin derrière."""
    nom = "KA_Swish_%d" % v
    d, s = DUREES[nom], INSTANTS[nom]["s_sommet"]
    r = alea(400 + 10 * v)
    n = N(d)
    fc = (720, 660)[v - 1]
    p = Piste(d)
    forme = o.cloche(n, s, s * .97, (.030, .033)[v - 1])
    corps = o.bruit_mobile(r, d, lambda t: fc * (.60 + .40 * min(max(t / s, 0), 1)) * max(.5, np.exp(-max(t - s, 0) / .17)), .55, .24)
    p.poser(o.regler_forme(corps, forme), 0, 1.0, "corps")
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), 4300, 9500, .4), o.cloche(n, s * .95, s * .9, .024)), 0, (.42, .27)[v - 1], "voile")
    p.poser(souffle(405 + 10 * v, .36, .09, 520, 900, 480, .09), s - .02, .13, "l'air se referme")
    p.poser(filante(407 + 10 * v, .30, (2300, 2000)[v - 1], (930, 830)[v - 1], lambda u: np.sin(np.pi * np.clip(u, 0, 1) ** .6) ** 1.3, eclats=7), s + .010, .105, "un fil de verre")
    return p


def ka_tour():
    I = INSTANTS["KA_Tour"]
    p = Piste(DUREES["KA_Tour"])
    tour(p, *I["z_tour"], 501, 2.0)
    p.poser(cale(503, 1.08, .3, .24), I["cale"], .9, "cale")
    p.x = sous_le_ciel(p.x, 505, .15)
    return p


def ka_cale():
    p = Piste(DUREES["KA_Cale"])
    p.poser(cale(511), 0, 1.0, "CALE")
    p.x = sous_le_ciel(p.x, 513, .15)
    return p


def ka_etoile():
    p = Piste(DUREES["KA_Etoile"])
    p.poser(verre(hz("Bb6"), .48, alea(521), .7, tic=.35), 0, 1.0, "étoile")
    p.poser(verre(hz("F7"), .3, alea(522), .5, tic=0), .003, .46, "sa quinte")
    p.x = sous_le_ciel(p.x, 523, .25)
    return p


# ============================================================ LES KILLS
def montee(p, ts, k, g, base=1.0, d=None):
    """La série : le noyau s'allume, puis les bras, puis le ciel. Des quintes empilées, chaque note plus haute, touchée net ; seule la dernière tient.
    Rien ne dure sous 500 Hz : c'est là que sont les pas."""
    d = d or len(p.x) / SR
    for i, (t, nm) in enumerate(zip(ts, SERIE[k])):
        der = i == len(ts) - 1
        r = alea(g + i)
        L = min(d - t, .95) if der else min(d - t, .30)
        p.poser(verre(hz(nm), L, r, 1.15 if der else .42, tic=.75), t, base * (1.0 if der else .84), "note " + nm)
        p.poser(verre(hz(nm) / 2, min(L, .30), r, .28, .004, 0, .6), t, base * .24, "son octave")
        if der:                                                            # jamais une note seule (elle ferait « bip ») : sa quinte et sa neuvième, plus bas
            p.poser(verre(hz(nm) * 1.4983, L, r, .95, .003, 0), t, base * (.50 if k < 5 else .25), "sa quinte")
            if k < 3:
                p.poser(verre(hz(nm) * 2.2449, L, r, .70, .003, 0), t + .004, base * .34, "sa neuvième")
        p.poser(or_(g + 10 + i, max(hz(nm) / 760, .8), .5), t, base * .30, "or")
        p.poser(souffle(g + 20 + i, .14, .010, 1300, 2200, 1100, .026), t - .008, base * .15, "l'étoile s'allume")


def ka_kill(k):
    """Rang 1 : le noyau. 2 et 3 : les bras. 4 : la constellation du manche. 5 : tout tourne."""
    nom = "KA_Kill_%d" % k
    I, d = INSTANTS[nom], DUREES[nom]
    g = 600 + 40 * k
    p = Piste(d)
    montee(p, I["notes"], k, g)
    p.poser(verre(hz("Eb4"), .5, alea(g + 31), .40, .004, 0, .8), .110, .22 + .03 * k, "le noyau")
    if k == 4:
        for i, t in enumerate(I["constellation"]):
            p.poser(verre(hz(("A6", "D7", "Bb6", "F7")[i]), .26, alea(g + 32 + i), .35, tic=1.0), t, (1.0, .80, .72, .66)[i], "constellation")
    if k == 5:
        a, b = I["z_tourne"]
        p.poser(tourne(accord(g + 33, d - a, ("Eb5", "Bb5", "D6", "F6", "A6"), .05), 4.5, 8.0, .80, .010), a, .46, "tout tourne")
        p.poser(poussiere(g + 35, .7, 16, lambda u: 1 - .7 * u, ("Bb6", "D7", "F7", "A6")), a, .14, "poussière")
    p.x = sous_le_ciel(p.x, g + 37, .12 + .015 * k, 1.0, .19)
    return p


def accord(g, d, notes, att=0.02, tenue=1.5):
    r = alea(g)
    y = np.zeros(N(d))
    for i, nm in enumerate(notes):
        y += verre(hz(nm), d, r, tenue, att + .012 * i, 0, .7) / (1 + .35 * i)
    return norm(y)


# ============================================================ LE COUTEAU : finishers
def spirale(g, d, c0, c1, f0, f1, largeur=.7):
    """Ce qui tombe dans le trou tourne de plus en plus vite (de c0 à c1 tours par seconde), de plus en plus bas, de plus en plus près."""
    r = alea(g)
    n = N(d)
    u = np.linspace(0, 1, n)
    y = o.bruit_mobile(r, d, lambda s: f0 * (f1 / f0) ** min(max(s / d, 0), 1) * (1 + .25 * np.sin(2 * np.pi * (c0 * s + (c1 - c0) * s * s / (2 * d)))), largeur)
    ph = 2 * np.pi * (c0 * u * d + (c1 - c0) * (u * d) ** 2 / (2 * d))
    return norm(y * (.22 + .78 * (.5 - .5 * np.cos(ph)) ** 1.3) * u ** 1.1 * np.clip((1 - u) / .03, 0, 1))


def ka_finisher():
    """EVENT HORIZON."""
    I = INSTANTS["KA_Finisher"]
    d = DUREES["KA_Finisher"]
    p = Piste(d)
    p.poser(verre(hz("Eb5"), .35, alea(701), .45, tic=.8), 0, .40, "un point noir s'ouvre")
    p.poser(noyau(702, .4, 96, 41, .09), 0, .40, "le noyau")
    a, b = I["z_spirale"]
    L = b - a
    p.poser(spirale(703, L, 3.2, 15, 2100, 420), a, .58, "la spirale")
    p.poser(tourne(chant(705, L, ((0, "D6"), (.4, "Bb5"), (.75, "G5"), (1, "Eb5")), lambda u: u ** 1.2 * np.clip((1 - u) / .03, 0, 1), .45, .4), 3.2, 15, .7), a, .30, "elle s'étire")
    n = N(L)
    u = np.linspace(0, 1, n)
    f = 44 + 34 * u ** 2
    p.poser(np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * u ** 1.6 * np.clip((1 - u) / .03, 0, 1), a, .22, "le disque gronde, doux")
    t = I["AVALEE"]                                                        # « gloup » : rond, drôle, pas un choc
    q = T(.16)
    fg = 330 * (72 / 330) ** np.clip(q / .060, 0, 1) * (1 + .5 * np.exp(-((q - .085) / .018) ** 2))
    p.poser(norm(np.sin(2 * np.pi * np.cumsum(fg) / SR) * np.exp(-q / .034) * (1 - np.exp(-q / .0012))), t, .95, "avalée")
    q = T(.09)                                                             # et la bille rote, toute petite
    fr = 128 * (1 + .55 * np.clip(q / .045, 0, 1))
    y = np.sign(np.sin(2 * np.pi * np.cumsum(fr) / SR)) * (.5 + .5 * np.sin(2 * np.pi * 31 * q)) * np.sin(np.pi * np.clip(q / .075, 0, 1)) ** .5
    p.poser(norm(o.bande(y, 180, 1100)), I["s_rot"] - .038, .46, "la bille rote")
    p.poser(or_(711, .8, .5), t, .22, "avalée")
    c = I["ANNEAU"]
    p.poser(o.bande(souffle(713, .10, .090, 900, 3000, 3000, .005), 500, None), c - .096, .20, "la bille se referme")
    p.poser(noyau(715, .5, 138, 40, .085, .9), c, 1.05, "L'ANNEAU : le grave")
    p.poser(cale(717, 1.10, .25, .20, .8, 1.5), c, 1.0, "L'ANNEAU : l'or")
    p.poser(accord(719, d - c, ("Eb5", "Bb5", "F6", "A6", "D7"), .003, .8), c, .46, "L'ANNEAU : le verre")
    p.poser(souffle(721, .55, .05, 700, 2300, 900, .11, 1.1), c - .01, .46, "il file à plat")
    p.poser(filante(723, .40, 1500, 3400, lambda v: np.sin(np.pi * np.clip(v, 0, 1) ** .5) ** 1.2, eclats=10), c + .02, .16, "la lumière file")
    e = I["etoile"]
    p.poser(tourne(verre(hz("Bb6"), d - e, alea(725), 1.2, tic=.9), 7, 9, .45), e, .48, "une petite étoile reste")
    p.poser(verre(hz("F7"), d - e, alea(726), .6, tic=0), e + .008, .08, "son éclat")
    p.x = sous_le_ciel(p.x, 727, .15, 1.0, .20)
    x = p.x                                                                 # après « gloup », presque le silence jusqu'à l'anneau
    i0, i1 = N(I["s_rot"] + .035), N(c - .06)
    if i1 > i0:
        m = np.ones(len(x))
        m[i0:i1] = np.linspace(1, .10, i1 - i0)
        m[i1:N(c)] = np.linspace(.10, 1, N(c) - i1)
        p.x = x * m
    return p


def ka_special():
    """MILKY WAY."""
    I = INSTANTS["KA_Finisher_Special"]
    d = DUREES["KA_Finisher_Special"]
    p = Piste(d)
    p.poser(noyau(801, .5, 116, 42, .07), I["germe"], .70, "elle quitte le sol")
    p.poser(verre(hz("Bb6"), .6, alea(802), .55, tic=.9), I["germe"], .46, "une étoile sur son coeur")
    p.poser(verre(hz("Eb5"), .6, alea(829), .5, tic=0), I["germe"] + .003, .30, "mi b")
    p.poser(souffle(803, .95, I["s_leve"] + .02, 420, 1050, 700, .16), 0, .46, "elle se lève")
    a, b = I["z_poussiere"]                                                # des pieds à la tête : de plus en plus haut
    bas, mid, haut_ = ("Eb5", "F5", "G5", "Bb5"), ("A5", "Bb5", "D6", "F6"), ("G6", "A6", "Bb6", "D7")
    for i, (ns, c) in enumerate(((bas, .15), (mid, .48), (haut_, .80))):
        p.poser(poussiere(805 + i, b - a, 22, lambda u, c=c: np.exp(-((u - c) / .20) ** 2), ns, .22), a, .42 - .03 * i, "poussière d'étoiles")
    p.poser(souffle(809, b - a + .1, .6, 900, 2600, 2200, .2, .7), a, .12, "elle s'envole")
    a, b = I["z_galaxie"]                                                  # la galaxie tourne : de plus en plus ample
    L = b - a + .10
    env = lambda n: np.sin(.5 * np.pi * np.clip(np.linspace(0, 1, n) / .45, 0, 1)) ** 2 * np.clip((1 - np.linspace(0, 1, n)) / .10, 0, 1)
    y = souffle(811, L, .75 * L, 420, 1000, 900, .5)
    p.poser(norm(tourne(y, 1.5, 3.4, .72) * env(len(y))), a, .44, "la galaxie tourne")
    y = accord(813, L, ("Eb5", "G5", "Bb5", "D6", "F6"), .30, 5.0)
    p.poser(norm(tourne(y, 1.5, 3.4, .55, .012) * env(len(y))), a, .26, "ses bras chantent")
    p.poser(poussiere(815, L, 44, lambda u: .5 + u, ("Bb5", "D6", "F6", "A6", "Bb6", "D7"), .25), a, .20, "ses étoiles")
    for i, t in enumerate(I["NOYAU"]):                                     # le noyau bat, deux fois, comme un coeur
        k = (.86, 1.0)[i]
        p.poser(noyau(817 + 20 * i, .32, (132, 146)[i], 42, .050, .9), t, 1.25 * k, "LE NOYAU BAT")
        p.poser(or_(818 + 20 * i, .80, (.5, 1.2)[i]), t, .90 * k, "or")
        p.poser(meca(828 + 20 * i, .8, .6, 1.2), t, .55 * k, "LE NOYAU BAT")
        p.poser(accord(819 + 20 * i, (.14, .6)[i], ("Eb5", "G5", "Bb5", "D6", "A6"), .003, (.35, .6)[i]), t, .56 * k, "l'accord du noyau")
        p.poser(souffle(820 + 20 * i, .30, .02, 600, 1500, 700, .06), t - .01, .30 * k, "l'onde")
    t = I["REPLI"]                                                         # elle se replie : elle tourne de plus en plus vite vers son coeur
    a, b = I["z_trait"]
    p.poser(meca(821, 1.1, .5), t, .60, "elle se replie")
    p.poser(spirale(822, a - t + .06, 9, 24, 900, 2300, .8), t, .30, "elle se replie")
    L = b - a + .01
    p.poser(filante(823, L, 760, 3500, lambda u: (.35 + .65 * u) * np.clip(u / .06, 0, 1) * np.clip((1 - u) / .06, 0, 1), ("G5", "Bb5", "D6", "F6", "A6", "D7"), 16), a, .56, "un trait de lumière monte")
    e = I["etoile"]
    p.poser(tourne(verre(hz("Bb6"), d - e, alea(825), 1.0, tic=1.0), 7, 8, .4), e, .56, "et c'est une étoile")
    p.x = sous_le_ciel(p.x, 827, .18, 1.1, .20)
    return p


# ============================================================ LE SHERIFF
def tir():
    """Un coup sourd qui plonge (110 à 38 Hz), une poignée d'éclats de verre qui tombe (2 400 à 500 Hz en 90 ms), un ciel immense et doux, trois étincelles."""
    p = Piste(1.00)
    r = alea(2001)
    p.poser(o.onde_de_choc(.0008, hi=7000), 0, 0.70, "onde de choc")
    p.poser(norm(o.etages(r, 0.35, [(3600, 8500, .0090, 1.15), (1400, 3600, .0100, 1.10), (500, 1400, .014, 1.0), (180, 500, .022, .85), (60, 180, .034, .45)])), 0, 0.92, "déflagration")
    p.poser(o.plongeon(110, 38, .090, .062, 0.45, 1.1), 0, 0.56, "le grand grave")
    p.poser(glisse_verre(2003, 0.24, 2400, 500, .090, .6, .046), .0015, 1.45, "laser de verre")
    sec = p.x.copy()
    p.poser(o.convol(o.bande(sec, 350, None), ciel(2005))[:len(sec)], 0, 0.19, "le ciel")
    for t, n, a in zip(INSTANTS["SA_Tir"]["etincelles"], ("Bb6", "G6", "D7"), (.150, .145, .064)):
        p.poser(verre(hz(n), 0.40, r, 0.45, tic=.15), t, a, "étincelle " + n)
    return p


def sa_meca():
    """Le chien s'abat, le barillet des six planètes indexe ; à 0,120 le chien se réarme."""
    p = Piste(DUREES["SA_Tir_Meca"])
    p.poser(meca(1101, .96, .9, 1.1), 0, 1.0, "chien abattu")
    p.poser(or_(1103, 1.15, .4), .0044, .36, "index du barillet")
    p.poser(chien_arme(1105), INSTANTS["SA_Tir_Meca"]["arme"] - ARME, .74, "chien réarmé")
    return p


def sa_vide():
    """Un clic sec ; la chambre est vide : deux gouttes de verre qui tombent, éteintes."""
    p = Piste(DUREES["SA_Vide"])
    p.poser(meca(1201, 1.05, .3, 1.1), 0, 1.0, "clic sec")
    t = INSTANTS["SA_Vide"]["p_verre"]
    p.poser(verre(hz("D6"), .24, alea(1203), .28, tic=.2), t, .22, "verre vide")
    p.poser(verre(hz("A5"), .20, alea(1204), .28, tic=.2), t + .060, .15, "verre vide")
    return p


def sa_sortie():
    """Les deux anneaux tournent l'un dans l'autre, l'arme se cale, la planète répond, le chien."""
    I = INSTANTS["SA_Sortie"]
    p = Piste(DUREES["SA_Sortie"])
    tour(p, *I["z_anneaux"], 1301, 1.7, ((0, "Eb5"), (.5, "G5"), (.9, "D6"), (1, "C6")))
    p.poser(chant(1303, .24, ((0, "Bb5"), (1, "A6")), vole), I["z_anneaux"][0] + .05, .06, "le second anneau")
    p.poser(cale(1305, .94, .46, clair=1.35), I["CALE"], 1.0, "CALE")
    p.poser(paume(1307), I["CALE"] + .001, .34, "calée en main")
    p.poser(verre(hz("Bb6"), .3, alea(1309), .5, tic=.3), I["CALE"] + .085, .11, "la planète répond")
    p.poser(chien_arme(1311), I["chien"] - ARME, .50, "chien armé")
    p.x = sous_le_ciel(p.x, 1315, .11, .7, .13)
    return p


def planete(g, i, d=.34, k=1.0):
    """Une planète entre dans sa chambre. Même note à chaque fois, et sa matière : la bleue (ronde), la géante (grave), la rouge (sèche), la glacée (claire), la
    dorée (en or), la violette (elle bat)."""
    r = alea(g)
    f = hz(PLANETES[i])
    p = Piste(d)
    if i == 1:
        p.poser(verre(f / 2, d, r, .6, .002, .1, .5), 0, .55)
    if i == 4:
        p.poser(frappe(OR, .25, r, .00025, .2, hauteur=f / 932, duree=1.2), 0, .55)
    if i == 5:
        p.poser(verre(f * 1.008, d, r, .5, .0, 0), 0, .7)
    p.poser(verre(f, d, r, (.55, .45, .28, .55, .42, .50)[i], (.0025, .002, 0, 0, 0, 0)[i], .15, (.5, .6, .8, 1.9, .9, 1.0)[i]), 0, 1.0)
    return norm(p.x) * k


def sa_recharge():
    """Loquet d'or ; les douilles se défont en poussière d'étoiles ; six planètes, six notes ; FERMÉ ; le ciel respire une fois ; le chien."""
    I = INSTANTS["SA_Recharge"]
    p = Piste(DUREES["SA_Recharge"])
    p.poser(meca(1401, .95, .8), I["loquet"], .48, "loquet")
    p.poser(or_(1402, .9, .6), I["loquet"] + .004, .22, "l'anneau d'or")
    p.poser(chant(1403, .18, ((0, "G5"), (1, "Eb5")), lambda u: np.sin(np.pi * u)), I["loquet"] + .03, .05, "le barillet bascule")
    r = alea(1405)
    for i, t in enumerate(I["douilles"]):
        h = (1.0, 1.12, .94, 1.19, 1.05, .97)[i]
        y = Piste(.20)
        y.poser(frappe(LAITON, .12, r, .00013, .4, hauteur=h, duree=.7), 0, 1.0)
        y.poser(meca(1480 + i, 1.15 * h, .2), 0, .40)
        y.poser(poussiere(1410 + i, .18, 3, lambda u: 1 - u, ("A6", "Bb6", "D7", "F7"), .15), .008, .30)
        p.poser(norm(y.x), t, (.28, .24, .28, .26, .28, .22)[i], "douille, poussière d'étoiles")
    for i, t in enumerate(I["planetes"]):
        p.poser(planete(1420 + i, i), t, .24 + .012 * i, "planète " + PLANETES[i])
        p.poser(meca(1430 + i, 1.1 + .02 * i, .5, .9), t, .20, "elle se pose")
    p.poser(cale(1441, .88, .70, .22, .70, 1.3), I["FERME"], 1.0, "FERMÉ")
    p.poser(souffle(1445, .42, .17, 520, 1050, 560, .07), I["s_ciel"] - .17, .085, "le ciel respire")
    p.poser(chien_arme(1447), I["chien"] - ARME, .50, "chien armé")
    p.x = sous_le_ciel(p.x, 1455, .12, .7, .16)
    return p


def sa_inspect():
    I = INSTANTS["SA_Inspect"]
    p = Piste(DUREES["SA_Inspect"])
    p.poser(souffle(1501, .42, .20, 430, 850, 450), I["leve"] - .20, .12, "on lève")
    p.poser(meca(1502, 1.0, .8), I["leve"], .24, "l'arme tourne dans la main")
    a, b = I["z_anneaux"]                                                  # le gyroscope : deux anneaux, deux voix
    p.poser(chant(1503, b - a, ((0, "Eb5"), (.5, "Bb5"), (.9, "D6"), (1, "D6")), vole), a, .19, "le premier anneau")
    p.poser(tourne(chant(1504, b - a - .1, ((0, "Bb5"), (.5, "F6"), (1, "A6")), vole), 3, 6, .6), a + .1, .10, "le second anneau")
    p.poser(souffle(1505, b - a + .02, .6, 500, 1150, 700, .14), a, .10, "l'air des anneaux")
    p.poser(or_(1507, 1.0), I["cale1"], .62, "les anneaux se calent")
    p.poser(or_(1508, 1.32, .8), I["cale1"] + .045, .36, "le second")
    for i, t in enumerate(I["etoiles"]):
        p.poser(verre(hz(("Bb5", "D6", "F6", "A6")[i]), .35, alea(1510 + i), .50, tic=.5), t, .22 - .01 * i, "une étoile s'allume")
    p.poser(respire(1515, 1.0, ("Eb5", "G5", "Bb5", "D6", "A6"), .25, (1.4, 2.0)), I["s_galaxie"] - .45, .10, "la galaxie tourne")
    p.poser(souffle(1517, .55, .28, 480, 1050, 560, .07), I["s_galaxie"] - .28, .15, "elle passe")
    for i, t in enumerate(I["planetes"]):
        p.poser(planete(1520 + i, i, .26), t, .15 + .008 * i, "planète " + PLANETES[i])
        p.poser(meca(1530 + i, 1.15 - .02 * i, .5), t, .17, "cran")
    p.poser(souffle(1541, .48, .30, 420, 1000, 460, .07), I["s_tour"] - .30, .21, "le tour")
    p.poser(paume(1543), I["paume"], .32, "paume")
    p.poser(cale(1545, .97, .6), I["CALE"], 1.0, "CALE")
    p.x = sous_le_ciel(p.x, 1551, .09, .8, .16)
    return p


def sa_attente(v):
    I = INSTANTS["SA_Attente_" + v]
    p = Piste(DUREES["SA_Attente_" + v])
    if v == "A":                                                          # la planète fait trois tours dans le creux du croissant, puis l'anneau la retient
        for i, t in enumerate(I["passes"]):
            p.poser(passe(1601 + 3 * i, ("Eb5", "Bb5", "F6")[i]), t, (.8, .9, 1.0)[i], "la planète passe")
        p.poser(respire(1611, 1.7, ("Eb5", "Bb5", "D6")), I["passes"][0] - .15, .045, "la galaxie")
        p.poser(or_(1613, .95), I["cale"], .70, "l'anneau la retient")
    else:                                                                 # le gyroscope, au ralenti
        a, b = I["z_anneaux"]
        p.poser(tourne(chant(1621, b - a, ((0, "Eb5"), (.5, "G5"), (1, "F5")), lambda u: np.sin(np.pi * np.clip(u, 0, 1)) ** .9), 1.6, 2.4, .5), a, .42, "le premier anneau")
        p.poser(tourne(chant(1623, b - a - .15, ((0, "Bb5"), (.5, "D6"), (1, "C6")), lambda u: np.sin(np.pi * np.clip(u, 0, 1)) ** .9), 2.4, 1.6, .7), a + .15, .20, "le second")
        p.poser(or_(1625, 1.30, .7), I["or1"], .55, "ils se croisent")
        p.poser(or_(1627, .95), I["or2"], .95, "ils s'arrêtent")
        p.poser(verre(hz("Bb6"), .4, alea(1629), .6, tic=.2), I["or2"] + .10, .20, "étoile")
    p.x = sous_le_ciel(p.x, 1631, .14)
    return p


def sa_kill(k):
    """Un coup sourd et plein ; le noyau, les bras, la constellation, puis la galaxie entière."""
    nom = "SA_Kill_%d" % k
    I, d = INSTANTS[nom], DUREES[nom]
    g = 1700 + 50 * k
    p = Piste(d)
    f = .80 + .05 * k
    p.poser(noyau(g, .45, 132, 42, .055 + .006 * k, .8), 0, .78 * f, "coup")
    p.poser(cale(g + 1, 1.0, 0, .0, .5, 1.3), 0, 1.0 * f, "corps")
    p.poser(souffle(g + 3, .30, .010, 1500, 1900, 600, .035 + .006 * k), 0, .24 * f, "l'air")
    ts = (0.0,) + tuple(I["notes"] if "notes" in I else (I["note"],) if "note" in I else ())
    montee(p, ts, k, g + 4, (.62 + .03 * k) * (.84 if k == 5 else 1))
    if k == 4:
        for i, t in enumerate(I["constellation"]):
            p.poser(verre(hz(("A6", "D7", "Bb6", "F7")[i]), .30, alea(g + 40 + i), .40, tic=1.0), t, .62 - .04 * i, "constellation")
    if k == 5:
        t = I["GALAXIE"]
        p.poser(noyau(g + 41, .5, 146, 44, .070, 1.1), t, 1.00, "LA GALAXIE")
        p.poser(cale(g + 42, .9, .2, 0, .9, 1.4), t, 1.35, "LA GALAXIE : l'or")
        p.poser(souffle(g + 44, .7, .04, 600, 1900, 560, .13, 1.1), t - .01, .44, "l'onde")
        p.poser(tourne(accord(g + 45, d - t, ("Eb5", "Bb5", "D6", "F6", "A6", "D7"), .004, 1.5), 3.0, 5.2, .74, .012), t, .74, "elle tourne")
        p.poser(verre(hz("Eb4"), .5, alea(g + 46), .40, .004, 0, .8), t, .34, "mi b grave")
        p.poser(poussiere(g + 47, 1.3, 34, lambda u: 1 - .8 * u, ("Bb6", "D7", "F7", "A6", "G6"), .3, lambda u: 1 - .7 * u), t + .05, .20, "ses étoiles")
    p.x = sous_le_ciel(p.x, g + 48, .12 + .012 * k, 1.1, .19)
    return p


def salut(p, ts, g, a=1.0):
    """Coucou : deux notes (ré, sol), un balancement de la main chacune. Le même salut dans les deux finishers : c'est elle."""
    for i, t in enumerate(ts):
        nm = ("D6", "G6")[i]
        p.poser(verre(hz(nm), .42, alea(g + i), .55, tic=.8), t, .80 * a, "salut " + nm)
        p.poser(verre(hz(nm) * 1.4983, .30, alea(g + 2 + i), .35, tic=0), t + .003, .24 * a, "salut, quinte")
        p.poser(souffle(g + 4 + i, .17, .07, 700, 1500, 800), t - .07, .12 * a, "la main")


def sa_finisher():
    """CONSTELLATION."""
    I = INSTANTS["SA_Finisher"]
    d = DUREES["SA_Finisher"]
    p = Piste(d)
    p.poser(noyau(1901, .35, 124, 46, .05), 0, .46, "la balle touche")
    ordre = ("Bb5", "Eb6", "G5", "D6", "F6", "A5", "Bb6", "G6", "D7")
    for i, t in enumerate(I["etoiles"]):
        der = i == 8
        p.poser(verre(hz(ordre[i]), .6 if der else .22, alea(1910 + i), .55 if der else .26, tic=.9), t, .70 + .025 * i, "étoile " + ordre[i])
        p.poser(or_(1920 + i, max(hz(ordre[i]) / 1100, .8), .35), t, .26, "or")
        if i:                                                              # le trait d'or qui file jusqu'à elle
            a = I["etoiles"][i - 1]
            p.poser(filante(1930 + i, max(t - a, .03) + .01, 1500 + 120 * i, 2600 + 160 * i, lambda u: np.sin(np.pi * u) ** 1.2, eclats=1), a + .004, .050, "trait d'or")
    t = I["p_efface"]
    p.poser(souffle(1941, .40, .09, 1700, 1200, 480, .07), t - .09, .34, "le corps s'efface")
    p.poser(respire(1943, .55, ("Bb5", "D6", "F6"), .08, (3, 3)), t - .06, .16, "il reste sa constellation")
    t = I["visage"]                                                        # son visage s'allume : deux yeux, un sourire
    for i, (dt, nm, a) in enumerate(((0, "A6", .34), (.018, "A6", .24), (.040, "F6", .20))):
        p.poser(verre(hz(nm), .16, alea(1960 + i), .28, tic=.5), t + dt, a, "son visage")
    salut(p, I["salut"], 1945)
    a, b = I["z_monte"]
    p.poser(filante(1951, b - a + .02, 760, 3600, lambda u: (.25 + .75 * u ** 1.3) * np.clip(u / .1, 0, 1) * np.clip((1 - u) / .07, 0, 1), eclats=20), a, .46, "elle file")
    p.poser(souffle(1952, b - a + .02, b - a - .03, 500, 2000, 2000, .01), a, .22, "elle file")
    t = I["ETOILE"]
    p.poser(verre(hz("Bb6"), d - t, alea(1953), .9, tic=1.0), t, .85, "UNE ÉTOILE DE PLUS")
    p.poser(verre(hz("D7"), .3, alea(1954), .5, tic=0), t + .004, .26, "son éclat")
    p.poser(noyau(1955, .2, 140, 66, .04), t, .34, "le ciel la reçoit")
    p.x = sous_le_ciel(p.x, 1957, .13, 1.0, .18)
    return p


def sa_special():
    """NEW PLANET."""
    I = INSTANTS["SA_Finisher_Special"]
    d = DUREES["SA_Finisher_Special"]
    p = Piste(d)
    r = alea(2100)
    p.poser(noyau(2101, .4, 124, 44, .06), 0, .62, "la balle touche")
    p.poser(souffle(2102, .50, .42, 320, 950, 950, .02, 1.1), 0, .24, "elle se met en boule")

    def roche(g, h, fins=3, grain=.45):
        y = Piste(.16)
        y.poser(frappe(ROCHE, .15, alea(g), .00018, .6, hauteur=1.5 * h, duree=.9), 0, 1.0)
        y.poser(o.tic_bruit(alea(g + 50), 900, 5600, .0018, .03), 0, grain)
        for j in range(fins):
            y.poser(frappe(ROCHE, .05, alea(g + 51 + j), .00012, .5, hauteur=2.6 * h * (1 + .2 * j), duree=.5), .010 + .012 * j * (1 + .3 * j), .30 - .06 * j)
        return norm(y.x)
    for i, t in enumerate(I["plaques"]):                                   # les plaques se ferment, de plus en plus serrées
        p.poser(roche(2200 + 60 * i, 1.0 + .05 * i, 0), t, .44 + .035 * i, "une plaque")
    t = I["BOULE"]
    p.poser(noyau(2103, .55, 112, 38, .11, .9), t, 1.10, "LA PLANÈTE SE FERME")
    p.poser(roche(2104, .62, 2, .6), t, .95, "LA PLANÈTE SE FERME : la roche")
    L = .80                                                                # la lave : elle gronde doucement et tourne
    u = np.linspace(0, 1, N(L))
    y = o.regler_forme(o.bruit_mobile(r, L, lambda s: 230 + 60 * np.sin(2 * np.pi * 3 * s), .8), np.maximum(1 - u, .02) ** 1.1)
    p.poser(tourne(y, 2.4, 1.4, .65), t, .19, "la lave tourne")
    for tb, f0 in ((.61, 150), (.70, 190), (.78, 135)):
        q = T(.11)
        p.poser(norm(np.sin(2 * np.pi * np.cumsum(f0 * (1 + np.clip(q / .05, 0, 1))) / SR) * np.exp(-q / .024) * (1 - np.exp(-q / .004))), tb, .30, "bulle de lave")
    for i, t in enumerate(I["croute"]):                                    # la croûte prend, puis la roche se dresse : de plus en plus haut et petit
        p.poser(roche(2700 + 60 * i, (1.0, 1.25, 1.12)[i]), t, .74 - .05 * i, "la croûte")
    for i, t in enumerate(I["roche"]):
        p.poser(roche(2900 + 60 * i, (1.45, 1.7, 1.55)[i], 2), t, .56 - .05 * i, "la roche se dresse")
    t = I["s_oceans"]                                                      # les océans : la vapeur, puis l'eau ronde
    p.poser(souffle(2131, .50, .17, 2800, 2000, 800, .08, .9), t - .17, .40, "l'eau rencontre la pierre")
    for i in range(13):
        q = T(.10)
        f0 = r.uniform(460, 1150) * (1 + .35 * i / 12)
        p.poser(norm(np.sin(2 * np.pi * np.cumsum(f0 * (1 + .7 * np.clip(q / .035, 0, 1))) / SR) * np.exp(-q / .016) * (1 - np.exp(-q / .0015))), t - .10 + .36 * (i / 12) ** .8, r.uniform(.07, .16), "les océans")
    for i, t in enumerate(I["pousses"]):                                   # l'herbe, les arbres : trois petites notes de bois et de verre
        nm = ("Eb6", "G6", "Bb6")[i]
        p.poser(verre(hz(nm), .22, alea(2135 + i), .30, tic=.5), t, .40, "l'herbe " + nm)
        p.poser(frappe(SATIN, .08, alea(2138 + i), .00018, .3, hauteur=1.7 + .15 * i, duree=.8), t, .34, "l'herbe")
    t = I["s_nuages"]
    p.poser(tourne(souffle(2141, .62, .24, 620, 1300, 900, .13), 2.2, 2.2, .45), t - .24, .28, "les nuages")
    q = T(.07)                                                             # pop : la voilà, minuscule, au pôle
    p.poser(norm(np.sin(2 * np.pi * np.cumsum(430 * (1 + 1.1 * np.clip(q / .03, 0, 1))) / SR) * np.exp(-q / .013) * (1 - np.exp(-q / .0006))), I["pop"], .40, "pop : la voilà")
    t = I["DING"]                                                          # l'anneau d'or s'ouvre : ding
    p.poser(or_(2151, 1.0, 1.6), t, .80, "DING : l'or")
    p.poser(accord(2152, 1.0, ("Bb5", "D6", "F6", "Bb6"), .0006, 1.2), t, .80, "DING : le verre")
    p.poser(noyau(2153, .25, 140, 62, .045), t, .44, "DING : le poids")
    p.poser(passe(2160, "A6"), I["lune"], .42, "la lune")
    a, b = I["z_loin"]                                                     # elle s'en va : tout monte et tout s'affine ; elle fait signe
    L = b - a
    p.poser(tourne(souffle(2171, L, .16, 760, 1100, 2600, .30, .7), 2.2, 5.5, .5), a, .24, "elle s'éloigne")
    p.poser(tourne(chant(2173, L, ((0, "Bb5"), (.5, "F6"), (1, "Bb6")), lambda v: np.clip(v / .15, 0, 1) * (1 - v) ** .8 + .03), 2.2, 5.5, .5), a, .18, "elle rapetisse")
    salut(p, I["salut"], 2175, .62)
    t = I["ETOILE"]
    p.poser(tourne(verre(hz("Bb6"), d - t, alea(2181), 1.0, tic=1.0), 8, 8, .4), t, .66, "ET C'EST UNE ÉTOILE")
    p.x = sous_le_ciel(p.x, 2191, .13, 1.1, .20)
    return p


SONS = {**{nom: (lambda nom=nom: ka_geste(nom)) for nom in GESTES}, "KA_Swish_1": lambda: ka_swish(1), "KA_Swish_2": lambda: ka_swish(2),
        "KA_Tour": ka_tour, "KA_Cale": ka_cale, "KA_Etoile": ka_etoile, **{"KA_Kill_%d" % k: (lambda k=k: ka_kill(k)) for k in range(1, 6)}, "KA_Finisher": ka_finisher, "KA_Finisher_Special": ka_special,
        "SA_Tir": tir, "SA_Tir_Meca": sa_meca, "SA_Vide": sa_vide, "SA_Sortie": sa_sortie, "SA_Recharge": sa_recharge, "SA_Inspect": sa_inspect,
        "SA_Attente_A": lambda: sa_attente("A"), "SA_Attente_B": lambda: sa_attente("B"), **{"SA_Kill_%d" % k: (lambda k=k: sa_kill(k)) for k in range(1, 6)}, "SA_Finisher": sa_finisher, "SA_Finisher_Special": sa_special}

# ============================================================ NIVEAUX
# couteau : crête fixe, et `jeu` = ce qu'on veut entendre en jeu (mêmes valeurs que le WINGBEAT et le LAST TRAIN, calées sur le Classic) -> volume conseillé
# Sheriff : les mêmes chiffres que Reckoning, Pirate, Mosquito et Last Train, rôle par rôle
VOL_KILL = 0.85
_G = dict(crete=-1.5, pointes=3.5, queue=0.05, hi=9000)
NIVEAUX = {
    "KA_Sortie": dict({**_G, "queue": 0.12}, jeu=("m100", -17.0)), "KA_Inspect": dict(_G, jeu=("m100", -18.5)), "KA_Attente_A": dict(_G, jeu=("m100", -27.5)), "KA_Attente_B": dict(_G, jeu=("m100", -27.5)),
    "KA_Swish_1": dict(crete=-3.0, pointes=0, hi=12000, queue=0.08, jeu=("m100", -19.4)), "KA_Swish_2": dict(crete=-3.0, pointes=0, hi=12000, queue=0.08, jeu=("m100", -19.4)),
    "KA_Tour": dict(_G, jeu=("m100", -21.0)), "KA_Cale": dict(_G, jeu=("m100", -19.0)), "KA_Etoile": dict(_G, jeu=("m100", -27.0)),
    **{"KA_Kill_%d" % k: dict(mesure="m400", valeur=(-19.0, -18.0, -17.0, -16.2, -15.5)[k - 1] - db(VOL_KILL), crete=-1.0, pointes=3.0, queue=0.16, hi=9000, jeu=("m400", None, VOL_KILL)) for k in range(1, 6)},
    "KA_Finisher": dict(mesure="m400", valeur=-13.4, crete=-1.0, pointes=3.5, queue=0.12, pousse=6.0, hi=9000, jeu=("m400", -10.2)),
    "KA_Finisher_Special": dict(mesure="m400", valeur=-13.4, crete=-1.0, pointes=3.5, queue=0.15, pousse=6.0, hi=9000, jeu=("m400", -10.0)),
    "SA_Tir": dict(mesure="s300", valeur=-12.3, crete=-1.0, pointes=2.0, hi=9000, queue=0.10, pousse=14, limite=False, clair=2.0),
    "SA_Tir_Meca": dict(mesure="m100", valeur=-16.7, crete=-1.0, pointes=3.0),
    "SA_Vide": dict(mesure="m100", valeur=-18.1, crete=-1.5, pointes=4.0, queue=0.05),
    "SA_Sortie": dict(mesure="sonie", valeur=-20.1, crete=-1.0, pointes=3.0, pousse=6.0, queue=0.10),
    "SA_Recharge": dict(mesure="sonie", valeur=-22.9, crete=-1.0, pointes=3.5, queue=0.05),
    "SA_Inspect": dict(mesure="m100", valeur=-14.8, crete=-1.5, pointes=4.0, queue=0.08),
    "SA_Attente_A": dict(mesure="m400", valeur=-16.6, crete=-2.0, pointes=4.0, pousse=6.0, queue=0.10), "SA_Attente_B": dict(mesure="m400", valeur=-16.6, crete=-2.0, pointes=4.0, pousse=6.0, queue=0.10),
    **{"SA_Kill_%d" % k: dict(mesure="m400" if k == 5 else "s400", valeur=(-13.7, -12.1, -10.9, -9.9, -8.2)[k - 1], crete=-1.0, pointes=7.0 if k == 5 else 5.0, queue=0.20, pousse=8.0, hi=9000) for k in range(1, 6)},
    "SA_Finisher": dict(mesure="m400", valeur=-12.9, crete=-1.0, pointes=3.5, queue=0.12, pousse=6.0, hi=9000),
    "SA_Finisher_Special": dict(mesure="m400", valeur=-11.6, crete=-1.0, pointes=3.5, queue=0.20, pousse=6.0, hi=9000),
}
DITS = {
    "KA_Sortie": "L'anneau chante pendant le tour, l'arme se cale (laque, or, grave, verre), une étoile.",
    "KA_Inspect": "La main monte, un tour, il se cale, les étoiles s'allument une à une, un second tour, CALE, une étoile.",
    "KA_Attente_A": "La planète fait le tour de l'anneau : trois passages.", "KA_Attente_B": "Un demi-tour lent, l'or se pose, quatre étoiles s'allument.",
    "KA_Swish_1": "Premier coup : l'air du Classic, un souffle plus large, un fil de verre qui descend.", "KA_Swish_2": "Deuxième coup, un peu plus grave.",
    "KA_Tour": "Isolé : un tour complet autour de l'anneau, et il se cale.", "KA_Cale": "Isolé : l'arme se cale.", "KA_Etoile": "Isolé : une étoile.",
    "KA_Kill_1": "Le noyau s'allume (mi b).", "KA_Kill_2": "Un bras (mi b, si b).", "KA_Kill_3": "Les deux bras (mi b, si b, fa).", "KA_Kill_4": "Quatre notes, et la constellation du manche (la, ré, si b, fa).",
    "KA_Kill_5": "Cinq quintes empilées, et tout tourne.",
    "KA_Finisher": "EVENT HORIZON : un point noir, une spirale qui accélère et descend, « gloup », presque rien, l'anneau de lumière qui file, une petite étoile.",
    "KA_Finisher_Special": "MILKY WAY : elle se lève, devient poussière d'étoiles des pieds à la tête, la galaxie tourne, le noyau bat, tout se replie en un trait qui monte, une étoile.",
    "SA_Tir": "Le tir complet : le grand grave qui plonge, le verre qui tombe, le ciel, trois étincelles.", "SA_Tir_Meca": "Le chien s'abat, le barillet indexe ; le chien se réarme.",
    "SA_Vide": "Un clic sec, deux gouttes de verre éteintes.", "SA_Sortie": "Les deux anneaux tournent, CALE, la planète répond, le chien.",
    "SA_Recharge": "Loquet, six douilles en poussière d'étoiles, six planètes (mi b fa sol la si b ré), FERMÉ, le ciel respire, le chien.",
    "SA_Inspect": "On lève, le gyroscope tourne, il se cale, quatre étoiles, la galaxie, les six planètes, le tour, la paume, CALE.",
    "SA_Attente_A": "La planète fait trois tours, l'anneau la retient.", "SA_Attente_B": "Le gyroscope au ralenti.",
    "SA_Kill_1": "Un coup sourd, le noyau (mi b).", "SA_Kill_2": "Un bras.", "SA_Kill_3": "Les deux bras.", "SA_Kill_4": "Quatre notes et la constellation.",
    "SA_Kill_5": "Cinq notes d'un trait, et la galaxie entière s'ouvre et tourne.",
    "SA_Finisher": "CONSTELLATION : neuf étoiles reliées par des traits d'or, le corps s'efface, elle salue deux fois, elle file, une étoile de plus.",
    "SA_Finisher_Special": "NEW PLANET : en boule dans la lave, la croûte craque, les océans, les nuages, l'anneau d'or (ding), la lune, elle s'éloigne et devient une étoile.",
}


def fiches(at, X, C):
    L = []
    ks = ["KA_Kill_%d" % k for k in range(1, 6)]
    if all(k in X for k in ks) and os.path.exists(o.KILL_COMMUN):
        kc = o.lire(o.KILL_COMMUN) * o.KILL_VOLUME * o.REGLAGE
        L += ["## Couteau : la signature par-dessus le son de kill commun (volume %.2f pour les cinq, réglage 0,8)" % VOL_KILL, "", "| Rang | Sonie du kill commun (400 ms) | Sonie de la signature | Écart | Crête de la somme | La dernière note ressort de |", "|---|---|---|---|---|---|"]
        for k in range(1, 6):
            s = X[ks[k - 1]] * VOL_KILL * o.REGLAGE
            t, f = INSTANTS[ks[k - 1]]["notes"][-1], hz(SERIE[k][-1])
            L.append("| %d | %.1f | %.1f | %.1f dB | %.1f | %.0f dB |" % (k, o.sonie_max(kc, .4), o.sonie_max(s, .4), o.sonie_max(s, .4) - o.sonie_max(kc, .4), db(np.abs(o.additionner(kc, s)).max()),
                     o.niveau(s, t, t + .06, .95 * f, 1.05 * f) - o.niveau(kc, t, t + .06, .95 * f, 1.05 * f)))
        L.append("")
    ss = ["SA_Kill_%d" % k for k in range(1, 6)]
    if all(k in X for k in ss):
        L += ["## Sheriff : la série de kills monte", "", "| | 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|"]
        for lib, fn in (("sonie des 400 premières ms", lambda x: "%.1f" % o.MESURES["s400"](x)), ("400 ms les plus fortes", lambda x: "%.1f" % o.sonie_max(x, .4)), ("énergie totale", lambda x: "%.1f" % o.energie_k(x)),
                        ("centre du spectre (Hz)", lambda x: "%d" % o.centre(x))):
            L.append("| %s | %s |" % (lib, " | ".join(fn(X[k]) for k in ss)))
        L.append("")
    return L + BRANCHER


BRANCHER = """## Pour brancher

- **Un fichier par geste, lancé à 0,000 s** du geste, du kill ou du finisher. Les finishers du jeu laissent 0,5 s de plus que l'image : `SA_Finisher` dure 2,10 s pour 1,80 s d'image,
  `SA_Finisher_Special` 4,10 s pour 3,80 s, `KA_Finisher_Special` 3,80 s pour 3,60 s (la dernière étoile a le temps de s'éteindre).
- **Tir.** `SA_Tir` est complet à lui seul, au même volume que les tirs des autres skins. Par-dessous, les deux couches du pilote, en sonie des 300 premières ms :
  **.357 grave 7 dB sous lui, laser grave 14 dB sous lui**. C'est 2 dB de moins que prévu : les trois ont leur énergie sous 180 Hz et elle s'additionne. Essai fait avec des couches
  FABRIQUÉES aux chiffres du pilote, pas avec les vrais fichiers : à -5 et -12 dB la crête monte de 6,7 dB ; à -7 et -14, de 5,6 dB. Les trois étincelles ressortent toujours (6 fois sur 6).
  Baisser les trois du même nombre de dB, ou le tir paraîtra plus fort que ceux des autres skins.
- **Couteau.** `Volume` = volume conseillé du tableau (le réglage général 0,8 du jeu est déjà compté). Les cinq kills ont le même `Volume` : la montée est dans les fichiers.
- **Coups dans l'air** : le souffle est au plus fort à 0,045 s du fichier. Lancer `KA_Swish_1` à **0,070 s** du coup 1 (lame au centre à 0,115 s), `KA_Swish_2` à **0,080 s** du coup 2 (lame au
  centre à 0,125 s). Coup qui tue : `KA_Swish_1` à 0,155 s, puis `KA_Tour` à 0,38 s (le tour finit à 0,70 s, il se cale à 0,76 s).
- **Isolés** (`KA_Tour`, `KA_Cale`, `KA_Etoile`) : pour un geste qui s'interrompt, la boutique, une caisse. Ils sont déjà DANS la sortie, l'inspection et les attentes : ne pas les ajouter.
- **SA_Inspect, SA_Attente_A, SA_Attente_B** : les instants sont une proposition (contacts.json) ; les gestes du Sheriff s'y calent, ou on change `INSTANTS` et on relance.""".split("\n")
AT = o.Atelier(ICI, SONS, DUREES, INSTANTS, NIVEAUX, DITS, "Sons d'ANDROMEDA (couteau KA_, Sheriff SA_) : `audio/skins_v2/andromeda/andromeda_sons.py`", fiches=fiches)

if __name__ == "__main__":
    AT.lancer(sys.argv[1:], os.path.abspath(__file__))
