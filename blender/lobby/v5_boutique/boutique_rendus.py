# -*- coding: utf-8 -*-
# BOUTIQUE 3D du lobby v5 — construction, EXPORT (FBX + JSON) et RENDUS DE CONTRÔLE. EN ARRIÈRE-PLAN SEULEMENT :
#   blender -b --factory-startup -P boutique_rendus.py -- [export] [face] [trois_quarts] [vedette] [de_loin] [vite]
# (sans vue : toutes). Cycles (GPU OptiX si dispo) + débruitage, vue Standard.
# Tout ce qui est PROVISOIRE (mur et sol du lobby autour, ciel, vraies caisses et vrais revolvers posés sur les
# présentoirs, texte « SHOP », diapositive de l'écran, colonne de lumière de la vedette) est dans la collection
# « Apercu », créée APRÈS l'export : jamais dans le FBX. Dans le jeu, c'est le module LobbyBoutique3D.lua qui pose
# les caisses / revolvers et écrit l'enseigne et l'écran (avec les vraies offres).
import bpy, bmesh, math, os, sys
import mathutils

ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\v5_boutique"
P = os.path.join(ICI, "boutique.py")
G = {"__name__": "rendus"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), G)
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
vite = "vite" in args
VUES = [a for a in args if a in ("face", "trois_quarts", "vedette", "de_loin", "cote", "nuit")]
REND = os.path.join(ICI, "rendus")
os.makedirs(REND, exist_ok=True)
B = r"C:\Users\User\Documents\SixShots\blender"
CAISSES = B + r"\lobby\caisses_v4"
RGX = (B + r"\rgx\Sheriff_RGX.fbx", B + r"\rgx\textures\RGX_Color.png")
POLICE = r"C:\Windows\Fonts\bahnschrift.ttf"

sc = G["preparer_arriere_plan"]()
G["construire"](G["SCENE"])
if "export" in args or not VUES:
    G["exporter"](ICI)
monde, lin, dir_monde = G["monde"], G["lin"], G["dir_monde"]
MARQ = {m["nom"]: m for m in G["MARQUEURS"]}

# ---------------------------------------------------------------------------------------------------------
# moteur
# ---------------------------------------------------------------------------------------------------------
try:
    sc.render.engine = "CYCLES"
except TypeError as e:
    print("moteur :", e)
try:
    pr = bpy.context.preferences.addons["cycles"].preferences
    for typ in ("OPTIX", "CUDA"):
        try:
            pr.compute_device_type = typ
            pr.get_devices()
            if any(d.type == typ for d in pr.devices):
                for d in pr.devices:
                    d.use = d.type == typ
                sc.cycles.device = "GPU"
                print("Cycles sur", typ)
                break
        except TypeError:
            pass
except Exception as e:
    print("GPU :", e)
sc.cycles.samples = 40 if vite else 128
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8
sc.cycles.blur_glossy = 1.0
sc.cycles.sample_clamp_indirect = 3.0
sc.render.resolution_x, sc.render.resolution_y = (960, 540) if vite else (1600, 900)
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.view_settings.exposure = 0.0

ap = bpy.data.collections.new("Apercu")
sc.collection.children.link(ap)


def lier(ob):
    ap.objects.link(ob)
    return ob


# ---------------------------------------------------------------------------------------------------------
# matériaux de rendu (plus riches que l'aperçu : grain du bois, terrazzo, champagne brossé, verre)
# ---------------------------------------------------------------------------------------------------------
def principled(nom, rgb, rough=0.4, metal=0.0, **autres):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (lin(rgb[0]), lin(rgb[1]), lin(rgb[2]), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k, v in autres.items():
        if k in b.inputs:
            b.inputs[k].default_value = v
    return m, b


def emission(nom, rgb, force=1.0):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (lin(rgb[0]), lin(rgb[1]), lin(rgb[2]), 1)
    e.inputs["Strength"].default_value = force
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    return m


def grain(m, b, c1, c2, echelle=(1.0, 1.0, 14.0), force=6.0):
    """bruit étiré qui module la couleur (bois : fil vertical ; pierre : terrazzo)"""
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = echelle
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = force
    nz.inputs["Detail"].default_value = 8.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (lin(c1[0]), lin(c1[1]), lin(c1[2]), 1)
    cr.color_ramp.elements[1].color = (lin(c2[0]), lin(c2[1]), lin(c2[2]), 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])


def terrazzo(m, b):
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 9.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.interpolation = "CONSTANT"
    cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[0].color = (lin(150), lin(150), lin(156), 1)
    cr.color_ramp.elements[1].position = 0.12
    cr.color_ramp.elements[1].color = (lin(206), lin(206), lin(210), 1)
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    nt.links.new(vo.outputs["Distance"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])


MATS = {}
m, b = principled("R_graphite", (40, 44, 54), 0.38, 0.3)
MATS["graphite"] = m
m, b = principled("R_ivoire", (236, 232, 224), 0.42)
MATS["ivoire"] = m
m, b = principled("R_champagne", (205, 175, 125), 0.28, 1.0, Anisotropic=0.6)
MATS["champagne"] = m
m, b = principled("R_bois", (196, 156, 112), 0.5)
grain(m, b, (176, 134, 92), (210, 172, 128))
MATS["bois"] = m
m, b = principled("R_pierre", (200, 200, 204), 0.25)
terrazzo(m, b)
MATS["pierre"] = m
m, b = principled("R_verre", (205, 228, 245), 0.02, 0.0, IOR=1.45)
for k in ("Transmission Weight", "Transmission"):
    if k in b.inputs:
        b.inputs[k].default_value = 1.0
        break
MATS["verre"] = m
MATS["or"] = principled("R_or", (255, 200, 90), 0.2, 1.0)[0]
MATS["led_chaud"] = emission("R_led_chaud", (255, 214, 170), 3.0)
MATS["neon_boutique"] = emission("R_neon_boutique", (255, 196, 80), 5.0)
for nom, fam in G["OBJETS"].items():
    ob = bpy.data.objects.get(G["PREF"] + nom)
    if ob:
        ob.data.materials.clear()
        ob.data.materials.append(MATS[fam])

# ---------------------------------------------------------------------------------------------------------
# le lobby autour (provisoire) : sol de pierre, l'enceinte v4 en ivoire (trou pour la niche), un toit annulaire
# ---------------------------------------------------------------------------------------------------------
PANS = G["PANS_V4"]
COINS = [G["_intersection"](PANS[i][:2], PANS[(i + 1) % len(PANS)][:2]) for i in range(len(PANS))]


def boite_monde(nom, coins_bas, z0, z1, mat):
    me = bpy.data.meshes.new(nom)
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z0)) for (x, y) in coins_bas] + [bm.verts.new((x, y, z1)) for (x, y) in coins_bas]
    n = len(coins_bas)
    bm.faces.new(vs[:n][::-1])
    bm.faces.new(vs[n:])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vs[i], vs[j], vs[n + j], vs[n + i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    ob = lier(bpy.data.objects.new(nom, me))
    me.materials.append(mat)
    return ob


sol = boite_monde("Apercu_Sol", [(70 * math.cos(a / 32 * 2 * math.pi), 70 * math.sin(a / 32 * 2 * math.pi)) for a in range(32)],
                  -1.0, -0.001, MATS["pierre"])
MUR = principled("R_mur", (236, 232, 224), 0.5)[0]
for i, (cap, d, nom) in enumerate(PANS):
    a, b2 = COINS[i - 1], COINS[i]
    n = G["compas"](cap)
    ep = 3.0
    pa = [(a[0] + n[0] * ep, a[1] + n[1] * ep), (b2[0] + n[0] * ep, b2[1] + n[1] * ep)]
    if nom != "Boutique":
        boite_monde("Apercu_Mur_" + nom, [a, b2, pa[1], pa[0]], 0.0, 20.0, MUR)
        boite_monde("Apercu_Plinthe_" + nom, [a, b2, (b2[0] - n[0] * 0.08, b2[1] - n[1] * 0.08),
                                              (a[0] - n[0] * 0.08, a[1] - n[1] * 0.08)], 0.0, 0.6, MATS["graphite"])
        boite_monde("Apercu_Liseré_" + nom, [a, b2, (b2[0] - n[0] * 0.08, b2[1] - n[1] * 0.08),
                                             (a[0] - n[0] * 0.08, a[1] - n[1] * 0.08)], 12.6, 12.9, MATS["champagne"])
        boite_monde("Apercu_Gorge_" + nom, [a, b2, (b2[0] - n[0] * 0.55, b2[1] - n[1] * 0.55),
                                            (a[0] - n[0] * 0.55, a[1] - n[1] * 0.55)], 18.8, 20.0, MATS["graphite"])
    else:
        # le pan de la boutique, percé pour la niche : gauche, droite et dessus
        def pt(u, w):
            p = monde(u, w, 0)
            return (p[0], p[1])
        uL = (a[0] - G["O_PAN"][0]) * G["U_PAN"][0] + (a[1] - G["O_PAN"][1]) * G["U_PAN"][1]
        uR = (b2[0] - G["O_PAN"][0]) * G["U_PAN"][0] + (b2[1] - G["O_PAN"][1]) * G["U_PAN"][1]
        h = G["DEMI_O"] + G["EP_NICHE"]
        for (u0, u1, z0, z1) in ((uL, -h, 0, 20), (h, uR, 0, 20), (-h, h, G["H_O"] + G["EP_NICHE"], 20)):
            boite_monde("Apercu_Mur_Boutique_%d_%d" % (int(u0), int(z0)), [pt(u0, 0), pt(u1, 0), pt(u1, -ep), pt(u0, -ep)],
                        z0, z1, MUR)
        for (u0, u1) in ((uL, -11.0), (11.0, uR)):
            boite_monde("Apercu_Plinthe_B%d" % int(u0), [pt(u0, 0.08), pt(u1, 0.08), pt(u1, 0), pt(u0, 0)], 0, 0.6,
                        MATS["graphite"])
            boite_monde("Apercu_Liseré_B%d" % int(u0), [pt(u0, 0.08), pt(u1, 0.08), pt(u1, 0), pt(u0, 0)], 12.6, 12.9,
                        MATS["champagne"])
        boite_monde("Apercu_Gorge_B", [pt(uL, 0.55), pt(uR, 0.55), pt(uR, 0), pt(uL, 0)], 18.8, 20.0, MATS["graphite"])
        # l'enseigne de LOBBY 3D (provisoire, d'après PLAN.md v2) : bandeau graphite 2,6 de haut, cadre champagne fin,
        # lettres champagne clair (le texte est écrit par le code), z 15,4 -> 18,4
        boite_monde("Apercu_Enseigne_Cadre", [pt(-8.1, 0.3), pt(8.1, 0.3), pt(8.1, 0), pt(-8.1, 0)], 15.5, 18.3,
                    MATS["champagne"])
        boite_monde("Apercu_Enseigne", [pt(-8.0, 0.36), pt(8.0, 0.36), pt(8.0, 0), pt(-8.0, 0)], 15.6, 18.2,
                    MATS["graphite"])
# toit provisoire : couronne plate au-dessus des murs (le vrai dôme = agent DÔME)
anneau = bmesh.new()
nseg = 64
vin = [anneau.verts.new((26 * math.cos(2 * math.pi * k / nseg), 26 * math.sin(2 * math.pi * k / nseg), 20.0)) for k in range(nseg)]
vex = [anneau.verts.new((62 * math.cos(2 * math.pi * k / nseg), 62 * math.sin(2 * math.pi * k / nseg), 20.0)) for k in range(nseg)]
for k in range(nseg):
    j = (k + 1) % nseg
    anneau.faces.new((vin[k], vex[k], vex[j], vin[j]))
me = bpy.data.meshes.new("Apercu_Plafond")
anneau.to_mesh(me)
anneau.free()
pl = lier(bpy.data.objects.new("Apercu_Plafond", me))
pl.data.materials.append(MUR)
pl.modifiers.new("ep", "SOLIDIFY").thickness = 0.6

# rond au sol de la boutique (provisoire : c'est l'agent LOBBY 3D qui le fait) : anneau or dans le sol
rc = monde(0, 10.5, 0)                  # Rond_Boutique : w = 10,5 (PLAN.md v2 §1)
me = bpy.data.meshes.new("Apercu_Rond")
rb = bmesh.new()
vo = [rb.verts.new((rc[0] + r * math.cos(2 * math.pi * k / 64), rc[1] + r * math.sin(2 * math.pi * k / 64), 0.005))
      for r in (3.8, 3.5) for k in range(64)]
for k in range(64):
    j = (k + 1) % 64
    rb.faces.new((vo[k], vo[j], vo[64 + j], vo[64 + k]))
rb.to_mesh(me)
rb.free()
lier(bpy.data.objects.new("Apercu_Rond", me)).data.materials.append(emission("R_rond", (255, 196, 80), 2.5))

# ---------------------------------------------------------------------------------------------------------
# ciel d'heure bleue + lumières de la salle (provisoires) + les 4 lumières de la boutique (JSON)
# ---------------------------------------------------------------------------------------------------------
w = bpy.data.worlds.new("Apercu_Ciel")
sc.world = w
w.use_nodes = True
nt = w.node_tree
bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
tc = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
cr = nt.nodes.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].position = 0.0
cr.color_ramp.elements[0].color = (0.32, 0.36, 0.5, 1)
cr.color_ramp.elements[1].position = 0.45
cr.color_ramp.elements[1].color = (0.03, 0.07, 0.22, 1)
nt.links.new(tc.outputs["Generated"], sep.inputs[0])
nt.links.new(sep.outputs["Z"], cr.inputs["Fac"])
nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.8

LAMPES = []


def lampe(nom, typ, pos, energie, rgb=(255, 236, 214), taille=1.0, vise=None, angle=None):
    l = bpy.data.lights.new(nom, typ)
    l.energy = energie
    l.color = (rgb[0] / 255, rgb[1] / 255, rgb[2] / 255)
    if typ == "AREA":
        l.size = taille
    elif typ in ("POINT", "SPOT"):
        l.shadow_soft_size = taille
    if typ == "SPOT" and angle:
        l.spot_size = math.radians(angle)
        l.spot_blend = 0.4
    ob = lier(bpy.data.objects.new(nom, l))
    ob.location = pos
    if vise is not None:
        d = mathutils.Vector(vise) - mathutils.Vector(pos)
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    LAMPES.append(ob)
    return ob


# la salle : grandes lumières chaudes douces sous le toit (gorges du lobby v5, provisoires)
for k in range(10):
    a = 2 * math.pi * k / 10
    lampe("Apercu_Salle_%d" % k, "AREA", (32 * math.cos(a), 32 * math.sin(a), 19.4), 2600, (255, 226, 190), 9.0,
          vise=(32 * math.cos(a) * 0.9, 32 * math.sin(a) * 0.9, 0))
lampe("Apercu_Centre", "AREA", (0, 0, 22), 9000, (220, 230, 255), 30.0, vise=(0, 0, 0))
# les 4 lumières de la boutique (mêmes marqueurs que le JSON ; puissances ajustées pour Cycles)
for L in G["LUMIERES"]:
    mk = MARQ[L["marqueur"]]
    p = monde(*mk["p"])
    if L["type"] == "SpotLight" and L["face"] == "Bottom":
        lampe("Apercu_" + mk["nom"], "SPOT", p, 900, L["couleur"], 0.4, vise=(p[0], p[1], 0), angle=L["angle"] * 1.6)
    elif L["type"] == "SpotLight":
        r = dir_monde(*mk["regard"])
        lampe("Apercu_" + mk["nom"], "SPOT", p, 2600, L["couleur"], 0.6, vise=(p[0] + r[0] * 10, p[1] + r[1] * 10, p[2] + r[2] * 10),
              angle=L["angle"] * 1.6)
    elif L["type"] == "PointLight":
        lampe("Apercu_" + mk["nom"], "POINT", p, 700, L["couleur"], 1.5)
    else:
        r = dir_monde(*mk["regard"])
        q = (p[0] + r[0] * 0.3, p[1] + r[1] * 0.3, p[2])
        l = lampe("Apercu_" + mk["nom"], "AREA", q, 260, (200, 60, 90), 1.0, vise=(q[0] + r[0], q[1] + r[1], q[2]))
        l.data.shape = "RECTANGLE"
        l.data.size, l.data.size_y = 10.0, 5.6

# ---------------------------------------------------------------------------------------------------------
# contenu posé par le CODE dans le jeu (ici : pour voir) : caisses, revolvers, enseigne, écran, colonne de lumière
# ---------------------------------------------------------------------------------------------------------
def importer(fbx):
    avant = set(bpy.data.objects)
    with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]):
        bpy.ops.import_scene.fbx(filepath=fbx)
    objs = [o for o in bpy.data.objects if o not in avant]
    for o in objs:
        for c in o.users_collection:
            c.objects.unlink(o)
        ap.objects.link(o)
    return objs


def mat_tex(nom, dossier, base, rough=0.5, metal=0.1, teinte=None):
    m = bpy.data.materials.new("R_" + nom)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    for suffixe, entree, non_couleur in (("_Couleur.png", "Base Color", False), ("_Rugosite.png", "Roughness", True),
                                         ("_Metal.png", "Metallic", True)):
        f = os.path.join(dossier, base + suffixe)
        if os.path.exists(f):
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(f)
            if non_couleur:
                t.image.colorspace_settings.name = "Non-Color"
            if entree == "Base Color" and teinte:
                mx = nt.nodes.new("ShaderNodeMix")
                mx.data_type = "RGBA"
                mx.blend_type = "MULTIPLY"
                mx.inputs[0].default_value = 1.0
                nt.links.new(t.outputs["Color"], mx.inputs[6])
                mx.inputs[7].default_value = (lin(teinte[0]), lin(teinte[1]), lin(teinte[2]), 1)
                nt.links.new(mx.outputs[2], bsdf.inputs[entree])
            else:
                nt.links.new(t.outputs["Color"], bsdf.inputs[entree])
        elif entree == "Roughness":
            bsdf.inputs["Roughness"].default_value = rough
        elif entree == "Metallic":
            bsdf.inputs["Metallic"].default_value = metal
    return m


def boite_de(objs):
    sc.view_layers[0].update()
    pts = [o.matrix_world @ mathutils.Vector(c) for o in objs for c in o.bound_box]
    lo = mathutils.Vector([min(p[i] for p in pts) for i in range(3)])
    hi = mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi


def placer(objs, meshes, nom_marq, angle_z, echelle_max=None, en_bas=True, rot_avant=None):
    """objet posé dans la boîte du marqueur : orienté (angle_z autour de z), mis à l'échelle pour y tenir (90 %),
    posé sur le bas de la boîte (ou centré)"""
    mk = MARQ[nom_marq]
    lo, hi = boite_de(meshes)
    centre = (lo + hi) / 2
    piv = lier(bpy.data.objects.new("Apercu_piv_" + nom_marq, None))
    for o in objs:
        if o.parent is None:
            o.parent = piv
            o.matrix_parent_inverse = mathutils.Matrix.Translation(-centre)
    R = mathutils.Matrix.Rotation(angle_z, 4, "Z")
    if rot_avant is not None:
        R = R @ rot_avant
    piv.matrix_world = R
    lo, hi = boite_de(meshes)
    d = hi - lo
    sx, sy, sz = mk["taille"]
    # boîte du marqueur : largeur le long de u, hauteur z, épaisseur le long de w -> en monde (axe-aligné approx.)
    U, W = G["U_PAN"], G["W_PAN"]
    # taille de l'objet le long de u et de w (après rotation) : projection de la boîte
    coins = [mathutils.Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
    lu = max(c.x * U[0] + c.y * U[1] for c in coins) - min(c.x * U[0] + c.y * U[1] for c in coins)
    lw = max(c.x * W[0] + c.y * W[1] for c in coins) - min(c.x * W[0] + c.y * W[1] for c in coins)
    s = 0.9 * min(sx / lu, sz / lw, sy / d.z)
    if echelle_max:
        s = min(s, echelle_max)
    p = mathutils.Vector(monde(*mk["p"]))
    if en_bas:
        p.z = mk["p"][2] - sy / 2 + d.z * s / 2 + 0.01
    piv.matrix_world = mathutils.Matrix.Translation(p) @ mathutils.Matrix.Scale(s, 4) @ R
    return piv


def caisse(id_, nom_marq, tourne_deg=0.0, en_bas=True):
    dossier = os.path.join(CAISSES, id_)
    fbx = os.path.join(dossier, "Caisse_%s.fbx" % id_)
    if not os.path.exists(fbx):
        print("absent :", fbx)
        return None
    objs = importer(fbx)
    meshes = [o for o in objs if o.type == "MESH" and not o.name.startswith("Marqueur")]
    for o in objs:
        if o.type == "MESH" and o.name.startswith("Marqueur"):
            o.hide_render = True
    mat = mat_tex("caisse_" + id_, dossier, id_)
    neon = emission("R_neon_" + id_, {"Noel": (255, 70, 80), "Outlaw": (70, 150, 255), "Bounty": (185, 100, 255),
                                      "Vault": (255, 165, 40)}.get(id_, (255, 255, 255)), 4.0)
    for o in meshes:
        o.data.materials.clear()
        o.data.materials.append(neon if o.name.startswith("Neon") else mat)
    # avant de la caisse = -Y Blender -> vers la place (W), + un quart de tour éventuel (trois quarts)
    ang = math.atan2(G["W_PAN"][1], G["W_PAN"][0]) + math.pi / 2 + math.radians(tourne_deg)
    return placer(objs, meshes, nom_marq, ang, en_bas=en_bas)


def revolver(nom_marq, teinte=None, tourne_deg=18.0):
    fbx, tex = RGX
    if not os.path.exists(fbx):
        print("absent :", fbx)
        return None
    objs = importer(fbx)
    for o in objs:
        if o.name.startswith(("Marqueur", "Epines")) or o.type != "MESH":
            o.hide_render = True
    meshes = [o for o in objs if o.type == "MESH" and not o.hide_render]
    m = bpy.data.materials.new("R_rgx_%s" % nom_marq)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(tex)
    if teinte:
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs[0].default_value = 1.0
        nt.links.new(t.outputs["Color"], mx.inputs[6])
        mx.inputs[7].default_value = (lin(teinte[0]), lin(teinte[1]), lin(teinte[2]), 1)
        nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])
    else:
        nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.35
    bsdf.inputs["Metallic"].default_value = 0.6
    for o in meshes:
        o.data.materials.clear()
        o.data.materials.append(m)
    # canon (-Y du modèle) vers la droite (U), flanc vers la place, + trois quarts
    ang = math.atan2(G["U_PAN"][1], G["U_PAN"][0]) + math.pi / 2 + math.radians(tourne_deg)
    return placer(objs, meshes, nom_marq, ang, en_bas=True)


def plaque(nom, C, R, U, N, larg, haut, mat, decal=0.0):
    me = bpy.data.meshes.new(nom)
    bm = bmesh.new()
    C = mathutils.Vector(C) + mathutils.Vector(N) * decal
    R, U = mathutils.Vector(R), mathutils.Vector(U)
    vs = [bm.verts.new(C + R * (sx * larg / 2) + U * (sy * haut / 2)) for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.verify()
    for l, (a, b) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uv].uv = (a, b)
    bm.to_mesh(me)
    bm.free()
    ob = lier(bpy.data.objects.new(nom, me))
    me.materials.append(mat)
    ob.visible_shadow = False
    return ob


POL = bpy.data.fonts.load(POLICE) if os.path.exists(POLICE) else None


def texte(nom, corps, C, R, U, N, larg, haut, rgb, force=2.0, espace=1.0, gauche=False):
    cu = bpy.data.curves.new(nom, "FONT")
    cu.body = corps
    cu.align_x = "LEFT" if gauche else "CENTER"
    cu.align_y = "CENTER"
    cu.size = 1.0
    cu.space_character = espace
    if POL:
        cu.font = POL
    ob = lier(bpy.data.objects.new(nom, cu))
    ob.data.materials.append(emission("R_t_%s" % nom, rgb, force))
    sc.view_layers[0].update()
    wd, ht = max(ob.dimensions.x, 1e-3), max(ob.dimensions.y, 1e-3)
    s = min(larg / wd, haut / ht)
    M = mathutils.Matrix((R, U, N)).transposed().to_4x4()
    ob.matrix_world = mathutils.Matrix.Translation(C) @ M @ mathutils.Matrix.Scale(s, 4)
    ob.visible_shadow = False
    return ob


def repere_marqueur(nom):
    mk = MARQ[nom]
    C = mathutils.Vector(monde(*mk["p"]))
    N = mathutils.Vector(dir_monde(*mk["regard"])).normalized()
    R = mathutils.Vector(dir_monde(1, 0, 0))
    U = mathutils.Vector((0, 0, 1))
    return C + N * (mk["taille"][2] / 2 + 0.012), R, U, N, mk["taille"]


# l'enseigne « SHOP » (police propre et moderne, capitales espacées, or lumineux)
C = mathutils.Vector(monde(0, 0.37, 16.9))
texte("Apercu_SHOP", "SHOP", C, mathutils.Vector(dir_monde(1, 0, 0)), mathutils.Vector((0, 0, 1)),
      mathutils.Vector(dir_monde(0, 1, 0)), 9.0, 1.7, (238, 214, 170), 1.6, espace=1.3)

# l'écran : une diapositive (ici : la CHRISTMAS CRATE ; dans le jeu, les vraies offres défilent)
C, R, U, N, t = repere_marqueur("Marqueur_Boutique_Ecran")
L_, H_ = t[0], t[1]
fond = bpy.data.materials.new("R_ecran_fond")
fond.use_nodes = True
ntf = fond.node_tree
ntf.nodes.clear()
o = ntf.nodes.new("ShaderNodeOutputMaterial")
e = ntf.nodes.new("ShaderNodeEmission")
tcf = ntf.nodes.new("ShaderNodeTexCoord")
gr = ntf.nodes.new("ShaderNodeTexGradient")
gr.gradient_type = "LINEAR"
crf = ntf.nodes.new("ShaderNodeValToRGB")
crf.color_ramp.elements[0].color = (lin(60), lin(12), lin(28), 1)
crf.color_ramp.elements[1].color = (lin(16), lin(20), lin(40), 1)
ntf.links.new(tcf.outputs["UV"], gr.inputs["Vector"])
ntf.links.new(gr.outputs["Fac"], crf.inputs["Fac"])
ntf.links.new(crf.outputs["Color"], e.inputs["Color"])
e.inputs["Strength"].default_value = 1.0
ntf.links.new(e.outputs[0], o.inputs["Surface"])
plaque("Apercu_Ecran_Fond", C, R, U, N, L_, H_, fond, decal=-0.004)
img = os.path.join(CAISSES, "Noel", "icone_Noel.png")
if os.path.exists(img):
    mi = bpy.data.materials.new("R_ecran_img")
    mi.use_nodes = True
    nti = mi.node_tree
    nti.nodes.clear()
    o = nti.nodes.new("ShaderNodeOutputMaterial")
    e = nti.nodes.new("ShaderNodeEmission")
    ti = nti.nodes.new("ShaderNodeTexImage")
    ti.image = bpy.data.images.load(img)
    ti.extension = "CLIP"
    tr = nti.nodes.new("ShaderNodeBsdfTransparent")
    mx = nti.nodes.new("ShaderNodeMixShader")
    nti.links.new(ti.outputs["Color"], e.inputs["Color"])
    e.inputs["Strength"].default_value = 1.1
    nti.links.new(ti.outputs["Alpha"], mx.inputs[0])
    nti.links.new(tr.outputs[0], mx.inputs[1])
    nti.links.new(e.outputs[0], mx.inputs[2])
    nti.links.new(mx.outputs[0], o.inputs["Surface"])
    plaque("Apercu_Ecran_Image", C - R * L_ * 0.25 + U * H_ * 0.02, R, U, N, H_ * 0.82, H_ * 0.82, mi, decal=0.004)
texte("Apercu_Ecran_Tag", "WINTER 2026", C + R * L_ * 0.2 + U * H_ * 0.3, R, U, N, L_ * 0.26, H_ * 0.08, (255, 120, 120), 2.0)
texte("Apercu_Ecran_Titre", "CHRISTMAS CRATE", C + R * L_ * 0.2 + U * H_ * 0.12, R, U, N, L_ * 0.48, H_ * 0.16,
      (255, 255, 255), 2.0)
texte("Apercu_Ecran_Sous", "Only 100 HOLLYQUILL in the whole game", C + R * L_ * 0.2 - U * H_ * 0.04, R, U, N, L_ * 0.46,
      H_ * 0.07, (200, 210, 235), 1.6)
plaque("Apercu_Ecran_Prix", C + R * L_ * 0.2 - U * H_ * 0.24, R, U, N, L_ * 0.2, H_ * 0.15,
       emission("R_ecran_prix", (255, 196, 70), 1.6), decal=0.004)
texte("Apercu_Ecran_PrixT", "R$ 799", C + R * L_ * 0.2 - U * H_ * 0.24 + N * 0.006, R, U, N, L_ * 0.16, H_ * 0.09,
      (40, 30, 10), 1.0)
for k in range(6):
    plaque("Apercu_Ecran_Point%d" % k, C + R * L_ * (-0.075 + 0.03 * k) - U * H_ * 0.43, R, U, N,
           L_ * (0.022 if k else 0.04), H_ * 0.022, emission("R_point%d" % (k == 0), (255, 214, 140) if k == 0 else (120, 130, 160), 1.6),
           decal=0.004)

# la vedette : la CHRISTMAS CRATE (Noël) qui flotte et tourne dans l'anneau
caisse("Noel", "Marqueur_Boutique_Vedette", tourne_deg=-24.0, en_bas=False)
# colonne de lumière douce sous la vedette (Beam du code)
vp = monde(*MARQ["Marqueur_Boutique_Vedette"]["p"])
cb = bmesh.new()
bmesh.ops.create_cone(cb, cap_ends=False, segments=40, radius1=1.45, radius2=1.75, depth=2.0)
me = bpy.data.meshes.new("Apercu_Colonne")
cb.to_mesh(me)
cb.free()
col_ob = lier(bpy.data.objects.new("Apercu_Colonne", me))
col_ob.location = (vp[0], vp[1], G["VED_HAUT"] + 1.0)
mc = bpy.data.materials.new("R_colonne")
mc.use_nodes = True
ntc = mc.node_tree
ntc.nodes.clear()
o = ntc.nodes.new("ShaderNodeOutputMaterial")
e = ntc.nodes.new("ShaderNodeEmission")
e.inputs["Color"].default_value = (1.0, 0.62, 0.2, 1)
e.inputs["Strength"].default_value = 1.2
tr = ntc.nodes.new("ShaderNodeBsdfTransparent")
mx = ntc.nodes.new("ShaderNodeMixShader")
tcc = ntc.nodes.new("ShaderNodeTexCoord")
sepc = ntc.nodes.new("ShaderNodeSeparateXYZ")
mth = ntc.nodes.new("ShaderNodeMapRange")
mth.inputs["From Min"].default_value = -1.0
mth.inputs["From Max"].default_value = 1.0
mth.inputs["To Min"].default_value = 0.82
mth.inputs["To Max"].default_value = 1.0
ntc.links.new(tcc.outputs["Object"], sepc.inputs[0])
ntc.links.new(sepc.outputs["Z"], mth.inputs["Value"])
ntc.links.new(mth.outputs["Result"], mx.inputs[0])
ntc.links.new(e.outputs[0], mx.inputs[1])
ntc.links.new(tr.outputs[0], mx.inputs[2])
ntc.links.new(mx.outputs[0], o.inputs["Surface"])
me.materials.append(mc)
col_ob.visible_shadow = False

# présentoirs : 2 caisses à gauche, 2 revolvers (couleurs RGX) à droite
caisse("Vault", "Marqueur_Boutique_Etagere_G1", tourne_deg=14.0)
caisse("Bounty", "Marqueur_Boutique_Etagere_G2", tourne_deg=14.0)
revolver("Marqueur_Boutique_Etagere_D1", teinte=(255, 120, 130))
revolver("Marqueur_Boutique_Etagere_D2", teinte=(150, 190, 255))

# ---------------------------------------------------------------------------------------------------------
# caméras et rendus
# ---------------------------------------------------------------------------------------------------------
cam = lier(bpy.data.objects.new("Apercu_Camera", bpy.data.cameras.new("Apercu_Camera")))
sc.camera = cam
cam.data.clip_end = 2000
cam.data.sensor_fit = "VERTICAL"


def vue(nom, pos, cible, fov_v):
    cam.location = pos
    d = mathutils.Vector(cible) - mathutils.Vector(pos)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.angle_y = math.radians(fov_v)
    sc.render.filepath = os.path.join(REND, nom)
    bpy.ops.render.render(write_still=True)
    print("rendu", nom)


# (Roblox : FieldOfView = angle VERTICAL, 70 par défaut : capteur « VERTICAL » ici)
toutes = not VUES
if toutes or "face" in VUES:
    vue("face.png", monde(0, 18.5, 6.0), monde(0, -2.0, 9.2), 58)
if toutes or "trois_quarts" in VUES:
    vue("trois_quarts.png", monde(-15.5, 15.0, 6.2), monde(1.0, -2.5, 8.0), 55)
if toutes or "vedette" in VUES:
    vue("vedette.png", monde(3.2, 5.5, 5.6), monde(-0.2, -3.0, 5.0), 34)
if toutes or "de_loin" in VUES:
    # depuis une apparition (v4 : Marqueur_Spawn_2 en (6,58 ; 3,8)), caméra d'un joueur (~6,5 de haut, FOV 70)
    vue("de_loin.png", (6.58, 3.8, 6.5), monde(0, -1.0, 8.5), 70)
if "cote" in VUES:
    vue("cote.png", monde(13.5, 8.0, 6.0), monde(-2.0, -3.0, 7.0), 55)
