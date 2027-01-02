# -*- coding: utf-8 -*-
"""SIX SHOTS, ANDROMEDA v3 : LES FILMS à la vraie vitesse, la vidéo de référence à gauche, notre geste à droite. Dossier PRIVÉ : jamais dans le dépôt.
  python -I -B film.py <dossier des images de la vidéo> <dossier de sortie> [planches] [geste ...]      (gestes : voir FILMS ; « planches » : des images au lieu des films)
Dossier de la vidéo : r/%04d.jpg = la vidéo à vraie vitesse (30 images/s), l/%04d.jpg = le ralenti complet. Notre geste : les mêmes calculs que le jeu
(simuler.py pour le couteau, le vrai module pour le Sheriff), vrai maillage, vraies cartes si elles sont là. 60 images par seconde."""
import math, os, subprocess, sys
sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ICI, "sheriff", "banc"), os.path.join(ICI, "couteau")]
import numpy as np, OpenImageIO as oiio
FF = os.environ.get("FFMPEG", "ffmpeg"); VRAI = 85.7; L, H = 960, 540
POLICE = "C\\:/Windows/Fonts/arialbd.ttf"
# la place dans la vidéo à l'instant t du geste -> (dossier, numéro d'image) ; ralenti : 85,7 images par seconde réelle
def sortie(t): return "r", (.029 + 9 / VRAI + t) * 30 + 1
def inspection(t): return "r", ((1.148 if t < 1.7 else 2.293) + 10 / VRAI + t) * 30 + 1          # (la pose, plus longue dans la vidéo, est raccourcie de 1,145 s)
def coup1(t): return "l", 459 + 10 + VRAI * t
def coup2(t): return "l", 540 + 7 + VRAI * t
# nom : (arme, scène, durée montrée, place dans la vidéo, titre de gauche, titre de droite)
VID, LENT = "LA VIDEO, VRAIE VITESSE", "LA VIDEO (ralenti remis à vitesse réelle)"
FILMS = {"couteau_sortie": ("k", "sortie", .85, sortie, VID, "ANDROMEDA v3 : sortie, 0,60 s"), "couteau_inspection": ("k", "inspection", 3.45, inspection, VID + " (pose raccourcie)", "ANDROMEDA v3 : inspection, 3,30 s"),
         "couteau_coup_1": ("k", "coup_1", .80, coup1, LENT, "ANDROMEDA v3 : coup 1"), "couteau_coup_2": ("k", "coup_2", .80, coup2, LENT, "ANDROMEDA v3 : coup 2"),
         "couteau_coupe": ("k", "coupe", .85, None, "", "ANDROMEDA v3 : coupe du finisher"), "couteau_attente_A": ("k", "attente_A", 1.4, None, "", "ANDROMEDA v3 : attente A, 1,30 s"), "couteau_attente_B": ("k", "attente_B", 1.6, None, "", "ANDROMEDA v3 : attente B, 1,50 s"),
         "sheriff_sortie": ("s", "sortie", .85, sortie, "LE KARAMBIT DE LA VIDEO", "SHERIFF ANDROMEDA v3 : sortie, 0,60 s"), "sheriff_inspection": ("s", "inspection", 3.1, inspection, "LE KARAMBIT DE LA VIDEO (pose raccourcie)", "SHERIFF ANDROMEDA v3 : inspection, 3,00 s"),
         "sheriff_attente_tour": ("s", "attente_tour", 1.4, None, "", "SHERIFF ANDROMEDA v3 : attente, le tour, 1,30 s"), "sheriff_attente_griffe": ("s", "attente_griffe", 1.3, None, "", "SHERIFF ANDROMEDA v3 : attente, la griffe, 1,20 s"),
         "sheriff_recharge": ("s", "recharge", 2.1, None, "", "SHERIFF ANDROMEDA v3 : recharge, 2,00 s (imposée)"), "sheriff_kills": ("s", "kills", 3.6, None, "", "SHERIFF ANDROMEDA v3 : les cinq kills")}
def lire(c): a = oiio.ImageBuf(c).get_pixels(oiio.FLOAT)[..., :3]; return a
def reduire(a, l, h):
    b = oiio.ImageBuf(np.ascontiguousarray(a.astype(np.float32))); return oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0, l, 0, h, 0, 1, 0, 3)).get_pixels(oiio.FLOAT)
class Couteau:
    """le couteau, dessiné par le rendu du Sheriff (rendu.py) : même lumière, même contour"""
    def __init__(s):
        import rendu, simuler, maille_fbx
        s.R, s.S, s.mod = rendu, simuler, simuler.Module(); G = maille_fbx.charger(simuler.FBX); D = os.path.dirname(simuler.FBX); m = rendu.Modele.__new__(rendu.Modele); m.noms = list(G); m.P = np.concatenate([G[n][0] for n in m.noms]).astype(np.float32); m.N = np.concatenate([G[n][1] for n in m.noms]).astype(np.float32)
        m.UV = np.concatenate([G[n][2] for n in m.noms]).astype(np.float32); m.Q = np.repeat(np.arange(len(G)), [len(G[n][0]) for n in m.noms]); m.tri = {n: np.nonzero(m.Q == i)[0] for i, n in enumerate(m.noms)}; c = lambda n: os.path.join(D, "Andromeda_%s.png" % n)
        m.T, m.M, m.R = rendu.lire8(c("Couleur")), rendu.lire8(c("Metal"), 1)[..., 0], rendu.lire8(c("Rugosite"), 1)[..., 0]; m.E = rendu.lire8(c("Emissif")).max(-1); s.m = m
        a, b = .48, .465; q = [(-a, -b), (a, -b), (a, b), (-a, b)]; Z = np.linspace(-.5, 7, 51); T, N = [], []
        for i in range(4):
            (x0, y0), (x1, y1) = q[i], q[(i + 1) % 4]; n = np.array((y1 - y0, -(x1 - x0), 0)); n = n / np.linalg.norm(n)
            for z0, z1 in zip(Z, Z[1:]): T += [[(x0, y0, z0), (x1, y1, z0), (x1, y1, z1)], [(x0, y0, z0), (x1, y1, z1), (x0, y0, z1)]]; N += [n, n]
        z = Z[0]; T += [[(*q[0], z), (*q[1], z), (*q[2], z)], [(*q[0], z), (*q[2], z), (*q[3], z)]]; N += [(0, 0, -1)] * 2; s.bras = (np.array(T, float), np.array(N, float))
    def images(s, scene, duree):
        d, _, ev = s.S.scenes(s.mod)[scene]; o = []
        for im in s.S.jouer(s.mod, ev, max(d, duree))[0]:
            if -1e-6 <= im["t"] <= duree: o.append(dict(t=im["t"], fov=80, pieces={n: s.S.place(im, n)[:3].ravel() for n in s.m.noms}, sa={n: (.35, 1, 1, 1, 0) for n in s.m.noms}, bras=im["brasD"][:3].ravel(), part=[]))
        return o
    def dessin(s, im, ech=2, cadre=(0, 0, 1920, 1080)): s.R.MODELE, s.R.BRAS = s.m, s.bras; return s.R.image(im, cadre, ech)
class Sheriff:
    def __init__(s):
        import rendu, scenes
        s.R, s.X = rendu, scenes; s.m, s.bras = rendu.Modele(), rendu.bras_()
    def images(s, scene, duree):
        if scene == "kills": I = s.X.jouer(scene=({}, [(.1 + .65 * k, q) for k in range(5) for q in ("tir", "kill")], duree))
        else: I = s.X.jouer(scene)
        return [i for i in I if -1e-6 <= i["t"] <= duree]
    def dessin(s, im, ech=2, cadre=(0, 0, 1920, 1080)): s.R.MODELE, s.R.BRAS = s.m, s.bras; return s.R.image(im, cadre, ech)
ARMES = {}
def arme(a):
    if a not in ARMES: ARMES[a] = Couteau() if a == "k" else Sheriff()
    return ARMES[a]
def video(V, place, t):
    d, n = place(t); n = int(n + .5 if d == "l" else n); d_ = os.path.join(V, d); n = min(max(1, n), len(os.listdir(d_))); return lire(os.path.join(d_, "%04d.jpg" % n)), (d, n)
def film(V, sortie_, nom, tours=3, arret=.45):
    a, scene, duree, place, g, d = FILMS[nom]; A = arme(a); I = A.images(scene, duree); cache, F = {}, []
    for im in I:
        F.append(reduire(A.dessin(im), L, H))
        if place:
            q, k = video(V, place, im["t"])
            if k not in cache: cache[k] = reduire(q, L, H)
            F[-1] = np.concatenate([cache[k], F[-1]], 1)
    F = [(np.clip(x, 0, 1) * 255 + .5).astype(np.uint8) for x in F]; w = F[0].shape[1]; c = os.path.join(sortie_, nom + ".mp4"); t = lambda s, x: "drawtext=fontfile='%s':text='%s':x=%d:y=12:fontsize=22:fontcolor=white:borderw=2" % (POLICE, s.replace(":", "\\:").replace(",", "\\,"), x)
    p = subprocess.Popen([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (w, H), "-r", "60", "-i", "-", "-vf", ",".join(([t(g, 12)] if place else []) + [t(d, w - L + 12)]), "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", c], stdin=subprocess.PIPE)
    for _ in range(tours if duree < 2.9 else 2):
        for x in F + [F[-1]] * int(arret * 60): p.stdin.write(x.tobytes())
    p.stdin.close(); p.wait(); print("FILM", c, len(F), "images", flush=True); return F
INSTANTS = {"couteau_sortie": [0, .03, .07, .10, .13, .17, .20, .23, .27, .30, .33, .37, .42, .47, .53, .60], "couteau_inspection": [.10, .20, .30, .37, .43, .50, .57, .63, .75, .87, 1.20, 1.60, 2.00, 2.40, 2.57, 2.63, 2.70, 2.77, 2.83, 2.90, 2.97, 3.05, 3.15, 3.28],
            "couteau_coup_1": [0, .02, .03, .05, .07, .08, .10, .12, .13, .15, .17, .20, .27, .35, .45, .60], "couteau_coup_2": [0, .03, .07, .10, .12, .13, .15, .17, .18, .20, .22, .25, .33, .42, .52, .65],
            "couteau_coupe": [0, .08, .12, .15, .17, .18, .20, .23, .28, .32, .35, .40, .45, .50, .58, .70], "couteau_attente_A": [.07, .15, .22, .28, .33, .38, .43, .48, .53, .58, .65, .73, .85, .98, 1.10, 1.30], "couteau_attente_B": [.08, .17, .22, .28, .33, .42, .55, .70, .83, .90, .97, 1.02, 1.10, 1.20, 1.35, 1.50],
            "sheriff_sortie": [0, .03, .07, .10, .13, .17, .20, .23, .27, .30, .33, .37, .40, .43, .48, .55], "sheriff_inspection": [.12, .20, .28, .33, .38, .43, .48, .53, .58, .63, .75, .87, .92, .95, 1.15, 1.35, 1.52, 1.80, 2.02, 2.12, 2.25, 2.33, 2.38, 2.43, 2.48, 2.53, 2.58, 2.65, 2.70, 2.90],
            "sheriff_attente_tour": [.07, .14, .22, .28, .33, .37, .42, .45, .50, .53, .58, .62, .70, .75, .87, 1.0], "sheriff_attente_griffe": [.10, .20, .30, .33, .35, .37, .43, .52, .70, .80, .83, .87, .93, .98, 1.05, 1.15]}
def planche(V, O, nom, col=8):
    """la vidéo au-dessus, notre geste en dessous, aux mêmes instants (secondes depuis le début du geste)"""
    a, scene, duree, place, *_ = FILMS[nom]; A = arme(a); I = A.images(scene, duree); H_, B_, L_ = [], [], []
    for t in INSTANTS[nom]:
        im = min(I, key=lambda i: abs(i["t"] - t)); b = A.dessin(im, 4); A.R.ecrit(b, 6, 6, "%.2f" % im["t"]); B_.append(b)
        if place: h = reduire(video(V, place, im["t"])[0], 480, 270); A.R.ecrit(h, 6, 252, "%.2f" % im["t"]); H_.append(h)
    for k in range(0, len(B_), col):
        for R_ in ([H_] if place else []) + [B_]: L_ += R_[k:k + col] + [np.ones((270, 480, 3))] * (col - len(R_[k:k + col]))
    A.R.ecrire(A.R.mosaique(L_, col), os.path.join(O, "planche_" + nom + ".png"))
if __name__ == "__main__":
    V, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True)
    if "planches" in sys.argv:
        for n in [n for n in sys.argv[3:] if n in INSTANTS] or INSTANTS: planche(V, O, n)
        sys.exit()
    for n in sys.argv[3:] or FILMS: film(V, O, n)
