# Outils de mise en page pour les images de la page du jeu (icône + vignettes).
# exec(open(chemin).read()) dans le Blender ouvert, après avatar.py.
import bpy, math, os
from mathutils import Vector, Euler

POLICE_TITRE = r"C:\Users\User\Documents\SixShots\page_jeu\polices\LuckiestGuy-Regular.ttf"
POLICE_TEXTE = r"C:\Users\User\Documents\SixShots\page_jeu\polices\FredokaOne-Regular.ttf"
SORTIE = r"C:\Users\User\Documents\SixShots\page_jeu\images"


def nouvelle_scene(nom, res=(1920, 1080), echantillons=96):
    sc = bpy.data.scenes.get(nom)
    if sc is not None:
        # 1) détacher d'abord tout ce qui n'est pas à cette scène (maps liées comme Snowglobe) : on n'y touche JAMAIS
        for c in list(sc.collection.children):
            if c.name != nom + "_Objets":
                sc.collection.children.unlink(c)
        # 2) ne supprimer que les objets de NOTRE collection
        propre = bpy.data.collections.get(nom + "_Objets")
        if propre is not None:
            for c in [propre] + list(propre.children_recursive):
                for o in list(c.objects):
                    bpy.data.objects.remove(o, do_unlink=True)
            for c in list(propre.children_recursive):
                bpy.data.collections.remove(c)
            bpy.data.collections.remove(propre)
        for o in list(sc.collection.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        sc = bpy.data.scenes.new(nom)
    bpy.context.window.scene = sc
    r = sc.render
    r.resolution_x, r.resolution_y = res
    r.resolution_percentage = 100
    r.film_transparent = False
    try:
        r.engine = "BLENDER_EEVEE"
    except TypeError:
        pass
    ee = sc.eevee
    ee.taa_render_samples = echantillons
    for attr, val in (("use_raytracing", True), ("use_shadows", True), ("use_gtao", True)):
        if hasattr(ee, attr):
            setattr(ee, attr, val)
    vs = sc.view_settings
    try:
        vs.view_transform = "Standard"
        vs.look = "None"
    except TypeError:
        pass
    vs.exposure = 0.0
    vs.gamma = 1.0
    w = bpy.data.worlds.new(nom + "_Monde")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.35, 0.5, 0.8, 1)
    bg.inputs["Strength"].default_value = 0.6
    sc.world = w
    col = bpy.data.collections.new(nom + "_Objets")
    sc.collection.children.link(col)
    return sc, col


def camera(sc, col, loc, cible, focale=50, mise_au_point=None, ouverture=2.8):
    cd = bpy.data.cameras.new(sc.name + "_Cam")
    cd.lens = focale
    cd.sensor_width = 36
    o = bpy.data.objects.new(sc.name + "_Cam", cd)
    col.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(cible) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = o
    if mise_au_point:
        cd.dof.use_dof = True
        cd.dof.focus_distance = mise_au_point
        cd.dof.aperture_fstop = ouverture
    return o


def demi_largeur(cam, d):
    sc = bpy.context.window.scene
    lg = d * cam.data.sensor_width / (2 * cam.data.lens)
    return lg, lg * sc.render.resolution_y / sc.render.resolution_x


def ecran(cam, u, v, d):
    """Coordonnées écran (u, v dans [-1, 1], 0 = centre) à la distance d -> position locale caméra."""
    lg, ht = demi_largeur(cam, d)
    return Vector((u * lg, v * ht, -d))


def lumiere(col, nom, loc, cible, energie, taille, couleur=(1, 1, 1), type_="AREA"):
    l = bpy.data.lights.new(nom, type_)
    l.energy = energie
    l.color = couleur
    if type_ == "AREA":
        l.size = taille
    elif type_ == "SPOT":
        l.spot_size = math.radians(taille)
    o = bpy.data.objects.new(nom, l)
    col.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(cible) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def _hex(h):
    return lin(h)


def mat_degrade(nom, bas, haut, emission=0.5, rugo=0.3, axe="Y", stops=None):
    """Matériau en dégradé vertical (coordonnées générées de l'objet)."""
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    rp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs[axe], rp.inputs["Fac"])
    el = rp.color_ramp.elements
    pts = stops or [(0.0, bas), (1.0, haut)]
    el[0].position, el[0].color = pts[0][0], (*_hex(pts[0][1]), 1)
    el[1].position, el[1].color = pts[-1][0], (*_hex(pts[-1][1]), 1)
    for pos, c in pts[1:-1]:
        e = el.new(pos)
        e.color = (*_hex(c), 1)
    sombre = nt.nodes.new("ShaderNodeMix")
    sombre.data_type = "RGBA"
    sombre.blend_type = "MULTIPLY"
    sombre.inputs[0].default_value = 1.0
    sombre.inputs[7].default_value = (0.35, 0.35, 0.35, 1)
    nt.links.new(rp.outputs["Color"], sombre.inputs[6])
    nt.links.new(sombre.outputs[2], bs.inputs["Base Color"])
    nt.links.new(rp.outputs["Color"], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = emission
    bs.inputs["Roughness"].default_value = rugo
    if "Coat Weight" in bs.inputs:
        bs.inputs["Coat Weight"].default_value = 0.0
    if "Specular IOR Level" in bs.inputs:
        bs.inputs["Specular IOR Level"].default_value = 0.08
    nt.links.new(bs.outputs[0], out.inputs[0])
    return m


def mat_plat(nom, h, emission=1.0):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*_hex(h), 1)
    em.inputs["Strength"].default_value = emission
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def texte(col, nom, corps, taille, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), police=None,
          haut="#fff36b", bas="#ff9d00", contour="#1a1240", epaisseur=0.07, profondeur=0.22,
          decalage_ombre=(0.03, -0.07), interligne=0.85, penche=0.0, emission=0.35, cote="#3a1f8a"):
    """Gros titre façon vignette Roblox : remplissage en dégradé + contour épais + tranche 3D."""
    f = bpy.data.fonts.load(police or POLICE_TITRE, check_existing=True)
    m_fill = mat_degrade(nom + "_Remplissage", bas, haut, emission=emission)
    m_cont = mat_plat(nom + "_Contour", contour, 1.0)
    m_cote = mat_plat(nom + "_Tranche", cote, 1.0)
    objs = []
    cu = bpy.data.curves.new(nom, "FONT")
    cu.body = corps
    cu.font = f
    cu.size = taille
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.space_line = interligne
    cu.shear = penche
    cu.extrude = 0.015 * taille
    cu.resolution_u = 6
    o = bpy.data.objects.new(nom, cu)
    col.objects.link(o)
    o.data.materials.append(m_fill)
    o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    objs.append(o)
    # contour : le texte plat recopié en cercle autour de lui-même (dilatation ronde, aucune pointe aux angles)
    plat = bpy.data.curves.new(nom + "_Plat", "FONT")
    for attr in ("body", "font", "size", "align_x", "align_y", "space_line", "shear", "resolution_u"):
        setattr(plat, attr, getattr(cu, attr))
    tmp = bpy.data.objects.new(nom + "_Tmp", plat)
    col.objects.link(tmp)
    bpy.context.view_layer.update()
    base = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp, do_unlink=True)
    bpy.data.curves.remove(plat)
    bv = [v.co.copy() for v in base.vertices]
    bf = [tuple(p.vertices) for p in base.polygons]
    bpy.data.meshes.remove(base)
    r = epaisseur * taille
    decs = [(0.0, 0.0)] + [(math.cos(a) * r, math.sin(a) * r) for a in
                           (i * 2 * math.pi / 28 for i in range(28))] + \
           [(math.cos(a) * r * 0.55, math.sin(a) * r * 0.55) for a in (i * 2 * math.pi / 14 for i in range(14))]
    verts, faces = [], []
    for dx, dy in decs:
        k = len(verts)
        verts.extend((v.x + dx, v.y + dy, 0.0) for v in bv)
        faces.extend(tuple(i + k for i in f_) for f_ in bf)
    for suffixe, mat, dz in (("_Contour", m_cont, -0.03 * taille), ("_Tranche", m_cote, -0.06 * taille)):
        me = bpy.data.meshes.new(nom + suffixe)
        me.from_pydata(verts, [], faces)
        me.materials.append(mat)
        oc = bpy.data.objects.new(nom + suffixe, me)
        col.objects.link(oc)
        oc.parent = parent
        oc.location = Vector(loc) + Euler(rot).to_matrix() @ Vector((0, 0, dz))
        oc.rotation_euler = rot
        if suffixe == "_Tranche":
            # épaisseur 3D = le contour empilé vers l'arrière et en biais
            n = 12
            md = oc.modifiers.new("Empilement", "ARRAY")
            md.count = n
            md.use_relative_offset = False
            md.use_constant_offset = True
            md.constant_offset_displace = (decalage_ombre[0] * taille / n, decalage_ombre[1] * taille / n,
                                           -profondeur * taille / n)
        objs.append(oc)
    return objs


def fond_rayons(col, nom, parent, d, taille, c1="#ffb703", c2="#ffd23f", centre="#fff6c7", bord="#ff7a00",
                rayons=18, u=0.0, v=0.0, emission=1.0, cam=None, torsion=0.0):
    """Plan de fond avec rayons de soleil (comme les vignettes de simulateurs)."""
    me = bpy.data.meshes.new(nom)
    s = taille
    me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new(nom, me)
    col.objects.link(o)
    o.parent = parent
    o.location = (0, 0, -d)
    m = bpy.data.materials.new(nom + "_Mat")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = emission
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # centre des rayons (u, v en coordonnées écran -> objet)
    lg, ht = demi_largeur(cam, d) if cam else (s, s)
    dec = nt.nodes.new("ShaderNodeVectorMath")
    dec.operation = "SUBTRACT"
    dec.inputs[1].default_value = (u * lg, v * ht, 0)
    nt.links.new(tc.outputs["Object"], dec.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(dec.outputs[0], sep.inputs[0])
    at = nt.nodes.new("ShaderNodeMath")
    at.operation = "ARCTAN2"
    nt.links.new(sep.outputs["Y"], at.inputs[0])
    nt.links.new(sep.outputs["X"], at.inputs[1])
    lgn = nt.nodes.new("ShaderNodeVectorMath")
    lgn.operation = "LENGTH"
    nt.links.new(dec.outputs[0], lgn.inputs[0])
    tw = nt.nodes.new("ShaderNodeMath")
    tw.operation = "MULTIPLY_ADD"
    tw.inputs[1].default_value = torsion
    nt.links.new(lgn.outputs["Value"], tw.inputs[0])
    nt.links.new(at.outputs[0], tw.inputs[2])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = rayons / (2 * math.pi)
    nt.links.new(tw.outputs[0], mul.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath")
    fr.operation = "FRACT"
    nt.links.new(mul.outputs[0], fr.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.5
    nt.links.new(fr.outputs[0], gt.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*_hex(c1), 1)
    mix.inputs[7].default_value = (*_hex(c2), 1)
    nt.links.new(gt.outputs[0], mix.inputs[0])
    # halo clair au centre, bords plus foncés
    norm = nt.nodes.new("ShaderNodeMath")
    norm.operation = "DIVIDE"
    norm.inputs[1].default_value = max(lg, ht) * 1.25
    nt.links.new(lgn.outputs["Value"], norm.inputs[0])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(norm.outputs[0], rp.inputs["Fac"])
    el = rp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (*_hex(centre), 1)
    el[1].position, el[1].color = 1.0, (*_hex(bord), 1)
    milieu = el.new(0.32)
    milieu.color = (1, 1, 1, 1)
    melange = nt.nodes.new("ShaderNodeMix")
    melange.data_type = "RGBA"
    melange.blend_type = "MULTIPLY"
    melange.inputs[0].default_value = 1.0
    nt.links.new(mix.outputs[2], melange.inputs[6])
    nt.links.new(rp.outputs["Color"], melange.inputs[7])
    # centre très clair par-dessus
    cl = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(norm.outputs[0], cl.inputs["Fac"])
    cl.color_ramp.elements[0].position = 0.0
    cl.color_ramp.elements[0].color = (1, 1, 1, 1)
    cl.color_ramp.elements[1].position = 0.28
    cl.color_ramp.elements[1].color = (0, 0, 0, 1)
    fin = nt.nodes.new("ShaderNodeMix")
    fin.data_type = "RGBA"
    nt.links.new(cl.outputs["Color"], fin.inputs[0])
    nt.links.new(melange.outputs[2], fin.inputs[6])
    fin.inputs[7].default_value = (*_hex(centre), 1)
    nt.links.new(fin.outputs[2], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs[0])
    me.materials.append(m)
    return o


def plan_image(col, nom, chemin, parent, loc, largeur, rot=(0, 0, 0), emission=1.0, ombre_bord=False):
    """Plan qui affiche une image (vraie capture du jeu, image du vote...)."""
    img = bpy.data.images.load(chemin, check_existing=True)
    w, h = img.size
    hl = largeur / 2
    hh = hl * h / w
    me = bpy.data.meshes.new(nom)
    me.from_pydata([(-hl, -hh, 0), (hl, -hh, 0), (hl, hh, 0), (-hl, hh, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    o = bpy.data.objects.new(nom, me)
    col.objects.link(o)
    o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    m = bpy.data.materials.new(nom + "_Mat")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = emission
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = img
    tx.extension = "EXTEND"
    nt.links.new(tx.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs[0])
    me.materials.append(m)
    return o


def rendre(sc, fichier, pourcent=100):
    os.makedirs(SORTIE, exist_ok=True)
    sc.render.resolution_percentage = pourcent
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = os.path.join(SORTIE, fichier)
    bpy.ops.render.render(write_still=True, scene=sc.name)
    return sc.render.filepath


def ciel(sc, haut="#3d8bff", bas="#bfe8ff", force=1.0):
    """Ciel en dégradé (vu par la caméra) + lumière douce."""
    w = sc.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = force
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(sep.outputs["Z"], rp.inputs["Fac"])
    el = rp.color_ramp.elements
    el[0].position, el[0].color = 0.5, (*lin(bas), 1)
    el[1].position, el[1].color = 0.75, (*lin(haut), 1)
    nt.links.new(rp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs[0], out.inputs[0])


def decor_arene(col, taille=70, plots=True):
    """Petite arène façon TOYBOX : sol blanc à picots, blocs colorés, barils rouges du jeu."""
    blanc = materiau("PJ_SolBlanc", "#b8c4d6", 0.7)
    me = bpy.data.meshes.new("Arene_Sol")
    s = taille
    me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    sol = bpy.data.objects.new("Arene_Sol", me)
    col.objects.link(sol)
    me.materials.append(blanc)
    if plots:
        p = cylindre("Arene_Plot", 0.3, 0.12, col, blanc, segs=16, biseau=0.03, bsegs=2)
        p.location = (-s + 0.5, -s + 0.5, 0.1)
        for ax, n in ((0, 0), (1, 1)):
            md = p.modifiers.new("Rangee" + str(n), "ARRAY")
            md.count = int(2 * s)
            md.use_relative_offset = False
            md.use_constant_offset = True
            md.constant_offset_displace = (1.0, 0, 0) if ax == 0 else (0, 1.0, 0)
    couleurs = ["#ff8a1f", "#2f7bff", "#ffd23f", "#2fd36b", "#ff4d6d", "#8a5cff"]
    blocs = [((-9, 9, 1.5), (6, 3, 3), 0), ((10, 12, 2), (4, 4, 4), 1), ((-16, 22, 3), (8, 4, 6), 2),
             ((18, 26, 2.5), (6, 6, 5), 3), ((3, 36, 3), (8, 4, 6), 1), ((-24, 8, 2), (4, 8, 4), 5),
             ((25, 6, 1.5), (5, 3, 3), 0), ((-6, 40, 6), (8, 6, 12), 1), ((14, 44, 5), (6, 6, 10), 2),
             ((-30, 34, 4), (6, 6, 8), 3), ((32, 30, 3), (6, 6, 6), 4)]
    for i, (loc, dim, c) in enumerate(blocs):
        m = materiau("PJ_Bloc" + str(c), couleurs[c], 0.45)
        b = boite("Arene_Bloc" + str(i), dim, col, m, biseau=0.25)
        b.location = loc
    rouge = materiau("PJ_BarilRouge", "#d91f26", 0.35)
    bande = materiau("PJ_BarilBande", "#f4f4f4", 0.5)
    for i, loc in enumerate([(-6.5, 5.5), (7.5, 7.5), (-12, 15), (4, 17), (16, 18)]):
        b = cylindre("Arene_Baril" + str(i), 0.85, 2.5, col, rouge, segs=32, biseau=0.12)
        b.location = (loc[0], loc[1], 1.25)
        for z in (0.7, 1.8):
            bd = cylindre("Arene_BarilBande" + str(i) + "_" + str(z), 0.87, 0.28, col, bande, segs=32)
            bd.location = (loc[0], loc[1], z)
    return sol


def bout_canon(pivot):
    """Point le plus loin le long du canon (-Y local du pivot de l'arme), en coordonnées monde."""
    d = (pivot.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    meilleur, pt = -1e9, None
    for o in pivot.children_recursive:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            s = w.dot(d)
            if s > meilleur:
                meilleur, pt = s, w
    return pt, d


def mat_lueur(nom, h, force=6.0, alpha=1.0):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*lin(h), 1)
    em.inputs["Strength"].default_value = force
    if alpha < 1.0:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        mx.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = "BLENDED"
    else:
        nt.links.new(em.outputs[0], out.inputs[0])
    return m


def trait(col, nom, p0, p1, rayon, h, force=6.0, alpha=1.0, rayon_fin=None):
    """Traînée lumineuse (balle, jet d'eau) entre deux points."""
    p0, p1 = Vector(p0), Vector(p1)
    lg = (p1 - p0).length
    o = cone(nom, rayon, rayon if rayon_fin is None else rayon_fin, lg, col, mat_lueur(nom + "_Mat", h, force, alpha))
    o.location = (p0 + p1) / 2
    o.rotation_euler = (p1 - p0).to_track_quat("Z", "Y").to_euler()
    return o


def eclair(col, nom, pos, taille, h, cam, branches=8, force=8.0, creux=0.45):
    """Éclair de tir / impact en étoile, tourné vers la caméra."""
    o = etoile(nom, taille, taille * creux, 0.02, col, mat_lueur(nom + "_Mat", h, force), branches=branches)
    o.location = pos
    # l'étoile est dans le plan XZ (face -Y) : on la tourne vers la caméra
    d = (cam.matrix_world.translation - Vector(pos)).normalized()
    o.rotation_euler = (-d).to_track_quat("Y", "Z").to_euler()
    return o


def halo(col, nom, pos, rayon, h, force=3.0, cam=None):
    """Disque lumineux doux (lueur de rareté derrière une arme)."""
    o = cylindre(nom, rayon, 0.01, col, bpy.data.materials.new(nom + "_Mat"), segs=48)
    m = o.data.materials[0]
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*lin(h), 1)
    em.inputs["Strength"].default_value = force
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    lg = nt.nodes.new("ShaderNodeVectorMath")
    lg.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], lg.inputs[0])
    dv = nt.nodes.new("ShaderNodeMath")
    dv.operation = "DIVIDE"
    dv.inputs[1].default_value = rayon
    nt.links.new(lg.outputs["Value"], dv.inputs[0])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = 0.0
    rp.color_ramp.elements[0].color = (1, 1, 1, 1)
    rp.color_ramp.elements[1].position = 1.0
    rp.color_ramp.elements[1].color = (0, 0, 0, 1)
    rp.color_ramp.interpolation = "EASE"
    nt.links.new(dv.outputs[0], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    o.location = pos
    o.rotation_euler = (math.radians(90), 0, 0)
    return o


def poser_arme(pivot, col_dest, pos, echelle, inclinaison=0.0, lacet=-90.0, roulis=0.0):
    """Arme posée face caméra (caméra qui regarde vers +Y) : profil visible, canon vers la gauche."""
    pivot.parent = None
    for c in col_dest.objects:
        pass
    pivot.location = pos
    pivot.rotation_euler = Euler((math.radians(roulis), math.radians(inclinaison), math.radians(lacet)), "ZXY")
    pivot.scale = (echelle,) * 3
    return pivot


def carte_image(col, nom, chemin, pos, largeur, inclinaison=0.0, bord="#ffffff", epais=0.28):
    """Carte « photo » face caméra (caméra vers +Y) : image + cadre arrondi."""
    rot = (math.radians(90), math.radians(inclinaison), 0)
    img = plan_image(col, nom, chemin, None, Vector(pos), largeur, rot=rot, emission=1.0)
    w, h = img.dimensions.x, img.dimensions.y
    lg, ht = largeur, largeur * bpy.data.images[os.path.basename(chemin)].size[1] / bpy.data.images[os.path.basename(chemin)].size[0]
    cadre = boite(nom + "_Cadre", (lg + 2 * epais, 0.2, ht + 2 * epais), col,
                  materiau(nom + "_CadreMat", bord, 0.4), biseau=0.18)
    cadre.location = Vector(pos) + Vector((0, 0.13, 0))
    cadre.rotation_euler = (0, math.radians(inclinaison), 0)
    ombre = boite(nom + "_Ombre", (lg + 2 * epais, 0.1, ht + 2 * epais), col,
                  mat_plat("PJ_OmbreCarte", "#140a3a", 1.0), biseau=0.18)
    ombre.location = Vector(pos) + Vector((0.35, 0.4, -0.45))
    ombre.rotation_euler = (0, math.radians(inclinaison), 0)
    return img, ht


def croissant(col, nom, centre, rayon, a0, a1, largeur, h, cam, force=3.0, segs=48):
    """Trace de coup de couteau : croissant lumineux (épais au milieu, fin aux bouts), face caméra."""
    verts, faces = [], []
    for i in range(segs + 1):
        t = i / segs
        a = math.radians(a0 + (a1 - a0) * t)
        w = largeur * math.sin(math.pi * t) ** 0.8
        for r in (rayon - w * 0.5, rayon + w * 0.5):
            verts.append((math.cos(a) * r, 0, math.sin(a) * r))
    for i in range(segs):
        faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    me = bpy.data.meshes.new(nom)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat_lueur(nom + "_Mat", h, force, 0.92))
    o = bpy.data.objects.new(nom, me)
    col.objects.link(o)
    o.location = centre
    d = (cam.matrix_world.translation - Vector(centre)).normalized()
    o.rotation_euler = (-d).to_track_quat("Y", "Z").to_euler()
    return o
