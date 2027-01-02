# -*- coding: utf-8 -*-
"""Toutes les planches (../planches/), vues par la caméra du jeu, sans Blender.   python -I -B planches.py [nom...]     (~3 min, 6 programmes à la fois)"""
import os, subprocess, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); DOS = os.path.normpath(os.path.join(ICI, "..", "planches"))
DUO = lambda k: ({"serie": k}, [(0, "tir"), (0, "kill")], .8)
# nom : [(scène, instants)], cadre (px du 1080p), réduction, colonnes, ciel
INSP = [.15, .30, .50, .57, .60, .63, .67, .70, .73, .78, .83, .88, .92, .95, .98, 1.03, 1.06, 1.20, 1.45, 1.52, 1.58, 1.65, 1.72, 1.90, 2.08, 2.17, 2.22, 2.26, 2.30, 2.36, 2.43, 2.50, 2.55, 2.70, 2.86, 3.00, 3.17, 3.28, 3.40, 3.50, 3.56, 3.60, 3.63, 3.67, 3.70, 3.74, 3.80, 4.05]
P = {
    "sortie": ([("sortie", [.03, .08, .13, .18, .22, .25, .28, .31, .34, .37, .40, .43, .50, .60])], (700, 260, 1560, 1000), 2, 7, "clair"),
    "tir_hanche": ([("tir_hanche", [-.02, 0, .017, .033, .05, .067, .083, .10, .15, .30])], (880, 440, 1420, 860), 1, 5, "clair"),
    "tir_visee": ([("tir_visee", [-.05, 0, .017, .033, .05, .067, .083, .10, .15, .40])], (720, 440, 1200, 860), 1, 5, "clair"),
    "recharge": ([("recharge", [.05, .10, .13, .17, .22, .30, .38, .47, .60, .78, .90, 1.10, 1.30, 1.37, 1.41, 1.44, 1.47, 1.50, 1.53, 1.56, 1.60, 1.80])], (560, 180, 1660, 1000), 2, 6, "clair"),
    "inspection": ([("inspection", INSP)], (560, 260, 1640, 1040), 3, 8, "clair"),
    "attente_A": ([("attente_a", [.20, .40, .52, .58, .62, .65, .68, .72, .77, .82, .86, .92, 1.30, 1.37])], (880, 400, 1560, 960), 2, 7, "clair"),
    "attente_B": ([("attente_b", [.25, .29, .35, .46, .52, .63, .69, .80, .86, 1.0, 1.10, 1.17, 1.24, 1.40])], (880, 400, 1560, 960), 2, 7, "clair"),
    "kills_1_a_5": ([(DUO(k), [.05, .10, .15, .20, .24, .30, .36]) for k in range(5)], (860, 380, 1320, 800), 1, 7, "clair"),
    "geste_coupe": ([("coupe", [.60, .63, .65, .67, .68, .70, .72, .73, .75, .80])], (560, 300, 1400, 960), 2, 5, "clair"),
    "ombre": ([("sortie", [.25, .34, .40]), ("inspection", [.70, 1.58, 2.28, 3.05, 3.67]), (DUO(4), [.15, .24]), ("recharge", [.60, 1.50])], (560, 260, 1640, 1000), 2, 4, "ombre"),
    "gros_plans": ([("inspection", [.70, .767, 1.02, 1.58, 2.28, 3.05, 3.667])], (560, 380, 1560, 980), 1, 2, "clair"),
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
