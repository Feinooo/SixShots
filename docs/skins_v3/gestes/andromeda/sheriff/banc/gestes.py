# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff ANDROMEDA v3 : LA CHORÉGRAPHIE de la main (sortie, inspection, deux attentes), à la vraie vitesse. Écrit leurs clés dans
../AnimsSheriffAndromeda.lua, entre les deux repères « <GESTES écrit par gestes.py> ». Chaque geste = des poses tenues (Catmull-Rom du jeu) + des
secousses posées aux temps du son. Le tour autour de l'anneau et la griffe sont dans le module (SORTIE, INSP, ATT_A, ATT_B).
    "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B gestes.py"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np
from maths import cles
MODULE = os.path.join(ICI, "..", "AnimsSheriffAndromeda.lua")
doux = lambda u: u * u * (3 - 2 * u)
def pic(x, m, d):                                    # monte en m s, redescend en d s
    return 0 if x <= 0 else 1 - (1 - x / m) ** 3 if x < m else 1 - doux(min(1, (x - m) / d))
def poses(L, t): return np.array(cles(L, t))
def base(L, duree): return [(k[0] / duree, *k[1:]) for k in L]
V = lambda *x: np.array(x, float)

# ------------------------------------------------------------------ SORTIE (0,60 s) : elle jaillit d'en bas en tournant autour de son anneau
S_DUREE = .60
S_POSES = base([
    (0.00, .30, -1.25, .10, .30, .95, .10, "vif"),
    (0.12, .12, -.14, -.52, .14, .80, .02, "tenu"),
    (0.22, .04, .26, -.66, .08, .22, .00, "tenu"),
    (0.30, .02, .22, -.44, .06, .16, .00, "tenu"),
    (0.35, .01, .12, -.14, .05, .10, .00, "lent"),   # le tour finit : elle retombe dans la paume
    (0.40, .00, -.050, .026, -.070, 0, -.02),        # calée : deux clés égales, l'arme s'arrête net
    (0.42, .00, -.050, .026, -.070, 0, -.02, "tenu"),
    (0.50, .00, .010, 0, .014, 0, .006, "tenu"),
    (0.57, 0, 0, 0, 0, 0, 0),
    (0.60, 0, 0, 0, 0, 0, 0)], S_DUREE)
def sortie(t):
    v = poses(S_POSES, t / S_DUREE)
    v += V(0, -.012, 0, -.020, 0, .010) * pic(t - .22, .02, .08)                              # la griffe claque
    v += V(0, .008, .004, .014, 0, 0) * pic(t - .53, .015, .05)                               # le pouce arme le chien
    return v

# ------------------------------------------------------------------ INSPECTION (3,00 s), « LA GRIFFE DU KARAMBIT »
I_DUREE = 3.0
TOUR1 = (-.06, .44, -.85, .04, .86, -.06)         # le bras tendu, l'arme de profil : on voit le tour entier
FLANC = (-.46, .80, .78, -.02, 1.14, -.40)           # le flanc gauche vers soi, toute l'arme dans l'écran : la griffe s'ouvre
ARRIERE = (-.34, .62, .80, .24, .30, -.10)           # trois quarts arrière : les culots d'argent qui défilent
I_POSES = base([
    (0.00, 0, 0, 0, 0, 0, 0, "vif"),
    (0.12, .02, -.10, .06, -.16, .02, .04, "tenu"),  # elle prend son élan
    (0.28, *TOUR1, "tenu"),
    (0.56, *(V(*TOUR1) + V(0, .03, .02, 0, .04, 0)), "tenu"),
    (0.62, *(V(*TOUR1) + V(0, -.06, .03, -.07, .02, .02)), "tenu"),
    (0.84, *FLANC, "tenu"),
    (1.22, *(V(*FLANC) + V(.02, .01, .03, .01, -.05, .02)), "tenu"),
    (1.38, *ARRIERE, "tenu"),
    (1.84, *(V(*ARRIERE) + V(.01, .01, .02, .02, -.04, -.02)), "tenu"),
    (2.00, *(V(*ARRIERE) + V(-.06, .04, .02, -.04, .16, -.06)), "tenu"),
    (2.12, -.06, .10, .10, -.14, .10, .02, "tenu"),  # l'élan du second tour
    (2.26, *TOUR1, "tenu"),
    (2.52, *(V(*TOUR1) + V(.04, .02, 0, 0, -.06, .04)), "lent"),
    (2.68, 0, -.012, .010, -.020, 0, 0),             # calée : deux clés égales, l'arme s'arrête net au lieu de filer au-delà
    (2.71, 0, -.012, .010, -.020, 0, 0, "tenu"),
    (2.84, 0, .004, 0, .006, 0, 0, "tenu"),
    (2.94, 0, 0, 0, 0, 0, 0),
    (3.00, 0, 0, 0, 0, 0, 0)], I_DUREE)
def inspection(t):
    v = poses(I_POSES, t / I_DUREE)
    v += V(.010, -.030, .020, -.050, -.020, -.050) * pic(t - .94, .025, .16)                  # la griffe claque ouverte : l'arme le sent
    for i, m in enumerate((1.40, 1.45, 1.51, 1.58, 1.67, 1.79)): v += V(0, -.006, 0, -.008, 0, .010 + .003 * i) * pic(t - m, .015, .06)
    v += V(0, .022, .010, .040, .010, .030) * pic(t - 2.02, .02, .12)                         # elle claque repliée
    v += V(0, -.050, .016, -.070, 0, .012) * pic(t - 2.685, .025, .15)                        # dans la paume
    return v

# ------------------------------------------------------------------ ATTENTE « LE TOUR » (1,30 s) : un tour autour de l'anneau
A_DUREE = 1.3
A_POSES = base([
    (0.00, 0, 0, 0, 0, 0, 0, "tenu"),
    (0.14, .01, -.07, .04, -.12, .02, .04, "tenu"),
    (0.26, .10, .14, -.60, .04, .56, -.04, "tenu"),
    (0.40, .08, .22, -.66, .04, .22, -.02, "tenu"),
    (0.54, .08, .22, -.62, .04, .20, -.02, "tenu"),
    (0.62, .06, .12, -.48, -.01, .30, -.02, "tenu"),
    (0.76, .02, .10, -.28, .02, .36, -.04, "tenu"),
    (0.94, 0, 0, 0, 0, 0, 0),
    (1.08, 0, 0, 0, 0, 0, 0),
    (1.30, 0, 0, 0, 0, 0, 0)], A_DUREE)
def attente_tour(t):
    v = poses(A_POSES, t / A_DUREE)
    v += V(0, -.060, .014, -.080, 0, .010) * pic(t - .595, .025, .11)                         # le tour claque dans la main
    v += V(0, .018, .008, .034, .008, .024) * pic(t - .74, .02, .10)
    v += V(0, -.034, .010, -.046, 0, .008) * pic(t - .945, .015, .12)
    return v

# ------------------------------------------------------------------ ATTENTE « LA GRIFFE » (1,20 s) : elle s'ouvre, elle brille, elle claque
B_DUREE = 1.2
B_POSES = base([
    (0.00, 0, 0, 0, 0, 0, 0, "tenu"),
    (0.24, -.26, .44, .44, .02, .74, -.26, "tenu"),
    (0.72, -.28, .46, .48, .03, .80, -.28, "tenu"),
    (0.84, -.22, .38, .40, .02, .62, -.22, "lent"),
    (0.99, 0, -.012, .008, -.018, 0, 0),
    (1.01, 0, -.012, .008, -.018, 0, 0, "tenu"),
    (1.12, 0, 0, 0, 0, 0, 0),
    (1.20, 0, 0, 0, 0, 0, 0)], B_DUREE)
def attente_griffe(t):
    v = poses(B_POSES, t / B_DUREE)
    v += V(.008, -.026, .016, -.044, -.016, -.044) * pic(t - .36, .025, .14)
    v += V(0, .018, .008, .034, .008, .024) * pic(t - .84, .02, .10)
    v += V(0, -.030, .010, -.040, 0, .008) * pic(t - .99, .02, .12)
    return v

CAMERA = """			camera = {
				{ 0, 0, 0, 0, 0, 0, 0 },
				{ 0.45, 0, 0, 0, 0.005, 0, 0.003 },
				{ 0.68, 0, 0, 0, -0.008, 0, -0.002, "vif" },
				{ 0.86, 0, 0, 0, 0, 0, 0, "tenu" },
				{ 1, 0, 0, 0, 0, 0, 0 },
			},
"""
TEXTE = (("sortieSheriffAndromeda", sortie, S_DUREE, 1 / 100, """		-- SORTIE (0,60 s) : elle jaillit d'en bas en tournant autour de l'anneau de sa crosse (0,04 -> 0,36) ; l'élan ouvre la griffe (0,22) ; l'arme claque
		-- dans la paume (0,40 : `bloque`, comme tous les Sheriffs), la griffe se referme (0,47), le chien s'arme (0,54)""",
          "			bloque = 0.40, cale = 0.6667, chien = 0.9,\n" + CAMERA),
         ("inspectionSheriffAndromeda", inspection, I_DUREE, 1 / 60, """		-- INSPECTION (V, 3,00 s), main droite SEULE : un tour autour de l'anneau (0,26 -> 0,58), calée (0,62) ; le flanc vers soi, la griffe s'ouvre d'un
		-- coup (0,94), son fil brille (1,14) ; trois quarts arrière, six crans du barillet (1,40 -> 1,79) ; la griffe claque (2,02) ; second tour dans
		-- l'autre sens (2,24 -> 2,56) ; dans la paume (2,70)""",
          "			barillet = { debut = 0, fin = 1, tours = 0 }, -- (le module fait tourner le barillet lui-même : voir lireCrans)\n"),
         ("attenteSheriffAndromedaTour", attente_tour, A_DUREE, 1 / 60, """		-- ATTENTE « LE TOUR » (1,30 s) : un tour autour de l'anneau (0,24 -> 0,58), la griffe s'ouvre en route (0,40) et claque (0,74)""", "			bloque = 0, annulable = true,\n"),
         ("attenteSheriffAndromedaGriffe", attente_griffe, B_DUREE, 1 / 60, """		-- ATTENTE « LA GRIFFE » (1,20 s) : ouverte d'un coup (0,36), un éclat sur son fil (0,52), refermée d'un coup (0,84), calée (1,00)""", "			bloque = 0, annulable = true,\n"))
def nombre(x):
    s = "%.4f" % x; s = s.rstrip("0").rstrip("."); return "0" if s in ("-0", "") else s
def table():
    out = []
    for nom, f, duree, pas, mot, plus in TEXTE:
        n = round(duree / pas); K = []
        for i in range(n + 1):
            v = f(i * duree / n) if i < n and (i or nom.startswith("sortie")) else np.zeros(6); K.append("{ " + ", ".join(nombre(x) for x in (i / n, *v)) + " }")
        L = ["			droite = {"] + ["				" + ", ".join(K[i:i + 3]) + "," for i in range(0, len(K), 3)] + ["			},"]
        out.append("%s\n		%s = {\n			duree = %s,\n%s%s\n		}," % (mot, nom, nombre(duree), plus, "\n".join(L)))
    return "\n".join(l[1:] if l.startswith("\t\t") else l for l in "\n".join(out).split("\n"))
def ecrire():
    s = open(MODULE, encoding="utf-8").read(); a, b = s.index("--<GESTES écrit par gestes.py>"), s.index("	--</GESTES>")
    s = s[:a] + "--<GESTES écrit par gestes.py>\n" + table() + "\n" + s[b:]
    open(MODULE, "w", encoding="utf-8", newline="\n").write(s); print("écrit :", [(n, round(d / p) + 1) for n, _, d, p, *_ in TEXTE])
# ------------------------------------------------------------------ LES INSTANTS FORTS, pour l'atelier des sons (banc.py vérifie que le module les tient)
CONTACTS = {
    "SA_Sortie": [["tour", .04, .36, 1.5], ["GRIFFE", .22, .7], ["CALE", .40, 1.1], ["griffe", .47, .9], ["chien", .54]],
    "SA_Inspect": [["air", .12, .7], ["tour", .26, .58, 1.35], ["cale", .62], ["GRIFFE", .94, 1.1], ["etoile", 1.14, .8], ["crans", [1.40, 1.45, 1.51, 1.58, 1.67, 1.79], 1.0], ["griffe", 2.02],
                   ["air", 2.12, .8], ["tour", 2.24, 2.56, 1.5], ["CALE", 2.70, 1.1]],
    "SA_Attente_A": [["air", .14, .7], ["tour", .24, .58, 1.3], ["GRIFFE", .40, .7], ["cale", .62], ["griffe", .74], ["cale", .96, .5]],
    "SA_Attente_B": [["air", .16, .6], ["GRIFFE", .36, 1.0], ["etoile", .52, .8], ["griffe", .84], ["CALE", 1.00, .9]]}
DUREES = {"SA_Sortie": S_DUREE, "SA_Inspect": I_DUREE, "SA_Attente_A": A_DUREE, "SA_Attente_B": B_DUREE}
def contacts():
    import json
    c = os.path.join(ICI, "..", "contacts.json"); L = ['{\n "_": "Écrit par banc/gestes.py (Sheriff v3, à la vraie vitesse). Secondes depuis le début du geste. tour : début, fin, force ; crans : instants, force ; GRIFFE : elle claque ouverte ; griffe : repliée ; le reste : instant, force.",\n "GESTES": {']
    L.append(",\n".join("  %s: %s" % (json.dumps(n), json.dumps(v)) for n, v in CONTACTS.items()) + "\n },")
    L.append(' "DUREES": {\n' + ",\n".join("  %s: %s" % (json.dumps(n), json.dumps(v)) for n, v in DUREES.items()) + "\n },")
    L.append(' "INCHANGES": "SA_Recharge (2,00 s : loquet 0,10 ; cartouches 0,80 à 1,30 ; fermé 1,36 ; la griffe claque 1,499 ; chien 1,80), SA_Kill_1 à 5, SA_Tir, SA_TirMeca, SA_Vide : les mêmes instants qu\'en v2"\n}')
    t = "\n".join(L) + "\n"; json.loads(t); open(c, "w", encoding="utf-8", newline="\n").write(t); print("écrit :", c)
if __name__ == "__main__": ecrire(); contacts()
