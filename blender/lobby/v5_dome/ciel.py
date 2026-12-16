# LOBBY v5 — agent DÔME — LE CIEL DU LOBBY (skybox maison, « heure bleue d'hiver »)
#
# Un ciel procédural (nœuds du monde, sans image) + 3 chaînes de montagnes enneigées en vraie géométrie, éclairées par
# un soleil qui vient de se coucher (lueur chaude au sud-ouest). Rendu dans Blender EN ARRIÈRE-PLAN :
#   - 6 faces 1024 x 1024 au format Roblox (Sky.SkyboxBk/Dn/Ft/Lf/Rt/Up) -> ciel/Ciel_<Face>.png
#   - une vue large du ciel seul (équirectangulaire) -> rendus/ciel.png
#   - un contrôle : 2 vues de test rendues en direct comparées à la même vue recomposée depuis les 6 faces
#     (convention Roblox ci-dessous) -> rendus/ciel_controle.png + écart moyen imprimé.
#
# CONVENTION ROBLOX DES 6 FACES (repère Roblox : X, Y = haut, Z ; « regard » = direction vue, « droite » / « haut » =
# directions de la droite et du haut de l'image) — relevée sur 2 sources concordantes (tutoriel DevForum « Rendering
# skyboxes in Studio » : caméra CFrame.fromMatrix(0, front:Cross(top), top, -front) avec Ft = Front, Lf = Right,
# Bk = Back, Rt = Left, Up = (Top, haut Right), Dn = (Bottom, haut Left) ; et l'article Roblox « Custom Skyboxes 101 »
# : pz->Bk, nz->Ft, nx->Lf, px->Rt, Up tournée de 90° horaire, Dn de 90° anti-horaire, ce qui donne la même chose) :
#   Ft : regard -Z, droite +X, haut +Y          Lf : regard +X, droite +Z, haut +Y
#   Bk : regard +Z, droite -X, haut +Y          Rt : regard -X, droite -Z, haut +Y
#   Up : regard +Y, droite -Z, haut +X          Dn : regard -Y, droite -Z, haut -X
# (Lf est donc à DROITE de Ft quand on tourne : le piège connu des ciels Roblox.)
# Repère du lobby (Blender) : x = est, y = nord, z = haut ; Roblox = (x, z, -y). Donc Ft = vers le NORD (le portail
# PLAY), Lf = vers l'EST, Bk = vers le SUD, Rt = vers l'OUEST.
#
# Lancement (arrière-plan, chemins absolus) :
#   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P ciel.py -- faces
#   ... -- faces apercu      (vite : 64 échantillons, 512 px)
# Ce fichier est aussi chargé par dome.py (exec, __name__ = "ciel_lib") pour mettre le même ciel derrière les rendus.
import math, os, sys

import bpy
import mathutils

ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\v5_dome"
DOSSIER_CIEL = os.path.join(ICI, "ciel")
DOSSIER_RENDUS = os.path.join(ICI, "rendus")
PRE_CIEL = "LV5_Dome_Ciel_"

# ------------------------------------------------------------------------------------------------------------------
# LES RÉGLAGES DU CIEL (caps en degrés : 0 = nord, 90 = est ; hauteurs en sin(élévation))
# ------------------------------------------------------------------------------------------------------------------
CAP_LUEUR = 238.0         # la lueur chaude du soleil couché (sud-ouest)
CAP_AURORE = 8.0          # l'aurore (au nord, au-dessus du portail PLAY)
CAP_VENUS = 58.0          # la « ceinture de Vénus » rose pâle (à l'opposé de la lueur)
DEGRADE = [               # (sin élévation, couleur sRGB) : bleu nuit en haut -> bleu clair, horizon pâle
    (0.00, (178, 196, 226)),
    (0.05, (146, 172, 214)),
    (0.14, (104, 138, 196)),
    (0.32, (68, 104, 172)),
    (0.60, (44, 74, 142)),
    (1.00, (30, 50, 112)),
]
LUEUR = (255, 186, 132)       # orange pâle au ras de l'horizon
LUEUR_HAUTE = (255, 222, 180)  # crème qui monte plus haut
VENUS = (236, 176, 196)
COULEUR_ETOILE = (225, 235, 255)

# montagnes : un vrai relief en anneau autour du lobby ; massifs = (cap, demi-largeur en degrés, élévation des
# sommets vue du lobby en degrés). Un col bas vers le sud-ouest laisse voir la lueur du soleil couché.
MASSIFS = [(318, 30, 17.0), (12, 16, 9.5), (52, 20, 12.0), (88, 26, 15.0), (140, 30, 9.0), (182, 24, 11.5),
           (205, 14, 8.0), (282, 18, 9.0)]
E_BASE = 3.2
COL_LUEUR = (CAP_LUEUR, 24.0, 0.62)       # (cap, demi-largeur, profondeur) du col
D_MIN, D_MAX = 420.0, 2400.0
Z_VALLEE = -230.0          # fond de la vallée sous le lobby (le lobby « plane » au-dessus d'un paysage enneigé)


def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lin3(rgb, a=1.0):
    return (lin(rgb[0]), lin(rgb[1]), lin(rgb[2]), a)


# ------------------------------------------------------------------------------------------------------------------
# aides pour les nœuds
# ------------------------------------------------------------------------------------------------------------------
class Arbre:
    def __init__(s, nt):
        s.nt = nt
        s.x = 0

    def n(s, typ, **props):
        nd = s.nt.nodes.new(typ)
        nd.location = (s.x, 0)
        s.x += 40
        for k, v in props.items():
            setattr(nd, k, v)
        return nd

    def l(s, a, b):
        s.nt.links.new(a, b)

    def math(s, op, a, b=None, c=None, clamp=False):
        nd = s.n("ShaderNodeMath", operation=op)
        nd.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                s.l(v, nd.inputs[i])
        return nd.outputs[0]

    def vmath(s, op, a, b=None, sc=None):
        nd = s.n("ShaderNodeVectorMath", operation=op)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (tuple, list)):
                nd.inputs[i].default_value = v
            else:
                s.l(v, nd.inputs[i])
        if sc is not None:
            if isinstance(sc, (int, float)):
                nd.inputs["Scale"].default_value = sc
            else:
                s.l(sc, nd.inputs["Scale"])
        return nd

    def smooth(s, e0, e1, x):
        """smoothstep(e0, e1, x)"""
        nd = s.n("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        nd.inputs["From Min"].default_value = e0
        nd.inputs["From Max"].default_value = e1
        nd.clamp = True
        s.l(x, nd.inputs["Value"])
        return nd.outputs["Result"]

    def mix(s, fac, a, b):
        """couleur : a -> b selon fac"""
        nd = s.n("ShaderNodeMix", data_type="RGBA", blend_type="MIX")
        nd.clamp_factor = True
        if isinstance(fac, (int, float)):
            nd.inputs["Factor"].default_value = fac
        else:
            s.l(fac, nd.inputs["Factor"])
        for nom, v in (("A", a), ("B", b)):
            sock = next(i for i in nd.inputs if i.name == nom and i.type == "RGBA")
            if isinstance(v, (tuple, list)):
                sock.default_value = v
            else:
                s.l(v, sock)
        return next(o for o in nd.outputs if o.type == "RGBA")

    def ajoute(s, a, b, fac=1.0):
        nd = s.n("ShaderNodeMix", data_type="RGBA", blend_type="ADD")
        nd.clamp_factor = False
        nd.clamp_result = False
        if isinstance(fac, (int, float)):
            nd.inputs["Factor"].default_value = fac
        else:
            s.l(fac, nd.inputs["Factor"])
        for nom, v in (("A", a), ("B", b)):
            sock = next(i for i in nd.inputs if i.name == nom and i.type == "RGBA")
            if isinstance(v, (tuple, list)):
                sock.default_value = v
            else:
                s.l(v, sock)
        return next(o for o in nd.outputs if o.type == "RGBA")

    def couleur_x(s, c, f):
        """couleur constante c (linéaire) multipliée par le scalaire f"""
        nd = s.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
        nd.inputs["Factor"].default_value = 1.0
        a = next(i for i in nd.inputs if i.name == "A" and i.type == "RGBA")
        b = next(i for i in nd.inputs if i.name == "B" and i.type == "RGBA")
        a.default_value = c
        cmb = s.n("ShaderNodeCombineColor")
        s.l(f, cmb.inputs[0])
        s.l(f, cmb.inputs[1])
        s.l(f, cmb.inputs[2])
        s.l(cmb.outputs[0], b)
        return next(o for o in nd.outputs if o.type == "RGBA")

    def von_mises(s, az, cap, k):
        """exp(k (cos(az - cap) - 1)) : 1 au cap, s'éteint en douceur de part et d'autre"""
        d = s.math("SUBTRACT", az, math.radians(cap))
        c = s.math("COSINE", d)
        e = s.math("MULTIPLY", s.math("SUBTRACT", c, 1.0), k)
        return s.math("EXPONENT", e)


def groupe_ciel():
    """groupe de nœuds « Dir (vecteur) -> Couleur » : tout le ciel (dégradé, lueur, Vénus, étoiles, aurore)"""
    nom = PRE_CIEL + "Groupe"
    g = bpy.data.node_groups.get(nom)
    if g is not None:
        bpy.data.node_groups.remove(g)
    g = bpy.data.node_groups.new(nom, "ShaderNodeTree")
    g.interface.new_socket("Dir", in_out="INPUT", socket_type="NodeSocketVector")
    g.interface.new_socket("Couleur", in_out="OUTPUT", socket_type="NodeSocketColor")
    g.interface.new_socket("Etoiles", in_out="INPUT", socket_type="NodeSocketFloat").default_value = 1.0
    A = Arbre(g)
    gin = A.n("NodeGroupInput")
    gout = A.n("NodeGroupOutput")
    D = A.vmath("NORMALIZE", gin.outputs["Dir"])
    sep = A.n("ShaderNodeSeparateXYZ")
    A.l(D.outputs[0], sep.inputs[0])
    x, y, z = sep.outputs[0], sep.outputs[1], sep.outputs[2]
    az = A.math("ARCTAN2", x, y)                      # cap (radians), 0 = nord, + vers l'est
    zp = A.math("MAXIMUM", z, 0.0)

    # 1) le dégradé
    rampe = A.n("ShaderNodeValToRGB")
    el = rampe.color_ramp.elements
    while len(el) > 1:
        el.remove(el[-1])
    el[0].position = DEGRADE[0][0]
    el[0].color = lin3(DEGRADE[0][1])
    for p, c in DEGRADE[1:]:
        e = el.new(p)
        e.color = lin3(c)
    rampe.color_ramp.interpolation = "B_SPLINE"
    A.l(zp, rampe.inputs[0])
    ciel = rampe.outputs[0]

    # 2) la ceinture de Vénus (rose pâle, basse, à l'opposé de la lueur)
    bande = A.math("MULTIPLY", A.smooth(0.03, 0.10, zp), A.math("SUBTRACT", 1.0, A.smooth(0.12, 0.30, zp)))
    fv = A.math("MULTIPLY", A.math("MULTIPLY", bande, A.von_mises(az, CAP_VENUS, 1.6)), 0.42)
    ciel = A.mix(fv, ciel, lin3(VENUS))

    # 3) la lueur chaude (resserrée au ras de l'horizon + large et crème plus haut) ; un peu tout autour de l'horizon
    vm = A.von_mises(az, CAP_LUEUR, 2.2)
    tout_autour = A.math("ADD", A.math("MULTIPLY", vm, 0.80), 0.20)
    l_bas = A.math("MULTIPLY", A.math("EXPONENT", A.math("MULTIPLY", zp, -1.0 / 0.085)), tout_autour)
    l_haut = A.math("MULTIPLY", A.math("EXPONENT", A.math("MULTIPLY", zp, -1.0 / 0.30)),
                    A.math("MULTIPLY", vm, 0.70))
    ciel = A.mix(A.math("MULTIPLY", l_haut, 0.85), ciel, lin3(LUEUR_HAUTE))
    ciel = A.mix(A.math("MULTIPLY", l_bas, 0.90), ciel, lin3(LUEUR))

    # 4) les étoiles (2 couches : quelques brillantes, beaucoup de discrètes), seulement assez haut
    def couche(echelle, rayon, seuil, eclat):
        vo = A.n("ShaderNodeTexVoronoi", voronoi_dimensions="3D", feature="F1", distance="EUCLIDEAN")
        vo.inputs["Scale"].default_value = echelle
        vo.inputs["Randomness"].default_value = 1.0
        A.l(D.outputs[0], vo.inputs["Vector"])
        coeur = A.math("POWER", A.math("SUBTRACT", 1.0, A.math("DIVIDE", vo.outputs["Distance"], rayon), clamp=True),
                       2.0)
        sepc = A.n("ShaderNodeSeparateColor")
        A.l(vo.outputs["Color"], sepc.inputs[0])
        tri = A.math("DIVIDE", A.math("SUBTRACT", sepc.outputs[0], seuil), 1.0 - seuil, clamp=True)
        tri = A.math("POWER", tri, 1.6)
        return A.math("MULTIPLY", A.math("MULTIPLY", coeur, tri), eclat)
    et = A.math("ADD", couche(42.0, 0.075, 0.90, 2.6), couche(95.0, 0.085, 0.80, 0.9))
    et = A.math("MULTIPLY", et, A.smooth(0.30, 0.70, z))
    et = A.math("MULTIPLY", et, gin.outputs["Etoiles"])
    ciel = A.ajoute(ciel, A.couleur_x(lin3(COULEUR_ETOILE), et))

    # 5) l'aurore (rideau vert -> sarcelle -> violet, bord bas net, rayons verticaux), discrète, au nord
    h = A.math("ADD", A.math("MULTIPLY", A.math("SINE", A.math("ADD", A.math("MULTIPLY", az, 2.2), 0.7)), 0.045),
               0.33)
    h = A.math("ADD", h, A.math("MULTIPLY", A.math("SINE", A.math("ADD", A.math("MULTIPLY", az, 5.3), 2.1)), 0.025))
    d = A.math("SUBTRACT", z, h)
    base = A.math("MULTIPLY", A.smooth(-0.025, 0.012, d),
                  A.math("EXPONENT", A.math("MULTIPLY", A.math("MAXIMUM", d, 0.0), -1.0 / 0.17)))
    cmbv = A.n("ShaderNodeCombineXYZ")
    A.l(A.math("MULTIPLY", az, 7.0), cmbv.inputs[0])
    A.l(A.math("MULTIPLY", d, 0.9), cmbv.inputs[1])
    bruit = A.n("ShaderNodeTexNoise", noise_dimensions="2D")
    bruit.inputs["Scale"].default_value = 1.6
    bruit.inputs["Detail"].default_value = 3.0
    bruit.inputs["Roughness"].default_value = 0.55
    A.l(cmbv.outputs[0], bruit.inputs["Vector"])
    rayons = A.smooth(0.38, 0.78, bruit.outputs["Fac"])
    cmbp = A.n("ShaderNodeCombineXYZ")
    A.l(A.math("MULTIPLY", az, 1.3), cmbp.inputs[0])
    plis = A.n("ShaderNodeTexNoise", noise_dimensions="2D")
    plis.inputs["Scale"].default_value = 1.1
    plis.inputs["Detail"].default_value = 1.0
    A.l(cmbp.outputs[0], plis.inputs["Vector"])
    force = A.math("MULTIPLY", base, A.math("ADD", A.math("MULTIPLY", rayons, 0.7), 0.3))
    force = A.math("MULTIPLY", force, A.smooth(0.25, 0.75, plis.outputs["Fac"]))
    force = A.math("MULTIPLY", force, A.von_mises(az, CAP_AURORE, 1.5))
    force = A.math("MULTIPLY", force, 0.42)
    rampe_a = A.n("ShaderNodeValToRGB")
    ea = rampe_a.color_ramp.elements
    ea[0].position, ea[0].color = 0.0, (0.06, 0.85, 0.42, 1)
    ea[1].position, ea[1].color = 1.0, (0.22, 0.10, 0.55, 1)
    m = ea.new(0.45)
    m.color = (0.03, 0.55, 0.55, 1)
    A.l(A.math("DIVIDE", A.math("MAXIMUM", d, 0.0), 0.38, clamp=True), rampe_a.inputs[0])
    fa = A.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    fa.inputs["Factor"].default_value = 1.0
    A.l(rampe_a.outputs[0], next(i for i in fa.inputs if i.name == "A" and i.type == "RGBA"))
    cf = A.n("ShaderNodeCombineColor")
    for i in range(3):
        A.l(force, cf.inputs[i])
    A.l(cf.outputs[0], next(i for i in fa.inputs if i.name == "B" and i.type == "RGBA"))
    ciel = A.ajoute(ciel, next(o for o in fa.outputs if o.type == "RGBA"))

    A.l(ciel, gout.inputs["Couleur"])
    return g


def monde_ciel(sc, eclairage=1.0, chaud=None):
    """met le ciel comme monde de la scène sc. eclairage : force du ciel pour l'ÉCLAIRAGE (les rayons de caméra voient
    toujours le ciel exact) ; chaud = (couleur sRGB, force) : lumière d'ambiance ajoutée à l'éclairage seulement
    (imite l'Ambient chaud de Roblox dans les rendus du dôme)"""
    g = bpy.data.node_groups.get(PRE_CIEL + "Groupe") or groupe_ciel()
    nom = PRE_CIEL + "Monde"
    w = bpy.data.worlds.get(nom)
    if w is None:
        w = bpy.data.worlds.new(nom)
    w.use_nodes = True
    nt = w.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    A = Arbre(nt)
    tc = A.n("ShaderNodeTexCoord")
    gr = A.n("ShaderNodeGroup")
    gr.node_tree = g
    A.l(tc.outputs["Generated"], gr.inputs["Dir"])
    vu = A.n("ShaderNodeBackground")
    A.l(gr.outputs["Couleur"], vu.inputs[0])
    vu.inputs[1].default_value = 1.0
    ec = A.n("ShaderNodeBackground")
    col = gr.outputs["Couleur"]
    if chaud is not None:
        col = A.ajoute(col, lin3(chaud[0]), chaud[1])
    A.l(col, ec.inputs[0])
    ec.inputs[1].default_value = eclairage
    lp = A.n("ShaderNodeLightPath")
    mx = A.n("ShaderNodeMixShader")
    A.l(lp.outputs["Is Camera Ray"], mx.inputs[0])
    A.l(ec.outputs[0], mx.inputs[1])
    A.l(vu.outputs[0], mx.inputs[2])
    out = A.n("ShaderNodeOutputWorld")
    A.l(mx.outputs[0], out.inputs[0])
    sc.world = w
    return w


# ------------------------------------------------------------------------------------------------------------------
# LES MONTAGNES (3 chaînes = 3 « rideaux » de relief, de plus en plus proches, de moins en moins brumeux)
# ------------------------------------------------------------------------------------------------------------------
def enveloppe(cap_deg):
    """élévation visée des sommets (degrés) dans la direction cap_deg"""
    e = E_BASE
    for c, w, haut in MASSIFS:
        dd = ((cap_deg - c + 180.0) % 360.0) - 180.0
        e += (haut - E_BASE) * math.exp(-(dd / w) ** 2)
    c, w, prof = COL_LUEUR
    dd = ((cap_deg - c + 180.0) % 360.0) - 180.0
    return e * (1.0 - prof * math.exp(-(dd / w) ** 2))


def _lisse(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def materiau_montagne(nom, brume=None):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    A = Arbre(nt)
    geo = A.n("ShaderNodeNewGeometry")
    sepn = A.n("ShaderNodeSeparateXYZ")
    A.l(geo.outputs["Normal"], sepn.inputs[0])
    bruit = A.n("ShaderNodeTexNoise")
    bruit.inputs["Scale"].default_value = 0.035
    bruit.inputs["Detail"].default_value = 4.0
    A.l(geo.outputs["Position"], bruit.inputs["Vector"])
    # neige sur les pentes douces, roche sombre sur les pentes raides (un peu de bruit pour des bords irréguliers)
    pente = A.math("ADD", sepn.outputs[2], A.math("MULTIPLY", A.math("SUBTRACT", bruit.outputs["Fac"], 0.5), 0.22))
    fneige = A.smooth(0.50, 0.66, pente)
    coul = A.mix(fneige, (0.035, 0.040, 0.055, 1), (0.80, 0.84, 0.92, 1))
    p = A.n("ShaderNodeBsdfPrincipled")
    A.l(coul, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.75
    # perspective aérienne : on fond la montagne dans le ciel de l'horizon qui est derrière elle, plus sombre et
    # plus bleu sous l'horizon (vallée dans la pénombre) ; plus bas = plus de brume
    g = bpy.data.node_groups.get(PRE_CIEL + "Groupe") or groupe_ciel()
    sepp = A.n("ShaderNodeSeparateXYZ")
    A.l(geo.outputs["Position"], sepp.inputs[0])
    dn = A.vmath("NORMALIZE", geo.outputs["Position"])
    sepd = A.n("ShaderNodeSeparateXYZ")
    A.l(dn.outputs[0], sepd.inputs[0])
    cmb = A.n("ShaderNodeCombineXYZ")
    A.l(sepd.outputs[0], cmb.inputs[0])
    A.l(sepd.outputs[1], cmb.inputs[1])
    A.l(A.math("MAXIMUM", sepd.outputs[2], 0.015), cmb.inputs[2])
    gr = A.n("ShaderNodeGroup")
    gr.node_tree = g
    gr.inputs["Etoiles"].default_value = 0.0
    A.l(cmb.outputs[0], gr.inputs["Dir"])
    fond = A.mix(A.smooth(0.0, -0.30, sepd.outputs[2]), gr.outputs["Couleur"], lin3((58, 72, 106)))
    em = A.n("ShaderNodeEmission")
    A.l(fond, em.inputs[0])
    bas = A.math("SUBTRACT", 1.0, A.smooth(Z_VALLEE * 0.8, 60.0, sepp.outputs[2]))
    dist = A.vmath("LENGTH", geo.outputs["Position"])
    loin = A.math("SUBTRACT", 1.0, A.math("EXPONENT", A.math("MULTIPLY", dist.outputs["Value"], -1.0 / 2300.0)))
    fb = A.math("ADD", A.math("MULTIPLY", loin, 0.95) if brume is None else brume, A.math("MULTIPLY", bas, 0.35))
    mx = A.n("ShaderNodeMixShader")
    A.l(A.math("MINIMUM", fb, 0.94), mx.inputs[0])
    A.l(p.outputs[0], mx.inputs[1])
    A.l(em.outputs[0], mx.inputs[2])
    out = A.n("ShaderNodeOutputMaterial")
    A.l(mx.outputs[0], out.inputs[0])
    return m


def construire_montagnes(col, pre=PRE_CIEL):
    import bmesh
    objs = []
    from mathutils import noise
    nom = pre + "Montagnes"
    ancien = bpy.data.objects.get(nom)
    if ancien is not None:
        d = ancien.data
        bpy.data.objects.remove(ancien, do_unlink=True)
        if d is not None and d.users == 0:
            bpy.data.meshes.remove(d)
    n_az, n_d = 1440, 96
    ech = 1.0 / 620.0
    def crete(x, y):
        return noise.ridged_multi_fractal(mathutils.Vector((x * ech + 17.3, y * ech - 4.1, 0.5)), 0.95, 2.05, 8,
                                          1.0, 2.0, noise_basis="PERLIN_ORIGINAL")
    # normalisation du bruit (centile 97)
    import random
    rnd = random.Random(5)
    ech_v = sorted(crete(rnd.uniform(-3000, 3000), rnd.uniform(-3000, 3000)) for _ in range(4000))
    ref = ech_v[int(0.97 * len(ech_v))]
    envs = [enveloppe(360.0 * i / n_az) for i in range(n_az)]
    bm = bmesh.new()
    grille = []
    for j in range(n_d + 1):
        t = j / n_d
        d = D_MIN * (D_MAX / D_MIN) ** t
        rang = []
        for i in range(n_az):
            cap = 2 * math.pi * i / n_az
            x, y = d * math.sin(cap), d * math.cos(cap)
            rel = min(1.12, max(0.0, crete(x, y) / ref)) ** 1.15
            # les sommets sont dans la bande 800-1700 ; plus près, des contreforts ; au loin, des collines
            w = 0.22 + 0.78 * _lisse(430.0, 950.0, d)
            ztop = d * math.tan(math.radians(envs[i]))
            z = Z_VALLEE + (ztop - Z_VALLEE) * rel * w
            if d > 1900.0:          # la dernière couronne ferme l'horizon (jamais de trou sous l'horizon)
                zh = d * math.tan(math.radians(0.7 + 1.6 * rel))
                z = z + (max(z, zh) - z) * _lisse(1900.0, 2300.0, d)
            rang.append(bm.verts.new((x, y, z)))
        grille.append(rang)
    for j in range(n_d):
        for i in range(n_az):
            i2 = (i + 1) % n_az
            bm.faces.new((grille[j][i], grille[j][i2], grille[j + 1][i2], grille[j + 1][i]))
    for f in bm.faces:
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(materiau_montagne(pre + "Mat_Montagnes"))
    ob = bpy.data.objects.new(nom, me)
    col.objects.link(ob)
    objs.append(ob)
    # le fond de la vallée (neige dans la pénombre, très brumeux)
    nom = pre + "Vallee"
    ancien = bpy.data.objects.get(nom)
    if ancien is not None:
        d = ancien.data
        bpy.data.objects.remove(ancien, do_unlink=True)
        if d is not None and d.users == 0:
            bpy.data.meshes.remove(d)
    bm = bmesh.new()
    R = 2600.0
    vs = [bm.verts.new((R * math.sin(a), R * math.cos(a), Z_VALLEE - 2.0))
          for a in [2 * math.pi * i / 64 for i in range(64)]]
    bm.faces.new(vs)
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(materiau_montagne(pre + "Mat_Vallee", 0.80))
    ob = bpy.data.objects.new(nom, me)
    col.objects.link(ob)
    objs.append(ob)
    # le soleil qui vient de se coucher (rase les sommets : lueur rose-orangée sur les faces sud-ouest)
    nom = pre + "Soleil"
    ancien = bpy.data.objects.get(nom)
    if ancien is not None:
        d = ancien.data
        bpy.data.objects.remove(ancien, do_unlink=True)
        if d is not None and d.users == 0:
            bpy.data.lights.remove(d)
    li = bpy.data.lights.new(nom, "SUN")
    li.energy = 3.2
    li.color = (1.0, 0.58, 0.46)
    li.angle = math.radians(1.5)
    ob = bpy.data.objects.new(nom, li)
    col.objects.link(ob)
    el, cap = math.radians(2.5), math.radians(CAP_LUEUR)
    vers_soleil = mathutils.Vector((math.sin(cap) * math.cos(el), math.cos(cap) * math.cos(el), math.sin(el)))
    ob.rotation_euler = (-vers_soleil).to_track_quat("-Z", "Y").to_euler()
    objs.append(ob)
    return objs


# ------------------------------------------------------------------------------------------------------------------
# LES 6 FACES (convention Roblox, voir l'en-tête) et la vue large
# ------------------------------------------------------------------------------------------------------------------
def rb_vers_bl(v):
    """vecteur Roblox (X, Y, Z) -> Blender (x, y, z) = (X, -Z, Y)"""
    return mathutils.Vector((v[0], -v[2], v[1]))


FACES = {   # nom : (regard, droite, haut) en repère ROBLOX
    "Ft": ((0, 0, -1), (1, 0, 0), (0, 1, 0)),
    "Lf": ((1, 0, 0), (0, 0, 1), (0, 1, 0)),
    "Bk": ((0, 0, 1), (-1, 0, 0), (0, 1, 0)),
    "Rt": ((-1, 0, 0), (0, 0, -1), (0, 1, 0)),
    "Up": ((0, 1, 0), (0, 0, -1), (1, 0, 0)),
    "Dn": ((0, -1, 0), (0, 0, -1), (-1, 0, 0)),
}


def rotation_camera(regard, droite, haut):
    """matrice de la caméra Blender (X = droite, Y = haut, Z = arrière), vecteurs Blender"""
    m = mathutils.Matrix((droite, haut, -regard)).transposed()
    return m.to_euler()


def regler_rendu(sc, echantillons, res_x, res_y, debruit=False):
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
                    break
            except TypeError:
                pass
    except Exception as e:
        print("GPU :", e)
    sc.cycles.samples = echantillons
    sc.cycles.use_denoising = debruit
    sc.cycles.max_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y = res_x, res_y
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"


def camera(sc, col, nom, pos=(0, 0, 0)):
    cam = bpy.data.objects.get(nom)
    if cam is None:
        cd = bpy.data.cameras.new(nom)
        cam = bpy.data.objects.new(nom, cd)
        col.objects.link(cam)
    cam.location = pos
    sc.camera = cam
    return cam


def rendre_faces(sc, col, dossier, echantillons=384, taille=1024):
    os.makedirs(dossier, exist_ok=True)
    regler_rendu(sc, echantillons, taille, taille)
    cam = camera(sc, col, PRE_CIEL + "Camera")
    cam.data.type = "PERSP"
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.angle = math.radians(90.0)
    cam.data.clip_start = 0.5
    cam.data.clip_end = 10000.0
    for nom, (reg, dr, ht) in FACES.items():
        cam.rotation_euler = rotation_camera(rb_vers_bl(reg), rb_vers_bl(dr), rb_vers_bl(ht))
        sc.render.filepath = os.path.join(dossier, "Ciel_%s.png" % nom)
        bpy.ops.render.render(write_still=True, scene=sc.name)
        print("face", nom, "->", sc.render.filepath)


def rendre_vue(sc, col, chemin, regard_bl, haut_bl=(0, 0, 1), fov=60.0, res=(1280, 720), echantillons=256):
    regler_rendu(sc, echantillons, res[0], res[1])
    cam = camera(sc, col, PRE_CIEL + "Camera")
    cam.data.type = "PERSP"
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.angle = math.radians(fov)
    cam.data.clip_end = 10000.0
    r = mathutils.Vector(regard_bl).normalized()
    d = r.cross(mathutils.Vector(haut_bl)).normalized()
    h = d.cross(r).normalized()
    cam.rotation_euler = rotation_camera(r, d, h)
    sc.render.filepath = chemin
    bpy.ops.render.render(write_still=True, scene=sc.name)
    return r, d, h


def rendre_panorama(sc, col, chemin, res=(2048, 1024), echantillons=256):
    regler_rendu(sc, echantillons, res[0], res[1])
    cam = camera(sc, col, PRE_CIEL + "Camera")
    cam.data.type = "PANO"
    for cible in (cam.data, getattr(cam.data, "cycles", None)):
        if cible is None:
            continue
        try:
            cible.panorama_type = "EQUIRECTANGULAR"
            break
        except (AttributeError, TypeError):
            pass
    # centre de l'image = le nord (le portail PLAY), horizon au milieu
    cam.rotation_euler = rotation_camera(mathutils.Vector((0, 1, 0)), mathutils.Vector((1, 0, 0)),
                                         mathutils.Vector((0, 0, 1)))
    sc.render.filepath = chemin
    bpy.ops.render.render(write_still=True, scene=sc.name)
    cam.data.type = "PERSP"


# ------------------------------------------------------------------------------------------------------------------
# CONTRÔLE : une vue rendue en direct == la même vue recomposée depuis les 6 faces (convention Roblox)
# ------------------------------------------------------------------------------------------------------------------
def lire_png(chemin):
    import numpy as np
    im = bpy.data.images.load(chemin, check_existing=False)
    w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1, :, :3]   # ligne 0 = haut
    bpy.data.images.remove(im)
    return a


def ecrire_png(chemin, a):
    import numpy as np
    h, w = a.shape[:2]
    im = bpy.data.images.new("tmp_ecrire", w, h, alpha=False)
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(a, 0, 1)
    im.pixels[:] = rgba[::-1].ravel()
    im.filepath_raw = chemin
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)


def recomposer(faces_px, dirs_rb):
    """dirs_rb : (N, 3) directions en repère Roblox -> couleurs (N, 3) lues dans les 6 faces (plus proche voisin)"""
    import numpy as np
    out = np.zeros((dirs_rb.shape[0], 3), dtype=np.float32)
    choix = np.full(dirs_rb.shape[0], -1)
    meilleur = np.full(dirs_rb.shape[0], -1e9)
    noms = list(FACES)
    for k, nom in enumerate(noms):
        reg = np.array(FACES[nom][0], dtype=np.float32)
        s = dirs_rb @ reg
        m = s > meilleur
        meilleur[m] = s[m]
        choix[m] = k
    for k, nom in enumerate(noms):
        m = choix == k
        if not m.any():
            continue
        reg, dr, ht = (np.array(v, dtype=np.float32) for v in FACES[nom])
        d = dirs_rb[m]
        f = d @ reg
        u = 0.5 + 0.5 * (d @ dr) / f
        v = 0.5 - 0.5 * (d @ ht) / f
        im = faces_px[nom]
        n = im.shape[0]
        ix = np.clip((u * n).astype(int), 0, n - 1)
        iy = np.clip((v * n).astype(int), 0, n - 1)
        out[m] = im[iy, ix]
    return out


def controle(sc, col, dossier_faces, dossier_rendus):
    import numpy as np
    faces_px = {nom: lire_png(os.path.join(dossier_faces, "Ciel_%s.png" % nom)) for nom in FACES}
    vues = [("nord-est", (0.62, 0.62, 0.48)), ("sud-ouest bas", (-0.80, -0.50, 0.33)), ("zenith", (0.25, 0.15, 0.95))]
    images, ecarts = [], []
    W, H = 640, 360
    for nom, reg in vues:
        chemin = os.path.join(dossier_rendus, "_ctrl_%s.png" % nom.replace(" ", "_"))
        r, d, h = rendre_vue(sc, col, chemin, reg, fov=75.0, res=(W, H), echantillons=128)
        direct = lire_png(chemin)
        os.remove(chemin)
        t = math.tan(math.radians(75.0) / 2)
        xs = (np.arange(W) + 0.5) / W * 2 - 1
        ys = 1 - (np.arange(H) + 0.5) / H * 2
        X, Y = np.meshgrid(xs * t, ys * t * H / W)
        dirs_bl = (np.array(r)[None, None, :] * 1.0 + X[..., None] * np.array(d)[None, None, :]
                   + Y[..., None] * np.array(h)[None, None, :]).reshape(-1, 3)
        dirs_rb = np.stack([dirs_bl[:, 0], dirs_bl[:, 2], -dirs_bl[:, 1]], axis=1)
        dirs_rb /= np.linalg.norm(dirs_rb, axis=1, keepdims=True)
        rec = recomposer(faces_px, dirs_rb.astype(np.float32)).reshape(H, W, 3)
        e = float(np.abs(rec - direct).mean())
        ecarts.append((nom, e))
        images.append(np.concatenate([direct, np.ones((H, 8, 3)), rec], axis=1))
    planche = np.concatenate([np.concatenate([im, np.ones((8, im.shape[1], 3))], axis=0) for im in images], axis=0)
    ecrire_png(os.path.join(dossier_rendus, "ciel_controle.png"), planche)
    for nom, e in ecarts:
        print("CONTRÔLE vue %-14s écart moyen = %.4f (0 = identique ; < 0,02 = bon)" % (nom, e))
    return ecarts


def construire_ciel(sc, col, eclairage=1.0, chaud=None, montagnes=True):
    groupe_ciel()
    monde_ciel(sc, eclairage, chaud)
    if montagnes:
        construire_montagnes(col)


if __name__ == "__main__":
    assert bpy.app.background, "ciel.py ne tourne qu'en arrière-plan (blender -b)"
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    sc = bpy.context.scene
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.name = "LV5_Dome_Ciel"
    col = bpy.data.collections.new(sc.name)
    sc.collection.children.link(col)
    construire_ciel(sc, col)
    vite = "apercu" in args
    os.makedirs(DOSSIER_RENDUS, exist_ok=True)
    if "faces" in args:
        dossier = os.path.join(ICI, "ciel", "_apercu") if vite else DOSSIER_CIEL
        rendre_faces(sc, col, dossier, echantillons=64 if vite else 384, taille=512 if vite else 1024)
        if not vite:
            controle(sc, col, dossier, DOSSIER_RENDUS)
    elif "controle" in args:
        controle(sc, col, DOSSIER_CIEL, DOSSIER_RENDUS)
    if "panorama" in args:
        rendre_panorama(sc, col, os.path.join(DOSSIER_RENDUS, "ciel_apercu.png" if vite else "ciel.png"),
                        res=(1024, 512) if vite else (2048, 1024), echantillons=64 if vite else 256)
    if "vues" in args:
        rendre_vue(sc, col, os.path.join(DOSSIER_RENDUS, "ciel_vue_nord.png"), (0.0, 1.0, 0.42), fov=90.0,
                   res=(1600, 900), echantillons=64 if vite else 256)
        rendre_vue(sc, col, os.path.join(DOSSIER_RENDUS, "ciel_vue_sudouest.png"), (-0.85, -0.53, 0.30), fov=90.0,
                   res=(1600, 900), echantillons=64 if vite else 256)
    print("CIEL FINI")
