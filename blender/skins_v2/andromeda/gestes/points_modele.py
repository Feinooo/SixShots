"""ANDROMEDA : lit le vrai modèle (../couteau/Knife_Andromeda.fbx, sans Blender) -> points_modele.json (gestes.py, controler.py) ; à relancer si le FBX change :
  python.exe -I -B points_modele.py [fichier.npz]       (npz : les triangles de chaque pièce, pour l'aperçu rapide apercu.py)
Vérifie la taille et le centre de chaque pièce avec fiche.json."""
import json, math, os, struct, sys, zlib
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); D = open(os.path.join(ICI, "..", "couteau", "Knife_Andromeda.fbx"), "rb").read(); V = struct.unpack("<I", D[23:27])[0]; G = V >= 7500
def prop(i):
    t = chr(D[i]); i += 1
    if t in "CB": return D[i], i + 1
    if t == "Y": return struct.unpack_from("<h", D, i)[0], i + 2
    if t in "IF": return struct.unpack_from("<" + t.lower(), D, i)[0], i + 4
    if t in "LD": return struct.unpack_from("<" + {"L": "q", "D": "d"}[t], D, i)[0], i + 8
    if t in "SR": n = struct.unpack_from("<I", D, i)[0]; return D[i + 4:i + 4 + n], i + 4 + n
    n, c, l = struct.unpack_from("<III", D, i); b = D[i + 12:i + 12 + l]; b = zlib.decompress(b) if c else b
    return np.frombuffer(b, {"f": "<f4", "d": "<f8", "l": "<i8", "i": "<i4", "b": "u1"}[t]), i + 12 + l
def noeud(i):
    fin, n, _ = struct.unpack_from("<QQQ" if G else "<III", D, i); i += 24 if G else 12; k = D[i]; nom = D[i + 1:i + 1 + k].decode(); i += 1 + k
    if fin == 0: return None, i
    P = []
    for _ in range(n): p, i = prop(i); P.append(p)
    E = []
    while i < fin:
        e, i = noeud(i)
        if e: E.append(e)
    return (nom, P, E), fin
i, R = 27, []
while i < len(D) - 200:
    e, i = noeud(i)
    if not e: break
    R.append(e)
trouve = lambda E, n: [e for e in E if e[0] == n]; O = trouve(R, "Objects")[0][2]; C = trouve(R, "Connections")[0][2]; geo, mod = {}, {}
for e in O:
    if e[0] == "Geometry": geo[e[1][0]] = (trouve(e[2], "Vertices")[0][1][0].reshape(-1, 3), trouve(e[2], "PolygonVertexIndex")[0][1][0])
    if e[0] == "Model":
        p = {x[1][0].decode(): x[1][4:] for x in trouve(trouve(e[2], "Properties70")[0][2], "P")}; mod[e[1][0]] = (e[1][1].split(b"\0")[0].decode(), p)
par = {c[1][1]: c[1][2] for c in C}; reg = {x[1][0].decode(): x[1][4:] for x in trouve(trouve(trouve(R, "GlobalSettings")[0][2], "Properties70")[0][2], "P")}
def eul(r): cx, cy, cz = np.cos(np.radians(r)); sx, sy, sz = np.sin(np.radians(r)); return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
def monde(m):
    M = np.eye(4)
    while m in mod:
        p = mod[m][1]; f = lambda n, d: np.array([float(x) for x in p.get(n, d)]); A = np.eye(4); A[:3, :3] = eul(f("PreRotation", (0, 0, 0))) @ eul(f("Lcl Rotation", (0, 0, 0))) @ np.diag(f("Lcl Scaling", (1, 1, 1))); A[:3, 3] = f("Lcl Translation", (0, 0, 0)); M = A @ M; m = par.get(m)
    return M
ax = [int(reg[k][0]) for k in ("CoordAxis", "UpAxis", "FrontAxis")]; sg = [int(reg[k][0]) for k in ("CoordAxisSign", "UpAxisSign", "FrontAxisSign")]; ech = float(reg["UnitScaleFactor"][0]) / 100
A = np.zeros((3, 3)); A[0, ax[0]], A[2, ax[1]], A[1, ax[2]] = sg[0], sg[1], -sg[2]                     # -> repère de Blender (x, z en haut, -y devant)
F = json.load(open(os.path.join(ICI, "..", "couteau", "fiche.json"), encoding="utf-8")); out, T, pire = {}, {}, 0
for g, (v, idx) in geo.items():
    n = mod[par[g]][0]
    if n.startswith("Marqueur"): continue
    M = monde(par[g]); v = (np.c_[v, np.ones(len(v))] @ M.T)[:, :3] @ A.T * ech; tri, f = [], []
    for k in idx:
        f.append(k if k >= 0 else ~k)
        if k < 0: tri += [(f[0], f[a], f[a + 1]) for a in range(1, len(f) - 1)]; f = []
    P = F["pieces"][n]; r = np.linalg.norm(P["taille"]) / np.linalg.norm(np.ptp(v, axis=0))
    if n == "Anneau_Orbite" and abs(r - 1) > .02: v = np.array(P["centre"]) + (v - (v.max(0) + v.min(0)) / 2) * r; print("  (Anneau_Orbite : ce FBX date d'avant la fiche, ramené à sa taille, x %.3f)" % r)
    T[n] = v[np.array(tri)]; e = max(abs((v.max(0) + v.min(0)) / 2 - P["centre"]).max(), abs(np.ptp(v, axis=0) - P["taille"]).max()); pire = max(pire, e); print("  %-20s écart %.4f" % (n, e))
    k = np.round(v / .035).astype(int); _, i = np.unique(k, axis=0, return_index=True); i = set(i.tolist()) | {int(q) for a in range(3) for q in (v[:, a].argmin(), v[:, a].argmax())}; c = v.mean(0)
    i |= {int(((v - c) @ np.array([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)])).argmax()) for a in np.linspace(0, 6.28, 24) for b in (-1, -.4, 0, .4, 1)}; out[n] = np.round(v[sorted(i)], 4).tolist()
print("pièces :", {k: len(v) for k, v in out.items()}); print("écart maximal avec fiche.json : %.4f stud" % pire); assert pire < .1, "le FBX et fiche.json ne sont pas d'accord"
json.dump(out, open(os.path.join(ICI, "points_modele.json"), "w"), separators=(",", ":"))
if len(sys.argv) > 1: np.savez_compressed(sys.argv[1], **T)
