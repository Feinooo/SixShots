# -*- coding: utf-8 -*-
"""Toutes les planches (../planches/), vues par la caméra du jeu, sans Blender.   python -I -B planches.py [nom...]     (~3 min, 6 programmes à la fois)"""
import os, subprocess, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); DOS = os.path.normpath(os.path.join(ICI, "..", "planches"))
DUO = lambda k: ({"serie": k}, [(0, "tir"), (0, "kill")], .8)
# nom : [(scène, instants)], cadre (px du 1080p), réduction, colonnes, ciel
INSP = [.10, .22, .32, .38, .42, .46, .55, .65, .78, .90, 1.02, 1.12, 1.22, 1.40, 1.58, 1.72, 1.90, 2.05, 2.15, 2.22, 2.28, 2.45, 2.62, 2.80]
P = {
    "sortie": ([("sortie", [.03, .08, .13, .17, .20, .23, .26, .30, .34, .38, .42, .46, .50, .60])], (700, 260, 1560, 1000), 2, 7, "clair"),
    "tir_hanche": ([("tir_hanche", [-.02, 0, .017, .033, .05, .067, .083, .10, .15, .30])], (880, 440, 1420, 860), 1, 5, "clair"),
    "tir_visee": ([("tir_visee", [-.05, 0, .017, .033, .05, .067, .083, .10, .15, .40])], (720, 440, 1200, 860), 1, 5, "clair"),
    "recharge": ([("recharge", [.05, .13, .22, .38, .60, .85, 1.10, 1.30, 1.38, 1.42, 1.46, 1.50, 1.56, 1.60, 1.65, 1.70, 1.80, 1.98])], (560, 180, 1660, 1000), 2, 6, "clair"),
    "inspection": ([("inspection", INSP)], (560, 260, 1640, 1040), 2, 6, "clair"),
    "attente_A": ([("attente_a", [.10, .20, .28, .34, .40, .46, .50, .56, .62, .68, .74, .80, 1.00, 1.20])], (880, 300, 1640, 1000), 2, 7, "clair"),
    "attente_B": ([("attente_b", [.10, .20, .26, .32, .38, .44, .52, .60, .68, .76, .84, .90, .96, 1.20])], (880, 300, 1640, 1000), 2, 7, "clair"),
    "kills_1_a_5": ([(DUO(k), [.03, .07, .11, .16, .22, .30, .45]) for k in range(5)], (860, 380, 1480, 900), 1, 7, "clair"),
    "ombre": ([("sortie", [.23, .30, .46]), ("inspection", [.46, .65, 1.12, 1.58, 2.22]), (DUO(4), [.11, .30]), ("recharge", [.60, 1.50])], (560, 260, 1640, 1000), 2, 4, "ombre"),
    "gros_plans": ([("inspection", [.46, .62, 1.12, 1.72])], (560, 380, 1560, 980), 1, 2, "clair"),
}
def faire(nom):
    from rendu import image, ecrit, mosaique, A
    from scenes import SCENES, jouer
    liste, c, ech, col, fond = P[nom]; L = []
    for sc, ts in liste:
        o, ev, duree, *_ = SCENES[sc] if isinstance(sc, str) else sc; im = jouer(scene=(o, ev, max(duree, max(ts) + .05)))
        for t in ts: i = min(im, key=lambda i: abs(i["t"] - t)); Fi = image(i, c, ech, fond); ecrit(Fi, 6, 6, "%.2f" % i["t"], (0, 0, 0)); L.append(Fi)
    A.ecrire(os.path.join(DOS, nom + ".png"), mosaique(L, col)); print("PLANCHE", nom, flush=True)
if __name__ == "__main__":
    if sys.argv[1:2] == ["--un"]: faire(sys.argv[2])
    else:
        os.makedirs(DOS, exist_ok=True); noms = sys.argv[1:] or list(P); cours = []
        for n in noms:
            while len([p for p in cours if p.poll() is None]) >= 6: [p for p in cours if p.poll() is None][0].wait()
            cours.append(subprocess.Popen([sys.executable, "-I", "-B", os.path.abspath(__file__), "--un", n]))
        for p in cours: p.wait()
