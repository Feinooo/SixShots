# -*- coding: utf-8 -*-
"""Rendus de contrôle MOSQUITO : toujours depuis le FBX livré (ce que Roblox recevra), posé d'après pose_reine.json.
blender -b --factory-startup -P rendre_effets.py -- [noms séparés par des virgules | tout] [échantillons] [sous-dossier] [échelle en %]"""
import bpy
import json
import math
import os
import random
import sys
from mathutils import Vector, Matrix

D = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
QUOI = args[0].split(",") if args else ["tout"]
ECH = int(args[1]) if len(args) > 1 else 64
REN = os.path.normpath(os.path.join(D, "rendus", args[2] if len(args) > 2 else ""))
PCT = int(args[3]) if len(args) > 3 else 100
os.makedirs(REN, exist_ok=True)
ID, Tr = Matrix.Identity(4), Matrix.Translation
R = lambda a, ax: Matrix.Rotation(math.radians(a), 4, ax)
SC = bpy.context.scene
for o in list(SC.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(D, "Mosquito_Effets.fbx"))
bpy.context.view_layer.update()
OBJ = {}
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    o.data.transform(o.matrix_world)
    o.parent = None
    o.matrix_world = ID
    o.hide_render = True
    OBJ[o.name] = o
MARQ = {n: sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices) for n, o in OBJ.items() if n.startswith("Marqueur_")}
POSE = json.load(open(os.path.join(D, "pose_reine.json"), encoding="utf-8"))
ATTR = OBJ["Reine_Corps"].data.color_attributes[0].name


def srgb(c):
    return tuple((v / 255 / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in c) + (1.0,)


def noeud(m, typ):
    return next(n for n in m.node_tree.nodes if n.type == typ)


def materiau(nom, c=None, rugo=.35, alpha=1.0, lueur=0.0):
    """Couleur de sommet (c = None) ou unie ; alpha < 1 = pièce translucide du jeu ; lueur = part de lumière propre."""
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b, L = noeud(m, "BSDF_PRINCIPLED"), m.node_tree.links
    b.inputs["Roughness"].default_value = rugo
    if c is None:
        a = m.node_tree.nodes.new("ShaderNodeVertexColor")
        a.layer_name = ATTR
        L.new(a.outputs["Color"], b.inputs["Base Color"])
        L.new(a.outputs["Color"], b.inputs["Emission Color"])
    else:
        b.inputs["Base Color"].default_value = srgb(c)
        b.inputs["Emission Color"].default_value = srgb(c)
    b.inputs["Emission Strength"].default_value = lueur
    b.inputs["Alpha"].default_value = alpha
    return m


def neon(nom, c, force=1.0, sommet=False):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    T = m.node_tree
    T.nodes.clear()
    e, s = T.nodes.new("ShaderNodeEmission"), T.nodes.new("ShaderNodeOutputMaterial")
    e.inputs[0].default_value, e.inputs[1].default_value = srgb(c), force
    if sommet:
        a, x = T.nodes.new("ShaderNodeVertexColor"), T.nodes.new("ShaderNodeVectorMath")
        a.layer_name, x.operation = ATTR, "MULTIPLY"
        x.inputs[1].default_value = srgb(c)[:3]
        T.links.new(a.outputs["Color"], x.inputs[0])
        T.links.new(x.outputs[0], e.inputs[0])
    T.links.new(e.outputs[0], s.inputs[0])
    return m


M_LAQ = materiau("R_Laque", rugo=.28)
M_MEM = materiau("R_Membrane", rugo=.25, alpha=.52, lueur=.12)
M_NER = materiau("R_Nervure", rugo=.4, lueur=.25)
M_VENTRE = neon("R_Ventre", (255, 40, 62), 1.35)
M_VENTRE2 = neon("R_Ventre2", (196, 60, 255), 1.35)
M_YEUX = neon("R_Yeux", (255, 44, 66), 1.5)
M_AIG = neon("R_Aiguille", (255, 150, 150), 2.2)
M_NOIR = neon("R_Ombre", (12, 10, 14), 1.0)
M_MAN = materiau("R_Mannequin", (74, 104, 150), .6)
M_LAQUE_VIC = materiau("R_Victime", (30, 26, 38), .25)
M_ESS = materiau("R_Essaim", rugo=.4, lueur=.9)
M_AESS = materiau("R_AileEssaim", rugo=.4, alpha=.55, lueur=.5)
M_NEON_S = neon("R_NeonSommet", (255, 60, 80), 1.6, True)
TEMP = []


def mat_de(n):
    return (M_AESS if n.startswith("Moustique_Aile") else M_ESS if n.startswith("Moustique") else M_YEUX if n == "Lueur_Yeux" else M_AIG if n == "Lueur_Aiguille" else
            M_VENTRE if n.startswith("Lueur") else M_MEM if "Membrane" in n else M_NER if "Nervure_" in n else M_NEON_S if n in ("Nervures_Corps", "Perle") else M_LAQ)


for n, o in OBJ.items():
    o.data.materials.clear()
    o.data.materials.append(mat_de(n))


def nettoyer():
    for o in TEMP:
        bpy.data.objects.remove(o, do_unlink=True)
    TEMP.clear()


CLAIR = dict(ciel=(.60, .68, .82), force=.8, soleil=3.0, sol=(188, 186, 184))
SOMBRE = dict(ciel=(.10, .11, .19), force=.9, soleil=1.5, sol=(70, 68, 82), chaud=(.80, .86, 1.0))


def scene(ciel=(.60, .68, .82), force=.8, soleil=3.0, angle=(50, -10, 32), sol=(188, 186, 184), taille=300, z=0.0, chaud=(1, .95, .88)):
    nettoyer()
    w = bpy.data.worlds.new("R_Monde")
    w.use_nodes = True
    f = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    f.inputs[0].default_value, f.inputs[1].default_value = (*ciel, 1), force
    SC.world = w
    d = bpy.data.lights.new("R_Soleil", "SUN")
    d.energy, d.angle, d.color = soleil, math.radians(3), chaud
    s = bpy.data.objects.new("R_Soleil", d)
    SC.collection.objects.link(s)
    s.rotation_euler = [math.radians(a) for a in angle]
    TEMP.append(s)
    if sol:
        me = bpy.data.meshes.new("R_Sol")
        t = taille
        me.from_pydata([(-t, -t, z), (t, -t, z), (t, t, z), (-t, t, z)], [], [(0, 1, 2, 3)])
        me.materials.append(materiau("R_Sol", sol, .8))
        o = bpy.data.objects.new("R_Sol", me)
        SC.collection.objects.link(o)
        TEMP.append(o)


def pose(nom, M=ID, mat=None):
    o = bpy.data.objects.new(nom + "_c", OBJ[nom].data)
    SC.collection.objects.link(o)
    o.matrix_world = M
    if mat:
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = mat
    TEMP.append(o)
    return o


def mannequin(M=ID, H=6.0, mat=None):
    """Personnage Roblox carré de 6 studs : jambes, torse, bras, tête."""
    s = H / 6.0
    for c, d in (((-.5, 0, 1.0), (.49, .5, 1.0)), ((.5, 0, 1.0), (.49, .5, 1.0)), ((0, 0, 3.0), (1.0, .5, 1.0)), ((-1.5, 0, 3.0), (.49, .5, 1.0)), ((1.5, 0, 3.0), (.49, .5, 1.0)), ((0, 0, 4.65), (.62, .62, .62))):
        x = [(Vector((a * d[0], b * d[1], e * d[2])) + Vector(c)) * s for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]
        me = bpy.data.meshes.new("R_Man")
        me.from_pydata([tuple(p) for p in x], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        me.materials.append(mat or M_MAN)
        o = bpy.data.objects.new("R_Man", me)
        SC.collection.objects.link(o)
        o.matrix_world = M
        TEMP.append(o)


def autour(p, r):
    return Tr(Vector(p)) @ r @ Tr(-Vector(p))


def reine(M, aile=0.0, trompe=0.0, mat=None, ventre=4, violet=0, incidence=0.0):
    """Corps, abdomen, trompe, ailes. aile = degrés au-dessus de l'horizontale ; trompe = degrés vers l'arrière."""
    for n in ["Reine_Corps", "Lueur_Yeux"] + ["Reine_Abdomen_%d" % i for i in range(1, 5)]:
        pose(n, M, mat)
    for i in range(1, 5):
        pose("Lueur_Abdomen_%d" % i, M, mat or (M_VENTRE2 if i > 4 - violet else M_VENTRE if i <= ventre else materiau("R_Eteint", (70, 8, 20), .3)))
    pose("Reine_Trompe", M @ autour(MARQ["Marqueur_Trompe"], R(trompe, "X")), mat)
    for c, s in (("G", 1), ("D", -1)):
        A = autour(MARQ["Marqueur_AileReine_" + c], R(-aile * s, "Y") @ R(-incidence, "X"))
        pose("Reine_Membrane_" + c, M @ A, mat)
        pose("Reine_Nervure_" + c, M @ A, mat)


def troncon(nom, a, b, mat=None, dehors=(0, 0, 1)):
    a, b = Vector(a), Vector(b)
    z = (a - b).normalized()
    x = Vector(dehors).cross(z)
    x = x.normalized() if x.length > 1e-5 else Vector((1, 0, 0))
    y = z.cross(x)
    L = (b - a).length
    pose(nom, Tr(a) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Scale(L, 4), mat)
    return L


def pattes(M, decal=ID, P=None, mat=None):
    P = P or POSE["pattes"]
    out = {}
    for s in (1, -1):
        for q in "123":
            a = M @ MARQ["Marqueur_Patte_%d" % (int(q) + (0 if s > 0 else 3))]
            g, c, p = (decal @ Vector((P[q][k][0] * s, P[q][k][1], P[q][k][2])) for k in ("genou", "cheville", "pied"))
            d = decal.to_3x3() @ Vector((s, 0, 0))
            out[(s, q)] = [round(troncon(n, u, v, mat, d), 2) for n, u, v in (("Reine_Cuisse", a, g), ("Reine_Tibia", g, c), ("Reine_Tarse", c, p))]
    return out


def reine_en_scene(mat=None, decal=ID, **k):
    K = POSE["echelle_K"]
    decal = decal @ R(POSE.get("lacet_deg", 0), "Z")
    M = decal @ Tr(Vector(POSE["origine"])) @ R(-POSE["tangage_deg"], "X") @ Matrix.Scale(K, 4)
    v = decal @ Vector(POSE["aiguille_vers"])

    def ligne(a):
        """Trompe tournée de a degrés : (écart entre la droite de la trompe et le point touché, bout)."""
        N = M @ autour(MARQ["Marqueur_Trompe"], R(a, "X"))
        o, t = N @ MARQ["Marqueur_Trompe"], N @ MARQ["Marqueur_Trompe_Pointe"]
        return (v - o).cross((t - o).normalized()).length, t
    tr = min((x * .5 for x in range(-80, 121)), key=lambda x: ligne(x)[0])
    t = ligne(tr)[1]
    reine(M, POSE["ailes_relevees_deg"], tr, mat, incidence=POSE["ailes_incidence_deg"], **k)
    print("trompe tournée de %.1f degrés, bout" % tr, [round(x, 2) for x in t], "tronçons", {q: l for q, l in pattes(M, decal, mat=mat).items() if q[0] > 0}, "aiguille %.2f" % (v - t).length)
    troncon("Lueur_Aiguille", t, v, mat)
    return t


def pattes_vol(M, K=1.0):
    """En vol : genoux hauts, pattes arrière relevées en arc (pose pour les portraits)."""
    P = {"1": {"genou": (.27, -.26, .12), "cheville": (.34, -.34, -.30), "pied": (.30, -.24, -.50)}, "2": {"genou": (.36, .03, .16), "cheville": (.47, .10, -.30), "pied": (.46, .22, -.50)},
         "3": {"genou": (.30, .34, .20), "cheville": (.42, .64, -.12), "pied": (.44, .84, .04)}}
    P = {q: {k: tuple(x) for k, x in d.items()} for q, d in P.items()}
    for s in (1, -1):
        for q in "123":
            a = MARQ["Marqueur_Patte_%d" % (int(q) + (0 if s > 0 else 3))]
            l = [a] + [Vector((P[q][k][0] * s, P[q][k][1], P[q][k][2])) for k in ("genou", "cheville", "pied")]
            for n, u, v in zip(("Reine_Cuisse", "Reine_Tibia", "Reine_Tarse"), l, l[1:]):
                troncon(n, M @ u, M @ v, None, (s, 0, 0))


def camera(pos, vise, fov=30, ortho=None):
    c = bpy.data.cameras.new("R_Cam")
    c.sensor_fit = "VERTICAL"
    if ortho:
        c.type, c.ortho_scale = "ORTHO", ortho
    else:
        c.angle_y = math.radians(fov)
    c.clip_start, c.clip_end = .01, 2000
    o = bpy.data.objects.new("R_Cam", c)
    SC.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    TEMP.append(o)
    SC.camera = o


def rendre(nom, res=(1200, 900), ech=None):
    SC.render.engine = "CYCLES"
    SC.cycles.samples = ech or ECH
    SC.cycles.use_denoising = True
    SC.cycles.max_bounces = 4
    SC.cycles.transparent_max_bounces = 12
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        cp.compute_device_type = "OPTIX"
        cp.get_devices()
        for d in cp.devices:
            d.use = d.type != "CPU"
        SC.cycles.device = "GPU"
    except Exception as e:
        print("GPU indisponible", e)
    SC.view_settings.view_transform = "Standard"
    SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = *res, PCT
    SC.render.image_settings.file_format = "PNG"
    SC.render.filepath = os.path.join(REN, nom + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDU", nom)


def r_reine():
    scene(**CLAIR, z=-.62)
    reine(ID, 16, incidence=22)
    pattes_vol(ID)
    camera((1.45, -2.15, .30), (.02, .06, -.03), 30)
    rendre("reine", (1400, 1000))


def r_reine_dos():
    scene(**CLAIR, z=-.75)
    reine(ID, 14, violet=1, incidence=8)
    pattes_vol(ID)
    camera((-1.25, 2.10, 1.20), (0, .10, -.05), 30)
    rendre("reine_dos", (1400, 1000))


def r_reine_profil():
    scene(**CLAIR, z=-.75)
    reine(ID, 14)
    pattes_vol(ID)
    camera((3.2, -.3, .1), (0, .12, -.08), 26)
    rendre("reine_profil", (1400, 1000))


def r_reine_tete():
    scene(**CLAIR, sol=None) if False else scene(ciel=CLAIR["ciel"], sol=None)
    reine(ID, 6)
    pattes_vol(ID)
    camera((.42, -1.05, .10), (0, -.13, .0), 30)
    rendre("reine_tete", (1200, 1000))


def r_reine_ailes():
    """Vue de dessus, ailes à plat : les cellules et les nervures."""
    scene(**CLAIR, z=-.75)
    reine(ID, 0)
    pattes_vol(ID)
    camera((.05, -.55, 2.6), (.05, .10, 0), 36)
    rendre("reine_ailes", (1600, 1000))


def r_reine_ventre():
    """Vue de dessous et de derrière : les quatre ampoules du ventre."""
    scene(sol=None)
    reine(ID, 20, violet=2, incidence=20)
    pattes_vol(ID)
    camera((1.15, 1.25, -.75), (.0, .22, -.04), 32)
    rendre("reine_ventre", (1400, 1000))


def r_reine_joueur():
    """Ce que voit le tueur à 14 studs (champ vertical 70 du jeu), pendant la première gorgée."""
    scene(**CLAIR)
    mannequin()
    reine_en_scene()
    camera((0, -14, 5), (0, 0, 5.6), 70)
    rendre("reine_joueur", (1600, 900))


def r_reine_joueur_nuit():
    scene(**SOMBRE)
    mannequin()
    reine_en_scene(violet=2)
    camera((-9, -15, 5), (0, .5, 6.2), 62)
    rendre("reine_joueur_nuit", (1600, 900))


def r_reine_cote():
    scene(**CLAIR)
    mannequin()
    reine_en_scene()
    camera((24, -3, 5), (0, 1.6, 6.6), 40)
    rendre("reine_cote", (1400, 1000))


def moustique(M, batt=20, mat=None, matl=None):
    pose("Moustique", M, mat)
    for c, s in (("G", 1), ("D", -1)):
        pose("Moustique_Aile_" + c, M @ R(-batt * s, "Y"), matl or mat)


def r_moustique():
    scene(**CLAIR, z=-.45)
    moustique(Tr((-.62, 0, 0)) @ R(-38, "Z"), 18)
    pose("Moustique_Pose", Tr((.72, .1, -.45 + .262)) @ R(-38, "Z"))
    camera((0, -3.3, .75), (.02, 0, -.06), 30)
    rendre("moustique", (1600, 900))


def essaim(mat=None):
    al = random.Random(5)
    out = []
    for i in range(15):
        a, h = 2 * math.pi * i * .382 * 1.03, .9 + 5.2 * (i + .5) / 15
        r = 2.0 + 1.5 * al.random()
        p = Vector((math.cos(a) * r, math.sin(a) * r, h))
        t = Vector((-math.sin(a), math.cos(a), .25))
        q = (-t.normalized()).to_track_quat("Y", "Z").to_matrix().to_4x4()
        moustique(Tr(p) @ q @ R(al.uniform(-20, 20), "Y") @ Matrix.Scale(1.15, 4), al.uniform(-15, 45), mat)
    return out


def r_essaim():
    scene(**SOMBRE)
    mannequin(mat=M_LAQUE_VIC)
    pose("Nervures_Corps", Tr((0, 0, 3.05)) @ Matrix.Diagonal((2.95, 1.5, 4.4, 1)))
    essaim()
    for (x, y, z), az, m in (((.55, -.5, 3.45), 0, 1), ((-1.5, -.5, 2.9), 40, 1), ((-.5, -.5, 1.5), -70, 1)):
        pose("Moustique_Pose", Tr((x, y - .262 * .8, z)) @ R(90, "X") @ R(az, "Z") @ Matrix.Scale(.8, 4))
    camera((3.5, -13, 5), (0, 0, 3.4), 40)
    rendre("essaim", (1400, 1000))


def r_pieces():
    """Les pièces livrées à part : patte en trois tronçons, aiguille, perle, nervures."""
    scene(**SOMBRE, z=-.62)
    for i, n in enumerate(("Reine_Cuisse", "Reine_Tibia", "Reine_Tarse", "Lueur_Aiguille")):
        pose(n, Tr((-1.35 + .22 * i, 0, .5)))
    pose("Perle", Tr((-.25, 0, 0)) @ R(-90, "X") @ Matrix.Scale(.7, 4))
    pose("Nervures_Corps", Tr((.85, 0, 0)))
    camera((0, -3.6, .35), (-.02, 0, -.02), 26)
    rendre("pieces", (1600, 900))


def r_silhouettes():
    """Tout en noir sur blanc : la Reine (face, profil, 3/4, dessus), le moustique, puis le moustique à 40 et 20 pixels de long."""
    scene(ciel=(1, 1, 1), force=1, soleil=0, sol=None)
    X = lambda x, z, K=1.0, r=ID: Tr((x, 0, z)) @ r @ Matrix.Scale(K, 4)
    V = (R(0, "Z"), R(-90, "Z"), R(-45, "Z"), R(-90, "X"))
    for k in range(4):
        reine(X(-3.3 + 2.1 * k, .75, 1.0, V[k]), 14, mat=M_NOIR, incidence=20 if k != 3 else 0)
        pattes_vol_noir(X(-3.3 + 2.1 * k, .75, 1.0, V[k]))
    for k in range(4):
        moustique(X(-3.7 + 1.2 * k, -.75, .85, V[k]), 24, M_NOIR)
    pose("Moustique_Pose", X(1.05, -.72, .85, R(-90, "Z")), M_NOIR)
    px = 3.4 / 720 * 100 / PCT
    for j, L in enumerate((40, 20)):
        for k in range(4):
            moustique(X(2.0 + .42 * k, -.55 - .42 * j, L * px, V[(1, 2, 0, 3)[k]]), 28, M_NOIR)
    camera((0, -20, 0), (0, 0, 0), ortho=3.4)
    rendre("silhouettes", (1800, 720))


def r_petit():
    """Lisibilité à 20 pixels : moustiques de lumière sur fond sombre et clair (à regarder agrandi)."""
    global PCT
    p, PCT = PCT, 100
    for nom, amb in (("petit_nuit", SOMBRE), ("petit_jour", CLAIR)):
        scene(**dict(amb, sol=None))
        al = random.Random(2)
        for i in range(24):
            moustique(Tr(((i % 6 - 2.5) * 1.55, 0, (i // 6 - 1.5) * 1.3)) @ R(al.uniform(-150, 150), "Z") @ R(al.uniform(-15, 15), "X"), al.uniform(0, 45))
        camera((0, -20, 1.5), (0, 0, 0), ortho=5.4)
        rendre(nom, (190, 108))
    PCT = p


def pattes_vol_noir(M):
    n = len(TEMP)
    pattes_vol(M)
    for o in TEMP[n:]:
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = M_NOIR


TOUS = [n[2:] for n in list(globals()) if n.startswith("r_")]
for n in (TOUS if QUOI == ["tout"] else QUOI):
    globals()["r_" + n]()
