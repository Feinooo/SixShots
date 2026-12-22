# -*- coding: utf-8 -*-
"""Rendus de contrôle RECKONING : toujours depuis le FBX livré, posé avec les formules du code (poses.py).
blender -b --factory-startup -P rendre_effets.py -- [noms séparés par des virgules | tout] [échantillons] [sous-dossier]"""
import bpy
import math
import os
import sys
from mathutils import Vector, Matrix

ICI = r"C:\Users\User\Documents\SixShots\blender\reckoning\effets"
Z = {"__name__": "poses"}
exec(compile(open(os.path.join(ICI, "poses.py"), encoding="utf-8").read(), "poses.py", "exec"), Z)
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
QUOI = args[0].split(",") if args else ["tout"]
ECH = int(args[1]) if len(args) > 1 else 64
REN = os.path.join(ICI, "rendus", args[2] if len(args) > 2 else "")
os.makedirs(REN, exist_ok=True)

for o in list(bpy.context.scene.objects):
    bpy.data.objects.remove(o, do_unlink=True)
OBJ = Z["importer"]()
F = Z["Fiche"]()
SC = bpy.context.scene
ATTR = OBJ["Juge_Robe"].data.color_attributes[0].name
ID = Matrix.Identity(4)
for o in OBJ.values():
    o.hide_render = True


def srgb(c):
    return tuple((v / 255 / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in c) + (1.0,)


def noeud(m, typ):
    return next(n for n in m.node_tree.nodes if n.type == typ)


def mat_sommet(nom, rugo):
    """Matériau « Roblox SmoothPlastic » : couleur de sommet x blanc, rien d'autre."""
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = noeud(m, "BSDF_PRINCIPLED")
    a = m.node_tree.nodes.new("ShaderNodeVertexColor")
    a.layer_name = ATTR
    m.node_tree.links.new(a.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rugo
    return m


def mat_uni(nom, c, rugo=.6):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = noeud(m, "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = srgb(c)
    b.inputs["Roughness"].default_value = rugo
    return m


def mat_neon(nom, c, force=1.0):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    e, s = m.node_tree.nodes.new("ShaderNodeEmission"), m.node_tree.nodes.new("ShaderNodeOutputMaterial")
    e.inputs[0].default_value, e.inputs[1].default_value = srgb(c), force
    m.node_tree.links.new(e.outputs[0], s.inputs[0])
    return m


M_OBJ = mat_sommet("R_Objet", .5)
M_LUM = mat_neon("R_Lumiere", (255, 240, 206), 1.25)
M_NOIR = mat_neon("R_Ombre", (12, 10, 14), 1.0)
M_MAN = mat_uni("R_Mannequin", (74, 104, 150))
for n, o in OBJ.items():
    o.data.materials.clear()
    o.data.materials.append(M_LUM if n.startswith("Lueur_") else M_OBJ)
TEMP = []


def nettoyer():
    for o in TEMP:
        try:
            bpy.data.objects.remove(o, do_unlink=True)
        except ReferenceError:
            pass
    TEMP.clear()


def scene(ciel=(.60, .68, .82), force=.8, soleil=3.0, angle=(50, -10, 32), sol=(188, 186, 184), taille=300, z=0.0, chaud=(1, .95, .88)):
    """Lumière d'une map claire du jeu : ciel uni + soleil."""
    nettoyer()
    w = bpy.data.worlds.new("R_Monde")
    w.use_nodes = True
    f = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    f.inputs[0].default_value = (*ciel, 1)
    f.inputs[1].default_value = force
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
        me.materials.append(mat_uni("R_Sol", sol, .8))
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


def mannequin(M=ID, haut=6.0, mat=None):
    for c, d in Z["mannequin"](haut):
        x = [Vector((a * d.x, b * d.y, e * d.z)) + c for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]
        me = bpy.data.meshes.new("R_Man")
        me.from_pydata([tuple(p) for p in x], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        me.materials.append(mat or M_MAN)
        o = bpy.data.objects.new("R_Man", me)
        SC.collection.objects.link(o)
        o.matrix_world = M
        TEMP.append(o)


def monter(poses, decal=ID, mat=None, sauf=(), haut=6.0):
    for (n, i), M in poses.items():
        if n in sauf:
            continue
        if n == "VICTIME":
            mannequin(decal @ M, haut, mat)
        else:
            pose(n, decal @ M, mat)


def groupe(prefixes, M=ID, mat=None, sauf=()):
    for n in OBJ:
        if n.startswith(prefixes) and n not in sauf and not n.startswith("Marqueur"):
            pose(n, M, mat)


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
    SC.view_settings.exposure = 0
    SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = *res, 100
    SC.render.image_settings.file_format = "PNG"
    SC.render.filepath = os.path.join(REN, nom + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDU", nom)


R = lambda a, ax: Matrix.Rotation(math.radians(a), 4, ax)
Tr = Matrix.Translation


def r_balance():
    scene()
    monter({(n, 0): ID for n in ("Balance_Pied", "Balance_Fleau", "Balance_Paupiere_H", "Balance_Paupiere_B")})
    for n in ("Marqueur_Crochet_G", "Marqueur_Crochet_D"):
        pose("Balance_Plateau", Tr(F.f["reperes"][n]))
    camera((.55, -2.9, 1.0), (0, 0, .50), 24)
    rendre("balance", (1200, 1000))


def r_balance_oeil():
    """L'oeil du médaillon : fermé, à moitié, ouvert (angles corrigés), et ce que ferait le code tel quel."""
    scene(sol=None)
    ax = Vector(F.f["balance"]["axe_paupieres"])
    for i, (o, s) in enumerate(((0, 1), (.5, 1), (1, 1), (1, -1))):
        M = Tr(((i % 2 - .5) * .92, 0, .16 - .32 * (i // 2)))
        pose("Balance_Fleau", M)
        if o:
            pose("Lueur_Balance_Oeil", M)
        for n, a in (("Balance_Paupiere_H", -52 * s), ("Balance_Paupiere_B", 52 * s)):
            pose(n, M @ Tr(ax) @ R(a * o, "X") @ Tr(-ax))
    camera((0, -2.4, .98), (0, 0, .9), ortho=.66)
    rendre("balance_oeil", (1600, 580))


def r_balance_penchee():
    """La pesée à 1,62 s : fléau à 22 degrés, victime de 6 studs sur son plateau, K = 13 (unité : stud)."""
    scene()
    P, i = Z["pesee"](F, 1.60, ciel_maillet=False)
    print(i)
    monter(P)
    camera((9.5, -25, 8.5), (4.6, 0, 5.0), 34)
    rendre("balance_penchee", (1400, 1000))


def r_balance_joueur():
    """Ce que voit le tueur à 14 studs (FOV vertical 70 du jeu), juste avant le maillet."""
    scene()
    P, i = Z["pesee"](F, 1.66)
    monter(P)
    camera((0, -14, 5), (0, 0, 5.0), 70)
    rendre("balance_joueur", (1600, 900))


def r_maillet():
    scene(z=-.45)
    M = R(-28, "Z") @ R(12, "X")
    groupe(("Maillet_", "Lueur_Maillet"), Tr((0, -.35, .1)) @ M)
    camera((1.9, -2.2, .85), (0, .05, .02), 30)
    rendre("maillet", (1200, 900))


def r_juge():
    """Le Juge, oeil ouvert, bras levé avec le maillet (t = 2,1 s, sans la victime), ramené à H = 1."""
    scene()
    P, i = Z["jugement"](F, 2.10, sceaux=False)
    monter(P, Matrix.Scale(1 / 22, 4) @ Tr((0, -5.94, 0)), sauf=("VICTIME", "Astre", "Lueur_Couronne"))
    camera((.45, -2.75, .62), (0, 0, .66), 32)
    rendre("juge", (1100, 1300))


def r_juge_face():
    scene()
    groupe(("Juge_", "Lueur_Juge"))
    camera((0, -2.6, .55), (0, 0, .50), 26)
    rendre("juge_face", (1100, 1100))


def r_juge_capuchon():
    scene()
    groupe(("Juge_",), sauf=("Juge_Paupiere_H", "Juge_Paupiere_B"))
    pose("Lueur_Juge_Oeil")
    ax = Vector(F.f["juge"]["axe_oeil"])
    for n, a in (("Juge_Paupiere_H", -52), ("Juge_Paupiere_B", 52)):
        pose(n, Tr(ax) @ R(a, "X") @ Tr(-ax))
    camera((.12, -1.4, .50), (0, 0, .77), 24)
    rendre("juge_capuchon", (1100, 1100))


def r_juge_dos():
    scene(angle=(50, 10, -150))
    groupe(("Juge_", "Lueur_Juge"))
    camera((1.6, 2.1, .9), (0, 0, .50), 26)
    rendre("juge_dos", (1000, 1000))


def r_juge_joueur(nom="juge_joueur", t=2.10, H=26.0, vise=9.5, dist=14, fov=70):
    """Vu par un joueur à 14 studs de la victime (6 studs) ; le Juge haut de 26 derrière elle."""
    scene(taille=600)
    P, i = Z["jugement"](F, t, H=H)
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in i.items()})
    monter(P)
    camera((0, -dist, 5), (0, 0, vise), fov)
    rendre(nom, (1600, 900))


def r_juge_joueur_22():
    """La même vue avec la hauteur du code (H = 22)."""
    r_juge_joueur("juge_joueur_22", H=22.0)


def r_juge_frappe():
    scene(taille=600)
    P, i = Z["jugement"](F, 2.249, H=22)
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in i.items()})
    monter(P)
    camera((-19, -30, 10), (0, 2, 11), 44)
    rendre("juge_frappe", (1300, 1100))


def r_sceaux():
    scene(z=-.62)
    pose("Sceau", Tr((-1.15, 0, 0)) @ R(-14, "Z"))
    pose("Sceau", Tr((0, .1, 0)) @ R(180 - 18, "Z"))
    for j in range(1, 5):
        c = [(F.o["Sceau_Eclat_%d" % j]["min"][i] + F.o["Sceau_Eclat_%d" % j]["max"][i]) / 2 for i in range(3)]
        pose("Sceau_Eclat_%d" % j, Tr((1.2, 0, 0)) @ R(12, "Z") @ Tr((c[0] * .28, -.05 * j, c[2] * .28)))
    pose("Feuille_Or", Tr((-.62, -.75, -.42)) @ R(60, "Z") @ R(25, "Y") @ Matrix.Scale(.7, 4))
    pose("Eclat_Marbre", Tr((.62, -.75, -.42)) @ R(-50, "Z") @ Matrix.Scale(.7, 4))
    camera((0, -4.6, .9), (0, 0, -.06), 24)
    rendre("sceaux", (1600, 800))


def r_astre():
    scene(ciel=(.42, .52, .70), sol=None)
    M = R(100, "X")                                                # face vers -Z -> vers la caméra (-Y)
    M = R(-90, "X") if False else Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    pose("Astre", M)
    pose("Lueur_Couronne", M)
    camera((0, -7, 0), (0, 0, 0), 27)
    rendre("astre", (1000, 1000))


def r_silhouettes():
    """Ombres chinoises. En haut : le Juge (bras levé, au repos, bras abattu de profil, de dos). En bas : balance droite, penchée avec la victime, maillet, sceau, éclipse."""
    scene(ciel=(1, 1, 1), force=1.0, soleil=0, sol=None)
    N = M_NOIR
    S = Matrix.Scale(1 / 22, 4) @ Tr((0, -5.94, 0))
    sf = ("VICTIME", "Astre", "Lueur_Couronne")
    for x, t, a in ((-1.72, 2.10, 0), (-.50, 1.2, 0), (.55, 2.249, 70), (1.70, 2.10, -40)):
        P, _ = Z["jugement"](F, t, sceaux=False)
        monter(P, Tr((x, 0, 1.45)) @ R(a, "Z") @ S, N, sf)
    b = {(n, 0): Tr((-1.72, 0, 0)) for n in ("Balance_Pied", "Balance_Fleau", "Balance_Paupiere_H", "Balance_Paupiere_B")}
    monter(b, ID, N)
    for n in ("Marqueur_Crochet_G", "Marqueur_Crochet_D"):
        pose("Balance_Plateau", Tr((-1.72, 0, 0)) @ Tr(F.f["reperes"][n]), N)
    P, i = Z["pesee"](F, 1.6, ciel_maillet=False)
    monter(P, Tr((-.55 - .35, 0, .18)) @ Matrix.Scale(1 / 13, 4), N)
    groupe(("Maillet_", "Lueur_Maillet"), Tr((.66, 0, .30)) @ R(90, "Z") @ Matrix.Scale(.52, 4), N)
    pose("Sceau", Tr((1.16, 0, .55)) @ Matrix.Scale(.50, 4), N)
    M = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    pose("Lueur_Couronne", Tr((1.92, 0, .55)) @ Matrix.Scale(.32, 4) @ M, N)
    camera((0, -20, 1.42), (0, 0, 1.42), ortho=3.0)
    rendre("silhouettes", (1600, 1000), 16)


TOUT = {"balance": r_balance, "balance_oeil": r_balance_oeil, "balance_penchee": r_balance_penchee, "balance_joueur": r_balance_joueur, "maillet": r_maillet, "juge": r_juge,
        "juge_face": r_juge_face, "juge_capuchon": r_juge_capuchon, "juge_dos": r_juge_dos, "juge_joueur": r_juge_joueur, "juge_joueur_22": r_juge_joueur_22, "juge_frappe": r_juge_frappe, "sceaux": r_sceaux, "astre": r_astre,
        "silhouettes": r_silhouettes}
for k, f in TOUT.items():
    if "tout" in QUOI or k in QUOI:
        f()
