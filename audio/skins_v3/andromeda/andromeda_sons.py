# -*- coding: utf-8 -*-
"""
SIX SHOTS : les sons d'ANDROMEDA (MYTHIC) recalés sur ses gestes à la VRAIE vitesse (skins v3). Mêmes timbres qu'avant : ils viennent du script en service,
audio/skins_v2/andromeda/andromeda_sons.py, chargé ici sans rien y changer. 100 % synthèse numpy, aucun enregistrement, aucune mélodie.

  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B audio/skins_v3/andromeda/andromeda_sons.py [noms...]
      sans nom : tout, puis SONS.md et contacts.json     [--couches]  [--sans-md]  [--md]   (comme le script de la v2)

CE QUI CHANGE : seulement les sons qui suivent un geste. Le reste (tir, kills, finishers, clic à vide, mécanique) garde le fichier de la v2, déjà en ligne.
  - plus de planète, plus d'anneaux qui orbitent, plus de gyroscope : le karambit ET le revolver tournent autour de leur anneau (le bord du verre chante) ;
  - la GRIFFE du Sheriff claque (acier, laque, un éclat de verre) ;
  - plus serré, plus sec : le ciel (réverbération) est deux fois plus court, la cale s'éteint en un dixième de seconde, rien ne traîne après le geste.
POUR DÉPLACER UN MOMENT : il suffit de relancer, les moments sont relus dans contacts.json. Rien d'autre.
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.join(os.path.dirname(os.path.dirname(ICI)), "skins_v2", "andromeda")
_s = importlib.util.spec_from_file_location("andromeda_v2", os.path.join(V2, "andromeda_sons.py"))
v2 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(v2)
o = v2.o
SR, N, T, db, lin, alea, norm, hz = o.SR, o.N, o.T, o.db, o.lin, o.alea, o.norm, o.hz
Piste, frappe = o.Piste, o.frappe
sys.path.insert(0, os.path.dirname(ICI))
import commun  # noqa: E402

# ============================================================ LES GESTES : ce qui se passe, dans l'ordre (secondes depuis le début du fichier).
# Lues dans docs/skins_v3/gestes/andromeda/{couteau,sheriff}/contacts.json (commun.py) ; les lignes ci-dessous ne servent que si ce fichier manque.
#   ("tour", début, fin, force)   l'arme tourne autour de son anneau : il chante, l'air passe       ("roule", début, fin, force)  le poignet roule, sans élan
#   ("air", sommet, force)        la main se déplace
#   ("GRIFFE", instant, force)    la griffe du Sheriff claque, ouverte                              ("griffe", instant, force)    elle claque, repliée
#   ("crans", (instants), force)  le barillet tourne : une chambre, une note
#   (pièce, instant, force)       cale (l'anneau s'arrête net sur le doigt), CALE (l'arme est en main), pose, or, etoile, chien         (force : 1 si on ne dit rien)
GESTES = {
    "KA_Sortie": [("air", .03, .8), ("tour", .03, .365, 1.5), ("CALE", .50, 1.1), ("etoile", .56, .8)],
    "KA_Inspect": [("air", .069, .7), ("air", .235, .8), ("tour", .278, .566, 1.35), ("cale", .606), ("pose", .774), ("etoile", 1.10, .6), ("etoile", 1.32, .6), ("etoile", 1.54, .6), ("etoile", 1.76, .6),
                   ("air", 2.138, .8), ("tour", 2.304, 2.653, 1.5), ("CALE", 2.848, 1.1), ("etoile", 3.17, .8)],
    "KA_Attente_A": [("air", .08, .8), ("tour", .284, .634, 1.3), ("CALE", .828), ("etoile", .98), ("etoile", 1.05)],
    "KA_Attente_B": [("air", .22, 1.0), ("cale", .33, .8), ("etoile", .46), ("etoile", .54), ("etoile", .62), ("air", .91, .9), ("CALE", 1.02)],
    "KA_Tour": [("tour", .05, .29, 2.0), ("cale", .35, 1.3)],
    "SA_Sortie": [("tour", .05, .36, 1.5), ("GRIFFE", .33, .8), ("CALE", .40), ("chien", .50)],
    "SA_Inspect": [("air", .14, .7), ("GRIFFE", .55), ("etoile", .80, .6), ("crans", (1.20, 1.25, 1.31, 1.38, 1.46, 1.56)), ("tour", 1.85, 2.30, 1.3), ("griffe", 2.42, .8), ("CALE", 2.65)],
    "SA_Attente_A": [("tour", .30, .72, 1.3), ("cale", .76, 1.2)],
    "SA_Attente_B": [("GRIFFE", .42), ("griffe", .80, .9)],
}
DUREES = {"KA_Sortie": .68, "KA_Inspect": 3.30, "KA_Attente_A": 1.30, "KA_Attente_B": 1.50, "KA_Tour": .50, "KA_Swish_1": .32, "KA_Swish_2": .32,
          "SA_Recharge": 2.00, "SA_Sortie": .62, "SA_Inspect": 3.00, "SA_Attente_A": 1.30, "SA_Attente_B": 1.20}
PIECES = ("tour", "lent", "roule", "air", "GRIFFE", "griffe", "crans", "cale", "CALE", "pose", "or", "etoile", "chien")
for _arme in ("couteau", "sheriff"):                                # les vrais moments, quand l'agent des gestes les a écrits ; les lignes du dessus ne servent que de secours
    commun.recopier("andromeda", _arme, GESTES, DUREES, PIECES)
VOISINES = ("Bb5", "D6", "F6", "A6")                              # plusieurs étoiles de suite : elles montent ; seule : si b 6


def instants_geste(liste):
    def cle(e):
        return {"tour": "z_tour", "lent": "z_lent", "roule": "z_roule", "air": "s_air"}.get(e[0], e[0])
    L, n, d = [cle(e) for e in liste], {}, {}
    for e, c in zip(liste, L):
        n[c] = n.get(c, 0) + 1
        d[c if L.count(c) == 1 else "%s%d" % (c, n[c])] = tuple(e[1:3]) if c[:2] == "z_" else e[1]
    return d


INSTANTS = {**{nom: instants_geste(liste) for nom, liste in GESTES.items()}, "KA_Swish_1": dict(s_sommet=.045), "KA_Swish_2": dict(s_sommet=.045),
            "SA_Recharge": {**{c: v for c, v in v2.INSTANTS["SA_Recharge"].items() if c != "s_ciel"}, "griffe": 1.499}}       # le mécanisme ne change pas ; la griffe claque au lieu du ciel qui respire


# ============================================================ PLUS SEC
def couper(y, tenue=.05, chute=.035):
    """Le son tient `tenue`, puis s'éteint : la fin du geste est nette."""
    t = np.arange(len(y)) / SR
    return y * np.exp(-np.maximum(t - tenue, 0) / chute)


def sec_sous_le_ciel(x, g, envoi=.07):
    return o.dans(x, v2.ciel(g, .24, .042, .35, .012), envoi)


def cale(g, h=1.0, k=1.0, grand=True):
    """LA signature de la v2 (laque, or, grand grave, verre), qui s'éteint en un dixième de seconde."""
    return couper(v2.cale(g, h, .29 if grand else .24, .15, .46, 1.15), .042 if grand else .036, .028 if grand else .026) * k


def griffe(g, ouvre=True):
    """La griffe claque : acier trempé sur laque, l'anneau d'or répond ; ouverte, un éclat de verre au bout (si b, fa) ; repliée, c'est mat."""
    r = alea(g)
    p = Piste(.30)
    p.poser(frappe(v2.ACIER, .09, r, .00008, .5, hauteur=1.0 if ouvre else .86), 0, 1.0, "acier")
    p.poser(frappe(v2.SATIN, .14, r, .00016, .42, hauteur=1.18 if ouvre else 1.02), 0, .95, "laque")
    p.poser(o.tic_bruit(r, 1600, 7600, .0004), 0, .44, "pointe")
    p.poser(o.masse(232, 122, .010), 0, .34, "masse")
    p.poser(v2.or_(g + 1, 1.18 if ouvre else .95, .6), .0024, .40, "or")
    p.poser(v2.meca(g + 2, 1.22, .2, 1.1), .0074, .48, "le cran")
    if ouvre:
        for i, (nm, a) in enumerate((("Bb6", .26), ("F7", .13))):
            p.poser(v2.verre(hz(nm), .22, r, .36, tic=0), .0015 + .004 * i, a, "le fil brille")
    return o.tasser(couper(p.x, .04, .035), 3)


# ============================================================ LES GESTES
def geste(nom):
    d = DUREES[nom]
    p = Piste(d)
    g, L = 100 + 100 * list(GESTES).index(nom), GESTES[nom]
    et = [e[1] for e in L if e[0] == "etoile"]
    for i, e in enumerate(L):
        q = g + 6 * i
        c, t = e[0], e[1]
        k = (e[3] if len(e) > 3 else 1.0) if c in ("tour", "lent", "roule") else (e[2] if len(e) > 2 else 1.0)
        if c in ("tour", "lent"):
            v2.tour(p, t, e[2], q, k * (1 if c == "tour" else .6))
        elif c == "roule":                                      # sans élan : le bord du verre à peine frotté, et l'air du poignet
            p.poser(v2.chant(q, e[2] - t, ((0, "Eb5"), (.6, "G5"), (1, "F5")), lambda u: np.sin(np.pi * u) ** 1.2), t, .22 * k, "l'anneau chante")
            p.poser(v2.souffle(q + 1, e[2] - t + .03, .6 * (e[2] - t), 430, 900, 480, .07), t, .16 * k, "le poignet roule")
        elif c == "air":
            m = min(.12, .97 * t)
            p.poser(v2.souffle(q, .17 + m, m, 430, 860, 460, .035), t - m, v2.G_AIR * k, "la main bouge")
        elif c == "cale":
            p.poser(cale(q, 1.05, 1.0, False), t, .70 * k, "l'anneau s'arrête net")
        elif c == "CALE":
            p.poser(cale(q, .96 if nom[0] == "S" else 1.0), t, k, "CALE")
            p.poser(v2.paume(q + 3), t + .002, .28 * k, "paume")
        elif c == "pose":
            p.poser(v2.paume(q), t, .14 * k, "pose")
        elif c == "or":
            p.poser(couper(v2.or_(q, .95), .05, .04), t, .9 * k, "l'or se pose")
        elif c == "etoile":
            groupe = [a for a in et if any(abs(a - b) < .5 for b in et if a != b)]
            nm = VOISINES[groupe.index(t) % 4] if t in groupe else "Bb6"
            p.poser(couper(v2.verre(hz(nm), .22, alea(q), .36, tic=.45), .03, .045), t, v2.G_ETOILE * k, "étoile " + nm)
        elif c in ("GRIFFE", "griffe"):
            p.poser(v2.souffle(q + 4, .075, .060, 900, 2300, 2000, .010), t - .062, .13 * k, "la griffe part")
            p.poser(griffe(q, c == "GRIFFE"), t, (.92 if c == "GRIFFE" else .74) * k, c)
        elif c == "crans":
            for j, tj in enumerate(t):
                p.poser(couper(v2.planete(q + j, j % 6, .20), .04, .04), tj, (.16 + .008 * j) * k, "chambre " + v2.PLANETES[j % 6])
                p.poser(v2.meca(q + 40 + j, 1.15 - .02 * j, .5), tj, .20 * k, "cran")
        elif c == "chien":
            p.poser(v2.chien_arme(q), t - v2.ARME, .48 * k, "chien armé")
    p.x = sec_sous_le_ciel(p.x, g + 99)
    return p


def ka_swish(v):
    """Le même coup qu'en v2 (le corps du Classic, un fil de verre derrière), plus court : la lame traverse l'écran en 0,13 s, l'air se referme tout de suite."""
    nom = "KA_Swish_%d" % v
    d, s = DUREES[nom], INSTANTS[nom]["s_sommet"]
    r = alea(400 + 10 * v)
    n = N(d)
    fc = (760, 690)[v - 1]
    p = Piste(d)
    corps = o.bruit_mobile(r, d, lambda t: fc * (.60 + .40 * min(max(t / s, 0), 1)) * max(.5, np.exp(-max(t - s, 0) / .13)), .55, .24)
    p.poser(o.regler_forme(corps, o.cloche(n, s, s * .90, (.022, .025)[v - 1])), 0, 1.0, "corps")
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), 4300, 9500, .4), o.cloche(n, s * .95, s * .85, .016)), 0, (.44, .28)[v - 1], "voile")
    p.poser(v2.filante(407 + 10 * v, .17, (2300, 2000)[v - 1], (930, 830)[v - 1], lambda u: np.sin(np.pi * np.clip(u, 0, 1) ** .6) ** 1.3, eclats=5), s + .006, .125, "un fil de verre")
    return p


def sa_recharge():
    """La recharge de la v2, plus sèche : loquet d'or, six douilles, six planètes, FERMÉ, puis la griffe se replie et claque (à la place du ciel qui respire), le chien."""
    I = INSTANTS["SA_Recharge"]
    p = Piste(DUREES["SA_Recharge"])
    p.poser(v2.meca(1401, .95, .8), I["loquet"], .48, "loquet")
    p.poser(couper(v2.or_(1402, .9, .6), .05, .05), I["loquet"] + .004, .22, "l'anneau d'or")
    p.poser(v2.chant(1403, .18, ((0, "G5"), (1, "Eb5")), lambda u: np.sin(np.pi * u)), I["loquet"] + .03, .05, "le barillet bascule")
    r = alea(1405)
    for i, t in enumerate(I["douilles"]):
        h = (1.0, 1.12, .94, 1.19, 1.05, .97)[i]
        y = Piste(.20)
        y.poser(frappe(v2.LAITON, .12, r, .00013, .4, hauteur=h, duree=.7), 0, 1.0)
        y.poser(v2.meca(1480 + i, 1.15 * h, .2), 0, .40)
        y.poser(v2.poussiere(1410 + i, .18, 3, lambda u: 1 - u, ("A6", "Bb6", "D7", "F7"), .15), .008, .30)
        p.poser(norm(y.x), t, (.28, .24, .28, .26, .28, .22)[i], "douille, poussière d'étoiles")
    for i, t in enumerate(I["planetes"]):
        p.poser(couper(v2.planete(1420 + i, i), .06, .05), t, .24 + .012 * i, "planète " + v2.PLANETES[i])
        p.poser(v2.meca(1430 + i, 1.1 + .02 * i, .5, .9), t, .20, "elle se pose")
    p.poser(couper(v2.cale(1441, .88, .50, .22, .70, 1.3), .05, .035), I["FERME"], 1.0, "FERMÉ")
    t = I["griffe"]
    p.poser(v2.souffle(1445, .075, .060, 900, 2300, 2000, .010), t - .062, .12, "la griffe part")
    p.poser(griffe(1446, False), t, .86, "la griffe se replie")
    p.poser(couper(v2.verre(hz("Bb6"), .22, alea(1449), .36, tic=0), .03, .045), t + .003, .18, "le ciel se rallume")
    p.poser(v2.chien_arme(1447), I["chien"] - v2.ARME, .50, "chien armé")
    p.x = sec_sous_le_ciel(p.x, 1455)
    return p


SONS = {**{nom: (lambda nom=nom: geste(nom)) for nom in GESTES}, "KA_Swish_1": lambda: ka_swish(1), "KA_Swish_2": lambda: ka_swish(2), "SA_Recharge": sa_recharge}

# ============================================================ NIVEAUX : ceux de la v2, rôle par rôle
_G = dict(crete=-1.5, pointes=3.5, queue=.03, hi=9000)
VOL_SHERIFF = {"SA_Sortie": 1.0, "SA_Recharge": 1.0, "SA_Inspect": 1.1, "SA_Attente_A": .55, "SA_Attente_B": .65}           # la table VOL d'AnimsSheriffAndromeda, inchangée
NIVEAUX = {
    "SA_Recharge": dict(mesure="sonie", valeur=-22.9, crete=-1.0, pointes=3.5, queue=.05, jeu=("m400", None, VOL_SHERIFF["SA_Recharge"])),
    "KA_Sortie": dict(_G, jeu=("m100", -17.0)), "KA_Inspect": dict(_G, jeu=("m100", -18.5)), "KA_Attente_A": dict(_G, jeu=("m100", -27.5)), "KA_Attente_B": dict(_G, jeu=("m100", -27.5)),
    "KA_Tour": dict(_G, jeu=("m100", -21.0)),
    "KA_Swish_1": dict(crete=-3.0, pointes=0, hi=12000, queue=.06, jeu=("m100", -19.4)), "KA_Swish_2": dict(crete=-3.0, pointes=0, hi=12000, queue=.06, jeu=("m100", -19.4)),
    "SA_Sortie": dict(mesure="sonie", valeur=-19.0, crete=-1.0, pointes=3.0, pousse=6.0, queue=.03, jeu=("m400", None, VOL_SHERIFF["SA_Sortie"])),
    "SA_Inspect": dict(mesure="m100", valeur=-14.8, crete=-1.5, pointes=4.0, queue=.03, jeu=("m400", None, VOL_SHERIFF["SA_Inspect"])),
    "SA_Attente_A": dict(mesure="m400", valeur=-16.6, crete=-2.0, pointes=4.0, pousse=6.0, queue=.05, jeu=("m400", None, VOL_SHERIFF["SA_Attente_A"])),
    "SA_Attente_B": dict(mesure="m400", valeur=-16.6, crete=-2.0, pointes=4.0, pousse=6.0, queue=.05, jeu=("m400", None, VOL_SHERIFF["SA_Attente_B"])),
}
DITS = {
    "KA_Sortie": "Un tour vif autour du doigt, l'anneau chante, il se cale, une étoile.",
    "KA_Inspect": "La main monte, un tour, l'anneau s'arrête net, quatre étoiles le long de la galaxie, un second tour, CALE, une dernière étoile.",
    "KA_Attente_A": "Un vrai tour autour du doigt, CALE, deux étoiles.", "KA_Attente_B": "Un roulé du poignet, l'anneau se cale, trois étoiles sur la lame, retour, CALE.", "KA_Tour": "Après la coupe : il finit son tour et se cale.",
    "KA_Swish_1": "Premier coup : le même, plus court.", "KA_Swish_2": "Deuxième coup, un peu plus grave, plus court.",
    "SA_Sortie": "Le revolver tourne autour de son anneau, la griffe claque ouverte, CALE, elle se replie, le chien.",
    "SA_Inspect": "On lève, un tour autour de l'anneau, la griffe claque, une étoile, six chambres (mi b fa sol la si b ré), elle se replie, un second tour, CALE.",
    "SA_Attente_A": "Un tour autour de l'anneau, la griffe claque en passant et se replie.", "SA_Attente_B": "La griffe claque, une étoile, elle se replie, CALE.",
    "SA_Recharge": "Loquet, six douilles, six planètes (mi b fa sol la si b ré), FERMÉ, la griffe se replie, le chien.",
}


def traine(x, table):
    """Combien de temps (s) le son reste au-dessus de -35 dB sous son sommet APRÈS le dernier moment de sa table."""
    ts = []
    for v in table.values():
        ts.append(max(v) if isinstance(v, (tuple, list)) else v)
    e = np.sqrt(o.lisse(x ** 2, .005))
    k = np.nonzero(e > e.max() * lin(-35))[0]
    return max(k[-1] / SR - max(ts), 0)


def fiches(at, X, C):
    L = commun.tableau(at, X, "andromeda", {}) + ["## Plus sec que la v2", "", "Traîne : le temps pendant lequel le son reste à moins de 35 dB de son sommet après le dernier moment du geste.", "",
         "| Fichier | Durée v2 | Durée v3 | Traîne v2 | Traîne v3 |", "|---|---|---|---|---|"]
    for n in X:
        f = os.path.join(V2, n + ".wav")
        L.append("| `%s` | %.2f s | %.2f s | %.2f s | **%.2f s** |" % (n, v2.DUREES[n], DUREES[n], traine(o.lire(f), v2.INSTANTS[n]), traine(X[n], INSTANTS[n])))
    return L + [""] + BRANCHER


BRANCHER = """## Pour brancher

- **Un fichier par geste, lancé à 0,000 s du geste**, sauf les souffles et `KA_Tour` (tableau du haut). Les noms sont ceux de la v2 : mêmes clés dans les modules, nouveaux identifiants ET nouveaux volumes.
- **Tout le reste d'ANDROMEDA ne change pas** : tir, mécanique, clic à vide, kills, finishers, sons isolés gardent leurs identifiants.
- **`SA_Recharge`** : facultatif mais conseillé. Mêmes instants qu'en v2 ; en plus, la griffe s'entend claquer à 1,499 s, au moment où on la voit.""".split("\n")
AT = o.Atelier(ICI, SONS, DUREES, INSTANTS, NIVEAUX, DITS, "Sons d'ANDROMEDA recalés (couteau KA_, Sheriff SA_) : `audio/skins_v3/andromeda/andromeda_sons.py`", fiches=fiches)

if __name__ == "__main__":
    AT.lancer(sys.argv[1:], os.path.abspath(__file__))
    if not [a for a in sys.argv[1:] if not a.startswith("--")]:        # tout a été refait : on note avec quels moments
        import json
        json.dump(commun.empreinte(sys.modules[__name__]), open(os.path.join(ICI, "moments_utilises.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
