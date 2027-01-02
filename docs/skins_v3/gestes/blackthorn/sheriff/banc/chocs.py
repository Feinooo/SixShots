# -*- coding: utf-8 -*-
"""COLLISIONS des pièces mobiles, sur les vrais triangles du modèle (_cache/libre.npz de l'agent du modèle), aux poses que le module donne VRAIMENT.
Sans Blender : chaque arête contre chaque triangle, dans les deux sens.    python -I -B chocs.py   -> chocs.txt"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np
from scenes import jouer, SCENES, ATA, ATB
from rendu import T_POS, G, PIECES
ICI = os.path.dirname(os.path.abspath(__file__)); M4 = lambda q: np.vstack([np.array(q).reshape(3, 4), [0, 0, 0, 1]])
TRI = {n: T_POS[G["piece"] == i] for i, n in enumerate(PIECES)}
BRAS, CAR = ["Baionnette"], ["Barillet_Cartouche_%d" % i for i in range(1, 7)]; MOB = BRAS + ["Barillet", "Grue", "Chien", "Detente"] + CAR
def perce(P, T):
    """arêtes des triangles P (n,3,3) à travers les triangles T (n,3,3), paire à paire -> n booléens"""
    o = np.zeros(len(P), bool); e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    for i in range(3):
        a, d = P[:, i], P[:, (i + 1) % 3] - P[:, i]; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = abs(det) > 1e-14; f = np.where(ok, 1 / np.where(ok, det, 1), 0); s = a - T[:, 0]
        u = f * (s * h).sum(1); q = np.cross(s, e1); v = f * (d * q).sum(1); t = f * (e2 * q).sum(1); o |= ok & (u > 1e-6) & (v > 1e-6) & (u + v < 1 - 1e-6) & (t > 1e-6) & (t < 1 - 1e-6)
    return o
cache, resultats = {}, {}
def pose(n, q):
    k = (n, q)
    if k not in cache:
        if len(cache) > 150: cache.clear()
        M = np.array(q).reshape(3, 4); t = TRI[n] @ M[:, :3].T + M[:, 3]; cache[k] = (t, t.min(1), t.max(1), t.min((0, 1)), t.max((0, 1)))
    return cache[k]
def paire(a, qa, b, qb):
    k = (a, qa, b, qb)
    if k in resultats: return resultats[k]
    A, B = pose(a, qa), pose(b, qb); n = 0
    if not ((A[3] > B[4]).any() or (B[3] > A[4]).any()):
        ia = np.nonzero(((A[1] <= B[4]) & (A[2] >= B[3])).all(1))[0]; ib = np.nonzero(((B[1] <= A[4]) & (B[2] >= A[3])).all(1))[0]
        if len(ia) and len(ib):
            m = np.ones((len(ia), len(ib)), bool)
            for x in range(3): m &= (A[1][ia, x][:, None] <= B[2][ib, x]) & (A[2][ia, x][:, None] >= B[1][ib, x])
            i, j = np.nonzero(m)
            if len(i): P, Q = A[0][ia[i]], B[0][ib[j]]; n = int((perce(P, Q) | perce(Q, P)).sum())
    resultats[k] = n; return n
def rel(im):
    Wi = np.linalg.inv(M4(im["pieces"]["Corps_Carcasse"])); return {n: tuple(round(float(x), 5) + 0. for x in (Wi @ M4(q))[:3].ravel()) for n, q in im["pieces"].items() if not (n in CAR and im["cart"][CAR.index(n)] > .5)}
def chocs(P, mob):
    o = {}
    for a in mob:
        if a not in P: continue
        for b in P:
            if b == a or (b in mob and b < a): continue
            n = paire(a, P[a], b, P[b])
            if n: o[" / ".join(sorted((a, b)))] = n
    return o
L = []; t0 = time.time(); repos = chocs(rel(jouer("repos_0")[0]), MOB)
L.append("pièces déjà emboîtées dans la pose modelée (nombre de triangles qui se croisent) : " + (", ".join("%s %d" % x for x in sorted(repos.items())) or "aucune")); print(L[-1].encode("ascii", "replace").decode(), flush=True)
def cas(nom, mob, ims, garde=lambda t: True):
    pire = {}; n = 0
    for im in ims:
        if not garde(im["t"]): continue
        n += 1
        for k, v in chocs(rel(im), mob).items():
            if v > pire.get(k, (0, 0))[0]: pire[k] = (v, im["t"])
    vide = {k: v for k, v in pire.items() if k.count("Cartouche") == 2}; neuf = {k: v for k, v in pire.items() if k not in repos and k not in vide}; plus = {k: v for k, v in pire.items() if k in repos and v[0] > 1.5 * repos[k] + 4}
    L.append("  %s %s (%d poses)%s%s%s" % ("RATÉ" if neuf else "OK  ", nom, n, " : " + ", ".join("%s %d à %.2f" % (k, *v) for k, v in sorted(neuf.items(), key=lambda x: -x[1][0])[:9]) if neuf else "",
             " ; douilles qui se touchent en tombant : " + ", ".join("%s à %.2f" % (k.replace("Barillet_Cartouche_", ""), v[1]) for k, v in vide.items()) if vide else "", " ; emboîtements plus serrés qu'au repos : " + ", ".join("%s %d à %.2f" % (k, *v) for k, v in plus.items()) if plus else ""))
    print(L[-1].encode("ascii", "replace").decode(), "  (%.0f s)" % (time.time() - t0), flush=True)
cas("sortie : baïonnette, chien", BRAS + ["Chien"], jouer("sortie", pas=1 / 120))
cas("recharge : baïonnette, barillet, grue, cartouches, chien", MOB, jouer("recharge", pas=1 / 120))
cas("inspection : baïonnette, barillet, chien", BRAS + ["Barillet", "Chien"] + CAR, jouer("inspection", pas=1 / 120))
cas("attente A", BRAS, jouer("attente_a", pas=1 / 120)); cas("attente B", BRAS, jouer("attente_b", pas=1 / 120))
for k in range(1, 6): cas("tir et kill %d : baïonnette, barillet, chien, détente" % k, MOB, jouer(scene=(dict(serie=k - 1), [(0, "tir"), (0, "kill")], .6), pas=1 / 240))
cas("tirs rapides en visée", MOB, jouer(scene=({"serie": 4, "ads": True}, [(0, "tir"), (0, "kill"), (.35, "tir"), (.7, "tir")], 1.1), pas=1 / 120))
cas("inspection coupée par une recharge, un tir (6 moments)", MOB, [i for t in (.34, .38, .60, 1.2, 2.12, 2.20) for act in ("recharge", "tir") for i in jouer(scene=({}, [(0, "inspect"), (t, act)], t + .35), pas=1 / 120) if i["t"] >= t])
open(os.path.join(ICI, "chocs.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
