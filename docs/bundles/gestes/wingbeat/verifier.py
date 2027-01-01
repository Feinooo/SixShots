# -*- coding: utf-8 -*-
"""
Contrôles de géométrie, sur le vrai modèle et sans Blender (après simuler.py) -> banc/collisions.txt
  1. aile avant / aile arrière, ailes / arme, ailes gauches / droites : triangles qui se croisent, pour TOUS les angles que le module a produits (banc/angles.json)
  2. visée : aucune aile au-dessus de la ligne de mire, à aucun angle permis
  3. hanche : distance, à l'écran, entre le réticule et ce qui vole (petit monarque, écailles) et les ailes, sur toutes les images des planches
    python -I -B verifier.py [ecran]        (ecran : seulement 3)
"""
import json, math, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(ICI, "banc")
Z = np.load(os.path.join(B, "mailles.npz"))
M = {n[:-2]: Z[n].astype(float) for n in Z.files if n.endswith("/p")}
P = json.load(open(os.path.join(B, "pieces.json")))
R = {n: np.array(v) for n, v in P["reperes"].items()}
AX = {"G": (R["AxeVoilure_G"], -1.0), "D": (R["AxeVoilure_D"], 1.0)}
lignes, echecs = [], 0


def dire(ok, t):
    global echecs
    echecs += not ok
    lignes.append(("ok     " if ok else "ÉCHEC  ") + t)
    print(lignes[-1], flush=True)


def aile(c, i, a):
    """l'aile ouverte de a degrés : autour de l'axe (0, 0, ±1) qui passe par le repère"""
    o, s = AX[c]
    t = math.radians(a) * s
    m = np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]])
    return (M["Voilure_%s_%d" % (c, i)] - o) @ m.T + o


def croise(A, C):
    """nombre de triangles de A percés par une arête de C, ou l'inverse (segment contre triangle, après tri par boîtes)"""
    A = A[((A.max(1) >= C.min((0, 1))) & (A.min(1) <= C.max((0, 1)))).all(1)]                 # d'abord : seulement ce qui est dans la boîte de l'autre
    if not len(A):
        return 0
    C = C[((C.max(1) >= A.min((0, 1))) & (C.min(1) <= A.max((0, 1)))).all(1)]
    if not len(C):
        return 0
    a0, a1, c0, c1 = A.min(1), A.max(1), C.min(1), C.max(1)
    I, J = np.nonzero((a0[:, None] <= c1[None]).all(2) & (c0[None] <= a1[:, None]).all(2))
    if not len(I):
        return 0
    touche = np.zeros(len(I), bool)
    for T, S in ((A[I], C[J]), (C[J], A[I])):
        e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
        for k in range(3):
            o, d = S[:, k], S[:, (k + 1) % 3] - S[:, k]
            h = np.cross(d, e2)
            det = (e1 * h).sum(1)
            with np.errstate(divide="ignore", invalid="ignore"):
                f = 1 / det
                s = o - T[:, 0]
                u = f * (s * h).sum(1)
                q = np.cross(s, e1)
                v, t = f * (d * q).sum(1), f * (e2 * q).sum(1)
            touche |= (np.abs(det) > 1e-12) & (u > 1e-4) & (v > 1e-4) & (u + v < 1 - 1e-4) & (t > 1e-4) & (t < 1 - 1e-4)
    return int(len(set(I[touche])))


couples = np.array(json.load(open(os.path.join(B, "angles.json")))["paires"], float) / 2
if "ecran" in sys.argv:
    couples = np.zeros((1, 2))
a1, a2 = couples[:, 0], couples[:, 1]
d = a1 - a2
# 0. témoins : le test sait voir un croisement
if "ecran" not in sys.argv:
    t1, t2 = croise(aile("G", 1, 0), aile("G", 2, 20)), croise(aile("G", 1, -25), M["Corps_Canon"])
    dire(t1 > 0 and t2 > 0, "témoins (aile arrière 20° devant l'autre ; aile rentrée de 25° dans le canon) : %d et %d triangles croisés, vus" % (t1, t2))
# 1a. même charnière : seul l'écart entre les deux ailes compte
mal = [(round(x, 2), croise(aile("G", 1, 0), aile("G", 2, -x))) for x in np.arange(math.floor(d.min() * 4) / 4, d.max() + .25, .25)]
fixe = dict(mal).get(0.0, 0)
pire = max(mal, key=lambda q: q[1])
dire(pire[1] <= fixe, "aile avant / arrière, écarts %.2f à %.2f : %d triangles croisés au pire (écart %.2f) ; au dessin du modèle (écart 0) : %d" % (d.min(), d.max(), pire[1], pire[0], fixe))
# 1b. ailes / arme : une fois par degré (le biais des flancs ajoute 0,9)
corps = {n: M[n] for n in M if n.startswith(("Corps_", "Barillet", "Chien", "Grue", "Detente"))}
for i, x in ((1, a1), (2, a2)):
    sur = {}
    for a in range(int(max(0, math.floor(x.min() - .9))), int(math.ceil(x.max() + .9)) + 1):
        for n, q in corps.items():
            c = croise(aile("G", i, a), q)
            if c:
                sur.setdefault(n, {})[a] = c
    base = {n: v.get(0, 0) for n, v in sur.items()}
    dire(all(max(v.values()) <= max(base[n], 2) for n, v in sur.items()), "aile %d / arme, %d à %d° : %s" % (i, x.min(), x.max(), " ; ".join(
        "%s jusqu'à %d triangles (à %d°), fermée %d" % (n, max(v.values()), max(v, key=v.get), base[n]) for n, v in sur.items()) or "rien ne se croise"))
# 1c. les deux flancs, relevés au-dessus du canon
pire = (0, 0, 0)
for a, b in sorted({(round(x), round(y)) for x, y in couples if x > 120}):
    for e in (-.9, .9):
        for i, x in ((1, a), (2, b)):
            for j, y in ((1, a), (2, b)):
                if i <= j or e > 0:
                    pire = max(pire, (croise(aile("G", i, min(x - e, 165.9)), aile("D", j, min(y + e, 165.9))), a, b))
dire(pire[0] == 0, "ailes gauches / droites au-dessus du canon : %d triangles croisés au pire (%d / %d°)" % pire)
# 1d. tout ce qui bouge, sur les images des planches : ailes contre barillet ouvert, grue, cartouches ; et contre le bras
IM = json.load(open(os.path.join(B, "images.json")))
def monde(n, m):
    m = np.array(m).reshape(3, 4)
    return M[n] @ m[:, :3].T + m[:, 3]
mal, bras = {}, {}
for im in IM if "ecran" not in sys.argv else []:
    W = [monde(n, q["m"]) for n, q in im["pieces"].items() if n.startswith("Voilure")]
    if im["nom"].startswith("recharge"):
        for n, q in im["pieces"].items():
            if n in M and q["a"] > .35 and n.startswith(("Barillet", "Grue", "Chien")):
                c = sum(croise(w, monde(n, q["m"])) for w in W)
                if c:
                    mal[im["nom"] + " " + n] = c
    c = sum(croise(w, monde("Bras", im["bras"])) for w in W)
    if c:
        bras[im["nom"]] = c
dire(not mal, "recharge, barillet ouvert contre les ailes : %s" % (mal or "rien ne se croise"))
dire(all(n.startswith("inspection") for n in bras), "ailes contre le bras : %s" % (bras or "rien ne se croise"))
# 2. visée : œil sur la ligne de mire, à 2,7 du repère de prise (ArenaJeu) ; plafond 52°, et le biais ne joue pas en visée
mire, haut = R["Visee"][1], -1e9
for a in range(0, 54):
    for i in (1, 2):
        v = aile("G", i, a).reshape(-1, 3)
        haut = max(haut, ((v[:, 1] - mire) / (2.7 - v[:, 2])).max())
f = 360 / math.tan(math.radians(80 * .72 / 2))
dire(haut < 0, "visée, ailes de 0 à 53° : le plus haut point reste %.0f px SOUS la ligne de mire" % (-haut * f))
# 3. hanche
G = {}
for im in IM:
    f = 360 / math.tan(math.radians(im["fov"] / 2))
    nom, x = im["nom"].split("|")
    def loin(pts):
        z = np.maximum(-pts[:, 2], 1e-3)
        return float(np.hypot(f * pts[:, 0] / z, f * pts[:, 1] / z).min())
    def pose(n, m, s=1):
        m = np.array(m).reshape(3, 4)
        return M[n].reshape(-1, 3) * s @ m[:, :3].T + m[:, 3]
    L = {"ailes": min([loin(pose(n, q["m"])) for n, q in im["pieces"].items() if n.startswith("Voilure") and n in M] or [999])}
    mo = [loin(pose("SW_" + n, q["m"], q["s"])) for n, q in im["monarque"].items() if q["a"] > .1]
    if mo:
        L["monarque"] = min(mo)
    pa = [max(0, math.hypot(f * q[0] / -q[2], f * q[1] / -q[2]) - .35 * q[3] * f / -q[2]) for q in im["particules"] if q[2] < -.05 and q[5] > .05 and q[11] == "71157572792722"]
    if pa:
        L["écailles"] = min(pa)
    for k, v in L.items():
        if v < G.get((nom, k), (1e9, 0))[0]:
            G[nom, k] = (v, x)
for (nom, k), (v, x) in G.items():
    if k != "ailes" and nom not in ("inspection", "recharge"):        # (l'arme elle-même passe alors devant la cible : on ne tire pas)
        dire(v >= (150 if "visee" in nom else 30), "%-14s %-9s au plus près du réticule : %3.0f px (%s s)" % (nom, k, v, x))
lignes.append("ailes au plus près du réticule (px) : " + ", ".join("%s %.0f" % (n, v[0]) for (n, k), v in G.items() if k == "ailes"))
lignes.append("%d échec(s)" % echecs)
print("\n".join(lignes[-2:]))
open(os.path.join(B, "collisions.txt"), "w", encoding="utf-8").write("\n".join(lignes) + "\n")
