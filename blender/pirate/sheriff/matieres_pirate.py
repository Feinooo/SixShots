# -*- coding: utf-8 -*-
"""
Matières du Sheriff « CURSED TREASURE » (exécuté par build_pirate.py dans SON espace de noms).
Un seul Principled BSDF par matière. « Emission Color » (force 0) porte le MASQUE : rouge = bois, vert = or, bleu = fonte, noir = bronze.
Les gravures (ornements_pirate.py) sont projetées en coordonnées d'objet : elles restent nettes quelle que soit la coupe du maillage.
"""
# =================================================================== PALETTE (sRGB 0-255, direction artistique §4)
FONTE, FONTE_ARETE, FONTE_CREUX = (58, 54, 56), (126, 114, 102), (30, 27, 28)
OR, OR_CREUX, OR_ARETE, OR_PATINE = (196, 146, 62), (84, 52, 22), (232, 190, 104), (148, 100, 42)
BRONZE, BRONZE_CREUX, BRONZE_ARETE = (128, 92, 58), (54, 39, 30), (182, 138, 88)
BOIS, BOIS_VEINE, BOIS_SOMBRE, BOIS_ARETE = (74, 40, 26), (106, 56, 32), (44, 23, 16), (126, 74, 44)
TRESOR_ETEINT, TRESOR, TRESOR_VIF = (70, 44, 16), (255, 176, 52), (255, 208, 112)
MAUDIT_ETEINT, MAUDIT, MAUDIT_VIF = (12, 60, 58), (38, 214, 190), (120, 250, 226)
M_BOIS, M_OR, M_FONTE, M_BRONZE = (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0)


def masque(g, m):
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


def mm_xyz(g):
    """coordonnées d'objet en millimètres."""
    x, y, z = g.xyz()
    return [g.op("MULTIPLY", c, 1000.0) for c in (x, y, z)]


def somme(g, *termes):
    """combinaison linéaire : (coef, sortie) ou nombre."""
    tot = None
    for t in termes:
        v = g.op("MULTIPLY", t[1], t[0]) if isinstance(t, tuple) else t
        tot = v if tot is None else g.op("ADD", tot, v)
    return tot


def lire(g, T, u, v):
    """(or, relief en mm, noir) de la toile T au point (u, v) en mm ; neutre hors de la toile."""
    c = g.nd("ShaderNodeCombineXYZ")
    g.brancher(g.plage_libre(u, T.u0, T.u1), c.inputs[0])
    g.brancher(g.plage_libre(v, T.v0, T.v1), c.inputs[1])
    t = g.nd("ShaderNodeTexImage")
    t.image = bpy.data.images[T.nom]
    t.interpolation = "Cubic"
    t.extension = "CLIP"
    g.l.new(c.outputs[0], t.inputs["Vector"])
    sp = g.nd("ShaderNodeSeparateColor")
    g.l.new(t.outputs["Color"], sp.inputs[0])
    dedans = t.outputs["Alpha"]
    h = g.op("MULTIPLY", g.op("MULTIPLY", g.op("SUBTRACT", sp.outputs[1], 0.5), 2.0 * T.H), dedans)
    return sp.outputs[0], h, sp.outputs[2]


def _plage_libre(self, v, a, b):
    return self.op("DIVIDE", self.op("SUBTRACT", v, a), b - a)


Graphe.plage_libre = _plage_libre


def _reliefs(self, *couches_):
    """empile des reliefs [(hauteur en mm, force)] sur la normale."""
    avant = None
    for h, force in couches_:
        bp = self.nd("ShaderNodeBump")
        bp.inputs["Strength"].default_value = force
        bp.inputs["Distance"].default_value = 0.001
        self.brancher(h, bp.inputs["Height"])
        if avant is not None:
            self.l.new(avant, bp.inputs["Normal"])
        avant = bp.outputs["Normal"]
    self.l.new(avant, self.b.inputs["Normal"])


Graphe.reliefs = _reliefs


# ------------------------------------------------------------------ couleurs de base (renvoient couleur, métal, rugosité, grain)
def _or(g, v, ar, cr, noir=0.0):
    """or ancien : plages patinées brunes, creux bruns, arêtes claires polies par les doigts."""
    n1, n2 = g.bruit(v, 90.0, 3.0), g.bruit(v, 520.0, 3.0, 0.6)
    pat = g.plage(g.op("ADD", g.op("MULTIPLY", n1, 0.70), g.op("MULTIPLY", n2, 0.30)), 0.46, 0.74, 0.0, 0.58)
    col = g.melange(pat, lin(OR), lin(OR_PATINE))
    col = g.melange(g.op("MULTIPLY", ar, 0.75), col, lin(OR_ARETE))
    cx = g.op("MAXIMUM", g.op("MULTIPLY", cr, 0.92), noir) if not isinstance(noir, float) else g.op("MULTIPLY", cr, 0.92)
    col = g.melange(cx, col, lin(OR_CREUX))
    return col, g.plage(cx, 0.0, 1.0, 0.75, 0.45), g.plage(n2, 0.3, 0.7, 0.36, 0.43), n2


def _fonte(g, v, ar, cr, noir=0.0):
    n1, n2 = g.bruit(v, 60.0, 3.0), g.bruit(v, 900.0, 2.0, 0.6)
    col = g.melange(g.plage(n1, 0.35, 0.65, 0.0, 1.0), lin((54, 50, 53)), lin((66, 60, 60)))
    col = g.melange(g.plage(n2, 0.45, 0.75, 0.0, 0.30), col, lin((80, 72, 68)))
    col = g.melange(g.op("MULTIPLY", ar, g.op("MULTIPLY", g.plage(n1, 0.3, 0.7, 0.45, 0.80), g.plage(n2, 0.30, 0.60, 0.55, 1.0))), col, lin(FONTE_ARETE))
    cx = g.op("MAXIMUM", g.op("MULTIPLY", cr, 0.80), noir) if not isinstance(noir, float) else g.op("MULTIPLY", cr, 0.80)
    col = g.melange(cx, col, lin(FONTE_CREUX))
    return col, 0.42, g.plage(n2, 0.3, 0.7, 0.42, 0.50), n2


def _bronze(g, v, ar, cr, noir=0.0):
    n1, n2 = g.bruit(v, 70.0, 3.0), g.bruit(v, 600.0, 3.0, 0.6)
    col = g.melange(g.plage(n1, 0.40, 0.70, 0.0, 0.80), lin((140, 102, 63)), lin((112, 82, 56)))
    col = g.melange(g.op("MULTIPLY", ar, 0.75), col, lin(BRONZE_ARETE))
    cx = g.op("MAXIMUM", g.op("MULTIPLY", cr, 0.90), noir) if not isinstance(noir, float) else g.op("MULTIPLY", cr, 0.90)
    col = g.melange(cx, col, lin(BRONZE_CREUX))
    return col, 0.70, g.plage(n2, 0.3, 0.7, 0.39, 0.45), n2


def _bois(g, s, t, x, ar, cr, ton=None):
    """acajou presque noir : cernes qui ondulent le long du fil (s), pores fins étirés, vernis ancien. s, t, x en mm."""
    c = g.nd("ShaderNodeCombineXYZ")
    for i, q in enumerate((g.op("MULTIPLY", x, 0.10), g.op("MULTIPLY", t, 0.20), g.op("MULTIPLY", s, 0.016))):
        g.brancher(q, c.inputs[i])
    onde = g.bruit(c.outputs[0], 1.0, 3.0, 0.55)
    cern = g.op("PINGPONG", g.op("ADD", g.op("MULTIPLY", onde, 11.0), g.op("MULTIPLY", t, 0.22)), 0.5)
    cern = g.op("MULTIPLY", cern, 2.0)
    c2 = g.nd("ShaderNodeCombineXYZ")
    for i, q in enumerate((g.op("MULTIPLY", x, 3.8), g.op("MULTIPLY", t, 3.8), g.op("MULTIPLY", s, 0.22))):
        g.brancher(q, c2.inputs[i])
    pore = g.bruit(c2.outputs[0], 1.0, 3.0, 0.6)
    col = g.melange(g.plage(cern, 0.05, 1.0, 0.0, 0.70), lin(BOIS), lin(BOIS_VEINE))
    col = g.melange(g.plage(pore, 0.42, 0.72, 0.0, 0.72), col, lin(BOIS_SOMBRE))
    if ton is not None:
        col = g.melange(ton, col, lin(BOIS_SOMBRE))
    col = g.melange(g.op("MULTIPLY", ar, 0.65), col, lin(BOIS_ARETE))
    col = g.melange(g.op("MULTIPLY", cr, 0.85), col, lin((24, 13, 10)))
    return col, 0.0, g.plage(pore, 0.35, 0.70, 0.34, 0.43), g.op("MULTIPLY", g.plage(pore, 0.45, 0.72, 0.0, -1.0), 0.05)


def incruster(g, base, orr, masque_base, m_or):
    """mélange deux matières déjà calculées selon un masque ; renvoie couleur, métal, rugosité, masque de zone."""
    (c0, m0, r0, _), (c1, m1, r1, _) = base, orr
    col = [g.plage(m_or, 0.0, 1.0, c0[i], c1[i]) for i in range(3)]
    return col, g.plage(m_or, 0.0, 1.0, m0, m1), g.plage(m_or, 0.0, 1.0, r0, r1), [g.plage(m_or, 0.0, 1.0, float(masque_base[i]), float(M_OR[i])) for i in range(3)]


def _usure(g, arete=0.0011, creux=0.0030, fa=0.80, fc=0.50):
    return masque_arete(g, arete, 0.975, fa), masque_creux(g, creux, 0.97, fc)


# ------------------------------------------------------------------ matières simples
def mat_or(nom="PR_Or", arete=0.0008, creux=0.0024, lookup=None, fc=0.52):
    """lookup(g) -> (relief mm, noir) facultatif (pièces, crâne)."""
    g = Graphe(nom)
    v = g.coords()
    ar, cr = _usure(g, arete, creux, 0.80, fc)
    h = noir = None
    if lookup:
        h, noir, clair = lookup(g)
        ar = g.op("MAXIMUM", ar, clair) if clair is not None else ar
    c, m, r, n = _or(g, v, ar, cr, noir if noir is not None else 0.0)
    g.sortie(c, m, r)
    c_ = [(g.op("MULTIPLY", n, 0.05), 0.8)]
    g.reliefs(*(([(h, 1.0)] if h is not None else []) + c_))
    masque(g, M_OR)
    return g.m


def mat_bronze(nom="PR_Bronze", lookup=None):
    g = Graphe(nom)
    v = g.coords()
    ar, cr = _usure(g)
    if lookup:
        o, h, noir = lookup(g)
        br, orr = _bronze(g, v, ar, cr, noir), _or(g, v, ar, cr, noir)
        col, met, rug, m = incruster(g, br, orr, M_BRONZE, o)
        g.sortie(col, met, rug)
        g.reliefs((h, 1.0), (g.op("MULTIPLY", br[3], 0.04), 0.8))
        masque(g, m)
        return g.m
    c, m, r, n = _bronze(g, v, ar, cr)
    g.sortie(c, m, r)
    g.reliefs((g.op("MULTIPLY", n, 0.05), 0.8))
    masque(g, M_BRONZE)
    return g.m


def mat_fonte(nom="PR_Fonte", lookup=None, arete=0.0011, creux=0.0030):
    """fonte noire : grain de sable, arêtes usées chaudes ; lookup(g) -> (or, relief, noir) = gravures damasquinées d'or."""
    g = Graphe(nom)
    v = g.coords()
    ar, cr = _usure(g, arete, creux, 0.80, 0.50)
    if lookup:
        o, h, noir = lookup(g)
        fo, orr = _fonte(g, v, ar, cr, noir), _or(g, v, ar, cr, g.op("MULTIPLY", noir, 0.6))
        col, met, rug, m = incruster(g, fo, orr, M_FONTE, o)
        g.sortie(col, met, rug)
        g.reliefs((h, 1.0), (g.op("MULTIPLY", fo[3], 0.10), 1.0))
        masque(g, m)
        return g.m
    c, m, r, n = _fonte(g, v, ar, cr)
    g.sortie(c, m, r)
    g.reliefs((g.op("MULTIPLY", n, 0.10), 1.0))
    masque(g, M_FONTE)
    return g.m


def mat_bois_crosse(nom, T):
    """bois de crosse : le fil suit la courbe (calques sg, tg en mm) ; volutes de fil d'or incrustées (toile T, plan y-z)."""
    g = Graphe(nom)
    v = g.coords()
    x, y, z = mm_xyz(g)
    nx, _, _ = normale(g)
    ar, cr = _usure(g, 0.0014, 0.0032, 0.82, 0.50)
    bo = _bois(g, g.attr("sg"), g.attr("tg"), x, g.op("MULTIPLY", ar, 0.6), cr)
    o, h, noir = lire(g, T, y, z)
    face = g.plage(g.op("ABSOLUTE", nx), 0.30, 0.45, 0.0, 1.0)
    o, h, noir = g.op("MULTIPLY", o, face), g.op("MULTIPLY", h, face), g.op("MULTIPLY", noir, face)
    orr = _or(g, v, ar, cr)
    col, met, rug, m = incruster(g, bo, orr, M_BOIS, o)
    col = g.melange(g.op("MULTIPLY", noir, 0.8), col, lin((22, 12, 9)))
    g.sortie(col, met, rug)
    g.reliefs((h, 1.0), (bo[3], 0.6))
    masque(g, m)
    return g.m


def mat_bois_fut(nom):
    """la coque : 5 bordages fins qui filent vers la proue (calque tv = 0 à la lisse, 1 à la quille), about décalés, chevilles."""
    g = Graphe(nom)
    x, y, z = mm_xyz(g)
    tv = g.attr("tv")
    ar, cr = _usure(g, 0.0012, 0.0030, 0.82, 0.50)
    k = g.op("MULTIPLY", tv, 5.0)
    rang = g.op("FLOOR", k)
    f = g.op("SUBTRACT", k, rang)
    joint = g.op("MINIMUM", f, g.op("SUBTRACT", 1.0, f))
    trait = g.plage(joint, 0.030, 0.075, 1.0, 0.0)
    # abouts : un joint vertical tous les 41 mm, décalé d'un rang à l'autre
    dec = g.op("MULTIPLY", g.op("FRACT", g.op("MULTIPLY", rang, 0.618)), 41.0)
    ab = g.op("PINGPONG", g.op("ADD", y, dec), 20.5)
    about = g.plage(ab, 0.10, 0.32, 1.0, 0.0)
    trait = g.op("MAXIMUM", trait, about)
    # une nuance par planche
    pl = g.op("FLOOR", g.op("DIVIDE", g.op("ADD", y, dec), 41.0))
    ton = g.op("FRACT", g.op("MULTIPLY", g.op("ADD", g.op("MULTIPLY", rang, 3.7), g.op("MULTIPLY", pl, 1.93)), 0.618))
    bo = _bois(g, g.op("ADD", y, g.op("MULTIPLY", rang, 37.0)), g.op("ADD", z, g.op("MULTIPLY", rang, 11.0)), x, ar, cr, g.op("MULTIPLY", ton, 0.42))
    col = g.melange(g.op("MULTIPLY", trait, 0.80), bo[0], lin((20, 11, 8)))
    g.sortie(col, 0.0, bo[2])
    g.reliefs((g.op("MULTIPLY", trait, -0.22), 1.0), (bo[3], 0.6))
    masque(g, M_BOIS)
    return g.m


def mat_bois_simple(nom="PR_Bois"):
    g = Graphe(nom)
    x, y, z = mm_xyz(g)
    ar, cr = _usure(g)
    bo = _bois(g, y, z, x, ar, cr)
    g.sortie(bo[0], 0.0, bo[2])
    g.reliefs((bo[3], 0.6))
    masque(g, M_BOIS)
    return g.m


def mat_uni_pr(nom, c, metal, rugo, m=M_BRONZE):
    x = mat_simple(nom, c, metal, rugo)
    b = B["bsdf"](x)
    b.inputs["Emission Color"].default_value = (*m, 1.0)
    b.inputs["Emission Strength"].default_value = 0.0
    return x


# ------------------------------------------------------------------ projections des gravures
U_CANON = 64.0 / 360.0                      # mm de toile par degré, autour du canon


def look_canon(g):
    x, y, z = mm_xyz(g)
    a = g.op("ARCTAN2", x, g.op("SUBTRACT", z, ZB))
    return lire(g, TOILES["canon"], g.op("MULTIPLY", a, 180.0 / math.pi * U_CANON), y)


def look_coque(g):
    """flanc gauche = rose des vents, flanc droit = carte au trésor, dos = tableau de poupe ; chacun seulement là où la surface le regarde."""
    x, y, z = mm_xyz(g)
    nx, ny, nz = normale(g)
    out = None
    for nom, u, v, poids in (("flanc_g", y, z, g.plage(nx, 0.55, 0.72, 0.0, 1.0)), ("flanc_d", y, z, g.plage(nx, -0.55, -0.72, 0.0, 1.0)),
                             ("tableau", x, z, g.plage(ny, 0.62, 0.76, 0.0, 1.0))):
        r = [g.op("MULTIPLY", c, poids) for c in lire(g, TOILES[nom], u, v)]
        out = r if out is None else [g.op("MAXIMUM", out[0], r[0]), g.op("ADD", out[1], r[1]), g.op("MAXIMUM", out[2], r[2])]
    return out


def look_barillet(g):
    x, y, z = mm_xyz(g)
    dz = g.op("SUBTRACT", z, ZC)
    a = g.op("ARCTAN2", x, dz)
    r = g.op("SQRT", g.op("ADD", g.op("MULTIPLY", x, x), g.op("MULTIPLY", dz, dz)))
    poids = g.plage(r, R_BAR - 0.9, R_BAR - 0.4, 0.0, 1.0)
    return [g.op("MULTIPLY", c, poids) for c in lire(g, TOILES["barillet"], g.op("MULTIPLY", a, R_BAR), y)]


def look_doublon(motif):
    """repère de la pièce la plus proche : on ramène l'angle à celui de sa chambre."""
    def f(g):
        x, y, z = mm_xyz(g)
        dz = g.op("SUBTRACT", z, ZC)
        a = g.op("MULTIPLY", g.op("ARCTAN2", x, dz), 180.0 / math.pi)
        k = g.op("MULTIPLY", g.op("ROUND", g.op("DIVIDE", a, 60.0)), math.pi / 3)
        c, s = g.op("COSINE", k), g.op("SINE", k)
        u = g.op("SUBTRACT", g.op("MULTIPLY", x, c), g.op("MULTIPLY", dz, s))
        T = TOILES[motif]
        o, h, noir = lire(g, T, g.op("DIVIDE", u, R_DBL), g.op("DIVIDE", g.op("SUBTRACT", Y_DBL, y), R_DBL))      # haut du motif vers l'avant de l'arme
        return g.op("MULTIPLY", h, RELIEF_DBL), noir, g.plage(h, 0.45, 0.95, 0.0, 0.8)
    return f


def look_culot(g):
    """la tranche d'une pièce : rose des vents, centrée sur la chambre la plus proche."""
    x, y, z = mm_xyz(g)
    dz = g.op("SUBTRACT", z, ZC)
    a = g.op("MULTIPLY", g.op("ARCTAN2", x, dz), 180.0 / math.pi)
    k = g.op("MULTIPLY", g.op("ROUND", g.op("DIVIDE", a, 60.0)), math.pi / 3)
    c, s = g.op("COSINE", k), g.op("SINE", k)
    u = g.op("SUBTRACT", g.op("MULTIPLY", x, c), g.op("MULTIPLY", dz, s))
    v = g.op("SUBTRACT", g.op("ADD", g.op("MULTIPLY", x, s), g.op("MULTIPLY", dz, c)), OFF_CH)
    _, ny, _ = normale(g)
    f = g.plage(ny, 0.6, 0.8, 0.0, 1.0)
    o, h, noir = lire(g, TOILES["rose"], g.op("DIVIDE", u, 5.0), g.op("DIVIDE", v, 5.0))
    return g.op("MULTIPLY", g.op("MULTIPLY", h, 0.35), f), g.op("MULTIPLY", noir, f), g.op("MULTIPLY", g.plage(h, 0.45, 0.95, 0.0, 0.8), f)


def look_torsade(g):
    x, y, z = mm_xyz(g)
    dz = g.op("SUBTRACT", z, ZB)
    a = g.op("ARCTAN2", x, dz)
    r = g.op("SQRT", g.op("ADD", g.op("MULTIPLY", x, x), g.op("MULTIPLY", dz, dz)))
    b = g.op("ARCTAN2", g.op("SUBTRACT", y, Y_TORS_), g.op("SUBTRACT", r, R_TORS_))
    c = g.op("COSINE", g.op("SUBTRACT", b, g.op("MULTIPLY", a, float(N_TORS_))))
    s = g.op("POWER", g.op("ADD", g.op("MULTIPLY", c, 0.5), 0.5), 0.45)
    return g.op("MULTIPLY", s, 0.55), g.plage(s, 0.10, 0.50, 0.95, 0.0), g.plage(s, 0.90, 1.0, 0.0, 0.7)


N_TORS_, R_TORS_, Y_TORS_ = 18, 17.45, -235.2                                        # mêmes valeurs que _torsade (pieces_pirate.py)


def look_calotte(g):
    """crâne de la calotte : projection dans le plan de l'embout (axes CAL_U, CAL_V autour de CAL_C) ; le gros relief est déjà dans le maillage."""
    x, y, z = mm_xyz(g)
    d = [g.op("SUBTRACT", c, float(o)) for c, o in zip((x, y, z), CAL_C)]
    pu = somme(g, *[(float(a), c) for a, c in zip(CAL_U, d)])
    pv = somme(g, *[(float(a), c) for a, c in zip(CAL_V, d)])
    geo = g.nd("ShaderNodeNewGeometry")
    dot = g.nd("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    g.l.new(geo.outputs["Normal"], dot.inputs[0])
    dot.inputs[1].default_value = tuple(CAL_N)
    f = g.plage(dot.outputs["Value"], 0.10, 0.30, 0.0, 1.0)
    o, h, noir = lire(g, TOILES["calotte"], pu, pv)
    return g.op("MULTIPLY", h, f), g.op("MULTIPLY", noir, f), g.op("MULTIPLY", o, f)


def creer_materiaux():
    return {
        "Fonte": mat_fonte(),
        "FonteCoque": mat_fonte("PR_FonteCoque", look_coque, arete=0.0007),
        "FonteCanon": mat_fonte("PR_FonteCanon", look_canon),
        "Or": mat_or(),
        "OrFin": mat_or("PR_OrFin", 0.0004, 0.0016),
        "OrRose": mat_or("PR_OrRose", 0.0004, 0.0014, look_doublon("rose")),
        "OrCrane": mat_or("PR_OrCrane", 0.0004, 0.0014, look_doublon("crane")),
        "OrTorsade": mat_or("PR_OrTorsade", 0.0004, 0.0014, look_torsade),
        "OrCulot": mat_or("PR_OrCulot", 0.0004, 0.0014, look_culot),
        "OrCalotte": mat_or("PR_OrCalotte", 0.0007, 0.0026, look_calotte, 0.45),
        "Bronze": mat_bronze(),
        "BronzeBarillet": mat_bronze("PR_BronzeBarillet", look_barillet),
        "BoisCrosse": mat_bois_crosse("PR_BoisCrosse", TOILES["crosse"]),
        "BoisFut": mat_bois_fut("PR_BoisFut"),
        "Bois": mat_bois_simple(),
        "Ame": mat_uni_pr("PR_Ame", (30, 26, 26), 0.0, 0.62, M_FONTE),
        "Laiton": mat_uni_pr("PR_Laiton", (112, 82, 50), 0.6, 0.45),
        "Plomb": mat_uni_pr("PR_Plomb", (92, 88, 90), 0.35, 0.5, M_FONTE),
        "Tresor": mat_lueur("PR_Tresor", TRESOR, 1.0),
        "Maudit": mat_lueur("PR_Maudit", MAUDIT, 1.0),
        "Silex": mat_lueur("PR_Silex", MAUDIT, 0.5),
    }
