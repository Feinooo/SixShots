# -*- coding: utf-8 -*-
"""
SIX SHOTS, camouflages du Classic : LES 4 GARDÉS, version finie (une fonction par camouflage ; les 8 idées de départ sont dans idees.py).
Ids : K_OilSlick, K_Dazzle, K_Doodle, K_Wildflower.
"""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motifs import *
from idees import NAPPE, P_MANCHE, P_METAL, metal_uni, petale, fleurs, bandes, VIOLET, CANARD, CORAIL, CREME, NUIT, ENCRE, PAPIER, LAITON
PAPIER = (207, 202, 189)                      # la lumière du jeu ajoute un tiers : plus clair, le papier brûle au soleil
CORPS_MANCHE = ("Noir_Virole", "Noir_Strie_Bloc", "Noir_Arriere", "Noir_Strie_Pommeau")


# ================================================================== K_OilSlick
def OilSlick(s):
    s.pose(np.ones(s.N), (38, 39, 50), 0.80, 0.34)
    # épaisseur de la nappe (0 = métal noir nu) : grandes langues étirées vers la pointe
    p = tordre(s.pos * np.array((0.5, 1.0, 2.1)) / 0.62, 0.55, 3, 2); e = bruit(p, 8) * 0.72 + bruit(p * 2.1 + 5, 9) * 0.28; e = np.clip((e - 0.5) * 2.0 + 0.36, 0, 1)
    e = np.clip(e + (bruit(tordre(s.pos * np.array((1, 1, 2.4)) / 0.13, 0.5, 21), 5) - 0.5) * 0.05 * doux(e, 0.1, 0.3), 0, 1)
    c = rampe(e, NAPPE); c[:, 0] *= 0.94; c[:, 0] += 0.016 * np.sin(e * 110) * doux(e, 0.12, 0.2)                     # fines franges de Newton
    m = s.lame | s.est(*P_METAL, "Noir_Strie_Pommeau", "Noir_Virole", "Noir_Arriere"); s.pose(m, c, 0.92, 0.42 + 0.05 * (1 - doux(e, 0.05, 0.25))); s.h += m * (0.0022 * bruit(s.pos * np.array((1, 1, 2)) / 0.16, 33) + 0.0005 * doux(e, 0.12, 0.2))
    # manche : caoutchouc noir quadrillé
    s.pose(s.est("Noir_Strie_Bloc", "Noir_Ame", "Fonce_Plaquette"), (46, 47, 58), 0.0, 0.58); u = s.theta * R_MANCHE
    s.h += s.est("Noir_Strie_Bloc") * 0.0030 * np.sqrt(np.abs(np.sin((u + s.pos[:, 1]) * math.pi / 0.016) * np.sin((u - s.pos[:, 1]) * math.pi / 0.016)))
    s.creux((14, 14, 22), 0.6, ~s.lame); s.aretes((170, 174, 196), 0.45, m, 1.0, 0.40); s.acier(s.est("Acier_Vis"), (190, 194, 204)); s.fil_poli(0.030)


# ================================================================== K_Dazzle
def Dazzle(s):
    D, G = lames(); V = dict(ma=0.0, mb=0.0)
    for T in (D, G):
        T.fond(CREME, 0.0, 0.36); k, pl = T.sens, T.place; F = lambda *q: [pl(t, h) for t, h in q]
        bandes(T, F((-0.1, -0.3), (-0.1, 0.3), (0.20, 0.3), (0.44, -0.3)), 90 - k * 62, 0.120, 0.52, VIOLET, CREME, 0.1, ma=0.35)
        bandes(T, F((0.20, 0.3), (0.44, -0.3), (0.86, -0.3), (0.52, 0.3)), 90 + k * 28, 0.105, 0.50, NUIT, CANARD, 0.2, mb=0.35)
        bandes(T, F((0.52, 0.3), (0.86, -0.3), (1.02, -0.3), (0.98, 0.3)), 90 - k * 78, 0.130, 0.55, CORAIL, CREME, 0.35)
        bandes(T, F((0.98, 0.3), (1.02, -0.3), (1.52, -0.3), (1.24, 0.3)), 90 + k * 48, 0.115, 0.50, VIOLET, CANARD, 0.0, ma=0.35, mb=0.35)
        bandes(T, F((1.24, 0.3), (1.52, -0.3), (2.0, -0.3), (2.0, 0.3)), 90 - k * 40, 0.120, 0.55, CORAIL, NUIT, 0.15)
        bandes(T, F((0.30, -0.02), (0.92, 0.11), (0.70, -0.30)), 90 - k * 8, 0.078, 0.5, CREME, NUIT, 0.3)
        bandes(T, F((1.10, 0.06), (1.62, -0.02), (1.20, -0.30)), 90 - k * 70, 0.080, 0.5, CREME, VIOLET, 0.3, mb=0.35)
    s.toile_lame(D, G); M = manche(); M.fond(CREME, 0, 0.40)
    # manche : quatre anneaux de bandes en hélice, sens alternés ; le pas retombe juste au bout d'un tour
    for A, B, sg, n, x0, x1, ma, mb in ((VIOLET, CREME, 1, 5, -0.44, -0.235, .35, 0), (CORAIL, CREME, -1, 5, -0.235, 0.085, 0, 0), (NUIT, CANARD, 1, 6, 0.085, 0.400, 0, .35), (VIOLET, CREME, -1, 5, 0.400, 0.517, .35, 0), (CORAIL, NUIT, 1, 5, 0.517, 0.70, 0, 0)):
        a = math.degrees(math.atan(sg * 0.95)); bandes(M, [(x0, -0.1), (x1, -0.1), (x1, PERIODE + 0.1), (x0, PERIODE + 0.1)], a, PERIODE / n * abs(math.sin(math.radians(a))), 0.5, A, B, 0.0, None, 0.38, 0.38, ma, mb)
    s.toile_manche(M, s.est(*P_MANCHE)); s.pose(s.est("Bordeaux_Garde", "Bordeaux_Ergot"), CORAIL, 0.0, 0.34); s.pose(s.est("Bordeaux_Anneau", "Bordeaux_Capot"), VIOLET, 0.35, 0.34); s.pose(s.est("Bordeaux_Bride"), CANARD, 0.35, 0.34)
    s.pose(s.est("Fonce_Plaquette"), NUIT, 0.0, 0.4); s.pose(s.est("Noir_Ame"), NUIT, 0.0, 0.5, 0.0); s.acier(s.est("Acier_Vis"))
    # peau d'orange de la peinture, éclats sur les bords : l'acier ressort
    s.relief_grain(0.022, 0.00035); s.creux((24, 16, 50), 0.55, ~s.lame); s.aretes((206, 210, 220), 0.95, ~s.lame, 1.0, 0.33, (0.50, 0.36), 0.7)
    n = s.bruit(0.045, 3, 15); d = np.minimum(s.d_bord, s.d_trou); s.acier(s.lame * doux(n - d / 0.020, 0.44, 0.48), (206, 211, 219), 0.33)
    s.mat(0.76, 0.90); s.fil_poli(0.032, trait=(0.010, NUIT, 0.0, 0.8))


# ================================================================== K_Doodle
JAUNE, ROUGE, ENCRE = (244, 182, 0), (216, 18, 32), (10, 10, 18)


def griffonner(T, rng, nom, t, h, e, rot=0.0, fond=None, L=0.0215):
    """un petit dessin au feutre : traits un peu tremblés, bouts ronds, encre brillante et légèrement en relief"""
    L = L * min(1.0, max(0.70, e / 0.085)); c = T.place(t, h); r = math.radians(rot); fnd = fond or PAPIER; k = dict(coul=ENCRE, rug=0.33, h=0.0016)

    def f(q, m=1.0):
        q = np.asarray(q, np.float32); return pose2(q + rng.normal(0, 0.016, q.shape), c, e * m, r)

    def tr(q, l=L):
        P = f(q); T.trait(P, l * (1 + 0.16 * np.sin(np.linspace(0, 5, len(P)) + rng.random() * 6)), **k)
    plein = lambda q, col=ENCRE: T.poly(f(q), col, rug=0.36, h=0.001); O = lambda x, y, q, col=ENCRE: T.rond(f([(x, y)])[0], q * e, col, rug=0.33, h=0.0016)

    def forme(q, col=fnd):
        P = f(q); T.poly(P, col, rug=0.42, h=0.0); T.trait(np.concatenate([P, P[:1]]), L * (1 + 0.14 * np.sin(np.linspace(0, 7, len(P) + 1) + rng.random() * 6)), **k)

    def gros(lignes, larg):
        P = [f(q) for q in lignes]
        for q, l in zip(P, larg):
            T.trait(q, np.asarray(l) * e + 2 * L, **k)
        for q, l in zip(P, larg):
            T.trait(q, np.asarray(l) * e, fnd, rug=0.42, h=0.0)
    if nom == "etoile":
        forme(etoile(5, .46))
    elif nom == "etoile_pleine":
        plein(etoile(5, .46))
    elif nom == "eclair":
        forme(ECLAIR)
    elif nom == "coeur":
        forme(COEUR)
    elif nom == "flamme":
        forme(FLAMME); tr([(-.12, -.62), (-.22, -.3), (.02, .08), (.2, -.35)], L * .8)
    elif nom == "fantome":
        forme(FANTOME); O(-.27, .27, .13); O(.27, .27, .13); O(0, -.12, .12)
    elif nom == "chapeau":
        dome = np.array([(-.52, -.18), (-.44, .52), (-.22, .74), (0, .56), (.22, .74), (.44, .52), (.52, -.18)]); forme(lisse(dome, 4)); plein([(-.50, -.16), (-.48, .10), (.48, .10), (.50, -.16)])
        forme(lisse([(-1.12, .20), (-.80, -.12), (-.40, -.20), (0, -.22), (.40, -.20), (.80, -.12), (1.12, .20), (.86, -.42), (0, -.62), (-.86, -.42)], 4, True))
    elif nom == "cactus":
        gros(CACTUS, CACTUS_L)
        for x, y in ((.02, .50), (-.06, .08), (.06, -.34), (-.04, -.70), (-.56, .14), (.54, .36)):
            tr([(x - .07, y + .07), (x + .05, y - .07)], L * .7)
    elif nom == "barillet":
        forme(cercle(1.0)); [O(.58 * math.cos(a), .58 * math.sin(a), .21) for a in np.arange(6) * math.pi / 3 + .3]; O(0, 0, .12)
    elif nom == "spirale":
        a = np.linspace(0, 5.0 * math.pi, 40); tr(np.stack([np.cos(a), np.sin(a)], 1) * (a / a[-1])[:, None])
    elif nom == "smiley":
        forme(cercle(1.0)); tr([(-.33, .44), (-.33, .14)], L * 1.3); tr([(.33, .44), (.33, .14)], L * 1.3); tr(cercle(.58, 10, (0, 0), math.pi * 1.10, math.pi * 1.90))
    elif nom == "couronne":
        forme(COURONNE)
    elif nom == "soleil":
        forme(cercle(.52)); [tr([(.74 * math.cos(a), .74 * math.sin(a)), (1.08 * math.cos(a), 1.08 * math.sin(a))]) for a in np.arange(8) * math.pi / 4 + .2]
    elif nom == "avion":
        [forme(q) for q in AVION]
    elif nom == "fusee":
        forme([(.28, -.15), (.74, -.78), (.22, -.58)]); forme([(-.28, -.15), (-.74, -.78), (-.22, -.58)]); forme(FUSEE); O(0, .22, .17); tr([(-.14, -.80), (0, -1.12), (.14, -.80)])
    elif nom == "botte":
        forme(BOTTE); tr([(-.40, .70), (.23, .64)])
    elif nom == "serpent":
        gros([SERPENT], [np.linspace(.08, .36, len(SERPENT))]); O(.86, .38, .07); tr([(1.02, .44), (1.24, .60)], L * .8)
    elif nom == "champi":
        forme(PIED); forme(CHAMPI); O(-.42, .28, .17); O(.12, .58, .18); O(.52, .18, .14)
    elif nom == "planete":
        forme(cercle(.68)); tr(cercle(1.0, 24, (0, 0), math.pi * .93, math.pi * 2.07) * (1.35, .40))
    elif nom == "fleche":
        tr(lisse([(-1, -.4), (-.3, .2), (.75, .1)])); tr([(.38, .5), (.85, .08), (.36, -.28)])
    elif nom == "croix":
        tr([(-.7, -.7), (.7, .7)]); tr([(-.7, .7), (.7, -.7)])
    elif nom == "point":
        T.rond(c, e, ENCRE, rug=0.33, h=0.0016)
    elif nom == "fluo":                                       # coup de surligneur
        P = f([(-1.0, -.10), (-.3, .06), (.35, -.08), (1.0, .08)]); T.trait(P, L * 2.6, fond, rug=0.45, op=0.72, flou=3)


def Doodle(s, seed=3):
    rng = np.random.default_rng(seed); D, G = lames()
    LISTES = ([("chapeau", .205, .038, .118, -7, JAUNE), ("etoile_pleine", .215, -.100, .040, 10), ("eclair", .366, .046, .080, -14, JAUNE), ("cactus", .505, .020, .116, 6), ("smiley", .705, .050, .084, -10), ("croix", .585, -.092, .026, 0), ("fleche", .735, -.082, .060, 0),
               ("fantome", .895, .035, .102, 8), ("point", .600, .112, .012), ("etoile", 1.050, .072, .072, 12, JAUNE), ("barillet", 1.045, -.078, .070, 0), ("coeur", 1.175, .060, .050, -10, ROUGE), ("fusee", 1.325, .072, .084, 66), ("eclair", 1.445, -.040, .072, 18), ("point", 1.375, -.120, .012), ("point", 1.330, -.128, .009),
               ("etoile", 1.560, .012, .046, 5), ("croix", 1.650, -.012, .020, 0), ("point", .985, -.028, .011), ("point", .805, .118, .010), ("point", .420, -.060, .011), ("point", 1.465, .070, .010)],
              [("barillet", .150, .022, .100, 0), ("eclair", .305, .048, .098, 12, JAUNE), ("etoile_pleine", .300, -.095, .042, 0), ("champi", .470, .028, .100, -6), ("couronne", .672, -.012, .092, -4, JAUNE), ("coeur", .672, .108, .034, 8, ROUGE), ("botte", .860, .024, .108, -6), ("planete", 1.000, .080, .056, 14, JAUNE),
               ("flamme", 1.045, -.062, .070, 0, ROUGE), ("avion", 1.170, .072, .088, 18), ("etoile", 1.325, .076, .062, 6), ("soleil", 1.440, -.030, .078, 0), ("croix", .565, -.092, .024, 0), ("point", .385, -.062, .012), ("point", .575, .072, .011), ("etoile_pleine", 1.450, .080, .030, 0), ("etoile", 1.570, .014, .042, 0), ("croix", 1.655, -.012, .018, 0), ("point", .775, .050, .011)])
    for T, LST in zip((D, G), LISTES):
        T.fond(PAPIER, 0.0, 0.42)
        for h in np.arange(-0.15, 0.2, 0.060):
            T.trait([T.place(-0.05, h), T.place(2.0, h)], 0.0070, (96, 144, 214), op=0.8)
        T.trait([T.place(0.046, -0.3), T.place(0.050, 0.3)], 0.012, (222, 44, 62), op=0.95)
        for d in LST:
            griffonner(T, rng, *d)
    s.toile_lame(D, G); g = (s.bruit(0.004, 2, 44) - 0.5) + 0.8 * (s.bruit(0.03, 3, 45) - 0.5); s.h += s.lame * g * 0.00025; s.col[:, 0] += s.lame * (s.bruit(0.25, 3, 46) - 0.5) * 0.035
    # le manche est un crayon : bois peint en jaune à six pans, marquage vert, bague de métal, gomme rose
    m = s.est("Noir_Virole", "Noir_Strie_Bloc"); s.pose(m, (252, 186, 18), 0.0, 0.34); pan = np.abs(((s.theta / (math.pi / 3)) % 1) - 0.5); s.col[:, 0] -= m * 0.045 * (1 - doux(pan, 0.02, 0.10)); s.h -= m * 0.003 * (1 - doux(pan, 0.0, 0.05))
    s.pose(s.est("Noir_Virole") * (1 - doux(np.abs(s.pos[:, 1] + 0.292), 0.014, 0.016)), (36, 37, 48), 0.0, 0.34); s.pose(s.est("Noir_Ame"), (120, 66, 14), 0.0, 0.5); s.pose(s.est("Fonce_Plaquette"), (20, 116, 82), 0.0, 0.34)
    s.pose(s.est("Bordeaux_Garde", "Bordeaux_Anneau"), (226, 34, 48), 0.0, 0.30)
    v = s.est("Noir_Arriere"); s.acier(v, (196, 204, 200), 0.33, 0.4); q = 0.5 + 0.5 * np.cos(s.pos[:, 1] * 2 * math.pi / 0.026); s.h += v * 0.0045 * q; s.pose(v * (1 - doux(q, 0.05, 0.35)) * 0.8, (28, 128, 92), 0.6, 0.36)
    r = s.est("Noir_Strie_Pommeau", "Bordeaux_Capot", "Bordeaux_Bride", "Bordeaux_Ergot"); s.pose(r, (248, 118, 134), 0.0, 0.62); s.relief_grain(0.012, 0.0005, r); s.acier(s.est("Acier_Vis"), (236, 200, 130))
    s.pose(s.est("Bordeaux_Bride") * doux(s.bruit(0.06, 3, 50), .45, .60) * .5, (120, 90, 104), 0.0, 0.7)        # gomme qui a servi
    s.creux((70, 34, 16), 0.45, ~s.lame); s.aretes((236, 196, 140), 0.75, m, 0.0, 0.5, (0.50, 0.34)); s.mat(0.76, 0.90); s.fil_poli(0.030, trait=(0.009, ENCRE, 0.0, 0.8))


# ================================================================== K_Wildflower
def Wildflower(s, seed=5):
    rng = np.random.default_rng(seed); D, G = lames(1500); VEG = ("feuille", "fougere", "lavande", "feuille")
    b = s.bruit(0.30, 3, 31); s.pose(np.ones(s.N), rampe(b, [(0.2, (2, 6, 66)), (0.55, (3, 14, 106)), (0.9, (8, 34, 146))]), 0.0, 0.25)
    k = bruit(s.pos / 0.0085, 3); s.pose(doux(k, 0.90, 0.97) * 0.8, (236, 198, 120), 0.6, 0.33)                                           # poussière d'or dans le vernis
    L1 = [("fougere", .02, -.055, .34, -3), ("fougere", .02, .110, .26, -8), ("fougere", .30, -.100, .22, 4), ("feuille", .33, .015, .17, 12), ("lavande", .46, .115, .34, -2), ("fougere", .78, -.030, .36, -4), ("feuille", .90, .050, .16, 24), ("feuille", 1.02, .100, .15, 10), ("feuille", 1.10, -.105, .15, -8), ("lavande", 1.21, .070, .33, -10), ("fougere", 1.38, -.055, .30, 6), ("feuille", 1.17, -.035, .11, -150),
          ("coquelicot", .195, .028, .118, 20), ("marguerite", .440, -.040, .092, 0), ("bouton", .340, .098, .046, 10), ("bleuet", .640, .038, .102, 0), ("cosmos", .805, -.058, .076, 10), ("bouton", .795, .082, .050, 0), ("coquelicot", .985, .030, .098, 80), ("marguerite", 1.140, .062, .072, 0), ("bleuet", 1.105, -.085, .058, 0), ("bouton", 1.270, .078, .046, 30), ("cosmos", 1.440, .012, .074, 0), ("marguerite", 1.572, -.006, .048, 0), ("bouton", 1.678, -.012, .026, 0), ("bouton", .585, -.092, .030, 50)]
    L2 = [(a, b, c, d, e) for a, b, c, d, e in L1]; ech = {"coquelicot": "cosmos", "cosmos": "bleuet", "bleuet": "coquelicot", "marguerite": "marguerite", "bouton": "bouton"}
    L2 = [(ech.get(a, a), b, c, d * (1.0 if a in VEG else {"cosmos": 1.0, "bleuet": .98, "coquelicot": 1.08}.get(ech.get(a), 1.0)), e) for a, b, c, d, e in L2]            # l'autre face : mêmes places, autres fleurs
    for T, L in ((D, L1), (G, L2)):
        fleurs(T, rng, [(a, b, c, d, ((180 - e) if T.sens < 0 else e) if a in VEG else e) for a, b, c, d, e in L])
    s.toile_lame(D, G); M = manche(1500); M.place = lambda t, h: (t, h); M.sens = 1; LM = []; Q = PERIODE
    for i, (x, y) in enumerate([(-.330, .10), (-.330, .43), (-.330, .77), (-.155, .25), (-.155, .60), (-.155, .93), (.0, .08), (.0, .43), (.0, .76), (.165, .25), (.165, .60), (.165, .93), (.325, .08), (.325, .43), (.325, .76), (.462, .25), (.462, .60), (.462, .93), (.600, .08), (.600, .43), (.600, .76)]):
        LM.append((VEG[i % 4 if i % 4 != 2 else 1], x - .02, y * Q + .05, .20, 20 + 70 * i))
        LM.append((("coquelicot", "marguerite", "bleuet", "bouton", "cosmos")[(i * 2) % 5], x, y * Q, (.092, .080, .090, .056, .076)[(i * 2) % 5], i * 37))
    LM.sort(key=lambda q: q[0] not in VEG); fleurs(M, rng, LM); s.toile_manche(M, s.est(*CORPS_MANCHE))
    metal_uni(s, s.est(*P_METAL, "Fonce_Plaquette"), LAITON, 1.0, 0.34, (255, 226, 160), (60, 34, 14)); s.acier(s.est("Acier_Vis"), (236, 200, 130)); s.pose(s.est("Noir_Ame"), (12, 18, 58), 0, 0.4, 0.0)
    s.creux((4, 5, 26), 0.5, s.est(*P_MANCHE)); s.mat(0.56, 0.70); s.fil_poli(0.030, trait=(0.008, LAITON, 1.0, 0.34))
