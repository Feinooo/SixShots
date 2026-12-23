# -*- coding: utf-8 -*-
"""
Dernière étape de build_pirate.py (PR_ETAPES=tout, arrière-plan, exécutée dans SON espace de noms) :
atlas UV -> 5 cartes 2048 -> FBX -> triangles.txt -> .blend -> rendus finals.
PR_RENDUS = liste de rendus (virgules) ou « tout » (défaut) ou « 0 ». PR_ECH = échantillons (défaut : qualité finale).
"""
import numpy as np


def cuire_masques(objs, res=2048):
    """Pirate_Masques.png : rouge = bois, vert = or, bleu = fonte, bronze = noir. Même UV, valeurs brutes. La zone est écrite dans l'entrée
    « Emission Color » (force 0) de chaque matière : elle suit donc exactement les incrustations et les gravures dorées."""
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


def densite(objs):
    """finesse réelle de la texture, pièce par pièce (px par mm, surfaces visibles)."""
    out = []
    for o in textures_arme(objs):
        if o.name[-1] in "3456" and o.name[-2] == "_":
            continue
        uv, d, a = o.data.uv_layers.active.data, [], []
        for p in o.data.polygons:
            if p.area > 1e-8 and p.index not in CACHEES.get(o.name, ()):
                u = [uv[i].uv for i in p.loop_indices]
                d.append(math.sqrt(abs(sum(q.x * r.y - r.x * q.y for q, r in zip(u, u[1:] + u[:1]))) / 2 * 2048 ** 2 / (p.area * 1e6)))
                a.append(p.area)
        i = np.argsort(d)
        c = np.cumsum(np.array(a)[i]) / sum(a)
        out.append("   %-22s %.1f px/mm (le moins fin : %.1f)" % (o.name, np.array(d)[i][np.searchsorted(c, 0.5)], np.array(d)[i][np.searchsorted(c, 0.1)]))
    return out


def appliquer_cuit(objs):
    m = CS["mat_cuit"]("PR_Cuit", D, ID)
    for o in textures_arme(objs):
        o.data.materials.clear()
        o.data.materials.append(m)
        for p in o.data.polygons:
            p.material_index = 0
    return m


def nettoyer_attributs(objs):
    """on ne garde que ce que lit Roblox : UV, un unique matériau par pièce, aucune couleur de sommet."""
    for b, o in objs.items():
        if o.type != "MESH":
            continue
        for a in [x.name for x in o.data.attributes if x.name in ("sg", "tg", "tv", "ile", "pu", "pv")]:
            o.data.attributes.remove(o.data.attributes[a])
        for a in [x.name for x in o.data.color_attributes]:
            o.data.color_attributes.remove(o.data.color_attributes[a])


def exporter(objs, fichier):
    """mêmes réglages que commun_basique.exporter_fbx."""
    liste = [o for o in objs.values() if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in liste:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = liste[0]
    bpy.ops.export_scene.fbx(filepath=fichier, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=True,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP", colors_type="NONE")
    print("EXPORT FBX :", fichier, os.path.getsize(fichier), "octets,", len(liste), "objets")


def lire_carte(nom):
    im = bpy.data.images.load(os.path.join(D, "%s_%s.png" % (ID, nom)), check_existing=False)
    im.colorspace_settings.name = "Non-Color"
    n = im.size[0]
    a = np.empty(n * n * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(n, n, 4)[..., :3]


CIBLES_CARTES = {"bois": (BOIS, (0.0, 0.05), (0.30, 0.46)), "or": (OR, (0.68, 0.82), (0.32, 0.46)), "fonte": (FONTE, (0.30, 0.45), (0.40, 0.52)), "bronze": (BRONZE, (0.62, 0.78), (0.38, 0.48))}


def mesurer_cartes(objs):
    """couleurs réellement cuites, zone par zone (texels lus au centre des faces) : palette du contrat, masques nets."""
    C_, M_, R_, Z_ = (lire_carte(n) for n in ("Couleur", "Metal", "Rugosite", "Masques"))
    n = C_.shape[0]
    px = []
    for o in textures_arme(objs):
        uv = o.data.uv_layers.active.data
        for p in o.data.polygons:
            u = sum((uv[i].uv for i in p.loop_indices), Vector((0, 0))) / len(p.loop_indices)
            px.append((min(n - 1, int(u.y * n)), min(n - 1, int(u.x * n)), p.area))
    j, i, ar = (np.array([p[q] for p in px]) for q in range(3))
    z = Z_[j, i]
    out, err = [], []
    for k, zone in enumerate(("bois", "or", "fonte", "bronze")):
        m = z[:, k] > 0.8 if k < 3 else z.max(1) < 0.2
        c = C_[j, i][m] * 255
        med = np.median(c, axis=0)
        cible, me_, ru = CIBLES_CARTES[zone]
        vm, vr = float(np.median(M_[j, i, 0][m])), float(np.median(R_[j, i, 0][m]))
        out.append("   %-7s %4.1f %% de la surface, sRGB médian (%d, %d, %d) pour (%d, %d, %d) visé, métal %.2f, rugosité %.2f" % ((zone, 100 * ar[m].sum() / ar.sum()) + tuple(int(v + 0.5) for v in med) + tuple(cible) + (vm, vr)))
        if np.abs(med - np.array(cible)).max() > 22:
            err.append("%s loin de sa couleur" % zone)
        if not (me_[0] <= vm <= me_[1] and ru[0] <= vr <= ru[1]):
            err.append("%s : métal ou rugosité hors contrat" % zone)
    net = float(((z.max(1) > 0.85) | (z.max(1) < 0.15))[ar > 0].mean())
    out.append("   masques nets sur %.0f %% des faces" % (100 * net))
    return out, err


def meca(ech):
    allumer(3)
    B["rendu_planche_mecanique"](objs, REN, echantillons=ech)


def tous_les_rendus(liste):
    veut = lambda n: liste == "tout" or n in liste.split(",")
    ech = int(os.environ.get("PR_ECH", "0"))
    eg, ev = ech or 128, ech or 256

    def jeu(n, **k):
        if veut(n):
            rendu_jeu(objs, os.path.join(REN, n + ".png"), echantillons=eg, **k)
    jeu("vue_jeu")
    jeu("vue_jeu_5kills", serie=5)
    jeu("vue_ads", mode="ads")
    jeu("vue_ads_5kills", serie=5, mode="ads")
    jeu("vue_jeu_clair", serie=2, **CIEL_CLAIR)
    jeu("vue_jeu_sombre", serie=2, **CIEL_SOMBRE)
    if veut("meca"):
        meca(ech or 64)
    for p in ("hero", "profil", "detail", "dos", "droite", "calotte"):
        if veut("vitrine_" + p):
            rendu_vitrine(objs, REN, [p], echantillons=ev, serie={"hero": 3, "profil": 0, "detail": 5, "dos": 3, "droite": 0, "calotte": 0}[p], sol=p not in ("droite", "calotte"))


assert not ERR and not N_COL and not N_MIRE and not N_CACHE and MINI_BRAS >= 0.005 and T_DOS < 0.001, "le modèle ne respecte pas le contrat (voir plus haut)"
os.makedirs(REN, exist_ok=True)
uv_atlas(objs)
neutraliser_uv(objs)
L_DENS = densite(objs)
print("\n".join(L_DENS))
if os.environ.get("PR_STOP_UV"):                                       # essai du seul dépliage : copie de travail hors du projet
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(APERCU_DIR, "uv.blend"), copy=True)
    raise SystemExit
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
    f.write("SIX SHOTS — Sheriff « CURSED TREASURE » : triangles, contrat, collisions, bras, faces, lumières, visée, cartes\n\n")
    f.write(RAPPORT)
    f.write("\n".join(ETUDE) + "\n\n=== Cartes cuites (2048, texels lus au centre des faces) ===\n" + "\n".join(L_CARTES + ["   finesse des textures :"] + L_DENS) + "\n   CARTES : %d erreur(s) %s\n" % (len(E_CARTES), E_CARTES or ""))
allumer(3)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "Pirate_Sheriff.blend"), copy=True, relative_remap=True)
print("LIVRE : %.1f s" % (time.time() - T0))
if os.environ.get("PR_RENDUS", "tout") != "0":
    tous_les_rendus(os.environ.get("PR_RENDUS", "tout"))
print("TOUT : %.1f s" % (time.time() - T0))
