"""BLACKTHORN : la référence et notre aperçu, côte à côte, aux mêmes instants (planches et films PRIVÉS : jamais dans le dépôt).
  bash py.sh comparer.py <dossier des images 0001.jpg...> <dossier de sortie> <geste> [images=8,12,...|n=16] [cols=8] [haut=180] [film=1 : toutes les images du jeu à 60 par seconde, en png, pour ffmpeg] [peint=1 : la vraie peinture, rendu.py, plus lent]"""
import sys, os; sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np, gestes as M, choregraphie as C, apercu as A
class Peint:
    def image(self, im, h): import rendu; return rendu.image(im, h).copy()
def vraie(nom, f):
    """numéro de l'image dans l'extrait (l'inspection saute la deuxième lecture des poses)"""
    return int(round(f + 231)) if nom.startswith("inspection") and f > 482.5 else int(round(f))
def reference(W, nom, f, h):
    R = A.lire(os.path.join(W, "%04d.jpg" % vraie(nom, f))); R = A.reduire(R, 720 // h) if 720 % h == 0 else R; return R.copy()
def planche(W, sortie, nom, g, images, col, h, v):
    """deux rangées par ligne : en haut la référence (numéro de l'image), en dessous la nôtre (instant)"""
    hauts, bas = [], []
    for f in images:
        R = reference(W, nom, f, h); A.ecrire(R, 5, 5, str(vraie(nom, f))); hauts.append(R)
        t = g.T.inverse(f); i = int(round(t / g.pas)); im = v.image(M.image(g, i), h); A.ecrire(im, 5, 5, "%.3f" % t); bas.append(im)
    L = []
    for k in range(0, len(hauts), col): a, b = hauts[k:k + col], bas[k:k + col]; n = col - len(a); vide = [np.zeros_like(a[0])] * n; L += a + vide + b + vide
    print(nom, A.planche(L, col, os.path.join(sortie, nom + ".png")))
if __name__ == "__main__":
    opt = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); W, sortie, nom = [a for a in sys.argv[1:] if "=" not in a]; g = M.articuler(C.tous(M, [nom])[nom]); a, b = g.f[0], g.f[-1]; v = Peint() if "peint" in opt else A.Vue(float(opt.get("pas", .02))); h = int(opt.get("haut", 180))
    if "film" in opt:
        for i, t in enumerate(np.arange(0, g.duree + 1e-6, 1 / 60)): A.planche([reference(W, nom, max(g.T(t), 1), h), v.image(M.image(g, min(len(g.ts) - 1, int(round(t / g.pas)))), h)], 2, os.path.join(sortie, "%s_%04d.png" % (nom, i)))
    else:
        I = [int(x) for x in opt["images"].split(",")] if "images" in opt else np.linspace(np.ceil(a), b, int(opt.get("n", 16))).astype(int).tolist(); planche(W, sortie, nom, g, I, int(opt.get("cols", 8)), h, v)
