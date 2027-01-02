"""BLACKTHORN : lit le vrai modèle (blender/skins_v3/blackthorn/couteau/Knife_Blackthorn.fbx, sans Blender) -> points_modele.json et geometrie.json (lus par simuler.py, gestes.py, controler.py) ; à relancer si le FBX change :
  bash py.sh points_modele.py [fichier.npz]       (npz : les triangles de chaque pièce, pour l'aperçu rapide apercu.py : hors du dépôt)
Lecture du FBX reprise de blender/skins_v2/andromeda/gestes/points_modele.py. Compare avec fiche.json quand elle existe."""
import json, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, "releve")]
RACINE = os.path.abspath(os.path.join(ICI, *[".."] * 5)); MOD = os.path.join(RACINE, "blender", "skins_v3", "blackthorn", "couteau")
src = open(os.path.join(RACINE, "blender", "skins_v2", "andromeda", "gestes", "points_modele.py"), encoding="utf-8").read(); src = src[src.index("def prop(i)"):src.index("F = json.load(")]
import struct, zlib, math
D = open(os.path.join(MOD, "Knife_Blackthorn.fbx"), "rb").read(); V = struct.unpack("<I", D[23:27])[0]; G = V >= 7500; exec(src)
T, out, rep = {}, {}, {}
for g, (v, idx) in geo.items():
    n = mod[par[g]][0]; M = monde(par[g]); v = (np.c_[v, np.ones(len(v))] @ M.T)[:, :3] @ A.T * ech
    if n.startswith("Marqueur"): rep[n] = np.round((v.max(0) + v.min(0)) / 2, 5).tolist(); continue
    tri, f = [], []
    for k in idx:
        f.append(k if k >= 0 else ~k)
        if k < 0: tri += [(f[0], f[a], f[a + 1]) for a in range(1, len(f) - 1)]; f = []
    T[n] = v[np.array(tri)]; k = np.round(v / .035).astype(int); _, i = np.unique(k, axis=0, return_index=True); i = set(i.tolist()) | {int(q) for a in range(3) for q in (v[:, a].argmin(), v[:, a].argmax())}; out[n] = np.round(v[sorted(i)], 4).tolist()
print("pièces :", {k: (len(T[k]), len(v)) for k, v in out.items()}, "repères :", rep)
# --- où est le couteau de la référence (releve/modele.py) dans ce modèle : les mêmes points, calés d'un coup sur les formes du modèle
sys.path.insert(0, MOD); import formes_blackthorn as F; from modele import POINTS
CALE = {"T": (-2.30, -.0157), "C1": (-1.818, -.1155), "C2": (-1.692, -.0985), "H": (-.834, .139), "Qd": (-.7365, -.204), "Qv": (-.6195, .2995), "R1": (-.3147, 0), "R2": (.104, -.004), "B": (.4325, .2095), "D": (.415, -.0955), "P": (.504, .035)}
a = np.array([POINTS[k][:2] for k in CALE]); b = F.finale(np.array(list(CALE.values()))); ma, mb = a.mean(0), b.mean(0); U, s, W = np.linalg.svd((a - ma).T @ (b - mb)); R = W.T @ U.T; k = s.sum() / ((a - ma) ** 2).sum(); t = mb - k * R @ ma
u, v = np.r_[0, R[:, 0]], np.r_[0, R[:, 1]]; e = np.linalg.norm(k * a @ R.T + t - b, axis=1); print("calage sur la référence : 1 unité = %.4f stud ; écarts (studs) %s" % (k, np.round(e, 3)))
J = {"_": "écrit par points_modele.py (repère du modèle Blender : -y la pointe, z+ le bas de l'écran, x- vers l'oeil)", "pieces": {n: {"min": np.round(t_.reshape(-1, 3).min(0), 4).tolist(), "max": np.round(t_.reshape(-1, 3).max(0), 4).tolist()} for n, t_ in T.items()},
     "reperes": {**rep, "Marqueur_Pointe": [0, *np.round(F.finale(np.array([(-2.30, -.0157)]))[0], 5).tolist()]}, "garde": [0, *np.round(t, 5).tolist()], "base": {"u": np.round(u, 6).tolist(), "v": np.round(v, 6).tolist(), "w": np.round(np.cross(u, v), 6).tolist()}}
f = os.path.join(MOD, "fiche.json")
if os.path.exists(f):
    P = json.load(open(f, encoding="utf-8"))["pieces"]
    for n in T:
        if n in P: q = P[n]; lo, hi = np.array(J["pieces"][n]["min"]), np.array(J["pieces"][n]["max"]); print("  %-16s écart avec fiche.json %.4f" % (n, max(abs((lo + hi) / 2 - q["centre"]).max(), abs(hi - lo - q["taille"]).max())))
json.dump(J, open(os.path.join(ICI, "geometrie.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False); json.dump(out, open(os.path.join(ICI, "points_modele.json"), "w"), separators=(",", ":"))
if len(sys.argv) > 1: np.savez_compressed(sys.argv[1], **T)
