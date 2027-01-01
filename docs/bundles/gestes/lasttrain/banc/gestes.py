# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff LAST TRAIN : LA CHORÉGRAPHIE de l'inspection et des deux attentes. Écrit leurs clés dans ../AnimsSheriffLastTrain.lua, entre les
deux repères « <GESTES écrit par gestes.py> ». Chaque geste = des poses tenues (Catmull-Rom du jeu) + des secousses posées aux temps du son.
    "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I gestes.py"""
import math, os, re, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np
from maths import Angles, cles, S
MODULE = os.path.join(ICI, "..", "AnimsSheriffLastTrain.lua")
seg = lambda x, a, b: min(1, max(0, (x - a) / (b - a)))
doux = lambda u: u * u * (3 - 2 * u)
def pic(x, m, d):                                    # monte en m s, redescend en d s
    return 0 if x <= 0 else 1 - (1 - x / m) ** 3 if x < m else 1 - doux(min(1, (x - m) / d))
def poses(L, t):                                     # clés en SECONDES
    return np.array(cles(L, t))
def base(L, duree): return [(k[0] / duree, *k[1:]) for k in L]

# ------------------------------------------------------------------ INSPECTION (4,80 s), « LE DÉPART »
I_DUREE = 4.8
TCH, REG = [.702, 1.001, 1.241, 1.421, 1.571], [1.695, 1.803, 1.905, 2.001, 2.091]
QUAI = (-.20, .06, -.24, .03, 1.00, .14)              # le flanc gauche vers soi, vu d'un peu au-dessus : on voit la voie
LEVIER = (-.45, .10, -.30, .06, -.80, .12)            # le flanc droit
AVANT = (Angles(*QUAI[3:]) @ np.array([0, 0, -1, 1]))[:3]
QUART = math.pi / 2 * .0163 * S                       # ce que parcourt une roue en un quart de tour (studs)
I_POSES = base([
    (0.00, 0, 0, 0, 0, 0, 0, "vif"),
    (0.42, *QUAI, "tenu"),
    (2.44, *QUAI, "tenu"),
    (2.80, 0, .140, -.30, .16, .16, .02, "tenu"),     # (le tour autour de l'index : 2,80 -> 3,40)
    (3.39, -.02, .115, -.24, .10, -.06, 0, "tenu"),
    (3.60, *LEVIER, "tenu"),
    (4.02, *LEVIER, "tenu"),
    (4.349, 0, -.016, .014, -.030, 0, 0, "vif"),      # calée
    (4.55, 0, .004, 0, .006, 0, 0),
    (4.80, 0, 0, 0, 0, 0, 0)], I_DUREE)
def inspection(t):
    v = poses(I_POSES, t / I_DUREE)
    # elle roule sur ses rails : au premier « tchouf » exactement du quart de tour de ses roues (la voie ne bouge pas à l'écran), puis la caméra la suit
    a = QUART * (1 - (1 - seg(t, TCH[0], TCH[1])) ** 2) * (1 - doux(seg(t, 1.9, 2.75)))
    for i, m in enumerate(TCH[1:]): a += (.055 - .006 * i) * pic(t - m, .05, .20)
    a += .05 * doux(seg(t, 1.571, 1.9)) * (1 - doux(seg(t, 2.20, 2.6)))
    a += .17 * pic(t - 2.20, .11, .34)                # le frein mord : tout son poids part en avant
    v[:3] += AVANT * a
    for i, m in enumerate(TCH):                       # chaque coup de piston la soulève du nez
        k = pic(t - m, .045, .17); v += np.array([0, .010, 0, .020, 0, 0]) * k
    r = seg(t, 1.60, 1.72) * (1 - seg(t, 2.14, 2.24)) # plein régime : elle se dandine, bielle gauche, bielle droite
    ph = np.interp(t, TCH[4:] + REG + [2.2], [0, 1, 2, 3, 4, 5, 6.2]) * math.pi / 2
    v += np.array([0, .006 * math.cos(2 * ph), 0, .005 * math.cos(2 * ph), 0, .014 * math.sin(ph)]) * r
    v += np.array([0, -.022, 0, -.050, 0, 0]) * pic(t - 2.20, .07, .36)
    v += np.array([0, .010, .01, .016, 0, 0]) * pic(t - 2.60, .04, .16)          # arrêtée : elle se recale en arrière
    v += np.array([0, -.050, .010, -.060, 0, .01]) * pic(t - 3.385, .035, .17)   # dans la paume
    v += np.array([0, -.012, .035, .060, 0, 0]) * pic(t - 3.60, .05, .22)        # le pouce tire le levier à fond
    v += np.array([-.060, .012, .015, .012, .050, .045]) * pic(t - 3.70, .04, .30)  # le jet la pousse à gauche
    return v

# ------------------------------------------------------------------ ATTENTE « LA SOUPAPE » (1,80 s)
S_DUREE = 1.8
S_POSES = base([
    (0.00, 0, 0, 0, 0, 0, 0, "tenu"),
    (0.30, -.02, .030, -.03, .015, .13, -.05, "tenu"),
    (0.89, -.02, .048, -.03, .034, .15, -.05, "tenu"),
    (1.149, 0, -.018, .010, -.022, .02, 0, "vif"),    # tout retombe
    (1.40, 0, .003, 0, .004, 0, 0),
    (1.80, 0, 0, 0, 0, 0, 0)], S_DUREE)
def soupape(t):
    v = poses(S_POSES, t / S_DUREE)
    k = .0070 * seg(t, .30, .90) ** 1.6 * (1 - seg(t, .90, .93))                 # la fonte tremble, 0,4 degré au plus
    v[3:] += k * np.array([math.sin(t * 2 * math.pi * 11), .5 * math.sin(t * 2 * math.pi * 7.3 + 1), math.sin(t * 2 * math.pi * 13 + 2)])
    v += np.array([-.045, -.030, .012, -.020, .020, .055]) * pic(t - .90, .035, .22)   # PSCHIT : il la pousse en bas à gauche
    return v

# ------------------------------------------------------------------ ATTENTE « LA GARE » (2,40 s)
G_DUREE = 2.4
G_POSES = base([
    (0.00, 0, 0, 0, 0, 0, 0, "tenu"),
    (0.37, .05, .08, -.12, .40, -.36, -.10, "tenu"),  # la cheminée penchée vers soi : le rond se voit de trois quarts
    (1.02, .05, .10, -.12, .46, -.37, -.10, "tenu"),  # on le regarde monter
    (1.66, .03, .06, -.09, .26, -.24, -.06, "tenu"),
    (2.05, 0, -.012, .008, -.018, 0, 0, "vif"),       # calée
    (2.40, 0, 0, 0, 0, 0, 0)], G_DUREE)
def gare(t):
    v = poses(G_POSES, t / G_DUREE)
    v += np.array([0, -.020, .012, .022, 0, 0]) * pic(t - .401, .05, .24)        # « pouf »
    v += np.array([0, 0, .030, .012, 0, 0]) * pic(t - 1.15, .05, .16)            # un cran en arrière...
    v += np.array([0, 0, -.034, -.014, 0, 0]) * pic(t - 1.50, .05, .18)          # ... un cran en avant
    return v

TEXTE = (("inspectionSheriffLastTrain", inspection, I_DUREE, 1 / 30, """		-- INSPECTION (V, 4,80 s), « LE DÉPART », main droite SEULE : flanc gauche vers soi ; deux rails de lumière sous les roues (0,50) ; cinq « tchouf » qui
		-- se serrent (0,70 1,00 1,24 1,42 1,57), elle avance sur ses rails puis la caméra la suit ; plein régime ; le frein mord (2,20), tout son poids part
		-- en avant ; arrêtée (2,60) ; un tour autour de l'index (2,80 -> 3,40), dans la paume ; flanc droit, le pouce tire le levier (3,65), la purge du
		-- cylindre crache à droite (3,70) ; calée (4,35)""",
          "			barillet = { debut = 0, fin = 1, tours = 0 },\n			tour = { debut = %.4f, fin = %.4f, tours = 1, souple = true },\n" % (2.8 / 4.8, 3.4 / 4.8)),
         ("attenteSheriffLastTrainSoupape", soupape, S_DUREE, 1 / 50, """		-- ATTENTE « LA SOUPAPE » (1,80 s) : la pression monte, le foyer s'avive, la fonte tremble (0,4 degré) ; PSCHIT (0,90) ; tout retombe (1,15)""",
          "			bloque = 0, annulable = true,\n"),
         ("attenteSheriffLastTrainGare", gare, G_DUREE, 1 / 30, """		-- ATTENTE « LA GARE » (2,40 s) : la cheminée lâche un rond de vapeur parfait (0,40) qui s'élève, une cloche au loin (0,45) ; les roues font un
		-- demi-tour en arrière (1,20), puis en avant (1,55) ; calée (2,05)""",
          "			bloque = 0, annulable = true,\n"))
def nombre(x):
    s = "%.4f" % x; s = s.rstrip("0").rstrip("."); return "0" if s in ("-0", "") else s
def table():
    out = []
    for nom, f, duree, pas, mot, plus in TEXTE:
        n = round(duree / pas); K = []
        for i in range(n + 1):
            v = f(i * duree / n) if 0 < i < n else np.zeros(6)
            K.append("{ " + ", ".join(nombre(x) for x in (i / n, *v)) + " }")
        L = ["			droite = {"] + ["				" + ", ".join(K[i:i + 3]) + "," for i in range(0, len(K), 3)] + ["			},"]
        out.append("%s\n		%s = {\n			duree = %s,\n%s%s\n		}," % (mot, nom, nombre(duree), plus, "\n".join(L)))
    return "\n".join(l[1:] if l.startswith("\t\t") else l for l in "\n".join(out).split("\n"))
if __name__ == "__main__":
    s = open(MODULE, encoding="utf-8").read()
    a, b = s.index("--<GESTES écrit par gestes.py>"), s.index("	--</GESTES>")
    s = s[:a] + "--<GESTES écrit par gestes.py>\n" + table() + "\n" + s[b:]
    open(MODULE, "w", encoding="utf-8", newline="\n").write(s)
    print("écrit :", [(n, round(d / p) + 1) for n, _, d, p, *_ in TEXTE])
