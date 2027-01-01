# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff LAST TRAIN : les planches, vues par la caméra du jeu (EEVEE). Blender en arrière-plan :
   bash blender/bundles/lancer_blender.sh <ce fichier> -- <dossier de travail (geo.blend, js/)> <dossier des planches> [noms] [vrai=1] [ech=2] [col=6] [fond=clair|sombre]
Le contour noir est celui du jeu (Highlight) ; les particules sont posées par-dessus avec les vraies images ; « vrai » : pixels du 1080p, sans réduction.
Modèle en couleurs unies (la peinture n'était pas finie)."""
import json, math, os, sys
sys.dont_write_bytecode = True
import bpy
import numpy as np
from mathutils import Matrix
A = sys.argv[sys.argv.index("--") + 1:]
T, SORTIE = A[0], A[1]; opt = dict(a.split("=") for a in A[2:] if "=" in a); noms = [a for a in A[2:] if "=" not in a]
ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.normpath(os.path.join(ICI, "..", "..", "..", "..", ".."))
ECH, COL, VRAI = int(opt.get("ech", 2)), int(opt.get("col", 6)), "vrai" in opt
S = 2.3 / .27418
sys.path.insert(0, ICI)
from calques import TEX, composer, ecrit, fond, mosaique
bpy.ops.wm.open_mainfile(filepath=os.path.join(T, "geo.blend"))
sc = bpy.context.scene
for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try: sc.render.engine = e; break
    except TypeError: pass
try: sc.eevee.taa_render_samples = 16
except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
lin = lambda c: tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
B2T = Matrix(((-S, 0, 0, 0), (0, 0, S, .014 * S), (0, S, 0, -.028 * S), (0, 0, 0, 1)))       # Blender (m) -> repère de l'outil (studs)
def noeud(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
def emis(nom):
    m = bpy.data.materials.new(nom); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    o, e = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeEmission"); l.new(e.outputs[0], o.inputs[0]); return m, e
FEU, feu = emis("foyer")
OBJ = {}
for o in list(bpy.data.objects):
    if o.name.startswith("Marqueur"): bpy.data.objects.remove(o); continue
    o.data.transform(B2T); o.data.update(); OBJ[o.name] = o
    if o.name.startswith("Lueur_Foyer"): o.data.materials.clear(); o.data.materials.append(FEU); o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
# le bras du jeu (même pose que rendu_jeu de commun_basique)
av = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(RAC, "blender", "Bras.fbx")); n = {o.name.split(".")[0]: o for o in bpy.data.objects if o not in av}
p = lambda k: n[k].matrix_world.translation.copy()
m0, c0, h0 = p("Marqueur_Main"), p("Marqueur_Coude"), p(next(k for k in n if k.startswith("Marqueur_Haut")))
z = (c0 - m0).normalized(); y = h0 - m0; y = (y - z * y.dot(z)).normalized(); x = y.cross(z).normalized()
rep = Matrix(((x.x, y.x, z.x, m0.x), (x.y, y.y, z.y, m0.y), (x.z, y.z, z.z, m0.z), (0, 0, 0, 1))); e = 4.8 / (c0 - m0).length
BRAS = n["Peau_Bras"]; BRAS.parent = None; mw = BRAS.matrix_world.copy(); BRAS.data.transform(rep.inverted() @ mw); BRAS.data.transform(Matrix.Diagonal((e * .6, e * .6, e, 1)))
mp = bpy.data.materials.new("peau"); mp.use_nodes = True; noeud(mp).inputs["Base Color"].default_value = (.42, .24, .15, 1); noeud(mp).inputs["Roughness"].default_value = .8
BRAS.data.materials.clear(); BRAS.data.materials.append(mp)
for o in n.values():
    if o is not BRAS: bpy.data.objects.remove(o)
# caméra, lumières : le haut du monde est +Y
cd = bpy.data.cameras.new("c"); cd.sensor_fit = "VERTICAL"; cd.clip_start = .05; cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
w = bpy.data.worlds.new("w"); w.use_nodes = True; sc.world = w; bg = next(q for q in w.node_tree.nodes if q.type == "BACKGROUND"); sombre = opt.get("fond") == "sombre"
bg.inputs[0].default_value = (.16, .18, .24, 1) if sombre else (.50, .62, .82, 1); bg.inputs[1].default_value = .9
so = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); so.data.energy = 1.6 if sombre else 3.4; sc.collection.objects.link(so)
from mathutils import Vector
so.rotation_mode = "QUATERNION"; so.rotation_quaternion = Vector((-.45, -.95, -.35)).normalized().to_track_quat("-Z", "Y")
pl = bpy.data.objects.new("p", bpy.data.lights.new("p", "POINT")); pl.data.color = lin((1, .45, .12)); pl.data.shadow_soft_size = .1; sc.collection.objects.link(pl)
RAILS = {}
def rail(nom, t, c):
    if nom not in RAILS:
        me = bpy.data.meshes.new(nom); v = [(i, j, k) for i in (-.5, .5) for j in (-.5, .5) for k in (-.5, .5)]
        me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); o = bpy.data.objects.new(nom, me); sc.collection.objects.link(o)
        m, em = emis(nom); me.materials.append(m); n_ = m.node_tree.nodes; tr, mi = n_.new("ShaderNodeBsdfTransparent"), n_.new("ShaderNodeMixShader"); so_ = next(q for q in n_ if q.type == "OUTPUT_MATERIAL")
        m.node_tree.links.new(tr.outputs[0], mi.inputs[1]); m.node_tree.links.new(em.outputs[0], mi.inputs[2]); m.node_tree.links.new(mi.outputs[0], so_.inputs[0])
        try: m.surface_render_method = "BLENDED"
        except Exception: pass
        RAILS[nom] = (o, em, mi)
    return RAILS[nom]
def lire(c):
    i = bpy.data.images.load(c, check_existing=False); w_, h_ = i.size; i.colorspace_settings.name = "Non-Color"; a = np.empty(w_ * h_ * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h_, w_, 4)[::-1].copy()
def ecrire(a, c):
    h_, w_ = a.shape[:2]; a = np.dstack([np.clip(a[..., :3], 0, 1), np.ones((h_, w_), np.float32)]); i = bpy.data.images.new("e", w_, h_); i.colorspace_settings.name = "Non-Color"; i.pixels.foreach_set(a[::-1].astype(np.float32).ravel()); i.filepath_raw, i.file_format = c, "PNG"; i.save(); bpy.data.images.remove(i); print("IMAGE", c, flush=True)
IMG = {}
def texture(t):
    k = t.split("//")[-1]
    if k not in IMG: IMG[k] = lire(os.path.join(RAC, TEX[k]))
    return IMG[k]
M4 = lambda q: Matrix((q[0:4], q[4:8], q[8:12], (0, 0, 0, 1)))
TMP = os.path.join(T, "_r_%d.png" % os.getpid())
def rendre(c):
    x0, y0, x1, y1 = c; r = sc.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1920, x1 / 1920, 1 - y1 / 1080, 1 - y0 / 1080
    r.filepath = TMP; bpy.ops.render.render(write_still=True); return lire(TMP)
def image(im, c):
    f = im["fov"]; cd.angle = math.radians(f); foc = 540 / math.tan(math.radians(f / 2))
    for nom, o in OBJ.items():
        o.matrix_world = M4(im["pieces"][nom])
        if nom.startswith("Barillet_Cartouche_"): o.hide_render = im["cart"][int(nom[-1]) - 1] > .5
    BRAS.matrix_world = M4(im["bras"])
    feu.inputs[0].default_value = (*lin(im["foyer"]), 1)
    pl.location = (M4(im["pieces"]["Corps_Carcasse"]) @ B2T) @ Vector((0, .045, .054)); pl.data.energy = im["lum"] * 9
    vus = {k[1:]: v for k, v in im["pieces"].items() if k[0] == "+"}
    for o, *_ in RAILS.values(): o.hide_render = True
    a = rendre(c); al = a[..., 3]
    if vus:
        masque = al
        for k, v in vus.items():
            o, em, mi = rail(k, 0, 0); o.hide_render = False; g, q = v[0], v[1:]
            o.matrix_world = M4(g) @ Matrix.Diagonal((*q[:3], 1)); em.inputs[0].default_value = (*lin(q[3:6]), 1); mi.inputs[0].default_value = 1 - q[6]
        a = rendre(c)
    else: masque = al
    return composer(fond(c, sombre), a[..., :3], a[..., 3], masque, im, c, texture, sombre)
def planche(nom):
    if nom == "series":                                # les six états de la série, au repos, aux vrais pixels du 1080p
        D = [json.load(open(os.path.join(T, "js", "repos_%d.json" % k))) for k in range(6)]; L = [(d["images"][0], (900, 480, 1300, 900)) for d in D]; k, col = 1, 6
    else: d = json.load(open(os.path.join(T, "js", nom + ".json"))); L = [(im, d["cadre"]) for im in d["images"]]; k, col = 1 if VRAI else ECH, COL
    P = []
    for i, (im, c) in enumerate(L):
        F = image(im, c); h_, w_ = (F.shape[0] // k) * k, (F.shape[1] // k) * k; F = F[:h_, :w_].reshape(h_ // k, k, w_ // k, k, 3).mean((1, 3)) if k > 1 else F
        ecrit(F, 6, 6, str(i) if nom == "series" else "%.2f" % im["t"]); P.append(F)
    ecrire(mosaique(P, col), os.path.join(SORTIE, nom + opt.get("suf", "") + ".png"))
import traceback
TOUT = ["series", "inspection", "kill_5", "sortie", "recharge", "tir_hanche", "tir_visee", "attente_soupape", "attente_gare", "kill_1", "kill_2", "kill_3", "kill_4", "mort"]
for nom in noms or TOUT:
    try: planche(nom)
    except Exception: traceback.print_exc(); sys.stdout.flush()
if os.path.exists(TMP): os.remove(TMP)
if "chocs" in opt:
    import chocs; chocs.run(T)
