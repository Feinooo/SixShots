# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BIG CATCH : la boîte à outils du modèle (Blender). Aucune forme n'est décidée ici.
Une pièce = des grilles de points numpy (mm). Chaque coin de face porte deux jeux de coordonnées : « UVMap » (dépliage, en mm)
et « Par » (place sur la pièce : station et hauteur du poisson, angle de l'anneau...), dont la peinture se sert ensuite.
"""
import math
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix

# les matières : l'indice du matériau d'une face EST sa matière
MATIERES = ["PEAU", "LEVRE", "BOUCHE", "OEIL", "ACIER_G", "ACIER_P", "ACIER_S", "OR", "FIL", "ANNEAU", "VIROLE", "VIS", "CULOT", "BALLE",
            "NAG_Q", "NAG_P", "NAG_V", "NAG_D", "CACHE", "CRETE"]
M = {n: i for i, n in enumerate(MATIERES)}
UNI = {"PEAU": ((78, 126, 70), 0.1, 0.42), "LEVRE": ((196, 38, 26), 0, 0.4), "BOUCHE": ((120, 34, 28), 0, 0.5), "OEIL": ((244, 180, 50), 0, 0.34), "ACIER_G": ((118, 125, 138), 1, 0.42),
       "ACIER_P": ((186, 192, 202), 1, 0.36), "ACIER_S": ((92, 98, 110), 0.9, 0.5), "OR": ((210, 162, 82), 1, 0.36), "FIL": ((200, 150, 72), 1, 0.38), "ANNEAU": ((140, 147, 160), 1, 0.36),
       "VIROLE": ((210, 162, 82), 1, 0.36), "VIS": ((210, 162, 82), 1, 0.36), "CULOT": ((210, 162, 82), 1, 0.36), "BALLE": ((150, 110, 80), 1, 0.4),
       "NAG_Q": ((222, 92, 24), 0, 0.5), "NAG_P": ((222, 92, 24), 0, 0.5), "NAG_V": ((222, 92, 24), 0, 0.5), "NAG_D": ((222, 92, 24), 0, 0.5), "CACHE": ((60, 60, 60), 0, 0.6), "CRETE": ((186, 192, 202), 1, 0.36)}
COLL, MATS = None, []
lin = lambda c: tuple(((v / 255) / 12.92 if v <= 10 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in c)


def mat_uni(nom, c, met, rug):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(c), 1)
    b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = met, rug
    return m


def preparer(coll):
    global COLL
    COLL = coll
    MATS.clear()
    MATS.extend(mat_uni("BC_" + n, *UNI[n]) for n in MATIERES)
    PIECES.clear()


# ------------------------------------------------------------------ grilles
def cum(P):
    """longueur cumulée le long de l'axe 0 : P (m, ..., 3) -> (m, ...)"""
    d = np.linalg.norm(np.diff(P, axis=0), axis=-1)
    return np.concatenate([np.zeros_like(d[:1]), np.cumsum(d, 0)], 0)


class Maille:
    def __init__(s):
        s.bm = bmesh.new()
        s.uv, s.par = s.bm.loops.layers.uv.new("UVMap"), s.bm.loops.layers.uv.new("Par")

    def grille(s, P, mat, par=None, uv=None, dec=(0, 0)):
        """P (m, n, 3) ; mat = nom, ou tableau (m-1, n-1) de noms ; par, uv (m, n, 2)"""
        P = np.asarray(P, float)
        m, n = P.shape[:2]
        if uv is None:                                 # dépliage : longueurs moyennes dans les deux sens
            a = cum(P).mean(1)
            b = np.moveaxis(cum(np.moveaxis(P, 1, 0)), 0, 1)
            uv = np.stack([np.broadcast_to(a[:, None], (m, n)), b - b[:, n // 2:n // 2 + 1]], -1)
        uv = np.asarray(uv, float) + np.array(dec, float)
        par = uv if par is None else np.asarray(par, float)
        V = [[s.bm.verts.new(P[i, j]) for j in range(n)] for i in range(m)]
        for i in range(m - 1):
            for j in range(n - 1):
                C = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                f = s.bm.faces.new([V[a][b] for a, b in C])
                f.material_index = M[mat if isinstance(mat, str) else mat[i][j]]
                for l, (a, b) in zip(f.loops, C):
                    l[s.uv].uv, l[s.par].uv = uv[a, b], par[a, b]
        return V

    def face(s, P, mat, par=None, uv=None):
        """un polygone plan ; dépliage à plat"""
        P = np.asarray(P, float)
        if uv is None:
            c = P.mean(0)
            n = np.zeros(3)
            for a, b in zip(P, np.roll(P, -1, 0)):
                n += np.cross(a - c, b - c)
            n /= np.linalg.norm(n) + 1e-12
            e = np.cross(n, (0, 0, 1.0) if abs(n[2]) < 0.9 else (0, 1.0, 0))
            e /= np.linalg.norm(e)
            f_ = np.cross(n, e)
            uv = np.stack([(P - c) @ e, (P - c) @ f_], 1)
        par = uv if par is None else np.asarray(par, float)
        f = s.bm.faces.new([s.bm.verts.new(p) for p in P])
        f.material_index = M[mat]
        for l, a, b in zip(f.loops, uv, par):
            l[s.uv].uv, l[s.par].uv = a, b
        return f

    def finir(s, soude=2e-3, retourne=False):
        bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=soude)
        bmesh.ops.dissolve_degenerate(s.bm, edges=s.bm.edges, dist=1e-4)
        bmesh.ops.recalc_face_normals(s.bm, faces=s.bm.faces)
        if retourne:
            bmesh.ops.reverse_faces(s.bm, faces=s.bm.faces)
        return s.bm


def revolution(k, prof, seg, mats, centre=(0.0, 0.0), axe="Y", a0=0.0, ondule=None):
    """profil [(y, r)] tourné autour d'un axe Y passant par (x, z) = centre ; Par = (y, angle * 1)"""
    a = a0 + np.linspace(0, 2 * math.pi, seg + 1)
    P = np.array([[(centre[0] + r * math.sin(t), y, centre[1] + r * math.cos(t)) for t in a] for y, r in prof])
    par = np.array([[(y, t) for t in a] for y, r in prof])
    i0 = 0
    mats = [mats] * (len(prof) - 1) if isinstance(mats, str) else mats
    for i in range(len(prof) - 1):                     # une bande par changement de matière ou d'arête : chacune dépliée à sa vraie taille
        (y0, r0), (y1, r1) = prof[i], prof[i + 1]
        h = math.hypot(y1 - y0, r1 - r0)
        if abs(r1 - r0) > 0.8 * abs(y1 - y0) and min(r0, r1) < 0.97 * max(r0, r1):      # couronne plane : dépliée en disque
            uv = np.array([[(r * math.sin(t), r * math.cos(t)) for t in a] for r in (r0, r1)])
        else:
            rm = (r0 + r1) / 2
            uv = np.array([[(x, t * rm) for t in a] for x in (0, h)])
        k.grille(P[i:i + 2], mats[i], par[i:i + 2], uv, dec=(1000 * i, 0))


def tube(k, pts, rayons, seg, mat, aplat=1.0, bouts=True, haut=(0, 0, 1.0), par_s=1.0):
    """tube rond le long d'une ligne ; Par = (mm le long, angle 0..1)"""
    P = np.asarray(pts, float)
    n = len(P)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.zeros_like(T)
    u = np.array(haut, float)
    for i in range(n):                                  # transport parallèle
        u = u - T[i] * (u @ T[i])
        u /= np.linalg.norm(u)
        N[i] = u
    B_ = np.cross(T, N)
    r = np.broadcast_to(np.asarray(rayons, float), (n,))
    a = np.linspace(0, 2 * math.pi, seg + 1)
    G = P[:, None] + (N[:, None] * np.cos(a)[None, :, None] + B_[:, None] * np.sin(a)[None, :, None] * aplat) * r[:, None, None]
    L = cum(P)
    par = np.stack(np.broadcast_arrays(L[:, None] * par_s, a[None] / (2 * math.pi)), -1)
    uv = np.stack(np.broadcast_arrays(L[:, None], a[None] * r.mean()), -1)
    k.grille(G, mat, par, uv)
    if bouts:
        for i, s in ((0, -1), (n - 1, 1)):
            c = P[i] + T[i] * s * r[i] * 0.35
            k.grille(np.stack([G[i], np.broadcast_to(c, G[i].shape)]), mat, np.stack([par[i], par[i]]), dec=(500 + 500 * i, 0))


def prisme(k, yz, x0, x1, mat, mat_bord=None, chanfrein=0.0):
    """silhouette (y, z) fermée, extrudée en x"""
    Q = np.asarray(yz, float)
    for x in (x0, x1):
        k.face(np.column_stack([np.full(len(Q), x), Q]), mat, uv=Q + (0 if x == x0 else 400), par=Q)
    R = np.concatenate([Q, Q[:1]])
    L = cum(R)
    P = np.stack([np.column_stack([np.full(len(R), x), R]) for x in (x0, x1)])
    k.grille(P, mat_bord or mat, par=np.stack([R, R]), uv=np.stack([np.column_stack([np.full(len(R), x), L]) for x in (0, x1 - x0)]), dec=(0, 900))


# ------------------------------------------------------------------ pièces, coupes, assemblage
PIECES = []


def objet(nom, bm):
    me = bpy.data.meshes.new(nom)
    bmesh.ops.scale(bm, vec=(0.001,) * 3, verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    for m in MATS:
        me.materials.append(m)
    o = bpy.data.objects.new(nom, me)
    COLL.objects.link(o)
    return o


def piece(nom, groupe, construire, biseau=0.0, segs=1, angle=35, vif=40, coupes=()):
    k = Maille()
    construire(k)
    o = objet(nom, k.finir())
    PIECES.append(dict(o=o, groupe=groupe, biseau=(biseau, segs, angle), vif=vif, coupes=list(coupes)))
    return o


def figer():
    """booléens, biseaux, arêtes vives, triangles ; puis une seule maille par groupe"""
    vl = bpy.context.view_layer
    groupes = {}
    poubelle = []
    for r in PIECES:
        o = r["o"]
        for c in r["coupes"]:
            k = Maille()
            c(k)
            q = objet(o.name + "_coupe", k.finir())
            poubelle.append(q)
            m = o.modifiers.new("Coupe", "BOOLEAN")
            m.operation, m.solver, m.object = "DIFFERENCE", "MANIFOLD", q       # (EXACT vidait la carcasse à la 4e coupe)
            m.material_mode = "INDEX"
        b, s, a = r["biseau"]
        if b:
            m = o.modifiers.new("Biseau", "BEVEL")
            m.width, m.segments, m.limit_method, m.angle_limit = b / 1000, s, "ANGLE", math.radians(a)
            m.use_clamp_overlap = True
            m.loop_slide = True
        vl.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(vl.depsgraph), preserve_all_data_layers=True, depsgraph=vl.depsgraph)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-6)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method="SHORT_EDGE", ngon_method="BEAUTY")
        lim = math.radians(r["vif"]) if r["vif"] else 9
        for f in bm.faces:
            f.smooth = bool(r["vif"])
        for e in bm.edges:
            e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim)
        ouv = [e for e in bm.edges if len(e.link_faces) != 2]
        if ouv:
            print("   ATTENTION %s : %d arêtes ouvertes ou multiples" % (o.name, len(ouv)))
            for e in ouv[:12]:
                print("        %d faces  %s  %s" % (len(e.link_faces), *[tuple(round(c * 1000, 3) for c in v.co) for v in e.verts]))
        bm.to_mesh(me)
        bm.free()
        n = bpy.data.objects.new(r["groupe"], me)
        COLL.objects.link(n)
        groupes.setdefault(r["groupe"], []).append(n)
        r["tri"] = len(me.polygons)
        poubelle.append(o)
    detail = [(r["groupe"], r["o"].name, r["tri"]) for r in PIECES]
    for o in poubelle:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(me)
    fin = {}
    for g, L in groupes.items():
        if len(L) > 1:
            with bpy.context.temp_override(active_object=L[0], object=L[0], selected_objects=L, selected_editable_objects=L):
                bpy.ops.object.join()
        L[0].name = L[0].data.name = g
        fin[g] = L[0]
    PIECES.clear()
    return fin, detail
