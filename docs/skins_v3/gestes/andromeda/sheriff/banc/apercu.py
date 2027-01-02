# -*- coding: utf-8 -*-
"""Les planches, SANS Blender : le vrai module joué par scenes.py, dessiné par rendu.py.
   python -I -B apercu.py <dossier> [scène[:t1,t2,...]] ... [ech=2] [amb=jour|ombre|nuit] [col=4] [cadre=x0,y0,x1,y1] [nom=fichier]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import scenes
from rendu import image, mosaique, ecrit, ecrire
def planche(noms, ech=2., amb="jour", col=4, cadre=None):
    L = []
    for q in noms:
        n, _, T = q.partition(":"); im = scenes.jouer(n); T = [float(x) for x in T.split(",")] if T else scenes.SCENES[n][4]
        for t in T:
            i = min(im, key=lambda i: abs(i["t"] - t)); F = image(i, cadre or scenes.SCENES[n][3], ech, amb); ecrit(F, 6, 6, "%.2f" % i["t"]); L.append(F)
    return mosaique(L, col)
if __name__ == "__main__":
    o = dict(x.split("=", 1) for x in sys.argv[2:] if "=" in x); noms = [x for x in sys.argv[2:] if "=" not in x] or list(scenes.SCENES)
    P = planche(noms, float(o.get("ech", 2)), o.get("amb", "jour"), int(o.get("col", 4)), tuple(int(x) for x in o["cadre"].split(",")) if "cadre" in o else None)
    ecrire(P, os.path.join(sys.argv[1], o.get("nom", noms[0].split(":")[0]) + ".png"))
