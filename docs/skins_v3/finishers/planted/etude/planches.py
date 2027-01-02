# -*- coding: utf-8 -*-
"""
Aperçus rapides (numpy, pas Roblox) de ce que le VRAI module a calculé (banc.py -> *.json), plusieurs images à la fois.
    python.exe -I -B planches.py <dossier de travail> <sortie.jpg> <colonnes> <largeur> <finisher>_<scène>:<vue>:<t1,t2,...>[:lieu] ... (finisher : planted, roped_in)
vues : tueur (FOV 80, l'écran du joueur), zoom (le même oeil, cadré), loin (FOV 80 à 40 studs, le centre de l'écran), cote
Un film : ... <sortie.raw> film <largeur> <finisher>_<scène>:<vue>:<début,fin,images par seconde>[:lieu]
"""
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import apercu as A
_C = {}


def cube():
    V, N = [], []
    for k in range(3):
        for s in (-1, 1):
            n = np.zeros(3)
            n[k] = s
            u, v = np.roll(n, 1) * s, np.roll(n, 2)
            q = [n / 2 + (a * u + b * v) / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for t in ((0, 1, 2), (0, 2, 3)):
                p = [q[i] for i in t]
                if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), n) < 0:
                    p = p[::-1]
                V.append(p)
                N.append([n] * 3)
    return np.array(V), np.array(N)


def charger(tmp, scene):
    if scene not in _C:
        fin = "roped_in" if scene.startswith("roped_in") else "planted"
        z = np.load(os.path.join(tmp, fin + ".npz"))
        M = {}
        for k in {n.rsplit(".", 1)[0] for n in z.files}:
            V = z[k + ".V"]
            p = V.reshape(-1, 3)
            mi, ma = p.min(0), p.max(0)
            M[k] = ((V - (mi + ma) / 2) / np.maximum(ma - mi, 1e-4), z[k + ".G"], z[k + ".N"] * np.maximum(ma - mi, 1e-4))
        D = os.path.join(ICI, *[".."] * 4)
        e = A.lire(os.path.join(D, "skins_v2", "finishers", "folded", "SB_Eclat.png"))      # (les deux images sont déjà en ligne)
        r = np.hypot(*np.meshgrid(np.linspace(-1, 1, 64), np.linspace(-1, 1, 64)))
        l = np.ones((64, 64, 4), np.float32)
        l[..., 3] = np.clip(1 - r, 0, 1) ** 1.6
        _C[scene] = (M, {"eclat": e, "lueur": l, "poussiere": A.lire(os.path.join(D, "couteaux", "finishers", "lasttrain", "LT_Bouffee.png")), "fibre": A.lire(os.path.join(D, "..", "blender", "pirate", "textures", "PI_Poussiere.png"))}, json.load(open(os.path.join(tmp, scene + ".json"), encoding="utf-8")))
    return _C[scene]


def image(a):
    tmp, W, scene, vue, t, lieu, heure = a
    M, T, D = charger(tmp, scene)
    f = min(D["images"], key=lambda q: abs(q["t"] - t))
    oeil = np.array(D["camera"])
    H = W * 9 // 16
    if vue == "tueur":
        vise, fov = (0, 2.9, 0), 80 if oeil[2] > 4 else 88
    elif vue == "zoom":
        vise, fov = (0, 3.9, 0), 46
    elif vue == "loin":
        vise, fov = (0, 3.6, 0), 2 * math.degrees(math.atan(math.tan(math.radians(40)) * .36))
    else:
        vise, fov = (0, 3.6, 0), 52
    v = A.Vue(oeil, vise, fov, W, H, lieu)
    v.boites([(b["min"], b["max"], "sol" if b["nom"].startswith("sol") else "mur", 1) for b in D["boites"]])
    transl = []
    for p in f["pieces"]:
        c = p["cf"]
        R, P = np.array(c[3:]).reshape(3, 3), np.array(c[:3])
        S = np.array(p["taille"])
        if p["nom"] in M:
            V, G, N = M[p["nom"]]
        else:
            V, N = cube()
            G = np.ones(V.shape[:2])
        V = (V * S) @ R.T + P
        N = (N / np.maximum(S, 1e-3)) @ R.T
        N = N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
        al = A.lin(np.array(p["c"])) * A.lin(G)[..., None]
        if p.get("corps") and f.get("voile"):
            k = 1 - f["voile"]["tr"]
            al = al * (1 - k) + A.lin(np.array(f["voile"]["c"])) * k
        mat = A.MATIERES["Corps" if p.get("corps") else p["mat"]]
        if p["tr"] < .02:
            v.triangles(V, N, al, mat)
        else:
            transl.append((V, N, al, mat, np.full(V.shape[:2], 1 - p["tr"])))
    for V, N, al, mat, a_ in transl:
        v.triangles(V, N, al, mat, a_)
    blanc = np.ones((2, 2, 4), np.float32)
    for b in f["beams"]:
        n = len(b["pts"])
        u = np.linspace(0, 1, n)
        al = np.interp(u, [0, .5, 1], [b["a0"], b["am"], b["a1"]])
        nuit = .30 if lieu == "nuit" else 1          # (ce qu'il reste de lumière sur un ruban que la lumière du lieu éclaire : estimé)
        v.ruban(b["pts"], b["l0"] + (b["l1"] - b["l0"]) * u, np.array(b["c"]) * (1 - b["inf"] * (1 - nuit)), al, T.get(b["im"], blanc), b["e"], b["z"])
    for q in f["particules"]:
        v.etiquette(np.array(q["p"]), q["s"], q["c"], 1 - q["tr"], T.get(q["im"], T["lueur"]), q["rot"], q["e"], q["z"])
    return np.asarray(v.image(("%.2f" % f["t"]).replace(".", ",") + "s" if heure else None), np.float32)


if __name__ == "__main__":
    tmp, sortie, col, W = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    L = []
    for a in sys.argv[5:]:
        scene, vue, temps, *lieu = a.split(":")
        ts = [float(x) for x in temps.split(",")]
        if col == "film":
            ts = list(np.arange(ts[0], ts[1], 1 / ts[2]))
        L += [(tmp, W, scene, vue, t, lieu[0] if lieu else "clair", col != "film") for t in ts]
    with ProcessPoolExecutor(4) as ex:
        R = list(ex.map(image, L))
    if col == "film":
        with open(sortie, "wb") as h:
            for q in R:
                h.write((np.clip(q[..., :3], 0, 1) * 255 + .5).astype(np.uint8).tobytes())
        print(len(R), R[0].shape)
    else:
        A.ecrire(A.planche(R, int(col)), sortie, 88)
