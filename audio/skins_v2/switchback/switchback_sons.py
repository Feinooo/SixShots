# -*- coding: utf-8 -*-
"""
SIX SHOTS : tous les sons du bundle SWITCHBACK (LEGENDARY) : le couteau papillon de précision (KS_) et son Sheriff (SS_). Un seul atelier.
100 % synthèse numpy, faits maison. Aucun enregistrement, aucun son repris d'un clip, d'une vidéo, d'un jeu ou d'un artiste, aucune mélodie.

  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B audio/skins_v2/switchback/switchback_sons.py [noms...]
      sans nom : tout (7 à la fois), puis SONS.md et contacts.json     [--couches] part de chaque couche
      [--sans-md] seulement .wav et .png                               [--md] seulement SONS.md et contacts.json

Écrit ici : <nom>.wav (mono, 44,1 kHz, 16 bits), <nom>.png, SONS.md, contacts.json. Outils : outils_v2.py (ici).
POUR DÉPLACER UN MOMENT : changer GESTES (le couteau) ou INSTANTS (le reste) et relancer. Rien d'autre.

LES TIMBRES
  titane   = les manches, la carcasse : deux plaques percées ne chantent pas, elles claquent (600 à 3 000 Hz, 8 ms) ;
  horloge  = goujons, axes, verrou, arrêtoir : de l'acier trempé minuscule (2,7 à 6 kHz, 4 ms) ;
  lame     = 2 100, 3 350 et 4 900 Hz, hachés 64 puis 40 fois par seconde par le battement de la lame : c'est ce frémissement qui fait « lame ».
             Sans lui, les mêmes notes font « casserole » ;
  arc      = l'arc d'argent des flips : l'air, et un souffle accordé sur les trois notes de la lame, qui monte puis redescend avec la vitesse ;
  diapason = une note d'acier (do, fa, sol, do, ré, fa, sol : ni majeur ni mineur, froid et net) : les traits des kills, les cartouches.
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("outils_v2", os.path.join(ICI, "outils_v2.py"))
o = importlib.util.module_from_spec(_s)
_s.loader.exec_module(o)
SR, N, T, db, lin, alea, norm, hz = o.SR, o.N, o.T, o.db, o.lin, o.alea, o.norm, o.hz
Piste, frappe = o.Piste, o.frappe

# ============================================================ LES INSTANTS (secondes depuis le début du fichier). Clés : s_ = sommet d'un souffle,
# z_ = zone (début, fin), p_ = posé sous plus fort que lui, silence = de vrais zéros, le reste = une attaque.
DOUILLES, CARTOUCHES = (0.360, 0.402, 0.449, 0.497, 0.551, 0.600), (0.80, 0.90, 1.00, 1.10, 1.20, 1.30)
# LES GESTES DU COUTEAU : la liste de ce qui se passe, dans l'ordre. C'est ICI qu'on recopie blender/skins_v2/switchback/gestes/contacts.json.
#   ("vol", début, fin, force, (pics))  un manche vole : l'arc d'argent et le grain des axes ; pics = les instants où il va le plus vite (un souffle chacun)
#   (pièce, instant, force)             verrou, tic, clac, CLAC (la lame sort), ferme (les manches se rejoignent), paume, pose, lumiere      (force : 1 si on ne dit rien)
# Sortie et inspection : mesurées sur la vidéo par l'agent des gestes (version 1, à 0,01 s près). Les deux attentes y sont encore provisoires.
GESTES = {
    "KS_Sortie": [("verrou", .08), ("vol", .10, .215, .95, (.17,)), ("tic", .217), ("vol", .235, .345, 1.30, (.30,)), ("CLAC", .352), ("paume", .585)],
    "KS_Inspect": [("tic", .10, .8), ("vol", .13, .295, 1.0, (.20, .26)), ("ferme", .305), ("vol", .395, .59, 1.15, (.41, .48, .55)), ("clac", .60, 1.35), ("pose", .80), ("lumiere", 1.70),
                   ("tic", 2.82, .8), ("vol", 2.85, 3.11, 1.0, (2.92, 3.03)), ("ferme", 3.115), ("vol", 3.155, 3.28, 1.30, (3.19, 3.26)), ("CLAC", 3.285), ("paume", 3.82, .7)],
    "KS_Attente_A": [("tic", .20, 1.5), ("vol", .24, .61, 1.6), ("clac", .62, 1.50)],
    "KS_Attente_B": [("tic", .18, 1.4), ("tic", .42, 1.7), ("vol", .48, .85, 1.6), ("clac", .86, 1.45)],
}


def pics(e):
    """Les instants où un manche va le plus vite (sans indication : aux deux tiers du vol)."""
    return e[4] if len(e) > 4 else (round(e[1] + 0.64 * (e[2] - e[1]), 3),)


def instants_geste(liste):
    """La table des instants qui va avec (pour les mesures, SONS.md et contacts.json). Un souffle collé à un choc plus fort que lui ne se mesure pas seul."""
    L = []
    for e in liste:
        if e[0] == "vol":
            L += [("s_arc" if e[2] - t > .050 and t - e[1] > .05 and len(pics(e)) < 2 else "p_arc", t) for t in pics(e)]
        else:
            L.append((e[0], e[1]))
    court = [n[2:] if n[:2] in ("s_", "p_") else n for n, _ in L]
    return {n + (str(court[:i + 1].count(court[i])) if court.count(court[i]) > 1 else ""): t for i, (n, t) in enumerate(L)}


INSTANTS = {
    **{nom: instants_geste(liste) for nom, liste in GESTES.items()},
    "KS_Swish_1": dict(s_sommet=0.045),
    "KS_Swish_2": dict(s_sommet=0.045),
    "KS_Clac": dict(CLAC=0.0),
    "KS_Ferme": dict(ferme=0.0, p_verrou=0.021),
    "KS_Flip": dict(tic1=0.0, s_arc=0.11, tic2=0.165, clac=0.240),
    "KS_Tic": dict(tic=0.0),
    # ---- couteau : kills (le choc du son de kill commun est à 0,050 ; les traits partent juste après)
    "KS_Kill_1": dict(traits=(0.110,)),
    "KS_Kill_2": dict(traits=(0.110, 0.160)),
    "KS_Kill_3": dict(traits=(0.110, 0.155, 0.200)),
    "KS_Kill_4": dict(traits=(0.110, 0.148, 0.186, 0.224, 0.262)),
    "KS_Kill_5": dict(traits=(0.110, 0.142, 0.174, 0.206, 0.238, 0.270, 0.302), clac=0.385),
    # FOLDED (calé sur docs/skins_v2/finishers/folded/NOTES.md) : le couteau géant jaillit ouvert en V, le manche de gauche se rabat, clac, celui
    # de droite, CLAC ; fermé, il saute et fait deux tours (le plus vite au début) ; il se rouvre d'un coup : personne ; il se referme à la volée et s'en va
    "KS_Finisher": dict(s_jaillit=0.045, tic=0.112, reflet=0.170, p_gauche=0.235, clac=0.28, p_droite=0.378, CLAC=0.42, s_tours=(0.60, 0.69, 0.79), OUVRE=0.95, referme=1.28, s_part=1.41),
    # ---- Sheriff
    "SS_Tir": dict(COUP=0.0, clac1=0.045, clac2=0.095),
    "SS_Tir_Meca": dict(chien=0.0, arme=0.120),
    "SS_Vide": dict(clic=0.0, frisson=0.062),
    "SS_Sortie": dict(tic=0.08, s_arc=0.28, CLAC=0.40, chien=0.588),
    "SS_Recharge": dict(loquet=0.10, douilles=DOUILLES, cartouches=CARTOUCHES, FERME=1.36, s_arc=1.47, clac=1.56, chien=1.80),
    "SS_Inspect": dict(leve=0.20, verrou=0.50, s_arc1=0.66, clac1=0.78, s_arc2=0.94, clac2=1.06, lumiere=1.50, s_tour=2.28, paume=2.55, crans=(2.85, 2.905, 2.97, 3.05, 3.15, 3.28), s_arc3=3.60, CLAC=3.74, calee=4.05),
    "SS_Attente_A": dict(tic=0.35, s_arc=0.66, clac=0.86, tic2=1.35),
    "SS_Attente_B": dict(tics=(0.35, 0.52, 0.69, 0.86), chante=1.05),
    "SS_Kill_1": dict(KILL=0.0),
    "SS_Kill_2": dict(KILL=0.0, p_trait=0.030),
    "SS_Kill_3": dict(KILL=0.0, p_traits=(0.028, 0.056)),
    "SS_Kill_4": dict(KILL=0.0, p_traits=(0.026, 0.052, 0.078, 0.104)),
    "SS_Kill_5": dict(KILL=0.0, p_traits=(0.024, 0.048, 0.072, 0.096, 0.120, 0.144), CLAC=0.215),
    # FANNED OUT (calé sur docs/skins_v2/finishers/fanned_out/NOTES.md ; s_piece = ses quatre passages) : le fil d'argent, neuf lames une à une, l'éventail claque, il tourne comme une pièce, il file en un trait de lumière
    "SS_Finisher": dict(fil=0.0, lames=tuple(round(0.10 + 0.45 * i / 8, 3) for i in range(9)), CLAC=0.62, s_piece=(0.95, 1.07, 1.18, 1.335), z_trait=(1.38, 1.58)),
}
DUREES = {"KS_Sortie": 0.85, "KS_Inspect": 3.90, "KS_Attente_A": 1.00, "KS_Attente_B": 1.20, "KS_Swish_1": 0.40, "KS_Swish_2": 0.40, "KS_Clac": 0.25, "KS_Ferme": 0.20, "KS_Flip": 0.40, "KS_Tic": 0.12,
          "KS_Kill_1": 0.60, "KS_Kill_2": 0.68, "KS_Kill_3": 0.75, "KS_Kill_4": 0.85, "KS_Kill_5": 1.00, "KS_Finisher": 1.55,
          "SS_Tir": 0.62, "SS_Tir_Meca": 0.20, "SS_Vide": 0.32, "SS_Sortie": 0.85, "SS_Recharge": 2.00, "SS_Inspect": 4.40, "SS_Attente_A": 1.80, "SS_Attente_B": 1.70,
          "SS_Kill_1": 0.60, "SS_Kill_2": 0.70, "SS_Kill_3": 0.80, "SS_Kill_4": 1.00, "SS_Kill_5": 1.40, "SS_Finisher": 1.75}        # (le jeu laisse 0,5 s de plus que l'image)

# ============================================================ LA MATIÈRE : (fréquence Hz, constante de temps s, poids)
TITANE = [(612, .0075, .55), (884, .0085, .85), (1246, .0080, 1.00), (1690, .0068, .90), (2240, .0058, .70), (3060, .0045, .45)] + o.nuee_modes(301, 14, 700, 5200, .0042, .30)
HORLOGE = [(2680, .0046, .70), (3540, .0042, 1.00), (4720, .0034, .75), (6150, .0024, .40)] + o.nuee_modes(302, 10, 2100, 7600, .0026, .28)
LAME = [(2100, .058, .85), (2146, .046, .55), (2062, .036, .40), (3350, .040, .78), (3412, .032, .50), (4900, .028, .52), (4985, .021, .34), (1310, .030, .30)] \
    + o.nuee_modes(303, 16, 1400, 7400, .012, .24)
CULASSE = [(238, .016, .8), (395, .014, 1.0), (642, .011, .9), (1015, .008, .7), (1580, .006, .5), (2420, .004, .3)]
LAITON = [(1730, .013, .70), (2620, .011, 1.00), (3710, .008, .55), (5050, .005, .25)]                                # douille, mince
TRAITS = {1: ("G5",), 2: ("F5", "C6"), 3: ("C5", "G5", "D6"), 4: ("C5", "F5", "G5", "C6", "F6"), 5: ("C5", "F5", "G5", "C6", "D6", "F6", "G6")}    # l'arc s'allonge : 1, 2, 3, 5, 7 traits
CHAMBRES = ("C5", "F5", "G5", "C6", "D6", "F6")                                                                        # une chambre du barillet, une note


# ============================================================ LES PIÈCES
def lame_vibre(g, d=0.32, h=1.0, tenue=1.0, creux=0.72, cad=(64, 40), contact=.00010):
    """La lame d'acier qui vibre : ses notes, hachées par son propre battement (de 64 à 40 fois par seconde, de moins en moins creux)."""
    r = alea(g)
    t = T(d)
    y = frappe(LAME, d, r, contact, 0.35, hauteur=h, duree=tenue)
    ph = 2 * np.pi * np.cumsum(cad[1] + (cad[0] - cad[1]) * np.exp(-t / 0.09)) / SR
    return norm(y * (1 - creux * np.exp(-t / 0.16) * (0.5 - 0.5 * np.cos(ph))) * np.clip((d - t) / (0.35 * d), 0, 1))


def clac(g, h=1.0, clair=1.0, poids=1.0, lame=0.0, ecart=0.0026, rebond=0.5):
    """Le clac de SWITCHBACK : un manche de titane bute sur son goujon, l'autre 2,6 ms après. Sec, plein, fini en 25 ms."""
    r = alea(g)
    p = Piste(0.20)
    for t, a, hh in ((0, 1.0, 1.0), (ecart, 0.62, 1.07)):
        p.poser(frappe(TITANE, 0.09, r, .00013, 0.45, hauteur=h * hh), t, 0.84 * a, "titane")
        p.poser(frappe(HORLOGE, 0.06, r, .00006, 0.50, hauteur=h * hh), t, 0.74 * clair * a, "goujon")
        p.poser(o.tic_bruit(r, 1800, 8200, .00034), t, 0.42 * clair * a, "pointe")
    p.poser(o.masse(262 * h, 150 * h, .0090), 0, 0.26 * poids, "masse")
    if rebond:
        p.poser(frappe(HORLOGE, 0.05, r, .00009, 0.4, hauteur=h * 1.11, duree=0.7), 0.0172, 0.17 * rebond, "rebond")
    if lame:
        p.poser(lame_vibre(g + 1, 0.19, h, 0.6), 0.0004, lame, "lame")
    return o.tasser(p.x, 5)


def grand_clac(g, h=1.0, poids=1.0, lame=0.20):
    """LA signature : le clac, et la lame qui répond dessous une fois ouverte."""
    p = Piste(0.34)
    p.poser(clac(g, h, 1.15, poids), 0, 1.0, "clac")
    p.poser(frappe(CULASSE, 0.10, alea(g + 3), .00020, 0.35, hauteur=1.25 * h), 0, 0.22 * poids, "corps")
    p.poser(lame_vibre(g + 1, 0.33, h, 1.0, .75), 0.0006, lame, "la lame répond")
    return o.tasser(p.x, 2)


def ferme(g, h=1.0, verrou=1.0):
    """Les deux manches se rejoignent sur la lame : plus mat, plus rond ; le verrou tombe 21 ms après, tic."""
    r = alea(g)
    p = Piste(0.18)
    p.poser(frappe(TITANE, 0.10, r, .00030, 0.28, hauteur=0.80 * h, duree=1.15), 0, 1.0, "titane")
    p.poser(frappe(CULASSE, 0.10, r, .00035, 0.22, hauteur=1.3 * h), 0, 0.30, "corps")
    p.poser(o.masse(248 * h, 156 * h, .010), 0, 0.24, "masse")
    p.poser(frappe(HORLOGE, 0.05, r, .00016, 0.3, hauteur=0.80 * h), 0, 0.26, "goujons")
    p.poser(o.tic_bruit(r, 1100, 5200, .0005), 0, 0.28, "pointe")
    p.poser(tic(g + 1, 1.05 * h, 0.1), 0.021, 0.30 * verrou, "verrou")
    return o.tasser(p.x, 5)


def tic(g, h=1.0, poids=0.18, fin=1.0):
    """Une toute petite pièce d'horlogerie qui tombe à sa place."""
    r = alea(g)
    p = Piste(0.09)
    p.poser(frappe(HORLOGE, 0.06, r, .00007, 0.45, hauteur=h), 0, 1.0 * fin, "acier")
    p.poser(frappe(TITANE, 0.07, r, .00016, 0.35, hauteur=1.25 * h, duree=0.75), 0.0001, 0.52, "titane")
    p.poser(o.tic_bruit(r, 2000, 7600, .00028), 0, 0.28 * fin, "pointe")
    p.poser(o.masse(345 * h, 240 * h, .0060), 0, poids, "masse")
    return o.tasser(p.x, 4)


def paume(g, h=1.0):
    """Le manche rentre dans la paume : chair, un peu de titane."""
    r = alea(g)
    p = Piste(0.13)
    p.poser(o.paume(r, 0.11, .011, 130, 900), 0, 1.0, "chair")
    p.poser(o.masse(178 * h, 118 * h, .013), 0, 0.48, "masse")
    p.poser(frappe(TITANE[:4], 0.07, r, .0006, 0.15, hauteur=0.85 * h), 0.0005, 0.26, "titane")
    return norm(p.x)


def arc(g, d, pic, h0=0.78, h1=1.12, acier=0.42, air=1.0, chute=None, f_air=760, frisson=0.45):
    """L'arc d'argent : l'air du flip, et le souffle de la lame (le bruit passé dans ses trois notes) qui monte avec la vitesse puis redescend."""
    r = alea(g)
    n = N(d)
    h = lambda t: h0 + (h1 - h0) * np.exp(-((t - pic) / (0.55 * pic if t < pic else 0.5 * (d - pic))) ** 2)
    forme = o.cloche(n, pic, 0.96 * pic, chute or 0.30 * (d - pic))
    y = air * 0.80 * o.regler_forme(o.bruit_mobile(r, d, lambda t: f_air * h(t) ** 1.6, 0.75), forme)
    s = np.zeros(n)
    for f, a in ((2100, 1.0), (3350, .62), (4900, .34)):
        s += a * o.bruit_mobile(r, d, lambda t, f=f: f * h(t), 0.045, 0.045)
    t = T(d)
    s = o.regler_forme(s, forme ** 1.25, 0.008) * (1 - frisson * (0.5 - 0.5 * np.cos(2 * np.pi * 52 * t)))
    return norm((y + acier * s) * np.clip((n - np.arange(n)) / N(min(0.03, 0.2 * d)), 0, 1))


def axes(g, d, n0, n1, force=1.0):
    """Les axes sur leurs rondelles de bronze : un grain serré et feutré, dont la cadence suit la vitesse."""
    r = alea(g)
    p = Piste(d + 0.03)
    t = 0.0
    while t < d:
        u = t / d
        p.poser(frappe(HORLOGE[:4], 0.02, r, .00010, 0.4, hauteur=r.uniform(0.92, 1.10), duree=0.35), t, r.uniform(0.35, 1.0) * force * np.sin(np.pi * min(max(u, .06), .94)) ** .5)
        t += 1 / (n0 + (n1 - n0) * u) * r.uniform(0.75, 1.25)
    return p.x


def flip(p, t0, t1, g, gain=1.0, acier=0.42, h1=1.12, pic=None, nom="arc d'argent"):
    """Un manche vole de t0 à t1 : l'arc d'argent (sommet à `pic`, sinon aux deux tiers) et le grain des axes."""
    d = t1 - t0
    k = (pic - t0) if pic else 0.66 * d
    p.poser(arc(g, d + 0.05, k, 0.78, h1, acier, chute=0.5 * max(t1 - t0 - k, .02)), t0, G_ARC * gain, nom)
    p.poser(axes(g + 1, d * 0.96, 60, 190), t0 + 0.006, G_AXE * gain, "axes")


def diapason(f, d, r, tenue=1.0, frisson=0.35, tete=0.30, attaque=0.0006):
    """Une note d'acier : une barre (1 / 2,76 / 5,40, les deux du haut s'éteignent en un clin d'oeil), un jumeau désaccordé, et le frémissement de la lame."""
    t = T(d)
    k = (f / 800.0) ** -0.45
    y = np.zeros_like(t)
    for h, tau, a in ((1.0, .135, 1.0), (2.0, .060, .16), (2.756, .024, .34), (5.404, .009, .18)):
        if f * h < 8200:
            for e, b in ((0.0, 1.0), (r.uniform(.0022, .0042) * r.choice([-1, 1]), 0.62)):
                y += a * b * np.sin(2 * np.pi * f * h * (1 + e) * t + r.uniform(0, 0.8)) * np.exp(-t / (tau * tenue * k))
    y *= (1 - np.exp(-t / attaque)) * (1 - frisson * np.exp(-t / 0.20) * (0.5 - 0.5 * np.cos(2 * np.pi * 47 * t)))
    y = norm(y)
    if tete:
        z = frappe(HORLOGE, min(0.06, d), r, .00008, 0.4, hauteur=0.9)
        y[:len(z)] += tete * z
    return norm(y)


def trait(g, nom, d, tenue=1.0, air=0.5, lame=0.34, quinte=0.34):
    """Un trait d'argent : la lame passe (35 ms d'air et d'acier) et laisse sa note : la note, sa quinte grave ou aiguë dessous, et toute la lame qui
    frémit une octave au-dessus. Une note seule ferait « bip »."""
    r = alea(g)
    f = hz(nom)
    p = Piste(d)
    p.poser(diapason(f, d, r, tenue), 0, 1.0, "note " + nom)
    if quinte:
        p.poser(diapason(f * (1.4983 if f < 900 else 0.6674), d, r, 0.85 * tenue, 0.45, 0.0), 0.0012, quinte, "quinte")
        p.poser(diapason(f * 2.0, d, r, 0.55 * tenue, 0.5, 0.0), 0.0018, 0.5 * quinte, "octave")
    if lame:
        p.poser(lame_vibre(g + 5, min(d, 0.45), min(2 * f, 2700) / 2100, 1.5 * tenue ** 0.5, .78), 0, lame, "la lame")
    if air:
        p.poser(arc(g + 1, min(0.085, d), 0.006, 1.0, 1.25, 0.9, chute=0.018), 0, air, "l'air du trait")
    return norm(p.x)


def chien_arme(g, h=1.0):
    """Le chien s'arme : un cran, puis le plein cran 24 ms après (le coup principal : poser à t - ARME)."""
    p = Piste(0.15)
    p.poser(tic(g, 1.22 * h, 0.10), 0, 0.30, "premier cran")
    p.poser(axes(g + 1, 0.018, 180, 320), 0.003, 0.07, "ressort")
    p.poser(tic(g + 2, 0.86 * h, 0.55), ARME, 0.95, "plein cran")
    p.poser(frappe(CULASSE, 0.09, alea(g + 3), .00022, 0.3, hauteur=1.3 * h), ARME, 0.38, "carcasse")
    return norm(p.x)


def geant(g, h=1.0, poids=1.0, clair=1.0, lame=0.25):
    """Un manche de cinq studs bute : le même titane, deux tailles au-dessus. Énorme mais net : rien qui écrase, rien qui traîne."""
    r = alea(g)
    d = 0.50
    p = Piste(d)
    p.poser(frappe(TITANE, 0.30, r, .00024, 0.40, hauteur=0.46 * h, duree=2.7), 0, 0.95, "titane géant")
    p.poser(frappe(CULASSE, 0.30, r, .00030, 0.35, hauteur=0.62 * h, duree=2.2), 0, 0.70, "corps")
    p.poser(o.plongeon(176 * h, 62 * h, .070, .055, 0.34, 0.55), 0, 0.50 * poids, "masse")
    p.poser(clac(g + 1, 0.82 * h, 1.2, 0.5), 0, 0.90 * clair, "le bord net")
    p.poser(lame_vibre(g + 2, 0.48, 0.50 * h, 1.9, .70, (40, 26)), 0.001, lame, "la grande lame répond")
    return o.tasser(p.x, 4)


ARME = 0.024
G_TIC, G_ARC, G_AXE, G_PAUME = 0.36, 0.200, 0.045, 0.26         # niveaux dans un même fichier (1 = le grand clac)


def atelier_(x, g, envoi=0.07, taille=1.0):
    """Une petite pièce : un établi, des murs nus."""
    return o.dans(x, o.lieu(alea(g), 0.30 * taille, [(350, 1400, .034 * taille, 1.0), (1400, 4200, .024 * taille, .8), (4200, 8000, .012 * taille, .35)], .0012, .007), envoi)


# ============================================================ LE COUTEAU : gestes
def ks_geste(nom):
    """Un geste du couteau, d'après sa liste. Chaque pièce a son propre tirage : deux clacs ne sont jamais le même fichier recopié."""
    p = Piste(DUREES[nom])
    g = 100 + 100 * list(GESTES).index(nom)
    for i, e in enumerate(GESTES[nom]):
        q = g + 4 * i
        k = (e[3:4] if e[0] == "vol" else e[2:3]) or (1.0,)
        k = k[0]
        if e[0] == "vol":
            a, b, P = e[1], e[2], pics(e)
            p.poser(axes(q + 1, (b - a) * 0.96, 60, 190), a + 0.004, G_AXE * k, "axes")
            for j, t in enumerate(P):                                      # un souffle par passage : d'un creux à l'autre
                t0 = a if j == 0 else (P[j - 1] + t) / 2 - 0.012
                t1 = b if j == len(P) - 1 else (P[j + 1] + t) / 2 + 0.012
                t0 = min(t0, t - 0.018)
                p.poser(arc(q + 20 + j, t1 - t0 + 0.05, t - t0, 0.78, 1.12 + 0.10 * (k > 1.2), 0.42 + 0.14 * (k > 1.2), chute=0.5 * max(t1 - t, .02)), t0, G_ARC * k, "arc d'argent")
            continue
        h = 1 + 0.035 * ((i * 7) % 5 - 2)                                  # un rien plus haut, un rien plus bas
        y, a = {"verrou": lambda: (tic(q, 1.12, 0.1), 0.20), "tic": lambda: (tic(q, h), G_TIC), "clac": lambda: (clac(q, 1.04 * h, 1.0, 0.8), 0.62), "CLAC": lambda: (grand_clac(q), 1.0),
                "ferme": lambda: (ferme(q, h), 0.60), "paume": lambda: (paume(q), G_PAUME), "pose": lambda: (paume(q), 0.14), "lumiere": lambda: (lumiere(q, 0.9), 0.11)}[e[0]]()
        p.poser(y, e[1], a * k, e[0])
    p.x = atelier_(p.x, g + 99)
    return p


def lumiere(g, d, notes=("C6", "G6")):
    """Un reflet court le long de l'acier : deux notes qui apparaissent sans attaque et frémissent."""
    r = alea(g)
    p = Piste(d)
    for i, nm in enumerate(notes):
        y = diapason(hz(nm), d - 0.06 * i, r, 2.4, 0.5, 0.0, 0.030)
        p.poser(y * np.clip((d - 0.06 * i - T(d - 0.06 * i)) / 0.3, 0, 1), 0.06 * i, 1.0 - 0.35 * i)
    p.poser(arc(g + 1, 0.30, 0.10, 0.9, 1.3, 2.2, 0.15), 0, 0.28)
    return norm(p.x)


def ks_swish(v):
    """Le coup fend l'air : le corps du swish du Classic (400 à 1 100 Hz), un voile clair, puis le souffle court de la lame qui vibre encore."""
    nom = "KS_Swish_%d" % v
    d, s = DUREES[nom], INSTANTS[nom]["s_sommet"]
    r = alea(400 + 10 * v)
    n = N(d)
    fc = (800, 740)[v - 1]
    p = Piste(d)
    forme = o.cloche(n, s, s * 0.97, (0.024, 0.027)[v - 1])
    corps = o.bruit_mobile(r, d, lambda t: fc * (0.60 + 0.40 * min(max(t / s, 0), 1)) * max(0.55, np.exp(-max(t - s, 0) / 0.13)), 0.50, 0.22)
    p.poser(o.regler_forme(corps, forme), 0, 1.0, "corps")
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), 4300, 10000, 0.4), o.cloche(n, s * 0.95, s * 0.9, 0.022)), 0, (0.50, 0.32)[v - 1], "voile")
    p.poser(arc(405 + 10 * v, 0.24, 0.045, 0.85, (1.22, 1.14)[v - 1], 1.0, 0.05, 0.050), s - 0.030, 0.30, "souffle de la lame")
    p.poser(lame_vibre(407 + 10 * v, 0.28, (1.0, 0.94)[v - 1], 1.1, .8, contact=.0006) * (1 - np.exp(-T(0.28) / .006)), s + 0.006, 0.060, "elle vibre encore")
    return p


def ks_clac():
    p = Piste(DUREES["KS_Clac"])
    p.poser(grand_clac(501), 0, 1.0, "CLAC")
    p.x = atelier_(p.x, 503)
    return p


def ks_ferme():
    p = Piste(DUREES["KS_Ferme"])
    p.poser(ferme(511), 0, 1.0, "clac fermé")
    p.x = atelier_(p.x, 513)
    return p


def ks_flip():
    """Un tour complet d'un manche : il part (tic), l'air, il croise la lame (tic), il bute (clac)."""
    I = INSTANTS["KS_Flip"]
    p = Piste(DUREES["KS_Flip"])
    p.poser(tic(521, 1.08, 0.1), I["tic1"], 0.26, "il part")
    flip(p, 0.012, I["clac"], 523, 1.5, 0.55, 1.20, I["s_arc"])
    p.poser(tic(525, 0.97), I["tic2"], 0.34, "il croise la lame")
    p.poser(clac(527, 1.0, 1.0, 0.9, 0.12), I["clac"], 1.0, "clac")
    p.x = atelier_(p.x, 529)
    return p


def ks_tic():
    p = Piste(DUREES["KS_Tic"])
    p.poser(tic(531), 0, 1.0, "tic")
    p.x = atelier_(p.x, 533)
    return p


# ============================================================ LE COUTEAU : kills et finisher
def ks_kill(k):
    """La signature du rang k : 1, 2, 3, 5 puis 7 traits d'argent, d'un seul geste du poignet ; le dernier reste. Au 5 : l'éventail claque."""
    nom = "KS_Kill_%d" % k
    I, d = INSTANTS[nom], DUREES[nom]
    p = Piste(d)
    ts = I["traits"]
    for i, (t, nm) in enumerate(zip(ts, TRAITS[k])):
        der = i == len(ts) - 1
        p.poser(trait(600 + 20 * k + 2 * i, nm, d - t, 1.10 if der else 0.50, 0.42, 0.42, 0.48), t, 1.0 if der else 0.62 + 0.04 * i, "trait " + nm)
    if k >= 3:                                                            # la quinte grave porte les longs arcs
        p.poser(diapason(hz("C5"), d - ts[-1], alea(690 + k), 1.1, 0.3, 0.0), ts[-1], 0.20 + 0.08 * (k - 3), "do grave")
    if k == 5:
        p.poser(grand_clac(698, 1.0, 0.8, 0.25), I["clac"], 0.80, "l'éventail claque")
        p.poser(diapason(hz("G5"), d - I["clac"], alea(699), 1.3, 0.4, 0.0), I["clac"], 0.30, "sol")
    p.x = atelier_(p.x, 695, 0.12, 1.6)
    return p


def souffle_geant(g, d, pic, f0=190, f1=560, chute=None, acier=0.16):
    """Un manche de cinq studs traverse l'air : large, rond, avec un fil d'acier très bas au-dessus."""
    r = alea(g)
    n = N(d)
    c = lambda t: f0 * (f1 / f0) ** (np.exp(-((t - pic) / (0.5 * d)) ** 2 * 2.2))
    y = o.regler_forme(o.bruit_mobile(r, d, c, 0.95), o.cloche(n, pic, 0.97 * pic, chute or 0.35 * (d - pic)))
    y = y + acier * arc(g + 1, d, pic, 0.40, 0.62, 2.0, 0.0, chute)
    return norm(y * np.clip((n - np.arange(n)) / N(min(0.03, 0.2 * d)), 0, 1))


def ks_finisher():
    """FOLDED. Deux manches géants se referment sur la victime : clac à gauche, CLAC à droite ; deux tours ; il se rouvre : personne."""
    I = INSTANTS["KS_Finisher"]
    p = Piste(DUREES["KS_Finisher"])
    p.poser(souffle_geant(701, .20, I["s_jaillit"], 260, 760, .030), 0.0, 0.22, "il jaillit, ouvert")
    p.poser(clac(703, 0.80, 0.9, 0.7), I["tic"], 0.30, "les manches arrivent en butée")
    p.poser(souffle_geant(707, .155, .109, 210, 700, .018), I["p_gauche"] - .109, 0.24, "le manche de gauche")
    p.poser(geant(705, 1.14, 0.75, 0.9, 0.16), I["clac"], 0.72, "clac (gauche)")
    p.poser(souffle_geant(709, .125, .082, 240, 760, .016), I["p_droite"] - .082, 0.22, "le manche de droite")
    p.poser(geant(711, 0.96, 1.05, 1.0, 0.26), I["CLAC"], 1.0, "CLAC (droite)")
    p.poser(diapason(hz("G6"), .22, alea(713), .55, .4, .5), I["reflet"], 0.085, "un reflet au bout de la lame")
    for i, t in enumerate(I["s_tours"]):                                   # deux tours : quatre demi-tours de plus en plus lents, le dernier finit sur l'ouverture
        m = (.056, .046, .054)[i]
        p.poser(souffle_geant(715 + 2 * i, (.12, .12, .19)[i], m, 300, (1020, 940, 820)[i], (.020, .022, .040)[i]), t - m, (.36, .34, .28)[i], "demi-tour")
    p.poser(geant(723, 1.22, 0.55, 1.2, 0.30), I["OUVRE"], 0.84, "il se rouvre")
    p.poser(grand_clac(727, 0.92, 0.8, 0.30), I["OUVRE"], 0.50, "il se rouvre : la lame")
    p.poser(souffle_geant(731, .16, .11, 260, 760, .02), I["referme"] - .115, 0.12, "il se referme à la volée")
    p.poser(ferme(741, 0.84, 1.0), I["referme"], 0.34, "il se referme")
    p.poser(arc(743, .30, .17, .55, .95, 1.1, .8, .06), I["s_part"] - .17, 0.13, "il s'en va")
    p.x = atelier_(p.x, 745, 0.14, 2.2)
    return p


# ============================================================ LE SHERIFF
def tir():
    """Une détonation sèche et claire, serrée comme un mécanisme ; la lame-canon vibre derrière ; clac (0,045), clac (0,095) : les deux bras font leur flip."""
    p = Piste(0.62)
    r = alea(1001)
    p.poser(o.onde_de_choc(.00040, hi=9500), 0, 0.90, "onde de choc")
    p.poser(norm(o.etages(r, 0.30, [(4600, 9500, .0120, 1.45), (1900, 4600, .0115, 1.35), (800, 1900, .0110, .90), (280, 800, .0120, .62), (90, 280, .015, .42)])), 0, 1.22, "déflagration")
    p.poser(o.plongeon(205, 90, .030, .019, 0.20, 0.40), 0, 0.56, "coup")
    p.poser(frappe(CULASSE, 0.16, r, .00014, 0.5), 0, 0.50, "culasse")
    p.poser(lame_vibre(1003, 0.46, 1.0, 1.45, .82, (58, 30)), 0.0012, 0.98, "la lame vibre")
    for t in (0.045, 0.095):                                               # le son se retient 8 ms avant chaque clac : c'est ce creux qui le rend net
        p.x *= 1 - 0.72 * np.exp(-((T(0.62)[:len(p.x)] - (t - 0.0055)) / 0.0045) ** 2)
    # les deux clacs sont des clacs, pas deux autres coups de feu : rien sous 500 Hz, et 6 dB sous la détonation
    p.poser(o.causal(clac(1005, 1.08, 1.45, 0.2, 0.22), 520), 0.045, 1.02, "clac 1")
    p.poser(o.causal(clac(1007, 0.93, 1.30, 0.3, 0.26), 430), 0.095, 0.94, "clac 2")
    piece = o.lieu(alea(1009), 0.40, [(300, 1200, .050, .8), (1200, 3200, .040, 1.0), (3200, 7000, .024, .6)], .0015, .006)
    p.x = o.dans(p.x, piece, 0.22)
    return p


def ss_meca():
    """Le chien s'abat, le barillet indexe 4 ms après ; à 0,120 le chien se réarme."""
    p = Piste(DUREES["SS_Tir_Meca"])
    p.poser(clac(1101, 1.10, 1.0, 0.7, rebond=0.3), 0, 1.0, "chien abattu")
    p.poser(tic(1103, 0.92, 0.3), 0.0042, 0.40, "index du barillet")
    p.poser(chien_arme(1105), INSTANTS["SS_Tir_Meca"]["arme"] - ARME, 0.74, "chien réarmé")
    p.x = atelier_(p.x, 1109)
    return p


def ss_vide():
    """Un clic sec, et un des deux bras qui frémit sur sa vis pour rien."""
    p = Piste(DUREES["SS_Vide"])
    p.poser(tic(1201, 0.94, 0.30), 0, 1.0, "clic sec")
    p.poser(frappe(CULASSE, 0.10, alea(1202), .0004, 0.2, hauteur=1.7), 0.0004, 0.24, "chambre vide")
    t = INSTANTS["SS_Vide"]["frisson"]
    for i, (dt, a) in enumerate(((0, .26), (.021, .15), (.038, .09), (.052, .05))):
        p.poser(tic(1203 + i, 1.16 + 0.03 * i, 0.1), t + dt, a, "le bras frémit")
    p.x = atelier_(p.x, 1209)
    return p


def ss_sortie():
    """Les deux bras font un tour complet pendant que l'arme monte : tic, l'arc d'argent, CLAC, calée ; le chien."""
    I = INSTANTS["SS_Sortie"]
    p = Piste(DUREES["SS_Sortie"])
    p.poser(tic(1301, 1.04, 0.2), I["tic"], 0.26, "les bras se libèrent")
    flip(p, I["tic"] + 0.02, I["CLAC"] - 0.004, 1303, 1.55, 0.60, 1.25, I["s_arc"])
    p.poser(grand_clac(1305, 0.94, 1.15, 0.26), I["CLAC"], 1.0, "CLAC")
    p.poser(paume(1309, 0.95), I["CLAC"] + 0.001, 0.42, "calée en main")
    p.poser(chien_arme(1311), I["chien"] - ARME, 0.52, "chien armé")
    p.x = atelier_(p.x, 1315, 0.10)
    return p


def ss_recharge():
    """Loquet ; six douilles ; six cartouches, une note d'acier chacune ; FERMÉ ; les bras font leur tour, clac ; le chien."""
    I = INSTANTS["SS_Recharge"]
    p = Piste(DUREES["SS_Recharge"])
    p.poser(clac(1401, 1.02, 0.8, 0.8), I["loquet"], 0.50, "loquet")
    p.poser(axes(1402, 0.11, 110, 60), I["loquet"] + 0.03, 0.035, "le barillet bascule")
    p.poser(ferme(1403, 1.05, 0.3), I["loquet"] + 0.145, 0.20, "butée du barillet")
    r = alea(1405)
    for i, t in enumerate(I["douilles"]):
        h = (1.0, 1.12, 0.93, 1.19, 1.05, 0.97)[i]
        y = Piste(0.14)
        y.poser(frappe(LAITON, 0.11, r, .00013, 0.4, hauteur=h), 0, 1.0)
        y.poser(tic(1410 + i, 1.1 * h, 0.2), 0, 0.45)
        y.poser(frappe(LAITON, 0.07, r, .00014, 0.35, hauteur=1.04 * h, duree=0.6), 0.026 + 0.005 * r.random(), 0.30)
        p.poser(norm(y.x), t, (0.26, 0.21, 0.25, 0.20, 0.22, 0.18)[i], "douille")
    for i, t in enumerate(I["cartouches"]):
        y = Piste(0.26)
        y.poser(tic(1420 + i, 0.94 + 0.02 * i, 0.55), 0, 1.0)
        y.poser(diapason(hz(CHAMBRES[i]), 0.25, r, 0.42, 0.3, 0.0), 0.0006, 0.55)
        p.poser(norm(y.x), t, 0.34 + 0.012 * i, "cartouche " + CHAMBRES[i])
    p.poser(grand_clac(1441, 0.86, 1.35, 0.20), I["FERME"], 1.0, "FERMÉ")
    flip(p, I["FERME"] + 0.02, I["clac"], 1445, 1.40, 0.55, 1.20, I["s_arc"])
    p.poser(clac(1447, 1.06, 1.05, 0.7, 0.10), I["clac"], 0.52, "les bras se recouchent")
    p.poser(chien_arme(1451), I["chien"] - ARME, 0.50, "chien armé")
    p.x = atelier_(p.x, 1455, 0.08)
    return p


def ss_inspect():
    I = INSTANTS["SS_Inspect"]
    p = Piste(DUREES["SS_Inspect"])
    p.poser(arc(1501, 0.36, 0.17, 0.7, 0.9, 0.12), I["leve"] - 0.17, 0.09, "on lève")
    p.poser(tic(1503, 0.95, 0.6), I["leve"], 0.24, "l'arme tourne dans la main")
    p.poser(tic(1505, 1.14, 0.1), I["verrou"], 0.20, "verrou")
    flip(p, I["verrou"] + 0.02, I["clac1"], 1507, 0.83, 0.5, 1.12, I["s_arc1"])
    p.poser(clac(1509, 1.05, 1.0, 0.8, 0.10), I["clac1"], 0.64, "premier bras")
    flip(p, I["clac1"] + 0.03, I["clac2"], 1511, 0.89, 0.55, 1.18, I["s_arc2"])
    p.poser(clac(1513, 0.96, 1.05, 1.0, 0.14), I["clac2"], 0.74, "second bras")
    p.poser(lumiere(1515, 0.85, ("C6", "G6")), I["lumiere"], 0.09, "la lumière glisse sur la lame-canon")
    p.poser(arc(1517, 0.56, 0.33, 0.62, 0.92, 0.20, 1.0, 0.07, 620), I["s_tour"] - 0.33, 0.14, "le tour")
    p.poser(paume(1519, 0.95), I["paume"], 0.34, "paume")
    r = alea(1521)
    for i, t in enumerate(I["crans"]):
        y = Piste(0.20)
        y.poser(tic(1523 + i, 1.08 - 0.025 * i, 0.4), 0, 1.0)
        y.poser(diapason(hz(CHAMBRES[i]), 0.19, r, 0.35, 0.3, 0.0), 0.0006, 0.32)
        p.poser(norm(y.x), t, 0.24 + 0.018 * i, "cran " + CHAMBRES[i])
    flip(p, I["crans"][-1] + 0.10, I["CLAC"] - 0.004, 1531, 1.06, 0.65, 1.28, I["s_arc3"])
    p.poser(grand_clac(1533, 0.95, 1.1, 0.26), I["CLAC"], 1.0, "CLAC : les deux bras ensemble")
    p.poser(paume(1537, 0.95), I["calee"], 0.32, "calée")
    p.poser(tic(1539, 0.9, 0.5), I["calee"], 0.16, "calée, métal")
    p.x = atelier_(p.x, 1541, 0.09)
    return p


def ss_attente(v):
    I = INSTANTS["SS_Attente_" + v]
    p = Piste(DUREES["SS_Attente_" + v])
    if v == "A":                                                          # un bras s'ennuie : il fait un tour tout seul, puis se recale
        p.poser(tic(1601, 1.05), I["tic"], 0.36, "tic")
        flip(p, I["tic"] + 0.03, I["clac"], 1603, 1.5, 0.45, 1.05, I["s_arc"])
        p.poser(clac(1605, 1.02, 0.9, 0.8, 0.14), I["clac"], 0.95, "clac")
        p.poser(tic(1607, 0.92), I["tic2"], 0.34, "il se recale")
    else:                                                                 # les deux bras battent la mesure, comme une montre ; la lame chante à peine
        for i, t in enumerate(I["tics"]):
            p.poser(tic(1611 + i % 2, (1.08, 0.92)[i % 2], 0.35), t, (0.92, 1.0)[i % 2], "tic-tac")
        p.poser(lumiere(1617, 0.55, ("G5", "D6")), I["chante"], 0.14, "la lame chante")
        p.poser(trait(1619, "G5", 0.45, 0.8, 0.4, 0.5, 0.5), I["chante"], 0.34, "la lame chante")
    p.x = atelier_(p.x, 1621, 0.09)
    return p


def ss_kill(k):
    """Un coup d'acier, plein, et l'éventail qui s'ouvre d'un geste : 1, 2, 3, 5, 7 traits à un quarantième de seconde. Au 5, il claque en se refermant."""
    nom = "SS_Kill_%d" % k
    I, d = INSTANTS[nom], DUREES[nom]
    g = 1700 + 40 * k
    p = Piste(d)
    f = 0.80 + 0.05 * k
    p.poser(o.plongeon(168, 70, .055, .040 + .005 * k, 0.34, 0.5), 0, (0.48 if k == 2 else 0.56) * f, "coup")
    p.poser(frappe(CULASSE, 0.20, alea(g), .00022, 0.35, duree=1.3), 0, 0.50 * f, "corps")
    p.poser(clac(g + 1, 1.0, 1.3, 0.5), 0, (0.80 if k == 2 else 0.95) * f, "clac")
    p.poser(lame_vibre(g + 2, 0.40, 1.0, 1.6, .80), 0.0008, 0.46 * f, "la lame vibre")
    ts = (0.0,) + (tuple(I["p_traits"]) if "p_traits" in I else (I["p_trait"],) if "p_trait" in I else ())
    for i, (t, nm) in enumerate(zip(ts, TRAITS[k])):
        der = i == len(ts) - 1
        p.poser(trait(g + 3 + 2 * i, nm, d - t, 1.25 if der else 0.75, 0.55, 0.46, 0.50), t, ((0.80 if der else 0.50) + 0.02 * k) * (0.72 if k == 5 else 1.25 if k == 2 else 1), "trait " + nm)
    if k >= 2:
        p.poser(diapason(hz("C5"), d, alea(g + 20), 1.3, 0.3, 0.0), 0.0, 0.16 + 0.05 * k, "do grave")
    if k == 5:
        t = I["CLAC"]
        p.poser(geant(g + 21, 1.30, 0.80, 1.3, 0.24), t, 1.20, "l'éventail se referme")
        for nm, a in (("C5", .40), ("G5", .46), ("C6", .34), ("D6", .26), ("G6", .16)):
            p.poser(diapason(hz(nm), d - t, alea(g + 25 + len(nm) + int(10 * a)), 1.9, 0.45, 0.0, 0.004), t + 0.002, a, "l'accord d'acier")
    p.x = atelier_(p.x, g + 35, 0.14, 1.8)
    return p


def ss_finisher():
    """FANNED OUT. Le fil d'argent ; neuf lames, neuf tics de plus en plus aigus ; l'éventail se referme d'un coup ; il tourne comme une pièce ; un trait de lumière."""
    I = INSTANTS["SS_Finisher"]
    d = DUREES["SS_Finisher"]
    p = Piste(d)
    p.poser(arc(1901, 0.16, 0.012, 1.05, 1.35, 2.0, 0.3, 0.035), 0, 0.34, "le fil d'argent")
    p.poser(tic(1902, 1.15, 0.2), 0, 0.44, "le fil s'allume")
    r = alea(1903)
    n = len(I["lames"])
    for i, t in enumerate(I["lames"]):                                     # une lame s'ouvre : tic d'horlogerie, un souffle d'acier, et sa note, toujours plus haut
        h = 0.72 * 2 ** (1.15 * i / (n - 1))
        p.poser(tic(1910 + i, h, 0.35), t, 0.50 + 0.025 * i, "lame %d" % (i + 1))
        p.poser(arc(1920 + i, 0.075, 0.010, h, 1.18 * h, 0.9, 0.4, 0.016), t, 0.17, "souffle de lame")
        p.poser(diapason(620 * h ** 1.15, 0.22, r, 0.50, 0.4, 0.0), t, 0.20, "elle sonne")
    t = I["CLAC"]                                                          # il se referme : les neuf tics à l'envers en 52 ms, puis le claquement
    for i in range(9):
        u = i / 8
        p.poser(tic(1935 + i, 1.55 - 0.75 * u, 0.2), t - 0.056 + 0.050 * u ** 0.8, 0.16 + 0.16 * u, "il se replie")
    p.poser(geant(1945, 1.18, 1.0, 1.15, 0.30), t, 1.0, "CLAC")
    for i, t1 in enumerate(I["s_piece"]):                                  # il tourne comme une pièce : tranche, plat, tranche ; de plus en plus serré
        k = 1 - 0.13 * i
        p.poser(arc(1951 + i, 0.15 - 0.012 * i, 0.060 - 0.004 * i, 0.78 + 0.05 * i, 1.05 + 0.08 * i, 1.1, 0.8, 0.026, 640 + 60 * i), t1 - 0.060 + 0.004 * i, 0.34 * k, "il tourne")
        p.poser(diapason(hz("C6") * 2 ** (i / 12 * 2), 0.16, r, 0.55, 0.5, 0.0, 0.012), t1 - 0.012, 0.085 * k, "un éclat à chaque face")
    a, b = I["z_trait"]
    L = d - a
    u = np.clip(T(L) / (b - a), 0, 1.3)
    y = o.bruit_mobile(r, L, lambda s: 1500 * 2.6 ** min(max(s / (b - a), 0), 1.2), 0.07, 0.05)
    p.poser(norm(y * np.sin(np.pi * np.clip(u / 1.3, 0, 1)) ** 1.2), a, 0.16, "un trait de lumière")
    p.poser(diapason(hz("G6"), L - 0.10, r, 1.2, 0.5, 0.0, 0.020) * np.linspace(1, 0, N(L - 0.10)) ** 0.5, a + 0.10, 0.075, "et rien")
    p.x = atelier_(p.x, 1965, 0.13, 2.0)
    return p


SONS = {**{nom: (lambda nom=nom: ks_geste(nom)) for nom in GESTES}, "KS_Swish_1": lambda: ks_swish(1), "KS_Swish_2": lambda: ks_swish(2),
        "KS_Clac": ks_clac, "KS_Ferme": ks_ferme, "KS_Flip": ks_flip, "KS_Tic": ks_tic, **{"KS_Kill_%d" % k: (lambda k=k: ks_kill(k)) for k in range(1, 6)}, "KS_Finisher": ks_finisher,
        "SS_Tir": tir, "SS_Tir_Meca": ss_meca, "SS_Vide": ss_vide, "SS_Sortie": ss_sortie, "SS_Recharge": ss_recharge, "SS_Inspect": ss_inspect,
        "SS_Attente_A": lambda: ss_attente("A"), "SS_Attente_B": lambda: ss_attente("B"), **{"SS_Kill_%d" % k: (lambda k=k: ss_kill(k)) for k in range(1, 6)}, "SS_Finisher": ss_finisher}

# ============================================================ NIVEAUX
# couteau : crête fixe, et `jeu` = ce qu'on veut entendre en jeu (mêmes valeurs que le WINGBEAT et le LAST TRAIN, calées sur le Classic) -> volume conseillé
# Sheriff : les mêmes chiffres que Reckoning, Pirate, Mosquito et Last Train, rôle par rôle
VOL_KILL = 0.85
_G = dict(crete=-1.5, pointes=3.5, queue=0.03)
NIVEAUX = {
    "KS_Sortie": dict(_G, jeu=("m100", -17.0)), "KS_Inspect": dict(_G, jeu=("m100", -18.5)), "KS_Attente_A": dict(_G, jeu=("m100", -28.0)), "KS_Attente_B": dict(_G, jeu=("m100", -28.0)),
    "KS_Swish_1": dict(crete=-3.0, pointes=0, hi=12000, queue=0.06, jeu=("m100", -19.4)), "KS_Swish_2": dict(crete=-3.0, pointes=0, hi=12000, queue=0.06, jeu=("m100", -19.4)),
    "KS_Clac": dict(_G, jeu=("m100", -19.0)), "KS_Ferme": dict(_G, jeu=("m100", -21.0)), "KS_Flip": dict(_G, jeu=("m100", -21.0)), "KS_Tic": dict(_G, jeu=("m100", -27.0)),
    **{"KS_Kill_%d" % k: dict(mesure="m400", valeur=(-19.0, -18.1, -17.3, -16.6, -16.0)[k - 1] - db(VOL_KILL), crete=-1.0, pointes=3.0, queue=0.10, clair=2.5, jeu=("m400", None, VOL_KILL)) for k in range(1, 6)},
    "KS_Finisher": dict(mesure="m400", valeur=-13.4, crete=-1.0, pointes=3.5, queue=0.10, pousse=6.0, jeu=("m400", -10.4)),
    "SS_Tir": dict(mesure="s300", valeur=-12.3, crete=-1.0, pointes=2.0, hi=9800, queue=0.08, pousse=14, limite=False, clair=3.0),
    "SS_Tir_Meca": dict(mesure="m100", valeur=-16.7, crete=-1.0, pointes=3.0),
    "SS_Vide": dict(mesure="m100", valeur=-18.1, crete=-1.5, pointes=4.0, queue=0.04),
    "SS_Sortie": dict(mesure="sonie", valeur=-20.1, crete=-1.0, pointes=3.0, pousse=6.0),
    "SS_Recharge": dict(mesure="sonie", valeur=-23.0, crete=-1.0, pointes=3.5),
    "SS_Inspect": dict(mesure="m100", valeur=-14.8, crete=-1.5, pointes=4.0),
    "SS_Attente_A": dict(mesure="m400", valeur=-17.0, crete=-2.0, pointes=4.0, pousse=6.0), "SS_Attente_B": dict(mesure="m400", valeur=-17.0, crete=-2.0, pointes=4.0, pousse=6.0),
    **{"SS_Kill_%d" % k: dict(mesure="m400" if k == 5 else "s400", valeur=(-13.9, -12.4, -11.2, -10.2, -8.9)[k - 1], crete=-1.0, pointes=5.0, queue=0.14, pousse=8.0, clair=2.5) for k in range(1, 6)},
    "SS_Finisher": dict(mesure="m400", valeur=-13.2, crete=-1.0, pointes=3.0, queue=0.10, pousse=6.0),
}
DITS = {
    "KS_Sortie": "Le verrou saute, un manche passe par le haut (arc d'argent), tic, la lame sort, CLAC, la paume.",
    "KS_Inspect": "L'inspection : deux flips, il s'ouvre en V, une lumière court sur l'acier, il se referme, repart, CLAC.",
    "KS_Attente_A": "Une petite figure : tic, l'air, clac fermé.", "KS_Attente_B": "Tic, tac, un tour, clac.",
    "KS_Swish_1": "Premier coup : l'air du Classic, puis le souffle court de la lame.", "KS_Swish_2": "Deuxième coup, un peu plus grave.",
    "KS_Clac": "Isolé : le grand clac d'ouverture.", "KS_Ferme": "Isolé : les deux manches se rejoignent, le verrou tombe.", "KS_Flip": "Isolé : un tour complet d'un manche.", "KS_Tic": "Isolé : le petit tic.",
    "KS_Kill_1": "Un trait (sol).", "KS_Kill_2": "Deux traits.", "KS_Kill_3": "Trois traits.", "KS_Kill_4": "Cinq traits.", "KS_Kill_5": "L'éventail complet, sept traits, et il claque.",
    "KS_Finisher": "FOLDED : le couteau géant jaillit ouvert, clac à gauche, CLAC à droite, deux tours, il se rouvre : personne ; il se referme à la volée et s'en va.",
    "SS_Tir": "Le tir complet : détonation sèche et claire, la lame-canon vibre, clac, clac.", "SS_Tir_Meca": "Le chien s'abat, le barillet indexe ; le chien se réarme.",
    "SS_Vide": "Un clic sec, un bras qui frémit pour rien.", "SS_Sortie": "Les bras font un tour complet, CLAC, calée, le chien.",
    "SS_Recharge": "Loquet, six douilles, six cartouches (do fa sol do ré fa, en acier), FERMÉ, le flip des bras, clac, le chien.",
    "SS_Inspect": "On lève, chaque bras fait son flip, une lumière sur le canon, le tour, la paume, six crans, les deux bras ensemble, CLAC, calée.",
    "SS_Attente_A": "Un bras fait un tour tout seul, puis se recale.", "SS_Attente_B": "Les deux bras battent la mesure comme une montre ; la lame chante.",
    "SS_Kill_1": "Un coup d'acier et un trait.", "SS_Kill_2": "Deux traits.", "SS_Kill_3": "Trois traits.", "SS_Kill_4": "Cinq traits.", "SS_Kill_5": "Sept traits d'un geste, l'éventail se referme, l'accord d'acier.",
    "SS_Finisher": "FANNED OUT : le fil d'argent, neuf lames de plus en plus aiguës, l'éventail claque d'un coup, il tourne comme une pièce, un trait de lumière.",
}


def fiches(at, X, C):
    L = []
    ks = ["KS_Kill_%d" % k for k in range(1, 6)]
    if all(k in X for k in ks) and os.path.exists(o.KILL_COMMUN):
        kc = o.lire(o.KILL_COMMUN) * o.KILL_VOLUME * o.REGLAGE
        L += ["## Couteau : la signature par-dessus le son de kill commun (volume %.2f pour les cinq, réglage 0,8)" % VOL_KILL, "", "| Rang | Sonie du kill commun (400 ms) | Sonie de la signature | Écart | Crête de la somme | La dernière note ressort de |", "|---|---|---|---|---|---|"]
        for k in range(1, 6):
            s = X[ks[k - 1]] * VOL_KILL * o.REGLAGE
            t, f = INSTANTS[ks[k - 1]]["traits"][-1], hz(TRAITS[k][-1])
            L.append("| %d | %.1f | %.1f | %.1f dB | %.1f | %.0f dB |" % (k, o.sonie_max(kc, .4), o.sonie_max(s, .4), o.sonie_max(s, .4) - o.sonie_max(kc, .4), db(np.abs(o.additionner(kc, s)).max()),
                     o.niveau(s, t, t + .06, .95 * f, 1.05 * f) - o.niveau(kc, t, t + .06, .95 * f, 1.05 * f)))
        L.append("")
    ss = ["SS_Kill_%d" % k for k in range(1, 6)]
    if all(k in X for k in ss):
        L += ["## Sheriff : la série de kills monte", "", "| | 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|"]
        for lib, fn in (("sonie des 400 premières ms", lambda x: "%.1f" % o.MESURES["s400"](x)), ("400 ms les plus fortes", lambda x: "%.1f" % o.sonie_max(x, .4)), ("énergie totale", lambda x: "%.1f" % o.energie_k(x)),
                        ("centre du spectre (Hz)", lambda x: "%d" % o.centre(x))):
            L.append("| %s | %s |" % (lib, " | ".join(fn(X[k]) for k in ss)))
        L.append("")
    return L + BRANCHER


BRANCHER = """## Pour brancher

- **Un fichier par geste, lancé à 0,000 s** du geste, du kill ou du finisher. Les finishers du jeu laissent 0,5 s de plus que l'image : `SS_Finisher` dure 1,75 s pour 1,60 s d'image.
- **Tir.** `SS_Tir` est complet à lui seul, au même volume que les tirs des autres skins. Par-dessous, la vraie détonation (pistolet sec et clair) :
  **6 dB sous lui en sonie des 300 premières ms** (entre -5 et -7). Essai fait avec une détonation FABRIQUÉE aux chiffres du pilote, pas avec le vrai fichier : à -5 dB le second clac
  (0,095 s) ressort 6 fois sur 6 et le premier (0,045 s) 4 fois sur 6 ; à -3 dB, 3 fois sur 6. Ensemble ils font +1,5 dB de sonie et dépassent 0 dB de crête (+2) :
  baisser les deux du même nombre de dB, ou le tir paraîtra plus fort que ceux des autres skins.
- **Couteau.** `Volume` = volume conseillé du tableau (le réglage général 0,8 du jeu est déjà compté). Les cinq kills ont le même `Volume` : la montée est dans les fichiers.
- **Coups dans l'air** : le souffle est au plus fort à 0,045 s du fichier. La lame passe au centre de l'écran à 0,110 s (coup 1) et 0,105 s (coup 2) : lancer `KS_Swish_1` à **0,065 s** du
  coup et `KS_Swish_2` à **0,060 s**.
- **Clacs isolés** (`KS_Clac`, `KS_Ferme`, `KS_Flip`, `KS_Tic`) : pour un geste qui s'interrompt, la boutique, une caisse. Ils sont déjà DANS la sortie, l'inspection et les attentes : ne pas les ajouter.
- **SS_Inspect, SS_Attente_A, SS_Attente_B** : les instants sont une proposition (contacts.json) ; les gestes du Sheriff s'y calent, ou on change `INSTANTS` et on relance.""".split("\n")
AT = o.Atelier(ICI, SONS, DUREES, INSTANTS, NIVEAUX, DITS, "Sons de SWITCHBACK (couteau KS_, Sheriff SS_) : `audio/skins_v2/switchback/switchback_sons.py`", fiches=fiches)

if __name__ == "__main__":
    AT.lancer(sys.argv[1:], os.path.abspath(__file__))
