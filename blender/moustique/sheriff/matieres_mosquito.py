# -*- coding: utf-8 -*-
"""
Matières du Sheriff « MOSQUITO » (exécuté par build_mosquito.py dans SON espace de noms).
Un seul Principled BSDF par matière. « Emission Color » (force 0) porte le MASQUE : rouge = laque, vert = argent, bleu = acier.
"""
# =================================================================== PALETTE (sRGB 0-255, direction artistique §4)
LAQUE, LAQUE_VIOLET, LAQUE_BLEU = (34, 32, 42), (66, 42, 98), (34, 50, 88)
LAQUE_ARETE, LAQUE_CREUX = (106, 110, 140), (24, 22, 30)
ARGENT, ARGENT_OMBRE, ARGENT_VIF = (206, 212, 224), (128, 134, 154), (236, 240, 248)
ACIER, ACIER_OMBRE, ACIER_VIF = (96, 98, 112), (60, 60, 74), (150, 154, 172)
SERUM_ETEINT, SERUM, SERUM_VIF = (70, 8, 20), (255, 34, 58), (255, 96, 92)
ACCENT = (150, 70, 255)
M_LAQUE, M_ARGENT, M_ACIER, M_RIEN = (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0)


def masque(g, m):
    """masque de zone, uni (triplet) ou calculé (liste de 3 sorties)."""
    if isinstance(m, list):
        g.l.new(g.couleur(m), g.b.inputs["Emission Color"])
    else:
        g.b.inputs["Emission Color"].default_value = (*m, 1.0)
    g.b.inputs["Emission Strength"].default_value = 0.0


def normale(g):
    geo = g.nd("ShaderNodeNewGeometry")
    sp = g.nd("ShaderNodeSeparateXYZ")
    g.l.new(geo.outputs["Normal"], sp.inputs[0])
    return sp.outputs[0], sp.outputs[1], sp.outputs[2]


def mat_laque(nom="MQ_Laque", force=1.0, bague=None, arete=0.0012):
    """chitine laquée : noir bleuté profond, film d'huile violet / bleu nuit sur les bombés, liseré clair, grain très fin.
    bague = fonction(g) -> masque 0..1 d'une bague d'argent peinte."""
    g = Graphe(nom)
    v = g.coords()
    nx, ny, nz = normale(g)
    nappe = g.bruit(v, 22.0, 2.0)
    fin = g.bruit(v, 120.0, 3.0)
    # film d'huile : la teinte glisse avec l'orientation de la surface, comme sur un scarabée ; il n'affleure que par plages
    t = g.op("ADD", g.op("MULTIPLY", nz, 0.30), g.op("MULTIPLY", g.op("ABSOLUTE", nx), 0.16))
    t = g.op("ADD", t, g.op("MULTIPLY", ny, 0.14))
    t = g.op("ADD", t, g.op("MULTIPLY", g.op("SUBTRACT", nappe, 0.5), 1.5))
    t = g.op("ADD", t, 0.32)
    film = rampe(g, t, [(0.0, LAQUE), (0.32, LAQUE), (0.48, LAQUE_BLEU), (0.62, (42, 42, 80)), (0.74, LAQUE_VIOLET), (0.84, (40, 34, 54)), (1.0, LAQUE)])
    col = g.melange(g.plage(fin, 0.25, 0.75, 0.14 * force, 0.44 * force), lin(LAQUE), film)
    ar, cr = masque_arete(g, arete, 0.975, 0.80), masque_creux(g, 0.0030, 0.97, 0.55)
    col = g.melange(g.op("MULTIPLY", ar, 0.36), col, lin(LAQUE_ARETE))
    col = g.melange(g.op("MULTIPLY", cr, 0.60), col, lin(LAQUE_CREUX))
    rug, met, m = g.plage(fin, 0.3, 0.7, 0.30, 0.34), 0.08, M_LAQUE
    grain = g.voronoi(v, 850.0, "DISTANCE_TO_EDGE").outputs["Distance"]
    relief = g.plage(grain, 0.0, 0.16, 0.0, 1.0)
    if bague:
        b = bague(g)
        arg = g.melange(g.plage(fin, 0.3, 0.7, 0.0, 0.5), lin(ARGENT), lin((178, 184, 202)))
        col = g.melange(b, col, arg)
        rug, met = g.plage(b, 0.0, 1.0, rug, 0.39), g.plage(b, 0.0, 1.0, met, 0.60)
        m = [g.op("SUBTRACT", 1.0, b), b, 0.0]
    g.sortie(col, met, rug)
    g.bosse(relief, 0.10, 0.00012)
    masque(g, m)
    return g.m


ECAILLES = [   # (centre |x|, y, z ; demi-axes le long du flanc y, z ; inclinaison en degrés), en mm : les taches blanches du moustique tigre
    ((None, -58.8, 38.0), (9.0, 1.15), 63.0), ((None, 28.0, 14.2), (6.8, 1.05), -14.0)]


def ecailles(g):
    """petites taches d'écailles d'argent sur le flanc : bord irrégulier, seulement là où la surface regarde le côté."""
    px, py, pz = g.xyz()
    nx, ny, nz = normale(g)
    br = g.op("MULTIPLY", g.op("SUBTRACT", g.bruit(g.coords(), 500.0, 2.0), 0.5), 1.1)
    tot = None
    for (_, cy, cz), (a, b), inc in ECAILLES:
        c, si = math.cos(math.radians(inc)), math.sin(math.radians(inc))
        dy, dz = g.op("SUBTRACT", py, cy / 1000), g.op("SUBTRACT", pz, cz / 1000)
        u = g.op("ADD", g.op("MULTIPLY", dy, c * 1000 / a), g.op("MULTIPLY", dz, si * 1000 / a))
        w = g.op("SUBTRACT", g.op("MULTIPLY", dz, c * 1000 / b), g.op("MULTIPLY", dy, si * 1000 / b))
        q = g.op("ADD", g.op("ADD", g.op("MULTIPLY", u, u), g.op("MULTIPLY", w, w)), br)
        m = g.plage(q, 0.86, 1.0, 1.0, 0.0)
        tot = m if tot is None else g.op("MAXIMUM", tot, m)
    return g.op("MULTIPLY", tot, g.plage(g.op("ABSOLUTE", nx), 0.45, 0.60, 0.0, 1.0))


def lunule(g):
    """bague d'argent de l'abdomen : large au dos, effilée vers la tranche avant, bord légèrement écaillé."""
    sg, pf = g.attr("sg"), g.attr("pf")
    ec = g.op("MULTIPLY", g.op("SUBTRACT", g.bruit(g.coords(), 260.0, 2.0), 0.5), 0.022)
    larg = g.plage(pf, 0.10, 0.82, 0.215, 0.0)
    e = g.op("SUBTRACT", g.op("ADD", larg, ec), sg)
    return g.op("MULTIPLY", g.plage(e, 0.0, 0.012, 0.0, 1.0), g.plage(pf, 0.74, 0.80, 1.0, 0.0))


def mat_argent(nom="MQ_Argent"):
    g = Graphe(nom)
    v = g.coords()
    n = g.bruit(v, 240.0, 3.0)
    ar, cr = masque_arete(g, 0.0009), masque_creux(g, 0.0022, 0.96, 0.50)
    col = g.melange(g.plage(n, 0.3, 0.7, 0.0, 0.30), lin(ARGENT), lin((184, 190, 206)))
    col = g.melange(g.op("MULTIPLY", ar, 0.6), col, lin(ARGENT_VIF))
    col = g.melange(g.op("MULTIPLY", cr, 0.80), col, lin(ARGENT_OMBRE))
    g.sortie(col, 0.60, g.plage(n, 0.3, 0.7, 0.35, 0.42))
    g.bosse(n, 0.06, 0.0002)
    masque(g, M_ARGENT)
    return g.m


def mat_acier(nom="MQ_Acier", c=ACIER, ombre=ACIER_OMBRE, vif=ACIER_VIF, rugo=0.35, brosse=(60.0, 900.0, 900.0)):
    """acier noir poli, brossé très fin."""
    g = Graphe(nom)
    v = g.coords(brosse)
    trait = g.bruit(v, 1.0, 3.0)
    ar, cr = masque_arete(g, 0.0011, 0.975, 0.80), masque_creux(g, 0.0030, 0.97, 0.50)
    col = g.melange(g.plage(trait, 0.3, 0.7, 0.0, 0.35), lin(c), lin([x * 0.82 for x in c]))
    col = g.melange(g.op("MULTIPLY", ar, 0.70), col, lin(vif))
    col = g.melange(g.op("MULTIPLY", cr, 0.80), col, lin(ombre))
    g.sortie(col, 0.80, g.plage(trait, 0.3, 0.7, rugo - 0.03, rugo + 0.04))
    masque(g, M_ACIER)
    return g.m


def mat_uni_mq(nom, c, metal, rugo, m=M_RIEN):
    x = mat_simple(nom, c, metal, rugo)
    x.node_tree.nodes
    b = B["bsdf"](x)
    b.inputs["Emission Color"].default_value = (*m, 1.0)
    b.inputs["Emission Strength"].default_value = 0.0
    return x


def mat_sommets(nom, alpha=1.0, emission=0.0):
    """couleur de sommet « Col » ; translucide si alpha < 1 (dos des faces invisible, comme dans Roblox)."""
    g = Graphe(nom)
    a = g.nd("ShaderNodeAttribute")
    a.attribute_type = "GEOMETRY"
    a.attribute_name = "Col"
    g.l.new(a.outputs["Color"], g.b.inputs["Base Color"])
    g.l.new(a.outputs["Color"], g.b.inputs["Emission Color"])
    g.b.inputs["Emission Strength"].default_value = emission
    g.b.inputs["Metallic"].default_value = 0.0
    g.b.inputs["Roughness"].default_value = 0.16 if alpha < 1 else 0.36
    if alpha < 1:
        geo = g.nd("ShaderNodeNewGeometry")
        g.l.new(g.op("MULTIPLY", g.op("SUBTRACT", 1.0, geo.outputs["Backfacing"]), alpha), g.b.inputs["Alpha"])
        try:
            g.m.surface_render_method = "BLENDED"
        except Exception:
            pass
    return g.m


ALPHA_AILE = 0.48


def creer_materiaux():
    return {
        "Laque": mat_laque(),
        "LaqueCoque": mat_laque("MQ_LaqueCoque", 1.0, ecailles),
        "LaquePlaque": mat_laque("MQ_LaquePlaque", 1.15, arete=0.00045),      # plaques minces : un rayon plus grand les prendrait tout entières pour une arête
        "LaqueAbdomen": mat_laque("MQ_LaqueAbdomen", 1.0, lunule),
        "Argent": mat_argent(),
        "Acier": mat_acier(),
        "AcierPoli": mat_acier("MQ_AcierPoli", (118, 120, 136), (70, 70, 84), (176, 180, 198), 0.33, (900.0, 40.0, 900.0)),
        "Ame": mat_uni_mq("MQ_Ame", (30, 26, 34), 0.0, 0.60),
        "Grenat": mat_uni_mq("MQ_Grenat", (150, 18, 36), 0.1, 0.34),
        "Serum": mat_lueur("MQ_Serum", SERUM, 1.0),
        "Thorax": mat_lueur("MQ_Thorax", SERUM, 1.0),
        "Trompe": mat_lueur("MQ_Trompe", SERUM, 1.0),
        "Facette": mat_lueur("MQ_Facette", (150, 16, 34), 0.35),
        "Membrane": mat_sommets("MQ_Membrane", ALPHA_AILE, 0.10),
        "Nervure": mat_sommets("MQ_Nervure", 1.0, 0.15),
    }
