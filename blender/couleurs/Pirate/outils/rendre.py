# -*- coding: utf-8 -*-
"""
RENDUS sur le VRAI modèle (.fbx du jeu) : vue du jeu (même caméra que l'arme tenue à la hanche, recadrée sur l'arme) + profil gauche.
  blender -b --factory-startup -P rendre.py -- <liste.json>
liste.json = [ {"base": "Kraken", "sortie": ".../x", "cartes": {couleur, metal, rugosite, normale}, "unis": {motif: {couleur, transparence?}},
                "sommets": {...}? }, ... ]  -> <sortie>_jeu.png et <sortie>_profil.png (fond transparent, 560x420)
EEVEE, peu d'échantillons. Lumière neutre : ciel clair en dégradé + soleil (ce que fait Roblox dehors), sans courbe de couleur.
"""
import sys, os, json, math
sys.dont_write_bytecode = True
import bpy
import numpy as np
from mathutils import Vector, Matrix
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from sources import SOURCES, uni_de
L, H = 560, 420
GROS = float(os.environ.get("COUL_GROS", "1"))            # contrôle de près : COUL_GROS=2.5
s = None


def lin(c):
    return tuple((v / 255 / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in c[:3])


def nouveau(nom):
    m = bpy.data.materials.new(nom); m.use_nodes = True
    n = m.node_tree.nodes; n.clear()
    o = n.new("ShaderNodeOutputMaterial")
    return m, n, m.node_tree.links, o


def mat_atlas(cartes):
    m, n, l, o = nouveau("Atlas")
    b = n.new("ShaderNodeBsdfPrincipled"); l.new(b.outputs[0], o.inputs[0])

    def tex(f, nc):
        t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f, check_existing=False)
        t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        return t.outputs[0]
    l.new(tex(cartes["couleur"], False), b.inputs["Base Color"])
    l.new(tex(cartes["metal"], True), b.inputs["Metallic"])
    l.new(tex(cartes["rugosite"], True), b.inputs["Roughness"])
    if os.path.exists(cartes["normale"]):
        nm = n.new("ShaderNodeNormalMap"); l.new(tex(cartes["normale"], True), nm.inputs["Color"]); l.new(nm.outputs[0], b.inputs["Normal"])
    return m


def gris_aile(srgb):
    """aile neutre du Mosquito (Mosquito/Ailes_Neutres.fbx) : le dégradé peint d'origine en gris clair, pour que la couleur de la pièce fasse tout"""
    y = 0.2126 * srgb[0] + 0.7152 * srgb[1] + 0.0722 * srgb[2]           # 0,19 (racine) à 0,45 (milieu), sRGB 0..1
    return 0.70 + 0.30 * min(1.0, max(0.0, (y - 0.19) / 0.22))


def mat_aile(typ, coul, transp, neutre):
    m, n, l, o = nouveau("Aile")
    b = n.new("ShaderNodeBsdfPrincipled"); l.new(b.outputs[0], o.inputs[0])
    a = n.new("ShaderNodeVertexColor"); a.layer_name = "Gris" if neutre else "Col"; src = a.outputs[0]
    if neutre:
        x = n.new("ShaderNodeVectorMath"); x.operation = "MULTIPLY"; l.new(src, x.inputs[0]); x.inputs[1].default_value = lin(coul); src = x.outputs[0]
    l.new(src, b.inputs["Base Color"]); l.new(src, b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.10 if typ == "membrane" else 0.18
    b.inputs["Roughness"].default_value = 0.16 if typ == "membrane" else 0.36
    if typ == "membrane":
        b.inputs["Alpha"].default_value = 1 - (0.52 if transp is None else transp)
        try:
            m.surface_render_method = "BLENDED"; m.use_transparency_overlap = False
        except Exception:
            pass
    return m


def ouvrir_ailes(objs, deg):
    """Mosquito : ailes ouvertes à « deg » d'après sa fiche.json (lecture seule) ; renvoie de quoi les remettre"""
    F = json.load(open(os.path.join(os.path.dirname(SOURCES["Mosquito"]["fbx"]), "fiche.json"), encoding="utf-8")); avant = []
    for p in F["pivots"]:
        if p["role"] == "aile":
            c = Vector(p["point"]); T = Matrix.Translation(c) @ Matrix.Rotation(math.radians(deg - p["pose_deg"]), 4, Vector(p["axe"])) @ Matrix.Translation(-c)
            for o in objs:
                if o.name.split(".")[0] in p["pieces"]:
                    avant.append((o, o.matrix_world.copy())); o.matrix_world = T @ o.matrix_world
    bpy.context.view_layer.update()
    return avant


def mat_uni(typ, coul, transp=None, sommets=None, neutre=False):
    if typ in ("membrane", "nervure"):
        return mat_aile(typ, coul, transp, neutre)
    m, n, l, o = nouveau("Uni")
    if typ == "neon":
        e = n.new("ShaderNodeEmission"); e.inputs[0].default_value = (*lin(coul), 1); e.inputs[1].default_value = 1.0
        l.new(e.outputs[0], o.inputs[0]); return m
    b = n.new("ShaderNodeBsdfPrincipled"); l.new(b.outputs[0], o.inputs[0])
    if typ == "sommets":          # eau du Water Gun : couleurs de sommet, recolorées par (sombre, moyen, clair) selon la luminosité
        a = n.new("ShaderNodeVertexColor"); a.layer_name = "Col"
        if sommets:
            bw = n.new("ShaderNodeRGBToBW"); l.new(a.outputs[0], bw.inputs[0])
            r = n.new("ShaderNodeValToRGB"); l.new(bw.outputs[0], r.inputs[0])
            st = sommets["rampe"]
            while len(r.color_ramp.elements) < len(st):
                r.color_ramp.elements.new(0.5)
            for k, (p, c) in enumerate(st):
                r.color_ramp.elements[k].position = p; r.color_ramp.elements[k].color = (*lin(c), 1)
            src = r.outputs[0]
        else:
            src = a.outputs[0]
        l.new(src, b.inputs["Base Color"]); l.new(src, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.35
        b.inputs["Roughness"].default_value = 0.2
        return m
    b.inputs["Base Color"].default_value = (*lin(coul), 1)
    if typ == "oeil":
        b.inputs["Roughness"].default_value = 0.14; b.inputs["Emission Color"].default_value = (*lin(coul), 1); b.inputs["Emission Strength"].default_value = 0.35
        return m
    b.inputs["Metallic"].default_value = 0.9 if typ == "metal" else 0.0
    b.inputs["Roughness"].default_value = 0.35 if typ != "verre" else 0.08
    if typ == "verre":
        b.inputs["Alpha"].default_value = 1 - (transp if transp is not None else 0.62)
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    return m


def scene():
    global s
    s = bpy.context.scene
    for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            s.render.engine = e; break
        except TypeError:
            continue
    s.eevee.taa_render_samples = 24
    s.render.film_transparent = True
    s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"
    s.view_settings.view_transform = "Standard"; s.view_settings.look = "None"
    w = bpy.data.worlds.new("Ciel"); s.world = w; w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links; n.clear()
    o = n.new("ShaderNodeOutputWorld"); bg = n.new("ShaderNodeBackground"); l.new(bg.outputs[0], o.inputs[0])
    tc = n.new("ShaderNodeTexCoord"); sp = n.new("ShaderNodeSeparateXYZ"); r = n.new("ShaderNodeValToRGB"); mr = n.new("ShaderNodeMapRange")
    l.new(tc.outputs["Generated"], sp.inputs[0]); l.new(sp.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = -1; l.new(mr.outputs[0], r.inputs[0])
    l.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.95
    el = r.color_ramp.elements
    el[0].position, el[0].color = 0.30, (0.13, 0.125, 0.12, 1); el[1].position, el[1].color = 1.0, (0.36, 0.50, 0.78, 1)
    for p, c in ((0.485, (0.24, 0.235, 0.23, 1)), (0.51, (0.86, 0.90, 0.96, 1)), (0.68, (0.55, 0.68, 0.90, 1))):
        e = el.new(p); e.color = c
    def soleil(nom, f, rot, ang, coul):
        d = bpy.data.lights.new(nom, "SUN"); d.energy = f; d.angle = ang; d.color = coul; o = bpy.data.objects.new(nom, d); s.collection.objects.link(o)
        o.rotation_euler = [math.radians(a) for a in rot]
    soleil("Soleil", 2.6, (42, 0, 60), 0.10, (1, 0.96, 0.90)); soleil("Appoint", 0.55, (70, 0, -70), 0.5, (0.85, 0.92, 1))


def centre(o):
    return sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8


def camera(nom, M, fov, objs):
    """caméra fixée (M, champ vertical 80°) puis recadrée sur l'arme par décalage d'optique : la perspective reste celle du jeu"""
    cd = bpy.data.cameras.new(nom); co = bpy.data.objects.new(nom, cd); s.collection.objects.link(co)
    co.matrix_world = M; cd.clip_start = 0.001; cd.clip_end = 1000
    inv = M.inverted(); xs, ys = [], []
    for o in objs:
        for v in o.data.vertices:
            p = inv @ (o.matrix_world @ v.co)
            if p.z < -1e-4:
                xs.append(p.x / -p.z); ys.append(p.y / -p.z)
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    larg = max(x1 - x0, (y1 - y0) * L / H) * 1.08
    cd.sensor_fit = "HORIZONTAL"; cd.angle_x = 2 * math.atan(larg / 2)
    cd.shift_x = (x0 + x1) / 2 / larg; cd.shift_y = (y0 + y1) / 2 / larg
    return co


def charger(base):
    global s
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene()
    bpy.ops.import_scene.fbx(filepath=SOURCES[base]["fbx"])
    objs = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("Marqueur")]
    rep = {o.name.split("_")[1].split(".")[0]: centre(o) for o in bpy.data.objects if o.name.startswith("Marqueur_") and o.type in ("MESH", "EMPTY")}
    for o in bpy.data.objects:       # Water Gun : 7 niveaux d'eau dans le modèle, le jeu n'en montre qu'un (ici : plein)
        if o.name.startswith("Marqueur") or (o.name.startswith("Eau_") and not o.name.endswith("_6")):
            o.hide_render = True
    prise, bout, haut = rep["Prise"], rep["Bout"], (rep["Haut"] - rep["Prise"]).normalized()
    av = bout - prise; av = av - haut * av.dot(haut); k = 2.3 / av.length; av.normalize()
    droite = av.cross(haut)
    # repère du jeu (X droite, Y haut, -Z devant), en studs, posé sur la prise
    B = Matrix(((droite.x / k, haut.x / k, -av.x / k, prise.x), (droite.y / k, haut.y / k, -av.y / k, prise.y), (droite.z / k, haut.z / k, -av.z / k, prise.z), (0, 0, 0, 1)))
    hanche = Matrix.Translation((1.05, -1.25, -2.6)) @ Matrix.Rotation(0.12, 4, "X") @ Matrix.Rotation(0.24, 4, "Y") @ Matrix.Rotation(0.16, 4, "Z")
    if base == "HollyquillCouteau":
        hanche = Matrix.Translation((0.9, -0.9, -2.2)) @ Matrix.Rotation(0.5, 4, "X") @ Matrix.Rotation(0.9, 4, "Y") @ Matrix.Rotation(0.5, 4, "Z")
    c = B @ hanche.inverted(); loc, rot, _ = c.decompose()
    jeu = camera("Jeu", Matrix.Translation(loc) @ rot.to_matrix().to_4x4(), 80, objs)
    # profil gauche (l'arme pointe vers la gauche), long objectif, léger dessus
    cen = (min((o.matrix_world @ v.co for o in objs for v in o.data.vertices), key=lambda p: p.dot(av)) + bout) / 2
    d = (-droite + haut * 0.10).normalized()
    pos = cen + d * (8.0 / k * 2.3)
    rot = (-d).to_track_quat("-Z", "Y") if abs(haut.z) > 0.9 else (-d).to_track_quat("-Z", "Z")
    profil = camera("Profil", Matrix.Translation(pos) @ rot.to_matrix().to_4x4(), 30, objs)
    ailes = None
    if base == "Pirate":               # 3e vue : le château arrière, de près
        d = Vector((0.42, 0.86, 0.42)).normalized(); pres = [o for o in objs if o.name.startswith(("Chien", "Lueur_Vitrail", "Barillet"))]
        pos = sum((centre(o) for o in pres), Vector()) / len(pres) + d * (8.0 / k * 1.6)
        ailes = camera("Dos", Matrix.Translation(pos) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(), 30, pres)
        ailes.data.angle_x *= 1.35
        global DROITE
        d = (droite + haut * 0.10).normalized()
        DROITE = camera("Droite", Matrix.Translation(cen + d * (8.0 / k * 2.3)) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(), 30, objs)
    if base == "Mosquito":             # 3e vue : ailes grandes ouvertes (75°, inspection), de derrière à gauche et de haut
        for o in objs:
            if o.name.startswith(("Membrane_", "Nervure_")):
                src = o.data.color_attributes[0]; g = o.data.color_attributes.new("Gris", "FLOAT_COLOR", "CORNER")
                for x, y in zip(src.data, g.data):
                    v = lin([gris_aile(tuple(x.color_srgb)[:3]) * 255] * 3)[0]; y.color = (v, v, v, 1)
        avant = ouvrir_ailes(objs, 75)
        d = Vector((0.52, 0.80, 0.62)).normalized(); pos = cen + d * (8.0 / k * 2.3)
        ailes = camera("Ailes", Matrix.Translation(pos) @ (-d).to_track_quat("-Z", "Y").to_matrix().to_4x4(), 30, objs)
        for o, M in avant:
            o.matrix_world = M
        bpy.context.view_layer.update()
    return objs, jeu, profil, ailes


courant = None
for V in json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8")):
    if V["base"] != courant:
        objs, jeu, profil, ailes = charger(V["base"]); courant = V["base"]
    src = SOURCES[courant]
    cartes = {k: V.get("cartes", {}).get(k) or src[k] for k in ("couleur", "metal", "rugosite", "normale")}
    A = mat_atlas(cartes)
    unis = V.get("unis", {})
    for o in objs:
        u = uni_de(courant, o.name)
        if u:
            motif, coul, typ = u
            sp, transp = None, None
            for mo, d in unis.items():
                if (mo.startswith("*") and o.name.endswith(mo[1:])) or (not mo.startswith("*") and o.name.startswith(mo)):
                    coul = d.get("couleur", coul); transp = d.get("transparence"); break
            if typ == "sommets":
                sp = V.get("sommets")
            m = mat_uni(typ, coul, transp, sp, bool(unis))
        else:
            m = A
        o.data.materials.clear(); o.data.materials.append(m)
    os.makedirs(os.path.dirname(V["sortie"]), exist_ok=True)
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = int(L * GROS), int(H * GROS), 100
    lum = V.get("lumieres") or (json.load(open(os.path.join(os.path.dirname(src["fbx"]), "fiche.json"), encoding="utf-8"))["lumieres"] if courant in ("Mosquito", "Pirate") else None)

    def ouvrir_sabords(serie):
        F = json.load(open(os.path.join(os.path.dirname(src["fbx"]), "fiche.json"), encoding="utf-8")); avant = []
        for p in F["pivots"]:
            if int(p["pieces"][0][-1]) <= serie:
                c = Vector(p["point"]); T = Matrix.Translation(c) @ Matrix.Rotation(math.radians(75), 4, Vector(p["axe"])) @ Matrix.Translation(-c)
                for o in objs:
                    if o.name.split(".")[0] in p["pieces"]:
                        avant.append((o, o.matrix_world.copy())); o.matrix_world = T @ o.matrix_world
        bpy.context.view_layer.update()
        return avant

    def eclairer_pirate(serie):
        """fenêtres et sabords allumés jusqu'à « serie » (plein feu à 5), filet et silex de la malédiction"""
        mel = lambda a, b, t: [x + (y - x) * t for x, y in zip(a, b)]
        t, m = lum["tresor"], lum["maudit"]
        for o in objs:
            n = o.name.split(".")[0]
            if n.startswith(("Lueur_Vitrail", "Lueur_Sabord")):
                o.data.materials[0] = mat_uni("neon", t["eteint"] if int(n[-1]) > serie else t["plein_feu"] if serie >= 5 else t["allume"])
            elif n.startswith("Barillet_Halo"):
                o.data.materials[0] = mat_uni("neon", t["allume"])
            elif n.startswith("Lueur_Gravure"):
                o.data.materials[0] = mat_uni("neon", mel(m["eteint"], m["allume"], 0.75 if serie >= 5 else 0.15))
            elif n.startswith("Chien_Silex"):
                o.data.materials[0] = mat_uni("neon", m["allume"])

    def eclairer(serie, vif):
        """Mosquito : « serie » bandes du thorax allumées (0 à 5), le reste éteint ; vif = plein feu (5 kills)"""
        for o in objs:
            if o.name.startswith(("Lueur_", "Barillet_Serum")):
                k = int(o.name.split(".")[0][-1]) if o.name.startswith("Lueur_Thorax") else 0
                o.data.materials[0] = mat_uni("neon", lum["eteint"] if k > serie else lum["plein_feu"] if vif else lum["allume"])
    for nom, cam in (("jeu", jeu), ("profil", profil)):
        avant = []
        if courant == "Pirate":
            k_ = 0 if nom == "jeu" else 5
            eclairer_pirate(k_); avant = ouvrir_sabords(k_)
        elif lum:
            eclairer(5 if nom == "jeu" else 2, False)
        s.camera = cam; s.render.filepath = V["sortie"] + "_%s.png" % nom
        bpy.ops.render.render(write_still=True)
        for o, M in avant:
            o.matrix_world = M
    if ailes and courant == "Pirate":
        eclairer_pirate(2); s.camera = DROITE; s.render.filepath = V["sortie"] + "_droite.png"; bpy.ops.render.render(write_still=True)
        eclairer_pirate(3); avant = ouvrir_sabords(3); s.camera = ailes; s.render.filepath = V["sortie"] + "_dos.png"
        bpy.ops.render.render(write_still=True)
        for o, M in avant:
            o.matrix_world = M
    elif ailes:
        eclairer(5, True); avant = ouvrir_ailes(objs, 75); s.camera = ailes; s.render.filepath = V["sortie"] + "_ailes.png"
        bpy.ops.render.render(write_still=True)
        for o, M in avant:
            o.matrix_world = M
    print("RENDU", V["sortie"])
