# -*- coding: utf-8 -*-
"""Mises en scène : coffre, Capitaine, finisher (exécuté par rendre_effets.py)."""


def coffre(M=ID, ouvert=0.0, or_=True, mat=None, serrure=True):
    pose("Coffre_Corps", M, mat)
    pose("Coffre_Couvercle", M @ autour(MARQ["Marqueur_Charniere"], R(-ouvert, "X")), mat)
    if serrure:
        pose("Lueur_Serrure", M, mat)
    if or_:
        pose("Coffre_Or", M, mat)
        pose("Lueur_Coffre", M, mat)


def r_coffre_ferme():
    scene(**STUDIO)
    coffre()
    camera((1.15, -2.65, 1.25), (0, 0, .325), 23)
    rendre("coffre_ferme", (1200, 900))


def r_coffre_ouvert():
    scene(**STUDIO)
    coffre(ouvert=105)
    camera((1.05, -2.75, 1.45), (0, .08, .46), 26)
    rendre("coffre_ouvert", (1200, 900))


def r_coffre_face():
    scene(**STUDIO)
    coffre()
    camera((0, -3.4, .55), (0, 0, .33), 15)
    rendre("coffre_face", (1200, 800))


def capitaine(M=ID, poing=False, mat=None, yeux=True, mg=ID, md=ID, tete=ID, mats=None):
    """mg, md, tete : rotations autour des repères (poignets, cou)."""
    T = M @ autour(MARQ["Marqueur_Cou"], tete)
    pose("Capitaine_Tete", T, mat)
    pose("Capitaine_Manteau", M, mat)
    pose("Capitaine_Main_G", M @ autour(MARQ["Marqueur_Poignet_G"], mg), mat)
    pose("Capitaine_Poing_D" if poing else "Capitaine_Main_D", M @ autour(MARQ["Marqueur_Poignet_D"], md), mat)
    if yeux:
        pose("Lueur_Orbites", T, None if mat is None or mat is not M_NOIR else mat)


def r_capitaine():
    scene(**STUDIO, z=-.02)
    capitaine(mg=R(6, "Y") @ R(52, "X"), md=R(-14, "Y") @ R(38, "X"))
    camera((1.25, -2.9, .78), (0, 0, .52), 23)
    rendre("capitaine", (1100, 1100))


def r_capitaine_face():
    scene(**STUDIO, z=-.02)
    capitaine(mg=R(12, "Y"), md=R(-12, "Y"), poing=True)
    camera((0, -3.4, .40), (0, 0, .52), 20)
    rendre("capitaine_face", (1100, 1100))


def r_capitaine_tete():
    scene(**dict(STUDIO, sol=None))
    capitaine()
    camera((.42, -1.35, .74), (0, -.02, .76), 22)
    rendre("capitaine_tete", (1000, 900))


def r_capitaine_dos():
    scene(**STUDIO, z=-.02)
    capitaine(mg=R(12, "Y"), md=R(-12, "Y"))
    camera((-1.45, 2.8, 1.0), (0, 0, .52), 23)
    rendre("capitaine_dos", (1100, 1100))


def r_neutres():
    """À lancer avec l'argument « neutre » : le FBX gris, teinté comme le jeu le fera (Color)."""
    scene(**STUDIO, z=-.02)
    t = materiau("R_T1", rugo=.42, teinte=(255, 214, 150))
    capitaine(Tr((-.62, 0, 0)), mat=t, mg=R(6, "Y") @ R(52, "X"), md=R(-14, "Y") @ R(38, "X"))
    coffre(Tr((.62, 0, 0)), 105, mat=None)
    camera((0, -4.2, 1.1), (0, 0, .48), 34)
    rendre("neutres", (1600, 800))


def r_mains():
    scene(**STUDIO, z=.2)
    for i, (n, a) in enumerate((("Main_G", 0), ("Main_D", 0), ("Poing_D", 0), ("Poing_D", 50), ("Main_D", 180), ("Poing_D", 180))):
        c = "G" if n.endswith("G") else "D"
        pose("Capitaine_" + n, Tr((-1.0 + .4 * i, 0, .45)) @ R(a, "Z") @ Tr(-MARQ["Marqueur_Poignet_" + c]))
    camera((0, -4.2, .55), (0, 0, .47), 13)
    rendre("mains", (1700, 560))


# ================================================================== LE FINISHER, vu par un joueur à 14 studs
POSE = json.load(open(os.path.join(D, "pose_conseillee.json"), encoding="utf-8"))
K_CO, K_CA = POSE["echelle_coffre"], POSE["echelle_capitaine"]
P_CO, P_CA = Vector(POSE["coffre"]), Vector(POSE["capitaine"])     # derrière la victime (elle est à l'origine)
LA = R(-POSE["lacet_deg"], "Z")                                    # le groupe tourné autour d'elle


def mains_de(moment):
    q = next(v for k, v in POSE["mains"].items() if k.startswith(moment))
    return dict(mg=R(q["G"]["ry"], "Y") @ R(q["G"]["rx"], "X"), md=R(q["D"]["ry"], "Y") @ R(q["D"]["rx"], "X"), dg=Vector(q["G"]["deplace"]), dd=Vector(q["D"]["deplace"]))


IMG = {}


def image_mat(nom, teinte, force=1.0, alpha=1.0, lum=True, cadre=None):
    """Particule : texture de `textures/`, teintée, alpha ; cadre = (colonne, ligne, n) d'une planche."""
    m = bpy.data.materials.new("I_" + nom)
    m.use_nodes = True
    T = m.node_tree
    T.nodes.clear()
    i = T.nodes.new("ShaderNodeTexImage")
    i.image = IMG.setdefault(nom, bpy.data.images.load(os.path.join(TEX, nom + ".png")))
    x, e, t, mx, s, a = (T.nodes.new(n) for n in ("ShaderNodeVectorMath", "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeOutputMaterial", "ShaderNodeMath"))
    x.operation, a.operation = "MULTIPLY", "MULTIPLY"
    x.inputs[1].default_value = srgb(teinte)[:3]
    a.inputs[1].default_value = alpha
    e.inputs[1].default_value = force
    L = T.links
    L.new(i.outputs["Color"], x.inputs[0])
    L.new(x.outputs[0], e.inputs[0])
    L.new(i.outputs["Alpha"], a.inputs[0])
    L.new(a.outputs[0], mx.inputs[0])
    L.new(t.outputs[0], mx.inputs[1])
    L.new(e.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], s.inputs[0])
    return m


def billet(p, taille, mat, tour=0.0, cadre=None, oeil=Vector((0, -14, 5)), plat=False):
    """Une particule : un carré qui regarde la caméra (ou à plat au sol)."""
    me = bpy.data.meshes.new("R_P")
    h = taille / 2
    me.from_pydata([(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    c, l, n = cadre or (0, 0, 1)
    for k, (u, v) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[k].uv = ((c + u) / n, 1 - (l + 1 - v) / n)
    me.materials.append(mat)
    o = bpy.data.objects.new("R_P", me)
    SC.collection.objects.link(o)
    q = ID if plat else (oeil - Vector(p)).to_track_quat("Z", "Y").to_matrix().to_4x4()
    o.matrix_world = Tr(Vector(p)) @ q @ R(tour, "Z")
    o.visible_shadow = False
    TEMP.append(o)


def boite(c, d, mat, M=ID, b=.07):
    """Membre de personnage, arêtes adoucies."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * d[0] * 2, v.co.y * d[1] * 2, v.co.z * d[2] * 2)) + Vector(c)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=3, affect="EDGES", profile=.5)
    me = bpy.data.meshes.new("R_Man")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    o = bpy.data.objects.new("R_Man", me)
    SC.collection.objects.link(o)
    w = o.modifiers.new("n", "WEIGHTED_NORMAL")
    w.keep_sharp = False
    o.matrix_world = M
    TEMP.append(o)


def personnage(mat, M=ID):
    """Personnage de 6 studs, figé en plein recul : ce n'est pas un mannequin au garde-à-vous."""
    J = lambda p, a, ax="X": autour(p, R(a, ax))
    boite((0, 0, 3.0), (.98, .48, .98), mat, M @ J((0, 0, 2), 5))
    T = M @ J((0, 0, 2), 5)
    boite((0, 0, 4.62), (.58, .58, .60), mat, T @ J((0, 0, 4), 10), .16)
    boite((-1.49, 0, 3.0), (.47, .47, .98), mat, T @ J((-1.0, 0, 3.8), -24) @ J((-1.0, 0, 3.8), 14, "Y"))
    boite((1.49, 0, 3.0), (.47, .47, .98), mat, T @ J((1.0, 0, 3.8), 18) @ J((1.0, 0, 3.8), -16, "Y"))
    boite((-.5, 0, 1.0), (.47, .48, .98), mat, M @ J((-.5, 0, 2), -9))
    boite((.5, 0, 1.0), (.47, .48, .98), mat, M @ J((.5, 0, 2), 12))


def decor():
    """Un coin de carte : sol dallé, murs, caisses ; il doit rester lisible derrière le spectre."""
    scene(**dict(CLAIR, sol=(150, 144, 136)))
    m1, m2, m3 = materiau("R_mur", (168, 150, 126), .8), materiau("R_mur2", (120, 128, 138), .8), materiau("R_cais", (128, 96, 66), .8)
    B = lambda x0, x1, y0, y1, z0, z1, m: maille_("dec", [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    B(-30, 30, 16, 17, 0, 12, m1)
    B(-30, 30, 15.7, 16, 0, 1.4, m2)
    for x in (-13, -4.5, 4.5, 13):
        B(x - .5, x + .5, 15.5, 16, 0, 12, m2)
    B(7.5, 11.5, 8, 12, 0, 4, m3)
    B(-12, -8.5, 6, 9.5, 0, 3.2, m3)
    j = materiau("R_joint", (126, 120, 112), .9)
    for i in range(-6, 7):
        B(i * 4 - .04, i * 4 + .04, -12, 15.6, 0, .004, j)
        B(-26, 26, i * 4 - .04, i * 4 + .04, 0, .004, j)


def spectre(alpha=.62, lueur=.42):
    """Le Capitaine tel que le jeu l'affichera : translucide, à peine lumineux."""
    return materiau("R_Spectre", rugo=.5, alpha=alpha, lueur=lueur)


def capitaine_scene(alpha=.56, poing=False, mg=ID, md=ID, dg=Vector(), dd=Vector(), tete=ID, buste=ID, yeux=True):
    """buste : mouvement du corps et de la tête ; les mains, libres, ne le suivent pas."""
    m = spectre(alpha)
    B = Tr(P_CA) @ E(K_CA)
    C = LA @ buste @ B
    pose("Capitaine_Tete", C @ autour(MARQ["Marqueur_Cou"], tete), m)
    pose("Capitaine_Manteau", C, m)
    if yeux:
        pose("Lueur_Orbites", C @ autour(MARQ["Marqueur_Cou"], tete))
    pose("Capitaine_Main_G", LA @ Tr(dg) @ B @ autour(MARQ["Marqueur_Poignet_G"], mg), m)
    pose("Capitaine_Poing_D" if poing else "Capitaine_Main_D", LA @ Tr(dd) @ B @ autour(MARQ["Marqueur_Poignet_D"], md), m)


def fumees(n, centre, etendue, taille, alpha, graine=3, teinte=(120, 92, 70)):
    al = random.Random(graine)
    m = image_mat("PI_Fumee", teinte, .75, alpha)
    for _ in range(n):
        p = Vector(centre) + Vector((al.uniform(-1, 1) * etendue[0], al.uniform(-1, 1) * etendue[1], al.uniform(-1, 1) * etendue[2]))
        billet(p, taille * al.uniform(.7, 1.3), m, al.uniform(0, 360))


def poudre(n, centre, etendue, taille, graine=5, teinte=(255, 196, 92), force=1.4):
    al = random.Random(graine)
    m = image_mat("PI_Poussiere", teinte, force)
    for _ in range(n):
        p = Vector(centre) + Vector((al.uniform(-1, 1) * etendue[0], al.uniform(-1, 1) * etendue[1], al.uniform(-1, 1) * etendue[2]))
        billet(p, taille * al.uniform(.5, 1.4), m, al.uniform(-20, 20))


M_STATUE = materiau("R_Statue", (196, 146, 72), .34, metal=.55, lueur=.06)
M_ROSE = materiau("R_Rose", rugo=.5, lueur=.85)
OEIL = Vector((0, -14, 5))


def cam():
    camera(OEIL, (0, 0, 4.4), 70)


def rose_sol(tour=0.0, k=9.5):
    pose("Rose_Vents", Tr((0, 0, .05)) @ E(k), M_ROSE)
    pose("Rose_Fleche", Tr((0, 0, .05)) @ R(tour, "Z") @ E(k), M_ROSE)


def r_finisher_1():
    """0,75 s : une statue d'or, le doublon planté dans la poitrine, la rose des vents au sol, des pièces qui flottent."""
    decor()
    personnage(M_STATUE)
    rose_sol(-20)
    pose("Doublon", Tr((.12, -.62, 3.2)) @ R(5, "X") @ R(-8, "Z") @ R(12, "Y") @ E(1.0))
    al = random.Random(6)
    for i in range(11):
        a = 2 * math.pi * i / 11 + al.uniform(-.2, .2)
        r = al.uniform(2.6, 4.0) if math.sin(a) > -.2 or abs(math.cos(a)) > .55 else 0
        if not r:                                                  # rien devant la statue : elle reste lisible
            continue
        pose("Doublon", Tr((math.cos(a) * r, math.sin(a) * r, al.uniform(.8, 5.6))) @ R(al.uniform(0, 360), "Z") @ R(al.uniform(-40, 40), "X") @ E(al.uniform(.42, .62)))
    poudre(46, (0, 0, 3.2), (2.6, 1.6, 3.0), .30)
    billet((.1, -1.1, 3.2), 3.4, image_mat("PI_Lueur", (255, 190, 80), .9, .45))
    cam()
    rendre("finisher_1", (1600, 900))


def r_finisher_2():
    """1,20 s : le coffre s'est ouvert derrière elle, le Capitaine se dresse au-dessus, les mains prêtes à prendre."""
    decor()
    personnage(M_STATUE)
    rose_sol(15)
    pose("Doublon", Tr((.12, -.62, 3.2)) @ R(5, "X") @ R(-8, "Z") @ R(12, "Y"))
    coffre(LA @ Tr(P_CO) @ E(K_CO), 105)
    fumees(16, LA @ (P_CA + Vector((0, .5, .2))), (2.0, .5, 1.1), 3.4, .55)
    capitaine_scene(**mains_de("menace"))
    billet(LA @ (P_CO + Vector((0, -.4, 2.2))), 6.5, image_mat("PI_Lueur", (255, 186, 74), .8, .42))
    al = random.Random(9)
    for i in range(8):
        a = 2 * math.pi * i / 8 + .39
        if abs(math.cos(a)) < .55:                                 # rien devant la statue
            continue
        pose("Doublon", Tr((math.cos(a) * 3.2, math.sin(a) * 2.4, al.uniform(1.0, 5.4))) @ R(al.uniform(0, 360), "Z") @ E(.5))
    poudre(36, (0, 1.5, 3.4), (3.0, 1.6, 3.0), .28)
    fl = image_mat("PI_Flamme", TURQ, 1.3, .9)
    for x, y, z in ((-2.15, 2.4, 1.9), (2.15, 2.4, 1.9)):
        billet(LA @ Vector((x, y, z)), 1.1, fl)
    cam()
    rendre("finisher_2", (1600, 900))


def arc_piece(t, dep, arr, h):
    p = dep.lerp(arr, t)
    p.z += h * 4 * t * (1 - t)
    return p


def r_finisher_3():
    """1,80 s : le poing s'est refermé, la statue a éclaté ; les pièces montent en arc et plongent dans le coffre."""
    decor()
    rose_sol(112)
    coffre(LA @ Tr(P_CO) @ E(K_CO), 105)
    fumees(14, LA @ (P_CA + Vector((0, .5, .2))), (2.0, .5, 1.1), 3.4, .55)
    capitaine_scene(poing=True, **mains_de("poing"))
    al = random.Random(14)
    corps_ = [Vector((al.uniform(-1.6, 1.6), al.uniform(-.4, .4), al.uniform(.3, 5.0))) for _ in range(74)]
    for i, d in enumerate(corps_):
        t = al.random() ** .85 * .97
        p = arc_piece(t, d * (1 + .25 * (1 - t)), LA @ (P_CO + Vector((al.uniform(-1.2, 1.2), al.uniform(-.6, .4), 1.9))), al.uniform(1.6, 3.2))
        pose("Doublon" if i % 5 == 0 else "Doublon_Simple", Tr(p) @ R(al.uniform(0, 360), "Z") @ R(al.uniform(-60, 60), "X") @ E(al.uniform(.40, .58)))
    billet((0, -.4, 3.0), 6.2, image_mat("PI_Lueur", (120, 250, 226), .8, .38))
    billet((0, -.6, 3.0), 6.6, image_mat("PI_Eclair", (255, 214, 130), 1.3, .85), 35)
    poudre(60, (0, .6, 3.2), (2.8, 1.8, 2.8), .30)
    cam()
    rendre("finisher_3", (1600, 900))


def r_finisher_4():
    """2,24 s : CLAC. Les deux mains ont claqué le couvercle, la serrure s'allume, l'anneau de poussière d'or s'ouvre, le Capitaine s'efface."""
    decor()
    coffre(LA @ Tr(P_CO) @ E(K_CO), 0, or_=False)
    fumees(12, LA @ (P_CO + Vector((0, .2, 3.9))), (1.7, .4, 1.1), 2.8, .50)
    b = POSE["buste_claque"]
    capitaine_scene(alpha=.50, tete=R(b["tete_rx"], "X"), buste=Tr(b["deplace"]) @ autour(P_CA, R(b["rx"], "X")), **mains_de("claque"))
    billet(LA @ (P_CO + Vector((0, -1.5, .9))), 2.2, image_mat("PI_Lueur", (90, 240, 216), .9, .50))
    billet(LA @ P_CO + Vector((0, 0, .12)), 10.5, image_mat("PI_Onde", (255, 200, 100), 1.2, .9), plat=True)
    al = random.Random(3)
    m = image_mat("PI_Poussiere", (255, 200, 100), 1.4)
    for i in range(70):
        a, r = al.uniform(0, 2 * math.pi), al.gauss(4.7, .45)
        billet(LA @ P_CO + Vector((math.cos(a) * r, math.sin(a) * r, al.uniform(.05, .8))), al.uniform(.16, .42), m)
    cam()
    rendre("finisher_4", (1600, 900))


def r_statue_fissuree():
    """1,50 s : la lumière passe par les fentes de la statue (Fissures_Corps habillé autour du torse et des jambes)."""
    decor()
    personnage(M_STATUE)
    rose_sol(60)
    f = POSE["fissures_torse"]
    pose("Fissures_Corps", autour((0, 0, 2), R(5, "X")) @ Tr(f["centre"]) @ Matrix.Diagonal((*f["echelle"], 1)))
    billet((0, -1.0, 3.2), 4.6, image_mat("PI_Lueur", TURQ, .9, .30))
    camera((1.5, -11, 4.4), (0, 0, 3.1), 40)
    rendre("statue_fissuree", (1200, 900))
