"""ANDROMEDA : la référence et notre aperçu, côte à côte, aux mêmes instants (planches PRIVÉES : jamais dans le dépôt).
  python.exe -I -B comparer.py <dossier des images f/<clip>/0001.png> <dossier de sortie> <geste> [images=8,12,...|n=16] [cols=8] [haut=270]"""
import sys, os; sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np, gestes as M, choregraphie as C, apercu as A
CLIP = {"sortieAndromeda": "sortie", "inspectionAndromeda": "inspection", "coupAndromeda1": "coup1", "coupAndromeda2": "coup2"}
def planche(W, sortie, nom, g, images, col, h, v):
    """deux rangées par ligne : en haut la référence (numéro de l'image), en dessous la nôtre (instant)"""
    hauts, bas = [], []
    for f in images:
        k = os.path.join(W, CLIP[nom], "%04d.png" % f); R = A.reduire(A.lire(k), 720 // h * 1) if 720 % h == 0 else None; R = R.copy(); R[:9 * h // 45 + 2, :h * 16 // 25] = R[9 * h // 45 + 3, :h * 16 // 25]; A.ecrire(R, 5, 5, str(f)); hauts.append(R)
        t = g.T.inverse(f); i = int(round(t / g.pas)); im = v.image(M.image(g, i), h); A.ecrire(im, 5, 5, "%.3f" % t); bas.append(im)
    L = []
    for k in range(0, len(hauts), col): a, b = hauts[k:k + col], bas[k:k + col]; n = col - len(a); vide = [np.zeros_like(a[0])] * n; L += a + vide + b + vide
    print(nom, A.planche(L, col, os.path.join(sortie, nom + ".png")))
if __name__ == "__main__":
    opt = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); W, sortie, nom = [a for a in sys.argv[1:] if "=" not in a]; g = M.articuler(C.tous(M, [nom])[nom]); a, b = g.f[0], g.f[-1]
    I = [int(x) for x in opt["images"].split(",")] if "images" in opt else np.linspace(np.ceil(a), b, int(opt.get("n", 16))).astype(int).tolist()
    planche(W, sortie, nom, g, I, int(opt.get("cols", 8)), int(opt.get("haut", 180)), A.Vue(float(opt.get("pas", .02))))
