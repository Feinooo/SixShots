"""
SIX SHOTS — « WATER GUN » : version JEU (Roblox) du modèle construit par build_watergun.py.

    blender -b --factory-startup -P export_watergun.py

Ce que ça fait :
  1. reconstruit l'arme (build_watergun.py) depuis le modèle d'origine de Celio ;
  2. fige les modificateurs, triangule, regroupe les pièces par MOUVEMENT (Corps_Haut, Corps_Bas, Trigger, Pompe,
     Tambour) et sort à part ce qui est verre / eau / néon (une pièce Roblox par matière et par mouvement) ;
  3. déplie les pièces opaques sur UN atlas et cuit Couleur (avec occlusion ambiante), Rugosité, Métal en 1024 ;
  4. exporte watergun/WaterGun_Jeu.fbx (x10 : des pièces de taille normale dans Roblox, le serveur remet à
     l'échelle avec les marqueurs), les textures, et watergun/fiche_jeu.json (matières + points utiles à AnimsSkins).
"""
import bpy, bmesh, math, os, sys, json, runpy
import numpy as np
from mathutils import Vector, Matrix

ICI = os.path.dirname(os.path.abspath(__file__))
B = runpy.run_path(os.path.join(ICI, "build_watergun.py"), run_name="wg")
DOSSIER = B["DOSSIER"]
TEX_DIR = os.path.join(DOSSIER, "textures")
os.makedirs(TEX_DIR, exist_ok=True)
TEX_RES = 1024
FACTEUR = 10.0
ATLAS = ("Corps_Haut", "Corps_Bas", "Trigger", "Pompe", "Piston")   # (rework 2026-12-09 : Piston à la place du Tambour)
NB_FLUX = 6   # le canal lumineux de la culasse est coupé en segments Flux_1 (côté boule) ... Flux_6 (côté buse)
FIXES = ("Corps_Haut", "Corps_Bas")

bpy.context.scene.name = "WaterGun"      # en arrière-plan : on travaille dans la scène du contexte
sc, cols, info = B["construire"]()
assert sc == bpy.context.scene
vl = bpy.context.view_layer
col = cols["WaterGun"]


def actif(objs):
    for o in vl.objects:
        o.select_set(False)
    for o in objs:
        o.hide_viewport = False
        o.hide_set(False)
        o.select_set(True)
    vl.objects.active = objs[0]


# ---------------------------------------------------------------- 1. figer les pièces
figes = []
for o in list(col.objects):
    if o.type != "MESH":
        continue
    o.hide_viewport = False
    for m in list(o.modifiers):
        if m.name.startswith("Beaute"):
            o.modifiers.remove(m)
    if not o.name.startswith("Marqueur"):
        if not any(m.type == "WEIGHTED_NORMAL" for m in o.modifiers):
            w = o.modifiers.new("Normales", "WEIGHTED_NORMAL")
            w.keep_sharp = True
        t = o.modifiers.new("Tri", "TRIANGULATE")
        t.min_vertices = 4
        try:
            t.keep_custom_normals = True
        except Exception:
            pass
dg = bpy.context.evaluated_depsgraph_get()
for o in list(col.objects):
    if o.type != "MESH":
        continue
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    n = bpy.data.objects.new("F_" + o.name, me)
    n["groupe"] = o.get("groupe", o.name)
    figes.append(n)
for o in list(col.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for n in figes:
    col.objects.link(n)

# les fonds lumineux (matériau Aqua) des pièces de l'atlas deviennent la pièce néon « Lueur_Corps »
aqua = B["MAT"]["Aqua"]
for n in list(figes):
    if n["groupe"] in ATLAS and aqua.name in [m.name for m in n.data.materials if m] and len(n.data.materials) > 1:
        avant = set(col.objects)
        actif([n])
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.separate(type="MATERIAL")
        bpy.ops.object.mode_set(mode="OBJECT")
        for x in set(col.objects) - avant:
            x["groupe"] = n["groupe"]
            figes.append(x)
        for x in [n] + list(set(col.objects) - avant):
            mats = [m.name for m in x.data.materials if m]
            pris = {x.data.materials[p.material_index].name for p in x.data.polygons}
            if pris == {aqua.name}:
                x["groupe"] = "Lueur_Corps"
                x["flux"] = True

# (rework 2026-12-09) le canal lumineux de la culasse -> NB_FLUX segments le long du canon : au tir, une impulsion de
# lumière part de la boule et court jusqu'à la buse (on VOIT l'eau circuler du réservoir vers le bout du canon)
for x in [o for o in list(figes) if o.get("flux")]:
    ys = [p.center.y for p in x.data.polygons]
    y0, y1 = min(ys), max(ys)
    for i in range(NB_FLUX):
        # Flux_1 = le plus en arrière (y grand, près de la boule), Flux_NB = le plus en avant (près de la buse)
        hi = y1 - (y1 - y0) * i / NB_FLUX + 1e-6
        lo = y1 - (y1 - y0) * (i + 1) / NB_FLUX - 1e-6
        bm = bmesh.new()
        bm.from_mesh(x.data)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not (lo <= f.calc_center_median().y <= hi)], context="FACES")
        if not bm.faces:
            bm.free()
            continue
        me = bpy.data.meshes.new("Flux_%d" % (i + 1))
        bm.to_mesh(me)
        bm.free()
        for m in x.data.materials:
            me.materials.append(m)
        s = bpy.data.objects.new("Flux_%d" % (i + 1), me)
        s.matrix_world = x.matrix_world
        s["groupe"] = "Flux_%d" % (i + 1)
        col.objects.link(s)
        figes.append(s)
    figes.remove(x)
    bpy.data.objects.remove(x, do_unlink=True)

groupes = {}
for n in figes:
    groupes.setdefault(n["groupe"], []).append(n)
FINAUX = {}
for g, objs in groupes.items():
    actif(objs)
    if len(objs) > 1:
        bpy.ops.object.join()
    j = vl.objects.active
    j.name = j.data.name = g
    FINAUX[g] = j
tris = {g: len(o.data.polygons) for g, o in FINAUX.items() if not g.startswith("Marqueur")}
print("PIECES :", len(tris), "| triangles :", sum(tris.values()))
for g in sorted(tris, key=lambda x: -tris[x])[:12]:
    print("   ", g, tris[g])

# ---------------------------------------------------------------- 2. atlas UV
TEX_OBJS = [FINAUX[g] for g in ATLAS]
actif(TEX_OBJS)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.004, area_weight=0.0,
                         correct_aspect=True, scale_to_bounds=False)
try:
    bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, margin=0.005)
except TypeError:
    bpy.ops.uv.pack_islands(rotate=True, margin=0.005)
bpy.ops.object.mode_set(mode="OBJECT")

# ---------------------------------------------------------------- 3. cuisson
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 8
TEX_MATS = []
for o in TEX_OBJS:
    for m in o.data.materials:
        if m and m not in TEX_MATS:
            TEX_MATS.append(m)


def principled(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def image(nom, non_couleur):
    img = bpy.data.images.new(nom, TEX_RES, TEX_RES, alpha=False)
    img.colorspace_settings.name = "Non-Color" if non_couleur else "sRGB"
    for m in TEX_MATS:
        n = m.node_tree.nodes
        tex = n.get("WG_Bake") or n.new("ShaderNodeTexImage")
        tex.name = "WG_Bake"
        tex.image = img
        n.active = tex
    return img


def pixels(img):
    a = np.empty(TEX_RES * TEX_RES * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(TEX_RES, TEX_RES, 4)


cuits = {}
for nom, canal, nc in (("Couleur", "Base Color", False), ("Metal", "Metallic", True), ("Rugosite", "Roughness", True)):
    img = image("WG_" + nom, nc)
    sauv = []
    for m in TEX_MATS:
        n, l = m.node_tree.nodes, m.node_tree.links
        b = principled(m)
        out = next(x for x in n if x.type == "OUTPUT_MATERIAL" and x.is_active_output)
        e = n.new("ShaderNodeEmission")
        src = b.inputs[canal]
        if src.is_linked:
            l.new(src.links[0].from_socket, e.inputs["Color"])
        else:
            v = src.default_value
            e.inputs["Color"].default_value = tuple(v) if hasattr(v, "__len__") else (v, v, v, 1)
        l.new(e.outputs[0], out.inputs["Surface"])
        sauv.append((m, b, out, e))
    actif(TEX_OBJS)
    bpy.ops.object.bake(type="EMIT", margin=8, use_clear=True)
    for m, b, out, e in sauv:
        m.node_tree.links.new(b.outputs[0], out.inputs["Surface"])
        m.node_tree.nodes.remove(e)
    cuits[nom] = pixels(img)
    print("cuit :", nom)

# occlusion ambiante : corps fixes ensemble (ils se font de l'ombre), pièces mobiles chacune seule
sc.cycles.samples = 48
try:
    sc.world.light_settings.distance = 0.03
except Exception:
    pass
img_ao = image("WG_AO", True)
premier = True
for lot in ([FINAUX[g] for g in FIXES],) + tuple([FINAUX[g]] for g in ATLAS if g not in FIXES):
    for o in col.objects:
        o.hide_render = o not in lot
    actif(lot)
    bpy.ops.object.bake(type="AO", margin=8, use_clear=premier)
    premier = False
for o in col.objects:
    o.hide_render = False
ao = pixels(img_ao)[:, :, 0:1]
ao = np.clip((ao - 0.25) / 0.75, 0, 1) ** 0.9
couleur = cuits["Couleur"].copy()
couleur[:, :, :3] *= (0.42 + 0.58 * ao)
# sRGB linéaire -> affichage : l'image « sRGB » de Blender stocke des pixels linéaires, save() fait la conversion
fichiers = {}
for nom, tab, nc in (("WG_Color", couleur, False), ("WG_Metalness", cuits["Metal"], True), ("WG_Roughness", cuits["Rugosite"], True)):
    img = bpy.data.images.new(nom, TEX_RES, TEX_RES, alpha=False)
    img.colorspace_settings.name = "Non-Color" if nc else "sRGB"
    img.pixels.foreach_set(tab.astype(np.float32).ravel())
    f = os.path.join(TEX_DIR, nom + ".png")
    img.filepath_raw = f
    img.file_format = "PNG"
    img.save()
    fichiers[nom] = f
    print("texture :", f)
for m in TEX_MATS:
    x = m.node_tree.nodes.get("WG_Bake")
    if x:
        m.node_tree.nodes.remove(x)

# ---------------------------------------------------------------- 4. fiche pour le jeu
P = B["PALETTE"]


def matiere(nom):
    if nom in ATLAS:
        return {"type": "atlas"}
    if nom.startswith("Reservoir_Verre"):
        return {"type": "verre", "couleur": [214, 244, 255], "transparence": 0.72, "reflet": 0.12}
    if nom.startswith("Eau_"):
        return {"type": "eau", "couleur": [255, 255, 255], "reflet": 0.1}
    if nom.startswith("Lueur") or nom.startswith("Flux_"):
        return {"type": "neon", "couleur": list(P["Aqua"])}
    if nom.startswith("Eclat"):
        return {"type": "neon", "couleur": [255, 255, 255], "transparence": 0.2}
    if nom == "Ressort":
        return {"type": "metal", "couleur": list(P["Chrome"]), "reflet": 0.3}
    if nom.startswith("Crete"):
        # (rework) résine bleue opaque : la boule reste la seule zone d'eau de l'arme
        return {"type": "plastique", "couleur": [24, 132, 230], "reflet": 0.12}
    return {"type": "repere"}


def v3(v):
    return [round(v.x, 5), round(v.y, 5), round(v.z, 5)]


fiche = {
    "note": "coordonnées Blender en mètres (X = flanc gauche vu par le joueur, -Y = avant, Z = haut) ; le FBX est x%g" % FACTEUR,
    "pieces": {g: matiere(g) for g in sorted(FINAUX)},
    "triangles": tris,
    "points": {
        "prise": v3(B["PRISE"]), "bout": v3(info["Bout"]),
        "reservoir": v3(B["RES_C"]), "rayon_verre": B["RES_R"], "rayon_eau": B["EAU_R"], "fond_x": B["FOND_X"] + B["FOND_E"],
        "bulle_d": B["BULLE_D"], "bulles": [list(x) for x in B["BULLES"]],
        "remplissage": [round(x, 4) for x in B["REMPLISSAGE"]],
        "tambour_axe": [0, round((B["TAMB_Y0"] + B["TAMB_Y1"]) / 2, 5), B["TAMB_Z"]],
        "piston_y": {"plein": B["PIST_PLEIN_Y"], "vide": B["PIST_VIDE_Y"], "demi": B["PIST_DEMI"]},
        "ressort_y": [round(B["PIST_PLEIN_Y"] + B["PIST_DEMI"], 5), round(B["RESSORT_Y1"], 5)],
        "flux": NB_FLUX,
        "pompe_y": [B["POMPE_Y0"], B["POMPE_Y1"]],
        "detente": v3((info["Detente"][0] + info["Detente"][1]) / 2), "detente_haut": round(info["Detente"][1].z, 5),
        "crete": [v3(info["Crete"][0]), v3(info["Crete"][1])],
    },
}
json.dump(fiche, open(os.path.join(DOSSIER, "fiche_jeu.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# ---------------------------------------------------------------- 5. export FBX (x10, cuit dans les maillages)
S = Matrix.Scale(FACTEUR, 4)
for o in FINAUX.values():
    o.data.transform(S)
    o.data.update()
actif(list(FINAUX.values()))
fbx = os.path.join(DOSSIER, "WaterGun_Jeu.fbx")
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False,
                         mesh_smooth_type="FACE", use_tspace=True, apply_unit_scale=True, colors_type="SRGB",
                         apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP")
print("EXPORT :", fbx, os.path.getsize(fbx), "octets")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(DOSSIER, "WaterGun_Jeu.blend"))
print("FINI")
