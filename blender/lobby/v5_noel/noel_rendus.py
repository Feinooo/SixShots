# -*- coding: utf-8 -*-
# Rendus du NOËL v5 (EN ARRIÈRE-PLAN SEULEMENT, jamais dans le Blender du user).
#   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P noel_rendus.py -- <vues> [rapide]
# vues : sapin, detail, ambiance_1, ambiance_2, ambiance_3, nuit (séparées par des virgules ; « tout » = toutes)
# Décor : le lobby de l'agent LOBBY 3D (blender/lobby/monde_v5/LV5_Lobby.blend) et le dôme (v5_dome/LV5_Dome.blend)
# s'ils existent ; sinon un coin de salle de remplacement (sol pierre claire, murs ivoire, gorge lumineuse).
import math, os, sys

import bpy

ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\v5_noel"
LOBBY_BLEND = r"C:\Users\User\Documents\SixShots\blender\lobby\monde_v5\LV5_Lobby.blend"
DOME_BLEND = r"C:\Users\User\Documents\SixShots\blender\lobby\v5_dome\LV5_Dome.blend"
P = os.path.join(ICI, "noel.py")
N = {"__name__": "lib"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), N)

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
VUES = (args[0] if args else "sapin").split(",")
RAPIDE = "rapide" in args
SANS_LOBBY = "seul" in args
if VUES == ["tout"]:
    VUES = ["sapin", "detail", "ambiance_1", "ambiance_2", "ambiance_3", "nuit"]

sc = bpy.context.scene
for o in list(sc.objects):
    bpy.data.objects.remove(o, do_unlink=True)
N["fabriquer_texture_sapin"]()
N["construire"](sc.name, None, "")
lin3 = N["lin3"]

def mat_uni(nom, rgb, rough=0.5, metal=0.0, emis=0.0, alpha=None):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = lin3(rgb)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emis:
        b.inputs["Emission Color"].default_value = lin3(rgb)
        b.inputs["Emission Strength"].default_value = emis
    if alpha is not None:
        b.inputs["Transmission Weight"].default_value = 1.0
        b.inputs["Roughness"].default_value = 0.05
    return m

def objet(nom, verts, faces, mat):
    me = bpy.data.meshes.new(nom)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    ob = bpy.data.objects.new(nom, me)
    sc.collection.objects.link(ob)
    return ob

def ajouter_blend(chemin):
    """ajoute TOUS les objets d'un .blend (scène sauvée par un autre agent) dans notre scène de rendu"""
    if not os.path.exists(chemin):
        return 0
    with bpy.data.libraries.load(chemin, link=False) as (src, dst):
        dst.objects = list(src.objects)
    n = 0
    for o in dst.objects:
        if o is not None and o.type in ("MESH", "LIGHT", "CURVE"):
            sc.collection.objects.link(o)
            n += 1
    return n

decor = 0
if not SANS_LOBBY:
    decor = ajouter_blend(LOBBY_BLEND)
    ajouter_blend(DOME_BLEND)
print("décor du lobby :", decor, "objets")
if decor == 0:
    # coin de salle de remplacement, d'après la DA (pierre claire, ivoire, graphite, gorge lumineuse champagne)
    pans = N["pans"]()
    m_sol = mat_uni("Sol", (200, 200, 204), rough=0.28)
    m_mur = mat_uni("Mur", (236, 232, 224), rough=0.5)
    m_gra = mat_uni("Gra", (40, 44, 54), rough=0.45)
    m_led = mat_uni("Led", (255, 214, 170), emis=6.0)
    m_bois = mat_uni("Bois", (196, 156, 112), rough=0.55)
    objet("Sol", [(-70, -70, 0), (70, -70, 0), (70, 70, 0), (-70, 70, 0)], [(0, 1, 2, 3)], m_sol)
    for nom, pan in pans.items():
        a = pan.p(pan.uL, 0.0)
        b = pan.p(pan.uR, 0.0)
        v = [(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], 20), (a[0], a[1], 20)]
        objet("Mur_" + nom, v, [(0, 1, 2, 3)], m_mur)
        # plinthe graphite + gorge lumineuse en haut + bandeau graphite
        def bandeau(z0, z1, w, mat, n_):
            a0, b0 = pan.p(pan.uL, w), pan.p(pan.uR, w)
            vv = [(a0[0], a0[1], z0), (b0[0], b0[1], z0), (b0[0], b0[1], z1), (a0[0], a0[1], z1)]
            objet(n_ + nom, vv, [(0, 1, 2, 3)], mat)
        bandeau(0.0, 0.6, 0.05, m_gra, "Plinthe_")
        bandeau(17.6, 17.75, 0.08, m_led, "Gorge_")
        bandeau(17.75, 20.0, 0.12, m_gra, "Bandeau_")
        # lattes de bois sur le bas des murs
        for k in range(int((pan.uR - pan.uL) / 0.8)):
            u = pan.uL + 0.4 + k * 0.8
            a0, b0 = pan.p(u - 0.25, 0.1), pan.p(u + 0.25, 0.1)
            objet("Latte_%s_%d" % (nom, k), [(a0[0], a0[1], 0.6), (b0[0], b0[1], 0.6), (b0[0], b0[1], 9.0),
                                             (a0[0], a0[1], 9.0)], [(0, 1, 2, 3)], m_bois)
    # plafond de remplacement : verre bleu nuit (simple plan) pour que le ciel donne la lumière froide
    m_pl = mat_uni("Plafond", (205, 228, 245), alpha=0.6)
    objet("Plafond", [(-70, -70, 34), (70, -70, 34), (70, 70, 34), (-70, 70, 34)], [(0, 1, 2, 3)], m_pl)
    # socle de la CHRISTMAS CRATE de remplacement (agent LOBBY 3D) + caisse
    sx, sy = N["SOCLE_NOEL"]
    sr = N["R_SOCLE"]
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=sr, depth=2.3, location=(sx, sy, 1.15))
    bpy.context.active_object.data.materials.append(mat_uni("SocleIv", (236, 232, 224), rough=0.4))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(sx, sy, 2.3 + 2.2))
    o = bpy.context.active_object
    o.scale = (4.2, 3.4, 4.4)
    o.data.materials.append(mat_uni("Caisse", (165, 22, 38), rough=0.4))

# --- monde : heure bleue d'hiver (froid dehors) ---
w = bpy.data.worlds.new("Ciel")
sc.world = w
w.use_nodes = True
nt = w.node_tree
bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
sky = nt.nodes.new("ShaderNodeTexGradient")
mp = nt.nodes.new("ShaderNodeMapping")
tc = nt.nodes.new("ShaderNodeTexCoord")
ramp = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Generated"], mp.inputs[0])
mp.inputs["Rotation"].default_value = (0, -math.pi / 2, 0)
nt.links.new(mp.outputs[0], sky.inputs[0])
nt.links.new(sky.outputs[0], ramp.inputs[0])
ramp.color_ramp.elements[0].color = (0.05, 0.09, 0.22, 1)
ramp.color_ramp.elements[1].color = (0.01, 0.015, 0.06, 1)
nt.links.new(ramp.outputs[0], bg.inputs[0])

NUIT = False

def lumieres(nuit):
    for o in [o for o in sc.objects if o.type == "LIGHT" and o.name.startswith("R_")]:
        bpy.data.objects.remove(o, do_unlink=True)
    def lampe(nom, typ, loc, energie, couleur, taille=1.0, rot=(0, 0, 0)):
        d = bpy.data.lights.new(nom, typ)
        d.energy = energie
        d.color = couleur
        if typ == "AREA":
            d.size = taille
        elif typ in ("POINT", "SPOT"):
            d.shadow_soft_size = taille
        o = bpy.data.objects.new(nom, d)
        o.location = loc
        o.rotation_euler = rot
        sc.collection.objects.link(o)
        return o
    cx, cy = N["SAPIN"]
    f = 0.25 if nuit else 1.0
    # lampes du décor chargé (planche du lobby) : baissées la nuit (énergie d'origine gardée dans une propriété)
    for o in [o for o in sc.objects if o.type == "LIGHT" and not o.name.startswith("R_")]:
        if "e0" not in o:
            o["e0"] = o.data.energy
        o.data.energy = o["e0"] * (0.3 if nuit else 1.0)
    # grande lumière douce du dôme (ciel froid) + éclairage chaud intérieur
    lampe("R_Dome", "AREA", (0, 0, 33), 5000 * f, (0.86, 0.92, 1.0), taille=70)
    lampe("R_Chaud", "AREA", (-10, 6, 26), 3500 * f, (1.0, 0.82, 0.62), taille=40)
    # lumières du JSON (comme dans Roblox) : sapin, étoile, cadeaux
    for L in N["LUMIERES"]:
        mk = next(m for m in N["MARQUEURS"] if m["nom"] == L["marqueur"])
        x, z, ny = mk["pos"]
        e = {"Marqueur_Noel_Sapin": 2600, "Marqueur_Noel_Etoile": 500, "Marqueur_Noel_Cadeaux": 420}[L["marqueur"]]
        lampe("R_" + L["marqueur"], "POINT", (x, -ny, z), e * (1.6 if nuit else 1.0),
              tuple(c / 255 for c in L["couleur"]), taille=0.6)

cam_d = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam

def viser(pos, cible, lens=35.0):
    cam.location = pos
    d = [cible[i] - pos[i] for i in range(3)]
    import mathutils
    cam.rotation_euler = mathutils.Vector(d).to_track_quat("-Z", "Y").to_euler()
    cam_d.lens = lens
    cam_d.clip_end = 1000

r = sc.render
try:
    r.engine = "CYCLES"
except TypeError:
    pass
sc.cycles.device = "GPU"
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
except Exception as e:
    print("GPU :", e)
sc.cycles.samples = 24 if RAPIDE else 96
sc.cycles.use_denoising = True
sc.cycles.blur_glossy = 1.0
sc.cycles.sample_clamp_indirect = 2.0
r.resolution_x, r.resolution_y = (1280, 720) if RAPIDE else (1920, 1080)
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.view_settings.exposure = 0.0
# bloom léger (comme Roblox) : nœud Glare dans le compositeur (Blender 5 : groupe de nœuds du compositeur)
try:
    ng = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = ng.nodes.new("CompositorNodeRLayers")
    gl = ng.nodes.new("CompositorNodeGlare")
    out = ng.nodes.new("NodeGroupOutput")
    for nom_, val in (("Type", "Fog Glow"), ("Quality", "High"), ("Threshold", 1.0), ("Strength", 0.55),
                      ("Size", 0.6)):
        try:
            gl.inputs[nom_].default_value = val
        except Exception as e:
            print("glare", nom_, e)
    ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
    ng.links.new(gl.outputs["Image"], out.inputs[0])
    sc.compositing_node_group = ng
except Exception as e:
    print("compositeur :", e)

cx, cy = N["SAPIN"]
face = N["compas"](N["CAP_SAPIN"] + 180.0)            # du sapin vers la place
lat = (face[1], -face[0])

def point(d, cote, z):
    return (cx + face[0] * d + lat[0] * cote, cy + face[1] * d + lat[1] * cote, z)

PLANS = {
    "sapin": (point(31.0, 13.0, 5.0), (cx, cy, 10.0), 27.0, False),
    "detail": (point(11.0, 2.5, 9.5), point(0.0, 0.0, 9.5), 40.0, False),
    "ambiance_1": ((0.0, -4.0, 5.0), point(4.0, 0.0, 9.0), 20.0, False),      # depuis le centre de la place (FOV ~70)
    "ambiance_2": ((-8.0, -24.0, 6.5), point(0.0, 0.0, 8.0), 22.0, False),
    "ambiance_3": ((18.0, 30.0, 12.0), point(0.0, -10.0, 6.0), 18.0, False),
    "nuit": (point(30.0, -6.0, 4.5), (cx, cy, 10.5), 24.0, True),
}
for v in VUES:
    pos, cible, lens, nuit = PLANS[v]
    lumieres(nuit)
    bg.inputs[1].default_value = 0.35 if nuit else 1.0
    viser(pos, cible, lens)
    r.filepath = os.path.join(ICI, "rendus", v + ("_rapide" if RAPIDE else "") + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDU", r.filepath)
