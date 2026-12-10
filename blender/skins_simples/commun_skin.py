"""
SIX SHOTS — outils communs des SKINS SIMPLES du Sheriff (2026-12-10).

Un skin simple garde le modèle RGX (ReplicatedStorage.SheriffMesh), ses animations, ses sons, et prend le
finisher « Ragdoll ». Seule l'APPARENCE change : 4 cartes PBR (couleur, métal, rugosité, normale) cuites sur
l'atlas UV commun des 11 pièces texturées du RGX, + couleur des néons (accent), du verre, et du couteau.
Contrat complet : docs/skins_simples/CONTRAT.md

Utilisation depuis le script d'un skin (blender/skins_simples/<Id>/skin_<id>.py) :

    P = r"C:\\Users\\User\\Documents\\SixShots\\blender\\skins_simples\\commun_skin.py"
    C = {"__name__": "commun_skin"}
    exec(compile(open(P, encoding="utf-8").read(), P, "exec"), C)
    objs = C["preparer"]("Damascus")                       # scène « Skin_Damascus » (en direct) ou scène vide (headless)
    C["appliquer_zones"](objs, {"corps": m1, "detail": m2, "cuivre": m3, "crosse": m4}, accent=(1, .5, .1))
    if not C["EN_DIRECT"]:
        C["cuire"](objs, dossier, "Damascus", res=1024)       # -> Damascus_Couleur/Metal/Rugosite/Normale.png
        C["rendu_vue_jeu"](objs, os.path.join(dossier, "rendus", "vue_jeu.png"))
        C["rendu_vitrine"](objs, os.path.join(dossier, "rendus"), couteau=...)

Règles : un seul Principled BSDF par matériau de zone (le bake lit ses entrées « Base Color », « Metallic »,
« Roughness », « Emission Strength » et le relief branché sur « Normal ») ; mélanger les ENTRÉES (Mix, Map Range,
ColorRamp), jamais deux shaders avec un Mix Shader. Rien n'est sauvegardé dans le .blend du user.
"""
import bpy
import math
import os
import time
from mathutils import Vector, Matrix

RACINE = r"C:\Users\User\Documents\SixShots\blender"
BLEND_RGX = os.path.join(RACINE, "rgx", "Sheriff_RGX.blend")
KNIFE_FBX = os.path.join(RACINE, "Knife.fbx")
BRAS_FBX = os.path.join(RACINE, "Bras.fbx")
STUDIO = r"C:\Users\User\.claude\skills\blender-armes\scripts\studio_rendu.py"

EN_DIRECT = not bpy.app.background

# Les 11 pièces qui partagent l'atlas UV (une seule SurfaceAppearance « Arme » dans Roblox)
ATLAS = ["Handle_Frame", "Interne_Mecanique", "Shroud_Haut", "Shroud_Bas", "Aile_Gauche", "Aile_Droite",
         "Barillet_Cylinder", "Barillet_Cartouches", "Chien_Hammer", "Trigger", "Crane"]
# matériau d'origine du RGX -> zone du skin
ZONES = {
    "RGX_Anthracite": "corps",        # carcasse, carénages, ailes, barillet : ~59 % de la surface
    "RGX_Titane": "detail",           # chanfreins, chien, grue, crêtes du barillet : ~19 %
    "RGX_CuivreOr": "cuivre",         # bobines, cartouches, détente, petits inserts : ~15 %
    "RGX_Grip": "crosse",             # panneau de prise de la crosse : ~5 %
    "RGX_Carbone": "interne",         # mécanique interne (peu visible) : ~2 %
    "RGX_AcierClair": "interne_clair",  # canon interne (peu visible) : <1 %
}
# pièces sans UV : couleur unie dans Roblox
NEONS = ["Neon_Lueurs", "Barillet_Neon_Core", "Chien_Neon", "Aile_Gauche_Neon", "Aile_Droite_Neon",
         "Shroud_Haut_Neon", "Shroud_Bas_Neon"]
VERRES = ["Verre_Coque", "Aile_Gauche_Verre", "Aile_Droite_Verre", "Shroud_Haut_Verre", "Shroud_Bas_Verre"]


def base(nom):
    """« Handle_Frame.003 » -> « Handle_Frame » (le Blender en direct ajoute des suffixes)."""
    return nom.split(".")[0] if nom else nom


def srgb(c):
    """couleur sRGB 0-255 (ou 0-1) -> linéaire 0-1 pour les nœuds de Blender."""
    out = []
    for v in c[:3]:
        v = v / 255.0 if max(c[:3]) > 1.0 else v
        out.append(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


# ------------------------------------------------------------------ SCÈNE ET MODÈLE
SCENE = None
COLL = None


def preparer(id_skin):
    """Charge le modèle RGX dans la scène « Skin_<id> » (en direct) ou dans la scène courante (headless).
    Ne vide QUE sa propre collection. Renvoie {nom de base: objet}."""
    global SCENE, COLL
    nom = "Skin_" + id_skin
    if EN_DIRECT:
        SCENE = bpy.data.scenes.get(nom) or bpy.data.scenes.new(nom)
        try:
            bpy.context.window.scene = SCENE
        except Exception:
            pass
    else:
        SCENE = bpy.context.scene
        # headless (--factory-startup) : on retire le cube, la caméra et la lampe par défaut
        for o in list(SCENE.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    COLL = bpy.data.collections.get(nom)
    if COLL is None:
        COLL = bpy.data.collections.new(nom)
    if COLL.name not in SCENE.collection.children:
        SCENE.collection.children.link(COLL)
    for o in list(COLL.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    with bpy.data.libraries.load(BLEND_RGX, link=False) as (src, dst):
        dst.objects = [n for n in src.objects]
    objs = {}
    for o in dst.objects:
        if o is None:
            continue
        COLL.objects.link(o)
        b = base(o.name)
        objs[b] = o
        if b.startswith("Marqueur"):
            o.hide_render = True
            o.hide_set(True) if EN_DIRECT else None
    SCENE.unit_settings.scale_length = 1.0
    bpy.context.view_layer.update()  # sinon matrix_world vaut encore 0 juste après l'ajout
    return objs


def nouveau_mat(nom):
    """Matériau neuf avec UN Principled BSDF branché sur la sortie. Renvoie (mat, nodes, links, bsdf)."""
    m = bpy.data.materials.get(nom)
    if m is None:
        m = bpy.data.materials.new(nom)
    try:
        m.use_nodes = True
    except Exception:
        pass
    n, l = m.node_tree.nodes, m.node_tree.links
    for x in list(n):
        n.remove(x)
    out = n.new("ShaderNodeOutputMaterial")
    out.location = (400, 0)
    b = n.new("ShaderNodeBsdfPrincipled")
    b.location = (100, 0)
    l.new(b.outputs[0], out.inputs["Surface"])
    return m, n, l, b


def bsdf(m):
    return next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")


def mat_uni(nom, couleur, metal=0.0, rugo=0.5):
    m, n, l, b = nouveau_mat(nom)
    b.inputs["Base Color"].default_value = srgb(couleur)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rugo
    return m


def mat_neon(nom, couleur, force=4.0):
    m, n, l, b = nouveau_mat(nom)
    c = srgb(couleur)
    b.inputs["Base Color"].default_value = c
    b.inputs["Emission Color"].default_value = c
    b.inputs["Emission Strength"].default_value = force
    return m


def mat_verre(nom, couleur, transparence=0.62):
    m, n, l, b = nouveau_mat(nom)
    b.inputs["Base Color"].default_value = srgb(couleur)
    b.inputs["Roughness"].default_value = 0.05
    b.inputs["Alpha"].default_value = max(0.05, 1.0 - transparence)
    b.inputs["Transmission Weight"].default_value = 0.6
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m


def appliquer_zones(objs, mats, accent=(43, 255, 110), verre=(16, 26, 32), trans_verre=0.62, neon_mat=None):
    """mats = {zone: matériau} (zones : corps, detail, cuivre, crosse, [interne], [interne_clair]).
    Une zone absente garde le matériau d'origine du RGX. neon_mat = (couleur, metal, rugo) si les néons
    doivent devenir une incrustation non lumineuse (champ neonMat du contrat)."""
    for b, o in objs.items():
        if b in ATLAS:
            for slot in o.material_slots:
                z = ZONES.get(base(slot.material.name) if slot.material else "")
                if z and z in mats:
                    slot.material = mats[z]
    if neon_mat:
        mn = mat_uni("SKN_NeonMat", neon_mat[0], neon_mat[1], neon_mat[2])
    else:
        mn = mat_neon("SKN_Neon", accent, 4.0)
    mv = mat_verre("SKN_Verre", verre, trans_verre)
    for b in NEONS:
        if b in objs:
            objs[b].data.materials.clear()
            objs[b].data.materials.append(mn)
    for b in VERRES:
        if b in objs:
            objs[b].data.materials.clear()
            objs[b].data.materials.append(mv)


def montrer(objs=None):
    """En direct : cadre la vue sur l'arme en mode Matériau (le user voit le skin se construire)."""
    if not EN_DIRECT:
        return
    try:
        for zone in bpy.context.screen.areas:
            if zone.type == "VIEW_3D":
                sp = zone.spaces.active
                sp.shading.type = "MATERIAL"
                sp.clip_start = 0.001
                r = sp.region_3d
                r.view_location = Vector((0.0, -0.09, 0.03))
                r.view_distance = 0.5
                r.view_rotation = Vector((0.46, -0.36, 0.16)).to_track_quat("Z", "Y")
        bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
    except Exception:
        pass


# ------------------------------------------------------------------ CYCLES
def cycles(echantillons=8):
    s = SCENE or bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = echantillons
    s.cycles.use_denoising = echantillons > 16
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        for backend in ("OPTIX", "CUDA"):
            try:
                cp.compute_device_type = backend
                cp.get_devices()
                ok = False
                for d in cp.devices:
                    d.use = d.type != "CPU"
                    ok = ok or d.use
                if ok:
                    s.cycles.device = "GPU"
                    return backend
            except Exception:
                continue
    except Exception:
        pass
    s.cycles.device = "CPU"
    return "CPU"


# ------------------------------------------------------------------ BAKE DES 4 (OU 5) CARTES
def cuire(objs, dossier, prefixe, res=1024, emissif=False, cibles=None, taille=None):
    """Cuit les cartes de l'atlas : <prefixe>_Couleur.png (sRGB), _Metal.png, _Rugosite.png, _Normale.png
    (Non-Color, normale tangente OpenGL Y+ comme Roblox) et, si emissif, _Emissif.png (masque gris tiré de
    « Emission Strength », 1.0 = blanc). Même méthode que build_sheriff_rgx.py (canal par canal en EMIT)."""
    os.makedirs(dossier, exist_ok=True)
    s = SCENE or bpy.context.scene
    print("  bake sur", cycles(8))
    s.render.bake.margin = 6
    # cibles = autres objets à cuire (ex. [Teinte_Lame] du couteau, taille=(1024, 256)) ; par défaut l'atlas du RGX
    atlas = list(cibles) if cibles else [objs[b] for b in ATLAS if b in objs]
    lx, ly = taille if taille else (res, res)
    mats = []
    for o in atlas:
        for slot in o.material_slots:
            if slot.material and slot.material not in mats:
                mats.append(slot.material)
    fichiers = []

    def image(nom, non_couleur):
        img = bpy.data.images.get(nom)
        if img:
            bpy.data.images.remove(img)
        img = bpy.data.images.new(nom, lx, ly, alpha=False, float_buffer=False)
        img.colorspace_settings.name = "Non-Color" if non_couleur else "sRGB"
        return img

    def un_bake(typ, img, canal):
        sauv = []
        for m in mats:
            n, l = m.node_tree.nodes, m.node_tree.links
            t = n.get("SKN_Bake") or n.new("ShaderNodeTexImage")
            t.name = "SKN_Bake"
            t.image = img
            n.active = t
            if canal:
                b = bsdf(m)
                out = next(x for x in n if x.type == "OUTPUT_MATERIAL" and x.is_active_output)
                lien_avant = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].is_linked else None
                e = n.new("ShaderNodeEmission")
                src = b.inputs[canal]
                if src.is_linked:
                    l.new(src.links[0].from_socket, e.inputs["Color"])
                else:
                    v = src.default_value
                    e.inputs["Color"].default_value = tuple(v) if hasattr(v, "__len__") else (v, v, v, 1.0)
                l.new(e.outputs[0], out.inputs["Surface"])
                sauv.append((m, lien_avant, out, e))
        bpy.ops.object.select_all(action="DESELECT")
        for o in atlas:
            o.hide_set(False) if EN_DIRECT else None
            o.select_set(True)
        bpy.context.view_layer.objects.active = atlas[0]
        kw = dict(type=typ, margin=6, use_clear=True)
        if typ == "NORMAL":
            kw.update(normal_space="TANGENT")
        bpy.ops.object.bake(**kw)
        for m, lien_avant, out, e in sauv:
            if lien_avant is not None:
                m.node_tree.links.new(lien_avant, out.inputs["Surface"])
            m.node_tree.nodes.remove(e)

    cartes = [("Couleur", "Base Color", False, "EMIT"), ("Metal", "Metallic", True, "EMIT"),
              ("Rugosite", "Roughness", True, "EMIT"), ("Normale", None, True, "NORMAL")]
    if emissif:
        cartes.append(("Emissif", "Emission Strength", True, "EMIT"))
    for nom, canal, nc, typ in cartes:
        t0 = time.time()
        img = image(prefixe + "_" + nom, nc)
        un_bake(typ, img, canal)
        f = os.path.join(dossier, prefixe + "_" + nom + ".png")
        img.filepath_raw = f
        img.file_format = "PNG"
        img.save()
        fichiers.append(f)
        print("  bake %-10s %.1f s -> %s" % (nom, time.time() - t0, f))
    for m in mats:
        x = m.node_tree.nodes.get("SKN_Bake")
        if x:
            m.node_tree.nodes.remove(x)
    return fichiers


def mat_cuit(nom, dossier, prefixe, emissif_couleur=None, emissif_force=0.0):
    """Matériau qui relit les cartes cuites (pour vérifier le résultat tel que Roblox le verra)."""
    m, n, l, b = nouveau_mat(nom)

    def tex(suffixe, nc, y):
        f = os.path.join(dossier, prefixe + "_" + suffixe + ".png")
        if not os.path.exists(f):
            return None
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(f, check_existing=True)
        t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        t.location = (-500, y)
        return t
    c = tex("Couleur", False, 300)
    if c:
        l.new(c.outputs[0], b.inputs["Base Color"])
    mt = tex("Metal", True, 0)
    if mt:
        l.new(mt.outputs[0], b.inputs["Metallic"])
    r = tex("Rugosite", True, -300)
    if r:
        l.new(r.outputs[0], b.inputs["Roughness"])
    nn = tex("Normale", True, -600)
    if nn:
        nm = n.new("ShaderNodeNormalMap")
        nm.location = (-200, -600)
        l.new(nn.outputs[0], nm.inputs["Color"])
        l.new(nm.outputs[0], b.inputs["Normal"])
    e = tex("Emissif", True, -900)
    if e and emissif_couleur:
        b.inputs["Emission Color"].default_value = srgb(emissif_couleur)
        l.new(e.outputs[0], b.inputs["Emission Strength"])
        # la force de Roblox (EmissiveStrength) est plus faible que celle de Cycles : simple aperçu
        b.inputs["Emission Strength"].default_value = emissif_force
    return m


def appliquer_cuit(objs, dossier, prefixe, **kw):
    """Remplace tous les matériaux de l'atlas par les cartes cuites (contrôle « comme dans Roblox »)."""
    m = mat_cuit("SKN_Cuit_" + prefixe, dossier, prefixe, **kw)
    for b in ATLAS:
        if b in objs:
            o = objs[b]
            for slot in o.material_slots:
                slot.material = m


# ------------------------------------------------------------------ COUTEAU ASSORTI
def charger_couteau(couteau=None, lame_dossier=None, lame_prefixe=None, decalage=(0.0, 0.0, -0.16)):
    """Importe Knife.fbx (zones du jeu : Bordeaux = garde/anneau/capot, Noir = manche, Noir_Strie = stries,
    Fonce_Plaquette, Acier_Vis, Teinte_Lame = plat de la lame (UV 1024x256), Poli/Clair = biseaux polis).
    couteau = champ « couteau » du contrat, en sRGB 0-255 :
      {"garde": (r,g,b), "matGarde": "Metal", "manche": ..., "stries": ..., "plaquettes": ..., "vis": ...}
    Le couteau est mis à l'échelle de l'arme (~0,31 m de long) et posé sous elle pour la vitrine."""
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=KNIFE_FBX)
    nouv = [o for o in bpy.data.objects if o not in avant]
    for o in nouv:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        COLL.objects.link(o)
    couteau = couteau or {}
    ROB = {"Metal": (1.0, 0.32), "SmoothPlastic": (0.0, 0.35), "Wood": (0.0, 0.6), "Marble": (0.0, 0.25),
           "Slate": (0.0, 0.7), "Granite": (0.0, 0.6), "Foil": (1.0, 0.18), "DiamondPlate": (1.0, 0.45),
           "Fabric": (0.0, 0.9), "Leather": (0.0, 0.55), "Rubber": (0.0, 0.8), "Glass": (0.0, 0.05)}

    def mat_zone(cle, defaut, mat_defaut):
        c = couteau.get(cle) or defaut
        mt = couteau.get("mat" + cle[0].upper() + cle[1:]) or mat_defaut
        metal, rugo = ROB.get(mt, (0.0, 0.5))
        return mat_uni("SKN_K_" + cle, c, metal, rugo)
    m_garde = mat_zone("garde", (112, 22, 58), "Metal")
    m_manche = mat_zone("manche", (24, 24, 27), "SmoothPlastic")
    m_stries = mat_zone("stries", couteau.get("manche") or (24, 24, 27), "DiamondPlate")
    m_plaq = mat_zone("plaquettes", (26, 27, 31), "Metal")
    m_vis = mat_zone("vis", (138, 143, 151), "Metal")
    m_poli = mat_uni("SKN_K_poli", (196, 201, 209), 1.0, 0.12)
    if lame_dossier and lame_prefixe and os.path.exists(os.path.join(lame_dossier, lame_prefixe + "_Couleur.png")):
        m_lame = mat_cuit("SKN_K_lame", lame_dossier, lame_prefixe)
    else:
        m_lame = mat_uni("SKN_K_lame", (190, 192, 196), 1.0, 0.2)
    marq = {}
    for o in nouv:
        b = base(o.name)
        if o.type != "MESH":
            continue
        if b.startswith("Marqueur"):
            marq[b] = o
            o.hide_render = True
            continue
        if b.startswith("Reflet"):
            o.hide_render = True
            o.hide_viewport = True
            continue
        m = (m_garde if b.startswith("Bordeaux") else m_stries if b.startswith("Noir_Strie") else
             m_manche if b.startswith("Noir") else m_plaq if b.startswith("Fonce") else
             m_vis if b.startswith("Acier") else m_lame if b.startswith("Teinte") else m_poli)
        o.data.materials.clear()
        o.data.materials.append(m)
    # mise à l'échelle de la vitrine : Knife.fbx est en studs (pointe à 2,3 de la prise)
    pivot = bpy.data.objects.new("SKN_Couteau_Pivot", None)
    COLL.objects.link(pivot)
    for o in nouv:
        if o.parent is None:
            o.parent = pivot
    k = 0.31 / 2.9
    pivot.scale = (k, k, k)
    # Knife.fbx est déjà dans la convention de l'arme : lame vers -Y, haut = +Z (fil vers -Z)
    pivot.location = Vector(decalage)
    bpy.context.view_layer.update()
    return nouv


# ------------------------------------------------------------------ RENDU « VUE JEU » (caméra FPS du jeu)
def rendu_vue_jeu(objs, fichier, echantillons=64, bras_couleur=(0.42, 0.24, 0.15)):
    """Même caméra que la vue FPS du jeu (SHERIFF_HANCHE d'ArenaJeu, FOV vertical 80°, 1280x720),
    avec le bras du jeu (Bras.fbx). Fond bleu-gris neutre proche d'une map claire."""
    s = SCENE or bpy.context.scene
    cycles(echantillons)
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1280, 720, 100
    s.view_settings.view_transform = "Standard"
    prise = objs["Marqueur_Prise"].matrix_world.translation.copy()
    bout = objs["Marqueur_Bout"].matrix_world.translation.copy()
    k = 2.3 / (bout - prise).length

    def angles(rx, ry, rz):
        return Matrix.Rotation(rx, 4, "X") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rz, 4, "Z")
    hanche = Matrix.Translation((1.05, -1.25, -2.6)) @ angles(0.12, 0.24, 0.16)
    rbx_vers_bl = Matrix(((-1.0 / k, 0.0, 0.0, prise.x), (0.0, 0.0, 1.0 / k, prise.y),
                          (0.0, 1.0 / k, 0.0, prise.z), (0.0, 0.0, 0.0, 1.0)))
    temp = []
    w = bpy.data.worlds.new("SKN_Monde_Jeu")
    try:
        w.use_nodes = True
    except Exception:
        pass
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.42, 0.55, 0.78, 1.0)
    bg.inputs[1].default_value = 0.9
    ancien_monde = s.world
    s.world = w
    soleil = bpy.data.lights.new("SKN_Soleil", "SUN")
    soleil.energy = 3.2
    so = bpy.data.objects.new("SKN_Soleil", soleil)
    COLL.objects.link(so)
    so.rotation_euler = (math.radians(50), math.radians(-20), math.radians(35))
    temp.append(so)
    # bras du jeu
    avant = set(bpy.data.objects)
    if os.path.exists(BRAS_FBX):
        bpy.ops.import_scene.fbx(filepath=BRAS_FBX)
        nouv = [o for o in bpy.data.objects if o not in avant]
        for o in nouv:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            COLL.objects.link(o)
        temp += nouv
        mm = {base(o.name): o for o in nouv}
        peau = mm.get("Peau_Bras")
        if peau and "Marqueur_Main" in mm and "Marqueur_Coude" in mm:
            p_main = mm["Marqueur_Main"].matrix_world.translation.copy()
            p_coude = mm["Marqueur_Coude"].matrix_world.translation.copy()
            hm = next((o for b, o in mm.items() if b.startswith("Marqueur_Haut")), None)
            p_haut = hm.matrix_world.translation.copy() if hm else p_main + Vector((0, 0, 1))
            z = (p_coude - p_main).normalized()
            y = p_haut - p_main
            y = (y - z * y.dot(z)).normalized()
            x = y.cross(z).normalized()
            rep = Matrix(((x.x, y.x, z.x, p_main.x), (x.y, y.y, z.y, p_main.y), (x.z, y.z, z.z, p_main.z), (0, 0, 0, 1)))
            ech = 4.8 / max(0.01, (p_coude - p_main).length)
            peau.data.transform(rep.inverted() @ peau.matrix_world)
            peau.matrix_world = Matrix.Identity(4)
            peau.data.transform(Matrix.Diagonal((ech * 0.6, ech * 0.6, ech, 1.0)))
            peau.data.materials.clear()
            peau.data.materials.append(mat_uni("SKN_Peau", tuple(int(v * 255) for v in bras_couleur), 0.0, 0.8))

            def regard(pos, cible, haut=Vector((0, 1, 0))):
                lk = (cible - pos).normalized()
                dr = lk.cross(haut).normalized()
                u = dr.cross(lk)
                return Matrix(((dr.x, u.x, -lk.x, pos.x), (dr.y, u.y, -lk.y, pos.y), (dr.z, u.z, -lk.z, pos.z), (0, 0, 0, 1)))
            grip = hanche @ Vector((0.0, -0.12, 0.14))
            coude = Vector((0.9, -1.05, 1.5)).normalized()
            peau.matrix_world = rbx_vers_bl @ (hanche.inverted() @ regard(grip, grip - coude))
            for o in nouv:
                if o is not peau:
                    o.hide_render = True
    cam_raw = rbx_vers_bl @ hanche.inverted()
    loc, rot, _ = cam_raw.decompose()
    cd = bpy.data.cameras.new("SKN_Cam_Jeu")
    cd.sensor_fit = "VERTICAL"
    cd.angle_y = math.radians(80.0)
    cd.clip_start = 0.001
    co = bpy.data.objects.new("SKN_Cam_Jeu", cd)
    COLL.objects.link(co)
    co.matrix_world = Matrix.Translation(loc) @ rot.to_matrix().to_4x4()
    temp.append(co)
    ancienne_cam = s.camera
    s.camera = co
    os.makedirs(os.path.dirname(fichier), exist_ok=True)
    s.render.filepath = fichier
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("  rendu vue jeu %.1f s -> %s" % (time.time() - t0, fichier))
    s.camera = ancienne_cam
    s.world = ancien_monde
    for o in temp:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.worlds.remove(w)


# ------------------------------------------------------------------ VITRINE (skill blender-armes)
def rendu_vitrine(objs, dossier, prefixe="vitrine", plans=("hero", "profil", "detail"), ambiance="studio",
                  echantillons=96, couteau_objs=None):
    """Rendus « vitrine » avec le studio de la skill blender-armes (sol brillant, éclairage 4 points)."""
    G = {"__name__": "studio"}
    exec(compile(open(STUDIO, encoding="utf-8").read(), STUDIO, "exec"), G)
    arme = [o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur")]
    lame = [o for o in (couteau_objs or []) if o.type == "MESH" and not base(o.name).startswith(("Marqueur", "Reflet"))]
    # 1) l'arme seule (le couteau caché)
    for o in lame:
        o.hide_render = True
    G["studio"](cibles=[o.name for o in arme], ambiance=ambiance)
    G["rendre"](dossier, plans=list(plans), echantillons=echantillons, prefixe=prefixe,
                vise_detail=tuple(objs["Barillet_Cylinder"].matrix_world.translation))
    G["demonter"]()
    # 2) le couteau assorti seul (profil + 3/4)
    if lame:
        for o in arme:
            o.hide_render = True
        for o in lame:
            o.hide_render = False
        G["studio"](cibles=[o.name for o in lame], ambiance=ambiance)
        G["rendre"](dossier, plans=["profil", "hero"], echantillons=echantillons, prefixe=prefixe + "_couteau")
        G["demonter"]()
        for o in arme:
            o.hide_render = False
