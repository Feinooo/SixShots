# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff BIG CATCH : les planches, vues par la caméra du jeu (EEVEE). Blender en arrière-plan :
   bash blender/bundles/lancer_blender.sh <ce fichier> -- <dossier de travail (modele/ : FBX et cartes, js/)> <dossier des planches> [noms] [vrai=1] [ech=2] [col=6] [fond=clair|sombre]
Le contour noir est celui du jeu (Highlight) ; les particules sont posées par-dessus avec les vraies images ; « vrai » : pixels du 1080p, sans réduction.
Modèle : copie du FBX et des cartes du jour (la peinture n'est pas finie). (Repris du banc du LAST TRAIN.)"""
import json, math, os, sys
sys.dont_write_bytecode = True
import bpy
import numpy as np
from mathutils import Matrix
A = sys.argv[sys.argv.index("--") + 1:]
T, SORTIE = A[0], A[1]; opt = dict(a.split("=") for a in A[2:] if "=" in a); noms = [a for a in A[2:] if "=" not in a]
ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.normpath(os.path.join(ICI, "..", "..", "..", "..", ".."))
ECH, COL, VRAI = int(opt.get("ech", 2)), int(opt.get("col", 6)), "vrai" in opt
S = 2.3 / .263
G = "docs/bundles/finishers/gulp/"
TEX = {"SB_Gerbe": "docs/bundles/gestes/bigcatch/SB_Gerbe.png", "SB_Goutte": G + "SB_Goutte.png", "SB_Bulle": G + "SB_Bulle.png", "SB_Cercle": G + "SB_Cercle.png",
       "113374688455200": "blender/dawnlotus/textures/DL_Lueur.png", "80535389390886": "blender/dawnlotus/textures/DL_Onde.png"}
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try: sc.render.engine = e; break
    except TypeError: pass
try: sc.eevee.taa_render_samples = 24
except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
lin = lambda c: tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
B2T = Matrix(((-S, 0, 0, 0), (0, 0, S, .014 * S), (0, S, 0, -.028 * S), (0, 0, 0, 1)))       # Blender (m) -> repère de l'outil (studs)
def noeud(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
def emis(nom):
    m = bpy.data.materials.new(nom); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    o, e = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeEmission"); l.new(e.outputs[0], o.inputs[0]); return m, e
MAT = bpy.data.materials.new("peinture"); MAT.use_nodes = True
def cartes():
    n, l = MAT.node_tree.nodes, MAT.node_tree.links; b = noeud(MAT)
    for suf, prise in (("Couleur", "Base Color"), ("Metal", "Metallic"), ("Rugosite", "Roughness"), ("Normale", None)):
        t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(T, "modele", "BigCatch_%s.png" % suf)); t.image.colorspace_settings.name = "sRGB" if suf == "Couleur" else "Non-Color"
        if prise: l.new(t.outputs[0], b.inputs[prise])
        else: q = n.new("ShaderNodeNormalMap"); l.new(t.outputs[0], q.inputs["Color"]); l.new(q.outputs[0], b.inputs["Normal"])
cartes()
OBJ = {}
bpy.ops.import_scene.fbx(filepath=os.path.join(T, "modele", "Sheriff_BigCatch.fbx")); bpy.context.view_layer.update()
for o in list(bpy.data.objects):
    if o.type != "MESH" or o.name.startswith("Marqueur"): continue
    mw = o.matrix_world.copy(); o.parent = None; o.data.transform(mw); o.data.transform(B2T); o.data.update(); OBJ[o.name.split(".")[0]] = o
    o.data.materials.clear(); o.data.materials.append(MAT); o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
for o in list(bpy.data.objects):
    if o not in OBJ.values(): bpy.data.objects.remove(o)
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
w = bpy.data.worlds.new("w"); w.use_nodes = True; sc.world = w; nw, lw = w.node_tree.nodes, w.node_tree.links; bg = next(q for q in nw if q.type == "BACKGROUND"); sombre = opt.get("fond") == "sombre"
tc, sx, ra = nw.new("ShaderNodeTexCoord"), nw.new("ShaderNodeSeparateXYZ"), nw.new("ShaderNodeValToRGB"); lw.new(tc.outputs["Generated"], sx.inputs[0]); mr = nw.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1
lw.new(sx.outputs[1], mr.inputs[0]); lw.new(mr.outputs[0], ra.inputs[0]); lw.new(ra.outputs[0], bg.inputs[0])
ra.color_ramp.elements[0].position, ra.color_ramp.elements[0].color = .30, (.05, .05, .07, 1) if sombre else (.30, .25, .19, 1)
ra.color_ramp.elements[1].position, ra.color_ramp.elements[1].color = .72, (.22, .26, .36, 1) if sombre else (.62, .78, 1.0, 1)
bg.inputs[1].default_value = 1.1
so = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); so.data.energy = 1.6 if sombre else 3.4; sc.collection.objects.link(so)
from mathutils import Vector
so.rotation_mode = "QUATERNION"; so.rotation_quaternion = Vector((-.45, -.95, -.35)).normalized().to_track_quat("-Z", "Y")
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
def dilater(a, r):
    o = a.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + 1: o = np.maximum(o, np.roll(np.roll(a, dy, 0), dx, 1))
    return o
CH = {"0": "757557", "1": "262227", "2": "717747", "3": "717717", "4": "557711", "5": "747717", "6": "747757", "7": "711222", "8": "757757", "9": "757717", ".": "000002", "-": "000700"}
def ecrit(a, x, y, s, coul=(0, 0, 0), k=3):
    for ch in s:
        g = CH.get(ch)
        if g:
            for j, l in enumerate(g):
                for i in range(3):
                    if int(l) >> (2 - i) & 1: a[y + j * k:y + (j + 1) * k, x + i * k:x + (i + 1) * k, :3] = coul
        x += 4 * k
def image(im, c):
    f = im["fov"]; cd.angle = math.radians(f); foc = 540 / math.tan(math.radians(f / 2))
    for nom, o in OBJ.items():
        o.matrix_world = M4(im["pieces"][nom])
        if nom.startswith("Barillet_Cartouche_"): o.hide_render = im["cart"][int(nom[-1]) - 1] > .5
    BRAS.matrix_world = M4(im["bras"])
    a = rendre(c); al = a[..., 3]
    masque = al
    h_, w_ = al.shape; x0, y0 = c[0], c[1]
    yy = (np.arange(h_) + y0) / 1080; F = np.empty((h_, w_, 3), np.float32)
    hau, bas = ((.10, .12, .17), (.20, .20, .24)) if sombre else ((.55, .68, .84), (.72, .68, .60)); u = np.clip((yy - .45) / .12, 0, 1)[:, None]; F[:] = (np.array(hau) * (1 - u) + np.array(bas) * u)[:, None, :]
    cont = np.clip(dilater(masque, 2) - masque, 0, 1)[..., None]; F = F * (1 - cont)
    R = a[..., :3]; al = a[..., 3:4]; F = F * (1 - al) + R * al if True else F
    for p in im["part"]:                               # les particules : images du jeu, face à la caméra (le rond : dans son plan)
        X, Y, Z = p["pos"]
        if Z > -.1: continue
        cx, cy, r = 960 + X / -Z * foc - x0, 540 - Y / -Z * foc - y0, p["taille"] / 2 / -Z * foc; t = texture(p["tex"]); n_ = t.shape[0]; m = 1.5
        X0, X1, Y0, Y1 = max(0, int(cx - r * m)), min(w_, int(cx + r * m) + 2), max(0, int(cy - r * m)), min(h_, int(cy + r * m) + 2)
        if X1 <= X0 or Y1 <= Y0 or r < .3: continue
        U, V = np.meshgrid(np.arange(X0, X1) + .5 - cx, np.arange(Y0, Y1) + .5 - cy)
        if p["perp"]:                                  # plan perpendiculaire à la vitesse : on inverse la projection de ses deux axes
            d = np.array(p["perp"]); e1 = np.cross(d, (0, 0, 1)); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1); J = np.array([[e1[0], e2[0]], [-e1[1], -e2[1]]])
            if abs(np.linalg.det(J)) < .03: continue
            K = np.linalg.inv(J); U, V = K[0, 0] * U + K[0, 1] * V, K[1, 0] * U + K[1, 1] * V
        ca, sa = math.cos(p["rot"]), math.sin(p["rot"]); U, V = (U * ca + V * sa) / (2 * r) + .5, (-U * sa + V * ca) / (2 * r) + .5; ok = (U >= 0) & (U < 1) & (V >= 0) & (V < 1)
        q = t[np.clip((V * n_).astype(int), 0, n_ - 1), np.clip((U * n_).astype(int), 0, n_ - 1)]; av_ = (q[..., 3] * ok * p["alpha"])[..., None]
        F[Y0:Y1, X0:X1] = F[Y0:Y1, X0:X1] * (1 - av_ * (1 - p["le"])) + q[..., :3] * np.array(p["coul"], np.float32) * av_
    for dx, dy in [(i, 0) for i in range(-9, 10)] + [(0, i) for i in range(-9, 10)]:      # le réticule
        for k in (0, 1):
            X, Y = 960 + dx + (k if dy else 0) - x0, 540 + dy + (k if dx else 0) - y0
            if abs(dx) + abs(dy) > 3 and 0 <= X < w_ and 0 <= Y < h_: F[Y, X] = (1, 1, 1) if sombre else (.95, .1, .1)
    return F
for nom in noms or sorted(f[:-5] for f in os.listdir(os.path.join(T, "js")) if f.endswith(".json")):
    d = json.load(open(os.path.join(T, "js", nom + ".json"))); L = []
    for im in d["images"]:
        F = image(im, d["cadre"])
        if not VRAI:
            k = ECH; h_, w_ = (F.shape[0] // k) * k, (F.shape[1] // k) * k; F = F[:h_, :w_].reshape(h_ // k, k, w_ // k, k, 3).mean((1, 3))
        ecrit(F, 6, 6, "%.2f" % im["t"]); L.append(F)
    c = min(COL, len(L)); h_, w_ = L[0].shape[:2]; P = np.ones(((h_ + 4) * math.ceil(len(L) / c), (w_ + 4) * c, 3), np.float32)
    for i, F in enumerate(L): y, x = divmod(i, c); P[y * (h_ + 4):y * (h_ + 4) + h_, x * (w_ + 4):x * (w_ + 4) + w_] = F
    ecrire(P, os.path.join(SORTIE, nom + opt.get("suf", "") + ".png"))
if os.path.exists(TMP): os.remove(TMP)
if "chocs" in opt:
    sys.path.insert(0, ICI); import chocs; chocs.run(T)
