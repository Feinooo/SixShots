"""
SIX SHOTS, mission COUTEAUX : les chronologies des pièces mobiles (MONARCH, BIG CATCH) écrites dans DIRECTION_ARTISTIQUE.md, et leur contrôle.
Lancer : "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P docs/couteaux/gestes_pieces.py [-- <image.png>]
Contrôle, 120 images par seconde : vitesse des pièces, poing traversé, réticule caché, retour à 0 (couteau ouvert) à la fin.
Avec un chemin d'image : une planche (une vignette toutes les 0,1 s), pour regarder.

Clés : { secondes, valeur [, courbe du segment qui part de la clé] }. Degrés : + = sens inverse des aiguilles d'une montre à l'écran.
  L = Lame autour du Manche A (0 ouvert, 180 fermé) ; B = Manche B autour de la lame (0 ouvert, 180 fermé) ; Av = avance vers l'oeil (studs)
  Ro = roulis autour de la lame ; T = tour autour de l'anneau ; F = flip dans la paume ; mx, my = main décalée (studs, droite et haut)
"""
import math, os, sys
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import silhouettes as S

GESTES = {
 "MONARCH sortie": (0.85, dict(
    my=[(0,-1.25,"vif"),(0.14,-0.25,"lin"),(0.50,-0.25),(0.66,0)], mx=[(0,0.35,"vif"),(0.14,0)], F=[(0,95,"vif"),(0.14,0)], Av=[(0,.85,"lin"),(0.57,.85),(0.64,0)],
    L=[(0,180,"lent"),(0.10,180,"doux"),(0.24,90,"lin"),(0.28,78),(0.33,96),(0.40,56),(0.57,0)],
    B=[(0,180,"lin"),(0.14,180,"doux"),(0.25,90,"lin"),(0.28,102),(0.33,84),(0.40,172),(0.57,0)])),
 "MONARCH inspection A": (2.30, dict(
    Av=[(0,0),(0.12,.85,"lin"),(1.86,.85),(1.96,0)], my=[(0,0),(0.14,-0.35,"lin"),(1.60,-0.35),(1.90,0.10),(2.30,0)],
    B=[(0,0,"lin"),(0.12,0),(0.30,180,"lin"),(0.46,180),(0.58,90,"lin"),(0.62,102),(0.68,84,"lin"),(0.74,84),(0.90,180,"lin"),(1.36,180),(1.44,172),(1.58,0)],
    L=[(0,0,"lin"),(0.30,0),(0.46,90,"lin"),(0.58,90),(0.62,78),(0.68,96,"lin"),(0.74,96),(0.90,180,"lin"),(1.24,180),(1.40,90),(1.58,0)],
    F=[(0,0,"lin"),(0.90,0),(1.22,-360)], Ro=[(0,0,"lin"),(1.58,0),(1.86,360)])),
 "MONARCH inspection B": (2.50, dict(
    Av=[(0,0),(0.10,.85,"lin"),(2.14,.85),(2.24,0)], my=[(0,0),(0.12,-0.40,"lin"),(1.86,-0.40),(2.16,0.10),(2.50,0)],
    L=[(0,0,"lin"),(0.10,0),(0.26,180,"lin"),(0.60,180),(0.65,168),(0.70,180),(0.76,164),(0.98,90,"lin"),(1.03,78),(1.09,98,"lin"),(1.16,98),(1.32,0,"lin"),(1.48,0),(1.64,180,"lin"),(1.68,180),(1.86,0)],
    B=[(0,0,"lin"),(0.26,0),(0.42,180,"lin"),(0.60,180),(0.65,168),(0.70,180),(0.76,164),(0.98,90,"lin"),(1.03,102),(1.09,82,"lin"),(1.16,82),(1.32,0,"lin"),(1.48,180,"lin"),(1.68,180),(1.86,0)],
    F=[(0,0,"lin"),(0.42,0),(0.58,84,"lin"),(0.80,84),(0.98,0)], Ro=[(0,0,"lin"),(1.86,0),(2.14,-360)])),
 "MONARCH attente A": (1.10, dict(Av=[(0,0),(0.14,.60,"lin"),(0.90,.60),(1.06,0)], B=[(0,0,"lin"),(0.14,0),(0.30,62),(0.46,0,"lin"),(0.54,0),(0.70,50),(0.86,0)])),
 "MONARCH attente B": (1.70, dict(my=[(0,0),(0.18,-0.35,"lin"),(1.10,-0.35),(1.60,0)], Av=[(0,0),(0.14,.85,"lin"),(1.46,.85),(1.60,0)], B=[(0,0,"lin"),(0.14,0),(0.42,180,"lin"),(0.80,180),(1.08,0)], L=[(0,0,"lin"),(0.42,0),(0.62,34),(0.84,0)])),
 "MONARCH coup 1 (retour)": (0.78, dict(Av=[(0,0,"lin"),(0.24,0),(0.36,.85,"lin"),(0.66,.85),(0.73,0)], B=[(0,0,"lin"),(0.24,0),(0.42,165,"lin"),(0.53,165),(0.67,0)], my=[(0,-3,"lin"),(0.54,-0.7),(0.75,0)])),
 "MONARCH coup 2 (retour)": (0.78, dict(Av=[(0,0,"lin"),(0.50,0),(0.54,.85,"lin"),(0.66,.85),(0.73,0)], L=[(0,0,"lin"),(0.50,0),(0.54,70,"lin"),(0.56,70),(0.66,0)], my=[(0,-3,"lin"),(0.54,-0.7),(0.75,0)])),
 "BIG CATCH sortie": (0.85, dict(
    mx=[(0,1.10,"lin"),(0.24,0.95),(0.42,0)], my=[(0,-2.10,"vif"),(0.12,-1.30,"lin"),(0.24,-1.15),(0.42,0)], Av=[(0,.85,"lin"),(0.40,.85),(0.49,0)],
    T=[(0,450,"lin"),(0.04,430,"lin"),(0.40,0,"vif"),(0.44,-7),(0.52,0)])),
 "BIG CATCH inspection": (2.20, dict(
    mx=[(0,0),(0.16,0.95,"lin"),(1.50,0.95),(1.74,0)], my=[(0,0),(0.16,-1.10,"lin"),(1.50,-1.10),(1.74,0.10),(2.20,0)], Av=[(0,0),(0.14,.85,"lin"),(1.60,.85),(1.72,0)],
    T=[(0,0,"lin"),(0.10,0,"lent"),(0.24,60,"lin"),(0.80,720,"vif"),(0.84,728),(0.90,720,"lin"),(1.00,720,"lent"),(1.14,660,"lin"),(1.60,0,"vif"),(1.64,-7),(1.72,0)])),
 "BIG CATCH attente A": (1.30, dict(Av=[(0,0),(0.16,.85,"lin"),(1.10,.85),(1.26,0)], T=[(0,0,"lin"),(0.14,0),(0.36,34),(0.58,-10),(0.80,20),(1.02,0)])),
 "BIG CATCH attente B": (1.50, dict(mx=[(0,0),(0.24,0.95,"lin"),(1.10,0.95),(1.40,0)], my=[(0,0),(0.24,-1.10,"lin"),(1.10,-1.10),(1.40,0)], Av=[(0,0),(0.20,.85,"lin"),(1.22,.85),(1.36,0)],
    T=[(0,0,"lin"),(0.16,0),(1.18,360)])),
}
def courbe(n, u): return {"lin": u, "vif": 1 - (1 - u) ** 2, "lent": u * u}.get(n, u * u * (3 - 2 * u))
def val(c, t):
    if not c: return 0.0
    if t <= c[0][0]: return c[0][1]
    for a, b in zip(c, c[1:]):
        if t <= b[0]: return a[1] + (b[1] - a[1]) * courbe(a[2] if len(a) > 2 else "doux", (t - a[0]) / (b[0] - a[0]))
    return c[-1][1]
def rot(v, axe, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); o = v.copy(); i, j = {"x": (1, 2), "y": (2, 0)}[axe]
    o[..., i], o[..., j] = v[..., i] * c - v[..., j] * s, v[..., i] * s + v[..., j] * c
    return o
def etat(nom, c, t, fabrique):
    g = lambda k: val(c.get(k), t)
    P = fabrique(S.monarch(-g("L"), -g("B")) if nom.startswith("MONARCH") else S.big_catch(-g("T")))
    P = rot(P, "y", g("Ro"))                                 # roulis, puis avance, puis flip dans la paume
    P[..., 0] -= g("Av")
    P = rot(P, "x", -g("F"))
    return P, np.array([g("mx"), g("my"), 0.0])
def controler():
    print("%-26s %-34s %-14s %-24s %s" % ("GESTE", "vitesse maxi (degres/s)", "poing traverse", "reticule cache (rayon 40 px)", "fin a 0"))
    for nom, (duree, c) in GESTES.items():
        t = np.arange(0, duree + 1e-6, 1 / 120)
        v = {k: max(abs(np.diff([val(c[k], x) for x in t]))) * 120 for k in ("L", "B", "T", "F", "Ro") if k in c}
        poing, cache = 0.0, []
        for x in t:
            P, m = etat(nom, c, x, lambda f: S.grille(f, 0.035))
            C = S.vers_camera(P)
            if val(c.get("Av"), x) > 0.80: poing = max(poing, S.dans_bras(C).mean())   # (en dessous : le manche rentre dans la main, c'est voulu)
            q, z = S.projeter(C + m)
            if np.hypot(q[:, 0] - 960, q[:, 1] - 540).min() < 40: cache.append(x)
        fin = all(abs((val(k, duree) + 180) % 360 - 180) < 0.01 for k in c.values())
        print("%-26s %-34s %5.1f %%        %-28s %s" % (nom, " ".join("%s %d" % (k, n) for k, n in v.items()), 100 * poing,
              "jamais" if not cache else "%.2f a %.2f s (%d images/60)" % (cache[0], cache[-1], len(cache) / 2), "oui" if fin else "NON"))
def planche(chemin):
    n = max(int(d / 0.1) + 1 for d, _ in GESTES.values()); w, h = 150, 120
    t = S.Toile(n * w, len(GESTES) * (h + 18), (246, 247, 249)); bras = S.boite_bras()
    for j, (nom, (duree, c)) in enumerate(GESTES.items()):
        t.ecrire(4, j * (h + 18) + 13, nom, 13, (30, 30, 34))
        for i in range(int(duree / 0.1) + 1):
            x, y = i * w, j * (h + 18) + 18; b = (x, y, x + w - 4, y + h - 2)
            t.rect(*b, (226, 229, 234)); P, m = etat(nom, c, i * 0.1, S.extruder)
            for tri, col in ((bras + m, (150, 152, 158)), (S.vers_camera(P) + m, (12, 12, 14))):
                q, z = S.projeter(tri); t.tri((q - np.array([960, 540])) * 0.135 + np.array([x + 50, y + 34]), -1 / z, col, 0, b)
            t.rect(x + 48, y + 32, x + 52, y + 36, (220, 50, 50))
            t.ecrire(x + 4, y + h - 8, "%.1f" % (i * 0.1), 10, (90, 92, 98))
    t.png(chemin)
if __name__ == "__main__":
    controler()
    if "--" in sys.argv: planche(sys.argv[sys.argv.index("--") + 1])
