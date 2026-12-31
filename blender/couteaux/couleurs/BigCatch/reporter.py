# -*- coding: utf-8 -*-
"""Reporte l'acier de la base (blender/couteaux/bigcatch/peindre_bigcatch.py : lame, anneau, bavette) dans peindre.py, en y remettant les crochets de
la palette. À relancer si l'agent du modèle retouche son acier : python -I -B reporter.py, puis peindre.py verif (écart 1 au plus), puis peindre.py."""
import os
ICI = os.path.dirname(os.path.abspath(__file__))
lire = lambda f: open(f, encoding="utf-8").read()


def bloc(t, a, b):
    i = t.index(a)
    return i, t.index(b, i)


def r(t, a, b):
    assert t.count(a) == 1, (t.count(a), a)
    return t.replace(a, b)


src, f = lire(os.path.join(ICI, "..", "..", "bigcatch", "peindre_bigcatch.py")), os.path.join(ICI, "peindre.py")
s, METAUX = lire(f), "# ------------------------------------------------------------------ MÉTAUX\n"
i, j = bloc(src, "GRAVE, FILET = ", "\n")
entete = src[i:j] + "\n\n\n"
i, j = bloc(src, "def rampe(", METAUX)
lame = r(src[i:j], "    g = g + (GRAVE - g) * 0.95 * sil\n    C.c = acier(g)\n", """    if P["grave"] is None:
        g = g + (GRAVE - g) * 0.95 * sil
    C.c = acier(g)
    if P["lame"]:
        C.c = P["lame"](C.c, t, k, B, A).astype(np.float32)
    if P["grave"] is not None:                                       # gravure teintée au fond des sillons
        C.pose(0.95 * sil, P["grave"])
""")
i, j = bloc(src, "def anneau():", "def virole():")
anneau = r(r(src[i:j], "C.c = acier(g * (1 + 0.10 * s))", 'C.c = acier(g * (1 + 0.10 * s)) * P["anneau_t"]'), "LAITON *", 'P["bague"] *')
i, j = bloc(src, "def bavette():", "def oeil():")
bavette = r(src[i:j], "* (1 + 0.10 * s))\n    g =", '* (1 + 0.10 * s)) * P["bavette_t"]\n    g =')
for a, b, neuf in (("GRAVE, FILET = ", METAUX, entete + lame), ("def anneau():", "def virole():", anneau), ("def bavette():", "def oeil():", bavette)):
    i, j = bloc(s, a, b)
    s = s[:i] + neuf + s[j:]
open(f, "w", encoding="utf-8", newline="\n").write(s)
print("acier de la base reporté")
