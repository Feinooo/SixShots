# -*- coding: utf-8 -*-
"""Rendus de contrôle DAWNLOTUS : toujours depuis le FBX livré et les valeurs de fiche.json.
blender -b --factory-startup -P rendre_effets.py -- [noms séparés par des virgules | tout] [échantillons]"""
import bpy
import math
import os
import sys
from mathutils import Vector, Matrix

ICI = r"C:\Users\User\Documents\SixShots\blender\dawnlotus\effets"
O = {"__name__": "outils_effets"}
exec(compile(open(os.path.join(ICI, "outils_effets.py"), encoding="utf-8").read(), "outils_effets.py", "exec"), O)
REN = os.path.join(ICI, "rendus")
P_COMMUN = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
B = {"__name__": "commun_basique"}
exec(compile(open(P_COMMUN, encoding="utf-8").read(), P_COMMUN, "exec"), B)
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
QUOI = args[0].split(",") if args else ["tout"]
ECH = int(args[1]) if len(args) > 1 else 96

O["vider"]()
OBJ = O["importer"]()
FI = O["lire_fiche"]()
SC = bpy.context.scene
ATTR = OBJ["Petale_Ext"].data.color_attributes[0].name
for o in OBJ.values():
    o.hide_render = True


def srgb(c):
    return tuple((v / 255 / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in c) + (1.0,)


def noeud(m, typ):
    return next(n for n in m.node_tree.nodes if n.type == typ)


def mat_sommet(nom, rugo=.5, alpha=1.0, teinte=None, emit=0.0):
    """Matériau « Roblox » : couleur de sommet, rien d'autre (pas de translucidité trichée)."""
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = noeud(m, "BSDF_PRINCIPLED")
    a = m.node_tree.nodes.new("ShaderNodeVertexColor")
    a.layer_name = ATTR
    sortie = a.outputs["Color"]
    if teinte:
        x = m.node_tree.nodes.new("ShaderNodeMix")
        x.data_type, x.blend_type = "RGBA", "MULTIPLY"
        x.inputs[0].default_value = 1.0
        ent = [i for i in x.inputs if i.type == "RGBA"]
        m.node_tree.links.new(sortie, ent[0])
        ent[1].default_value = srgb(teinte)
        sortie = [s for s in x.outputs if s.type == "RGBA"][0]
    m.node_tree.links.new(sortie, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rugo
    b.inputs["Alpha"].default_value = alpha
    if emit:
        m.node_tree.links.new(sortie, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    return m


def mat_uni(nom, c, rugo=.6):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = noeud(m, "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = srgb(c)
    b.inputs["Roughness"].default_value = rugo
    return m


M_FLEUR, M_OR, M_EAU, M_KOI = mat_sommet("R_Fleur", .5), mat_sommet("R_Or", .38), mat_sommet("R_Eau", .12), mat_sommet("R_Koi", .34)
M_ONDE = mat_sommet("R_Onde", .3, alpha=.55)
M_AILE = mat_sommet("R_Aile", .3, alpha=.62)
for n, o in OBJ.items():
    o.data.materials.clear()
    o.data.materials.append(M_OR if n in ("Coeur_Lotus", "Onde") else M_EAU if n == "Eau" else M_KOI if n.startswith("Koi") or n == "Libellule_Corps"
                            else M_AILE if n.startswith("Libellule_Voile") else M_FLEUR)
TEMP = []


def scene(ciel=(.62, .70, .82), force=.75, soleil=3.0, angle=(48, -14, 38), sol=None, taille=60, z=0.0, chaud=(1, .95, .88)):
    """Lumière d'une map claire du jeu : ciel uni + soleil. sol = couleur sRGB ou None."""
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
        me.materials.append(mat_uni("R_Sol", sol, .7))
        o = bpy.data.objects.new("R_Sol", me)
        SC.collection.objects.link(o)
        TEMP.append(o)


def nettoyer():
    for o in TEMP:
        try:
            bpy.data.objects.remove(o, do_unlink=True)
        except ReferenceError:
            pass
    TEMP.clear()


def pose(nom, M=Matrix.Identity(4), mat=None):
    o = O["copie"](OBJ, nom, M)
    if mat:
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = mat
    TEMP.append(o)
    return o


def lotus(etat, H=1.0, centre=(0, 0, 0), releve=None):
    L = O["monter_lotus"](OBJ, FI, etat, H, centre, releve)
    TEMP.extend(L)
    return L


def camera(pos, vise, fov=30, ortho=None):
    c = bpy.data.cameras.new("R_Cam")
    c.sensor_fit = "VERTICAL"
    if ortho:
        c.type, c.ortho_scale = "ORTHO", ortho
    else:
        c.angle_y = math.radians(fov)
    c.clip_start, c.clip_end = .01, 500
    o = bpy.data.objects.new("R_Cam", c)
    SC.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    TEMP.append(o)
    SC.camera = o


def rendre(nom, res=(1600, 1000), ech=None):
    B["CS"]["SCENE"] = SC
    B["CS"]["cycles"](ech or ECH)
    SC.view_settings.view_transform = "Standard"
    SC.view_settings.exposure = 0
    SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = *res, 100
    SC.render.image_settings.file_format = "PNG"
    SC.render.filepath = os.path.join(REN, nom + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDU", nom)


FOND = (206, 212, 220)


def r_lotus(etat):
    scene(sol=FOND)
    lotus(etat)
    if etat == "ouvert":
        camera((0.9, -3.6, 1.75), (0, 0, .20), 36)
    elif etat == "mi":
        camera((0.9, -3.2, 1.9), (0, 0, .40), 34)
    else:
        camera((0.9, -3.4, 1.0), (0, 0, .46), 24)
    rendre("lotus_" + etat)


def r_etang(nom="etang", etat="ouvert"):
    """Vue d'un joueur : unité = stud, pétales de 7, étang de 12 de rayon, caméra à 12 du centre, yeux à 5, FOV 80 du jeu."""
    scene(ciel=(.60, .66, .80), sol=(176, 168, 160))
    H, R = 7.0, 11.0
    pose("Eau", Matrix.Translation((0, 0, .04)) @ Matrix.Diagonal((R, R, 6, 1)))
    pose("Onde", Matrix.Translation((0, 0, .09)) @ Matrix.Diagonal((8.7, 8.7, 5, 1)), M_ONDE)
    lotus(etat, H, (0, 0, .1))
    for i, (a, r, e) in enumerate(((-34, 9.0, 3.2), (-138, 8.6, 3.0), (-152, 9.6, 2.4), (-16, 9.8, 2.2), (22, 9.4, 3.2), (166, 9.4, 3.2), (72, 9.4, 2.8), (112, 9.3, 3.2), (-112, 9.2, 1.7))):
        x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        pose("Nenuphar", Matrix.Translation((x, y, .13)) @ Matrix.Rotation(i * 1.9, 4, "Z") @ Matrix.Scale(e, 4))
        if i in (0, 2, 4, 5, 7, 8):
            pose("Petit_Lotus", Matrix.Translation((x + .2, y + .1, .24)) @ Matrix.Rotation(i * 1.1, 4, "Z") @ Matrix.Scale(e * .82, 4))
    for i, (x, y, z) in enumerate(((-4, -6, 5.2), (3.5, -5, 6.2), (6, -3, 4.6), (-7, -2, 6.6), (.8, -6.5, 3.6))):
        pose("Petale_Libre", Matrix.Translation((x, y, z)) @ Matrix.Rotation(i * 1.3, 4, "Z") @ Matrix.Rotation(i * .9 + .5, 4, "X") @ Matrix.Scale(1.1, 4))
    camera((0, -12, 5), (0, 0, 2.2), 80)
    rendre(nom, (1600, 900))


KOI = ("Koi_Tete", "Koi_Corps", "Koi_Hanche", "Koi_Queue")


def koi(plis=(0, 0, 0), axe="Z", M=Matrix.Identity(4), mat=None):
    """Carpe pliée : chaque articulation tourne tout ce qui est derrière elle, autour de Marqueur_Koi_i."""
    A = FI["koi"]["articulations"]
    cur = M.copy()
    out = [pose("Koi_Tete", cur, mat), pose("Koi_Voile_G", cur, mat), pose("Koi_Voile_D", cur, mat)]
    for i, n in enumerate(KOI[1:]):
        p = Vector(A["Marqueur_Koi_%d" % (i + 1)])
        cur = cur @ Matrix.Translation(p) @ Matrix.Rotation(math.radians(plis[i]), 4, axe) @ Matrix.Translation(-p)
        out.append(pose(n, cur, mat))
    return out


def r_koi():
    scene(sol=FOND, z=-.55, soleil=2.1, force=.7)
    koi(M=Matrix.Translation((-.28, -.05, .20)) @ Matrix.Rotation(math.radians(-68), 4, "Z"))
    koi(M=Matrix.Translation((-.12, -.42, -.22)) @ Matrix.Rotation(math.radians(98), 4, "Z") @ Matrix.Rotation(math.radians(-38), 4, "Y"))
    koi(M=Matrix.Translation((.56, -.1, -.02)) @ Matrix.Rotation(math.radians(24), 4, "Z") @ Matrix.Rotation(math.radians(20), 4, "X"))
    camera((0, -2.9, 1.05), (.06, -.1, -.05), 25)
    rendre("koi")


def r_koi_pliee():
    scene(sol=FOND, z=-.55, soleil=2.1, force=.7)
    V = Matrix.Rotation(math.radians(62), 4, "X")
    for i, (plis, axe) in enumerate((((25, 25, 25), "Z"), ((-25, 25, -25), "Z"), ((-25, -25, -25), "X"))):
        base = V @ Matrix.Rotation(math.radians((-20, 12, 0)[i]), 4, "Z") if axe == "Z" else Matrix.Rotation(math.radians(80), 4, "Z") @ Matrix.Rotation(math.radians(-14), 4, "X")
        koi(plis, axe, Matrix.Translation(((-.62, 0, .55)[i], 0, (.04, .04, -.02)[i])) @ base)
    camera((0, -3.4, .25), (0, 0, 0), 23)
    rendre("koi_pliee")


def r_koi_or():
    """La carpe d'or du finisher à 5 kills : la même, simplement teintée (couleur de la pièce x couleur de sommet)."""
    scene(sol=(70, 104, 116), z=-.4, soleil=2.4, force=.7)
    koi((18, -20, -22), "Z", Matrix.Rotation(math.radians(62), 4, "Z") @ Matrix.Rotation(math.radians(14), 4, "Y"), mat_sommet("R_KoiOr", .3, teinte=(255, 196, 84)))
    camera((-.3, -1.7, .95), (0, 0, -.02), 30)
    rendre("koi_or", (1200, 800))


def libellule(M=Matrix.Identity(4), bat=0):
    pose("Libellule_Corps", M)
    for k, c in FI["libellule"]["charnieres"].items():
        n = k.replace("Marqueur_Libellule_", "")
        s = 1 if n.endswith("G") else -1
        c = Vector(c)
        pose("Libellule_Voile_" + n, M @ Matrix.Translation(c) @ Matrix.Rotation(math.radians(-s * bat), 4, "Y") @ Matrix.Translation(-c))


def r_libellule():
    scene(sol=(226, 214, 218))
    libellule(Matrix.Rotation(math.radians(28), 4, "Z") @ Matrix.Translation((0, -.3, 0)), 9)
    camera((1.05, -1.35, 1.25), (-.05, .03, .09), 29)
    rendre("libellule")


def r_silhouettes():
    """Planche noire sur blanc : chaque objet de profil / de face / du dessus."""
    scene(ciel=(1, 1, 1), force=1.0, soleil=0)
    noir = bpy.data.materials.new("R_Noir")
    noir.use_nodes = True
    noir.node_tree.nodes.clear()
    e, s = noir.node_tree.nodes.new("ShaderNodeEmission"), noir.node_tree.nodes.new("ShaderNodeOutputMaterial")
    e.inputs[0].default_value = (.01, .005, .012, 1)
    noir.node_tree.links.new(e.outputs[0], s.inputs[0])
    F = Matrix.Identity(4)                                       # de face (caméra vers +Y)
    P = Matrix.Rotation(math.radians(90), 4, "Z")                # de profil
    T = Matrix.Rotation(math.radians(90), 4, "X")                # du dessus
    G = Matrix.Rotation(math.radians(90), 4, "Z")
    pl = [("Petale_Ext", F, -4.6, 1.75), ("Petale_Ext", P, -3.95, 1.75), ("Petale_Mil", F, -3.4, 1.75), ("Petale_Mil", P, -2.85, 1.75),
          ("Petale_Int", F, -2.35, 1.75), ("Petale_Int", P, -1.95, 1.75), ("Petale_Libre", T, -1.45, 2.25), ("Coeur_Lotus", F, -.55, 1.8), ("Petit_Lotus", F, .65, 1.8),
          ("Petit_Lotus", T, 1.8, 2.25), ("Nenuphar", T, 3.0, 2.25), ("Nenuphar", F, 3.0, 1.55), ("Onde", T @ Matrix.Scale(.5, 4), 4.2, 2.25), ("Eau", T @ Matrix.Scale(.5, 4), 5.35, 2.25)]
    for n, M, x, z in pl:
        pose(n, Matrix.Translation((x, 0, z)) @ M, noir)
    for M in (Matrix.Translation((-4.4, 0, .75)) @ P, Matrix.Translation((-3.2, 0, .75)) @ T @ G):
        koi(M=M, mat=noir)
    for M in (Matrix.Translation((-1.68, 0, .7)) @ P, Matrix.Translation((-.5, 0, .75)) @ T @ G):
        a = len(TEMP)
        libellule(M)
        for o in TEMP[a:]:
            o.material_slots[0].link = "OBJECT"
            o.material_slots[0].material = noir
    for e_, x in (("ferme", 1.0), ("mi", 2.45), ("ouvert", 4.5)):
        for n, M in O["matrices_lotus"](FI, e_, .95, (x, 0, .15)):
            pose(n, M, noir)
    camera((.4, -20, 1.42), (.4, 0, 1.42), ortho=3.0)
    rendre("silhouettes", (2200, 600), 16)


def r_perso():
    """Le bouton à mi-fermeture et fermé autour d'un mannequin 6 x 3 (unité = stud, pétales de 7)."""
    scene(sol=FOND)
    g = mat_uni("R_Mannequin", (70, 92, 130))
    for x, etat in ((-9, None), (0, "mi"), (10.5, "ferme")):
        for c, d in O["personnage"](7.0):
            bpy.ops.mesh.primitive_cube_add(size=2)
            o = bpy.context.active_object
            o.matrix_world = Matrix.Translation(c + Vector((x, 0, 0))) @ Matrix.Diagonal((*d, 1))
            o.data.materials.append(g)
            TEMP.append(o)
        if etat:
            lotus(etat, 7.0, (x, 0, 0))
    camera((0.5, -40, 9), (0.5, 0, 3.0), 18)
    rendre("lotus_personnage", (1800, 800))


def r_petales():
    scene(sol=FOND)
    for i, n in enumerate(("Petale_Ext", "Petale_Mil", "Petale_Int")):
        for j, a in enumerate((180, 0, 90)):
            pose(n, Matrix.Translation(((i * 3 + j) * .62 - 2.5, 0, 0)) @ Matrix.Rotation(math.radians(a + 25 - 180), 4, "Z"))
    camera((0, -7, 1.4), (0, 0, .47), 16)
    rendre("petales", (2000, 640))


def r_petits():
    scene(sol=FOND)
    for n, x, y, a in (("Coeur_Lotus", -1.25, 0, 0), ("Petit_Lotus", 0, 0, 10), ("Nenuphar", 1.2, .1, 30), ("Petale_Libre", -.75, -.95, 60), ("Onde", 2.6, .8, 0)):
        pose(n, Matrix.Translation((x, y, .16 if n == "Petale_Libre" else 0)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ (Matrix.Scale(.6, 4) if n == "Onde" else Matrix.Identity(4)))
    pose("Eau", Matrix.Translation((1.05, -1.15, 0)) @ Matrix.Scale(.55, 4))
    camera((0.1, -4.6, 2.9), (0.15, -.15, .1), 32)
    rendre("petits_objets")


TOUT = {"petales": r_petales, "ferme": lambda: r_lotus("ferme"), "mi": lambda: r_lotus("mi"), "ouvert": lambda: r_lotus("ouvert"), "etang": r_etang,
        "etang_ferme": lambda: r_etang("etang_ferme", "ferme"), "koi": r_koi, "koi_pliee": r_koi_pliee, "koi_or": r_koi_or, "libellule": r_libellule, "silhouettes": r_silhouettes,
        "perso": r_perso, "petits": r_petits}
for k, f in TOUT.items():
    if "tout" in QUOI or k in QUOI:
        f()
nettoyer()
