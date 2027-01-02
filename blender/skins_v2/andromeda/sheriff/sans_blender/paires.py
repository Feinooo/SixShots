"""python paires.py paire|voisins|noirs [cartes=...] : sans Blender"""
import sys, os, importlib.util
S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, S)
import numpy as np, voir as V, fbx
BL = os.path.normpath(os.path.join(os.path.dirname(S), "..", "..", "..")).replace("\\", "/") + "/"; K = BL + "skins_v2/andromeda/couteau/"
def tri(O, M=np.eye(4), sauf=("Marqueur",)):
    P, N, UV, Q = [], [], [], []; R = M[:3, :3]
    for i, (n, g) in enumerate(O.items()):
        if n.startswith(sauf): continue
        P.append((g["pos"] @ R.T + M[:3, 3])[g["faces"]]); no = g["nor"] @ np.linalg.inv(R); N.append(no / np.linalg.norm(no, axis=-1, keepdims=True)); UV.append(g["uv"]); Q.append(np.full(len(g["faces"]), i))
    P, N, UV, Q = (np.concatenate(x) for x in (P, N, UV, Q)); return P, N, UV, np.zeros(len(P), int), Q
def avec(cartes, f):
    V._C.clear(); V.CARTES = cartes; r = f(); V._C.clear(); return r
def couteau(dx=0.085, dz=-0.205):
    sp = importlib.util.spec_from_file_location("fc", K + "formes_andromeda.py"); Fo = importlib.util.module_from_spec(sp); sp.loader.exec_module(Fo)
    u, v, w = Fo.BASE; L = np.stack([-w, -u, v]); assert np.linalg.det(L) > 0, "gaucher"
    a = np.radians(-6); X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); M = np.eye(4); M[:3, :3] = X @ L / 8.75; M[:3, 3] = np.array([0, dx, dz]) - M[:3, :3] @ Fo.CENTRE
    return tri(fbx.lire(K + "Knife_Andromeda.fbx"), M)
if __name__ == "__main__":
    q = sys.argv[1]; mien = V.opt("cartes", S + "/cartes/Andromeda"); coul = V.opt("coul", "")
    if q == "paire":
        V.B.geometrie(True); T = V.assembler(dict(chien=24.0)); C = couteau(); L = []
        ck = K + ("couleurs/K_Andromeda_" + coul if coul else "Andromeda")
        for d in ((1, 0, .03), (1, -.55, .30)):
            cam = V.cam_vers((0, -.07, -.065), d); a, m = avec(mien, lambda: V.rendre({}, cam, 1000, 900, ortho=.36, tri=T, mode="studio", masque=True)); b, n = avec(ck, lambda: V.rendre({}, cam, 1000, 900, ortho=.36, tri=C, mode="studio", masque=True))
            L.append(np.where(n > 0.5, b, a) if True else a)
        V.ecrire(np.concatenate(L, 1), S + "/v_paire%s.png" % coul)
    else:
        L = []; W, H = 640, 440
        for n, f in (("Andromeda", None), ("Astral", "skins_epic_v2/Astral"), ("Nova", "skins_epic_v2/Nova"), ("Nebula", "skins_basiques/Nebula"), ("Eclipse", "skins_rare/Eclipse"), ("Specter", "skins_epic_v2/Specter"), ("Wingbeat", "bundles/wingbeat/sheriff"), ("LastTrain", "bundles/lasttrain/sheriff")):
            if f is None: V.B.geometrie(True); T, c = V.assembler(dict(chien=24.0)), mien
            else: T, c = tri(fbx.lire(BL + f + "/Sheriff_%s.fbx" % n)), BL + f + "/" + n
            if q == "noirs": L.append(V.rendre({}, V.cam_vers((0, -.075, -.005), (1, 0, 0)), W, H, ortho=.26, tri=T, noir=True))
            elif q == "jeux":
                im = avec(c, lambda: V.rendre({}, V.cam_jeu("h"), 1280, 720, fov=80, tri=T, mode="jeu")); L.append(np.repeat(np.repeat(im[350:570, 620:900], 2, 0), 2, 1))
            else: L.append(avec(c, lambda: V.rendre({}, V.cam_vers((0, -.075, -.005), (1, -.35, .22)), W, H, ortho=.26, tri=T, mode="studio")))
            print(n, flush=True)
        V.ecrire(np.concatenate([np.concatenate(L[i:i + 4], 1) for i in (0, 4)], 0), S + "/v_%s.png" % q)
    print("FINI")
