# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff WINGBEAT : LES PIÈCES. `construire()` -> {nom : Maille}. Cotes en mm, contours dans formes_wingbeat.py.
Les ailes sont construites à 0 degré (plaquées) : c'est la pose du FBX et de la fiche.
"""
import math, time
import numpy as np
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import formes_wingbeat as F
import outils_wingbeat as O
from outils_wingbeat import Maille, panneau, vis, dome, unit, lisse_nd
V = np.array
CA = (0.0, F.ZC)
AXC = tuple(F.AXE_CHIEN)
TRI_CARCASSE = 2200


def BM(f):
    bm = bmesh.new()
    f(bm)
    return bm


# =================================================================== AILES
_CEL = {}


def cellules(nom, champ, *a, **k):
    if nom not in _CEL:
        _CEL[nom] = F.cellules(champ, *a, **k)
    return _CEL[nom]


def voilure(quoi, cote):
    nom = "Voilure_%s_%d" % ("G" if cote > 0 else "D", 1 if quoi == "av" else 2)
    M = Maille(nom)
    C = F.CONTOUR[quoi]
    cel = cellules(quoi, lambda A, B: F.champ_aile(A, B, quoi), -206, -56, 0, 62)
    f = F.carte_aile(quoi, cote)
    # l'aile arrière s'amincit là où l'avant la recouvre : rien ne frotte
    panneau(M, C, cel, f, F.EP / 2, -F.EP / 2, "aile", quoi, F.CH, F.PROF, F.PENTE, zone_dos="jade")
    # charnon : tube de laque autour de l'axe ; la racine de l'aile y entre
    a0, a1 = (-198.2, -148.6) if quoi == "av" else (-140.4, -61.4)
    r = F.R_CH_CH
    M.solide(BM(lambda bm: O.bm_revolution(bm, [(a0, 1.75), (a0, r - 0.5), (a0 + 0.5, r), (a1 - 0.5, r), (a1, r - 0.5), (a1, 1.75)], 10, (cote * F.X_CH, F.Z_CH))), "laque", vif=40)
    for a in ((a0 + 3.2, a1 - 3.2) if quoi == "av" else (a0 + 3.2, a1 - 3.2)):
        M.solide(BM(lambda bm: O.bm_revolution(bm, [(a - 1.2, r - 0.6), (a - 1.0, r + 0.42), (a + 1.0, r + 0.42), (a + 1.2, r - 0.6)], 8, (cote * F.X_CH, F.Z_CH))), "or", vif=50)
    # la grande vis du couteau, au bout étroit ; une petite près de la carcasse
    (a, b), R = (F.PIV, F.R_VIS) if quoi == "av" else (F.VIS_AR, F.R_VIS_AR)
    P, Ta, Tb, N = O.repere(f, V([a]), V([b]), V([F.EP / 2]))
    vis(M, P[0], N[0], Tb[0], R, 1.7, n=6 if quoi == "av" else 5, enfonce=1.0)
    return M


# =================================================================== CANON-LAME
def e_lame(y):
    t = np.clip((-y - 187.0) / 12.0, 0, 1)
    return 6.0 + (F.EP_LAME - 6.0) * t * t * (3 - 2 * t)


def section_lame(y, k=1.0):
    zh, zb, bs, e = float(F.l_haut(y)), float(F.l_bas(y)), float(F.biseau(y)), float(e_lame(y))
    h = [(0.55, zh), (e * 0.52, zh - bs * 0.5), (e, zh - bs), (e, F.ZB + 2.6), (e, F.ZB - 2.6), (e, zb + bs), (e * 0.52, zb + bs * 0.5), (0.55, zb)]
    q = h + [(-x, z) for x, z in reversed(h)]
    return [(x * k, y, F.ZB + (z - F.ZB) * k) for x, z in q]


GUIDON = [(-235.6, -200.0, 71.0, 2.0), (-236.2, -205.0, 76.2, 1.95), (-235.8, -212.6, 79.2, 1.85), (-234.6, -219.0, 82.4, 1.75), (-233.2, -223.6, 86.0, 1.6), (-232.2, -226.2, F.VISEE, 1.45)]


def canon():
    M = Maille("Corps_Canon")
    # tube rond
    R = 8.3
    M.solide(BM(lambda bm: O.bm_revolution(bm, [(-50.0, 0.4), (-50.0, R), (-188.0, R - 0.1), (-188.0, 0.4)], 20, (0, F.ZB))), "acier", vif=40)
    # la feuille, son âme percée
    n = 16
    ys = [-187.0, -190.5, -194.0, -198.0, -202.5, -207.0, -212.0, -218.0, -224.0, -229.5, -233.6, -235.4]
    secs = [section_lame(y) for y in ys] + [section_lame(-236.4, 0.90)]
    for y in (-236.4, -212.0):
        secs.append([(4.5 * math.cos(math.pi / 2 - 2 * math.pi * (i + 0.5) / n), y, F.ZB + 4.5 * math.sin(math.pi / 2 - 2 * math.pi * (i + 0.5) / n)) for i in range(n)])
    M.solide(BM(lambda bm: O.bm_loft(bm, secs, None)), "lame", biseau=0.28, angle=24)
    # cercle d'or de la bouche
    M.solide(BM(lambda bm: O.bm_revolution(bm, [(-235.6, 4.45), (-237.0, 4.35), (-237.5, 4.9), (-237.5, 5.7), (-236.8, 6.25), (-235.6, 6.3)], 20, (0, F.ZB))), "or", vif=45)
    # guidon : la pointe haute de la feuille
    def g(bm):
        s = []
        for y0, y1, z, e in lisse_nd([tuple(map(float, q)) for q in GUIDON], 2):
            ym = y0 + (y1 - y0) * 0.30
            s.append([(0.35, y0, z), (e, ym, z), (e, y1 - 0.5, z), (e - 0.5, y1, z), (-e + 0.5, y1, z), (-e, y1 - 0.5, z), (-e, ym, z), (-0.35, y0, z)])
        O.bm_loft(bm, s)
    M.solide(BM(g), "lame", biseau=0.0, vif=35)
    # arête du dessus : elle porte les charnières et la gravure
    xr, zr, zf = F.X_RAIL, F.Z_RAIL, F.Z_FAITE
    def rail(bm):
        s = []
        for y, k, dz in ((-50.0, 1.0, 0.0), (-178.0, 1.0, 0.0), (-184.0, 0.94, -1.2), (-189.0, 0.80, -3.4)):
            s.append([(0.0, y, zf + dz), (xr * k, y, zr + dz), (xr * k, y, zr - 2.6 + dz), (5.0 * k, y, 63.5), (-5.0 * k, y, 63.5), (-xr * k, y, zr - 2.6 + dz), (-xr * k, y, zr + dz)])
        O.bm_loft(bm, s)
    M.solide(BM(rail), "rail", biseau=0.45, angle=14)
    # noeuds fixes de la charnière + bouts d'axe en or
    for c in (1, -1):
        for a0, a1 in ((-202.4, -198.8), (-148.0, -141.0), (-60.8, -57.2)):
            z_ = F.Z_CH
            M.solide(BM(lambda bm: O.bm_revolution(bm, [(a0, 0.3), (a0, 1.7), (a0 + 0.3, 2.0), (a1 - 0.3, 2.0), (a1, 1.7), (a1, 0.3)], 8, (c * F.X_CH, z_))), "or", vif=45)
            if a0 > -200:
                M.solide(BM(lambda bm: O.bm_boite(bm, (min(c * 5.4, c * 8.7), a0 + 0.5, z_ - 1.7), (max(c * 5.4, c * 8.7), a1 - 0.5, z_ + 1.3))), "or", vif=30)
        # axe d'acier qui relie tout
        M.solide(BM(lambda bm: O.bm_revolution(bm, [(-203.4, 0.0001), (-203.4, 1.0), (-202.9, 1.5), (-57.4, 1.5), (-57.4, 0.0001)], 8, (c * F.X_CH, F.Z_CH))), "acier", vif=40)
        M.solide(BM(lambda bm: O.bm_boite(bm, (min(c * 4.0, c * 8.7), -202.0, F.Z_CH - 4.6), (max(c * 4.0, c * 8.7), -199.2, F.Z_CH + 0.9))), "or", vif=30)
    # collier d'or à la sortie des ailes, entre deux filets noirs
    def col(bm, y0, y1, r, k=0.5):
        O.bm_revolution(bm, [(y0, r - 4.5), (y0, r - k), (y0 - k, r), (y1 + k, r), (y1, r - k), (y1, r - 4.5)], 24, (0, F.ZB))
    M.solide(BM(lambda bm: col(bm, -186.6, -194.0, 11.7)), "laque", vif=40)
    M.solide(BM(lambda bm: col(bm, -187.8, -192.8, 12.5, 0.8)), "or", vif=50)
    # dessous : un abdomen de laque, à segments, qui s'affine vers l'avant
    def abd(bm):
        s = []
        seg = np.linspace(-52.0, -184.0, 8)
        for i, (a, b) in enumerate(zip(seg, seg[1:])):
            for t, g_ in ((0.02, -0.55), (0.18, 0.1), (0.98, -0.45)):
                y = a + (b - a) * t
                u = (y + 52) / -132.0
                hw, bas = 7.4 - 3.0 * u ** 1.3 + g_, 36.5 + 13.2 * u ** 1.25 - g_
                zt = 56.0
                zc = bas + hw * 0.95
                s.append([(hw, y, zt), (hw, y, zc + 1.0), (hw * 0.86, y, bas + hw * 0.42), (hw * 0.45, y, bas + hw * 0.08), (0, y, bas), (-hw * 0.45, y, bas + hw * 0.08), (-hw * 0.86, y, bas + hw * 0.42), (-hw, y, zc + 1.0), (-hw, y, zt)])
        O.bm_loft(bm, s)
    M.solide(BM(abd), "abdomen", vif=60)
    return M


# =================================================================== CARCASSE
CHIEN = [(20.6, 36.2, 4.4, 3.5), (20.6, 44.0, 4.3, 3.5), (21.8, 52.0, 3.8, 3.5), (25.0, 59.0, 3.3, 3.5), (28.6, 65.4, 3.0, 3.4), (30.8, 71.2, 2.7, 3.2)]      # y, z, demi-épaisseur, demi-largeur
NEZ = [(14.0, 57.6), (14.0, 62.4), (18.0, 64.6), (25.0, 62.0), (24.6, 54.0), (18.4, 54.0)]
SPIRALE_C, SPIRALE_R = V([37.0, 75.2]), 6.6


def spirale():
    """la trompe enroulée : elle prend au bout du chien, passe par-dessus et s'enroule vers le bas -> [(y, z, rayon)]"""
    out = [(29.6, 68.4, 2.6)]
    for t in np.linspace(0, 1, 17):
        an = math.radians(168 - 560 * t)
        r = SPIRALE_R * (1 - t) ** 0.72 * 0.98 + 0.30
        out.append((SPIRALE_C[0] + r * math.cos(an), SPIRALE_C[1] + r * math.sin(an), 2.15 - 1.05 * t))
    return out


def ruban_ferme(P, marge):
    P = lisse_nd([tuple(map(float, p)) for p in P], 2)
    v = V([p[:2] for p in P])
    r = V([p[2] for p in P]) + marge
    t = unit(np.gradient(v, axis=0))
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    a, b = v + n * r[:, None], v - n * r[:, None]
    return [tuple(q) for q in np.concatenate([[v[0] - t[0] * r[0]], a, [v[-1] + t[-1] * r[-1]], b[::-1]])]


PROFIL_AVANT = [(47.6, 9.0), (40.0, 1.2), (28.0, -3.0), (14.0, -1.6), (6.0, 1.8), (-6.0, 4.0), (-22.0, 5.2), (-36.0, 6.6), (-45.0, 9.8), (-50.4, 15.8), (-53.4, 24.0), (-55.0, 34.0),
                (-55.0, 72.4), (-50.0, 73.6), (-32.0, 74.8), (-16.0, 76.4), (-5.0, 78.8), (3.0, 81.2), (9.0, 83.0)]
W_AV = [(-70, 11.0), (-55, 11.0), (-49, 10.9), (-44, 10.0), (-39, 8.8), (-34, 8.3), (-20, 8.1), (-4, 8.8), (6, 10.6), (14, 12.6), (30, 14.8), (50, 15.4)]
PAS = 0.5
COL_A, COL_B = V([13.0, 0.6]), V([48.6, 17.4])


def champ_carcasse():
    lo, hi = (0.0, -60.0, -9.0), (20.0, 54.0, 88.0)
    X, Y, Z = O.axes_grille(lo, hi, PAS)
    prof = O.dist_poly([tuple(p) for p in np.concatenate([F._dos, V(PROFIL_AVANT)])], Y, Z)
    y, z = np.broadcast_arrays(Y[0], Z[0])
    t0, t1 = F._dos[0] - F._dos[1], F._dos[-1] - F._dos[-2]
    P = np.concatenate([[F._dos[0] + unit(t0) * 25], F._dos[::2], [F._dos[-1] + unit(t1) * 25]])
    L = np.concatenate([[-25.0], F._ldos[::2], [F._ldos[-1] + 25.0]])
    best, s, v = np.full(y.shape, 1e9), np.zeros(y.shape), np.zeros(y.shape)
    for a, b, la, lb in zip(P, P[1:], L, L[1:]):
        e = b - a
        t = np.clip(((y - a[0]) * e[0] + (z - a[1]) * e[1]) / (e @ e), 0, 1)
        dy, dz = y - a[0] - e[0] * t, z - a[1] - e[1] * t
        d = dy * dy + dz * dz
        n = V([-e[1], e[0]]) / np.linalg.norm(e)
        k = d < best
        best = np.where(k, d, best)
        s = np.where(k, -np.sign(dy * n[0] + dz * n[1]) * np.sqrt(d), s)
        v = np.where(k, la + (lb - la) * t, v)
    s, v = s[None].astype(np.float32), v[None].astype(np.float32)
    wv = V(W_AV, float)
    Wf = np.interp(Y, wv[:, 0], wv[:, 1]).astype(np.float32)
    Wb = F.l_dos(v).astype(np.float32)
    k = O.rampe_np(s, 9.0, 27.0)
    W = Wb * (1 - k) + Wf * k
    a, b = np.maximum(X / W, 0), np.clip(1.0 - s / F.PROF_COIN, 0.0, 3.0)
    E = F.EX_COIN
    kk = (a ** E + b ** E) ** (1 / E) + 1e-6
    gx, gs = (a / kk) ** (E - 1) / W, (b / kk) ** (E - 1) / F.PROF_COIN
    d_dos = (kk - 1.0) / np.sqrt(gx ** 2 + gs ** 2 + 1e-9)
    d = O.smax(prof, X - W, 3.4)
    d = np.where(s < 40, np.maximum(d, d_dos), d)
    # bouclier de recul : l'épaule du thorax, derrière le barillet
    d = O.smin(d, O.dist_ellipsoide((X - 6.4, Y - 14.6, Z - 42.0), (9.6, 6.8, 20.5)), 3.0)
    d = np.where(Y < 7.9, np.maximum(d, np.where((np.sqrt(X ** 2 + (Z - F.ZC) ** 2) < 24) & (Y > F.CY0), 7.9 - Y, -99)), d)
    # bague du canon
    d = O.smin(d, np.maximum(np.sqrt(X ** 2 + (Z - F.ZB) ** 2) - 11.6, np.maximum(-55.0 - Y, Y + 47.0)), 1.6)
    # fente du chien
    ya, za = AXC[1], AXC[2]
    f = None
    for i in range(14):
        an = math.radians(30.0) * i / 13
        c, q = math.cos(an), math.sin(an)
        for G in (ruban_ferme(CHIEN, 0.9), [(a_ * 1.0, b_) for a_, b_ in [(13.0, 56.6), (13.0, 63.6), (18.0, 65.8), (26.0, 62.8), (25.6, 52.8), (18.0, 52.8)]]):
            e = O.dist_poly([(ya + c * (y_ - ya) + q * (z_ - za), za - q * (y_ - ya) + c * (z_ - za)) for y_, z_ in G], Y, Z)
            f = e if f is None else np.minimum(f, e)
    f = np.minimum(f, np.maximum(np.maximum(14.4 - Y, 62.0 - Z), Z - 92.0))
    d = O.smax(d, -np.maximum(f, X - F.X_FENTE), 0.7)
    # passage du barillet quand il bascule : arcs autour de l'axe de la grue
    q0 = np.sqrt((X - F.AXE_GRUE[0]) ** 2 + (Z - F.AXE_GRUE[2]) ** 2)
    d = O.smax(d, -np.maximum(np.maximum(np.maximum(q0 - 56.3, 56.0 - Z), 1.0 - X), np.maximum(F.CY0 - 0.9 - Y, Y - 7.9)), 0.5)
    d = d - 0.6 * O.rampe_np(X, 2.4, 0.0) * O.rampe_np(Z, 14.0, 9.0) * O.rampe_np(Y, 4.0, -4.0)
    c = unit(COL_B - COL_A)
    plan = -((Y - COL_A[0]) * -c[1] + (Z - COL_A[1]) * c[0]) - 1.2
    return np.where(Y > 9.0, O.smax(d, plan, 0.6), d), lo


def tailler(me, coupes):
    o = bpy.data.objects.new("tmp", me)
    O.COLL.objects.link(o)
    outils = []
    for f in coupes:
        bm = BM(f)
        bmesh.ops.scale(bm, vec=(0.001,) * 3, verts=bm.verts)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mc = bpy.data.meshes.new("tmp_outil")
        bm.to_mesh(mc)
        bm.free()
        c = bpy.data.objects.new("tmp_outil", mc)
        O.COLL.objects.link(c)
        outils.append(c)
        m = o.modifiers.new("C", "BOOLEAN")
        m.operation, m.object, m.solver = "DIFFERENCE", c, "MANIFOLD"
    vl = O.SCENE.view_layers[0]
    vl.update()
    out = bpy.data.meshes.new_from_object(o.evaluated_get(vl.depsgraph), depsgraph=vl.depsgraph)
    for x in [o] + outils:
        bpy.data.objects.remove(x, do_unlink=True)
    return out


def sculpture(M, zone, champ, lo, coupes, triangles, vif=42):
    """champ -> dense -> coupes franches -> léger ; les normales du léger sont relues sur le dense : une laque sans facettes."""
    _, dense = O.alleger("c", O.mailler_champ("c", champ, lo, PAS), 3000, lissages=2)
    dense = tailler(dense, coupes)
    leger, _ = O.alleger("c", dense, triangles, lissages=0, symetrie=False)
    bm = bmesh.new()
    bm.from_mesh(leger)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(leger)
    bm.free()
    bm = bmesh.new()
    bm.from_mesh(dense)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(vif))
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(dense)
    bm.free()
    co = V([v.co for v in dense.vertices], float) * 1000
    cn = V([c.vector for c in dense.corner_normals], float)
    tri = V([list(p.vertices) for p in dense.polygons])
    lo_ = V([list(p.loop_indices) for p in dense.polygons])
    fn = V([p.normal for p in dense.polygons], float)
    arbre = BVHTree.FromPolygons([Vector(c) for c in co], tri.tolist(), epsilon=0.0)
    M.nouvelle()
    for p in leger.polygons:
        P = V([leger.vertices[i].co for i in p.vertices], float) * 1000
        c, n0 = P.mean(0), V(p.normal)
        coins = []
        for q in P:
            x = q + (c - q) * min(0.16, 1.2 / (np.linalg.norm(c - q) + 1e-6))
            best = None
            for co_, _, i, dist in arbre.find_nearest_range(Vector(x), 0.8) or []:
                k = dist + 2.5 * (1 - fn[i] @ n0)
                if best is None or k < best[0]:
                    best = (k, i, V(co_))
            if best is None:
                co_, _, i, _ = arbre.find_nearest(Vector(x))
                best = (0, i, V(co_))
            i, t = best[1], co[tri[best[1]]]
            e0, e1, e2 = t[1] - t[0], t[2] - t[0], best[2] - t[0]
            a, b, d, e, f_ = e0 @ e0, e0 @ e1, e1 @ e1, e2 @ e0, e2 @ e1
            dd = a * d - b * b
            v_, w_ = ((d * e - b * f_) / dd, (a * f_ - b * e) / dd) if abs(dd) > 1e-12 else (0.33, 0.33)
            nn = (1 - v_ - w_) * cn[lo_[i][0]] + v_ * cn[lo_[i][1]] + w_ * cn[lo_[i][2]]
            if nn @ n0 < 0.15:
                nn = n0
            coins.append((q, nn, (0, 0, 0), None))
        M.face(coins, zone)
    return dense


PONTET = [(-48.4, 14.6, 4.2, 2.6), (-52.2, 6.6, 4.4, 1.9), (-54.2, -2.6, 4.0, 1.6), (-52.8, -12.0, 3.6, 1.5), (-46.8, -19.6, 3.5, 1.45), (-36.8, -24.8, 3.8, 1.45), (-24.0, -27.2, 4.2, 1.5), (-11.0, -26.4, 4.0, 1.45),
          (0.0, -22.4, 3.5, 1.4), (8.6, -16.2, 3.1, 1.4), (14.6, -10.6, 2.8, 1.5), (18.6, -8.0, 2.4, 1.4)]
ANTENNE = [(2.4, 3.0, 79.5, 1.9), (3.9, 7.5, 82.4, 1.75), (6.4, 10.6, 84.6, 1.5), (9.4, 12.2, 86.3, 1.3), (12.2, 12.8, 88.8, 1.2), (13.6, 13.0, 92.2, 1.1)]


def coupes_carcasse():
    return [lambda bm: O.bm_cyl(bm, F.R_FEN, F.CY0 - 0.9, 7.9, CA, seg=48),
            lambda bm: O.bm_boite(bm, (-3.2, -13.5, -5.0), (3.2, 2.0, 16.5)),
            lambda bm: O.bm_boite(bm, (-5.2, -48.8, 38.0), (50.0, F.CY0 + 0.6, 53.0)),
            lambda bm: O.bm_boite(bm, (4.0, -48.8, 6.0), (50.0, F.CY0 - 0.3, 40.0))]


def carcasse():
    M = Maille("Corps_Carcasse")
    t0 = time.time()
    # la sculpture est longue (une minute) : gardée en mémoire tant que ses cotes ne changent pas
    import hashlib, inspect, os
    cle = hashlib.md5("".join([inspect.getsource(f) for f in (champ_carcasse, sculpture, coupes_carcasse, tailler, ruban_ferme, F.l_dos)] + [repr(x) for x in (CHIEN, PROFIL_AVANT, W_AV, PAS, F.DOS, F._wv.tolist(), F.PROF_COIN, F.EX_COIN, F.X_FENTE, F.R_FEN, TRI_CARCASSE)]).encode()).hexdigest()
    fc = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache", "carcasse.npz")
    d = np.load(fc) if os.path.exists(fc) else None
    if d is not None and str(d["cle"]) == cle:
        M.nouvelle()
        for p_, n_ in zip(d["p"], d["n"]):
            M.face([(p_[i], n_[i], (0, 0, 0), None) for i in range(3)], "laque")
    else:
        champ, lo = champ_carcasse()
        sculpture(M, "laque", champ, lo, coupes_carcasse(), TRI_CARCASSE)
        np.savez_compressed(fc, cle=cle, p=V([[c[0] for c in f[0]] for f in M.f]), n=V([[c[1] for c in f[0]] for f in M.f]))
    print("  carcasse sculptée : %d triangles, %.0f s" % (M.triangles(), time.time() - t0))
    # le dos : deux demi-monarques en miroir, cellules creusées, filet d'or
    cel = F.cellules(F.champ_dos, 5, 70, 0, 26, aire=3.0)
    for c in (1, -1):
        f = lambda v, w, h, c=c: F.carte_dos(v, np.asarray(w, float) * c, h)
        panneau(M, F.PLAQUE, cel, f, 1.75, lambda a, b, f=f: f(a, b, -1.6), "dos", "dos" + ("G" if c > 0 else "D"), ch=0.55, prof=0.90, pente=0.5, pas=(12.0, 8.0))
        P = F.simplifier(F.PLAQUE, 0.20)
        q = F.decaler_contour(P, 0.15)[0]
        pts = f(q[:, 0], q[:, 1], 0.0)
        nn = unit(f(q[:, 0], q[:, 1], 1.0) - pts)
        M.solide(BM(lambda bm: O.balayer(bm, [Vector(p) for p in pts], O.lisser_vecteurs([Vector(n) for n in nn], 1, True), [(-0.85, -0.9), (0.0, 1.75), (0.85, -0.9)], ferme=True)), "or", vif=0)
    # hausse : le socle du cran et deux antennes
    def socle(bm):
        s = []
        for y, z, k in ((-10.0, 76.5, 2.3), (-3.0, 79.0, 2.9), (4.0, 82.2, 3.4), (8.2, F.Z_CRAN - 0.3, 3.7), (11.6, F.Z_CRAN, 3.7), (12.8, F.Z_CRAN - 1.2, 3.6), (12.9, 79.0, 3.8)):
            s.append([(k, y, z - 0.5), (k - 0.6, y, z), (-k + 0.6, y, z), (-k, y, z - 0.5), (-k - 0.8, y, 75.0), (k + 0.8, y, 75.0)])
        O.bm_loft(bm, s)
    M.solide(BM(socle), "laque", biseau=0.3, angle=30)
    for c in (1, -1):
        L = lisse_nd([tuple(map(float, p)) for p in ANTENNE], 2)
        M.solide(BM(lambda bm: O.bm_tube(bm, [(c * p[0], p[1], p[2]) for p in L], [p[3] for p in L], seg=8)), "or", vif=70)
        a, b = V(L[-2][:3]), V(L[-1][:3])
        d = unit(b - a) * V([c, 1, 1])
        M.solide(BM(lambda bm: O.bm_rev_axe(bm, [(-2.2, 0.0), (-1.9, 1.0), (-1.1, 1.85), (0.2, 2.25), (1.4, 1.75), (2.1, 0.8), (2.25, 0.0)], 8, V([c * b[0], b[1], b[2]]) + d * 0.9, d)), "or", vif=70)
    # pontet
    M.solide(BM(lambda bm: O.bm_tube_ell(bm, [(0.0, y, z, a, b) for y, z, a, b in lisse_nd(PONTET, 2)], seg=8, cote=(1, 0, 0), ex=3.0)), "laque", vif=60)
    # collier de crosse
    c = unit(COL_B - COL_A)
    n_ = V([-c[1], c[0]])
    L = np.linalg.norm(COL_B - COL_A)
    def col(bm):
        R_ = []
        for h, k in ((-3.0, -1.4), (-2.6, -0.35), (-1.9, 0.0), (0.5, 0.0), (1.2, -0.35), (1.6, -1.4)):
            r = []
            for i in range(28):
                t = 2 * math.pi * (i + 0.5) / 28
                x = (14.9 + k) * math.copysign(abs(math.sin(t)) ** (2 / 3.6), math.sin(t))
                q = -1.2 + (L / 2 + 2.6 + k) * math.copysign(abs(math.cos(t)) ** (2 / 3.6), math.cos(t))
                p = (COL_A + COL_B) / 2 + c * q + n_ * h
                r.append((x, p[0], p[1]))
            R_.append(r)
        O.bm_loft(bm, R_)
    M.solide(BM(col), "or", vif=40)
    # vis d'or : l'axe du chien et une sous le barillet, sur chaque flanc
    O.SCENE.view_layers[0].update()
    arbre = BVHTree.FromPolygons([Vector(x[0]) for f in M.f for x in f[0]], [tuple(range(s, s + len(f[0]))) for s, f in zip(np.cumsum([0] + [len(f[0]) for f in M.f[:-1]]), M.f)], epsilon=0.0)
    for s in (1, -1):
        for y, z, R in ((21.0, 41.0, 4.0), (-30.0, 14.2, 3.0)):
            p, n, _, _ = arbre.ray_cast(Vector((s * 60, y, z)), Vector((-s, 0, 0)))
            n = V(n) if n[0] * s > 0 else -V(n)
            vis(M, V(p) - unit(n) * 0.25, n, (0, 0, 1), R, 1.6, n=6 if R > 3.5 else 5, enfonce=1.4)
    return M


# =================================================================== CROSSE
def crosse():
    M = Maille("Corps_Crosse")
    cel = F.cellules(F.champ_crosse, 10, 86, -113, 20, tol=0.2, aire=45.0)
    for c in (1, -1):
        panneau(M, F.CROSSE, cel, F.carte_crosse(c), 0.0, lambda a, b, c=c: np.stack([np.full(len(a), c * 3.9), a, b], -1), "crosse", "crosse" + ("G" if c > 0 else "D"), ch=1.15, prof=0.9, pente=0.7, pas=(11.0, 13.0))
        for a, b, R in F.VIS_CR:
            P, Ta, Tb, N = O.repere(F.carte_crosse(c), V([a]), V([b]), V([0.0]))
            vis(M, P[0] - N[0] * 0.2, N[0], (0, 0, 1), R, 1.5, n=5, enfonce=1.0)
    # l'âme de jade : en retrait, on la voit sur toute la tranche
    P = F.simplifier(F.decaler_contour(F.CROSSE, -0.55)[0], 0.16)
    def ame(bm):
        O.bm_loft(bm, [[(x, a, b) for a, b in P] for x in (-F.X_TR, F.X_TR)])
    M.solide(BM(ame), "jade_crosse", vif=40)
    return M


# =================================================================== BARILLET, cartouches, grue
def barillet():
    M = Maille("Barillet")
    n = 36
    T = 2 * math.pi * np.arange(n) / n
    ys = [F.CY1, 4.9, 4.0, F.Y_ANNEAU[1] + 0.4, F.Y_ANNEAU[0] - 0.4, -22.0, -32.0, -37.2, -39.6, -41.4, F.CY0]
    cle = lambda y: F.r_barillet(T, y)
    R_ = []
    for y in ys:
        r = cle(y)
        e = 0.05
        dt = (F.r_barillet(T + 0.02, y) - F.r_barillet(T - 0.02, y)) / 0.04
        yy = np.clip(y, F.CY0 + e, F.CY1 - e)
        dy = (F.r_barillet(T, yy + e) - F.r_barillet(T, yy - e)) / (2 * e)
        er, et = np.stack([np.sin(T), 0 * T, np.cos(T)], 1), np.stack([np.cos(T), 0 * T, -np.sin(T)], 1)
        N = unit(er - et * (dt / r)[:, None] - V([0, 1.0, 0]) * dy[:, None])
        P = V([0, y, F.ZC]) + er * r[:, None]
        R_.append((P, N, r))
    U = 21.4 * 2 * math.pi
    def anneau(i, k=None):
        P, N, r = R_[i]
        return [(P[j % n], N[j % n], (T[j % n], ys[i], r[j % n]), (U * j / n, ys[i])) for j in range(n + 1)]
    M.nouvelle()
    for i in range(len(ys) - 1):
        M.bande(anneau(i), anneau(i + 1), "chrysalide", "barillet", ferme=False)
    # faces percées + chambres
    ce = lambda i, r, m=14: [(F.OFF_CH * math.sin(math.radians(60 * i)) + r * math.sin(2 * math.pi * j / m), F.ZC + F.OFF_CH * math.cos(math.radians(60 * i)) + r * math.cos(2 * math.pi * j / m)) for j in range(m)]
    for y, s in ((ys[0], 1), (ys[-1], -1)):
        P = R_[0 if s > 0 else -1][0]
        dehors = [(p, (0, s, 0), (0, y, 0), None) for p in P]
        trous = [[((x, y, z), (0, s, 0), (0, y, 0), None) for x, z in ce(i, F.R_CH)] for i in range(6)]
        M.pleine([dehors] + trous, "chrysalide")
    for i in range(6):
        c = V([F.OFF_CH * math.sin(math.radians(60 * i)), F.ZC + F.OFF_CH * math.cos(math.radians(60 * i))])
        bords = [[((x, y, z), (c[0] - x, 0, c[1] - z), (0, 0, 0), None) for x, z in ce(i, F.R_CH)] for y in (ys[0], ys[-1])]
        M.bande(bords[0], bords[1], "ame")
    # anneau d'or
    m = 36
    Tm = 2 * math.pi * np.arange(m) / m
    def ann(bm):
        s = []
        for y, k in ((F.Y_ANNEAU[0], -1.3), (F.Y_ANNEAU[0], 0.45), (F.Y_ANNEAU[0] + 0.6, 0.95), (F.Y_ANNEAU[1] - 0.6, 0.95), (F.Y_ANNEAU[1], 0.45), (F.Y_ANNEAU[1], -1.3)):
            r = F.r_barillet(Tm) + k
            s.append([(r[i] * math.sin(Tm[i]), y, F.ZC + r[i] * math.cos(Tm[i])) for i in range(m)])
        v = [[bm.verts.new(p) for p in q] for q in s]
        for a, b in zip(v, v[1:] + v[:1]):
            for i in range(m):
                bm.faces.new((a[i], a[(i + 1) % m], b[(i + 1) % m], b[i]))
    M.solide(BM(ann), "or", vif=42)
    # étoile d'éjecteur, moyeu, tige courte
    M.solide(BM(lambda bm: O.bm_revolution(bm, [(F.CY1 - 0.5, 0.0001), (F.CY1 - 0.5, 8.1), (F.CY1 + 0.5, 8.1), (F.CY1 + 0.9, 7.6), (F.CY1 + 0.9, 3.0), (F.CY1 + 1.9, 2.6), (F.CY1 + 1.9, 0.0001)], 18, CA)), "or", vif=45)
    M.solide(BM(lambda bm: O.bm_revolution(bm, [(F.CY0 + 2, 0.0001), (F.CY0 + 2, 2.1), (-48.4, 2.1), (-48.4, 0.0001)], 10, CA)), "acier", vif=45)
    return M


def points_barillet():
    out = []
    for i in range(6):
        M = Maille("Barillet_Point_%d" % (i + 1))
        t = -math.radians(60 * i)                                  # 1 = en haut, puis sens horaire vu de derrière (comme les cartouches)
        e = V([math.sin(t), 0, math.cos(t)])
        r = float(F.r_barillet(t, F.Y_POINT))
        dome(M, V([0, F.Y_POINT, F.ZC]) + e * (r - 0.05), e, F.R_POINT, 1.15, "point", n=12, enfonce=1.0)
        out.append(M)
    return out


def cartouches():
    out = []
    for i in range(6):
        t = -math.radians(60 * i)
        c = (F.OFF_CH * math.sin(t), F.ZC + F.OFF_CH * math.cos(t))
        M = Maille("Barillet_Cartouche_%d" % (i + 1))
        y = F.CY1
        M.solide(BM(lambda bm: O.bm_rev_axe(bm, [(-1.75, 0.0), (-1.75, 4.9), (-1.4, 5.25), (-0.25, 5.25), (-0.25, 4.3), (34.0, 4.2), (39.0, 3.1), (43.0, 0.0)], 12, (c[0], y, c[1]), (0, -1, 0))), "laiton",
                 vif=40, loc=lambda p, c=c: (math.hypot(p[0] - c[0], p[2] - c[1]), p[1], 0))
        out.append(M)
    return out


def grue():
    M = Maille("Grue")
    ym = -45.6
    bras = [(0, 46.5, 2.0, 3.4), (4.4, 42.6, 2.0, 2.6), (8.2, 34.5, 2.0, 2.4), (9.6, 25.0, 2.0, 2.5), (9.6, 18.0, 2.0, 2.6), (9.0, 14.0, 2.0, 2.4)]
    M.solide(BM(lambda bm: O.bm_tube_ell(bm, [(x, ym, z, a, b) for x, z, a, b in lisse_nd([tuple(map(float, q)) for q in bras], 2)], seg=8, cote=(0, 1, 0), ex=2.6)), "acier", vif=50)
    M.solide(BM(lambda bm: O.bm_cyl(bm, 4.4, -48.0, -43.6, CA, seg=14)), "acier", biseau=0.3)
    M.solide(BM(lambda bm: O.bm_cyl(bm, 3.3, -48.4, -43.7, (F.AXE_GRUE[0], F.AXE_GRUE[2]), seg=12)), "acier", biseau=0.3)
    return M


# =================================================================== CHIEN, DÉTENTE
def chien():
    M = Maille("Chien")
    M.solide(BM(lambda bm: O.bm_tube_ell(bm, [(0.0, y, z, x, e) for y, z, e, x in lisse_nd([tuple(map(float, q)) for q in CHIEN], 2)], seg=8, cote=(1, 0, 0), ex=3.0)), "laque", vif=50)
    M.solide(BM(lambda bm: O.bm_prisme(bm, NEZ, -2.6, 2.6)), "laque", biseau=0.5)
    S = spirale()
    n = len(S)
    M.solide(BM(lambda bm: O.bm_tube_ell(bm, [(0.0, y, z, 3.3 - 1.1 * i / (n - 1), r) for i, (y, z, r) in enumerate(S)], seg=8, cote=(1, 0, 0), ex=2.6)), "or", vif=60)
    for c in (1, -1):                                              # oeil de la spirale : un bouton d'or
        dome(M, (c * 2.0, SPIRALE_C[0], SPIRALE_C[1]), (c, 0, 0), 1.9, 1.3, "or", n=8, enfonce=1.9)
    return M


DETENTE = [(-11.8, 13.5), (-3.0, 13.5), (-3.2, 6.5), (-4.8, -0.5), (-7.0, -7.5), (-10.2, -13.0), (-14.4, -16.4), (-17.2, -15.8), (-16.8, -13.9), (-14.2, -12.2), (-11.8, -7.0), (-10.6, 0.0), (-10.8, 7.0)]


def detente():
    M = Maille("Detente")
    M.solide(BM(lambda bm: O.bm_prisme(bm, [tuple(p[:2]) for p in O.spline([(a, b, 0) for a, b in DETENTE], 2, ferme=True)], -2.4, 2.4)), "detente", biseau=0.7)
    return M


def construire():
    t0 = time.time()
    L = [carcasse(), canon(), crosse(), barillet()] + points_barillet() + cartouches() + [grue(), chien(), detente()] + \
        [voilure(q, c) for c in (1, -1) for q in ("av", "ar")]
    print("pièces construites : %d, %d triangles, %.0f s" % (len(L), sum(m.triangles() for m in L), time.time() - t0))
    return {m.nom: m for m in L}
