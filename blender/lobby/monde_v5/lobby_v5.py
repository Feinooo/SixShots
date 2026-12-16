# LOBBY v5 — LE LOBBY COMPLET (phase 2, agent LOBBY 3D, 2026-12-13) : DA « salon d'hiver »
# Sol, enceinte de 20 (14 pans du plan v4), portail PLAY (diaphragme v4 à 6 lames dans un panneau-portail graphite),
# portail RANKED (grille « Grille »), stands (BATTLE PASS + socle du Wyrmfire, 5 tableaux du top 100, vitrine de
# l'inventaire, 5 socles de caisses, vitrines des caisses de décor), enseignes rétroéclairées, écrans, ronds au sol,
# place et apparitions, mobilier d'hiver (banquettes, jardinières, appliques, niches rétroéclairées), marqueurs,
# collisions (lobby FERMÉ : règle « dessus <= 7 ou >= 16 »), export FBX + lobby_donnees.json, rendus.
# Les pièces maîtresses (dôme, fontaine, podium, boutique 3D, Noël) sont aux autres agents (emprises : PLAN.md §2).
#
# En direct (Blender du user, scène LV5_Lobby, préfixe LV5_Lobby_ ; UNE étape courte par appel, voir ETAPES) :
#   p = r"C:\Users\User\Documents\SixShots\blender\lobby\monde_v5\lobby_v5.py"
#   g = {"__name__": "direct"}; exec(compile(open(p, encoding="utf-8").read(), p, "exec"), g)
#   g["construire"]("LV5_Lobby", "LV5_Lobby_", etapes=["nord"])
# En arrière-plan :
#   blender -b --factory-startup -P lobby_v5.py -- export <dossier>          (FBX + lobby_donnees.json + stats)
#   blender -b --factory-startup -P lobby_v5.py -- rendu <dossier> [echantillons] [vue1,vue2,...] [pieces]
import math, os, sys, json, random

import bpy, bmesh, mathutils

ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\monde_v5"
TEX = os.path.join(ICI, "textures")
LOBBY = r"C:\Users\User\Documents\SixShots\blender\lobby"
CAISSES_V4 = os.path.join(LOBBY, "caisses_v4")
POLICE = r"C:\Windows\Fonts\bahnschrift.ttf"     # proche de la police conseillée en jeu (Montserrat / GothamSSm)
FBX_NOM = "Map_Lobby_v5.fbx"
TAU = 2 * math.pi

# ---------------------------------------------------------------------------------------------------------
# PALETTE v5 (sRGB 0..255). Phase 2 : ivoire et joint un peu plus chauds (retour du pilote : « blanc froid »)
# ---------------------------------------------------------------------------------------------------------
PALETTE = {
    "ivoire":    (236, 228, 214),
    "joint":     (138, 130, 120),
    "graphite":  (40, 44, 54),
    "pierre":    (200, 200, 204),
    "champagne": (205, 175, 125),
    "bois":      (196, 156, 112),
    "verre":     (205, 228, 245),
    "givre":     (228, 240, 250),
    "led_chaud": (255, 214, 170),
    "led_glace": (140, 220, 255),
    "marbre":    (244, 242, 238),
    "ecran":     (14, 16, 22),
    "vegetal":   (44, 86, 64),
}
STANDS = {"Jouer": (80, 230, 120), "Classe": (160, 110, 255), "Boutique": (255, 196, 80),
          "Inventaire": (90, 160, 255), "Passe": (60, 220, 255), "Grille": (200, 150, 255)}
CAISSES = {"Starter": (80, 230, 120), "Outlaw": (70, 150, 255), "Noel": (255, 60, 80), "Bounty": (185, 100, 255),
           "Vault": (255, 165, 40)}
LETTRES = (238, 214, 170)
VOYANT = {"ferme": (255, 64, 56), "ouvert": (70, 235, 100), "attente": (255, 168, 70)}

# ---------------------------------------------------------------------------------------------------------
# LE PLAN (identique à la v4 : 14 pans) — repère d'un pan : u = droite vue de la place, w = vers la place, z = haut
# ---------------------------------------------------------------------------------------------------------
EP = 8.0
H_MUR = 20.0
PANS = [(0.0, 44.0, "Jouer"), (40.0, 48.0, "Classe"), (72.0, 48.0, "Passe"), (104.0, 48.0, "Boutique"),
        (130.0, 48.0, "Podium"), (152.0, 48.0, "T_Classe"), (166.0, 48.0, "T_Kills"), (180.0, 48.0, "T_Serie"),
        (194.0, 48.0, "T_Victoires"), (208.0, 48.0, "T_SuiteVictoires"), (230.0, 48.0, "Fontaine"),
        (256.0, 48.0, "Inventaire"), (290.0, 50.0, "Caisses_O"), (314.0, 50.0, "Caisses_N")]
SECTEUR_PAN = {"Jouer": "Nord", "Classe": "Nord", "Passe": "Est", "Boutique": "Est", "Podium": "Est",
               "T_Classe": "Sud", "T_Kills": "Sud", "T_Serie": "Sud", "T_Victoires": "Sud", "T_SuiteVictoires": "Sud",
               "Fontaine": "Sud", "Inventaire": "Ouest", "Caisses_O": "Ouest", "Caisses_N": "Ouest"}


def compas(cap):
    a = math.radians(cap)
    return (math.sin(a), math.cos(a))


def cap_de(x, y):
    return math.degrees(math.atan2(x, y)) % 360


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
        s.interieur = (-s.n[0], -s.n[1])

    def p(s, u, w, z=0.0):
        return (s.F[0] + u * s.U[0] - w * s.n[0], s.F[1] + u * s.U[1] - w * s.n[1], z)

    def u_de(s, x, y):
        return (x - s.F[0]) * s.U[0] + (y - s.F[1]) * s.U[1]

    def w_de(s, x, y):
        return -((x - s.F[0]) * s.n[0] + (y - s.F[1]) * s.n[1])

    def rot(s):
        """Orientation Y (degrés, Roblox) d'une Part dont X = le long du pan et Z = vers la place"""
        a = (-s.cap) % 360
        return a - 360 if a > 180 else a


PAN = {}
for _i, (_cap, _d, _nom) in enumerate(PANS):
    _pan = Pan(_cap, _d)
    _pan.uL, _pan.uR = _pan.u_de(*COINS[_i - 1]), _pan.u_de(*COINS[_i])
    _pan.u_mil = (_pan.uL + _pan.uR) / 2
    _pan.nom = _nom
    PAN[_nom] = _pan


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
def etape_lumiere_ciel():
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




def materiaux_v5():
    M = materiaux()
    m, nt, b, _ = nouveau_mat("vegetal")
    b.inputs["Base Color"].default_value = rgba(PALETTE["vegetal"])
    b.inputs["Roughness"].default_value = 0.7
    M["vegetal"] = m
    return M


# =========================================================================================================
# ÉTAT : seaux de géométrie (1 seau = 1 MeshPart), marqueurs, collisions, panneaux, lumières
# =========================================================================================================
SEAUX = {}          # nom -> {"bm", "fam", "secteur", "rgb", "force", "attrs", "uv"}
A_VIDER = []        # seaux remplis pendant l'étape en cours
MARQUEURS = []
COLS = []
PANNEAUX = {}
LUMIERES = []
TEXTES = []         # lettres 3D des rendus (le jeu, lui, dessine le texte : rien n'est exporté)
TRIANGLES = {}
OBJETS = {}         # nom -> {"famille", "secteur", "attributs"} (lobby_donnees.json)
NEONS = {}          # famille neon_<cle> -> rgb
ECHELLE_UV = {"pierre": 10.0, "bois": 4.0, "champagne": 4.0}


def reset_donnees():
    for d in (SEAUX, PANNEAUX, TRIANGLES, OBJETS, NEONS):
        d.clear()
    for l in (A_VIDER, MARQUEURS, COLS, LUMIERES, TEXTES):
        del l[:]


def _seau(nom, fam, secteur, rgb=None, force=4.0, attrs=None):
    s = SEAUX.get(nom)
    if s is None:
        s = {"bm": bmesh.new(), "fam": fam, "secteur": secteur, "rgb": rgb, "force": force, "attrs": attrs or {}}
        SEAUX[nom] = s
        A_VIDER.append(nom)
    return s["bm"]


def seau(fam, sect):
    return _seau("%s_%s" % (fam.capitalize(), sect), fam, sect)


def seau_led(sect):
    """lumière chaude (gorges, filets) : Neon blanc chaud"""
    return _seau("Neon_Chaud_%s" % sect, "led_chaud", sect, PALETTE["led_chaud"], 7.0)


def seau_neon(cle, rgb, sect=None, force=3.5, secteur=None):
    """filet de lumière d'une couleur de repère (stand, caisse) : famille neon_<cle>"""
    fam = "neon_" + cle.lower()
    NEONS[fam] = tuple(rgb)
    return _seau("Neon_%s" % cle + ("_" + sect if sect else ""), fam, secteur or sect or cle, rgb, force)


def seau_special(nom, fam, secteur, rgb=None, force=4.0, attrs=None):
    return _seau(nom, fam, secteur, rgb, force, attrs)


def vider():
    """crée les objets Blender des seaux remplis pendant l'étape"""
    for nom in A_VIDER:
        s = SEAUX[nom]
        bm = s["bm"]
        if not bm.verts:
            bm.free()
            continue
        if s["rgb"] is not None:
            mat = mat_led(s["fam"], s["rgb"], s["force"])
        else:
            mat = Ctx.mats[s["fam"]]
        uv_monde(bm, ECHELLE_UV.get(s["fam"], 4.0))
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        ob = objet(nom, bm, mat)
        me = ob.data
        try:
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(38))
        except Exception:
            pass
        TRIANGLES[nom] = len(me.polygons)
        OBJETS[nom] = {"famille": s["fam"], "secteur": s["secteur"], "attributs": dict(s["attrs"])}
    del A_VIDER[:]


# --- primitives dans le repère d'un pan ---
def boite(bm, pan, u0, u1, w0, w1, z0, z1):
    if u1 - u0 > 1e-4 and w1 - w0 > 1e-4 and z1 - z0 > 1e-4:
        bm_boite_pan(bm, pan, u0, u1, w0, w1, z0, z1)


def boites_sauf(bm, pan, rect, trous, w0, w1):
    """rectangle (u0, u1, z0, z1) moins des rectangles, en boîtes de w0 à w1"""
    for (a0, a1, b0, b1) in soustraire(rect, trous):
        boite(bm, pan, a0, a1, w0, w1, b0, b1)


def trianguler(poly):
    """découpe en oreilles d'un polygone simple 2D (concave permis) -> triangles (i, j, k) dans le sens direct ;
    (le triangulate de bmesh remplit mal nos polygones concaves : le trou du portail était bouché)"""
    n = len(poly)
    aire = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    idx = list(range(n)) if aire > 0 else list(range(n))[::-1]
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def dedans(p, a, b, c):
        return cr(a, b, p) > 1e-9 and cr(b, c, p) > 1e-9 and cr(c, a, p) > 1e-9
    tris = []
    garde = 0
    while len(idx) > 3 and garde < 20 * n:
        garde += 1
        m = len(idx)
        trouve = False
        for k in range(m):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % m]
            a, b, c = poly[i0], poly[i1], poly[i2]
            x = cr(a, b, c)
            if abs(x) < 1e-10:                      # point aligné : on l'enlève sans triangle
                idx.pop(k)
                trouve = True
                break
            if x < 0:
                continue
            if any(dedans(poly[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            tris.append((i0, i1, i2))
            idx.pop(k)
            trouve = True
            break
        if not trouve:
            break
    if len(idx) == 3:
        tris.append(tuple(idx))
    return tris


def bm_prisme_uz(bm, pan, poly, w0, w1):
    """polygone simple (u, z) (concave permis) extrudé de w0 à w1 dans le repère du pan ; faces avant / arrière
    découpées par trianguler()"""
    n = len(poly)
    vf = [bm.verts.new(pan.p(u, w1, z)) for (u, z) in poly]
    vb = [bm.verts.new(pan.p(u, w0, z)) for (u, z) in poly]
    for (i, j, k) in trianguler(poly):
        for (v, sens) in ((vf, 1), (vb, -1)):
            tri = [v[i], v[j], v[k]] if sens > 0 else [v[k], v[j], v[i]]
            try:
                bm.faces.new(tri)
            except ValueError:
                pass
    for i in range(n):
        j = (i + 1) % n
        try:
            bm.faces.new([vf[j], vf[i], vb[i], vb[j]])
        except ValueError:
            pass


def cercle_uz(cu, cz, r, n=48, a0=0.0):
    return [(cu + r * math.cos(a0 + TAU * k / n), cz + r * math.sin(a0 + TAU * k / n)) for k in range(n)]


def bm_anneau_uz(bm, pan, cu, cz, r0, r1, w0, w1, n=96, z_min=None):
    """anneau plat dans le plan du pan (face vers la place), de r0 à r1 ; on saute les tranches sous z_min"""
    pts = [(math.cos(TAU * k / n), math.sin(TAU * k / n)) for k in range(n)]
    for k in range(n):
        (c0, s0), (c1, s1) = pts[k], pts[(k + 1) % n]
        if z_min is not None and cz + r1 * max(s0, s1) < z_min:
            continue
        q = [(cu + r0 * c0, cz + r0 * s0), (cu + r1 * c0, cz + r1 * s0), (cu + r1 * c1, cz + r1 * s1),
             (cu + r0 * c1, cz + r0 * s1)]
        bm_prisme_uz(bm, pan, q, w0, w1)


def forme_trouee(u0, u1, zb, zt, cu, cz, r, n=72):
    """rectangle (u0..u1, zb..zt) moins un disque (cu, cz, r) qui mord le bord bas : contour simple (concave)"""
    a_b = math.asin(max(-1.0, min(1.0, (zb - cz) / r)))
    arc = [(cu + r * math.cos(a), cz + r * math.sin(a))
           for a in [math.pi - a_b - (math.pi - 2 * a_b) * k / n for k in range(n + 1)]]
    return [(u0, zb)] + arc + [(u1, zb), (u1, zt), (u0, zt)]


def disque_sol(bm, cx, cy, r, z0, z1, n=48):
    bm_revol(bm, cx, cy, [(0, z0), (r, z0), (r, z1), (0, z1)], n=n)


# --- marqueurs, collisions, panneaux ---
def marqueur(nom, pos, regard=None, taille=(1.0, 1.0, 1.0), rotY=None, haut=None, **attrs):
    assert not any(m["nom"] == nom for m in MARQUEURS), "marqueur en double : " + nom
    MARQUEURS.append({"nom": nom, "pos": tuple(float(v) for v in pos),
                      "regard": None if regard is None else tuple(float(v) for v in regard),
                      "taille": tuple(float(v) for v in taille), "rotY": rotY,
                      "haut": None if haut is None else tuple(float(v) for v in haut), "attrs": attrs})


def vers_roblox(x, y, z):
    return [round(x, 3) + 0.0, round(z, 3) + 0.0, round(-y, 3) + 0.0]


def regard_roblox(r):
    if len(r) == 2:
        return [round(r[0], 4) + 0.0, 0.0, round(-r[1], 4) + 0.0]
    return [round(r[0], 4) + 0.0, round(r[2], 4) + 0.0, round(-r[1], 4) + 0.0]


def decouper(x0, x1, y0, y1, z0, z1, trous):
    """boîte moins des boîtes -> boîtes (fusion gloutonne) ; repris de la v4"""
    if not trous:
        return [(x0, x1, y0, y1, z0, z1)]
    bornes = lambda i, lo, hi: sorted({lo, hi, *[min(max(t[i], lo), hi) for t in trous],
                                       *[min(max(t[i + 1], lo), hi) for t in trous]})
    xs, ys, zs = bornes(0, x0, x1), bornes(2, y0, y1), bornes(4, z0, z1)
    cellules = []
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            for k in range(len(zs) - 1):
                cx, cy, cz = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2, (zs[k] + zs[k + 1]) / 2
                if not any(t[0] < cx < t[1] and t[2] < cy < t[3] and t[4] < cz < t[5] for t in trous):
                    cellules.append([xs[i], xs[i + 1], ys[j], ys[j + 1], zs[k], zs[k + 1]])
    for axe in (4, 0, 2):
        change = True
        while change:
            change = False
            for a in cellules:
                for b in cellules:
                    if a is b:
                        continue
                    autres = [i for i in (0, 2, 4) if i != axe]
                    if all(a[i] == b[i] and a[i + 1] == b[i + 1] for i in autres) and a[axe + 1] == b[axe]:
                        a[axe + 1] = b[axe + 1]
                        cellules.remove(b)
                        change = True
                        break
                if change:
                    break
    return [tuple(c) for c in cellules if all(c[k + 1] - c[k] > 1e-6 for k in (0, 2, 4))]


def r3(v):
    return round(v, 3) + 0.0


def col_pan(pan, u0, u1, w0, w1, z0, z1, fam, zone, trous=()):
    """boîte(s) de collision dans le repère du pan (X = le long du pan, Z = vers la place) ; trous = (u0,u1,w0,w1,z0,z1)"""
    for (a0, a1, b0, b1, c0, c1) in decouper(u0, u1, w0, w1, z0, z1, list(trous)):
        c = pan.p((a0 + a1) / 2, (b0 + b1) / 2, (c0 + c1) / 2)
        COLS.append({"t": "box", "c": vers_roblox(*c), "s": [r3(a1 - a0), r3(c1 - c0), r3(b1 - b0)],
                     "r": [0, r3(pan.rot()), 0], "fam": fam, "zone": zone})


def col_boite(x0, x1, y0, y1, z0, z1, fam, zone):
    COLS.append({"t": "box", "c": vers_roblox((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                 "s": [r3(x1 - x0), r3(z1 - z0), r3(y1 - y0)], "r": [0, 0, 0], "fam": fam, "zone": zone})


def col_cyl(x, y, r, z0, z1, fam, zone):
    h = z1 - z0
    COLS.append({"t": "cyl", "c": vers_roblox(x, y, (z0 + z1) / 2), "s": [r3(h), r3(2 * r), r3(2 * r)],
                 "r": [0, 0, 90], "h": r3(h), "d": r3(2 * r), "fam": fam, "zone": zone})


def col_coin(cx, cy, cz, large, haut, long_, dx, dy, fam, zone):
    """rampe (WedgePart) : côté HAUT vers (dx, dy) (Blender) ; WedgePart : le haut est vers son +Z local"""
    a = math.degrees(math.atan2(dx, -dy))
    COLS.append({"t": "wedge", "c": vers_roblox(cx, cy, cz), "s": [r3(large), r3(haut), r3(long_)],
                 "r": [0, r3(a), 0], "fam": fam, "zone": zone})


def panneau(nom, pan, u, z, larg, haut, w_face, texte, couleur_repere=None, genre="enseigne", taille_txt=None,
            attrs=None):
    """surface où le CODE dessine (SurfaceGui sur la Part-marqueur du même nom, posée 0,05 devant la surface
    visible) ; ici on ne pose que l'emplacement (la géométrie est faite par l'appelant)"""
    N = (pan.interieur[0], pan.interieur[1], 0.0)
    PANNEAUX[nom] = {"surface": pan.p(u, w_face, z), "larg": larg, "haut": haut, "normale": N,
                     "droite": (pan.U[0], pan.U[1], 0.0), "haut_v": (0.0, 0.0, 1.0), "texte": texte,
                     "couleur_repere": couleur_repere, "genre": genre, "attrs": dict(attrs or {})}
    if texte:
        TEXTES.append((nom, texte, pan.p(u, w_face + 0.02, z), (pan.U[0], pan.U[1], 0.0), (0.0, 0.0, 1.0),
                       taille_txt or haut * 0.5, (240, 240, 246) if genre != "enseigne" else LETTRES))


def enseigne(nom, pan, u, z, larg, haut, w_mur, texte, halo_rgb, sect, halo_cle=None, couche=0):
    """ENSEIGNE RÉTROÉCLAIRÉE : plaque graphite décollée (de w_mur + 0,25 à w_mur + 0,6), filet champagne sur la
    tranche, halo de lumière derrière (déborde de 0,3 tout autour) ; le texte = le code, sur Enseigne_<nom>"""
    g = seau("graphite", sect)
    c = seau("champagne", sect)
    h = seau_neon(halo_cle, halo_rgb, None, 3.0, secteur=sect) if halo_cle else seau_led(sect)
    u0, u1, z0, z1 = u - larg / 2, u + larg / 2, z - haut / 2, z + haut / 2
    boite(g, pan, u0, u1, w_mur + 0.25, w_mur + 0.6, z0, z1)
    for (a0, a1, b0, b1) in soustraire((u0 - 0.1, u1 + 0.1, z0 - 0.1, z1 + 0.1), [(u0, u1, z0, z1)]):
        boite(c, pan, a0, a1, w_mur + 0.22, w_mur + 0.64, b0, b1)
    hw = 0.02 + 0.08 * couche            # 2 enseignes voisines : halos à 2 profondeurs (pas de faces confondues)
    boite(h, pan, u0 + 0.4, u1 - 0.4, w_mur + hw, w_mur + hw + 0.06, z0 + 0.3, z1 - 0.3)
    for (a0, a1, b0, b1) in soustraire((u0 - 0.45, u1 + 0.45, z0 - 0.42, z1 + 0.42), [(u0 + 0.4, u1 - 0.4, z0 + 0.3,
                                                                                       z1 - 0.3)]):
        boite(h, pan, a0, a1, w_mur + hw, w_mur + hw + 0.06, b0, b1)
    # 4 entretoises graphite (la plaque tient au mur)
    for (su, sz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        uu, zz = u + su * (larg / 2 - 1.0), z + sz * (haut / 2 - 0.5)
        boite(g, pan, uu - 0.15, uu + 0.15, w_mur, w_mur + 0.25, zz - 0.15, zz + 0.15)
    panneau(nom, pan, u, z, larg, haut, w_mur + 0.6, texte, taille_txt=haut * 0.6)


def ecran(nom, pan, u, z, larg, haut, w_mur, texte, rgb, cle, sect, cadre=0.35, genre="ecran", attrs=None):
    """ÉCRAN / TABLEAU : cadre graphite, filet lumineux de la couleur du stand, surface sombre (le code dessine)"""
    g = seau("graphite", sect)
    e = seau("ecran", sect)
    f = seau_neon(cle, rgb, None, 3.0, secteur=sect) if cle else seau_led(sect)
    u0, u1, z0, z1 = u - larg / 2, u + larg / 2, z - haut / 2, z + haut / 2
    for (a0, a1, b0, b1) in soustraire((u0 - cadre, u1 + cadre, z0 - cadre, z1 + cadre), [(u0, u1, z0, z1)]):
        boite(g, pan, a0, a1, w_mur, w_mur + 0.55, b0, b1)
    for (a0, a1, b0, b1) in soustraire((u0 - 0.1, u1 + 0.1, z0 - 0.1, z1 + 0.1), [(u0, u1, z0, z1)]):
        boite(f, pan, a0, a1, w_mur + 0.4, w_mur + 0.6, b0, b1)
    boite(e, pan, u0, u1, w_mur, w_mur + 0.45, z0, z1)
    panneau(nom, pan, u, z, larg, haut, w_mur + 0.45, texte, rgb, genre=genre, taille_txt=min(haut * 0.16, 1.3),
            attrs=attrs)


def applique(pan, u, z, sect, w=0.0):
    """applique murale : platine champagne + diffuseur givré lumineux (sans collision)"""
    c = seau("champagne", sect)
    gv = seau("givre", sect)
    boite(c, pan, u - 0.22, u + 0.22, w, w + 0.12, z - 1.6, z + 1.6)
    boite(c, pan, u - 0.08, u + 0.08, w + 0.12, w + 0.5, z - 0.1, z + 0.1)
    P = pan.p(u, w + 0.55, 0.0)
    bm_revol(gv, P[0], P[1], [(0, z - 1.2), (0.28, z - 1.2), (0.3, z - 1.0), (0.3, z + 1.0), (0.28, z + 1.2),
                              (0, z + 1.2)], n=16)
    bm_revol(c, P[0], P[1], [(0, z - 1.32), (0.34, z - 1.32), (0.34, z - 1.2), (0, z - 1.2)], n=16)
    bm_revol(c, P[0], P[1], [(0, z + 1.2), (0.34, z + 1.2), (0.34, z + 1.32), (0, z + 1.32)], n=16)


def banquette(pan, u0, u1, w0, w1, sect, zone):
    """banquette d'hiver : assise en chêne (dessus 1,5) sur un socle graphite en retrait, filet chaud dessous"""
    b = seau("bois", sect)
    g = seau("graphite", sect)
    l = seau_led(sect)
    boite(b, pan, u0, u1, w0, w1, 1.12, 1.5)
    boite(g, pan, u0 + 0.5, u1 - 0.5, w0 + 0.35, w1 - 0.35, -0.2, 1.12)
    boite(l, pan, u0 + 0.6, u1 - 0.6, w0 + 0.3, w0 + 0.36, 0.05, 0.12)
    boite(l, pan, u0 + 0.6, u1 - 0.6, w1 - 0.36, w1 - 0.3, 0.05, 0.12)
    col_pan(pan, u0, u1, w0, w1, 0.0, 1.5, "bois", zone)


def jardiniere(pan, u, w, sect, zone, graine=0, L=2.8, P=1.6):
    """jardinière basse (dessus 1,6, collision) + 3 petits conifères d'hiver (sans collision) et un liseré champagne"""
    g = seau("graphite", sect)
    c = seau("champagne", sect)
    v = seau("vegetal", sect)
    gi = seau("givre", sect)
    boite(g, pan, u - L / 2, u + L / 2, w - P / 2, w + P / 2, -0.2, 1.5)
    for (a0, a1, b0, b1) in soustraire((u - L / 2, u + L / 2, w - P / 2, w + P / 2),
                                       [(u - L / 2 + 0.12, u + L / 2 - 0.12, w - P / 2 + 0.12, w + P / 2 - 0.12)]):
        boite(c, pan, a0, a1, b0, b1, 1.5, 1.6)
    rnd = random.Random(graine)
    for k, du in enumerate((-0.75, 0.05, 0.8)):
        h = (3.4, 4.6, 3.0)[k] + rnd.uniform(-0.3, 0.3)
        P0 = pan.p(u + du, w + rnd.uniform(-0.2, 0.2), 0.0)
        r = 0.55 + 0.1 * (h - 3)
        bm_revol(v, P0[0], P0[1], [(0, 1.45), (r, 1.45), (r * 0.62, 1.45 + h * 0.45), (r * 0.78, 1.45 + h * 0.45),
                                   (0.0, 1.45 + h)], n=10)
        bm_revol(gi, P0[0], P0[1], [(0, 1.45 + h * 0.8), (r * 0.24, 1.45 + h * 0.8), (0.0, 1.45 + h + 0.05)], n=10)
    col_pan(pan, u - L / 2, u + L / 2, w - P / 2, w + P / 2, 0.0, 1.6, "graphite", zone)


# =========================================================================================================
# LES MURS : rythme commun (PLAN §3) + configuration par pan (portails, niches, lattes, trous de frise)
# =========================================================================================================
Z_PLINTHE, Z_LISERE0, Z_LISERE1, Z_GORGE, Z_GORGE1 = 0.6, 12.6, 12.9, 18.8, 19.25
Z_RUBAN = 12.45
CFG = {nom: {"bois": [], "portail": None, "niches": [], "trous_frise": []} for nom in PAN}


def niches_pieces(nom):
    """niches demandées par les pièces des autres (clé `niche` de leur JSON) ; valeurs de repli = leurs scripts"""
    repli = {"Boutique": {"u0": -11.041, "u1": 8.359, "z0": 0.0, "z1": 13.3, "prof": 7.0},
             "Podium": {"u0": -8.176, "u1": 6.424, "z0": 0.0, "z1": 17.9, "prof": 3.2}}
    fichiers = {"Boutique": "v5_boutique/boutique_donnees.json", "Podium": "v5_podium/podium_donnees.json",
                "Fontaine": "v5_fontaine/fontaine_donnees.json"}
    n = None
    if nom in fichiers:
        p = os.path.join(LOBBY, fichiers[nom])
        try:
            d = json.load(open(p, encoding="utf-8"))
            n = d.get("niche") or (d.get("pan") or {}).get("niche")
        except Exception:
            n = None
        if n is None:
            n = repli.get(nom)
    if not n:
        return []
    return [{"u0": float(n["u0"]), "u1": float(n["u1"]), "z0": min(float(n["z0"]), -1.0), "z1": float(n["z1"]),
             "prof": float(n["prof"]), "cle": "piece", "col": True}]


def murs(sect):
    for nom in [n for n in PAN if SECTEUR_PAN[n] == sect]:
        pan, cfg = PAN[nom], CFG[nom]
        uL, uR = pan.uL, pan.uR
        niches = cfg["niches"] + niches_pieces(nom)
        Rn = [(n["u0"], n["u1"], n["z0"], n["z1"]) for n in niches]
        port = [(cfg["portail"][0], cfg["portail"][1], -5.0, 50.0)] if cfg["portail"] else []
        tf = cfg["trous_frise"]
        bois = [(a, b, -5.0, 50.0) for (a, b) in cfg["bois"]]
        # cœur du mur (couleur des joints) ; le fond des niches reste fermé
        j = seau("joint", sect)
        boites_sauf(j, pan, (uL - 1.0, uR + 1.0, -1.0, H_MUR), Rn, -EP, -0.3)
        for n in niches:
            boite(j, pan, n["u0"], n["u1"], -EP, -n["prof"], n["z0"], n["z1"])
        # plinthe graphite en retrait + filet de lumière au sol (interrompus par les niches au sol et les portails)
        g = seau("graphite", sect)
        l = seau_led(sect)
        bas = [(n["u0"], n["u1"], -5.0, 50.0) for n in niches if n["z0"] < Z_PLINTHE] + port
        boites_sauf(g, pan, (uL, uR, -1.0, Z_PLINTHE), bas, -0.5, -0.25)
        for (a0, a1, b0, b1) in soustraire((uL + 0.05, uR - 0.05, Z_PLINTHE - 0.07, Z_PLINTHE), bas):
            boite(l, pan, a0, a1, -0.24, -0.1, b0, b1)
        # panneaux ivoire : bas (modules de ~4) et frise (modules de ~8), haut lisse au-dessus de la gorge
        iv = seau("ivoire", sect)
        n4 = max(1, round((uR - uL) / 4.0))
        pas = (uR - uL) / n4
        for k in range(n4):
            boites_sauf(iv, pan, (uL + pas * k + 0.06, uL + pas * (k + 1) - 0.06, Z_PLINTHE, Z_RUBAN),
                        Rn + port + bois, -0.35, 0.0)
        n8 = max(1, round((uR - uL) / 8.0))
        pas = (uR - uL) / n8
        for k in range(n8):
            boites_sauf(iv, pan, (uL + pas * k + 0.06, uL + pas * (k + 1) - 0.06, Z_LISERE1, Z_GORGE),
                        Rn + port + tf, -0.35, 0.0)
        boites_sauf(iv, pan, (uL, uR, Z_GORGE1, H_MUR), Rn + port + tf, -0.35, 0.0)
        # ruban de lumière chaude sous le liseré, liseré champagne, gorge lumineuse
        boites_sauf(l, pan, (uL + 0.05, uR - 0.05, Z_RUBAN, Z_LISERE0), Rn + port + tf, -0.32, -0.2)
        boites_sauf(seau("champagne", sect), pan, (uL, uR, Z_LISERE0, Z_LISERE1), Rn + port + tf, -0.35, 0.06)
        boites_sauf(iv, pan, (uL, uR, Z_RUBAN, Z_LISERE0), Rn + port + tf, -0.35, -0.32)
        for (a0, a1, b0, b1) in soustraire((uL, uR, Z_GORGE, Z_GORGE1), Rn + port + tf):
            boite(g, pan, a0, a1, -0.35, 0.55, Z_GORGE, Z_GORGE1)
            boite(g, pan, a0, a1, 0.43, 0.55, Z_GORGE1, Z_GORGE1 + 0.22)
            boite(l, pan, a0 + 0.05, a1 - 0.05, 0.05, 0.38, Z_GORGE1, Z_GORGE1 + 0.07)
        # lattes de chêne (fond graphite, lattes verticales, tranches champagne), interrompues par les niches
        b = seau("bois", sect)
        c = seau("champagne", sect)
        for (u0, u1) in cfg["bois"]:
            boites_sauf(g, pan, (u0, u1, Z_PLINTHE, Z_RUBAN), Rn, -0.42, -0.3)
            u = u0 + 0.12
            while u + 0.34 <= u1 - 0.1:
                boites_sauf(b, pan, (u, u + 0.34, Z_PLINTHE + 0.05, Z_RUBAN - 0.05), Rn, -0.32, -0.02)
                u += 0.62
            for uu in (u0, u1 - 0.12):
                boites_sauf(c, pan, (uu, uu + 0.12, Z_PLINTHE, Z_RUBAN), Rn, -0.36, 0.04)
        # collision : boîte pleine du pan (w -8..0, z -2..20), prolongée de 0,6 dans les coins ; niches creusées
        trous = [(n["u0"], n["u1"], -n["prof"], 0.5, n["z0"] - 1.0, n["z1"]) for n in niches if n.get("col", True)]
        col_pan(pan, uL - 0.6, uR + 0.6, -EP, 0.0, -2.0, H_MUR, "mur", "Enceinte", trous)


def pilastres(sect):
    """à chaque coin : pilastre graphite (1,3 de large, saillie 0,3) + filet de lumière chaude vertical"""
    g = seau("graphite", sect)
    l = seau_led(sect)
    for i in range(len(PANS)):
        if SECTEUR_PAN[PANS[i][2]] != sect:
            continue
        cx, cy = COINS[i]
        n1, n2 = compas(PANS[i][0]), compas(PANS[(i + 1) % len(PANS)][0])
        bx, by = -(n1[0] + n2[0]), -(n1[1] + n2[1])
        L = math.hypot(bx, by)
        bx, by = bx / L, by / L
        tx, ty = by, -bx

        def P(t, w, z):
            return (cx + t * tx + w * bx, cy + t * ty + w * by, z)
        for (bmx, t0, t1, w0, w1, z0, z1) in ((g, -0.65, 0.65, -0.6, 0.3, -1.0, Z_GORGE),
                                               (l, -0.09, 0.09, 0.25, 0.34, Z_PLINTHE + 0.3, Z_GORGE - 0.3)):
            v = [bmx.verts.new(P(t, w, z)) for z in (z0, z1) for w in (w0, w1) for t in (t0, t1)]
            for f in [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]:
                bmx.faces.new([v[k] for k in f])


# =========================================================================================================
# NORD : PORTAIL PLAY (panneau-portail graphite pleine hauteur, diaphragme v4) et PORTAIL RANKED (grille)
# =========================================================================================================
PJ = PAN["Jouer"]
ZC_J, RO_J = 4.6, 7.2
U_PJ, W_PJ = 16.0, 1.4               # panneau-portail : u -16..16, face avant à w = 1,4 (lames toujours cachées dedans)
PROF_P, LP_COL = 6.0, 5.4
CFG["Jouer"]["portail"] = (-U_PJ - 0.05, U_PJ + 0.05)
CFG["Jouer"]["niches"] = [{"u0": -7.6, "u1": 7.6, "z0": -1.0, "z1": 12.0, "prof": PROF_P, "cle": "passage", "col": True}]
CFG["Jouer"]["bois"] = [(PJ.uL + 0.75, -U_PJ - 0.35), (U_PJ + 0.35, PJ.uR - 0.75)]
# diaphragme v4 (mêmes lames, mêmes pivots, même course)
IRIS_TORSION, IRIS_RC = 35.0, 7.45
IRIS_RP, IRIS_PANG, IRIS_ANGLE = 11.8, 85.0, 50.0
IRIS_COUCHES = {1: (0.50, 0.80), 0: (0.12, 0.42)}
IRIS_FAM = {1: "champagne", 0: "ivoire"}
IRIS_DUREE = 0.9
IRIS_NERVURE = {1: 0.13, 0: 0.06}
IRIS = []


def iris_corps(i, n=28):
    a0, a1 = math.radians(60.0 * i), math.radians(60.0 * i + 60.0)
    tw = math.radians(IRIS_TORSION)
    t_ = [k / (n - 1) for k in range(n)]
    c0 = [(IRIS_RC * t * math.cos(a0 + tw * t), IRIS_RC * t * math.sin(a0 + tw * t)) for t in t_]
    c1 = [(IRIS_RC * t * math.cos(a1 + tw * t), IRIS_RC * t * math.sin(a1 + tw * t)) for t in t_]
    arc = [(IRIS_RC * math.cos(a0 + tw + (a1 - a0) * k / 13), IRIS_RC * math.sin(a0 + tw + (a1 - a0) * k / 13))
           for k in range(1, 13)]
    return c0 + arc + c1[::-1][:-1]


def enveloppe(pts):
    P = sorted(set((round(x, 6), round(y, 6)) for (x, y) in pts))
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def iris_pivot(i):
    a = math.radians(IRIS_PANG + 60.0 * i)
    return (IRIS_RP * math.cos(a), IRIS_RP * math.sin(a))


def iris_patte(i):
    pu, pv = iris_pivot(i)
    pts = [(7.3 * math.cos(math.radians(IRIS_PANG + 60.0 * i + s)), 7.3 * math.sin(math.radians(IRIS_PANG + 60.0 * i + s)))
           for s in (-9.0, 9.0)]
    pts += [(pu + 1.0 * math.cos(TAU * k / 16), pv + 1.0 * math.sin(TAU * k / 16)) for k in range(16)]
    return enveloppe(pts)


def iris_nervure(i, larg=0.42, n=18):
    a1, tw = math.radians(60.0 * i + 60.0), math.radians(IRIS_TORSION)
    ts = [0.2 + 0.76 * k / (n - 1) for k in range(n)]
    ext = [(IRIS_RC * t * math.cos(a1 + tw * t), IRIS_RC * t * math.sin(a1 + tw * t)) for t in ts]
    inn = [(IRIS_RC * t * math.cos(a1 + tw * t - larg / (IRIS_RC * t)),
            IRIS_RC * t * math.sin(a1 + tw * t - larg / (IRIS_RC * t))) for t in ts]
    ext = [(p[0] + (q[0] - p[0]) * 0.22, p[1] + (q[1] - p[1]) * 0.22) for p, q in zip(ext, inn)]
    return ext + inn[::-1]


def portail_jouer():
    sect = "Nord"
    g = seau("graphite", sect)
    c = seau("champagne", sect)
    l = seau_led(sect)
    vert = seau_neon("Jouer", STANDS["Jouer"], None, 3.0, secteur="Nord")
    # le panneau-portail (graphite), troué du rond r 7,2 ; liseré champagne sur ses 3 côtés ; filets de lumière
    # chaude sur le mur le long de ses côtés (il se détache du mur)
    bm_prisme_uz(g, PJ, forme_trouee(-U_PJ, U_PJ, -0.5, H_MUR, 0.0, ZC_J, RO_J, n=96), -0.3, W_PJ)
    for (a0, a1, b0, b1) in ((-U_PJ, -U_PJ + 0.22, 0.0, H_MUR - 0.01), (U_PJ - 0.22, U_PJ, 0.0, H_MUR - 0.01)):
        boite(c, PJ, a0, a1, W_PJ, W_PJ + 0.05, b0, b1)
    boite(c, PJ, -U_PJ, U_PJ, W_PJ, W_PJ + 0.05, H_MUR - 0.23, H_MUR - 0.01)
    for s in (-1, 1):
        boite(l, PJ, s * U_PJ + (0.02 if s > 0 else -0.14), s * U_PJ + (0.14 if s > 0 else -0.02), 0.02, 0.3,
              Z_PLINTHE, H_MUR - 0.4)
    # anneaux autour de l'ouverture : champagne, VOYANT (pièce que le code colore : rouge fermé / vert ouvert),
    # champagne fin
    bm_anneau_uz(c, PJ, 0.0, ZC_J, RO_J, RO_J + 0.45, W_PJ - 0.05, W_PJ + 0.22, n=128, z_min=-0.2)
    voy = seau_special("Portail_Jouer_Voyant", "neon_voyant", "Portail", VOYANT["ferme"], 4.0)
    NEONS["neon_voyant"] = VOYANT["ferme"]
    bm_anneau_uz(voy, PJ, 0.0, ZC_J, RO_J + 0.5, RO_J + 0.8, W_PJ - 0.05, W_PJ + 0.12, n=128, z_min=-0.2)
    bm_anneau_uz(c, PJ, 0.0, ZC_J, RO_J + 0.85, RO_J + 1.05, W_PJ - 0.05, W_PJ + 0.1, n=128, z_min=-0.2)
    # le passage derrière (niche du mur) : doublure graphite, fond lumineux vert (vu à travers le vortex)
    boite(g, PJ, -7.6, -7.3, -PROF_P, 0.0, -0.2, 12.0)
    boite(g, PJ, 7.3, 7.6, -PROF_P, 0.0, -0.2, 12.0)
    boite(g, PJ, -7.6, 7.6, -PROF_P, 0.0, 11.7, 12.0)
    boite(vert, PJ, -7.3, 7.3, -PROF_P + 0.02, -PROF_P + 0.12, 0.0, 11.7)
    # écran d'état du portail (à droite de l'anneau, à hauteur d'yeux) et emblème « barillet » (à gauche)
    ecran("Portail_Jouer_Ecran", PJ, 12.2, 4.9, 6.4, 3.6, W_PJ, "MATCH LIVE - JUMP IN!", STANDS["Jouer"], "Jouer",
          sect, cadre=0.25)
    em = (-12.2, 4.9)
    bm_prisme_uz(c, PJ, cercle_uz(em[0], em[1], 2.3, 48), W_PJ - 0.05, W_PJ + 0.16)
    bm_prisme_uz(g, PJ, cercle_uz(em[0], em[1], 0.55, 24), W_PJ + 0.1, W_PJ + 0.3)
    for k in range(6):
        a = math.radians(90 + 60 * k)
        bm_prisme_uz(l, PJ, cercle_uz(em[0] + 1.35 * math.cos(a), em[1] + 1.35 * math.sin(a), 0.42, 20),
                     W_PJ + 0.1, W_PJ + 0.19)
    # enseignes sur le panneau : PLAY (halo vert) et le TITRE (halo chaud)
    enseigne("Enseigne_Jouer", PJ, 0.0, 14.45, 18.0, 3.2, W_PJ, "PLAY", STANDS["Jouer"], sect, "Jouer")
    enseigne("Enseigne_Titre", PJ, 0.0, 18.0, 30.0, 2.8, W_PJ, "SIXSHOT REVOLVERS", None, sect, couche=1)
    # au sol : 2 filets verts de la place jusqu'au portail + seuil champagne
    for s in (-1, 1):
        bm_ligne_sol(vert, (s * 4.8, 19.4), (s * 4.8, PJ.d - W_PJ - 0.6), 0.09, -0.05, 0.004)
    boite(c, PJ, -6.0, 6.0, W_PJ + 0.1, W_PJ + 0.4, -0.05, 0.004)
    for s in (-1, 1):
        jardiniere(PJ, s * 19.6, 2.3, sect, "Jouer", graine=11 + s)
    # collisions : le panneau (troué du passage), les côtés du passage
    col_pan(PJ, -U_PJ, U_PJ, -0.3, W_PJ, 0.0, H_MUR, "graphite", "Jouer",
            [(-LP_COL, LP_COL, -1.0, W_PJ + 1.0, -1.0, 11.0)])
    for s in (-1, 1):
        col_pan(PJ, min(s * LP_COL, s * 7.7), max(s * LP_COL, s * 7.7), -PROF_P - 0.2, -0.3, 0.0, 12.0, "graphite",
                "Jouer")
    # marqueurs (mêmes noms et rôles qu'en v4)
    marqueur("Marqueur_Zone_Jouer", PJ.p(0.0, 7.2, 0.0), PJ.n)
    marqueur("Portail_Jouer", PJ.p(0.0, 3.0, 4.0), PJ.n, taille=(2 * LP_COL - 0.4, 8.0, 3.0))
    marqueur("Portail_Jouer_Vortex", PJ.p(0.0, -0.25, ZC_J), PJ.interieur, taille=(2 * RO_J + 0.2, 2 * RO_J + 0.2, 0.2),
             Rayon=RO_J, SousLeSol=round(RO_J - ZC_J, 2))
    marqueur("Portail_Jouer_Barriere", PJ.p(0.0, (0.12 + 0.82) / 2, 11.3 / 2), PJ.interieur,
             taille=(2 * LP_COL + 0.2, 11.3, 0.7))
    marqueur("Lumiere_Portail_Jouer", PJ.p(0.0, 2.6, ZC_J + 1.0), PJ.interieur, Portee=16)


def lames():
    """les 6 lames du diaphragme (pièces spéciales Portail_Jouer_Lame_1..6) + leurs pivots"""
    del IRIS[:]
    for i in range(6):
        k = i + 1
        nom = "Portail_Jouer_Lame_%d" % k
        w0, w1 = IRIS_COUCHES[k % 2]
        b = seau_special(nom, IRIS_FAM[k % 2], "Portail")
        for (loop, a, bb) in ((iris_corps(i), w0, w1), (iris_nervure(i), w1 - 0.02, w1 + IRIS_NERVURE[k % 2]),
                              (iris_patte(i), w0 + 0.03, w1 - 0.03)):
            bm_prisme_uz(b, PJ, [(u, ZC_J + v) for (u, v) in loop], a, bb)
        IRIS.append((nom, iris_pivot(i), (w0 + w1) / 2))
    W_PIV = PJ.interieur + (0.0,)
    for k, (nom, (pu, pv), wm) in enumerate(IRIS, 1):
        L = math.hypot(pu, pv)
        vers_centre = (-pu / L * PJ.U[0], -pu / L * PJ.U[1], -pv / L)
        marqueur("Marqueur_Pivot_Lame_%d" % k, PJ.p(pu, wm, ZC_J + pv), vers_centre, taille=(0.4, 0.4, 0.4),
                 haut=W_PIV, Lame=nom, OuvertureAxe=(0.0, 1.0, 0.0), OuvertureAngle=IRIS_ANGLE,
                 OuvertureDuree=IRIS_DUREE, OuvertureDecalage=0.0)


PC = PAN["Classe"]
UC = PC.u_mil
ZC_C, RO_C, LP_C, PROF_R = 3.4, 5.0, 3.6, 5.0
U_PC, W_PC = 8.0, 1.6
CFG["Classe"]["portail"] = (UC - U_PC - 0.05, UC + U_PC + 0.05)
CFG["Classe"]["niches"] = [{"u0": UC - 5.3, "u1": UC + 5.3, "z0": -1.0, "z1": 8.9, "prof": PROF_R, "cle": "passage",
                            "col": True}]


def portail_classe():
    sect = "Nord"
    g = seau("graphite", sect)
    c = seau("champagne", sect)
    l = seau_led(sect)
    vi = seau_neon("Classe", STANDS["Classe"], None, 3.0, secteur="Nord")
    bm_prisme_uz(g, PC, forme_trouee(UC - U_PC, UC + U_PC, -0.5, H_MUR, UC, ZC_C, RO_C, n=72), -0.3, W_PC)
    for (a0, a1) in ((UC - U_PC, UC - U_PC + 0.2), (UC + U_PC - 0.2, UC + U_PC)):
        boite(c, PC, a0, a1, W_PC, W_PC + 0.05, 0.0, H_MUR - 0.01)
    boite(c, PC, UC - U_PC, UC + U_PC, W_PC, W_PC + 0.05, H_MUR - 0.21, H_MUR - 0.01)
    for s in (-1, 1):
        u = UC + s * U_PC
        boite(l, PC, u + (0.02 if s > 0 else -0.14), u + (0.14 if s > 0 else -0.02), 0.02, 0.3, Z_PLINTHE, H_MUR - 0.4)
    bm_anneau_uz(c, PC, UC, ZC_C, RO_C, RO_C + 0.4, W_PC - 0.05, W_PC + 0.22, n=96, z_min=-0.2)
    bm_anneau_uz(vi, PC, UC, ZC_C, RO_C + 0.45, RO_C + 0.7, W_PC - 0.05, W_PC + 0.12, n=96, z_min=-0.2)
    bm_anneau_uz(c, PC, UC, ZC_C, RO_C + 0.75, RO_C + 0.95, W_PC - 0.05, W_PC + 0.1, n=96, z_min=-0.2)
    # passage (niche) : doublure graphite, fond violet
    boite(g, PC, UC - 5.3, UC - 5.0, -PROF_R, 0.0, -0.2, 8.9)
    boite(g, PC, UC + 5.0, UC + 5.3, -PROF_R, 0.0, -0.2, 8.9)
    boite(g, PC, UC - 5.3, UC + 5.3, -PROF_R, 0.0, 8.6, 8.9)
    boite(vi, PC, UC - 5.0, UC + 5.0, -PROF_R + 0.02, -PROF_R + 0.12, 0.0, 8.6)
    # GRILLE d'or (secteur « Grille » : le code la retire quand le classé ouvre) : 5 barreaux, 2 traverses,
    # voile lumineux violet derrière, cadenas
    gc = seau_special("Champagne_Grille", "champagne", "Grille")
    gn = seau_special("Neon_Grille", "neon_grille", "Grille", STANDS["Grille"], 2.2)
    NEONS["neon_grille"] = STANDS["Grille"]
    for k in range(-2, 3):
        uu = 1.5 * k
        zt = ZC_C + math.sqrt(RO_C ** 2 - uu ** 2) + 0.3
        boite(gc, PC, UC + uu - 0.2, UC + uu + 0.2, 1.0, 1.4, -0.2, zt)
    for zz in (2.6, 5.8):
        demi = math.sqrt(RO_C ** 2 - (zz - ZC_C) ** 2) + 0.2
        boite(gc, PC, UC - demi, UC + demi, 0.95, 1.45, zz - 0.22, zz + 0.22)
    bm_anneau_uz(gn, PC, UC, ZC_C, 0.0001, RO_C + 0.1, 0.15, 0.3, n=64, z_min=-0.2)
    boite(gc, PC, UC - 1.1, UC + 1.1, 1.45, 2.1, 3.3, 5.1)
    bm_anneau_uz(gc, PC, UC, 5.1, 0.55, 0.9, 1.65, 1.9, n=24, z_min=5.05)
    # enseigne RANKED (en linteau sur le panneau) et écran (haut du panneau)
    enseigne("Enseigne_Classe", PC, UC, 11.0, 14.0, 3.2, W_PC, "RANKED", STANDS["Classe"], sect, "Classe")
    ecran("Ecran_Classe", PC, UC, 15.95, 10.4, 5.85, W_PC, "RANKED\nOPENS IN 10 DAYS", STANDS["Classe"], "Classe", sect)
    # flancs du pan : appliques
    for u in ((PC.uL + UC - U_PC) / 2, (UC + U_PC + PC.uR) / 2):
        applique(PC, u, 9.4, sect)
    # au sol : filet violet de la place jusqu'à la zone
    zx, zy, _ = PC.p(UC, 6.0)
    L = math.hypot(zx, zy)
    bm_ligne_sol(vi, (zx / L * 19.4, zy / L * 19.4), (zx / L * (L - 1.0), zy / L * (L - 1.0)), 0.09, -0.05, 0.004)
    # collisions : panneau troué, côtés du passage, GRILLE (zone « Grille »)
    col_pan(PC, UC - U_PC, UC + U_PC, -0.3, W_PC, 0.0, H_MUR, "graphite", "Classe",
            [(UC - LP_C, UC + LP_C, -1.0, W_PC + 1.0, -1.0, 8.2)])
    for s in (-1, 1):
        col_pan(PC, min(UC + s * LP_C, UC + s * 5.4), max(UC + s * LP_C, UC + s * 5.4), -PROF_R - 0.2, -0.3, 0.0, 8.9,
                "graphite", "Classe")
    col_pan(PC, UC - LP_C - 0.05, UC + LP_C + 0.05, -0.3, W_PC, 0.0, 8.6, "champagne", "Grille")
    marqueur("Marqueur_Zone_Classe", PC.p(UC, 6.0, 0.0), PC.n)
    marqueur("Portail_Classe", PC.p(UC, -2.2, 4.0), PC.n, taille=(2 * LP_C - 0.2, 8.0, 3.0))
    marqueur("Portail_Classe_Vortex", PC.p(UC, 0.6, ZC_C), PC.interieur, taille=(2 * RO_C + 0.2, 2 * RO_C + 0.2, 0.2),
             Rayon=RO_C, SousLeSol=round(RO_C - ZC_C, 2))


def secteur_nord():
    murs("Nord")
    pilastres("Nord")
    portail_jouer()
    lames()
    portail_classe()


# =========================================================================================================
# EST : BATTLE PASS (tableau, enseigne, écran, socle du Wyrmfire), SHOP (enseigne ; la boutique = BOUTIQUE 3D),
# PODIUM (mur seulement ; le podium = agent PODIUM)
# =========================================================================================================
PP = PAN["Passe"]
CFG["Passe"]["bois"] = [(PP.uL + 0.75, PP.uR - 0.75)]
CFG["Passe"]["trous_frise"] = [(-5.2 - 0.36, 5.2 + 0.36, 12.95 - 0.36, 18.8 + 0.36)]
PB = PAN["Boutique"]
UB = -1.341
PPo = PAN["Podium"]


def rond(nom, cx, cy, regard, menu, rgb, cle, sect, multi=False):
    """ROND au sol (Ø 7,6, lisible par un enfant) : cercle champagne, large anneau lumineux de la couleur du stand
    (CRATES : 5 arcs aux couleurs des caisses), cœur de marbre ; filet de lumière depuis la place"""
    R = 3.8
    c = seau("champagne", sect)
    bm_anneau_sol(c, cx, cy, R - 0.18, R, -0.05, 0.006, n=96)
    bm_anneau_sol(c, cx, cy, R - 1.3, R - 1.15, -0.05, 0.006, n=96)
    disque_sol(seau("marbre", sect), cx, cy, R - 1.3, -0.05, 0.005, n=64)
    if multi:
        for k, cid in enumerate(["Starter", "Outlaw", "Noel", "Bounty", "Vault"]):
            a0, a1 = math.radians(90 + 72 * k + 3), math.radians(90 + 72 * (k + 1) - 3)
            bm = seau_neon(cid, CAISSES[cid], None, 3.0, secteur="Noel" if cid == "Noel" else sect)
            bm_anneau_sol(bm, cx, cy, R - 1.1, R - 0.25, -0.05, 0.006, a0, a1, n=20)
        f = seau_led(sect)
    else:
        f = seau_neon(cle, rgb, None, 3.0, secteur=sect)
        bm_anneau_sol(f, cx, cy, R - 1.1, R - 0.25, -0.05, 0.006, n=96)
    L = math.hypot(cx, cy)
    ux, uy = cx / L, cy / L
    bm_ligne_sol(f, (ux * 19.4, uy * 19.4), (ux * (L - R - 0.6), uy * (L - R - 0.6)), 0.09, -0.05, 0.004)
    marqueur("Rond_" + nom, (cx, cy, -0.1), regard, taille=(2 * R, 0.2, 2 * R), Diametre=2 * R, Zone=nom, Menu=menu)
    marqueur("Marqueur_Zone_" + nom, (cx, cy, 0.0), regard)


def socle(nom, cx, cy, regard, zt, rgb, cle, sect, r=3.45, secteur=None):
    """socle d'une caisse : pied graphite en retrait (filet de lumière de la couleur), fût ivoire à 6 joints (le
    barillet, discret : joints de part et d'autre de la face avant), couronne champagne, plateau givré, filet haut"""
    sx = secteur or sect
    nm = lambda fam: (_seau("%s_%s" % (fam.capitalize(), sx), fam, sx) if secteur else seau(fam, sect))
    g, iv, c, gv = nm("graphite"), nm("ivoire"), nm("champagne"), nm("givre")
    n_ = seau_neon(cle, rgb, None, 5.0, secteur=sx)
    bm_revol(g, cx, cy, [(0, -0.2), (r - 0.35, -0.2), (r - 0.35, 0.32), (0, 0.32)], n=48)
    bm_anneau_sol(n_, cx, cy, r - 0.42, r - 0.3, 0.06, 0.26, n=48)
    zf1 = zt - 0.5
    bm_revol(iv, cx, cy, [(0, 0.32), (r, 0.32), (r, zf1), (0, zf1)], n=64)
    phi = math.atan2(regard[1], regard[0])
    for k in range(6):
        a = phi + math.radians(30 + 60 * k)
        ca, sa = math.cos(a), math.sin(a)
        v = [(cx + rr * ca - ee * sa, cy + rr * sa + ee * ca) for (rr, ee) in ((r - 0.06, -0.05), (r + 0.01, -0.05),
                                                                               (r + 0.01, 0.05), (r - 0.06, 0.05))]
        vb = [g.verts.new((x, y, 0.45)) for (x, y) in v]
        vt = [g.verts.new((x, y, zf1 - 0.12)) for (x, y) in v]
        g.faces.new(vb[::-1])
        g.faces.new(vt)
        for i in range(4):
            j = (i + 1) % 4
            g.faces.new([vb[i], vb[j], vt[j], vt[i]])
    bm_revol(c, cx, cy, [(0, zf1 - 0.02), (r + 0.1, zf1 - 0.02), (r + 0.1, zf1 + 0.22), (0, zf1 + 0.22)], n=64)
    bm_revol(gv, cx, cy, [(0, zf1 + 0.2), (r - 0.15, zf1 + 0.2), (r - 0.15, zt), (0, zt)], n=64)
    bm_anneau_sol(n_, cx, cy, r - 0.32, r - 0.15, zf1 + 0.2, zt + 0.01, n=64)


def secteur_est():
    murs("Est")
    pilastres("Est")
    sect = "Est"
    # BATTLE PASS : tableau des paliers à hauteur d'yeux, enseigne en linteau, écran dans la frise
    ecran("Tableau_Passe", PP, 0.0, 5.2, 15.0, 7.6, 0.0, "BATTLE PASS TIERS", STANDS["Passe"], "Passe", sect,
          genre="tableau")
    enseigne("Enseigne_Passe", PP, 0.0, 11.0, 18.0, 3.0, 0.0, "BATTLE PASS", STANDS["Passe"], sect, "Passe")
    ecran("Ecran_Passe", PP, 0.0, 15.875, 10.4, 5.85, -0.35, "PREMIUM PASS\nWYRMFIRE", STANDS["Passe"], "Passe", sect)
    wx, wy, _ = PP.p(0.0, 8.0)
    socle("Wyrmfire", wx, wy, PP.interieur, 3.2, STANDS["Passe"], "Passe", sect, r=3.2)
    col_cyl(wx, wy, 3.25, 0.0, 6.9, "ivoire", "Passe")
    marqueur("Socle_Wyrmfire", (wx, wy, 5.4), PP.interieur)
    rond("Passe", *PP.p(0.0, 15.6)[:2], PP.n, "passe", STANDS["Passe"], "Passe", sect)
    for s in (-1, 1):
        jardiniere(PP, s * 10.9, 2.0, sect, "Passe", graine=21 + s)
    # SHOP : enseigne au-dessus du portail de la BOUTIQUE 3D (z 15,4 -> 18,4), rond devant (w = 10,5)
    enseigne("Enseigne_Boutique", PB, UB, 16.9, 16.0, 3.0, 0.0, "SHOP", STANDS["Boutique"], sect, "Boutique")
    rond("Boutique", *PB.p(UB, 10.5)[:2], PB.n, "boutique", STANDS["Boutique"], "Boutique", sect)


# =========================================================================================================
# SUD : LEADERBOARDS (5 tableaux sur fonds de chêne, grande enseigne), banquettes ; FONTAINE (mur seulement)
# =========================================================================================================
TABLEAUX = ["Classe", "Kills", "Serie", "Victoires", "SuiteVictoires"]
TITRES = {"Classe": "TOP RANK", "Kills": "TOP KILLS", "Serie": "TOP STREAK", "Victoires": "TOP WINS",
          "SuiteVictoires": "TOP WIN STREAK"}
PS = PAN["T_Serie"]


def secteur_sud():
    murs("Sud")
    pilastres("Sud")
    sect = "Sud"
    b = seau("bois", sect)
    c = seau("champagne", sect)
    g = seau("graphite", sect)
    for nom in TABLEAUX:
        pt = PAN["T_" + nom]
        # fond de chêne (lattes horizontales) cerclé de champagne, puis le tableau (cadre graphite)
        boite(g, pt, -5.1, 5.1, -0.05, 0.12, 0.9, 14.4)
        z = 1.05
        while z + 0.3 <= 14.25:
            boite(b, pt, -4.95, 4.95, 0.1, 0.24, z, z + 0.3)
            z += 0.46
        for (a0, a1, b0, b1) in soustraire((-5.2, 5.2, 0.8, 14.5), [(-5.1, 5.1, 0.9, 14.4)]):
            boite(c, pt, a0, a1, -0.05, 0.28, b0, b1)
        ecran("Tableau_" + nom, pt, 0.0, 7.65, 9.0, 12.2, 0.24, TITRES[nom], (255, 200, 90), None, sect, cadre=0.3,
              genre="tableau")
    # LEADERBOARDS : grande enseigne en bandeau devant les 3 pans du milieu (au-dessus des tableaux)
    enseigne("Enseigne_Classements", PS, 0.0, 16.6, 26.0, 3.4, 2.0, "LEADERBOARDS", None, sect)
    for s in (-1, 1):
        boite(g, PS, s * 7.0 - 0.18, s * 7.0 + 0.18, 0.05, 2.3, 16.2, 17.0)
    marqueur("Marqueur_Zone_Classements", PS.p(0.0, 9.0, 0.0), PS.n)
    zx, zy, _ = PS.p(0.0, 9.0)
    L = math.hypot(zx, zy)
    bm_ligne_sol(c, (zx / L * 19.4, zy / L * 19.4), (zx / L * (L - 1.2), zy / L * (L - 1.2)), 0.1, -0.05, 0.005)
    for nom in ("T_Kills", "T_Victoires"):
        banquette(PAN[nom], -4.0, 4.0, 5.0, 7.2, sect, "Classements")


# =========================================================================================================
# OUEST : INVENTAIRE (vitrine fermée par une vitre, 3 présentoirs dedans), niches rétroéclairées, CRATES (5 socles,
# 3 vitrines des caisses de décor, enseigne, écran de Noël)
# =========================================================================================================
PI = PAN["Inventaire"]
UI, LI, HI, PROF_I = -2.6, 7.5, 10.4, 7.2
CFG["Inventaire"]["niches"] = [
    {"u0": UI - LI, "u1": UI + LI, "z0": -1.0, "z1": HI, "prof": PROF_I, "cle": "alcove", "col": True},
    {"u0": 7.2, "u1": 9.8, "z0": 2.8, "z1": 9.6, "prof": 1.4, "cle": "deco", "col": False},
    {"u0": 11.0, "u1": 13.6, "z0": 2.8, "z1": 9.6, "prof": 1.4, "cle": "deco", "col": False}]
PRES = {"Arme": (UI, -4.0, 5.9), "Couteau": (UI - 5.1, -2.9, 5.6), "Collection": (UI + 5.1, -2.9, 5.6)}
PCO, PCN = PAN["Caisses_O"], PAN["Caisses_N"]
VITRINES = [(PCO, -9.6, -4.4, ("Starter", "Outlaw")), (PCO, -3.2, 2.0, ("Bounty", "Vault")),
            (PCN, 6.6, 11.8, ("Outlaw", "Starter"))]
Z_VIT0, Z_VIT1, PROF_V = 0.9, 7.7, 4.4
for (_p, _a, _b, _t) in VITRINES:
    CFG[_p.nom]["niches"].append({"u0": _a, "u1": _b, "z0": Z_VIT0, "z1": Z_VIT1, "prof": PROF_V, "cle": "vitrine",
                                  "col": True})
CFG["Caisses_N"]["bois"] = [(-2.6, PCN.uR - 0.75)]
CFG["Caisses_N"]["trous_frise"] = [(6.5 - 5.2 - 0.36, 6.5 + 5.2 + 0.36, 12.95 - 0.36, 18.8 + 0.36)]
B0, R_SOC, R_NOEL = 302.0, 38.5, 35.0
TH1, TH2 = 18.5, 34.7
SOCLES = [("Starter", B0 - TH2), ("Outlaw", B0 - TH1), ("Noel", B0), ("Bounty", B0 + TH1), ("Vault", B0 + TH2)]
CAISSE_L, CAISSE_H, CAISSE_P = 4.5, 3.3, 3.6


def vitrine(pan, u0, u1, z0, z1, prof, sect, fond_bois=True):
    """niche vitrée : doublure graphite, fond de chêne, plafond lumineux givré, cadre champagne, verre"""
    g = seau("graphite", sect)
    b = seau("bois", sect)
    c = seau("champagne", sect)
    gv = seau("givre", sect)
    boite(g, pan, u0, u0 + 0.2, -prof, 0.0, z0, z1)
    boite(g, pan, u1 - 0.2, u1, -prof, 0.0, z0, z1)
    boite(g, pan, u0, u1, -prof, 0.0, z0, z0 + 0.2)
    boite(g, pan, u0, u1, -prof, 0.0, z1 - 0.25, z1)
    boite(g, pan, u0, u1, -prof, -prof + 0.15, z0, z1)
    if fond_bois:
        u = u0 + 0.3
        while u + 0.3 <= u1 - 0.25:
            boite(b, pan, u, u + 0.3, -prof + 0.15, -prof + 0.35, z0 + 0.2, z1 - 0.25)
            u += 0.52
    boite(gv, pan, u0 + 0.35, u1 - 0.35, -prof + 0.5, -0.5, z1 - 0.32, z1 - 0.25)
    for (a0, a1, b0, b1) in soustraire((u0 - 0.25, u1 + 0.25, z0 - 0.25, z1 + 0.25), [(u0, u1, z0, z1)]):
        boite(c, pan, a0, a1, -0.1, 0.1, b0, b1)
    boite(seau("verre", sect), pan, u0, u1, -0.22, -0.16, z0, z1)


def cartouche(bm_c, bm_g, x, y, z0, h=2.4, r=0.4):
    bm_revol(bm_c, x, y, [(0, z0), (r + 0.06, z0), (r + 0.06, z0 + 0.14), (r, z0 + 0.2), (r, z0 + h), (0, z0 + h)], n=20)
    bm_revol(bm_g, x, y, [(0, z0 + h - 0.02), (r - 0.02, z0 + h - 0.02), (r * 0.9, z0 + h + 0.35),
                          (r * 0.6, z0 + h + 0.75), (r * 0.25, z0 + h + 0.95), (0, z0 + h + 1.0)], n=20)


def secteur_ouest():
    murs("Ouest")
    pilastres("Ouest")
    sect = "Ouest"
    g = seau("graphite", sect)
    c = seau("champagne", sect)
    b = seau("bois", sect)
    gv = seau("givre", sect)
    l = seau_led(sect)
    # --- INVENTAIRE : alcôve vitrée (fond de chêne, plafond lumineux, halo tournant derrière le Sheriff) ---
    u0, u1 = UI - LI, UI + LI
    boite(g, PI, u0, u0 + 0.25, -PROF_I, 0.0, -0.2, HI)
    boite(g, PI, u1 - 0.25, u1, -PROF_I, 0.0, -0.2, HI)
    boite(g, PI, u0, u1, -PROF_I, 0.0, HI - 0.3, HI)
    boite(g, PI, u0, u1, -PROF_I, -PROF_I + 0.15, -0.2, HI)
    u = u0 + 0.35
    while u + 0.34 <= u1 - 0.3:
        boite(b, PI, u, u + 0.34, -PROF_I + 0.15, -PROF_I + 0.4, 0.3, HI - 0.3)
        u += 0.6
    boite(g, PI, u0 + 0.25, u1 - 0.25, -PROF_I + 0.15, -0.3, -0.2, 0.3)          # estrade basse
    boite(l, PI, u0 + 0.4, u1 - 0.4, -0.42, -0.36, 0.12, 0.26)
    boite(gv, PI, u0 + 0.6, u1 - 0.6, -PROF_I + 0.7, -0.8, HI - 0.38, HI - 0.3)
    for uu in (u0 + 0.25, u1 - 0.33):
        boite(l, PI, uu, uu + 0.08, -0.9, -0.5, 0.4, HI - 0.4)
    bm_prisme_uz(g, PI, cercle_uz(UI, PRES["Arme"][2], 3.75, 64), -PROF_I + 0.38, -PROF_I + 0.44)
    for (a0, a1, b0, b1) in soustraire((u0 - 0.3, u1 + 0.3, -0.3, HI + 0.3), [(u0, u1, -1.0, HI)]):
        boite(c, PI, a0, a1, -0.1, 0.12, b0, b1)
    boite(seau("verre", sect), PI, u0, u1, -0.26, -0.2, 0.3, HI - 0.3)
    col_pan(PI, u0, u1, -0.45, 0.0, 0.0, HI, "verre", "Inventaire")
    # présentoirs (le code y pose TON Sheriff, TON couteau, le carrousel de tes skins)
    for k, (uu, ww, zz) in PRES.items():
        r = 1.25 if k == "Arme" else 0.95
        x, y, _ = PI.p(uu, ww)
        bm_revol(g, x, y, [(0, 0.2), (r + 0.15, 0.2), (r + 0.15, 0.5), (0, 0.5)], n=40)
        bm_revol(gv, x, y, [(0, 0.5), (r * 0.82, 0.5), (r * 0.82, 2.3), (0, 2.3)], n=40)
        bm_revol(c, x, y, [(0, 2.3), (r + 0.1, 2.3), (r + 0.1, 2.55), (0, 2.55)], n=40)
        bm_anneau_sol(seau_neon("Inventaire", STANDS["Inventaire"], None, 2.2, secteur=sect), x, y, r * 0.82 + 0.02,
                      r * 0.82 + 0.12, 2.2, 2.3, n=40)
        marqueur("Presentoir_" + k, PI.p(uu, ww, zz), PI.interieur)
    # halo tournant derrière le Sheriff (Anim_Soleil_Inventaire) : anneau champagne + 12 rayons
    an = seau_special("Anim_Soleil_Inventaire", "champagne", "Anim")
    zS = PRES["Arme"][2]
    bm_anneau_uz(an, PI, UI, zS, 3.0, 3.2, -PROF_I + 0.45, -PROF_I + 0.55, n=64)
    for k in range(12):
        a = TAU * k / 12
        rl = 2.85 if k % 2 == 0 else 2.2
        da = 0.05
        tri = [(UI + 1.3 * math.cos(a - da * 2), zS + 1.3 * math.sin(a - da * 2)),
               (UI + rl * math.cos(a), zS + rl * math.sin(a)),
               (UI + 1.3 * math.cos(a + da * 2), zS + 1.3 * math.sin(a + da * 2))]
        bm_prisme_uz(an, PI, tri, -PROF_I + 0.45, -PROF_I + 0.52)
    marqueur("Marqueur_Pivot_Soleil_Inventaire", PI.p(UI, -PROF_I + 0.5, zS), (0.0, 0.0, 1.0), taille=(0.4, 0.4, 0.4),
             haut=PI.interieur + (0.0,), Piece="Anim_Soleil_Inventaire", Axe=(0.0, 1.0, 0.0), Angle=360.0,
             Deplacement=(0.0, 0.0, 0.0), Duree=40.0, VaEtVient=False, Phase=0.0)
    marqueur("Marqueur_Lobby_Lumiere_Vitrine", PI.p(UI, -3.2, HI - 1.4), PI.interieur, taille=(0.4, 0.4, 0.4))
    LUMIERES.append({"type": "PointLight", "marqueur": "Marqueur_Lobby_Lumiere_Vitrine", "couleur": [255, 226, 190],
                     "portee": 14, "luminosite": 1.3, "ombres": False})
    enseigne("Enseigne_Inventaire", PI, UI, 15.85, 16.0, 3.4, 0.0, "INVENTORY", STANDS["Inventaire"], sect,
             "Inventaire")
    rond("Inventaire", *PI.p(UI, 9.8)[:2], PI.n, "inventaire", STANDS["Inventaire"], "Inventaire", sect)
    # flanc droit : 2 niches rétroéclairées (cartouches champagne), banquette, jardinière
    for (a0, a1) in ((7.2, 9.8), (11.0, 13.6)):
        boite(g, PI, a0, a0 + 0.12, -1.4, 0.0, 2.8, 9.6)
        boite(g, PI, a1 - 0.12, a1, -1.4, 0.0, 2.8, 9.6)
        boite(g, PI, a0, a1, -1.4, 0.0, 2.8, 3.0)
        boite(g, PI, a0, a1, -1.4, 0.0, 9.45, 9.6)
        boite(g, PI, a0, a1, -1.4, -1.25, 2.8, 9.6)
        boite(l, PI, a0 + 0.2, a1 - 0.2, -1.2, -0.25, 9.38, 9.45)
        boite(l, PI, a0 + 0.12, a0 + 0.18, -1.25, -0.1, 3.0, 9.45)
        boite(l, PI, a1 - 0.18, a1 - 0.12, -1.25, -0.1, 3.0, 9.45)
        for (a_, b_, c_, d_) in soustraire((a0 - 0.18, a1 + 0.18, 2.62, 9.78), [(a0, a1, 2.8, 9.6)]):
            boite(c, PI, a_, b_, -0.08, 0.08, c_, d_)
        for k, du in enumerate((-0.8, 0.0, 0.8)):
            x, y, _ = PI.p((a0 + a1) / 2 + du, -0.7)
            cartouche(c, g, x, y, 3.0, h=(2.2, 3.0, 2.6)[k])
    banquette(PI, 6.8, 14.0, 1.0, 3.2, sect, "Inventaire")
    jardiniere(PI, 15.9, 1.6, sect, "Inventaire", graine=31)
    # --- CRATES : 3 vitrines (caisses de décor empilées), enseigne, écran de Noël, appliques ---
    deco = []
    for k, (pan, a0, a1, types) in enumerate(VITRINES, 1):
        vitrine(pan, a0, a1, Z_VIT0, Z_VIT1, PROF_V, sect)
        col_pan(pan, a0, a1, -0.45, 0.0, Z_VIT0 - 1.0, Z_VIT1, "verre", "Caisses")
        e = 0.85
        for n, t in enumerate(types):
            tourne = 7 if n % 2 else 0
            zc = Z_VIT0 + 0.2 + CAISSE_H * e * n + 0.04 * n + CAISSE_H * e / 2
            x, y, _ = pan.p((a0 + a1) / 2 + (0.12 if n else 0.0), -PROF_V / 2 - 0.1)
            deco.append({"pos": (x, y, zc), "rot": (-pan.cap + 180 + tourne) % 360, "type": t, "pile": k, "niveau": n,
                         "echelle": e})
    for i, d in enumerate(deco, 1):
        a = math.radians(d["rot"])
        e = d["echelle"]
        marqueur("Deco_Caisse_%d" % i, d["pos"], (-math.sin(a), math.cos(a)),
                 taille=(CAISSE_L * e, CAISSE_H * e, CAISSE_P * e), rotY=d["rot"], Type=d["type"], Echelle=e,
                 Pile=d["pile"], Niveau=d["niveau"])
    enseigne("Enseigne_Caisses", PCO, -2.6, 15.85, 16.0, 3.4, 0.0, "CRATES", None, sect)
    # écran de Noël : filet chaud (pas rouge) car le cadre reste après les fêtes ; le marqueur porte Secteur = Noel
    # (le code éteint l'écran après l'événement)
    ecran("Ecran_Noel", PCN, 6.5, 15.875, 10.4, 5.85, -0.35, "CHRISTMAS CRATE\nHOLLYQUILL BUNDLE", CAISSES["Noel"],
          None, sect, attrs={"Secteur": "Noel"})
    applique(PCO, -3.8, 10.2, sect)
    # --- les 5 SOCLES (mêmes x, y que la v4 ; dessus 3,2 ; Noël 2,3, secteur Noel) ---
    for nom, cap in SOCLES:
        R = R_NOEL if nom == "Noel" else R_SOC
        dx, dy = compas(cap)
        cx, cy = R * dx, R * dy
        zt = 2.3 if nom == "Noel" else 3.2
        r = 3.8 if nom == "Noel" else 3.45
        socle(nom, cx, cy, (-dx, -dy), zt, CAISSES[nom], nom, sect, r=r, secteur="Noel" if nom == "Noel" else None)
        col_cyl(cx, cy, r + 0.05, 0.0, 7.0 if nom == "Noel" else 6.7, "ivoire", "Noel" if nom == "Noel" else "Caisses")
        marqueur("Socle_Caisse_" + nom, (cx, cy, zt), (-dx, -dy), Caisse=nom)
    mc = Pan(B0, R_NOEL).p(0.0, 9.0)
    rond("Caisses", mc[0], mc[1], compas(B0), "caisses", None, None, sect, multi=True)


# =========================================================================================================
# CENTRE : sol, place (médaillon), apparitions, collisions du sol et de la place
# =========================================================================================================
R_PLACE, R_PENTE, Z_PLACE = 15.0, 18.6, 1.0
R_CH = 7.6


def secteur_centre():
    sect = "Centre"
    p = seau("pierre", sect)
    pts = polygone(EP - 0.3)
    vb = [p.verts.new((x, y, -1.0)) for (x, y) in pts]
    vt = [p.verts.new((x, y, 0.0)) for (x, y) in pts]
    p.faces.new(vb[::-1])
    p.faces.new(vt)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        p.faces.new([vb[i], vb[j], vt[j], vt[i]])
    # la PLACE : disque de terrazzo à z = 1, bord en pente douce en marbre, anneau lumineux chaud, médaillon
    # champagne (anneaux + 6 rayons + 6 « chambres » autour d'un moyeu) : plus de disque blanc éblouissant au centre
    bm_revol(p, 0, 0, [(0, -0.5), (R_PLACE, -0.5), (R_PLACE, Z_PLACE), (0, Z_PLACE)], n=128)
    bm_revol(seau("marbre", sect), 0, 0, [(R_PLACE - 0.01, -0.5), (R_PENTE, -0.5), (R_PENTE, 0.02),
                                          (R_PLACE + 0.4, Z_PLACE - 0.02), (R_PLACE - 0.01, Z_PLACE)], n=128, ferme=True)
    bm_anneau_sol(seau_led(sect), 0, 0, R_PLACE - 0.6, R_PLACE - 0.3, Z_PLACE - 0.05, Z_PLACE + 0.004, n=128)
    c = seau("champagne", sect)
    for (r0, r1) in ((R_PLACE - 1.25, R_PLACE - 1.05), (9.6, 9.75), (2.9, 3.1)):
        bm_anneau_sol(c, 0, 0, r0, r1, Z_PLACE - 0.05, Z_PLACE + 0.005, n=128)
    for k in range(6):
        a = math.radians(90 - 60 * k)
        bm_ligne_sol(c, (3.1 * math.cos(a), 3.1 * math.sin(a)), ((R_PLACE - 1.25) * math.cos(a),
                                                                 (R_PLACE - 1.25) * math.sin(a)), 0.07,
                     Z_PLACE - 0.05, Z_PLACE + 0.005)
        b = math.radians(120 - 60 * k)
        bm_anneau_sol(c, 1.75 * math.cos(b), 1.75 * math.sin(b), 0.42, 0.56, Z_PLACE - 0.05, Z_PLACE + 0.005, n=24)
    bm_revol(c, 0, 0, [(0, Z_PLACE - 0.05), (0.5, Z_PLACE - 0.05), (0.5, Z_PLACE + 0.005), (0, Z_PLACE + 0.005)], n=24)
    bm_anneau_sol(c, 0, 0, R_PENTE + 2.2, R_PENTE + 2.4, -0.05, 0.005, n=160)
    # collisions : le sol (une grande dalle), la place (cylindre + 24 rampes en pente douce)
    col_boite(-62.0, 62.0, -60.0, 56.0, -2.0, 0.0, "pierre", "Sol")
    col_cyl(0.0, 0.0, R_PLACE, 0.0, Z_PLACE, "pierre", "Place")
    N = 24
    for k in range(N):
        a = TAU * k / N
        rm = (R_PLACE + R_PENTE) / 2
        large = 2 * R_PENTE * math.tan(math.pi / N) * 1.04
        col_coin(rm * math.cos(a), rm * math.sin(a), Z_PLACE / 2, large, Z_PLACE, R_PENTE - R_PLACE,
                 -math.cos(a), -math.sin(a), "marbre", "Place")
    # apparitions (mêmes qu'en v4) : 6 sur les rayons (r 7,6), 6 entre (r 11,5), regard vers PLAY (nord)
    sp = []
    for k in range(6):
        dx, dy = compas(60 * k)
        sp.append((R_CH * dx, R_CH * dy, Z_PLACE))
    for k in range(6):
        dx, dy = compas(30 + 60 * k)
        sp.append((11.5 * dx, 11.5 * dy, Z_PLACE))
    SPAWNS[:] = sp
    for i, (x, y, z) in enumerate(sp, 1):
        marqueur("Marqueur_Spawn_%d" % i, (x, y, z), REGARD_SPAWN, taille=(2.0, 1.0, 2.0))


SPAWNS = []
REGARD_SPAWN = (0.0, 1.0)


def textes():
    """lettres 3D (rendus seulement : en jeu, c'est le code qui écrit sur les marqueurs)"""
    for (nom, corps, centre, droite, haut, taille, rgb) in TEXTES:
        lignes = corps.split("\n")
        for k, ligne in enumerate(lignes):
            dz = (len(lignes) - 1) / 2 * taille * 1.35 - k * taille * 1.35
            cz = (centre[0], centre[1], centre[2] + dz)
            texte("T_%s_%d" % (nom, k), ligne, cz, droite, haut, taille if k == 0 else taille * 0.75,
                  mat_led("txt_%d_%d_%d" % tuple(rgb), rgb, 2.6), ep=0.02)


def lumiere_rendu():
    """ciel d'heure bleue (le vrai = DÔME) et lumière intérieure chaude (rendus)"""
    etape_lumiere_ciel()
    sc = Ctx.sc

    def lampe(nom, typ, loc, energie, couleur, cible=None, **k):
        nomc = nom_(nom)
        o = bpy.data.objects.get(nomc)
        if o is None:
            o = bpy.data.objects.new(nomc, bpy.data.lights.new(nomc, typ))
            Ctx.col.objects.link(o)
        o.location = loc
        o.data.energy = energie
        o.data.color = tuple(lin(c) for c in couleur)
        for a, v in k.items():
            setattr(o.data, a, v)
        if cible:
            d = mathutils.Vector(cible) - mathutils.Vector(loc)
            o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        return o
    lampe("L_Nappe", "AREA", (0, 0, 40), 42000, (255, 230, 200), size=110.0)
    lampe("L_Nappe2", "AREA", (-20, 15, 34), 12000, (255, 232, 205), size=40.0)
    for i, (x, y) in enumerate(COINS):
        lampe("L_Coin_%d" % i, "POINT", (x * 0.85, y * 0.85, 17.5), 1800, (255, 214, 170), shadow_soft_size=2.0)
    for nom, cap in SOCLES:
        R = R_NOEL if nom == "Noel" else R_SOC
        dx, dy = compas(cap)
        lampe("L_Spot_%s" % nom, "SPOT", (dx * (R - 4), dy * (R - 4), 19.0), 7000, (255, 226, 190),
              cible=(dx * R, dy * R, 4.0), spot_size=math.radians(26), spot_blend=0.5)
    lampe("L_Portail", "SPOT", (0, 24, 19.5), 30000, (255, 236, 214), cible=(0, 44, 9), spot_size=math.radians(60),
          spot_blend=0.6)




# =========================================================================================================
# CAMÉRAS (rendus du contrat) : (position, cible, FOV vertical)
# =========================================================================================================
def _vues():
    SP = (0.0, -7.6, Z_PLACE)
    PB_, PI_ = PAN["Boutique"], PAN["Inventaire"]
    return {
        "oeil_apparition": ((SP[0], SP[1], SP[2] + 5.0), (0.0, 60.0, SP[2] + 5.0), 70.0),
        "aerien": ((30.0, -62.0, 62.0), (-2.0, 4.0, 0.0), 55.0),
        "portail_ferme": ((0.0, 22.0, 6.0), (0.0, 44.0, 8.5), 62.0),
        "portail_ouvert": ((0.0, 22.0, 6.0), (0.0, 44.0, 8.5), 62.0),
        "caisses": ((-8.0, 2.0, 7.5), (-36.0, 22.0, 3.5), 66.0),
        "inventaire": (tuple(PI_.p(UI + 4.0, 21.0, 6.0)), tuple(PI_.p(UI, -1.0, 5.2)), 60.0),
        "ronds": (tuple(PB_.p(UB + 3.0, 19.0, 6.0)), tuple(PB_.p(UB, 6.0, 1.0)), 64.0),
        "details_1": (tuple(PS.p(0.0, 17.0, 6.5)), tuple(PS.p(0.0, 0.0, 10.0)), 62.0),
        "details_2": (tuple(PCO.p(-3.5, 8.5, 4.6)), tuple(PCO.p(-3.5, -1.0, 4.4)), 55.0),
        "details_3": (tuple(PI.p(10.3, 7.5, 5.0)), tuple(PI.p(10.3, -0.5, 5.4)), 58.0),
        "details_4": (tuple(PC.p(UC, 15.0, 5.5)), tuple(PC.p(UC, 0.0, 9.0)), 62.0),
        "ensemble_1": ((-30.0, -30.0, 14.0), (10.0, 20.0, 5.0), 66.0),
        "ensemble_2": ((26.0, 20.0, 13.0), (-20.0, -25.0, 4.0), 66.0),
        "ensemble_3": ((0.0, 30.0, 12.0), (0.0, -40.0, 4.0), 70.0),
    }


def cameras():
    for nom, (loc, cible, fov) in _vues().items():
        nomc = nom_("Cam_" + nom)
        o = bpy.data.objects.get(nomc)
        if o is None:
            o = bpy.data.objects.new(nomc, bpy.data.cameras.new(nomc))
            Ctx.col.objects.link(o)
        o.location = loc
        d = mathutils.Vector(cible) - mathutils.Vector(loc)
        o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        o.data.sensor_fit = "VERTICAL"
        o.data.angle_y = math.radians(fov)
        o.data.clip_end = 2000
        o.data.clip_start = 0.1
    o = bpy.data.objects.get(nom_("Cam_plan"))
    if o is None:
        o = bpy.data.objects.new(nom_("Cam_plan"), bpy.data.cameras.new(nom_("Cam_plan")))
        Ctx.col.objects.link(o)
    o.location = (0.0, 0.0, 120.0)
    o.rotation_euler = (0.0, 0.0, 0.0)
    o.data.type = "ORTHO"
    o.data.ortho_scale = 2 * 58 + 8
    o.data.clip_end = 500
    Ctx.sc.camera = bpy.data.objects.get(nom_("Cam_oeil_apparition"))


# =========================================================================================================
# CONSTRUCTION (direct : une étape par appel ; arrière-plan : tout)
# =========================================================================================================
def nettoyer():
    """retire TOUS les objets de NOTRE collection (préfixe LV5_Lobby_) : la planche de la phase 1 comprise"""
    for o in list(Ctx.col.objects):
        if o.name.startswith(Ctx.pre) or not Ctx.pre:
            d = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if isinstance(d, bpy.types.Mesh) and d.users == 0:
                bpy.data.meshes.remove(d)


ETAPES = {"nettoyer": nettoyer, "centre": secteur_centre, "nord": secteur_nord, "est": secteur_est,
          "sud": secteur_sud, "ouest": secteur_ouest, "textes": textes, "dome": etape_dome,
          "lumiere": lumiere_rendu, "cameras": cameras}
ORDRE_DONNEES = ["centre", "nord", "est", "sud", "ouest"]


def construire(nom_scene="LV5_Lobby", prefixe="LV5_Lobby_", etapes=None):
    """construit dans NOTRE scène et NOTRE collection (jamais la scène affichée du user)"""
    Ctx.pre = prefixe
    sc = bpy.data.scenes.get(nom_scene) or bpy.data.scenes.new(nom_scene)
    col = bpy.data.collections.get(nom_scene) or bpy.data.collections.new(nom_scene)
    if col.name not in sc.collection.children:
        sc.collection.children.link(col)
    Ctx.sc, Ctx.col = sc, col
    Ctx.mats = materiaux_v5()
    reset_donnees()
    for e in (etapes or list(ETAPES)):
        if e == "textes":
            # les textes ont besoin des panneaux : on recalcule les données sans rien créer
            calculer_donnees()
        ETAPES[e]()
        vider()
    return sc


def calculer_donnees():
    """repasse tous les secteurs SANS créer d'objet (marqueurs, collisions, panneaux complets)"""
    reset_donnees()
    for e in ORDRE_DONNEES:
        ETAPES[e]()
    for nom in list(A_VIDER):
        SEAUX[nom]["bm"].free()
    del A_VIDER[:]


# =========================================================================================================
# DONNÉES (lobby_donnees.json : structure v4 mise à jour + format commun INTERFACES §5) ET EXPORT
# =========================================================================================================
FAMILLES = {
    # famille : (rgb, matériau Roblox, transparence, réflexion, texture couleur, texture rugosité, ombre portée)
    "ivoire": (PALETTE["ivoire"], "SmoothPlastic", 0, 0, None, None, True),
    "joint": (PALETTE["joint"], "SmoothPlastic", 0, 0, None, None, True),
    "graphite": (PALETTE["graphite"], "SmoothPlastic", 0, 0, None, None, True),
    "pierre": (PALETTE["pierre"], "SmoothPlastic", 0, 0, "LV5_terrazzo_couleur.png", "LV5_terrazzo_rugosite.png", False),
    "marbre": (PALETTE["marbre"], "SmoothPlastic", 0, 0.05, None, None, False),
    "champagne": (PALETTE["champagne"], "Metal", 0, 0, "LV5_champagne_couleur.png", "LV5_champagne_rugosite.png", True),
    "bois": (PALETTE["bois"], "SmoothPlastic", 0, 0, "LV5_bois_couleur.png", None, True),
    "verre": (PALETTE["verre"], "Glass", 0.6, 0, None, None, False),
    "givre": (PALETTE["givre"], "Glass", 0.2, 0, None, None, False),
    "ecran": (PALETTE["ecran"], "SmoothPlastic", 0, 0.08, None, None, True),
    "vegetal": (PALETTE["vegetal"], "SmoothPlastic", 0, 0, None, None, True),
    "led_chaud": (PALETTE["led_chaud"], "Neon", 0, 0, None, None, False),
    "led_glace": (PALETTE["led_glace"], "Neon", 0, 0, None, None, False),
}


def donnees():
    R = vers_roblox
    marq = {}
    for m in MARQUEURS:
        e = {"pos": R(*m["pos"]), "taille": [round(v, 3) for v in m["taille"]]}
        if m["regard"] is not None:
            e["regard"] = regard_roblox(m["regard"])
        if m.get("haut") is not None:
            e["haut"] = regard_roblox(m["haut"])
        if m["rotY"] is not None:
            e["rotY"] = m["rotY"]
        if m["attrs"]:
            e["attributs"] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in m["attrs"].items()}
        marq[m["nom"]] = e
    # les panneaux : Part-marqueur (largeur x hauteur x 0,2) dont la face arrière est 0,05 devant la surface visible
    for nom, pa in PANNEAUX.items():
        S, N = pa["surface"], pa["normale"]
        c = tuple(S[i] + N[i] * 0.15 for i in range(3))
        marq[nom] = {"pos": R(*c), "taille": [pa["larg"], pa["haut"], 0.2], "regard": regard_roblox(N)}
        if pa["attrs"]:
            marq[nom]["attributs"] = dict(pa["attrs"])

    def panneaux(prefixe):
        out = {}
        for nom, pa in PANNEAUX.items():
            if not nom.startswith(prefixe):
                continue
            out[nom[len(prefixe):]] = {
                "centre": marq[nom]["pos"], "taille": [pa["larg"], pa["haut"]], "normale": regard_roblox(pa["normale"]),
                "haut": regard_roblox(pa["haut_v"]), "surface": R(*pa["surface"]), "texte": pa["texte"],
                "couleur": list(PALETTE["graphite"]) if pa["genre"] == "enseigne" else list(PALETTE["ecran"]),
                "couleur_texte": list(LETTRES), "couleur_repere": list(pa["couleur_repere"]) if pa["couleur_repere"]
                else list(PALETTE["champagne"]), "genre": pa["genre"]}
        return out

    def simple(nom):
        return {"pos": marq[nom]["pos"], "taille": marq[nom]["taille"], "regard": marq[nom].get("regard")}
    objets = {}
    for nom, o in OBJETS.items():
        e = {"famille": o["famille"], "secteur": o["secteur"], "attributs": dict(o["attributs"])}
        objets[nom] = e
    pieces_spec = {n: {"fam": o["famille"], "secteur": o["secteur"]} for n, o in OBJETS.items()
                   if n.startswith(("Portail_Jouer_", "Anim_")) or o["secteur"] in ("Grille", "Noel")}
    familles = {f: {"rgb": list(v[0]), "materiau": v[1], "transparence": v[2], "reflexion": v[3],
                    "texture_couleur": v[4], "texture_rugosite": v[5],
                    "texture_metal": "LV5_champagne_metal.png" if f == "champagne" else None, "ombre": v[6]}
                for f, v in FAMILLES.items()}
    for f, rgb in NEONS.items():
        familles[f] = {"rgb": list(rgb), "materiau": "Neon", "transparence": 0, "reflexion": 0,
                       "texture_couleur": None, "texture_rugosite": None, "ombre": False}
    return {
        "piece": "Lobby", "fbx": FBX_NOM, "version": "v5 (2026-12-13, agent LOBBY 3D)",
        "repere": "Roblox, origine = centre de la place (dessus du sol à Y = 0), Y = haut ; Blender (x, y, z) -> (x, z, -y)",
        "objets": objets,
        "familles": familles,
        "textures": {"pierre": {"couleur": "textures/LV5_terrazzo_couleur.png",
                                "rugosite": "textures/LV5_terrazzo_rugosite.png", "tuile_studs": 10},
                     "bois": {"couleur": "textures/LV5_bois_couleur.png", "tuile_studs": 4},
                     "champagne": {"couleur": "textures/LV5_champagne_couleur.png",
                                   "rugosite": "textures/LV5_champagne_rugosite.png",
                                   "metal": "textures/LV5_champagne_metal.png", "tuile_studs": 4}},
        "collisions": COLS,
        "convention_collisions": "box : CFrame.new(c) * CFrame.fromOrientation(rad r), Size = s ; cyl : Part Cylinder, "
                                 "Size = s = (hauteur, diamètre, diamètre), r = (0, 0, 90) ; wedge : WedgePart, Size = s "
                                 "(largeur, hauteur, longueur), le côté HAUT vers son +Z local ; fam / zone = attributs",
        "lumieres": LUMIERES,
        "spawns": [{"nom": "Marqueur_Spawn_%d" % i, "pos": R(x, y, z), "pos_perso": R(x, y, z + 3.2),
                    "regard": regard_roblox(REGARD_SPAWN)} for i, (x, y, z) in enumerate(SPAWNS, 1)],
        "regard": regard_roblox(REGARD_SPAWN),
        "zones": {m["nom"][len("Marqueur_Zone_"):]: {"pos": marq[m["nom"]]["pos"], "regard": marq[m["nom"]].get("regard")}
                  for m in MARQUEURS if m["nom"].startswith("Marqueur_Zone_")},
        "portails": {z: {"centre": marq["Portail_" + z]["pos"], "taille": marq["Portail_" + z]["taille"],
                         "regard": marq["Portail_" + z]["regard"]} for z in ("Jouer", "Classe")},
        "vortex": {z: simple("Portail_%s_Vortex" % z) for z in ("Jouer", "Classe")},
        "ronds": {m["nom"][5:]: dict(simple(m["nom"]), diametre=m["attrs"]["Diametre"]) for m in MARQUEURS
                  if m["nom"].startswith("Rond_")},
        "enseignes": panneaux("Enseigne_"),
        "tableaux": panneaux("Tableau_"),
        "ecrans": panneaux("Ecran_"),
        "ecrans_portails": panneaux("Portail_"),
        "socles": {m["nom"][len("Socle_Caisse_"):]: {"pos": marq[m["nom"]]["pos"], "regard": marq[m["nom"]]["regard"]}
                   for m in MARQUEURS if m["nom"].startswith("Socle_Caisse_")},
        "socle_wyrmfire": {"pos": marq["Socle_Wyrmfire"]["pos"], "regard": marq["Socle_Wyrmfire"]["regard"]},
        "deco_caisses": [{"nom": m["nom"], "pos": marq[m["nom"]]["pos"], "rotY": m["rotY"], "type": m["attrs"]["Type"],
                          "echelle": m["attrs"]["Echelle"], "taille": list(m["taille"]), "pile": m["attrs"]["Pile"],
                          "niveau": m["attrs"]["Niveau"]} for m in MARQUEURS if m["nom"].startswith("Deco_Caisse_")],
        "presentoir": {"pos": marq["Presentoir_Arme"]["pos"], "regard": marq["Presentoir_Arme"]["regard"]},
        "presentoirs": {k: simple("Presentoir_" + k) for k in PRES},
        "marqueurs": marq,
        "marqueurs_ailleurs": {"DOME": ["Lumiere_Toit_1..12", "Puits_Lumiere"], "PODIUM": ["Marqueur_Pivot_Coupe_Podium"],
                               "NOEL": ["Marqueur_Pivot_Etoile_Sapin"]},
        "neon": {f[len("neon_"):]: list(c) for f, c in NEONS.items()},
        "demi": round(max(max(abs(x), abs(y)) for x, y in COINS), 3),
        "rayon_enceinte": round(max(math.hypot(x, y) for x, y in COINS), 2),
        "interieur": {"coins_roblox": [[round(x, 3), round(-y, 3)] for (x, y) in COINS], "haut_murs": H_MUR,
                      "sortie": {"distance_horizontale": 57, "y_bas": -8, "y_haut": 80,
                                 "note": "repère relatif à l'origine du lobby : dehors -> remettre sur un Marqueur_Spawn_*"}},
        "portail_iris": {
            "explication": ("6 lames posées FERMÉES ; ouvrir = tourner chaque lame de OuvertureAngle degrés autour de "
                            "l'axe OuvertureAxe (repère de son Marqueur_Pivot_Lame_i : axe Y = vers la place) : "
                            "cf = Pivot.CFrame * CFrame.fromAxisAngle(axe, angle) * Pivot.CFrame:ToObjectSpace(lame0) ; "
                            "v5 : les lames restent cachées dans le panneau-portail (rayon balayé <= 14,8 < panneau)"),
            "lames": [{"piece": nom, "pivot": "Marqueur_Pivot_Lame_%d" % k,
                       "pivot_pos": marq["Marqueur_Pivot_Lame_%d" % k]["pos"],
                       "axe_monde": marq["Marqueur_Pivot_Lame_%d" % k]["haut"], "angle": IRIS_ANGLE,
                       "duree": IRIS_DUREE, "decalage": 0.0} for k, (nom, _, _) in enumerate(IRIS, 1)],
            "barriere": simple("Portail_Jouer_Barriere"), "voyant": "Portail_Jouer_Voyant",
            "couleurs_voyant": {k: list(v) for k, v in VOYANT.items()},
            "lumiere": marq["Lumiere_Portail_Jouer"]["pos"]},
        "anims": [{"marqueur": "Marqueur_Pivot_Soleil_Inventaire", "piece": "Anim_Soleil_Inventaire", "angle": 360.0,
                   "duree": 40.0, "va_et_vient": False, "pivot_pos": marq["Marqueur_Pivot_Soleil_Inventaire"]["pos"],
                   "axe_monde": marq["Marqueur_Pivot_Soleil_Inventaire"]["haut"]}],
        "pieces_speciales": pieces_spec,
        "secteurs_noel": ["Noel"],
        "secteurs_grille": ["Grille"],
        "triangles": dict(TRIANGLES),
        "budget": {"meshparts": len(TRIANGLES), "triangles": sum(TRIANGLES.values()), "collisions": len(COLS)},
    }


def cubes_orientation(col, pre=""):
    """4 petits cubes d'orientation (l'installeur redresse le modèle avec eux puis les supprime)"""
    out = []
    for nom, pos in (("Marqueur_Origine", (0, 0, 0)), ("Marqueur_X", (100, 0, 0)), ("Marqueur_Y", (0, 100, 0)),
                     ("Marqueur_Z", (0, 0, 50))):
        nm = pre + nom
        o = bpy.data.objects.get(nm)
        if o is not None:
            bpy.data.objects.remove(o, do_unlink=True)
        me = bpy.data.meshes.new(nm)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co += mathutils.Vector(pos)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(nm, me)
        col.objects.link(o)
        o.hide_render = True
        out.append(o)
    return out


def exporter(dossier):
    os.makedirs(dossier, exist_ok=True)
    d = donnees()
    with open(os.path.join(dossier, "lobby_donnees.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    sc, col = Ctx.sc, Ctx.col
    cubes = cubes_orientation(col, Ctx.pre)
    with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]):
        vl = sc.view_layers[0]
        vl.update()
        for o in sc.objects:
            o.select_set(False, view_layer=vl)
        for o in col.objects:
            if o.type == "MESH":
                o.hide_set(False, view_layer=vl)
                o.select_set(True, view_layer=vl)
        bpy.ops.export_scene.fbx(filepath=os.path.join(dossier, FBX_NOM), use_selection=True,
                                 object_types={"MESH"}, apply_scale_options="FBX_SCALE_ALL",
                                 axis_forward="-Z", axis_up="Y", path_mode="STRIP", mesh_smooth_type="FACE",
                                 use_mesh_modifiers=True, bake_space_transform=False)
    for o in cubes:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(me)
    print("EXPORT", dossier, "MeshParts", len(TRIANGLES), "triangles", sum(TRIANGLES.values()), "collisions",
          len(COLS), "marqueurs", len(d["marqueurs"]))


# =========================================================================================================
# RENDUS (arrière-plan) : vraies caisses v4 sur les socles et dans les vitrines, pièces des autres agents
# =========================================================================================================
def importer_fbx(chemin):
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=chemin)
    nouveaux = [o for o in bpy.data.objects if o not in avant]
    for o in nouveaux:
        for c_ in list(o.users_collection):
            c_.objects.unlink(o)
        Ctx.col.objects.link(o)
    return nouveaux


def poser_caisse(cid, pos_bas, regard, echelle=1.0, rot_deg=None):
    fbx = os.path.join(CAISSES_V4, cid, "Caisse_%s.fbx" % cid)
    if not os.path.exists(fbx):
        print("caisse absente", fbx)
        return
    nouveaux = importer_fbx(fbx)
    garde = [o for o in nouveaux if o.type == "MESH" and o.name.split(".")[0].split("_")[0] in
             ("Corps", "Couvercle", "Serrure", "Neon", "Anim")]
    for o in nouveaux:
        if o not in garde and o.type in ("MESH", "EMPTY"):
            o.hide_render = True
    m = bpy.data.materials.get("Caisse_" + cid)
    dos = os.path.join(CAISSES_V4, cid)
    if m is None:
        m = bpy.data.materials.new("Caisse_" + cid)
        m.use_nodes = True
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        for suffixe, entree, couleur in (("Couleur", "Base Color", True), ("Rugosite", "Roughness", False),
                                         ("Metal", "Metallic", False)):
            p = os.path.join(dos, "%s_%s.png" % (cid, suffixe))
            if os.path.exists(p):
                n = nt.nodes.new("ShaderNodeTexImage")
                n.image = bpy.data.images.load(p)
                if not couleur:
                    n.image.colorspace_settings.name = "Non-Color"
                nt.links.new(n.outputs["Color"], b.inputs[entree])
    neon = mat_led("neon_caisse_" + cid, CAISSES[cid], 5.0)
    mins = mathutils.Vector((1e9, 1e9, 1e9))
    maxs = mathutils.Vector((-1e9, -1e9, -1e9))
    for o in garde:
        o.data.materials.clear()
        o.data.materials.append(neon if o.name.startswith("Neon") else m)
        for v in o.bound_box:
            w = o.matrix_world @ mathutils.Vector(v)
            mins = mathutils.Vector((min(mins[i], w[i]) for i in range(3)))
            maxs = mathutils.Vector((max(maxs[i], w[i]) for i in range(3)))
    vide = bpy.data.objects.new("Caisse_%s_%d" % (cid, len(Ctx.col.objects)), None)
    Ctx.col.objects.link(vide)
    centre_bas = mathutils.Vector(((mins.x + maxs.x) / 2, (mins.y + maxs.y) / 2, mins.z))
    for o in nouveaux:
        if o.parent is None:
            o.parent = vide
            o.matrix_parent_inverse = mathutils.Matrix.Translation(-centre_bas)
    s = 1.0
    try:
        larg = json.load(open(os.path.join(dos, "fiche.json"), encoding="utf-8"))["taille_studs"]["x_largeur"]
        s = larg / max(maxs.x - mins.x, 1e-6)
    except Exception:
        pass
    s *= echelle
    vide.scale = (s, s, s)
    vide.location = pos_bas
    theta = math.atan2(regard[0], -regard[1]) if rot_deg is None else math.radians(rot_deg)
    vide.rotation_euler = (0, 0, theta)


def couleurs_pieces():
    """familles des pièces des autres (rendus) : mes matières, sinon une matière unie à leur couleur conseillée"""
    return {"neige": ((242, 246, 252), False), "led_or": ((255, 196, 110), True), "noel_rouge": ((165, 22, 38), False),
            "noel_vert": ((22, 86, 56), False), "or": ((255, 200, 90), False), "eau": ((80, 185, 235), False),
            "neon_boutique": ((255, 196, 80), True)}


def importer_pieces():
    """pièces des autres agents (FBX + JSON) dans la scène de rendu, avec mes matières par famille"""
    vues = []
    extra = couleurs_pieces()
    for dossier in sorted(os.listdir(LOBBY)):
        if not dossier.startswith("v5_"):
            continue
        dd = os.path.join(LOBBY, dossier)
        js = [f for f in os.listdir(dd) if f.endswith("_donnees.json")]
        if not js:
            continue
        try:
            d = json.load(open(os.path.join(dd, js[0]), encoding="utf-8"))
        except Exception as e:
            print("JSON illisible", dossier, e)
            continue
        fbx = os.path.join(dd, d.get("fbx") or "")
        if not os.path.isfile(fbx):
            print("FBX absent", dossier, fbx)
            continue
        nouveaux = importer_fbx(fbx)
        objets = d.get("objets") or {}
        nf = 0
        for o in nouveaux:
            if o.type != "MESH":
                continue
            base = o.name.split(".")[0]
            if base.startswith("Marqueur_"):
                o.hide_render = True
                continue
            fam = (objets.get(base) or objets.get(o.name) or {}).get("famille")
            if fam in Ctx.mats:
                mat = Ctx.mats[fam]
            elif fam == "led_chaud":
                mat = mat_led("led_chaud", PALETTE["led_chaud"], 7.0)
            elif fam and fam.startswith("neon"):
                rgb = (d.get("familles_nouvelles", {}).get(fam, {}).get("rgb") or extra.get(fam, ((255, 214, 170), 1))[0])
                mat = mat_led(fam, tuple(rgb), 4.0)
            elif fam in extra:
                rgb, lum = extra[fam]
                mat = mat_led(fam, rgb, 3.0) if lum else None
                if mat is None:
                    m = bpy.data.materials.get(nom_("M_" + fam))
                    if m is None:
                        m, nt, b, _ = nouveau_mat(fam)
                        b.inputs["Base Color"].default_value = rgba(rgb)
                        b.inputs["Roughness"].default_value = 0.5
                        if fam == "or":
                            b.inputs["Metallic"].default_value = 1.0
                    mat = m
            else:
                continue          # matière d'origine du FBX
            o.data.materials.clear()
            o.data.materials.append(mat)
            nf += 1
        for o in nouveaux:
            o["piece_v5"] = dossier
        print("pièce importée", dossier, len(nouveaux), "objets", nf, "matières posées")
        vues.append(dossier)
    return vues


def rendre(dossier, echantillons, vues):
    sc = Ctx.sc
    try:
        sc.render.engine = "CYCLES"
    except TypeError:
        pass
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        pr.compute_device_type = "OPTIX"
        pr.get_devices()
        for dv in pr.devices:
            dv.use = True
        sc.cycles.device = "GPU"
    except Exception as e:
        print("GPU ?", e)
    sc.cycles.samples = echantillons
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.render.resolution_x = int(os.environ.get("LV5_RX", "1600"))
    sc.render.resolution_y = int(os.environ.get("LV5_RY", "900"))
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    sc.view_settings.exposure = float(os.environ.get("LV5_EXPO", "0.0"))
    os.makedirs(dossier, exist_ok=True)
    for nom in vues:
        ouvert = nom == "portail_ouvert"
        ouvrir_iris(ouvert)
        if nom == "plan":
            sc.camera = bpy.data.objects[nom_("Cam_plan")]
            sc.render.resolution_x = sc.render.resolution_y = 1400
            masquer_dome(True)
        else:
            sc.camera = bpy.data.objects[nom_("Cam_" + nom)]
            sc.render.resolution_x = int(os.environ.get("LV5_RX", "1600"))
            sc.render.resolution_y = int(os.environ.get("LV5_RY", "900"))
            masquer_dome(nom in ("aerien",))
        sc.render.filepath = os.path.join(dossier, nom + ".png")
        bpy.ops.render.render(write_still=True)
        print("rendu", sc.render.filepath)
    ouvrir_iris(False)


def masquer_dome(m):
    for o in Ctx.col.objects:
        if o.get("piece_v5") == "v5_dome" or (o.get("piece_v5") is None and (
                o.name.startswith(nom_("Dome")) or o.name.startswith(nom_("P_Dome")) or
                o.name.startswith(nom_("P_Neige")))):
            if o.type == "MESH":
                o.hide_render = m


ETAT_IRIS = {}


def ouvrir_iris(ouvert):
    """tourne les 6 lames de 50° autour de leur pivot (comme le code), pour le rendu « portail_ouvert »"""
    for k in range(1, 7):
        o = bpy.data.objects.get(nom_("Portail_Jouer_Lame_%d" % k))
        m = next((m for m in MARQUEURS if m["nom"] == "Marqueur_Pivot_Lame_%d" % k), None)
        if o is None or m is None:
            continue
        if o.name not in ETAT_IRIS:
            ETAT_IRIS[o.name] = o.matrix_world.copy()
        M0 = ETAT_IRIS[o.name]
        if not ouvert:
            o.matrix_world = M0
            continue
        axe = mathutils.Vector(m["haut"]).normalized()
        P = mathutils.Vector(m["pos"])
        R = mathutils.Matrix.Rotation(math.radians(IRIS_ANGLE), 4, axe)
        o.matrix_world = mathutils.Matrix.Translation(P) @ R @ mathutils.Matrix.Translation(-P) @ M0
    vo = bpy.data.objects.get(nom_("Portail_Jouer_Voyant"))
    if vo is not None:
        mat = mat_led("voyant_" + ("ouvert" if ouvert else "ferme"), VOYANT["ouvert" if ouvert else "ferme"], 4.0)
        vo.data.materials.clear()
        vo.data.materials.append(mat)


def lire_png(chemin):
    import numpy as np
    im = bpy.data.images.load(chemin)
    w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
    bpy.data.images.remove(im)
    return a


def redim(a, H):
    import numpy as np
    h, w = a.shape[:2]
    W = int(round(w * H / h))
    ys = (np.arange(H) * h / H).astype(int)
    xs = (np.arange(W) * w / W).astype(int)
    return a[ys][:, xs]


def cote_a_cote(chemins, sortie, H=720):
    import numpy as np
    if not all(os.path.exists(c) for c in chemins):
        print("comparaison impossible (image absente)", chemins)
        return
    morceaux = []
    for i, c in enumerate(chemins):
        if i:
            morceaux.append(np.ones((H, 12, 4), np.float32))
        morceaux.append(redim(lire_png(c), H))
    comp = np.concatenate(morceaux, axis=1)
    out = bpy.data.images.new(os.path.basename(sortie), comp.shape[1], H, alpha=False)
    out.pixels = comp.ravel()
    out.filepath_raw = sortie
    out.file_format = "PNG"
    out.save()
    print("rendu", sortie)


def scene_arriere_plan(nom="LV5_Lobby"):
    assert bpy.app.background
    s0 = bpy.data.scenes[0]
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    s0.name = nom
    return s0


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    mode = args[0] if args else "export"
    scene_arriere_plan()
    if mode == "export":
        dossier = args[1] if len(args) > 1 else ICI
        construire("LV5_Lobby", "", [e for e in ETAPES if e in ORDRE_DONNEES])
        for k, v in sorted(TRIANGLES.items()):
            print("   %-28s %6d" % (k, v))
        exporter(dossier)
    else:
        dossier = args[1] if len(args) > 1 else os.path.join(ICI, "rendus")
        ech = int(args[2]) if len(args) > 2 else 96
        vues = args[3].split(",") if len(args) > 3 and args[3] else list(_vues()) + ["plan"]
        avec_pieces = len(args) > 4 and args[4] == "pieces"
        construire("LV5_Lobby", "", ORDRE_DONNEES + ["textes"] + ([] if avec_pieces else ["dome"]) +
                   ["lumiere", "cameras"])
        for m in MARQUEURS:
            if m["nom"].startswith("Socle_Caisse_"):
                poser_caisse(m["nom"][13:], m["pos"], m["regard"])
            elif m["nom"].startswith("Deco_Caisse_"):
                e = m["attrs"]["Echelle"]
                x, y, z = m["pos"]
                poser_caisse(m["attrs"]["Type"], (x, y, z - CAISSE_H * e / 2), None, echelle=e,
                             rot_deg=(m["rotY"] + 180.0))
        if avec_pieces:
            importer_pieces()
        vues_ok = [v for v in vues if v == "plan" or v in _vues()]
        if not avec_pieces:
            vues_ok = [v for v in vues_ok if not v.startswith("ensemble")]
        rendre(dossier, ech, vues_ok)
        v4 = os.path.join(LOBBY, "monde_v4", "rendus", "oeil_apparition.png")
        if "oeil_apparition" in vues_ok:
            cote_a_cote([v4, os.path.join(dossier, "oeil_apparition.png")], os.path.join(dossier, "comparaison_v4_v5.png"))


