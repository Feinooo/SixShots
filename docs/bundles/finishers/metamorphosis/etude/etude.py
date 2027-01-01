# -*- coding: utf-8 -*-
"""
Images d'étude du finisher METAMORPHOSIS, à partir de ce que le VRAI module a calculé (banc.py -> *.json).
    lancer_blender.sh etude.py -- <scene.json> <dossier de sortie> <vue> [t1,t2,...|tout|pas=0.05] [largeur] [decor] [adversaires]
vues : pres (l'écran du tueur, là où la scène l'a mis, FOV 80), zoom (le même écran, la victime en gros : pour juger le détail), loin (le tueur à
40 studs, le centre de l'écran), cote (un autre joueur, de côté : prendre la scène « de_cote », calculée pour cet écran-là)
decor : clair (sol presque blanc, murs bleu pâle), bleu (murs bleu vif) ou nuit ; « adversaires » : deux joueurs 5 et 10 studs derrière.
Le rendu est celui de Blender, calé sur les captures du jeu (rendu.py) : ce n'est pas Roblox.
"""
import bpy
import bmesh
import json
import math
import os
import sys
import numpy as np
from mathutils import Matrix, Vector

ICI = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(ICI)
sys.path.insert(0, ICI)
import rendu as R
args = sys.argv[sys.argv.index("--") + 1:]
if "+" in args:                                      # plusieurs séries à la suite, dans un seul Blender : <série> + <série> + ...
    import runpy
    tete, serie = sys.argv[:sys.argv.index("--") + 1], []
    for x in args + ["+"]:
        if x != "+":
            serie.append(x)
            continue
        sys.argv = tete + serie
        try:
            runpy.run_path(os.path.abspath(__file__))
        except Exception as e:
            print("ERROR", serie[:4], repr(e))
        serie = []
    args = []
    os._exit(0)
SCENE, SORTIE, VUE = args[0], args[1], args[2]
TEMPS = [float(x) for x in args[3].split(",")] if len(args) > 3 and args[3][0].isdigit() else None
PAS = float(args[3][4:]) if len(args) > 3 and args[3].startswith("pas=") else None
LARG = int(args[4]) if len(args) > 4 else 960
DECOR = args[5] if len(args) > 5 else "clair"
ADVERSAIRES = len(args) > 6 and args[6] == "adversaires"
NUIT = DECOR == "nuit"
d = json.load(open(SCENE, encoding="utf-8"))
A = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
Ai = A.inverted()
SC = bpy.context.scene
for o in list(SC.objects):
    bpy.data.objects.remove(o, do_unlink=True)


def P(v):
    return A @ Vector(v)


def mat44(cf):
    x, y, z, *r = cf
    return Matrix(((r[0], r[1], r[2], x), (r[3], r[4], r[5], y), (r[6], r[7], r[8], z), (0, 0, 0, 1)))


# ---- les objets : le vrai FBX, chaque maille dans le repère du jeu, centrée, ramenée à une boîte de 1
bpy.ops.import_scene.fbx(filepath=os.path.join(MON, "SheriffWingbeat_Effets.fbx"))
bpy.context.view_layer.update()
MAILLES = {}
for o in list(SC.objects):
    if o.type == "MESH" and not o.name.startswith("Marqueur"):
        me = o.data.copy()
        me.transform(o.matrix_world)
        me.transform(Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
        v = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        mi, ma = v.min(0), v.max(0)
        me.transform(Matrix.Diagonal((*(1 / np.maximum(ma - mi, 1e-4)), 1)) @ Matrix.Translation(-Vector((mi + ma) / 2)))
        MAILLES[o.name] = me
sac = {}                                             # (pour croquis.py, le dessin rapide sans Blender)
for k_, me in MAILLES.items():
    me.calc_loop_triangles()
    tri, loop = np.empty(len(me.loop_triangles) * 3, int), np.empty(len(me.loop_triangles) * 3, int)
    me.loop_triangles.foreach_get("vertices", tri)
    me.loop_triangles.foreach_get("loops", loop)
    co_, cl = np.empty(len(me.vertices) * 3), np.ones(len(me.loops) * 4)
    me.vertices.foreach_get("co", co_)
    at = me.color_attributes[0]
    cl = np.empty(len(at.data) * 4)
    at.data.foreach_get("color", cl)
    cl = cl.reshape(-1, 4)[:, :3]
    sac[k_ + "|p"] = co_.reshape(-1, 3)[tri].reshape(-1, 3, 3)
    sac[k_ + "|c"] = cl[loop if at.domain == "CORNER" else tri].reshape(-1, 3, 3)
np.savez_compressed(os.path.join(SORTIE, "mailles.npz"), **sac)
for o in list(SC.objects):
    bpy.data.objects.remove(o, do_unlink=True)
b = bmesh.new()
bmesh.ops.create_cube(b, size=1)
CUBE = bpy.data.meshes.new("cube")
b.to_mesh(CUBE)
COUT = os.path.join(MON, "..", "..", "..", "couteaux", "finishers", "monarch")
b = bmesh.new()
bmesh.ops.create_cone(b, cap_ends=True, segments=24, radius1=.5, radius2=.5, depth=1)
CYL = bpy.data.meshes.new("cyl")
b.to_mesh(CYL)
CYL.transform(Matrix.Rotation(math.pi / 2, 4, "Y"))
IMGS = {"eclat": bpy.data.images.load(os.path.join(MON, "SW_Eclat.png")), "ecaille": bpy.data.images.load(os.path.join(COUT, "MN_Ecaille.png"))}
L_ = bpy.data.images.new("lueur", 128, 128, alpha=True)   # (la lueur du jeu : un rond doux)
g_ = (np.arange(128) + .5) / 64 - 1
r_ = np.sqrt(g_[:, None] ** 2 + g_[None] ** 2)
q_ = np.ones((128, 128, 4), np.float32)
q_[..., 3] = np.clip(1 - r_, 0, 1) ** 2
L_.pixels.foreach_set(q_.ravel())
IMGS["lueur"] = L_


def poser(me, M, m, ombre=True):
    me2 = me.copy()
    me2.materials.clear()
    me2.materials.append(m)
    o = bpy.data.objects.new("o", me2)
    o.matrix_world = M
    o.visible_shadow = ombre
    SC.collection.objects.link(o)
    return o


def boite(c, taille, m, ombre=True):
    return poser(CUBE, A @ Matrix.Translation(c) @ Matrix.Diagonal((*taille, 1)) @ Ai, m, ombre)


def carre(c, x, y, m, n=-1):
    """un carré texturé de centre c, demi-côtés x et y (vecteurs) ; n : la case d'une planche 4 x 4"""
    me = bpy.data.meshes.new("q")
    me.from_pydata([tuple(c - x - y), tuple(c + x - y), tuple(c + x + y), tuple(c - x + y)], [], [(0, 1, 2, 3)])
    u = me.uv_layers.new(name="UV")
    for l, uv in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))):
        u.data[l].uv = uv if n < 0 else ((n % 4 + uv[0]) / 4, (3 - n // 4 + uv[1]) / 4)
    return poser(me, Matrix(), m, False)


# ---- le décor
MSOL, MMUR = R.lieu(SC, DECOR)
nus = [b["nom"] for b in d["boites"]] == ["sol"]
for b in d["boites"]:
    mi, ma = Vector(b["min"]), Vector(b["max"])
    m = MSOL if b["nom"] == "sol" else MMUR
    if VUE == "cote" and any(x in b["nom"] for x in ("gauche", "droite", "plafond", "écran", "caisse")):
        m = R.materiau(R.DECORS[DECOR][1], .22)
    boite((mi + ma) / 2, ma - mi, m, "plafond" not in b["nom"])
if nus:                                              # (en plein air : un mur au loin, comme sur les captures)
    boite(Vector((0, 6, -21)), (120, 12, 2), MMUR)
    boite(Vector((-34, 6, 0)), (2, 12, 120), MMUR)
if ADVERSAIRES:
    peau, bas = [x / 255 for x in (234, 184, 146)], [x / 255 for x in (58, 62, 78)]
    voie = Matrix.Translation(Vector((0, 0, 0)))
    for s, recul, haut in ((-3.2, 5, (.78, .26, .22)), (4.6, 10, (.24, .56, .30))):
        c = voie @ Vector((s, 0, -recul))
        for (dx, y, l, h), t in (((0, 3.0, 2, 1.8), haut), ((0, 4.6, 1.2, 1.2), peau), ((-.5, 1.05, .95, 2.1), bas), ((.5, 1.05, .95, 2.1), bas), ((-1.5, 3.0, .9, 1.9), peau), ((1.5, 3.0, .9, 1.9), peau)):
            boite(Vector((c.x + dx, y, c.z)), (l, h, 1), R.materiau(t))
cam = bpy.data.cameras.new("c")
co = bpy.data.objects.new("c", cam)
SC.collection.objects.link(co)
SC.camera = co
cam.sensor_fit = "VERTICAL"
haut0 = min(p["cf"][1] for p in d["images"][0]["pieces"])
oeil = Vector(d["camera"])
if VUE in ("pres", "loin", "zoom"):
    vise, fov = Vector((0, max(haut0, 0) + 3.4, 0)), 80
    if VUE == "zoom":
        fov = 2 * math.degrees(math.atan(4.3 / (oeil - vise).length))
        vise = vise + Vector((0, .3, 0))
else:
    vise, fov = Vector((0, max(haut0, 0) + 3.4, 0)), 50
cam.angle = math.radians(fov)
co.matrix_world = Matrix.Translation(P(oeil)) @ (P(vise) - P(oeil)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
CAM = P(oeil)
SC.render.engine = "BLENDER_EEVEE"
SC.view_settings.view_transform = "Standard"
SC.eevee.taa_render_samples = 24
SC.render.resolution_x, SC.render.resolution_y = LARG, LARG * 9 // 16
if VUE == "loin":                                 # l'image d'un écran 1080p, dont on garde le centre (640 x 360)
    SC.render.resolution_x, SC.render.resolution_y = 1920, 1080
    SC.render.use_border, SC.render.use_crop_to_border = True, True
    SC.render.border_min_x, SC.render.border_max_x, SC.render.border_min_y, SC.render.border_max_y = 1 / 3, 2 / 3, 1 / 3, 2 / 3
JOUR = .45 if NUIT else 1.0

for im in d["images"]:
    t = im["t"]
    if TEMPS and not any(abs(t - x) < .0084 for x in TEMPS) or PAS and abs(t / PAS - round(t / PAS)) > .0084 / PAS:
        continue
    nom = "%s_%s%s_%03d" % (os.path.splitext(os.path.basename(SCENE))[0], VUE, ("" if DECOR == "clair" else "_" + DECOR) + ("_adv" if ADVERSAIRES else ""), round(t * 100))
    if os.path.exists(os.path.join(SORTIE, nom + ".png")):
        continue
    objs = []
    voile = im.get("voile")
    kv = 1 - voile["tr"] if voile else 0
    for p in im["pieces"]:
        M = A @ mat44(p["cf"])
        if p["nom"] in MAILLES:
            objs.append(poser(MAILLES[p["nom"]], M @ Matrix.Diagonal((*p["taille"], 1)), R.materiau(p["c"], 1 - p["tr"], p["neon"], True), p["tr"] < .5))
        elif p["nom"] == "Part":                     # (la fente : un cylindre, axe X)
            objs.append(poser(CYL, M @ Matrix.Diagonal((*p["taille"], 1)), R.materiau(p["c"], 1 - p["tr"], p["neon"]), False))
        else:
            c = [a + (b - a) * kv for a, b in zip(p["c"], voile["c"])] if voile else p["c"]
            if voile and p["tr"] > .02:
                c = voile["c"]
            objs.append(poser(CUBE, M @ Matrix.Diagonal((*[x * .985 for x in p["taille"]], 1)) @ Ai, R.materiau(c, 1 - p["tr"], False, lueur=kv * .45), False))
            if p["nom"] == "Head":                # un visage simple, pour lire où elle regarde
                for x, y, sx, sy in ((-.2, .1, .1, .2), (.2, .1, .1, .2), (0, -.24, .34, .07)):
                    objs.append(poser(CUBE, M @ Matrix.Translation((x, y, -.60)) @ Matrix.Diagonal((sx, sy, .02, 1)) @ Ai, R.materiau((.10, .09, .09), 1 - p["tr"]), False))
    for l in im["trainees"]:
        for u, w in zip(l, l[1:]):
            a1, b1, a2, b2 = P(u["a"]), P(u["b"]), P(w["a"]), P(w["b"])
            me = bpy.data.meshes.new("t")
            me.from_pydata([tuple(x) for x in (a1, b1, b2, a2)], [], [(0, 1, 2, 3)])
            objs.append(poser(me, Matrix(), R.materiau(w["c"], max(1 - (u["tr"] + w["tr"]) / 2, .01), False, lueur=.8, dos=True), False))
            bpy.data.meshes.remove(me)
    for q in im["particules"]:
        if q["tr"] > .99 or q["s"] < .01:
            continue
        c = P(q["p"])
        z = (CAM - c).normalized()
        x = Vector((0, 0, 1)).cross(z).normalized()
        y = z.cross(x)
        c = c + z * q["z"]
        a = math.radians(q["rot"])
        x, y = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
        h = q["s"] / 2
        objs.append(carre(c, x * h, y * h, R.materiau([v * (JOUR if q["em"] < .3 else 1) for v in q["c"]], 1 - q["tr"], True, image=IMGS[q["im"]], dos=True, eclaire=1 + .5 * q["em"]), q["n"]))
    if im["lumiere"] > .01:
        l = bpy.data.lights.new("l", "POINT")
        l.color, l.energy = R.lin((235 / 255, 166 / 255, 84 / 255)), 90 * im["lumiere"]
        lo = bpy.data.objects.new("l", l)
        lo.location = P(im["lumPos"])
        SC.collection.objects.link(lo)
        objs.append(lo)
    R.finir(SC, os.path.join(SORTIE, nom + ".png"), ("%.2f s" % t).replace(".", ","), 1920 if VUE == "loin" else None)
    for o in objs:
        da = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if isinstance(da, bpy.types.Mesh):
            bpy.data.meshes.remove(da)
        else:
            bpy.data.lights.remove(da)
    for m in [m for m in bpy.data.materials if m.users == 0]:
        bpy.data.materials.remove(m)
print("FINI")
