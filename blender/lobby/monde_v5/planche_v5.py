# LOBBY v5 — PLANCHE DE LA NOUVELLE DA « salon d'hiver » (phase 1, agent LOBBY 3D, 2026-12-13)
# Un vrai morceau du lobby v5, à sa place dans le plan (coin nord-ouest : pans Fontaine, Inventaire, Caisses_O,
# Caisses_N, début du pan Jouer) : murs de 20 au rythme commun (plinthe en retrait + filet de lumière, panneaux ivoire
# à joints creux, liseré champagne, frise, gorge lumineuse), lattes de chêne, sol terrazzo, place centrale, 5 socles
# de caisses (caisses v4 posées dessus en arrière-plan), vitrine murale (caisse de décor), 2 enseignes, écran, ronds
# au sol avec leurs filets de lumière, un MORCEAU de coupole de verre (provisoire : le vrai dôme = agent DÔME), ciel
# d'heure bleue, neige dehors.
#
# En direct (Blender du user, scène LV5_Lobby, préfixe LV5_Lobby_) :
#   p = r"C:\Users\User\Documents\SixShots\blender\lobby\monde_v5\planche_v5.py"
#   g = {"__name__": "direct"}; exec(compile(open(p, encoding="utf-8").read(), p, "exec"), g)
#   g["construire"]("LV5_Lobby", "LV5_Lobby_", etapes=["sol"])      (une étape courte par appel, voir ETAPES)
# En arrière-plan (rendus) :
#   blender -b --factory-startup -P planche_v5.py -- <dossier des rendus> [echantillons]
import math, os, sys, random

import bpy, bmesh, mathutils

ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\monde_v5"
TEX = os.path.join(ICI, "textures")
CAISSES_V4 = r"C:\Users\User\Documents\SixShots\blender\lobby\caisses_v4"
POLICE = r"C:\Windows\Fonts\bahnschrift.ttf"     # proche de la police conseillée en jeu (BuilderSans / Montserrat)
TAU = 2 * math.pi

# ---------------------------------------------------------------------------------------------------------
# PALETTE v5 (sRGB 0..255) : famille -> réglages de matière (aperçu Blender = ce que Roblox doit rendre)
# ---------------------------------------------------------------------------------------------------------
PALETTE = {
    "ivoire":    (236, 232, 224),
    "joint":     (150, 146, 140),
    "graphite":  (40, 44, 54),
    "pierre":    (200, 200, 204),
    "champagne": (205, 175, 125),
    "bois":      (196, 156, 112),
    "verre":     (205, 228, 245),
    "givre":     (228, 240, 250),
    "led_chaud": (255, 214, 170),
    "led_glace": (140, 220, 255),
    "marbre":    (244, 242, 238),
}
STANDS = {"Jouer": (80, 230, 120), "Classe": (160, 110, 255), "Boutique": (255, 196, 80),
          "Inventaire": (90, 160, 255), "Passe": (60, 220, 255)}
CAISSES = {"Starter": (80, 230, 120), "Outlaw": (70, 150, 255), "Noel": (255, 60, 80), "Bounty": (185, 100, 255),
           "Vault": (255, 165, 40)}

# ---------------------------------------------------------------------------------------------------------
# LE PLAN (identique à la v4 : 14 pans)
# ---------------------------------------------------------------------------------------------------------
EP = 8.0
H_MUR = 20.0
PANS = [(0.0, 44.0, "Jouer"), (40.0, 48.0, "Classe"), (72.0, 48.0, "Passe"), (104.0, 48.0, "Boutique"),
        (130.0, 48.0, "Podium"), (152.0, 48.0, "T_Classe"), (166.0, 48.0, "T_Kills"), (180.0, 48.0, "T_Serie"),
        (194.0, 48.0, "T_Victoires"), (208.0, 48.0, "T_SuiteVictoires"), (230.0, 48.0, "Fontaine"),
        (256.0, 48.0, "Inventaire"), (290.0, 50.0, "Caisses_O"), (314.0, 50.0, "Caisses_N")]


def compas(cap):
    a = math.radians(cap)
    return (math.sin(a), math.cos(a))


def intersection(p, q, dd=0.0):
    (b1, d1), (b2, d2) = p, q
    s1, c1 = compas(b1)
    s2, c2 = compas(b2)
    det = s1 * c2 - c1 * s2
    d1, d2 = d1 + dd, d2 + dd
    return ((d1 * c2 - c1 * d2) / det, (s1 * d2 - s2 * d1) / det)


def polygone(dd=0.0):
    n = len(PANS)
    return [intersection(PANS[i][:2], PANS[(i + 1) % n][:2], dd) for i in range(n)]


COINS = polygone()


class Pan:
    """u = vers la droite (vu de la place), w = vers la place, z = haut"""
    def __init__(s, cap, d):
        s.cap, s.d = cap, d
        s.n = compas(cap)
        s.U = (s.n[1], -s.n[0])
        s.F = (d * s.n[0], d * s.n[1])

    def p(s, u, w, z=0.0):
        return (s.F[0] + u * s.U[0] - w * s.n[0], s.F[1] + u * s.U[1] - w * s.n[1], z)

    def u_de(s, x, y):
        return (x - s.F[0]) * s.U[0] + (y - s.F[1]) * s.U[1]


PAN = {}
for i, (cap, d, nom) in enumerate(PANS):
    pan = Pan(cap, d)
    pan.uL, pan.uR = pan.u_de(*COINS[i - 1]), pan.u_de(*COINS[i])
    pan.nom = nom
    PAN[nom] = pan

# ---------------------------------------------------------------------------------------------------------
# OUTILS
# ---------------------------------------------------------------------------------------------------------
def lin(v):
    v = v / 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def rgba(c, a=1.0):
    return (lin(c[0]), lin(c[1]), lin(c[2]), a)


class Ctx:
    sc = None
    col = None
    pre = ""
    mats = {}


def nom_(n):
    return Ctx.pre + n


def image(fichier):
    nom = nom_("I_" + fichier)
    im = bpy.data.images.get(nom)
    if im is None:
        im = bpy.data.images.load(os.path.join(TEX, fichier))
        im.name = nom
    return im


def nouveau_mat(cle):
    nom = nom_("M_" + cle)
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m, nt, b, out


def tex_monde(nt, fichier, echelle, sortie_couleur=True):
    """image appliquée en coordonnées du monde (x, y) / echelle (sol) ou UV de l'objet (échelle des UV)"""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0 / echelle, 1.0 / echelle, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    it = nt.nodes.new("ShaderNodeTexImage")
    it.image = image(fichier)
    if not sortie_couleur:
        try:
            it.image.colorspace_settings.name = "Non-Color"
        except TypeError:
            pass
    nt.links.new(mp.outputs["Vector"], it.inputs["Vector"])
    return it


def materiaux():
    M = {}
    # pierre terrazzo polie (sol) : texture maison, léger reflet
    m, nt, b, _ = nouveau_mat("pierre")
    it = tex_monde(nt, "LV5_terrazzo_couleur.png", 16.0)
    nt.links.new(it.outputs["Color"], b.inputs["Base Color"])
    ir = tex_monde(nt, "LV5_terrazzo_rugosite.png", 16.0, sortie_couleur=False)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.12
    mr.inputs["To Max"].default_value = 0.42
    nt.links.new(ir.outputs["Color"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = 0.25
    b.inputs["Coat Roughness"].default_value = 0.08
    M["pierre"] = m
    # marbre blanc poli (cœur des ronds, place)
    m, nt, b, _ = nouveau_mat("marbre")
    b.inputs["Base Color"].default_value = rgba(PALETTE["marbre"])
    b.inputs["Roughness"].default_value = 0.24
    b.inputs["Coat Weight"].default_value = 0.12
    M["marbre"] = m
    # ivoire satiné (panneaux, socles)
    for cle, rug in (("ivoire", 0.42), ("joint", 0.7)):
        m, nt, b, _ = nouveau_mat(cle)
        b.inputs["Base Color"].default_value = rgba(PALETTE[cle])
        b.inputs["Roughness"].default_value = rug
        M[cle] = m
    # graphite (structures)
    m, nt, b, _ = nouveau_mat("graphite")
    b.inputs["Base Color"].default_value = rgba(PALETTE["graphite"])
    b.inputs["Roughness"].default_value = 0.38
    b.inputs["Metallic"].default_value = 0.35
    M["graphite"] = m
    # champagne brossé (liserés, cadres)
    m, nt, b, _ = nouveau_mat("champagne")
    it = tex_monde(nt, "LV5_champagne_couleur.png", 1.0)
    nt.links.new(it.outputs["Color"], b.inputs["Base Color"])
    ir = tex_monde(nt, "LV5_champagne_rugosite.png", 1.0, sortie_couleur=False)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.22
    mr.inputs["To Max"].default_value = 0.42
    nt.links.new(ir.outputs["Color"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = 1.0
    M["champagne"] = m
    # chêne clair (lattes)
    m, nt, b, _ = nouveau_mat("bois")
    it = tex_monde(nt, "LV5_bois_couleur.png", 1.0)
    nt.links.new(it.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55
    M["bois"] = m
    # verre (coupole, vitrines) : transparent + reflet
    m, nt, b, out = nouveau_mat("verre")
    nt.nodes.remove(b)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = rgba((232, 242, 252))
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = rgba(PALETTE["verre"])
    gl.inputs["Roughness"].default_value = 0.04
    fr = nt.nodes.new("ShaderNodeLayerWeight")
    fr.inputs["Blend"].default_value = 0.1
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs["Fresnel"], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except (AttributeError, TypeError):
        pass
    M["verre"] = m
    # verre givré lumineux (diffuseurs, dessus des socles)
    m, nt, b, _ = nouveau_mat("givre")
    b.inputs["Base Color"].default_value = rgba(PALETTE["givre"])
    b.inputs["Roughness"].default_value = 0.5
    b.inputs["Emission Color"].default_value = rgba(PALETTE["givre"])
    b.inputs["Emission Strength"].default_value = 0.6
    M["givre"] = m
    # écran (fond sombre brillant)
    m, nt, b, _ = nouveau_mat("ecran")
    b.inputs["Base Color"].default_value = rgba((14, 16, 22))
    b.inputs["Roughness"].default_value = 0.12
    M["ecran"] = m
    return M


def mat_led(cle, rgb, force=6.0):
    nom = nom_("M_led_" + cle)
    m = bpy.data.materials.get(nom)
    if m is None:
        m, nt, b, _ = nouveau_mat("led_" + cle)
    else:
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = rgba(rgb)
    b.inputs["Emission Color"].default_value = rgba(rgb)
    b.inputs["Emission Strength"].default_value = force
    return m


def objet(nom, bm, mat):
    """bmesh -> objet de NOTRE collection (remplace l'ancien du même nom)"""
    nom = nom_(nom)
    ancien = bpy.data.objects.get(nom)
    if ancien is not None:
        d = ancien.data
        bpy.data.objects.remove(ancien, do_unlink=True)
        if d is not None and getattr(d, "users", 1) == 0 and isinstance(d, bpy.types.Mesh):
            bpy.data.meshes.remove(d)
    me = bpy.data.meshes.new(nom)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    for poly in me.polygons:
        poly.use_smooth = False
    ob = bpy.data.objects.new(nom, me)
    Ctx.col.objects.link(ob)
    return ob


def uv_monde(bm, echelle=1.0):
    """UV = coordonnées du monde (faces horizontales : x, y ; verticales : le long de la face, z)"""
    uv = bm.loops.layers.uv.verify()
    bm.normal_update()
    for f in bm.faces:
        n = f.normal
        if abs(n.z) > 0.7:
            for l in f.loops:
                l[uv].uv = (l.vert.co.x / echelle, l.vert.co.y / echelle)
        else:
            h = math.hypot(n.x, n.y) or 1.0
            tx, ty = -n.y / h, n.x / h
            for l in f.loops:
                co = l.vert.co
                l[uv].uv = ((co.x * tx + co.y * ty) / echelle, co.z / echelle)


def bm_boite_pan(bm, pan, u0, u1, w0, w1, z0, z1):
    pts = [pan.p(u, w, z) for z in (z0, z1) for w in (w0, w1) for u in (u0, u1)]
    v = [bm.verts.new(p) for p in pts]
    for f in [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]:
        bm.faces.new([v[i] for i in f])


def bm_revol(bm, cx, cy, profil, n=48, ferme=False):
    anneaux = []
    for (r, z) in profil:
        if r < 1e-6:
            anneaux.append([bm.verts.new((cx, cy, z))])
        else:
            anneaux.append([bm.verts.new((cx + r * math.cos(TAU * i / n), cy + r * math.sin(TAU * i / n), z))
                            for i in range(n)])
    paires = list(zip(anneaux, anneaux[1:])) + ([(anneaux[-1], anneaux[0])] if ferme else [])
    for a, b in paires:
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for i in range(n):
                bm.faces.new([a[0], b[i], b[(i + 1) % n]])
        elif len(b) == 1:
            for i in range(n):
                bm.faces.new([a[i], a[(i + 1) % n], b[0]])
        else:
            for i in range(n):
                bm.faces.new([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]])
    if not ferme:
        if len(anneaux[0]) > 1:
            bm.faces.new(anneaux[0][::-1])
        if len(anneaux[-1]) > 1:
            bm.faces.new(anneaux[-1])


def bm_anneau_sol(bm, cx, cy, r0, r1, z0, z1, a0=0.0, a1=TAU, n=64):
    """anneau (ou arc d'anneau) plat de r0 à r1, de z0 à z1"""
    plein = abs(a1 - a0 - TAU) < 1e-9
    m = n if plein else n + 1
    pts = [a0 + (a1 - a0) * i / n for i in range(m)]
    ib = [bm.verts.new((cx + r0 * math.cos(a), cy + r0 * math.sin(a), z0)) for a in pts]
    ob = [bm.verts.new((cx + r1 * math.cos(a), cy + r1 * math.sin(a), z0)) for a in pts]
    it = [bm.verts.new((cx + r0 * math.cos(a), cy + r0 * math.sin(a), z1)) for a in pts]
    ot = [bm.verts.new((cx + r1 * math.cos(a), cy + r1 * math.sin(a), z1)) for a in pts]
    k = m if plein else m - 1
    for i in range(k):
        j = (i + 1) % m
        bm.faces.new([it[i], ot[i], ot[j], it[j]])
        bm.faces.new([ib[j], ob[j], ob[i], ib[i]])
        bm.faces.new([ob[i], ob[j], ot[j], ot[i]])
        bm.faces.new([ib[j], ib[i], it[i], it[j]])
    if not plein:
        bm.faces.new([ib[0], it[0], ot[0], ob[0]])
        bm.faces.new([ob[-1], ot[-1], it[-1], ib[-1]])


def bm_ligne_sol(bm, a, b, e, z0, z1):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    px, py = -dy / L * e, dx / L * e
    q = [(a[0] - px, a[1] - py), (b[0] - px, b[1] - py), (b[0] + px, b[1] + py), (a[0] + px, a[1] + py)]
    vb = [bm.verts.new((x, y, z0)) for (x, y) in q]
    vt = [bm.verts.new((x, y, z1)) for (x, y) in q]
    bm.faces.new(vb[::-1])
    bm.faces.new(vt)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new([vb[i], vb[j], vt[j], vt[i]])


def soustraire(rect, trous):
    """rectangle (a0, a1, b0, b1) moins des rectangles -> liste de rectangles"""
    out = [rect]
    for (ta0, ta1, tb0, tb1) in trous:
        nv = []
        for (a0, a1, b0, b1) in out:
            if ta1 <= a0 or ta0 >= a1 or tb1 <= b0 or tb0 >= b1:
                nv.append((a0, a1, b0, b1))
                continue
            if b0 < tb0:
                nv.append((a0, a1, b0, tb0))
            if tb1 < b1:
                nv.append((a0, a1, tb1, b1))
            mb0, mb1 = max(b0, tb0), min(b1, tb1)
            if a0 < ta0:
                nv.append((a0, ta0, mb0, mb1))
            if ta1 < a1:
                nv.append((ta1, a1, mb0, mb1))
        out = nv
    return [r for r in out if r[1] - r[0] > 1e-4 and r[3] - r[2] > 1e-4]


# ---------------------------------------------------------------------------------------------------------
# CE QUE MONTRE LA PLANCHE
# ---------------------------------------------------------------------------------------------------------
PANS_PLANCHE = [p[2] for p in PANS]   # tous les pans, en mur « nu » sauf le coin des caisses (portails = phase 2)
JOUER_MAX_U = 99.0
# rythme du mur (z)
Z_PLINTHE, Z_LISERE0, Z_LISERE1, Z_GORGE, Z_GORGE1 = 0.6, 12.6, 12.9, 18.8, 19.25
# ouvertures / zones spéciales par pan : (u0, u1, z0, z1)
VITRINES = {"Caisses_O": [(-9.0, -3.8, 1.4, 5.6), (3.2, 8.4, 1.4, 5.6)]}
PROF_VITRINE = 4.6
LATTES = {"Caisses_N": (-6.5, 8.5)}            # zone de lattes de chêne (u0, u1), de la plinthe au liseré
ENSEIGNES = {"Caisses_O": ("CRATES", -0.54, 13.0), "Inventaire": ("INVENTORY", 3.58, 13.0)}
Z_ENSEIGNE, H_ENSEIGNE = 15.85, 2.6
ECRANS = {"Caisses_N": ("CHRISTMAS CRATE", 4.2, 12.0, 6.75, 14.95, (255, 60, 80))}   # texte, u, larg, haut, z, couleur


def trous_pan(nom):
    t = []
    for (u0, u1, z0, z1) in VITRINES.get(nom, []):
        t.append((u0, u1, z0, z1))
    for (txt, u, larg, haut, zc, coul) in [ECRANS[nom]] if nom in ECRANS else []:
        t.append((u - larg / 2 - 0.35, u + larg / 2 + 0.35, zc - haut / 2 - 0.35, zc + haut / 2 + 0.35))
    return t


def etape_murs():
    M = Ctx.mats
    for nom in PANS_PLANCHE:
        pan = PAN[nom]
        uL, uR = pan.uL, (min(pan.uR, JOUER_MAX_U) if nom == "Jouer" else pan.uR)
        trous = trous_pan(nom)
        # cœur du mur (couleur des joints), de w = -EP à -0.3, prolongé dans les coins
        bm = bmesh.new()
        for (a0, a1, b0, b1) in soustraire((uL - 1.0, uR + 1.0, -1.0, H_MUR),
                                           [(u0, u1, z0, z1) for (u0, u1, z0, z1) in VITRINES.get(nom, [])]):
            bm_boite_pan(bm, pan, a0, a1, -EP, -0.3, b0, b1)
        objet("P_Mur_%s" % nom, bm, M["joint"])
        # plinthe graphite en retrait + filet de lumière sous les panneaux
        bm = bmesh.new()
        bm_boite_pan(bm, pan, uL, uR, -0.5, -0.25, -1.0, Z_PLINTHE)
        objet("P_Plinthe_%s" % nom, bm, M["graphite"])
        bm = bmesh.new()
        for (a0, a1, b0, b1) in soustraire((uL, uR, 0.0, 1.0), [(u0, u1, -1, 2) for (u0, u1, z0, z1) in []]):
            bm_boite_pan(bm, pan, a0 + 0.05, a1 - 0.05, -0.24, -0.1, Z_PLINTHE - 0.07, Z_PLINTHE)
        objet("P_FiletSol_%s" % nom, bm, mat_led("chaud", PALETTE["led_chaud"], 9.0))
        # panneaux ivoire à joints creux (modules de ~4), lattes de chêne là où il y en a
        lat = LATTES.get(nom)
        n = max(1, round((uR - uL) / 4.0))
        pas = (uR - uL) / n
        bm = bmesh.new()
        for k in range(n):
            a0, a1 = uL + pas * k + 0.06, uL + pas * (k + 1) - 0.06
            rects = soustraire((a0, a1, Z_PLINTHE, Z_LISERE0), trous + ([(lat[0], lat[1], -5, 50)] if lat else []))
            for (r0, r1, s0, s1) in rects:
                bm_boite_pan(bm, pan, r0, r1, -0.35, 0.0, s0, s1)
        # frise haute (modules de ~8)
        n2 = max(1, round((uR - uL) / 8.0))
        pas2 = (uR - uL) / n2
        for k in range(n2):
            a0, a1 = uL + pas2 * k + 0.06, uL + pas2 * (k + 1) - 0.06
            for (r0, r1, s0, s1) in soustraire((a0, a1, Z_LISERE1, Z_GORGE), trous):
                bm_boite_pan(bm, pan, r0, r1, -0.35, 0.0, s0, s1)
        # haut du mur au-dessus de la gorge (lisse, éclairé par la LED)
        bm_boite_pan(bm, pan, uL, uR, -0.35, 0.0, Z_GORGE1, H_MUR)
        uv_monde(bm, 4.0)
        objet("P_Panneaux_%s" % nom, bm, M["ivoire"])
        # liseré champagne (interrompu par les écrans)
        bm = bmesh.new()
        for (r0, r1, s0, s1) in soustraire((uL, uR, Z_LISERE0, Z_LISERE1), trous):
            bm_boite_pan(bm, pan, r0, r1, -0.35, 0.06, s0, s1)
        uv_monde(bm, 4.0)
        objet("P_Lisere_%s" % nom, bm, M["champagne"])
        # gorge lumineuse : bandeau graphite en saillie, LED cachée derrière sa lèvre, qui éclaire vers le haut
        bm = bmesh.new()
        bm_boite_pan(bm, pan, uL, uR, -0.35, 0.55, Z_GORGE, Z_GORGE1)
        bm_boite_pan(bm, pan, uL, uR, 0.43, 0.55, Z_GORGE1, Z_GORGE1 + 0.22)
        objet("P_Gorge_%s" % nom, bm, M["graphite"])
        bm = bmesh.new()
        bm_boite_pan(bm, pan, uL + 0.05, uR - 0.05, 0.05, 0.38, Z_GORGE1, Z_GORGE1 + 0.07)
        objet("P_GorgeLED_%s" % nom, bm, mat_led("chaud", PALETTE["led_chaud"], 9.0))
        # lattes de chêne (fond graphite + lattes verticales + filet chaud en haut)
        if lat:
            bm = bmesh.new()
            bm_boite_pan(bm, pan, lat[0], lat[1], -0.42, -0.3, Z_PLINTHE, Z_LISERE0)
            objet("P_FondLattes_%s" % nom, bm, M["graphite"])
            bm = bmesh.new()
            u = lat[0] + 0.12
            while u + 0.34 <= lat[1] - 0.1:
                bm_boite_pan(bm, pan, u, u + 0.34, -0.32, -0.02, Z_PLINTHE + 0.05, Z_LISERE0 - 0.05)
                u += 0.62
            uv_monde(bm, 4.0)
            objet("P_Lattes_%s" % nom, bm, M["bois"])
        # vitrines murales (caisses de décor) : niche graphite, plafond lumineux, verre devant
        for k, (u0, u1, z0, z1) in enumerate(VITRINES.get(nom, [])):
            bm = bmesh.new()
            P = PROF_VITRINE
            bm_boite_pan(bm, pan, u0 - 0.3, u1 + 0.3, -P - 0.4, -P, z0 - 0.3, z1 + 0.3)          # fond
            bm_boite_pan(bm, pan, u0 - 0.3, u0, -P - 0.4, 0.0, z0 - 0.3, z1 + 0.3)               # côtés
            bm_boite_pan(bm, pan, u1, u1 + 0.3, -P - 0.4, 0.0, z0 - 0.3, z1 + 0.3)
            bm_boite_pan(bm, pan, u0, u1, -P - 0.4, 0.0, z0 - 0.3, z0)                           # sol
            bm_boite_pan(bm, pan, u0, u1, -P - 0.4, 0.0, z1, z1 + 0.3)                           # plafond
            objet("P_Vitrine_%s_%d" % (nom, k), bm, M["graphite"])
            bm = bmesh.new()                                                                      # cadre champagne
            for (r0, r1, s0, s1) in soustraire((u0 - 0.25, u1 + 0.25, z0 - 0.25, z1 + 0.25), [(u0, u1, z0, z1)]):
                bm_boite_pan(bm, pan, r0, r1, -0.1, 0.08, s0, s1)
            uv_monde(bm, 4.0)
            objet("P_VitrineCadre_%s_%d" % (nom, k), bm, M["champagne"])
            bm = bmesh.new()
            bm_boite_pan(bm, pan, u0 + 0.2, u1 - 0.2, -P + 0.3, -0.6, z1 - 0.08, z1)              # plafond LED
            objet("P_VitrineLED_%s_%d" % (nom, k), bm, mat_led("chaud", PALETTE["led_chaud"], 5.0))
            bm = bmesh.new()
            bm_boite_pan(bm, pan, u0, u1, -0.2, -0.15, z0, z1)                                   # verre
            objet("P_VitrineVerre_%s_%d" % (nom, k), bm, M["verre"])


def etape_pilastres():
    """à chaque coin du polygone : un pilastre graphite (1,3 de large, en saillie de 0,3) avec un filet de lumière
    chaude au milieu, de la plinthe à la gorge : le mur se lit en travées"""
    M = Ctx.mats
    bm = bmesh.new()
    bl = bmesh.new()
    for i in range(len(PANS)):
        cx, cy = COINS[i]
        n1, n2 = compas(PANS[i][0]), compas(PANS[(i + 1) % len(PANS)][0])
        bx, by = -(n1[0] + n2[0]), -(n1[1] + n2[1])
        L = math.hypot(bx, by)
        bx, by = bx / L, by / L
        tx, ty = by, -bx
        def P(t, w, z):
            return (cx + t * tx + w * bx, cy + t * ty + w * by, z)
        for (bmx, t0, t1, w0, w1, z0, z1) in ((bm, -0.65, 0.65, -0.6, 0.3, -1.0, Z_GORGE),
                                               (bl, -0.09, 0.09, 0.25, 0.34, Z_PLINTHE + 0.3, Z_GORGE - 0.3)):
            v = [bmx.verts.new(P(t, w, z)) for z in (z0, z1) for w in (w0, w1) for t in (t0, t1)]
            for f in [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]:
                bmx.faces.new([v[k] for k in f])
    objet("P_Pilastres", bm, M["graphite"])
    objet("P_PilastresLED", bl, mat_led("chaud", PALETTE["led_chaud"], 9.0))


def texte(nom, corps, centre, droite, haut, taille, mat, ep=0.04):
    nom = nom_(nom)
    ancien = bpy.data.objects.get(nom)
    if ancien is not None:
        bpy.data.objects.remove(ancien, do_unlink=True)
    cu = bpy.data.curves.get(nom) or bpy.data.curves.new(nom, type="FONT")
    cu.body = corps
    if os.path.exists(POLICE):
        f = bpy.data.fonts.get(nom_("Police"))
        if f is None:
            f = bpy.data.fonts.load(POLICE)
            f.name = nom_("Police")
        cu.font = f
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.size = taille
    cu.space_character = 1.18
    cu.extrude = ep
    cu.materials.clear()
    cu.materials.append(mat)
    ob = bpy.data.objects.new(nom, cu)
    nrm = (droite[1] * haut[2] - droite[2] * haut[1], droite[2] * haut[0] - droite[0] * haut[2],
           droite[0] * haut[1] - droite[1] * haut[0])
    m = mathutils.Matrix(((droite[0], haut[0], nrm[0], centre[0]), (droite[1], haut[1], nrm[1], centre[1]),
                          (droite[2], haut[2], nrm[2], centre[2]), (0, 0, 0, 1)))
    ob.matrix_world = m
    Ctx.col.objects.link(ob)
    return ob


def etape_enseignes():
    M = Ctx.mats
    for nom, (txt, u, larg) in ENSEIGNES.items():
        pan = PAN[nom]
        z0, z1 = Z_ENSEIGNE - H_ENSEIGNE / 2, Z_ENSEIGNE + H_ENSEIGNE / 2
        bm = bmesh.new()
        bm_boite_pan(bm, pan, u - larg / 2, u + larg / 2, -0.1, 0.32, z0, z1)
        objet("P_Enseigne_%s" % nom, bm, M["graphite"])
        bm = bmesh.new()
        for (r0, r1, s0, s1) in soustraire((u - larg / 2 - 0.14, u + larg / 2 + 0.14, z0 - 0.14, z1 + 0.14),
                                           [(u - larg / 2, u + larg / 2, z0, z1)]):
            bm_boite_pan(bm, pan, r0, r1, -0.1, 0.38, s0, s1)
        uv_monde(bm, 4.0)
        objet("P_EnseigneCadre_%s" % nom, bm, M["champagne"])
        c = pan.p(u, 0.33, Z_ENSEIGNE)
        texte("P_EnseigneTexte_%s" % nom, txt, c, (pan.U[0], pan.U[1], 0.0), (0.0, 0.0, 1.0), 1.45,
              mat_led("lettres", (238, 214, 170), 2.2), ep=0.03)
    for nom, (txt, u, larg, haut, zc, coul) in ECRANS.items():
        pan = PAN[nom]
        bm = bmesh.new()
        for (r0, r1, s0, s1) in soustraire((u - larg / 2 - 0.35, u + larg / 2 + 0.35, zc - haut / 2 - 0.35,
                                            zc + haut / 2 + 0.35), [(u - larg / 2, u + larg / 2, zc - haut / 2,
                                                                     zc + haut / 2)]):
            bm_boite_pan(bm, pan, r0, r1, -0.35, 0.3, s0, s1)
        objet("P_EcranCadre_%s" % nom, bm, M["graphite"])
        bm = bmesh.new()                       # filet lumineux de la couleur du stand autour de l'écran
        for (r0, r1, s0, s1) in soustraire((u - larg / 2 - 0.12, u + larg / 2 + 0.12, zc - haut / 2 - 0.12,
                                            zc + haut / 2 + 0.12), [(u - larg / 2, u + larg / 2, zc - haut / 2,
                                                                     zc + haut / 2)]):
            bm_boite_pan(bm, pan, r0, r1, 0.2, 0.34, s0, s1)
        objet("P_EcranFilet_%s" % nom, bm, mat_led("ecran_" + nom, coul, 5.0))
        bm = bmesh.new()
        bm_boite_pan(bm, pan, u - larg / 2, u + larg / 2, -0.35, 0.18, zc - haut / 2, zc + haut / 2)
        objet("P_Ecran_%s" % nom, bm, mat_led("fond_" + nom, (120, 14, 30), 0.9))
        c = pan.p(u, 0.2, zc + 0.4)
        texte("P_EcranTexte_%s" % nom, txt, c, (pan.U[0], pan.U[1], 0.0), (0.0, 0.0, 1.0), 1.05,
              mat_led("ecran_txt", (255, 236, 200), 3.0), ep=0.01)
        c = pan.p(u, 0.2, zc - 1.3)
        texte("P_EcranTexte2_%s" % nom, "HOLLYQUILL BUNDLE", c, (pan.U[0], pan.U[1], 0.0), (0.0, 0.0, 1.0), 0.7,
              mat_led("ecran_or", (255, 200, 90), 3.0), ep=0.01)


# --- sol ---
R_PLACE, R_PENTE, Z_PLACE = 15.0, 18.6, 1.0


def etape_sol():
    M = Ctx.mats
    bm = bmesh.new()
    pts = polygone(EP - 0.3)
    vb = [bm.verts.new((x, y, -1.0)) for (x, y) in pts]
    vt = [bm.verts.new((x, y, 0.0)) for (x, y) in pts]
    bm.faces.new(vb[::-1])
    bm.faces.new(vt)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
    uv_monde(bm, 1.0)
    objet("P_Sol", bm, M["pierre"])
    # la PLACE : disque de terrazzo à z = 1, bord en pente douce en ivoire poli, anneau LED chaud affleurant,
    # médaillon : anneaux champagne + 6 rayons (les 6 coups) + cœur en marbre
    bm = bmesh.new()
    bm_revol(bm, 0, 0, [(0, -0.5), (R_PLACE, -0.5), (R_PLACE, Z_PLACE), (0, Z_PLACE)], n=128)
    uv_monde(bm, 1.0)
    objet("P_Place", bm, M["pierre"])
    bm = bmesh.new()
    bm_revol(bm, 0, 0, [(R_PLACE - 0.01, -0.5), (R_PENTE, -0.5), (R_PENTE, 0.02), (R_PLACE + 0.4, Z_PLACE - 0.02),
                        (R_PLACE - 0.01, Z_PLACE)], n=128, ferme=True)
    objet("P_PlacePente", bm, M["marbre"])
    bm = bmesh.new()
    bm_anneau_sol(bm, 0, 0, R_PLACE - 0.6, R_PLACE - 0.3, Z_PLACE - 0.05, Z_PLACE + 0.004, n=128)
    objet("P_PlaceLED", bm, mat_led("chaud", PALETTE["led_chaud"], 9.0))
    bm = bmesh.new()
    for (r0, r1) in ((R_PLACE - 1.25, R_PLACE - 1.05), (9.6, 9.75), (3.0, 3.2)):
        bm_anneau_sol(bm, 0, 0, r0, r1, Z_PLACE - 0.05, Z_PLACE + 0.004, n=128)
    for k in range(6):
        a = math.radians(90 - 60 * k)
        bm_ligne_sol(bm, (3.2 * math.cos(a), 3.2 * math.sin(a)), ((R_PLACE - 1.25) * math.cos(a),
                                                                   (R_PLACE - 1.25) * math.sin(a)), 0.07,
                     Z_PLACE - 0.05, Z_PLACE + 0.004)
    bm_anneau_sol(bm, 0, 0, R_PENTE + 2.2, R_PENTE + 2.4, -0.05, 0.004, n=160)          # grand cercle du sol
    uv_monde(bm, 4.0)
    objet("P_PlaceLiseres", bm, M["champagne"])
    bm = bmesh.new()
    bm_revol(bm, 0, 0, [(0, Z_PLACE - 0.05), (3.0, Z_PLACE - 0.05), (3.0, Z_PLACE + 0.004), (0, Z_PLACE + 0.004)], n=64)
    objet("P_PlaceCoeur", bm, M["marbre"])


# --- ronds au sol (lisibles par un enfant) + filets de lumière vers eux ---
RONDS = {"Caisses": ((-22.05, 13.78), "multi"), "Inventaire": (None, STANDS["Inventaire"])}


def pos_ronds():
    pi = PAN["Inventaire"]
    out = dict(RONDS)
    out["Inventaire"] = (pi.p(-2.6, 12.0)[:2], STANDS["Inventaire"])
    return out


def etape_ronds():
    M = Ctx.mats
    for nom, ((cx, cy), coul) in pos_ronds().items():
        R = 3.8
        bm = bmesh.new()
        bm_anneau_sol(bm, cx, cy, R - 0.18, R, -0.05, 0.004, n=96)
        bm_anneau_sol(bm, cx, cy, R - 1.3, R - 1.15, -0.05, 0.004, n=96)
        uv_monde(bm, 4.0)
        objet("P_RondLiseres_%s" % nom, bm, M["champagne"])
        bm = bmesh.new()
        bm_revol(bm, cx, cy, [(0, -0.05), (R - 1.3, -0.05), (R - 1.3, 0.003), (0, 0.003)], n=96)
        teinte = (255, 214, 150) if coul == "multi" else coul
        objet("P_RondCoeur_%s" % nom, bm, mat_led("coeur_" + nom, tuple(int(0.18 * c + 0.82 * 246) for c in teinte),
                                                  0.35))
        if coul == "multi":
            # CRATES : l'anneau lumineux en 5 arcs, aux couleurs des 5 caisses
            ordre = ["Starter", "Outlaw", "Noel", "Bounty", "Vault"]
            for k, c in enumerate(ordre):
                a0 = math.radians(90 + 72 * k + 3)
                a1 = math.radians(90 + 72 * (k + 1) - 3)
                bm = bmesh.new()
                bm_anneau_sol(bm, cx, cy, R - 1.1, R - 0.25, -0.05, 0.004, a0, a1, n=20)
                objet("P_RondLED_%s_%s" % (nom, c), bm, mat_led("rond_" + c, CAISSES[c], 3.5))
            led = (255, 214, 150)
        else:
            bm = bmesh.new()
            bm_anneau_sol(bm, cx, cy, R - 1.1, R - 0.25, -0.05, 0.004, n=96)
            objet("P_RondLED_%s" % nom, bm, mat_led("stand_" + nom, coul, 3.5))
            led = coul
        # filet de lumière dans le sol : du bord de la place jusqu'au rond
        L = math.hypot(cx, cy)
        ux, uy = cx / L, cy / L
        bm = bmesh.new()
        bm_ligne_sol(bm, (ux * (R_PENTE + 0.6), uy * (R_PENTE + 0.6)), (ux * (L - R - 0.6), uy * (L - R - 0.6)), 0.12,
                     -0.05, 0.004)
        objet("P_Filet_%s" % nom, bm, mat_led("filet_" + nom, led, 3.5))


# --- socles des caisses (mêmes x, y que la v4 ; dessus 3,2 ; Noël 2,3) ---
B0, R_SOC, R_NOEL = 302.0, 38.5, 35.0
TH1, TH2 = 18.5, 34.7
SOCLES = [("Starter", B0 - TH2), ("Outlaw", B0 - TH1), ("Noel", B0), ("Bounty", B0 + TH1), ("Vault", B0 + TH2)]


def socles():
    out = {}
    for nom, cap in SOCLES:
        R = R_NOEL if nom == "Noel" else R_SOC
        dx, dy = compas(cap)
        out[nom] = (R * dx, R * dy, 2.3 if nom == "Noel" else 3.2, (-dx, -dy))
    return out


def etape_socles():
    M = Ctx.mats
    for nom, (cx, cy, zt, reg) in socles().items():
        r = 3.8 if nom == "Noel" else 3.45
        # pied graphite en retrait (ombre + filet de lumière de la couleur de la caisse : le socle « flotte »)
        bm = bmesh.new()
        bm_revol(bm, cx, cy, [(0, -0.2), (r - 0.35, -0.2), (r - 0.35, 0.32), (0, 0.32)], n=64)
        objet("P_SoclePied_%s" % nom, bm, M["graphite"])
        bm = bmesh.new()
        bm_anneau_sol(bm, cx, cy, r - 0.42, r - 0.3, 0.06, 0.26, n=64)
        objet("P_SocleLEDBas_%s" % nom, bm, mat_led("caisse_" + nom, CAISSES[nom], 7.0))
        # fût en pierre ivoire, 6 joints verticaux (les 6 chambres d'un barillet, en discret)
        bm = bmesh.new()
        zf1 = zt - 0.5
        bm_revol(bm, cx, cy, [(0, 0.32), (r, 0.32), (r, zf1), (0, zf1)], n=96)
        uv_monde(bm, 4.0)
        objet("P_SocleFut_%s" % nom, bm, M["ivoire"])
        bm = bmesh.new()
        for k in range(6):
            a = math.radians(30 + 60 * k)
            c, s = math.cos(a), math.sin(a)
            v = []
            for (rr, ee) in ((r - 0.06, -0.05), (r + 0.01, -0.05), (r + 0.01, 0.05), (r - 0.06, 0.05)):
                v.append((cx + rr * c - ee * s, cy + rr * s + ee * c))
            vb = [bm.verts.new((x, y, 0.45)) for (x, y) in v]
            vt = [bm.verts.new((x, y, zf1 - 0.12)) for (x, y) in v]
            bm.faces.new(vb[::-1])
            bm.faces.new(vt)
            for i in range(4):
                j = (i + 1) % 4
                bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
        objet("P_SocleJoints_%s" % nom, bm, M["graphite"])
        # couronne champagne + plateau de verre givré lumineux (la caisse s'y pose)
        bm = bmesh.new()
        bm_revol(bm, cx, cy, [(0, zf1 - 0.02), (r + 0.1, zf1 - 0.02), (r + 0.1, zf1 + 0.22), (0, zf1 + 0.22)], n=96)
        uv_monde(bm, 4.0)
        objet("P_SocleCouronne_%s" % nom, bm, M["champagne"])
        bm = bmesh.new()
        bm_revol(bm, cx, cy, [(0, zf1 + 0.2), (r - 0.15, zf1 + 0.2), (r - 0.15, zt), (0, zt)], n=96)
        objet("P_SoclePlateau_%s" % nom, bm, mat_led("plateau_" + nom, tuple(int(0.35 * c + 0.65 * 240)
                                                                            for c in CAISSES[nom]), 1.1))
        bm = bmesh.new()
        bm_anneau_sol(bm, cx, cy, r - 0.32, r - 0.15, zf1 + 0.2, zt + 0.01, n=96)
        objet("P_SocleLEDHaut_%s" % nom, bm, mat_led("caisse_" + nom, CAISSES[nom], 7.0))


# --- morceau de coupole (PROVISOIRE, pour la planche : le vrai dôme = agent DÔME) + neige dehors ---
R_BASE_DOME, Z_HAUT_DOME = 52.5, 46.0


def etape_dome():
    M = Ctx.mats
    h = Z_HAUT_DOME - H_MUR
    Rs = (R_BASE_DOME ** 2 + h ** 2) / (2 * h)
    zc = Z_HAUT_DOME - Rs
    a_max = math.asin(R_BASE_DOME / Rs)
    nr, na = 14, 56
    bm = bmesh.new()
    prof = [(Rs * math.sin(a_max * (1 - i / nr)), zc + Rs * math.cos(a_max * (1 - i / nr))) for i in range(nr + 1)]
    bm_revol(bm, 0, 0, [(r, z + 0.6) for (r, z) in prof[:-1]] + [(0, Z_HAUT_DOME + 0.6)], n=na)
    for f in list(bm.faces):
        if len(f.verts) > 4:
            bm.faces.remove(f)
    objet("P_DomeVerre", bm, M["verre"])
    # nervures graphite (méridiens et parallèles) + anneau champagne au pied
    bm = bmesh.new()
    for k in range(28):
        a = TAU * k / 28
        for i in range(nr):
            (r0, z0), (r1, z1) = prof[i], prof[i + 1]
            for (ra, za, rb, zb) in ((r0, z0, r1, z1),):
                d = mathutils.Vector((math.cos(a), math.sin(a), 0))
                t = mathutils.Vector((-math.sin(a), math.cos(a), 0))
                p0 = d * ra + mathutils.Vector((0, 0, za + 0.6))
                p1 = d * rb + mathutils.Vector((0, 0, zb + 0.6))
                e = 0.16
                nrm = (p1 - p0).cross(t).normalized()
                q = [p0 - t * e, p1 - t * e, p1 + t * e, p0 + t * e]
                vb = [bm.verts.new(v) for v in q]
                vt = [bm.verts.new(v - nrm * 0.45) for v in q]
                bm.faces.new(vb)
                bm.faces.new(vt[::-1])
                for j in range(4):
                    jj = (j + 1) % 4
                    bm.faces.new([vb[j], vt[j], vt[jj], vb[jj]])
    for i in (4, 8, 11):
        r, z = prof[i]
        bm_anneau_sol(bm, 0, 0, r - 0.3, r + 0.05, z + 0.6 - 0.35, z + 0.6 + 0.05, n=112)
    objet("P_DomeNervures", bm, M["graphite"])
    bm = bmesh.new()
    bm_anneau_sol(bm, 0, 0, 49.0, R_BASE_DOME + 0.6, H_MUR, H_MUR + 0.6, n=160)
    uv_monde(bm, 4.0)
    objet("P_DomeAnneau", bm, M["champagne"])
    # neige qui tombe dehors (petits flocons au-delà du verre)
    rnd = random.Random(3)
    bm = bmesh.new()
    # (octaèdres faits à la main : rapide en direct, < 1 s)
    OCT = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    FACES = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
    for _ in range(900):
        a = rnd.uniform(math.radians(100), math.radians(250))
        r = rnd.uniform(56, 95)
        z = rnd.uniform(22, 75)
        e = rnd.uniform(0.1, 0.24)
        c = (r * math.cos(a), r * math.sin(a), z)
        v = [bm.verts.new((c[0] + e * o[0], c[1] + e * o[1], c[2] + e * o[2])) for o in OCT]
        for f in FACES:
            bm.faces.new([v[i] for i in f])
    objet("P_Neige", bm, mat_led("neige", (235, 242, 255), 1.4))


# --- ciel d'heure bleue (monde) et lumière intérieure chaude ---
def etape_lumiere():
    sc = Ctx.sc
    w = bpy.data.worlds.get(nom_("Ciel")) or bpy.data.worlds.new(nom_("Ciel"))
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    # dégradé vertical : sol enneigé sombre / horizon chaud pâle / bleu clair / bleu nuit au zénith
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = rgba((58, 72, 104))
    cr.elements[1].position = 1.0
    cr.elements[1].color = rgba((18, 30, 72))
    for pos, c in ((0.47, (100, 116, 156)), (0.5, (250, 206, 170)), (0.535, (190, 198, 228)), (0.6, (118, 152, 212)),
                   (0.78, (50, 82, 156))):
        e = cr.elements.new(pos)
        e.color = rgba(c)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1.0
    mr.inputs["From Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    # montagnes lointaines : profil qui dépend de l'azimut (bruit sur la direction horizontale)
    no = nt.nodes.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 2.2
    no.inputs["Detail"].default_value = 6.0
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], cmb.inputs["X"])
    nt.links.new(sep.outputs["Y"], cmb.inputs["Y"])
    nrm = nt.nodes.new("ShaderNodeVectorMath")
    nrm.operation = "NORMALIZE"
    nt.links.new(cmb.outputs[0], nrm.inputs[0])
    nt.links.new(nrm.outputs[0], no.inputs["Vector"])
    hm = nt.nodes.new("ShaderNodeMath")
    hm.operation = "MULTIPLY_ADD"
    nt.links.new(no.outputs["Fac"], hm.inputs[0])
    hm.inputs[1].default_value = 0.22
    hm.inputs[2].default_value = -0.085
    cmp_ = nt.nodes.new("ShaderNodeMath")
    cmp_.operation = "LESS_THAN"
    nt.links.new(sep.outputs["Z"], cmp_.inputs[0])
    nt.links.new(hm.outputs[0], cmp_.inputs[1])
    sup = nt.nodes.new("ShaderNodeMath")
    sup.operation = "GREATER_THAN"
    nt.links.new(sep.outputs["Z"], sup.inputs[0])
    sup.inputs[1].default_value = -0.02
    masque = nt.nodes.new("ShaderNodeMath")
    masque.operation = "MULTIPLY"
    nt.links.new(cmp_.outputs[0], masque.inputs[0])
    nt.links.new(sup.outputs[0], masque.inputs[1])
    mont = nt.nodes.new("ShaderNodeMix")
    mont.data_type = "RGBA"
    nt.links.new(masque.outputs[0], mont.inputs["Factor"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mont.inputs[6])
    # neige des sommets éclairée de bleu, ombre bleu ardoise
    msh = nt.nodes.new("ShaderNodeMix")
    msh.data_type = "RGBA"
    msh.inputs[6].default_value = rgba((92, 108, 150))
    msh.inputs[7].default_value = rgba((196, 208, 236))
    nt.links.new(no.outputs["Fac"], msh.inputs["Factor"])
    nt.links.new(msh.outputs[2], mont.inputs[7])
    # étoiles discrètes en haut du ciel
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 420.0
    nt.links.new(tc.outputs["Generated"], vo.inputs["Vector"])
    st = nt.nodes.new("ShaderNodeMath")
    st.operation = "LESS_THAN"
    nt.links.new(vo.outputs["Distance"], st.inputs[0])
    st.inputs[1].default_value = 0.012
    hz = nt.nodes.new("ShaderNodeMath")
    hz.operation = "GREATER_THAN"
    nt.links.new(sep.outputs["Z"], hz.inputs[0])
    hz.inputs[1].default_value = 0.55
    st2 = nt.nodes.new("ShaderNodeMath")
    st2.operation = "MULTIPLY"
    nt.links.new(st.outputs[0], st2.inputs[0])
    nt.links.new(hz.outputs[0], st2.inputs[1])
    etl = nt.nodes.new("ShaderNodeMix")
    etl.data_type = "RGBA"
    nt.links.new(st2.outputs[0], etl.inputs["Factor"])
    nt.links.new(mont.outputs[2], etl.inputs[6])
    etl.inputs[7].default_value = (0.9, 0.95, 1.0, 1)
    nt.links.new(etl.outputs[2], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.6
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    sc.world = w
    try:
        sc.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    # lumière intérieure : grande nappe chaude (l'éclairage général du hall) + projecteurs sur les socles
    def lampe(nom, typ, loc, rot, energie, couleur, **k):
        nomc = nom_(nom)
        o = bpy.data.objects.get(nomc)
        if o is None:
            o = bpy.data.objects.new(nomc, bpy.data.lights.new(nomc, typ))
            Ctx.col.objects.link(o)
        o.location = loc
        o.rotation_euler = rot
        o.data.energy = energie
        o.data.color = tuple(lin(c) for c in couleur)
        for a, v in k.items():
            setattr(o.data, a, v)
        return o
    lampe("P_Nappe", "AREA", (-22, 14, 34), (0, 0, 0), 26000, (255, 232, 205), size=60.0)
    lampe("P_Nappe2", "AREA", (8, -10, 30), (0, 0, 0), 9000, (255, 236, 214), size=40.0)
    for nom, (cx, cy, zt, reg) in socles().items():
        o = lampe("P_Spot_%s" % nom, "SPOT", (cx + reg[0] * 3, cy + reg[1] * 3, 19.0), (0, 0, 0), 9000,
                  (255, 226, 190), spot_size=math.radians(24), spot_blend=0.5)
        d = mathutils.Vector((cx, cy, zt + 1.5)) - o.location
        o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


# --- caméras (les vues de la planche) ---
VUES = {
    "planche_oeil": ((-4.0, -6.0, 6.0), (-38.0, 19.0, 6.2), 70.0),
    "planche_ensemble": ((16.0, -16.0, 15.5), (-34.0, 22.0, 9.0), 62.0),
    "planche_detail": ((-23.5, 3.5, 4.4), (-45.5, 13.0, 4.6), 48.0),
}


def etape_cameras():
    for nom, (loc, cible, fov) in VUES.items():
        nomc = nom_("Cam_" + nom)
        o = bpy.data.objects.get(nomc)
        if o is None:
            o = bpy.data.objects.new(nomc, bpy.data.cameras.new(nomc))
            Ctx.col.objects.link(o)
        o.location = loc
        d = mathutils.Vector(cible) - mathutils.Vector(loc)
        o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        o.data.sensor_fit = "VERTICAL"
        o.data.angle_y = math.radians(fov * 9 / 16 * 16 / 9) if False else math.radians(fov)
        o.data.clip_end = 2000
        o.data.clip_start = 0.1
    Ctx.sc.camera = bpy.data.objects.get(nom_("Cam_planche_oeil"))


ETAPES = {"sol": etape_sol, "murs": etape_murs, "pilastres": etape_pilastres, "enseignes": etape_enseignes,
          "ronds": etape_ronds,
          "socles": etape_socles, "dome": etape_dome, "lumiere": etape_lumiere, "cameras": etape_cameras}
# en direct : UNE étape par appel MCP (le dôme a pris 33 s avec ses 900 icosphères : remplacées par des octaèdres)


def construire(nom_scene="LV5_Lobby", prefixe="LV5_Lobby_", etapes=None):
    """construit dans NOTRE scène et NOTRE collection (jamais la scène affichée du user)"""
    Ctx.pre = prefixe
    sc = bpy.data.scenes.get(nom_scene) or bpy.data.scenes.new(nom_scene)
    col = bpy.data.collections.get(nom_scene) or bpy.data.collections.new(nom_scene)
    if col.name not in sc.collection.children:
        sc.collection.children.link(col)
    Ctx.sc, Ctx.col = sc, col
    Ctx.mats = materiaux()          # rapide et sans doublon (les matières sont reprises et remises à jour)
    for e in (etapes or list(ETAPES)):
        ETAPES[e]()
    return sc


# ---------------------------------------------------------------------------------------------------------
# ARRIÈRE-PLAN : vraies caisses v4 sur les socles et dans la vitrine, puis rendus Cycles
# ---------------------------------------------------------------------------------------------------------
def poser_caisse(cid, pos, regard, nom_obj):
    fbx = os.path.join(CAISSES_V4, cid, "Caisse_%s.fbx" % cid)
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=fbx)
    nouveaux = [o for o in bpy.data.objects if o not in avant]
    garde = [o for o in nouveaux if o.type == "MESH" and o.name.split(".")[0].split("_")[0] in ("Corps", "Couvercle",
                                                                                                 "Serrure", "Neon",
                                                                                                 "Anim")]
    for o in nouveaux:
        if o not in garde and o.type in ("MESH", "EMPTY"):
            o.hide_render = True
    # matière : l'atlas de la caisse
    m = bpy.data.materials.new("Caisse_" + cid)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    dos = os.path.join(CAISSES_V4, cid)
    def img(suffixe, couleur=True):
        p = os.path.join(dos, "%s_%s.png" % (cid, suffixe))
        if not os.path.exists(p):
            return None
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(p)
        if not couleur:
            n.image.colorspace_settings.name = "Non-Color"
        return n
    c = img("Couleur")
    if c:
        nt.links.new(c.outputs["Color"], b.inputs["Base Color"])
    r = img("Rugosite", False)
    if r:
        nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    mt = img("Metal", False)
    if mt:
        nt.links.new(mt.outputs["Color"], b.inputs["Metallic"])
    neon = mat_led("neon_" + cid, CAISSES[cid], 5.0)
    # cadrage : base de la caisse sur le socle, face avant (-Y Blender) vers la place
    import mathutils as mu
    mins = mu.Vector((1e9, 1e9, 1e9))
    maxs = mu.Vector((-1e9, -1e9, -1e9))
    for o in garde:
        o.data.materials.clear()
        o.data.materials.append(neon if o.name.startswith("Neon") else m)
        for v in o.bound_box:
            w = o.matrix_world @ mu.Vector(v)
            mins = mu.Vector((min(mins[i], w[i]) for i in range(3)))
            maxs = mu.Vector((max(maxs[i], w[i]) for i in range(3)))
    vide = bpy.data.objects.new(nom_obj, None)
    Ctx.col.objects.link(vide)
    centre_bas = mu.Vector(((mins.x + maxs.x) / 2, (mins.y + maxs.y) / 2, mins.z))
    for o in nouveaux:
        if o.parent is None:
            o.parent = vide
            o.matrix_parent_inverse = mu.Matrix.Translation(-centre_bas)
    theta = math.atan2(regard[0], -regard[1])
    import json as _j
    try:
        larg = _j.load(open(os.path.join(dos, "fiche.json"), encoding="utf-8"))["taille_studs"]["x_largeur"]
        s = larg / max(maxs.x - mins.x, 1e-6)
        if abs(s - 1) > 0.05:
            vide.scale = (s, s, s)
            print("caisse", cid, "échelle corrigée", s)
    except Exception as e:
        print("fiche ?", e)
    vide.location = pos
    vide.rotation_euler = (0, 0, theta)
    for o in nouveaux:
        for c_ in list(o.users_collection):
            c_.objects.unlink(o)
        Ctx.col.objects.link(o)


def rendre(dossier, echantillons=96):
    sc = Ctx.sc
    try:
        sc.render.engine = "CYCLES"
    except TypeError:
        pass
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        pr.compute_device_type = "OPTIX"
        pr.get_devices()
        for d in pr.devices:
            d.use = True
        sc.cycles.device = "GPU"
    except Exception as e:
        print("GPU ?", e)
    sc.cycles.samples = echantillons
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y = int(os.environ.get("LV5_RX", "1600")), int(os.environ.get("LV5_RY", "900"))
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    sc.view_settings.exposure = float(os.environ.get("LV5_EXPO", "0.0"))
    os.makedirs(dossier, exist_ok=True)
    for nom in VUES:
        sc.camera = bpy.data.objects[nom_("Cam_" + nom)]
        sc.render.filepath = os.path.join(dossier, nom + ".png")
        bpy.ops.render.render(write_still=True, scene=sc.name) if False else bpy.ops.render.render(write_still=True)
        print("rendu", sc.render.filepath)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    dossier = args[0] if args else os.path.join(ICI, "rendus")
    ech = int(args[1]) if len(args) > 1 else 96
    seules = args[2].split(",") if len(args) > 2 else None
    # arrière-plan : la scène par défaut devient la nôtre (c'est elle que le rendu utilise)
    sc0 = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc0.name = "LV5_Lobby"
    construire("LV5_Lobby", "")
    for nom, (cx, cy, zt, reg) in socles().items():
        poser_caisse(nom, (cx, cy, zt), reg, "Caisse_" + nom)
    pc = PAN["Caisses_O"]
    for k, (u0, u1, z0, z1) in enumerate(VITRINES["Caisses_O"]):
        cid = ("Bounty", "Starter")[k]
        poser_caisse(cid, pc.p((u0 + u1) / 2, -PROF_VITRINE / 2 - 0.2, z0), (-pc.n[0], -pc.n[1]), "Deco_" + str(k))
    if seules:
        for n in list(VUES):
            if n not in seules:
                VUES.pop(n)
    rendre(dossier, ech)
