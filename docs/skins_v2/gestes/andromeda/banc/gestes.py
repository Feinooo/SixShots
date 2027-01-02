# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff ANDROMEDA : LA CHORÉGRAPHIE de l'inspection et des deux attentes. Écrit leurs clés dans ../AnimsSheriffAndromeda.lua, entre les
deux repères « <GESTES écrit par gestes.py> ». Chaque geste = des poses tenues (Catmull-Rom du jeu) + des secousses posées aux temps du son.
    "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B gestes.py"""
import math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np
from maths import cles
MODULE = os.path.join(ICI, "..", "AnimsSheriffAndromeda.lua")
seg = lambda x, a, b: min(1, max(0, (x - a) / (b - a)))
doux = lambda u: u * u * (3 - 2 * u)
def pic(x, m, d):                                    # monte en m s, redescend en d s
    return 0 if x <= 0 else 1 - (1 - x / m) ** 3 if x < m else 1 - doux(min(1, (x - m) / d))
def poses(L, t): return np.array(cles(L, t))
def base(L, duree): return [(k[0] / duree, *k[1:]) for k in L]
V = lambda *x: np.array(x, float)

# ------------------------------------------------------------------ INSPECTION (4,80 s), « LE TOUR DU CIEL »
I_DUREE = 4.8
GYRO = (-.62, .66, .95, .02, 1.08, -.42)             # le flanc gauche vers soi, tout près : le gyroscope et sa planète
CROIS = (-.44, .78, 1.13, -.06, 1.18, -.55)          # le croissant bien en face : sa galaxie
ARRIERE = (-.30, .60, .95, .27, .22, -.08)           # trois quarts arrière : la galaxie de la hanche, les planètes du barillet qui défilent
DROITE = (-.60, .50, .42, .08, -1.02, .33)           # dans la paume, le flanc droit : sa galaxie, les deux autres planètes
I_POSES = base([
    (0.00, 0, 0, 0, 0, 0, 0, "vif"),
    (0.45, *GYRO, "tenu"),
    (1.40, *(V(*GYRO) + V(.02, .01, .04, 0, .03, -.02)), "tenu"),
    (1.64, *CROIS, "tenu"),
    (2.22, *(V(*CROIS) + V(.05, 0, .03, .03, -.08, .05)), "tenu"),
    (2.60, *ARRIERE, "tenu"),
    (3.34, *(V(*ARRIERE) + V(.02, .01, .03, .02, -.05, -.02)), "tenu"),
    (3.58, -.20, .40, -.12, .14, -.62, .10, "tenu"), # (le tour autour de l'index : 3,45 -> 3,93 ; de biais : le canon passe à côté du bras)
    (3.90, -.36, .40, .06, .10, -.84, .20, "tenu"),
    (4.04, *DROITE, "tenu"),
    (4.10, *DROITE, "tenu"),
    (4.225, 0, -.006, .004, -.010, 0, 0),            # calée : deux clés égales, l'arme s'arrête net au lieu de filer au-delà
    (4.26, 0, -.006, .004, -.010, 0, 0),
    (4.48, 0, .002, 0, .003, 0, 0),
    (4.80, 0, 0, 0, 0, 0, 0)], I_DUREE)
TOUR = (3.45, 3.93)
def inspection(t):
    v = poses(I_POSES, t / I_DUREE)
    v += V(0, -.016, .012, -.022, .012, .016) * pic(t - 1.32, .03, .20)                       # les anneaux se calent : la main le sent
    for m in (1.60, 1.78, 1.94, 2.08): v += V(0, .006, 0, .010, 0, .008) * pic(t - m, .03, .11)
    v += V(.02, -.03, .05, -.035, -.06, -.05) * pic(t - 2.34, .06, .30)                       # la galaxie tourne : l'arme part avec elle
    for i, m in enumerate((2.75, 2.82, 2.90, 2.99, 3.10, 3.24)): v += V(0, -.006, 0, -.008, 0, .010 + .003 * i) * pic(t - m, .02, .08)
    v += V(0, -.055, .012, -.070, 0, .012) * pic(t - 3.935, .035, .17)                        # dans la paume
    v += V(0, -.045, .014, -.060, 0, .012) * pic(t - 4.215, .030, .17)                        # et calée en main
    return v

# ------------------------------------------------------------------ ATTENTE « LA RONDE » (2,40 s)
R_DUREE = 2.4
R_POSES = base([
    (0.00, 0, 0, 0, 0, 0, 0, "tenu"),
    (0.34, -.34, .36, .46, .02, .62, -.26, "tenu"),
    (1.60, -.36, .38, .50, .03, .70, -.28, "tenu"),
    (1.95, 0, -.014, .008, -.022, 0, 0, "vif"),      # calée avec les anneaux
    (2.14, 0, .003, 0, .005, 0, 0),
    (2.40, 0, 0, 0, 0, 0, 0)], R_DUREE)
def ronde(t):
    v = poses(R_POSES, t / R_DUREE)
    for i, m in enumerate((.453, 1.003, 1.503)):     # à chaque passe, un petit balancé du poignet qui lance l'anneau
        k = pic(t - m + .09, .08, .26); v += V(.012, .016, .010, .030, .030 * (-1) ** i, .050 * (-1) ** i) * k
    return v

# ------------------------------------------------------------------ ATTENTE « L'ALIGNEMENT » (2,00 s)
A_DUREE = 2.0
A_POSES = base([
    (0.00, 0, 0, 0, 0, 0, 0, "tenu"),
    (0.32, -.18, .20, .36, .03, .50, -.20, "tenu"),
    (1.20, -.24, .26, .52, .04, .74, -.30, "tenu"),
    (1.50, -.24, .25, .51, .03, .73, -.30, "tenu"),
    (1.78, 0, -.012, .006, -.016, 0, 0, "vif"),
    (2.00, 0, 0, 0, 0, 0, 0)], A_DUREE)
def alignement(t):
    v = poses(A_POSES, t / A_DUREE)
    v += V(0, -.010, .006, -.016, 0, .010) * pic(t - .70, .03, .18)
    v += V(0, -.020, .012, -.030, .010, -.020) * pic(t - 1.38, .03, .22)
    return v

TEXTE = (("inspectionSheriffAndromeda", inspection, I_DUREE, 1 / 30, """		-- INSPECTION (V, 4,80 s), « LE TOUR DU CIEL », main droite SEULE : le gyroscope de près, ses anneaux s'élancent (0,50) et se calent autour de la
		-- planète (1,32) ; le croissant se couche dans la lumière, quatre étoiles s'y allument (1,60 -> 2,08) ; sa galaxie tourne (2,34) ; trois quarts
		-- arrière, le barillet fait un tour qui ralentit, une planète par note (2,75 -> 3,24) ; un tour autour de l'index (3,45 -> 3,93), un reflet court
		-- sur l'anneau d'or de la crosse ; dans la paume, flanc droit (3,95) ; calée (4,25)""",
          "			barillet = { debut = 0, fin = 1, tours = 0 }, -- (le module fait tourner le barillet lui-même : voir tournerBarillet)\n			tour = { debut = %.4f, fin = %.4f, tours = 1, souple = true },\n" % tuple(x / I_DUREE for x in TOUR)),
         ("attenteSheriffAndromedaRonde", ronde, R_DUREE, 1 / 30, """		-- ATTENTE « LA RONDE » (2,40 s) : l'anneau du dedans bascule trois fois (0,45 1,00 1,50), celui du dehors ferme la ronde (1,95)""",
          "			bloque = 0, annulable = true,\n"),
         ("attenteSheriffAndromedaAlignement", alignement, A_DUREE, 1 / 30, """		-- ATTENTE « L'ALIGNEMENT » (2,00 s) : les deux anneaux trouvent leur place l'un après l'autre (0,70 1,38), un éclat d'or""",
          "			bloque = 0, annulable = true,\n"))
def nombre(x):
    s = "%.4f" % x; s = s.rstrip("0").rstrip("."); return "0" if s in ("-0", "") else s
def table():
    out = []
    for nom, f, duree, pas, mot, plus in TEXTE:
        n = round(duree / pas); K = []
        for i in range(n + 1):
            v = f(i * duree / n) if 0 < i < n else np.zeros(6); K.append("{ " + ", ".join(nombre(x) for x in (i / n, *v)) + " }")
        L = ["			droite = {"] + ["				" + ", ".join(K[i:i + 3]) + "," for i in range(0, len(K), 3)] + ["			},"]
        out.append("%s\n		%s = {\n			duree = %s,\n%s%s\n		}," % (mot, nom, nombre(duree), plus, "\n".join(L)))
    return "\n".join(l[1:] if l.startswith("\t\t") else l for l in "\n".join(out).split("\n"))
if __name__ == "__main__":
    s = open(MODULE, encoding="utf-8").read(); a, b = s.index("--<GESTES écrit par gestes.py>"), s.index("	--</GESTES>")
    s = s[:a] + "--<GESTES écrit par gestes.py>\n" + table() + "\n" + s[b:]
    open(MODULE, "w", encoding="utf-8", newline="\n").write(s); print("écrit :", [(n, round(d / p) + 1) for n, _, d, p, *_ in TEXTE])
