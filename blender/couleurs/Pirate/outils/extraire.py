# -*- coding: utf-8 -*-
"""
ZONES : retrouve, pour chaque texel de l'atlas d'un skin, la pièce, le matériau d'origine, la position et la normale 3D.
  blender -b --factory-startup -P extraire.py -- <Base> [<Base>...]        -> _cache/<Base>.npz
On rejoue la GÉOMÉTRIE du script de fabrication (lecture seule : toute écriture est détournée vers le vide), on y lit le matériau de
chaque face, puis on le reporte sur les faces du .fbx du jeu (mêmes pièces, mêmes centres). Le .fbx reste la vérité pour les UV.
"""
import sys, os, math, builtins, io, json, time, traceback
sys.dont_write_bytecode = True
import bpy
import numpy as np
from mathutils import Vector, kdtree
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from sources import SOURCES, uni_de

RES = 1024
SUR = 2            # suréchantillonnage de l'identité (bords nets)


def rejouer(script, base):
    """Rejoue le script de fabrication en mode géométrie ; renvoie {pièce: [(centre, matériau, aire)]}"""
    vrai_open, vrai_md = builtins.open, os.makedirs

    memoire = {}

    def faux_open(f, mode="r", *a, **k):
        cle = os.path.normcase(os.path.abspath(str(f)))
        if any(c in mode for c in "wax+"):      # écriture : gardée en mémoire, jamais sur le disque
            class Tampon(io.BytesIO if "b" in mode else io.StringIO):
                def close(self):
                    memoire[cle] = self.getvalue()
                    super().close()
            return Tampon()
        if cle in memoire:
            return io.BytesIO(memoire[cle]) if "b" in mode else io.StringIO(memoire[cle])
        return vrai_open(f, mode, *a, **k)
    for v in ("RQ", "DL", "RK", "WF", "HQ"):
        os.environ[v + "_ETAPES"] = "geo"
    os.environ["PR_ETAPES"] = "zones"; os.environ["PR_RENDUS"] = "0"
    os.environ["MQ_ETAPES"] = "zones"          # géométrie seule, sans les études de collision
    os.environ["EV2_MODE"] = "geo"
    os.environ["HQ_SANS_ETUDE"] = "1"
    argv = sys.argv
    sys.argv = ["x", "--", "geo"]
    builtins.open, os.makedirs = faux_open, (lambda *a, **k: None)
    sys.path.insert(0, os.path.dirname(script))
    g = {"__name__": "__main__", "__file__": script}
    try:
        exec(compile(vrai_open(script, encoding="utf-8").read(), script, "exec"), g)
    finally:
        builtins.open, os.makedirs, sys.argv = vrai_open, vrai_md, argv
    out = {}
    for o in list(bpy.context.scene.objects):
        if o.type != "MESH" or o.name.startswith("Marqueur"):
            continue
        M = o.matrix_world
        noms = [s.material.name if s.material else "?" for s in o.material_slots]
        out[o.name.split(".")[0]] = [(M @ p.center, noms[min(p.material_index, len(noms) - 1)] if noms else "?", p.area) for p in o.data.polygons]
    return out


def main(base):
    t0 = time.time()
    S = SOURCES[base]
    faces = None
    if S["script"]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        faces = rejouer(S["script"].replace("/", os.sep), base)
        print(base, "géométrie rejouée : %d pièces (%.0f s)" % (len(faces), time.time() - t0))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=S["fbx"])
    arbre = {}
    if faces:
        tout = [(c, m, p) for p, L in faces.items() for (c, m, a) in L]
        kd_t = kdtree.KDTree(len(tout))
        for i, (c, m, p) in enumerate(tout):
            kd_t.insert(c, i)
        kd_t.balance()
        for p, L in faces.items():
            kd = kdtree.KDTree(len(L))
            for i, (c, m, a) in enumerate(L):
                kd.insert(c, i)
            kd.balance()
            arbre[p] = kd
    pieces, mats = [], []
    tri_uv, tri_p, tri_n, tri_id = [], [], [], []
    ecarts = []
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        if o.type != "MESH" or o.name.startswith("Marqueur") or uni_de(base, o.name):
            continue
        me = o.data
        if not me.uv_layers:
            print("SANS UV :", o.name)
            continue
        M = o.matrix_world
        N3 = M.to_3x3().inverted().transposed()
        uv = me.uv_layers.active.data
        nom = o.name.split(".")[0]
        ip = len(pieces)
        pieces.append(nom)
        noms = [s.material.name for s in o.material_slots]
        idm = []
        for p in me.polygons:
            if faces:
                c = M @ p.center
                if nom in arbre:
                    _, i, d = arbre[nom].find(c)
                    m = faces[nom][i][1]
                if nom not in arbre or d > 2e-4:
                    _, i2, d2 = kd_t.find(c)
                    if nom not in arbre or d2 < d:
                        m, d = tout[i2][1], d2
                ecarts.append(d)
            else:
                m = noms[p.material_index]
            if m not in mats:
                mats.append(m)
            idm.append(mats.index(m))
        me.calc_loop_triangles()
        try:
            cn = me.corner_normals
        except AttributeError:
            cn = None
        for t in me.loop_triangles:
            tri_uv.append([tuple(uv[l].uv) for l in t.loops])
            tri_p.append([tuple(M @ me.vertices[v].co) for v in t.vertices])
            tri_n.append([tuple((N3 @ (cn[l].vector if cn else me.loops[l].normal)).normalized()) for l in t.loops])
            tri_id.append((ip, idm[t.polygon_index]))
    if ecarts:
        e = np.array(ecarts) * 1000
        print(base, "écart des centres (mm) : max %.3f, moyen %.4f, >0,2 mm : %d / %d" % (e.max(), e.mean(), (e > 0.2).sum(), len(e)))
    print(base, "matériaux :", mats)
    ecrire(base, pieces, mats, np.array(tri_uv, np.float64), np.array(tri_p, np.float64), np.array(tri_n, np.float64), np.array(tri_id, np.int32))
    print(base, "OK en %.0f s" % (time.time() - t0))


def ecrire(base, pieces, mats, UV, P, N, ID):
    """Rastérise les triangles dans l'espace UV (ligne 0 = haut de l'image, comme les PNG lus par OpenImageIO)."""
    n = RES * SUR
    pid = np.full((n, n), -1, np.int16)
    mid = np.full((n, n), -1, np.int16)
    pos = np.zeros((n, n, 3), np.float32)
    nor = np.zeros((n, n, 3), np.float32)
    X = UV[:, :, 0] * n - 0.5
    Y = (1.0 - UV[:, :, 1]) * n - 0.5
    for k in range(len(UV)):
        x, y = X[k], Y[k]
        x0, x1 = max(0, int(math.floor(x.min()))), min(n - 1, int(math.ceil(x.max())))
        y0, y1 = max(0, int(math.floor(y.min()))), min(n - 1, int(math.ceil(y.max())))
        d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(d) < 1e-9 or x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        a = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d
        b = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d
        c = 1 - a - b
        ok = (a >= -1e-4) & (b >= -1e-4) & (c >= -1e-4)
        if not ok.any():
            continue
        iy, ix = gy[ok], gx[ok]
        w = np.stack([a[ok], b[ok], c[ok]], 1)
        pid[iy, ix], mid[iy, ix] = ID[k]
        pos[iy, ix] = w @ P[k]
        nor[iy, ix] = w @ N[k]
    plein = pid >= 0
    print(base, "atlas occupé : %.0f %%" % (100 * plein.mean()))
    # réduction 2 -> 1 : poids de chaque matériau (bords adoucis), position moyenne des texels pleins
    def red(a):
        return a.reshape(RES, SUR, RES, SUR, -1).mean(axis=(1, 3))
    w = red(plein.astype(np.float32))[:, :, 0]
    p2 = red(pos * plein[..., None]) / np.maximum(w, 1e-6)[..., None]
    n2 = red(nor * plein[..., None])
    n2 /= np.maximum(np.linalg.norm(n2, axis=2, keepdims=True), 1e-6)
    poids = np.zeros((len(mats), RES, RES), np.float32)
    for m in range(len(mats)):
        poids[m] = red((mid == m).astype(np.float32))[:, :, 0]
    piece = np.where(pid.reshape(RES, SUR, RES, SUR).max(axis=(1, 3)) >= 0, pid.reshape(RES, SUR, RES, SUR).max(axis=(1, 3)), -1)
    # dilatation (marge) : on prolonge les zones, la pièce et la position hors des îlots, 10 px
    plein1 = w > 0
    poids = np.where(plein1[None], poids / np.maximum(w, 1e-6)[None], 0)
    for _ in range(12):
        vide = ~plein1
        if not vide.any():
            break
        acc = np.zeros_like(poids); accp = np.zeros_like(p2); accn = np.zeros_like(n2); cnt = np.zeros((RES, RES), np.float32); pc = piece.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            m = np.roll(plein1, (dy, dx), (0, 1)).astype(np.float32)
            acc += np.roll(poids, (dy, dx), (1, 2)) * m[None]
            accp += np.roll(p2, (dy, dx), (0, 1)) * m[..., None]
            accn += np.roll(n2, (dy, dx), (0, 1)) * m[..., None]
            cnt += m
            q = np.roll(piece, (dy, dx), (0, 1))
            pc = np.where((pc < 0) & (m > 0), q, pc)
        r = vide & (cnt > 0)
        c = np.maximum(cnt, 1e-6)
        poids = np.where(r[None], acc / c[None], poids)
        p2 = np.where(r[..., None], accp / c[..., None], p2)
        n2 = np.where(r[..., None], accn / c[..., None], n2)
        piece = np.where(r, pc, piece)
        plein1 = plein1 | r
    np.savez_compressed(os.path.join(ICI, "_cache", base + ".npz"), pieces=np.array(pieces), mats=np.array(mats),
                        poids=(poids * 255 + 0.5).astype(np.uint8), piece=piece.astype(np.int16), pos=p2.astype(np.float32),
                        nor=(n2 * 127).astype(np.int8), couvert=(w * 255).astype(np.uint8))


for b in sys.argv[sys.argv.index("--") + 1:]:
    try:
        main(b)
    except Exception:
        traceback.print_exc()
        print(b, "ÉCHEC")
