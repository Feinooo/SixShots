"""
SIX SHOTS - separer_cartouches.py : coupe l'objet « Barillet_Cartouches » (culots + amorces + balles, d'un seul tenant)
en 6 objets « Barillet_Cartouche_1 » ... « Barillet_Cartouche_6 », un par chambre.

  _1 = chambre du HAUT (alignee avec le canon), puis _2 ... _6 dans le sens des aiguilles d'une montre VU DE DERRIERE
  (depuis +Y en regardant vers -Y). Axe du barillet = parallele a Y Blender, passant par Marqueur_Centre.

Usage en ligne de commande (reecrit chaque FBX en place, memes reglages que exporter_fbx) :
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P separer_cartouches.py -- A.fbx B.fbx ...
Usage depuis un autre script (commun_basique.exporter_fbx le fait tout seul) :
    G = {"__name__": "separer_cartouches"}; exec(compile(open(P, encoding="utf-8").read(), P, "exec"), G)
    nouveaux = G["separer"](liste_d_objets)      # cree les 6 objets (l'original n'est pas touche)

Rien n'est recalcule : on garde sommets, UV, materiaux et normales ; les faces sont simplement reparties.
"""
import bpy
import bmesh
import math
import sys
import os
from mathutils import Vector

RACINE_SKB = r"C:\Users\User\Documents\SixShots\blender\skins_basiques"


def _base(nom):
    return nom.split(".")[0] if nom else nom


def _centre_marqueur(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return sum(pts, Vector()) / 8.0


def angle_chambre(p, centre):
    """Angle en degres autour de l'axe du barillet : 0 = haut, sens horaire vu de derriere (+Y vers -Y).
    Vu de derriere, la droite du spectateur est -X."""
    return math.degrees(math.atan2(-(p.x - centre.x), p.z - centre.z)) % 360.0


# ------------------------------------------------------------------ CORPS DE DOUILLE
# Le modele n'a que le culot (arriere), l'amorce et la pointe de balle (avant) : entre les deux, rien (cache dans la
# chambre). Une fois la cartouche sortie du barillet, on la verrait en morceaux : on ajoute un cylindre de laiton.
LONGUEUR_SANS_BALLE = 0.030      # si le skin n'a pas de balle : longueur du corps (m)
COTES_CORPS = 12


def _infos_piece(bm, fs, uvl):
    vs = {v for i in fs for v in bm.faces[i].verts}
    pts = [v.co for v in vs]
    cx = sum(p.x for p in pts) / len(pts)
    cz = sum(p.z for p in pts) / len(pts)
    cotes = []                                     # faces « du tour » (normale perpendiculaire a Y) : zone de couleur
    for i in fs:
        f = bm.faces[i]
        if abs(f.normal.y) < 0.2:
            us = [l[uvl].uv.copy() for l in f.loops]
            cotes.append((min(u.x for u in us), max(u.x for u in us), min(u.y for u in us), max(u.y for u in us)))
    return {"faces": list(fs), "cx": cx, "cz": cz, "ymin": min(p.y for p in pts), "ymax": max(p.y for p in pts),
            "r": max(math.hypot(p.x - cx, p.z - cz) for p in pts), "mat": bm.faces[fs[0]].material_index,
            "cotes": cotes}


def _spec_corps(pieces, barillet, mw):
    """Calcule le cylindre a ajouter a une chambre : axe, y de la face avant du culot, y de la base de la balle,
    rayon (92 % du culot, plafonne par le trou de la chambre), zone UV de laiton. None si pas de culot."""
    if not pieces:
        return None
    culot = max(pieces, key=lambda p: p["r"])
    if not culot["cotes"]:
        return None
    balles = [p for p in pieces if p is not culot and p["ymax"] < culot["ymin"] - 0.005]
    y0 = culot["ymin"]                                         # face avant du culot
    if balles:
        y1 = max(p["ymax"] for p in balles)                    # base de la balle (son point le plus en arriere)
    else:
        y1 = y0 - LONGUEUR_SANS_BALLE
    ax, az = culot["cx"], culot["cz"]
    rayon = 0.92 * culot["r"]
    perce = None
    if barillet is not None:
        # trou de la chambre : plus petit rayon des sommets du barillet autour de l'axe, sur la longueur du corps
        mi = mw.inverted() @ barillet.matrix_world
        rs = []
        for v in barillet.data.vertices:
            q = mi @ v.co
            if y1 - 0.001 <= q.y <= y0 + 0.001:
                d = math.hypot(q.x - ax, q.z - az)
                if 0.6 * culot["r"] < d < 1.3 * culot["r"]:
                    rs.append(d)
        if rs:
            perce = min(rs)
            rayon = min(rayon, perce - 0.0002)
    # zone UV : la plus grande face « du tour » du culot (laiton), on en prend le milieu
    u0, u1, v0, v1 = max(culot["cotes"], key=lambda t: (t[1] - t[0]) * (t[3] - t[2]) + (t[1] - t[0]) + (t[3] - t[2]))
    return {"ax": ax, "az": az, "y0": y0, "y1": y1, "r": rayon, "r_culot": culot["r"], "trou": perce,
            "sans_balle": not balles, "mat": culot["mat"],
            "uv": ((u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 4, (v1 - v0) / 4)}


def _ajouter_corps(bm, sp):
    """Cylindre ferme de COTES_CORPS cotes, du y de la face avant du culot (y0) a la base de la balle (y1), normales
    lisses sur le tour, extremites plates, UV dans la zone de laiton, materiau du culot."""
    uvl = bm.loops.layers.uv.verify()
    n = COTES_CORPS
    cu, cv, du, dv = sp["uv"]
    ax, az, r, y0, y1 = sp["ax"], sp["az"], sp["r"], sp["y0"], sp["y1"]
    # on rentre de 0.2 mm dans le culot pour qu'il n'y ait aucun jour
    ya = y0 + 0.0002

    def anneau(y):
        return [bm.verts.new((ax + r * math.cos(2 * math.pi * k / n), y, az + r * math.sin(2 * math.pi * k / n)))
                for k in range(n)]
    ra, rb = anneau(ya), anneau(y1)
    ca, cb = anneau(ya), anneau(y1)                  # sommets propres aux extremites (plates)
    nouv = []
    for k in range(n):
        k2 = (k + 1) % n
        nouv.append((bm.faces.new((ra[k], ra[k2], rb[k2], rb[k])), True, ("tour", k, k2)))
    nouv.append((bm.faces.new(ca), False, ("cap", 0, 0)))
    nouv.append((bm.faces.new(cb), False, ("cap", 0, 0)))
    bm.verts.index_update()
    bmesh.ops.recalc_face_normals(bm, faces=[f for f, _, _ in nouv])
    L = max(abs(y0 - y1), 1e-9)
    for f, lisse, _ in nouv:
        f.smooth = lisse
        f.material_index = sp["mat"]
        for l in f.loops:
            v = l.vert.co
            if lisse:
                th = math.atan2(v.z - az, v.x - ax) / math.pi          # -1..1 autour du cylindre
                t = (y0 - v.y) / L
                l[uvl].uv = (cu + th * du, cv + (t - 0.5) * 2 * dv)
            else:
                l[uvl].uv = (cu + (v.x - ax) / r * du, cv + (v.z - az) / r * dv)
    return nouv


def separer(objets, nb=6):
    """objets : liste d'objets Blender (ou dict). Renvoie la liste des nb nouveaux objets Barillet_Cartouche_N, lies aux
    memes collections que l'original, ou [] s'il n'y a pas d'objet « Barillet_Cartouches ». L'original n'est PAS supprime."""
    if isinstance(objets, dict):
        objets = list(objets.values())
    src = next((o for o in objets if o.type == "MESH" and _base(o.name) == "Barillet_Cartouches"), None)
    mc = next((o for o in objets if o.type == "MESH" and _base(o.name) == "Marqueur_Centre"), None)
    if src is None:
        return []
    if mc is None:
        raise RuntimeError("Marqueur_Centre introuvable : impossible de trouver l'axe du barillet")
    c = _centre_marqueur(mc)
    mw = src.matrix_world
    bm0 = bmesh.new()
    bm0.from_mesh(src.data)
    bm0.verts.ensure_lookup_table()
    bm0.faces.ensure_lookup_table()
    # composantes connexes (sommets soudes par position : un meme point = une meme piece)
    cle = lambda v: (round(v.co.x, 6), round(v.co.y, 6), round(v.co.z, 6))
    parent = {}

    def trouver(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for f in bm0.faces:
        ks = [cle(v) for v in f.verts]
        for k in ks[1:]:
            parent[trouver(k)] = trouver(ks[0])
    comp_faces = {}
    for f in bm0.faces:
        comp_faces.setdefault(trouver(cle(f.verts[0])), []).append(f.index)
    uvl = bm0.loops.layers.uv.active
    barillet = next((o for o in objets if o.type == "MESH" and _base(o.name) == "Barillet"), None)
    groupes = [[] for _ in range(nb)]
    pas = 360.0 / nb
    for r, fs in comp_faces.items():
        pts = [mw @ v.co for i in fs for v in bm0.faces[i].verts]
        m = sum(pts, Vector()) / len(pts)
        a = angle_chambre(m, c)
        g = int(round(a / pas)) % nb
        groupes[g].append(_infos_piece(bm0, fs, uvl))
    corps = [_spec_corps(g, barillet, mw) for g in groupes]
    fgroupes = [[i for p in g for i in p["faces"]] for g in groupes]
    bm0.free()
    nouveaux = []
    for g, fs in enumerate(fgroupes):
        if not fs:
            raise RuntimeError("chambre %d vide : la separation par angle a echoue" % (g + 1))
        bm = bmesh.new()
        bm.from_mesh(src.data)
        bm.faces.ensure_lookup_table()
        garde = set(fs)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in garde], context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        if corps[g]:
            _ajouter_corps(bm, corps[g])
        me = bpy.data.meshes.new("Barillet_Cartouche_%d" % (g + 1))
        bm.to_mesh(me)
        bm.free()
        for mat in src.data.materials:
            me.materials.append(mat)
        o = bpy.data.objects.new("Barillet_Cartouche_%d" % (g + 1), me)
        o.matrix_world = src.matrix_world.copy()
        for col in (src.users_collection or [bpy.context.scene.collection]):
            col.objects.link(o)
        nouveaux.append(o)
    return nouveaux


def _principal(fichiers):
    """Importe chaque FBX (axes/echelle identiques a exporter_fbx), separe, re-exporte au meme endroit."""
    P = os.path.join(RACINE_SKB, "commun_basique.py")
    B = {"__name__": "commun_basique"}
    exec(compile(open(P, encoding="utf-8").read(), P, "exec"), B)
    for f in fichiers:
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        for me in list(bpy.data.meshes):
            if me.users == 0:
                bpy.data.meshes.remove(me)
        bpy.ops.import_scene.fbx(filepath=f, axis_forward="-Z", axis_up="Y", global_scale=1.0)
        objs = [o for o in bpy.data.objects if o.type == "MESH"]
        for o in bpy.data.objects:
            if o.type != "MESH":
                bpy.data.objects.remove(o, do_unlink=True)
        d = {_base(o.name): o for o in objs}
        if "Barillet_Cartouches" not in d:
            print("DEJA SEPARE ou absent :", f)
            continue
        # exporter_fbx separe tout seul (juste avant l'export) a partir de l'objet unique
        B["exporter_fbx"](d, f)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    _principal(args)
