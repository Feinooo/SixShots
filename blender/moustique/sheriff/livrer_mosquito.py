# -*- coding: utf-8 -*-
"""
Dernière étape de build_mosquito.py (MQ_ETAPES=tout, arrière-plan, exécutée dans SON espace de noms) :
atlas UV -> 5 cartes 2048 -> FBX (couleurs de sommet comprises) -> triangles.txt -> .blend -> rendus finals.
MQ_RENDUS = liste de rendus (virgules) ou « tout » (défaut) ou « 0 ». MQ_ECH = échantillons (défaut : qualité finale).
"""
import numpy as np


def cuire_masques(objs, res=2048):
    """Mosquito_Masques.png : rouge = laque, vert = argent, bleu = acier. Même UV, valeurs brutes. La zone est écrite dans l'entrée
    « Emission Color » (force 0) de chaque matière : elle suit donc exactement les bagues peintes."""
    s = SCENE
    CS["cycles"](8)
    s.render.bake.margin = 6
    cibles = textures_arme(objs)
    mats = []
    for o in cibles:
        for sl in o.material_slots:
            if sl.material not in mats:
                mats.append(sl.material)
    nom = ID + "_Masques"
    img = bpy.data.images.new(nom, res, res, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "Non-Color"
    remettre = []
    for m in mats:
        n, l, b = m.node_tree.nodes, m.node_tree.links, B["bsdf"](m)
        t = n.new("ShaderNodeTexImage")
        t.image = img
        for x in n:
            x.select = False
        t.select = True
        n.active = t
        out = next(x for x in n if x.type == "OUTPUT_MATERIAL" and x.is_active_output)
        avant = out.inputs["Surface"].links[0].from_socket
        e = n.new("ShaderNodeEmission")
        src = b.inputs["Emission Color"]
        if src.is_linked:
            l.new(src.links[0].from_socket, e.inputs["Color"])
        else:
            e.inputs["Color"].default_value = tuple(src.default_value)
        l.new(e.outputs[0], out.inputs["Surface"])
        remettre.append((m, avant, out, e, t))
    bpy.ops.object.select_all(action="DESELECT")
    for o in cibles:
        o.select_set(True)
    bpy.context.view_layer.objects.active = cibles[0]
    bpy.ops.object.bake(type="EMIT", margin=6, use_clear=True)
    for m, avant, out, e, t in remettre:
        m.node_tree.links.new(avant, out.inputs["Surface"])
        m.node_tree.nodes.remove(e)
        m.node_tree.nodes.remove(t)
    img.filepath_raw, img.file_format = os.path.join(D, nom + ".png"), "PNG"
    img.save()
    print("  bake Masques ->", img.filepath_raw)


def appliquer_cuit(objs):
    m = CS["mat_cuit"]("MQ_Cuit", D, ID)
    for o in textures_arme(objs):
        o.data.materials.clear()
        o.data.materials.append(m)
        for p in o.data.polygons:
            p.material_index = 0
    return m


def nettoyer_attributs(objs):
    """on ne garde que ce que lit Roblox : UV partout, « Col » sur les seules ailes, un unique matériau par pièce."""
    for b, o in objs.items():
        if o.type != "MESH":
            continue
        for a in [x.name for x in o.data.attributes if x.name in ("pu", "pv", "pf", "ile", "sl", "an", "sg")]:
            o.data.attributes.remove(o.data.attributes[a])
        for a in [x.name for x in o.data.color_attributes if not (SOMMETS(b) and x.name == "Col")]:
            o.data.color_attributes.remove(o.data.color_attributes[a])
        if SOMMETS(b):
            o.data.color_attributes.active_color = o.data.color_attributes["Col"]
            o.data.color_attributes.render_color_index = o.data.color_attributes.find("Col")


def exporter(objs, fichier):
    """mêmes réglages que commun_basique.exporter_fbx, plus les couleurs de sommet en sRGB (contrat §5.3)."""
    liste = [o for o in objs.values() if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in liste:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = liste[0]
    bpy.ops.export_scene.fbx(filepath=fichier, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=True,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP", colors_type="SRGB")
    print("EXPORT FBX :", fichier, os.path.getsize(fichier), "octets,", len(liste), "objets")


def lire_carte(nom):
    im = bpy.data.images.load(os.path.join(D, "%s_%s.png" % (ID, nom)), check_existing=False)
    im.colorspace_settings.name = "Non-Color"
    n = im.size[0]
    a = np.empty(n * n * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(n, n, 4)[..., :3]


def mesurer_cartes(objs):
    """couleurs réellement cuites, zone par zone (texels lus au centre des faces) : la laque ne doit jamais être un trou noir, les masques doivent être nets."""
    C_, M_, R_, Z_ = (lire_carte(n) for n in ("Couleur", "Metal", "Rugosite", "Masques"))
    n = C_.shape[0]
    px = []
    for o in textures_arme(objs):
        uv = o.data.uv_layers.active.data
        for p in o.data.polygons:
            u = sum((uv[i].uv for i in p.loop_indices), Vector((0, 0))) / len(p.loop_indices)
            px.append((min(n - 1, int(u.y * n)), min(n - 1, int(u.x * n)), p.area))
    j, i, ar = (np.array([p[q] for p in px]) for q in range(3))
    out, err = [], []
    for k, zone in enumerate(("laque", "argent", "acier")):
        m = Z_[j, i, k] > 0.8
        w = ar[m] / ar[m].sum()
        c = C_[j, i][m] * 255
        med = [float(np.median(c[:, q])) for q in range(3)]
        lum = c.mean(1)
        out.append("   %-7s %4.1f %% de la surface, sRGB médian (%d, %d, %d), métal %.2f, rugosité %.2f, part plus sombre que (30, 28, 38) : %.1f %%" % (
            (zone, 100 * ar[m].sum() / ar.sum()) + tuple(int(v + 0.5) for v in med) + (float(np.median(M_[j, i, 0][m])), float(np.median(R_[j, i, 0][m])), 100 * float(w[lum < 32].sum()))))
        if zone == "laque" and float(w[lum < 32].sum()) > 0.10:
            err.append("laque trop sombre sur plus de 10 %% de sa surface")
    return out, err


def tous_les_rendus(liste):
    veut = lambda n: liste == "tout" or n in liste.split(",")
    ech = int(os.environ.get("MQ_ECH", "0"))
    eg, ev = ech or 128, ech or 256

    def jeu(n, **k):
        if veut(n):
            rendu_jeu(objs, os.path.join(REN, n + ".png"), echantillons=eg, **k)
    jeu("vue_jeu")
    jeu("vue_jeu_couchee", serie=0, ailes=0)
    jeu("vue_jeu_5kills", serie=5, ailes=40)
    jeu("vue_ads", serie=0, ailes=0, mode="ads")
    jeu("vue_ads_5kills", serie=5, ailes=40, mode="ads")
    jeu("vue_jeu_clair", **CIEL_CLAIR)
    jeu("vue_jeu_sombre", **CIEL_SOMBRE)
    if veut("meca"):
        allumer(3)
        B["rendu_planche_mecanique"](objs, REN, echantillons=ech or 64)
    for p in ("hero", "profil", "detail", "dos", "droite"):
        if veut("vitrine_" + p):
            rendu_vitrine(objs, REN, [p], echantillons=ev, serie=5 if p == "dos" else 3, ailes=40 if p == "dos" else 30 if p == "hero" else POSE_AILE, sol=p != "droite")
    if veut("vitrine_ailes"):
        rendu_vitrine(objs, REN, ["ailes"], echantillons=ev, ailes=75, serie=5, ambiance="dramatique")


assert not ERR and not N_COL and not N_MIRE and MINI_BRAS >= 0.005 and T_DOS < 0.001, "le modèle ne respecte pas le contrat (voir plus haut)"
os.makedirs(REN, exist_ok=True)
uv_atlas(objs)
neutraliser_uv(objs)
ERR, RAPPORT = controles(objs, uv=True)
assert not ERR
CS["cuire"](objs, D, ID, res=2048, cibles=textures_arme(objs))
cuire_masques(objs)
galbe_dense(objs)
combler_fond(objs, D)
L_CARTES, E_CARTES = mesurer_cartes(objs)
print("\n".join(L_CARTES), E_CARTES)
appliquer_cuit(objs)
allumer(0)
nettoyer_attributs(objs)
exporter(objs, os.path.join(D, "Sheriff_" + ID + ".fbx"))
with open(os.path.join(D, "triangles.txt"), "w", encoding="utf-8") as f:
    f.write("SIX SHOTS — Sheriff « MOSQUITO » : triangles, contrat, collisions, bras, faces, visée, cartes\n\n")
    f.write(RAPPORT)
    f.write("\n".join(ETUDE) + "\n\n=== Cartes cuites (2048, texels lus au centre des faces) ===\n" + "\n".join(L_CARTES) + "\n   CARTES : %d erreur(s) %s\n" % (len(E_CARTES), E_CARTES or ""))
allumer(3)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "Mosquito_Sheriff.blend"), copy=True, relative_remap=True)
print("LIVRE : %.1f s" % (time.time() - T0))
if os.environ.get("MQ_RENDUS", "tout") != "0":
    tous_les_rendus(os.environ.get("MQ_RENDUS", "tout"))
print("TOUT : %.1f s" % (time.time() - T0))
