# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff SWITCHBACK : LA CHORÉGRAPHIE de la main (inspection et attentes). Écrit leurs clés dans ../AnimsSheriffSwitchback.lua, entre les deux
repères « <GESTES écrit par gestes.py> ». Chaque geste = des poses tenues (Catmull-Rom du jeu) + des secousses posées aux temps du son : la main lance
chaque flip d'un coup de poignet (0,1 s avant), et encaisse chaque « clac ».
    "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B gestes.py"""
import os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np
from maths import cles
MODULE = os.path.join(ICI, "..", "AnimsSheriffSwitchback.lua")
seg = lambda x, a, b: min(1, max(0, (x - a) / (b - a)))
doux = lambda u: u * u * (3 - 2 * u)
def pic(x, m, d):                                    # monte en m s, redescend en d s
    return 0 if x <= 0 else 1 - (1 - x / m) ** 3 if x < m else 1 - doux(min(1, (x - m) / d))
V = lambda *v: np.array(v, float)
def poses(L, t): return np.array(cles(L, t))          # clés en SECONDES
def base(L, duree): return [(k[0] / duree, *k[1:]) for k in L]
LANCE, CHOC = V(0, .030, .010, .075, 0, -.050), V(0, -.040, .012, -.060, 0, .020)      # le poignet lance le bras ; le bras claque sur l'arme
# ------------------------------------------------------------------ INSPECTION (4,40 s)
I_DUREE = 4.4
LAME = (-.24, .10, -.26, .03, 1.00, .12)              # le flanc lame vers soi
BISEAU0, BISEAU1 = (-.21, .15, -.20, -.02, 1.10, -.46), (-.21, .15, -.20, .00, 1.04, -.16)   # roulée : le grand biseau passe dans la lumière
CROSSE = (-.53, .70, .38, -.15, -1.15, -.20)          # tout près, flanc droit : le barillet en gros, les deux manches de la crosse, dos et bouts
TRAVERS = (-.40, .10, -.32, .12, .88, -.08)           # elle est fouettée d'un flanc à l'autre : les deux bras partent avec l'élan
I_POSES = base([
    (0.00, 0, 0, 0, 0, 0, 0, "vif"),
    (0.40, *LAME, "tenu"),
    (1.12, *LAME, "tenu"),
    (1.46, *BISEAU0, "tenu"),
    (1.76, *BISEAU1, "tenu"),
    (1.96, 0, .140, -.30, .16, .16, .02, "tenu"),     # (le tour autour de l'index : 1,95 -> 2,55)
    (2.54, -.02, .115, -.24, .06, -.04, 0, "tenu"),
    (2.80, *CROSSE, "tenu"),
    (3.285, *CROSSE, "tenu"),
    (3.545, *TRAVERS, "tenu"),
    (3.80, *TRAVERS, "tenu"),
    (4.05, 0, -.016, .014, -.030, 0, 0, "vif"),       # calée
    (4.22, 0, .004, 0, .006, 0, 0),
    (4.40, 0, 0, 0, 0, 0, 0)], I_DUREE)
def inspection(t):
    v = poses(I_POSES, t / I_DUREE)
    v += V(0, -.010, .012, .020, 0, -.035) * pic(t - .500, .03, .14)                   # le pouce fait sauter le verrou
    for lance, clac, k in ((.570, .780, 1), (.845, 1.060, .9), (3.490, 3.740, 1.5)): v += k * (LANCE * pic(t - lance, .07, .13) + CHOC * pic(t - clac, .03, .17))
    v += V(0, -.050, .010, -.060, 0, .010) * pic(t - 2.535, .035, .17)                 # dans la paume
    for i, m in enumerate((2.850, 2.905, 2.970, 3.050, 3.150, 3.280)): v += V(0, -.007, .006, -.012, 0, .020) * pic(t - m + .012, .018, .07) * (.7 + .1 * i)
    return v
# ------------------------------------------------------------------ ATTENTE A (1,80 s) : un bras fait un tour tout seul, puis se recale
A_DUREE = 1.8
A_POSES = base([
    (0.00, 0, 0, 0, 0, 0, 0, "tenu"),
    (0.34, .28, -.16, .10, 0, .05, -.25, "tenu"),     # (à droite et plus bas : le bout du bras passe à 100 px du réticule)
    (1.00, .28, -.16, .10, 0, .07, -.25, "tenu"),
    (1.42, 0, -.006, .004, -.008, 0, 0, "tenu"),
    (1.80, 0, 0, 0, 0, 0, 0)], A_DUREE)
def attente_a(t):
    v = poses(A_POSES, t / A_DUREE)
    v += .9 * (LANCE * pic(t - .440, .08, .16) + CHOC * pic(t - .860, .03, .18)) + .45 * CHOC * pic(t - 1.350, .025, .12)
    return v
# ------------------------------------------------------------------ ATTENTE B (1,70 s) : les deux bras battent la mesure ; la lame chante
B_DUREE = 1.7
B_POSES = base([
    (0.00, 0, 0, 0, 0, 0, 0, "tenu"),
    (0.30, .06, -.02, -.02, .03, .14, .02, "tenu"),
    (0.92, .06, -.02, -.02, .03, .14, .02, "vif"),
    (1.05, .02, -.03, -.02, -.02, .42, -.26, "tenu"), # un petit coup de poignet : le biseau se tourne vers la lumière
    (1.34, .03, -.03, -.02, -.02, .38, -.16, "tenu"),
    (1.70, 0, 0, 0, 0, 0, 0)], B_DUREE)
def attente_b(t):
    v = poses(B_POSES, t / B_DUREE)
    for i, m in enumerate((.35, .52, .69, .86)): s = 1 if i % 2 == 0 else -1; v += V(0, -.014, .004, -.024, 0, .030 * s) * pic(t - m, .025, .12) + V(0, .008, 0, .014, 0, -.012 * s) * pic(t - m + .10, .05, .06)
    k = .0060 * seg(t, 1.05, 1.07) * (1 - seg(t, 1.05, 1.42)) ** 1.5                                # le diapason : 0,35 degré au plus
    v[3:] += k * V(np.sin((t - 1.05) * 2 * np.pi * 13), 0, np.sin((t - 1.05) * 2 * np.pi * 17))
    return v

TEXTE = (("inspectionSheriffSwitchback", inspection, I_DUREE, 1 / 40, """	-- INSPECTION (V, 4,40 s), main droite SEULE : le flanc lame vers soi ; le verrou (0,50), le bras gauche fait son flip, CLAC (0,78), le droit, CLAC
	-- (1,06) ; elle roule, la lumière file sur le grand biseau (1,50) ; un tour autour de l'index (1,95 -> 2,55), dans la paume ; tout près, flanc droit, les deux
	-- manches de la crosse, le pouce lance le barillet : six crans (2,85 -> 3,28) ; fouettée d'un flanc à l'autre, les deux bras partent, décalés, et
	-- claquent ensemble (3,74) ; calée (4,05)""",
          "		barillet = { debut = 0, fin = 1, tours = 0 }, -- (les six crans : INSP.crans ; le tour autour de l'index : INSP.tour)\n"),
         ("attenteSheriffSwitchbackA", attente_a, A_DUREE, 1 / 50, """	-- ATTENTE A (1,80 s) : un bras fait un tour tout seul, CLAC (0,86), puis se recale (1,35)""", "		bloque = 0, annulable = true,\n"),
         ("attenteSheriffSwitchbackB", attente_b, B_DUREE, 1 / 50, """	-- ATTENTE B (1,70 s) : les deux bras battent la mesure comme une montre (0,35 0,52 0,69 0,86) ; un coup de poignet, la lame chante (1,05)""", "		bloque = 0, annulable = true,\n"))
def nombre(x):
    s = "%.4f" % x; s = s.rstrip("0").rstrip("."); return "0" if s in ("-0", "") else s
def table():
    out = []
    for nom, f, duree, pas, mot, plus in TEXTE:
        n = round(duree / pas); K = []
        for i in range(n + 1):
            v = f(i * duree / n) if 0 < i < n else np.zeros(6)
            K.append("{ " + ", ".join(nombre(x) for x in (i / n, *v)) + " }")
        L = ["		droite = {"] + ["			" + ", ".join(K[i:i + 3]) + "," for i in range(0, len(K), 3)] + ["		},"]
        out.append("%s\n	%s = {\n		duree = %s,\n%s%s\n	}," % (mot, nom, nombre(duree), plus, "\n".join(L)))
    return "\n".join(out)
def ecrire():
    s = open(MODULE, encoding="utf-8").read(); a, b = s.index("	--<GESTES écrit par gestes.py>"), s.index("	--</GESTES>")
    open(MODULE, "w", encoding="utf-8", newline="\n").write(s[:a] + "	--<GESTES écrit par gestes.py>\n" + table() + "\n" + s[b:])
if __name__ == "__main__": ecrire(); print("écrit :", [(n, round(d / p) + 1) for n, _, d, p, *_ in TEXTE])
