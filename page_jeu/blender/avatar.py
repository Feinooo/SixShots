# Persos style Roblox (R6 en blocs) pour les images de la page du jeu.
# 1 unité Blender = 1 stud (comme les maps). Le perso regarde vers -Y, pieds en z = 0.
# Usage dans Blender : exec(open(chemin).read()) puis construire_avatar(...)
import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler


def lin(h):
    """Couleur hex sRGB -> linéaire."""
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


def materiau(nom, hexa, rugo=0.55, metal=0.0, emission=0.0, coat=0.0):
    m = bpy.data.materials.get(nom)
    if m is None:
        m = bpy.data.materials.new(nom)
        m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    col = lin(hexa)
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rugo
    b.inputs["Metallic"].default_value = metal
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
    if emission > 0:
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = emission
    return m


def _objet(nom, bm, col, mat, lisse=True):
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    if lisse:
        for p in me.polygons:
            p.use_smooth = True
    me.materials.append(mat)
    o = bpy.data.objects.new(nom, me)
    col.objects.link(o)
    return o


def boite(nom, taille, col, mat, biseau=0.07, segs=3):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * taille[0], v.co.y * taille[1], v.co.z * taille[2]))
    o = _objet(nom, bm, col, mat)
    if biseau > 0:
        md = o.modifiers.new("Biseau", "BEVEL")
        md.width = biseau
        md.segments = segs
        md.limit_method = "NONE"
        md.harden_normals = False
    return o


def cylindre(nom, rayon, hauteur, col, mat, segs=40, biseau=0.0, bsegs=5):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=rayon, radius2=rayon, depth=hauteur)
    o = _objet(nom, bm, col, mat)
    if biseau > 0:
        md = o.modifiers.new("Biseau", "BEVEL")
        md.width = biseau
        md.segments = bsegs
        md.limit_method = "ANGLE"
        md.angle_limit = math.radians(60)
    return o


def sphere(nom, rayon, col, mat, echelle=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=rayon)
    for v in bm.verts:
        v.co = Vector((v.co.x * echelle[0], v.co.y * echelle[1], v.co.z * echelle[2]))
    return _objet(nom, bm, col, mat)


def cone(nom, r1, r2, h, col, mat, segs=32):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=h)
    return _objet(nom, bm, col, mat)


def etoile(nom, r_ext, r_int, epaisseur, col, mat, branches=5):
    bm = bmesh.new()
    pts = []
    for i in range(branches * 2):
        a = math.pi / 2 + i * math.pi / branches
        r = r_ext if i % 2 == 0 else r_int
        pts.append(bm.verts.new((math.cos(a) * r, 0, math.sin(a) * r)))
    f = bm.faces.new(pts)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    vs = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=vs, vec=(0, epaisseur, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _objet(nom, bm, col, mat, lisse=False)
    md = o.modifiers.new("Biseau", "BEVEL")
    md.width = epaisseur * 0.35
    md.segments = 2
    return o


def courbe(nom, points, epaisseur, col, mat):
    cu = bpy.data.curves.new(nom, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = epaisseur
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    cu.materials.append(mat)
    o = bpy.data.objects.new(nom, cu)
    col.objects.link(o)
    return o


def vide(nom, col, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(nom, None)
    e.empty_display_size = 0.3
    col.objects.link(e)
    e.parent = parent
    e.location = loc
    return e


def surface_tete(x, z, rayon=0.62):
    """Point sur l'avant de la tête cylindrique (repère tête, centre en 0)."""
    x = max(-rayon * 0.98, min(rayon * 0.98, x))
    return Vector((x, -math.sqrt(rayon * rayon - x * x), z))


def construire_visage(p, col, tete, expression, noir):
    blanc = materiau("PJ_BlancYeux", "#ffffff", 0.25)
    if expression == "lunettes":
        verre = materiau("PJ_Lunettes", "#101014", 0.08, metal=0.3, coat=1.0)
        reflet = materiau("PJ_RefletLunettes", "#7fe7ff", 0.1, emission=1.5)
        for s in (-1, 1):
            g = boite(p + "Verre" + str(s), (0.42, 0.1, 0.26), col, verre, biseau=0.06)
            g.parent = tete
            g.location = surface_tete(0.25 * s, 0.07) + Vector((0, -0.02, 0))
            g.rotation_euler = (0, 0, math.atan2(g.location.x, -g.location.y) * 1.0)
            r = boite(p + "Reflet" + str(s), (0.07, 0.02, 0.17), col, reflet, biseau=0.02)
            r.parent = tete
            r.location = g.location + Vector((-0.1 * s + 0.05, -0.05, 0.02))
            r.rotation_euler = (0, math.radians(30), g.rotation_euler.z)
        pont = boite(p + "Pont", (0.2, 0.06, 0.05), col, verre, biseau=0.02)
        pont.parent = tete
        pont.location = surface_tete(0, 0.14) + Vector((0, -0.03, 0))
        bouche = [surface_tete(-0.2, -0.27), surface_tete(0.02, -0.31), surface_tete(0.24, -0.2)]
        m = courbe(p + "Bouche", [v + Vector((0, -0.01, 0)) for v in bouche], 0.035, col, noir)
        m.parent = tete
        return
    # yeux : ovales noirs + reflet blanc
    hauteur_oeil = {"fache": 0.34, "surpris": 0.42, "sourire": 0.4, "malin": 0.36}[expression]
    for s in (-1, 1):
        e = sphere(p + "Oeil" + str(s), 0.1, col, noir, echelle=(0.85, 0.35, hauteur_oeil / 0.2))
        e.parent = tete
        e.location = surface_tete(0.2 * s, 0.1) + Vector((0, 0.02, 0))
        e.rotation_euler = (0, 0, math.atan2(e.location.x, -e.location.y))
        b = sphere(p + "Reflet" + str(s), 0.035, col, blanc, echelle=(1, 0.5, 1))
        b.parent = tete
        b.location = surface_tete(0.2 * s + 0.03, 0.15) + Vector((0, -0.02, 0))
    # sourcils
    angle = {"fache": 22, "surpris": -10, "sourire": -6, "malin": 0}[expression]
    for s in (-1, 1):
        sb = boite(p + "Sourcil" + str(s), (0.26, 0.06, 0.07), col, noir, biseau=0.025)
        sb.parent = tete
        hz = 0.33 if expression != "surpris" else 0.4
        if expression == "malin":
            ang = 18 if s < 0 else -12
            hz = 0.31 if s < 0 else 0.38
        else:
            ang = angle * s * -1
        sb.location = surface_tete(0.21 * s, hz) + Vector((0, -0.01, 0))
        sb.rotation_euler = (0, math.radians(ang), math.atan2(sb.location.x, -sb.location.y))
    # bouche
    if expression == "surpris":
        o = sphere(p + "Bouche", 0.1, col, noir, echelle=(0.9, 0.3, 1.15))
        o.parent = tete
        o.location = surface_tete(0, -0.3) + Vector((0, 0.01, 0))
        return
    if expression == "sourire":
        pts = [(-0.26, -0.17), (0, -0.33), (0.26, -0.17)]
    elif expression == "malin":
        pts = [(-0.2, -0.27), (0.05, -0.3), (0.27, -0.16)]
    else:  # fache : dents serrées
        dents = boite(p + "Dents", (0.42, 0.05, 0.13), col, blanc, biseau=0.04)
        dents.parent = tete
        dents.location = surface_tete(0, -0.28) + Vector((0, -0.005, 0))
        cadre = boite(p + "Bouche", (0.48, 0.04, 0.19), col, noir, biseau=0.06)
        cadre.parent = tete
        cadre.location = surface_tete(0, -0.28) + Vector((0, 0.012, 0))
        return
    m = courbe(p + "Bouche", [surface_tete(x, z) + Vector((0, -0.005, 0)) for x, z in pts], 0.035, col, noir)
    m.parent = tete


def construire_avatar(nom, collection_parent, peau="#f5cd30", haut="#e8333f", bas="#2f62c9", chaussures="#f2f2f2",
                      cheveux="#1d1a1a", coiffure="pointes", expression="malin", etoile_sherif=False,
                      capuche=False, accent="#ffcc33"):
    """Construit un perso et rend le dict de ses articulations (vides) à tourner pour la pose."""
    col = bpy.data.collections.new(nom)
    collection_parent.children.link(col)
    p = nom + "_"
    m_peau = materiau(p + "Peau", peau, 0.5)
    m_haut = materiau(p + "Haut", haut, 0.75)
    m_bas = materiau(p + "Bas", bas, 0.8)
    m_chaus = materiau(p + "Chaussures", chaussures, 0.5)
    m_chev = materiau(p + "Cheveux", cheveux, 0.45)
    m_acc = materiau(p + "Accent", accent, 0.35)
    noir = materiau("PJ_Noir", "#121212", 0.3)
    or_ = materiau("PJ_OrEtoile", "#ffc21a", 0.25, metal=1.0)

    racine = vide(p + "Racine", col)
    torse_j = vide(p + "Torse", col, (0, 0, 2.0), racine)  # pivot du torse = bassin
    torse = boite(p + "TorseBloc", (2.0, 1.0, 2.0), col, m_haut, biseau=0.09)
    torse.parent = torse_j
    torse.location = (0, 0, 1.0)
    # bande en bas du haut (ourlet) + col
    ourlet = boite(p + "Ourlet", (2.04, 1.04, 0.22), col, m_acc, biseau=0.06)
    ourlet.parent = torse_j
    ourlet.location = (0, 0, 0.12)
    if capuche:
        cap = boite(p + "Capuche", (1.5, 0.55, 0.55), col, m_haut, biseau=0.2, segs=4)
        cap.parent = torse_j
        cap.location = (0, 0.42, 2.0)
        for s in (-1, 1):
            cordon = cylindre(p + "Cordon" + str(s), 0.04, 0.6, col, m_acc, segs=12)
            cordon.parent = torse_j
            cordon.location = (0.22 * s, -0.53, 1.55)
    if etoile_sherif:
        st = etoile(p + "Etoile", 0.32, 0.14, 0.08, col, or_)
        st.parent = torse_j
        st.location = (0.5, -0.58, 1.45)
        st.rotation_euler = (0, math.radians(8), 0)

    cou_j = vide(p + "Cou", col, (0, 0, 2.0), torse_j)
    tete = cylindre(p + "Tete", 0.62, 1.22, col, m_peau, segs=48, biseau=0.32, bsegs=6)
    tete.parent = cou_j
    tete.location = (0, 0, 0.63)
    tete_vide = vide(p + "TeteRepere", col, (0, 0, 0.63), cou_j)
    construire_visage(p, col, tete_vide, expression, noir)

    # coiffure
    if coiffure == "pointes":
        dessus = boite(p + "CheveuxDessus", (1.32, 1.32, 0.34), col, m_chev, biseau=0.15, segs=3)
        dessus.parent = tete_vide
        dessus.location = (0, 0.06, 0.68)
        # mèches en pointes qui partent vers le haut et le côté
        for i, (x, y, z, rx, ry, rz) in enumerate([(-0.42, -0.42, 0.72, 35, 30, 10), (-0.12, -0.48, 0.78, 40, 12, -4),
                                                    (0.2, -0.45, 0.8, 42, -6, 6), (0.48, -0.36, 0.74, 34, -24, -8),
                                                    (0.0, 0.1, 0.92, 20, 0, 0), (-0.38, 0.25, 0.86, 10, 28, 0),
                                                    (0.4, 0.25, 0.86, 10, -28, 0)]):
            m = boite(p + "Meche" + str(i), (0.38, 0.34, 0.6), col, m_chev, biseau=0.13, segs=3)
            m.parent = tete_vide
            m.location = (x, y, z)
            m.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
            m.scale = (1, 1, 1)
    elif coiffure == "casquette":
        calotte = sphere(p + "Calotte", 0.7, col, m_acc, echelle=(1.0, 1.0, 0.62))
        calotte.parent = tete_vide
        calotte.location = (0, 0, 0.42)
        visiere = boite(p + "Visiere", (1.0, 0.75, 0.08), col, m_acc, biseau=0.03)
        visiere.parent = tete_vide
        visiere.location = (0, -0.82, 0.42)
        visiere.rotation_euler = (math.radians(-8), 0, 0)
        bouton = sphere(p + "Bouton", 0.08, col, m_chev)
        bouton.parent = tete_vide
        bouton.location = (0, 0, 0.86)
    elif coiffure == "bonnet_noel":
        rouge = materiau("PJ_RougeNoel", "#d8202b", 0.7)
        blanc = materiau("PJ_BlancNoel", "#f7f7f7", 0.9)
        base = cylindre(p + "BonnetRebord", 0.74, 0.3, col, blanc, segs=40, biseau=0.12)
        base.parent = tete_vide
        base.location = (0, 0, 0.5)
        c = cone(p + "BonnetCone", 0.68, 0.12, 1.2, col, rouge)
        c.parent = tete_vide
        c.location = (0.18, 0.15, 1.1)
        c.rotation_euler = (math.radians(18), math.radians(-28), 0)
        pompon = sphere(p + "Pompon", 0.2, col, blanc)
        pompon.parent = tete_vide
        pompon.location = (0.52, 0.42, 1.55)

    # bras : manche + main, pivot à l'épaule
    joints = {"racine": racine, "torse": torse_j, "cou": cou_j}
    for cote, s in (("D", -1), ("G", 1)):  # D = main droite du perso (-X quand il regarde -Y)
        ep = vide(p + "Epaule" + cote, col, (1.5 * s, 0, 1.75), torse_j)
        manche = boite(p + "Manche" + cote, (1.02, 1.02, 1.15), col, m_haut, biseau=0.08)
        manche.parent = ep
        manche.location = (0, 0, -0.32)
        main = boite(p + "Main" + cote, (0.94, 0.94, 0.95), col, m_peau, biseau=0.1)
        main.parent = ep
        main.location = (0, 0, -1.3)
        poing = vide(p + "Poing" + cote, col, (0, 0, -1.6), ep)
        joints["epaule" + cote] = ep
        joints["poing" + cote] = poing
        hanche = vide(p + "Hanche" + cote, col, (0.5 * s, 0, 2.0), racine)
        jambe = boite(p + "Jambe" + cote, (0.98, 1.0, 1.55), col, m_bas, biseau=0.08)
        jambe.parent = hanche
        jambe.location = (0, 0, -0.8)
        chaus = boite(p + "Chaussure" + cote, (1.04, 1.18, 0.5), col, m_chaus, biseau=0.14)
        chaus.parent = hanche
        chaus.location = (0, -0.06, -1.76)
        joints["hanche" + cote] = hanche
    return col, joints


def poser(j, **rot):
    """poser(joints, epauleD=(x,y,z) degrés, ...)."""
    for k, v in rot.items():
        j[k].rotation_euler = Euler([math.radians(a) for a in v], "XYZ")


def copier_arme(nom, col):
    """Copie une arme de la scène PageJeu_Armes (son pivot + enfants) dans la collection col. Rend le pivot copié."""
    src = bpy.data.objects["PJ_Pivot_" + nom]
    mp = {}

    def rec(o):
        c = o.copy()
        mp[o] = c
        col.objects.link(c)
        for e in o.children:
            rec(e)
    rec(src)
    for o, c in mp.items():
        if o.parent in mp:
            c.parent = mp[o.parent]
    return mp[src]


def tenir_arme_dir(pivot_arme, poing, crosse=(0, 1, 0), echelle=7.5, recul=-0.3, haut=-0.05):
    """Accroche l'arme au poing : canon le long du bras (-Z local), crosse vers la direction locale donnée."""
    c = Vector(crosse).normalized()
    y = Vector((0, 0, 1))
    z = -c
    x = y.cross(z)
    m = Matrix((x, y, z)).transposed()
    pivot_arme.parent = poing
    pivot_arme.matrix_parent_inverse = Matrix.Identity(4)
    pivot_arme.location = c * haut + Vector((0, 0, recul))
    pivot_arme.rotation_euler = m.to_euler()
    pivot_arme.scale = (echelle,) * 3


def barillet_geant(col, nom, rayon=2.2, epaisseur=0.7):
    """Barillet doré géant avec 6 balles (le « six » de Six Shots), face vers -Y."""
    or_ = materiau("PJ_OrBarillet", "#ffb800", 0.22, metal=1.0)
    laiton = materiau("PJ_Laiton", "#e8a33a", 0.3, metal=1.0)
    cuivre = materiau("PJ_Amorce", "#c8643c", 0.35, metal=1.0)
    sombre = materiau("PJ_TrouBarillet", "#2a1a08", 0.6)
    racine = vide(nom, col)
    corps = cylindre(nom + "_Corps", rayon, epaisseur, col, or_, segs=64, biseau=0.18)
    corps.parent = racine
    corps.rotation_euler = (math.radians(90), 0, 0)
    centre = cylindre(nom + "_Axe", rayon * 0.2, epaisseur * 1.15, col, materiau("PJ_OrSombre", "#a86d00", 0.3, metal=1.0), segs=32, biseau=0.05)
    centre.parent = racine
    centre.rotation_euler = (math.radians(90), 0, 0)
    for i in range(6):
        a = math.radians(90 + i * 60)
        p = Vector((math.cos(a) * rayon * 0.6, 0, math.sin(a) * rayon * 0.6))
        trou = cylindre(nom + "_Trou" + str(i), rayon * 0.27, epaisseur * 1.02, col, sombre, segs=32)
        trou.parent = racine
        trou.location = p + Vector((0, -0.01, 0))
        trou.rotation_euler = (math.radians(90), 0, 0)
        culot = cylindre(nom + "_Culot" + str(i), rayon * 0.22, 0.12, col, laiton, segs=32, biseau=0.03)
        culot.parent = racine
        culot.location = p + Vector((0, -epaisseur / 2 - 0.02, 0))
        culot.rotation_euler = (math.radians(90), 0, 0)
        am = cylindre(nom + "_Amorce" + str(i), rayon * 0.08, 0.14, col, cuivre, segs=24, biseau=0.02)
        am.parent = racine
        am.location = p + Vector((0, -epaisseur / 2 - 0.05, 0))
        am.rotation_euler = (math.radians(90), 0, 0)
    return racine


def prise_locale(pivot_arme, couteau=False):
    """Centre de la crosse dans le repère du pivot (avant échelle) : bas de l'arme, côté arrière.
    Couteau : centre du manche (le quart arrière, côté +Y)."""
    inv = pivot_arme.matrix_world.inverted()
    pts = []
    for o in pivot_arme.children_recursive:
        if o.type != "MESH":
            continue
        m = inv @ o.matrix_world
        pts.extend(m @ v.co for v in o.data.vertices)
    if couteau:
        ymin = min(p.y for p in pts)
        ymax = max(p.y for p in pts)
        manche = [p for p in pts if p.y > ymax - 0.22 * (ymax - ymin)]
        return sum(manche, Vector()) / len(manche)
    zmin = min(p.z for p in pts)
    zmax = max(p.z for p in pts)
    h = zmax - zmin
    bas = [p for p in pts if p.z < zmin + 0.3 * h]
    y = sum(p.y for p in bas) / len(bas)
    x = sum(p.x for p in bas) / len(bas)
    # échelle actuelle du pivot retirée (les points sont déjà dans son repère)
    return Vector((x, y, zmin + 0.42 * h))


def tenir_arme(pivot_arme, poing, crosse=(0, 1, 0), echelle=7.5, haut=0.0, couteau=False):
    """Met la crosse de l'arme dans le poing (canon le long du bras, crosse vers « crosse » en local)."""
    bpy.context.view_layer.update()
    g = prise_locale(pivot_arme, couteau)
    c = Vector(crosse).normalized()
    y = Vector((0, 0, 1))
    z = -c
    x = y.cross(z)
    m = Matrix((x, y, z)).transposed()
    pivot_arme.parent = poing
    pivot_arme.matrix_parent_inverse = Matrix.Identity(4)
    pivot_arme.rotation_euler = m.to_euler()
    pivot_arme.scale = (echelle,) * 3
    centre_main = Vector((0, 0, 0.32)) + c * haut
    pivot_arme.location = centre_main - m @ (g * echelle)


def couronne(col, nom, parent, loc=(0, 0, 0.95), echelle=1.0):
    """Couronne dorée (comme celle du n°1 du classement)."""
    or_ = materiau("PJ_OrCouronne", "#ffc21a", 0.2, metal=1.0)
    rubis = materiau("PJ_Rubis", "#e0102a", 0.1, coat=1.0)
    saphir = materiau("PJ_Saphir", "#1f6bff", 0.1, coat=1.0)
    r = vide(nom, col, loc, parent)
    r.scale = (echelle,) * 3
    anneau = cylindre(nom + "_Anneau", 0.72, 0.38, col, or_, segs=48, biseau=0.06)
    anneau.parent = r
    for i in range(8):
        a = i * math.pi / 4
        p = cone(nom + "_Pointe" + str(i), 0.2, 0.02, 0.55, col, or_)
        p.parent = r
        p.location = (math.cos(a) * 0.66, math.sin(a) * 0.66, 0.42)
        b = sphere(nom + "_Perle" + str(i), 0.07, col, or_)
        b.parent = r
        b.location = (math.cos(a) * 0.66, math.sin(a) * 0.66, 0.72)
        g = sphere(nom + "_Gemme" + str(i), 0.1, col, rubis if i % 2 == 0 else saphir, echelle=(1, 0.6, 1))
        g.parent = r
        g.location = (math.cos(a) * 0.74, math.sin(a) * 0.74, 0.0)
        g.rotation_euler = (0, 0, a + math.pi / 2)
    return r
