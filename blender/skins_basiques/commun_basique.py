"""
SIX SHOTS — outils communs des 5 SKINS DE BASE du Sheriff (2026-12-10).

Chaque skin de base = un VRAI modèle 3D de revolver (pas une recoloration), avec les mêmes animations, les mêmes
sons et le même finisher que les 4 autres. Contrat complet : docs/skins_basiques/CONTRAT_MODELE.md

Utilisation depuis le script d'un skin (blender/skins_basiques/<Id>/build_<id>.py) :

    P = r"C:\\Users\\User\\Documents\\SixShots\\blender\\skins_basiques\\commun_basique.py"
    B = {"__name__": "commun_basique"}
    exec(compile(open(P, encoding="utf-8").read(), P, "exec"), B)
    coll = B["preparer"]("Service")              # scène « Skin_Service » (en direct) / scène vide (headless)
    ...                                          # construire les pièces (objets liés à coll, noms du contrat)
    objs = B["objets"]()                         # {nom de base: objet} de la collection
    B["verifier"](objs)                          # noms, repères, triangles, UV -> liste d'erreurs (vide = OK)
    if not B["EN_DIRECT"]:
        B["uv_atlas"](objs)
        B["cuire_atlas"](objs, D, "Service")     # -> Service_Couleur/Metal/Rugosite/Normale.png
        B["appliquer_cuit"](objs, D, "Service")  # relit les cartes cuites = ce que Roblox affichera
        B["rendu_jeu"](objs, D + r"\\rendus\\vue_jeu.png", mode="hanche")
        B["rendu_jeu"](objs, D + r"\\rendus\\vue_ads.png", mode="ads")
        B["rendu_vitrine"](objs, D + r"\\rendus")
        B["exporter_fbx"](objs, D + r"\\Sheriff_Service.fbx")

Rien n'est jamais sauvegardé dans le .blend ouvert du user. Jamais read_factory_settings.
"""
import bpy
import bmesh
import math
import os
import time
from mathutils import Vector, Matrix

RACINE = r"C:\Users\User\Documents\SixShots\blender"
COMMUN_SKIN = os.path.join(RACINE, "skins_simples", "commun_skin.py")
STUDIO = r"C:\Users\User\.claude\skills\blender-armes\scripts\studio_rendu.py"
EN_DIRECT = not bpy.app.background

# outils de matériaux / bake des skins simples (nouveau_mat, bsdf, mat_uni, srgb, cycles, cuire, mat_cuit...)
CS = {"__name__": "commun_skin"}
exec(compile(open(COMMUN_SKIN, encoding="utf-8").read(), COMMUN_SKIN, "exec"), CS)
nouveau_mat, bsdf, mat_uni, srgb, cycles = CS["nouveau_mat"], CS["bsdf"], CS["mat_uni"], CS["srgb"], CS["cycles"]

# ------------------------------------------------------------------ RÉFÉRENCE (Sheriff RGX actuel, en mètres)
# Convention : X = flanc GAUCHE vu en jeu, -Y = avant (canon), Z = haut. Le serveur ramène la distance
# prise -> bout du canon (mesurée à l'horizontale) à 2,3 studs : garder les mêmes repères = même taille à l'écran.
REF = {
    "Prise": Vector((0.0, 0.028, -0.014)),
    "Haut": Vector((0.0, 0.028, 0.106)),
    "Bout": Vector((0.0, -0.235, 0.060)),
    "Centre": Vector((0.0, -0.0185, 0.0465)),
    "Visee": Vector((0.0, 0.0285, 0.0942)),
    "AxeChien": Vector((0.0, 0.021, 0.041)),
}
# tolérances (mètres) par repère obligatoire : (dx, dy, dz)
TOL = {
    "Prise": (0.0005, 0.0005, 0.0005),   # exactement la même prise (la main du jeu ne bouge pas)
    "Haut": (0.0005, 0.0005, 0.03),      # juste au-dessus de la prise (définit le haut)
    "Bout": (0.0005, 0.008, 0.006),      # bouche du canon : même longueur prise -> bout à ±3 %
    "Centre": (0.0005, 0.004, 0.003),    # axe du barillet : la main, les douilles et la recharge en dépendent
    "Visee": (0.0005, 0.03, 0.006),      # hauteur de la ligne de mire (vue ADS)
    "AxeChien": (0.0005, 0.006, 0.006),
}
REPERES_NOUVEAUX = ("AxeDetente", "AxeGrue")     # repères en plus, propres aux skins de base
BUDGET = (4000, 8500)                            # triangles, arme entière (repères exclus)

# Noms de pièces
OBLIGATOIRES = ("Barillet", "Barillet_Cartouches", "Grue", "Chien", "Detente")
# Dans le FBX livré, « Barillet_Cartouches » est remplacé par 6 objets (séparés automatiquement par exporter_fbx,
# voir separer_cartouches.py) ; avant l'export, l'objet unique OU les 6 sont acceptés.
CARTOUCHES = tuple("Barillet_Cartouche_%d" % i for i in range(1, 7))
SEPARER = os.path.join(RACINE, "skins_basiques", "separer_cartouches.py")
PREFIXE_FIXE = "Corps_"                          # toutes les pièces fixes : Corps_Carcasse, Corps_Canon, Corps_Crosse...
# sous-chaînes interdites (déclenchent une détection d'un autre skin, une couleur forcée ou un effet du client)
INTERDITS = ("Aile", "Shroud", "Wing", "Crystal", "Reservoir", "Eau_", "Neon", "Verre", "Teinte", "Reflet", "Eclat",
             "Poli", "Clair", "Compteur", "Bordure", "Bordeaux", "Rouge", "Noir", "Fonce", "Acier", "Crosse_",
             "Trigger", "Crane", "Handle", "Bras", "Interne", "Flux", "Piston", "Pompe")


def base(nom):
    """« Barillet.003 » -> « Barillet » (le Blender en direct ajoute des suffixes)."""
    return nom.split(".")[0] if nom else nom


# ------------------------------------------------------------------ SCÈNE
SCENE = None
COLL = None


def preparer(id_skin):
    """Scène « Skin_<Id> » (en direct) ou scène courante vidée (headless) + collection « Skin_<Id> » vidée.
    Ne touche à RIEN d'autre dans le Blender du user."""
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
        for o in list(SCENE.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    COLL = bpy.data.collections.get(nom)
    if COLL is None:
        COLL = bpy.data.collections.new(nom)
    if COLL.name not in SCENE.collection.children:
        SCENE.collection.children.link(COLL)
    for o in list(COLL.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    SCENE.unit_settings.scale_length = 1.0
    CS["SCENE"], CS["COLL"] = SCENE, COLL
    return COLL


def objets():
    """{nom de base: objet} de la collection du skin."""
    bpy.context.view_layer.update()
    return {base(o.name): o for o in COLL.objects}


def lier(o):
    """Range un objet dans la collection du skin (et nulle part ailleurs)."""
    for c in list(o.users_collection):
        c.objects.unlink(o)
    COLL.objects.link(o)
    return o


def obj_bm(nom, bm):
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nom, me)
    COLL.objects.link(o)
    return o


def marqueur(nom, pos):
    """Repère pour le serveur : petit cube de 3 mm, caché, centré sur pos. nom sans « Marqueur_ »."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.003, matrix=Matrix.Translation(Vector(pos)))
    o = obj_bm("Marqueur_" + nom, bm)
    o.data.materials.append(mat_uni("SKB_Repere", (255, 0, 255), 0.0, 0.5))
    o.hide_render = True
    if EN_DIRECT:
        o.hide_set(True)
    return o


def montrer(cible=Vector((0.0, -0.07, 0.0)), distance=0.55):
    """En direct : cadre la vue 3D du user sur l'arme, mode Matériau."""
    if not EN_DIRECT:
        return
    try:
        for zone in bpy.context.screen.areas:
            if zone.type == "VIEW_3D":
                sp = zone.spaces.active
                sp.shading.type = "MATERIAL"
                sp.clip_start = 0.001
                r = sp.region_3d
                r.view_location = Vector(cible)
                r.view_distance = distance
                r.view_rotation = Vector((0.46, -0.36, 0.16)).to_track_quat("Z", "Y")
        bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
    except Exception:
        pass


# ------------------------------------------------------------------ PIÈCES ANIMÉES (pour les rendus de contrôle)
def pos(o):
    """Position d'un repère = centre de sa boîte en coordonnées monde (c'est ce que Roblox lit : la Position du
    MeshPart importé), quel que soit l'endroit de son origine."""
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return sum(pts, Vector()) / 8.0


def pieces_animees(objs):
    barillet = [o for b, o in objs.items() if b.startswith("Barillet") and o.type == "MESH"]
    grue = [o for b, o in objs.items() if b.startswith("Grue") and o.type == "MESH"]
    chien = [o for b, o in objs.items() if "Chien" in b and not b.startswith("Marqueur") and o.type == "MESH"]
    detente = [o for b, o in objs.items() if b.startswith("Detente") and o.type == "MESH"]
    return barillet, grue, chien, detente


def _tourner(liste, centre, axe, angle):
    m = Matrix.Translation(centre) @ Matrix.Rotation(angle, 4, axe) @ Matrix.Translation(-centre)
    for o in liste:
        o.matrix_world = m @ o.matrix_world


def poser(objs, chien=0.0, detente=0.0, barillet=0.0, ouverture=0.0):
    """Pose les pièces animées comme le jeu le fait (angles en RADIANS, signes du jeu) :
       chien     : 0.42 = armé (pose de repos en jeu), 0 = abattu (juste après le tir)
       detente   : 0.45 = détente tirée à fond
       barillet  : rotation du barillet autour de son axe (1 tir = math.radians(60))
       ouverture : math.radians(80) = barillet + grue basculés à gauche (recharge)
    Renvoie une fonction qui remet tout en place."""
    sauve = {o.name: o.matrix_world.copy() for o in objs.values()}
    barils, grue, chiens, detentes = pieces_animees(objs)
    c = pos(objs["Marqueur_Centre"])
    if barillet:
        _tourner(barils, c, "Y", -barillet)
    if chien:
        a = pos(objs["Marqueur_AxeChien"])
        _tourner(chiens, a, "X", -chien)          # la crête du chien part vers l'arrière (+Y)
    if detente:
        a = pos(objs["Marqueur_AxeDetente"])
        _tourner(detentes, a, "X", detente)       # le bas de la détente part vers l'arrière (+Y)
    if ouverture:
        a = pos(objs["Marqueur_AxeGrue"])
        _tourner(barils + grue, a, "Y", ouverture)  # le barillet sort sur le flanc GAUCHE (+X)

    def remettre():
        for o in objs.values():
            if o.name in sauve:
                o.matrix_world = sauve[o.name]
    return remettre


# ------------------------------------------------------------------ CONTRÔLES
def triangles(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def compter(objs, afficher=True):
    t = {b: triangles(o) for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur")}
    if afficher:
        for b, n in sorted(t.items(), key=lambda kv: -kv[1]):
            print("   %-24s %6d" % (b, n))
        print("   %-24s %6d  (budget %d-%d)" % ("TOTAL", sum(t.values()), BUDGET[0], BUDGET[1]))
    return t


def verifier(objs, uv=False):
    """Contrôle mécanique du contrat. Renvoie la liste des erreurs (vide = conforme) et l'affiche."""
    err = []
    pieces = {b: o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur")}
    for b in OBLIGATOIRES:
        if b == "Barillet_Cartouches" and all(c in pieces for c in CARTOUCHES):
            continue
        if b not in pieces:
            err.append("pièce obligatoire absente : " + b)
    if any(c in pieces for c in CARTOUCHES) and not all(c in pieces for c in CARTOUCHES):
        err.append("cartouches séparées : il faut les 6 objets Barillet_Cartouche_1..6")
    for b in pieces:
        if not (b in OBLIGATOIRES or b.startswith(PREFIXE_FIXE) or b.startswith("Barillet_") or b.startswith("Grue_")
                or b.startswith("Chien_") or b.startswith("Detente_")):
            err.append("nom de pièce hors contrat : " + b)
        for x in INTERDITS:
            if x in b:
                err.append("sous-chaîne interdite « %s » dans %s" % (x, b))
        if "Chien" in b and not b.startswith("Chien"):
            err.append("« Chien » ailleurs qu'au début du nom (la pièce pivoterait avec le chien) : " + b)
        if b.startswith("Corps_") and ("Barillet" in b or "Chien" in b):
            err.append("pièce fixe avec un nom animé : " + b)
    for nom, ref in REF.items():
        o = objs.get("Marqueur_" + nom)
        if not o:
            err.append("repère absent : Marqueur_" + nom)
            continue
        p = pos(o)
        for i, axe in enumerate("XYZ"):
            if abs(p[i] - ref[i]) > TOL[nom][i] + 1e-6:
                err.append("Marqueur_%s : %s = %.4f (référence %.4f ± %.4f)" % (nom, axe, p[i], ref[i], TOL[nom][i]))
    for nom in REPERES_NOUVEAUX:
        if "Marqueur_" + nom not in objs:
            err.append("repère absent : Marqueur_" + nom)
    if "Marqueur_AxeGrue" in objs and "Marqueur_Centre" in objs:
        g = pos(objs["Marqueur_AxeGrue"])
        c = pos(objs["Marqueur_Centre"])
        if not (0.002 <= g.x - c.x <= 0.012 and 0.020 <= c.z - g.z <= 0.034):
            err.append("Marqueur_AxeGrue mal placé : il faut x = Centre.x + 0.002..0.012 (flanc gauche) et "
                       "z = Centre.z - 0.020..0.034 (sous le barillet) ; trouvé dx=%.4f dz=%.4f" % (g.x - c.x, c.z - g.z))
    t = compter(objs, afficher=False)
    tot = sum(t.values())
    if not (BUDGET[0] <= tot <= BUDGET[1]):
        err.append("triangles : %d hors budget %d-%d" % (tot, BUDGET[0], BUDGET[1]))
    for b, n in t.items():
        if n > 9500:
            err.append("%s : %d triangles (> 9 500, limite d'un MeshPart Roblox 10 000)" % (b, n))
    for b, o in pieces.items():
        if any(abs(s - 1.0) > 1e-4 for s in o.scale) or any(abs(r) > 1e-4 for r in o.rotation_euler) or o.location.length > 1e-4:
            err.append("%s : transformation non appliquée (location/rotation/scale doivent être 0/0/1, géométrie en place)" % b)
        if not o.data.materials or any(s.material is None for s in o.material_slots):
            err.append("%s : slot de matériau vide (le bake échouera)" % b)
        if uv and not o.data.uv_layers:
            err.append("%s : pas d'UV" % b)
    print("VERIFICATION : %d erreur(s), %d triangles" % (len(err), tot))
    for e in err:
        print("  - " + e)
    return err


def appliquer_transformations(liste):
    """Fige location/rotation/échelle dans la géométrie (sans bpy.ops : marche en direct comme en headless)."""
    for o in liste:
        if o.type != "MESH":
            continue
        o.data.transform(o.matrix_world)
        o.matrix_world = Matrix.Identity(4)


# ------------------------------------------------------------------ UV + BAKE
def textures(objs):
    return [o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur")]


def uv_atlas(objs, angle=55, marge=0.004):
    """UN atlas UV commun à toutes les pièces (une seule série de 4 cartes dans Roblox). Headless de préférence."""
    tex = textures(objs)
    vl = bpy.context.view_layer
    vl.update()
    for o in vl.objects:
        if o is not None:
            o.select_set(False)
    for o in tex:
        o.select_set(True)
    vl.objects.active = tex[0]
    with bpy.context.temp_override(active_object=tex[0], object=tex[0], selected_objects=tex, selected_editable_objects=tex):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0.003, area_weight=0.0,
                                 correct_aspect=True, scale_to_bounds=False)
        try:
            bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, margin=marge)
        except TypeError:
            bpy.ops.uv.pack_islands(rotate=True, margin=marge)
        bpy.ops.object.mode_set(mode="OBJECT")


def cuire_atlas(objs, dossier, prefixe, res=1024):
    """-> <prefixe>_Couleur.png (sRGB), _Metal.png, _Rugosite.png, _Normale.png (tangente OpenGL Y+ comme Roblox)."""
    return CS["cuire"](objs, dossier, prefixe, res=res, cibles=textures(objs))


def appliquer_cuit(objs, dossier, prefixe):
    """Remplace tous les matériaux par les cartes cuites (contrôle « comme dans Roblox »)."""
    m = CS["mat_cuit"]("SKB_Cuit_" + prefixe, dossier, prefixe)
    for o in textures(objs):
        o.data.materials.clear()
        o.data.materials.append(m)


# ------------------------------------------------------------------ RENDUS DE CONTRÔLE
def _angles(rx, ry, rz):
    return Matrix.Rotation(rx, 4, "X") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rz, 4, "Z")


def rendu_jeu(objs, fichier, mode="hanche", echantillons=64, bras_couleur=(0.42, 0.24, 0.15), chien=0.42,
              ciel=(0.42, 0.55, 0.78), soleil=3.2):
    """Caméra du jeu : mode « hanche » = SHERIFF_HANCHE d'ArenaJeu (pose de repos en vue FPS) ; mode « ads » =
    visée (caméra à LigneVisee au-dessus de la prise, 2,7 studs derrière, regard droit devant). FOV vertical 80°,
    1280x720, bras du jeu (Bras.fbx) couleur bras_couleur. Le chien est armé (0.42 rad) comme en jeu au repos.
    ciel / soleil : lumière d'une map claire (défaut) ; ex. ciel=(0.16, 0.18, 0.24), soleil=1.6 pour une map sombre."""
    s = SCENE or bpy.context.scene
    cycles(echantillons)
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1280, 720, 100
    s.view_settings.view_transform = "Standard"
    prise = pos(objs["Marqueur_Prise"])
    bout = pos(objs["Marqueur_Bout"])
    haut = (pos(objs["Marqueur_Haut"]) - prise).normalized()
    av = bout - prise
    av = av - haut * av.dot(haut)
    k = 2.3 / av.length
    lv = (pos(objs["Marqueur_Visee"]) - prise).dot(haut) * k
    if mode == "ads":
        hanche = Matrix.Translation((0.0, -lv, -2.7))
    else:
        hanche = Matrix.Translation((1.05, -1.25, -2.6)) @ _angles(0.12, 0.24, 0.16)
    rbx_vers_bl = Matrix(((-1.0 / k, 0.0, 0.0, prise.x), (0.0, 0.0, 1.0 / k, prise.y),
                          (0.0, 1.0 / k, 0.0, prise.z), (0.0, 0.0, 0.0, 1.0)))
    remettre = poser(objs, chien=chien)
    temp = []
    w = bpy.data.worlds.new("SKB_Monde_Jeu")
    try:
        w.use_nodes = True
    except Exception:
        pass
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (ciel[0], ciel[1], ciel[2], 1.0)
    bg.inputs[1].default_value = 0.9
    ancien_monde = s.world
    s.world = w
    sd = bpy.data.lights.new("SKB_Soleil", "SUN")
    sd.energy = soleil
    so = bpy.data.objects.new("SKB_Soleil", sd)
    COLL.objects.link(so)
    so.rotation_euler = (math.radians(50), math.radians(-20), math.radians(35))
    temp.append(so)
    # bras du jeu (même pose que rendu_vue_jeu des skins simples)
    avant = set(bpy.data.objects)
    bras_fbx = os.path.join(RACINE, "Bras.fbx")
    if os.path.exists(bras_fbx):
        bpy.ops.import_scene.fbx(filepath=bras_fbx)
        nouv = [o for o in bpy.data.objects if o not in avant]
        for o in nouv:
            lier(o)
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
            peau.data.materials.append(mat_uni("SKB_Peau", tuple(int(v * 255) for v in bras_couleur), 0.0, 0.8))

            def regard(pos, cible, up=Vector((0, 1, 0))):
                lk = (cible - pos).normalized()
                dr = lk.cross(up).normalized()
                u = dr.cross(lk)
                return Matrix(((dr.x, u.x, -lk.x, pos.x), (dr.y, u.y, -lk.y, pos.y), (dr.z, u.z, -lk.z, pos.z), (0, 0, 0, 1)))
            # bras posé comme en jeu (brasAccroche relatif à SHERIFF_HANCHE), puis gardé collé à l'arme en ADS
            h0 = Matrix.Translation((1.05, -1.25, -2.6)) @ _angles(0.12, 0.24, 0.16)
            grip = h0 @ Vector((0.0, -0.12, 0.14))
            coude = Vector((0.9, -1.05, 1.5)).normalized()
            peau.matrix_world = rbx_vers_bl @ (h0.inverted() @ regard(grip, grip - coude))
            for o in nouv:
                if o is not peau:
                    o.hide_render = True
    cam_raw = rbx_vers_bl @ hanche.inverted()
    loc, rot, _ = cam_raw.decompose()
    cd = bpy.data.cameras.new("SKB_Cam_Jeu")
    cd.sensor_fit = "VERTICAL"
    cd.angle_y = math.radians(80.0)
    cd.clip_start = 0.001
    co = bpy.data.objects.new("SKB_Cam_Jeu", cd)
    COLL.objects.link(co)
    co.matrix_world = Matrix.Translation(loc) @ rot.to_matrix().to_4x4()
    temp.append(co)
    ancienne_cam = s.camera
    s.camera = co
    os.makedirs(os.path.dirname(fichier), exist_ok=True)
    s.render.filepath = fichier
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("  rendu %s %.1f s -> %s" % (mode, time.time() - t0, fichier))
    s.camera = ancienne_cam
    s.world = ancien_monde
    for o in temp:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.worlds.remove(w)
    remettre()


def rendu_vitrine(objs, dossier, prefixe="vitrine", plans=("hero", "profil", "detail"), ambiance="studio",
                  echantillons=96, chien=0.42):
    """Rendus vitrine avec le studio de la skill blender-armes (sol brillant, éclairage 4 points)."""
    G = {"__name__": "studio"}
    exec(compile(open(STUDIO, encoding="utf-8").read(), STUDIO, "exec"), G)
    remettre = poser(objs, chien=chien)
    arme = textures(objs)
    G["studio"](cibles=[o.name for o in arme], ambiance=ambiance)
    G["rendre"](dossier, plans=list(plans), echantillons=echantillons, prefixe=prefixe,
                vise_detail=tuple(pos(objs["Marqueur_Centre"])))
    G["demonter"]()
    remettre()


def rendu_planche_mecanique(objs, dossier, echantillons=32):
    """4 rendus « profil gauche » des pièces animées : repos, tir (chien abattu + détente tirée), barillet tourné de
    30°, barillet ouvert (recharge). Sert à vérifier qu'aucune pièce ne traverse une autre."""
    G = {"__name__": "studio"}
    exec(compile(open(STUDIO, encoding="utf-8").read(), STUDIO, "exec"), G)
    arme = textures(objs)
    poses = [("repos", dict(chien=0.42)), ("tir", dict(chien=0.0, detente=0.45)),
             ("barillet30", dict(chien=0.42, barillet=math.radians(30))),
             ("ouvert", dict(chien=0.42, ouverture=math.radians(80)))]
    out = []
    for nom, kw in poses:
        remettre = poser(objs, **kw)
        G["studio"](cibles=[o.name for o in arme], ambiance="doux")
        vues = ["hero"] if nom == "ouvert" else ["profil"]
        out += G["rendre"](dossier, plans=vues, echantillons=echantillons, prefixe="meca_" + nom, resolution=(1280, 720))
        G["demonter"]()
        remettre()
    return out


# ------------------------------------------------------------------ EXPORT
def exporter_fbx(objs, fichier):
    """FBX pour Roblox (meshes seuls, repères compris ; réglages de la skill blender-armes §5)."""
    os.makedirs(os.path.dirname(fichier), exist_ok=True)
    vl = bpy.context.view_layer
    vl.update()
    for o in vl.objects:
        if o is not None:
            o.select_set(False)
    liste = [o for b, o in objs.items() if o.type == "MESH"]
    # les 6 cartouches doivent être 6 objets séparés (le jeu en cache une à chaque tir) : séparation automatique
    neuves = []
    if "Barillet_Cartouches" in objs and not any(c in objs for c in CARTOUCHES):
        G = {"__name__": "separer_cartouches"}
        exec(compile(open(SEPARER, encoding="utf-8").read(), SEPARER, "exec"), G)
        neuves = G["separer"](list(objs.values()))
        liste = [o for o in liste if o is not objs["Barillet_Cartouches"]] + neuves
    for o in liste:
        o.hide_set(False) if EN_DIRECT else None
        o.select_set(True)
    vl.objects.active = liste[0]
    bpy.ops.export_scene.fbx(filepath=fichier, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False,
                             mesh_smooth_type="FACE", use_tspace=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP")
    print("EXPORT FBX :", fichier, os.path.getsize(fichier), "octets,", len(liste), "objets")
    for o in liste:
        if base(o.name).startswith("Marqueur") and EN_DIRECT:
            o.hide_set(True)
    for o in neuves:                                  # objets temporaires : la scène reste comme avant
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(me)
    return fichier
