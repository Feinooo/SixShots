"""Vidéo / jeu, côte à côte, aux mêmes instants. comparer.py <geste> [col=8] [n=24] [de=] [a=] [essai] : essai = la chorégraphie continue ; sinon le vrai module dans le simulateur.
Écrit dans le dossier PRIVÉ (les images de la vidéo ne vont jamais dans le dépôt)."""
import sys
from choregraphie import *
from rendu import Rendu
from video import images, planche, ecrire, PRIVE
SORTIE = PRIVE + "/gestes_switchback/"
CLIP = dict(sortie=("papillon_sortie_ralenti", lambda tv: 91 + tv * 400), inspection=("papillon_inspection_ralenti", None), coup1=("papillon_coups", lambda tv: 31 + tv * 400), coup2=("papillon_coups", lambda tv: 364 + tv * 400))
def image_v(nom, tv):
    if nom != "inspection": return min(617, int(round(CLIP[nom][1](tv))))
    a, b = (452 - 78) / 400, (452 - 78) / 400 + 1.70
    return int(round(78 + tv * 400 if tv <= a else 452 + (tv - a) / (b - a) * 162 if tv < b else 614 + (tv - b) * 400))
def vue_continue(f, t, bras, pc=0.0):
    T, L, B, g = f(t); R = Z.MAIN @ main(manche(T, L), g); ex = {}; S = Z.tr(g); la = S @ pivot((1, 0, 0), AL, L); ma = la @ pivot((1, 0, 0), AM, B)
    for n, c in (("Corps_MancheB", S), ("Corps_VisB", S), ("Teinte_Lame", la), ("Corps_Goujon", la), ("Corps_MancheA", ma), ("Corps_VisA", ma)): ex[n] = Z.ROT @ c @ np.linalg.inv(Z.ROT)
    return dict(W=R, R=R, ex=ex, brasD=Z.cadreBras(R, bras[0], .8391, 16 / 9, t, pc), brasG=Z.cadreBras(Z.MAIN_GAUCHE, bras[1], .8391, 16 / 9, t), val=dict(Lame=L, MancheA=B), t=t)
def lire_images(clip, N):
    u = sorted(set(N)); d = {}
    for n in u:
        if n not in d:
            g = [m for m in u if n <= m < n + 60]; I = images(clip, n, g[-1] - n + 1); d.update({m: I[min(m - n, len(I) - 1)] for m in g})
    return d
def comparer(nom, instants, tv, ims, col, sortie, h=300, x0=.30, etiq=None, cadre=None):
    w = h * 16 // 9; R = Rendu(w, h, longueurs=(Z._b[6], 4.8)); N = [image_v(nom, tv(t)) for t in instants]; V = lire_images(CLIP[nom][0], N); A = []
    for t, n, im in zip(instants, N, ims):
        v = V[n].astype(np.float32); k = 720 / h; yy = (np.arange(h) * k).astype(int); xx = (np.arange(w) * k).astype(int); v = (v[yy][:, xx] + v[np.minimum(yy + 1, 719)][:, xx] + v[yy][:, np.minimum(xx + 1, 1279)] + v[np.minimum(yy + 1, 719)][:, np.minimum(xx + 1, 1279)]) / 4
        j = R.image(im, Z.place); a, b, c, e = cadre or (x0, 0, 1, 1); a, c, b, e = int(a * w), int(c * w), int(b * h), int(e * h); A.append(np.vstack([v[b:e, a:c], np.full((2, c - a, 3), 255), j[b:e, a:c]]).astype(np.uint8))
    ecrire(sortie, planche(A, col, [etiq(t, im) if etiq else "%.3f L%.0f B%.0f" % (t, im["val"]["Lame"], im["val"]["MancheA"]) for t, im in zip(instants, ims)])); print(sortie)
if __name__ == "__main__":
    nom = sys.argv[1]; o = dict(a.split("=") for a in sys.argv[2:] if "=" in a); f, d, tv = GESTES[nom]; T = np.linspace(float(o.get("de", 0)), float(o.get("a", d)), int(o.get("n", 24))); bras = Z.bras_neufs(); coup = nom.startswith("coup")
    if "essai" in sys.argv: pc = lambda t: min(1, max(0, t / .03)) * (1 - doux(t, .6, .75)) if coup else 0.0; ims = [vue_continue(f, t, bras, pc(t)) for t in T]
    else:                                                       # le VRAI AnimsSwitchback.lua, joué par le simulateur du moteur
        mod = Z.Module(); ev = {"sortie": [(0, "geste", mod.SORTIE)], "inspection": [(0, "geste", mod.INSPECTIONS[0])], "coup1": [(0, "coup", 1)], "coup2": [(0, "coup", 2)], "attenteA": [(0, "geste", mod.ATTENTES[0])], "attenteB": [(0, "geste", mod.ATTENTES[1])]}[nom]; J = Z.jouer(mod, ev, d, pas=1 / 240)[0]; ims = [min(J, key=lambda i: abs(i["t"] - t)) for t in T]
    comparer(nom, T, tv, ims, int(o.get("col", 8)), SORTIE + o.get("nom", "essai_%s" % nom) + ".jpg", x0=0 if coup else .30, h=int(o.get("h", 300)), cadre=[float(x) for x in o["cadre"].split(",")] if "cadre" in o else None)
