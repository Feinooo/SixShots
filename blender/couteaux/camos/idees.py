# -*- coding: utf-8 -*-
"""
SIX SHOTS, camouflages du Classic : les IDÉES (une fonction par camouflage).   python -I idees.py <pas> <dossier> <Nom> [<Nom> ...]
Chaque fonction reçoit une Peinture vide et habille le couteau entier ; le fil reste en acier poli.
"""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motifs import *
P_MANCHE = ("Noir_Virole", "Noir_Ame", "Noir_Strie_Bloc", "Noir_Arriere", "Noir_Strie_Pommeau", "Fonce_Plaquette", "Acier_Vis")
P_METAL = ("Bordeaux_Garde", "Bordeaux_Anneau", "Bordeaux_Capot", "Bordeaux_Bride", "Bordeaux_Ergot")


def metal_uni(s, m, coul, met=1.0, rug=0.36, usure=None, creux=(20, 18, 22), g=11, brosse=0.05):
    b = s.bruit(0.05, 3, g, (1, 1, 1)); c = L8(coul)[None] + np.stack([(b - 0.5) * brosse, 0 * b, 0 * b], 1)
    s.pose(m, c.astype(np.float32), met, rug + (b - 0.5) * 0.10, 0.0); s.creux(creux, 0.55, m)
    if usure:
        s.aretes(usure, 0.75, m, 1.0, 0.33)


# ================================================================== OIL SLICK
# les couleurs d'une nappe d'essence, dans leur vrai ordre quand le film s'épaissit (Newton) : noir, bronze, or, rose, violet, bleu, turquoise, vert, or, rose
NAPPE = [(0.00, (30, 30, 42)), (0.10, (44, 36, 46)), (0.17, (150, 92, 34)), (0.23, (246, 178, 52)), (0.31, (238, 66, 110)), (0.40, (150, 36, 190)), (0.50, (48, 60, 226)), (0.60, (14, 150, 236)),
         (0.69, (16, 214, 190)), (0.78, (130, 226, 84)), (0.86, (255, 206, 60)), (0.94, (250, 96, 130)), (1.00, (176, 60, 200))]


def OilSlick(s):
    noir = (38, 39, 50); s.pose(np.ones(s.N), noir, 0.80, 0.34)
    # la nappe coule vers la pointe : grandes langues étirées, tordues en douceur ; le noir du métal reste visible entre elles
    p = s.pos * np.array((0.5, 1.0, 2.1)) / 0.62; p = tordre(p, 0.55, 3, 2); e = bruit(p, 8) * 0.72 + bruit(p * 2.1 + 5, 9) * 0.28
    e = np.clip((e - 0.5) * 2.0 + 0.36, 0, 1.0); fin = (bruit(tordre(s.pos * np.array((1, 1, 2.4)) / 0.13, 0.5, 21), 5) - 0.5) * 0.05
    e = np.clip(e + fin * doux(e, 0.1, 0.3), 0, 1); c = rampe(e, NAPPE); c[:, 0] *= 0.94; on = 0.0022 * bruit(s.pos * np.array((1, 1, 2)) / 0.16, 33)
    m = s.lame | s.est(*P_METAL, "Noir_Strie_Pommeau", "Noir_Virole", "Noir_Arriere"); s.pose(m, c, 0.92, 0.32); s.h += m * on
    # manche : caoutchouc noir quadrillé, l'huile a débordé sur quelques blocs
    b = s.est("Noir_Strie_Bloc", "Noir_Ame", "Fonce_Plaquette"); s.pose(b, (46, 47, 58), 0.0, 0.58)
    q = np.abs(np.sin((s.theta * R_MANCHE + s.pos[:, 1]) * math.pi / 0.016)) * np.abs(np.sin((s.theta * R_MANCHE - s.pos[:, 1]) * math.pi / 0.016)); s.h += s.est("Noir_Strie_Bloc") * 0.0030 * np.sqrt(q)
    s.creux((14, 14, 22), 0.6, ~s.lame); s.aretes((170, 174, 196), 0.45, m, 1.0, 0.33); s.acier(s.est("Acier_Vis"), (190, 194, 204))
    s.fil_poli(0.030)


# ================================================================== DAZZLE
VIOLET, CANARD, CORAIL, CREME, NUIT = (92, 40, 178), (0, 150, 158), (255, 98, 78), (246, 238, 222), (30, 24, 58)


def bandes(T, P, ang, per, part, A, B, dec=0.0, courbe=None, ra=0.36, rb=0.36, ma=0.0, mb=0.0):
    """facette P couverte de bandes A / B ; ang en degrés, per = période (studs), part = part de A ; courbe = centre des arcs"""
    a = math.radians(ang)

    def fn(X, Y, sd):
        u = (np.hypot(X - courbe[0], Y - courbe[1]) if courbe else X * math.cos(a) + Y * math.sin(a)) / per + dec; f = np.abs((u - np.floor(u)) - 0.5) * per
        w = doux(part * per / 2 - f, -T.px, T.px); c = L8(B) + (L8(A) - L8(B)) * w[..., None]
        return dict(coul=c.astype(np.float32), rug=rb + (ra - rb) * w, met=mb + (ma - mb) * w, h=0.0022 * w)
    T.poly(P, fn=fn, flou=1.0)


def Dazzle(s):
    D, G = lames()
    for T in (D, G):
        T.fond(CREME, 0.0, 0.36); k = T.sens; pl = T.place
        F = lambda *q: [pl(t, h) for t, h in q]
        bandes(T, F((-0.1, -0.3), (-0.1, 0.3), (0.20, 0.3), (0.44, -0.3)), 90 - k * 62, 0.120, 0.52, VIOLET, CREME, 0.1)
        bandes(T, F((0.20, 0.3), (0.44, -0.3), (0.86, -0.3), (0.52, 0.3)), 90 + k * 28, 0.105, 0.50, NUIT, CANARD, 0.2)
        bandes(T, F((0.52, 0.3), (0.86, -0.3), (1.02, -0.3), (0.98, 0.3)), 90 - k * 78, 0.130, 0.55, CORAIL, CREME, 0.35)
        bandes(T, F((0.98, 0.3), (1.02, -0.3), (1.52, -0.3), (1.24, 0.3)), 90 + k * 48, 0.115, 0.50, VIOLET, CANARD, 0.0)
        bandes(T, F((1.24, 0.3), (1.52, -0.3), (2.0, -0.3), (2.0, 0.3)), 90 - k * 40, 0.120, 0.55, CORAIL, NUIT, 0.15)
        bandes(T, F((0.30, -0.02), (0.92, 0.11), (0.70, -0.30)), 90 - k * 8, 0.075, 0.5, CREME, CORAIL, 0.3)
        bandes(T, F((1.10, 0.06), (1.62, -0.02), (1.20, -0.30)), 90 - k * 70, 0.080, 0.5, CREME, VIOLET, 0.3)
    s.toile_lame(D, G)
    M = manche(); M.fond(CREME, 0, 0.42); z = PERIODE / 4
    for i, (A, B, sg) in enumerate(((VIOLET, CREME, 1), (NUIT, CANARD, -1), (CORAIL, CREME, 1), (VIOLET, CANARD, -1))):
        a = math.degrees(math.atan(sg * 0.9)); per = PERIODE / 5 * abs(math.sin(math.radians(a))); x0 = -0.44 + i * 0.30
        bandes(M, [(x0, -0.1), (x0 + 0.30, -0.1), (x0 + 0.30, PERIODE + 0.1), (x0, PERIODE + 0.1)], a, per, 0.5, A, B, 0.0, None, 0.42, 0.42)
    s.toile_manche(M, s.est(*P_MANCHE)); g = s.est("Bordeaux_Garde", "Bordeaux_Capot"); s.pose(g, CORAIL, 0.0, 0.36); s.pose(s.est("Bordeaux_Anneau", "Bordeaux_Bride", "Bordeaux_Ergot"), VIOLET, 0.0, 0.36)
    s.pose(s.est("Fonce_Plaquette"), NUIT, 0.0, 0.4); s.acier(s.est("Acier_Vis"))
    s.creux((24, 16, 50), 0.55, ~s.lame); s.aretes((206, 210, 220), 0.9, ~s.lame, 1.0, 0.33, (0.50, 0.36), 0.7)
    s.fil_poli(0.032, trait=(0.010, NUIT, 0.0, 0.4))


# ================================================================== DOODLE
ENCRE, PAPIER = (24, 24, 34), (250, 249, 244)


def Doodle(s, seed=3):
    rng = np.random.default_rng(seed); D, G = lames()
    J, R, B = (255, 214, 40), (232, 48, 56), (40, 96, 220)

    def dessin(T, nom, t, h, e, rot=0.0, L=0.017, fond=None):
        c = T.place(t, h); r = math.radians(rot); f = lambda q, m=1.0: pose2(np.asarray(q, np.float32) + rng.normal(0, 0.018, np.shape(q)), c, e * m, r)
        fnd = fond or PAPIER; k = dict(coul=ENCRE, rug=0.34, dh=0.0014); tr = lambda q, l=L, **x: T.trait(f(q), l, **{**k, **x})
        plein = lambda q, col=ENCRE: T.poly(f(q), col, rug=0.36)

        def forme(q, col=fnd):
            T.poly(f(q), col, rug=0.42); tr(chemin(q, q[:1]))
        if nom == "etoile":
            forme(etoile(5, 0.45))
        elif nom == "etoile_pleine":
            plein(etoile(5, 0.45))
        elif nom == "eclair":
            forme(ECLAIR)
        elif nom == "coeur":
            forme(COEUR)
        elif nom == "flamme":
            forme(FLAMME); tr([(-0.1, -0.6), (-0.22, -0.3), (0.0, 0.1), (0.2, -0.35)])
        elif nom == "fantome":
            forme(FANTOME)
            for x in (-0.26, 0.26):
                T.rond(f([(x, 0.25)])[0], 0.13 * e, ENCRE)
            T.rond(f([(0, -0.12)])[0], 0.12 * e, ENCRE)
        elif nom == "chapeau":
            forme(CALOTTE); forme(BORD); tr([(-0.48, 0.02), (0, -0.08), (0.48, 0.02)], L * 2.2)
        elif nom == "cactus":
            for q, l in zip(CACTUS, CACTUS_L):
                T.trait(f(q), l * e + 2 * L, **k)
            for q, l in zip(CACTUS, CACTUS_L):
                T.trait(f(q), l * e, fnd, rug=0.42)
            for x, y in ((0, 0.45), (0.05, 0.05), (-0.05, -0.35), (0.04, -0.72), (-0.56, 0.12), (0.54, 0.34)):
                tr([(x - 0.07, y + 0.05), (x, y - 0.05), (x + 0.07, y + 0.05)], L * 0.7)
        elif nom == "barillet":
            forme(cercle(1.0))
            for i in range(6):
                a = i * math.pi / 3 + 0.3; T.rond(f([(0.58 * math.cos(a), 0.58 * math.sin(a))])[0], 0.22 * e, ENCRE)
            T.rond(f([(0, 0)])[0], 0.12 * e, ENCRE)
        elif nom == "spirale":
            a = np.linspace(0, 5.2 * math.pi, 46); tr(np.stack([np.cos(a), np.sin(a)], 1) * (a / a[-1])[:, None])
        elif nom == "smiley":
            forme(cercle(1.0))
            for x in (-0.33, 0.33):
                tr([(x, 0.42), (x, 0.12)], L * 1.3)
            tr(cercle(0.58, 10, (0, 0), math.pi * 1.12, math.pi * 1.88))
        elif nom == "couronne":
            forme(COURONNE)
        elif nom == "soleil":
            forme(cercle(0.52))
            for i in range(9):
                a = i * 2 * math.pi / 9; tr([(0.72 * math.cos(a), 0.72 * math.sin(a)), (1.05 * math.cos(a), 1.05 * math.sin(a))])
        elif nom == "nuage":
            for l, col in ((L, ENCRE), (0, fnd)):
                for x, y, q in NUAGE:
                    T.rond(f([(x, y)])[0], q * e + l, col, rug=0.4)
        elif nom == "avion":
            for q in AVION:
                forme(q)
        elif nom == "fusee":
            forme(np.array([(0.30, -0.2), (0.72, -0.75), (0.25, -0.55)])); forme(np.array([(-0.30, -0.2), (-0.72, -0.75), (-0.25, -0.55)])); forme(FUSEE); T.rond(f([(0, 0.25)])[0], 0.16 * e, ENCRE); tr([(-0.12, -0.72), (0, -1.05), (0.12, -0.72)])
        elif nom == "botte":
            forme(BOTTE); tr([(-0.4, 0.72), (0.24, 0.66)])
        elif nom == "fer":
            T.trait(f(FER), 0.34 * e + 2 * L, **k); T.trait(f(FER), 0.34 * e, fnd, rug=0.42)
            for q in reechantillonne(FER, 0.44)[1:-1]:
                T.rond(f([q])[0], 0.06 * e + 0.003, ENCRE)
        elif nom == "serpent":
            T.trait(f(SERPENT), np.linspace(0.10, 0.34, len(SERPENT)) * e + 2 * L, **k); T.trait(f(SERPENT), np.linspace(0.10, 0.34, len(SERPENT)) * e, fnd, rug=0.42); T.rond(f([(0.88, 0.36)])[0], 0.06 * e + 0.002, ENCRE); tr([(0.98, 0.48), (1.16, 0.62)], L * 0.8)
        elif nom == "champi":
            forme(PIED); forme(CHAMPI)
            for x, y, q in ((-0.42, 0.28, 0.17), (0.12, 0.58, 0.18), (0.52, 0.18, 0.14)):
                T.rond(f([(x, y)])[0], q * e, ENCRE)
        elif nom == "planete":
            tr(cercle(1.0, 30) * (1.25, 0.36)); forme(cercle(0.66)); tr(cercle(1.0, 14, (0, 0), math.pi * 1.02, math.pi * 1.98) * (1.25, 0.36))
        elif nom == "morpion":
            for q in ([(-0.35, -0.9), (-0.3, 0.9)], [(0.32, -0.9), (0.35, 0.9)], [(-0.9, 0.3), (0.9, 0.35)], [(-0.9, -0.35), (0.9, -0.3)]):
                tr(q)
            tr([(-0.8, 0.8), (-0.5, 0.5)]); tr([(-0.5, 0.8), (-0.8, 0.5)]); tr(cercle(0.2, 12)); tr([(0.5, -0.5), (0.85, -0.85)]); tr([(0.85, -0.5), (0.5, -0.85)])
        elif nom == "fleche":
            tr(lisse([(-1, -0.4), (-0.3, 0.2), (0.75, 0.1)])); tr([(0.38, 0.5), (0.85, 0.08), (0.36, -0.28)])
        elif nom == "croix":
            tr([(-0.7, -0.7), (0.7, 0.7)]); tr([(-0.7, 0.7), (0.7, -0.7)])
        elif nom == "point":
            T.rond(c, e, ENCRE)
        elif nom == "zigzag":
            tr([(-1, -0.3), (-0.6, 0.3), (-0.2, -0.3), (0.2, 0.3), (0.6, -0.3), (1, 0.3)])
    LISTES = ([("chapeau", .17, .035, .115, -8, J), ("etoile_pleine", .335, -.085, .052, 10), ("eclair", .375, .075, .078, -15, J), ("cactus", .52, .01, .118, 6), ("point", .44, -.10, .013), ("smiley", .705, .055, .082, -10), ("croix", .645, -.095, .030, 0),
               ("fleche", .80, -.08, .060, 0), ("fantome", .90, .035, .098, 8), ("etoile", 1.055, .075, .070, 12, J), ("barillet", 1.045, -.075, .070, 0), ("coeur", 1.165, .055, .050, -12, R), ("fusee", 1.30, .075, .085, 62), ("spirale", 1.10, -.0, .022, 0),
               ("eclair", 1.445, -.03, .070, 20), ("etoile_pleine", 1.415, .085, .036, 0), ("zigzag", 1.36, -.125, .050, 6), ("etoile", 1.56, .02, .045, 5), ("croix", 1.65, -.01, .022, 0), ("point", .60, .115, .012), ("point", .985, -.02, .012), ("point", 1.50, .055, .010), ("point", .255, .125, .010)],
              [("barillet", .15, .02, .098, 0), ("eclair", .30, .05, .095, 12, J), ("etoile_pleine", .29, -.095, .045, 0), ("champi", .46, .03, .098, -6), ("serpent", .66, -.055, .090, 0), ("planete", .66, .085, .062, 16, J), ("botte", .86, .02, .110, -6), ("coeur", .985, .085, .046, 10, R),
               ("flamme", 1.02, -.045, .080, 0, J), ("avion", 1.17, .075, .085, 20), ("etoile", 1.33, .075, .064, 6), ("soleil", 1.445, -.03, .075, 0), ("morpion", 1.33, -.0, .0001, 0), ("fleche", .80, .10, .035, 160), ("croix", .56, -.095, .026, 0), ("point", .385, -.06, .013), ("point", .57, .06, .012),
               ("etoile_pleine", 1.45, .085, .032, 0), ("etoile", 1.575, .02, .040, 0), ("spirale", 1.10, -.085, .034, 0), ("croix", 1.655, -.01, .020, 0), ("point", .76, .03, .012)])
    for T, LST in zip((D, G), LISTES):
        T.fond(PAPIER, 0.0, 0.42)
        for h in np.arange(-0.15, 0.2, 0.062):       # lignes du cahier
            T.trait([T.place(-0.05, h), T.place(2.0, h)], 0.006, (150, 188, 232), op=0.75)
        T.trait([T.place(0.048, -0.3), T.place(0.052, 0.3)], 0.010, (240, 92, 104), op=0.9)
        for d in LST:
            dessin(T, *d[:5], fond=d[5] if len(d) > 5 else None)
    s.toile_lame(D, G)
    # le manche est un crayon : bois peint en jaune, bague de métal, gomme rose
    jaune = (250, 186, 22); m = s.est("Noir_Virole", "Noir_Strie_Bloc", "Noir_Ame"); s.pose(m, jaune, 0.0, 0.36); s.pose(s.est("Noir_Ame"), (196, 122, 12), 0.0, 0.5)
    g = s.est("Bordeaux_Garde", "Bordeaux_Anneau"); s.pose(g, (30, 31, 40), 0.0, 0.34)
    v = s.est("Noir_Arriere"); s.acier(v, (178, 200, 178), 0.34, 0.4); s.h += v * 0.004 * np.sin(s.pos[:, 1] * 2 * math.pi / 0.028)
    r = s.est("Noir_Strie_Pommeau", "Bordeaux_Capot", "Bordeaux_Bride", "Bordeaux_Ergot"); s.pose(r, (246, 122, 132), 0.0, 0.62); s.relief_grain(0.02, 0.003, r); s.pose(s.est("Fonce_Plaquette"), (30, 31, 40), 0, 0.4); s.acier(s.est("Acier_Vis"))
    s.creux((60, 34, 20), 0.45, ~s.lame); s.aretes((232, 190, 130), 0.7, m, 0.0, 0.5)
    s.fil_poli(0.030, trait=(0.007, ENCRE, 0.0, 0.4))


# ================================================================== WILDFLOWER
LAITON = (214, 170, 92)


def petale(l, w, pointe=0.0, n=7):
    """pétale couché le long de +X, de 0 à l ; pointe = 0 rond, 1 pointu"""
    q = [(0, 0), (l * 0.35, w * 0.42), (l * 0.75, w * 0.5), (l * 0.97, w * 0.28 * (1 - pointe)), (l, 0)]; return lisse(q + [(x, -y) for x, y in q[-2:0:-1]], n, True)


def fleurs(T, rng, liste):
    """liste de (type, t, h, taille, rotation) ; chaque pétale : dégradé, nervures, bord plus sombre, léger relief"""
    def pet(P, c, r0, r1, A, B, nerv=0.10, h=0.004, z=0.0, op=1.0):
        c = np.asarray(c, np.float32); ph = rng.random() * 9

        def fn(X, Y, sd):
            q = np.clip((np.hypot(X - c[0], Y - c[1]) - r0) / (r1 - r0), 0, 1); a = np.arctan2(Y - c[1], X - c[0]); k = L8(A) + (L8(B) - L8(A)) * doux(q, 0.05, 0.95)[..., None]
            v = np.sin(a * 46 + ph + 2.0 * np.sin(q * 5)) * nerv * (0.4 + 0.6 * q); b = doux(-sd, 0, 0.010); k = k + np.stack([v * 0.35 - (1 - b) * 0.09, 0 * v, 0 * v], -1)
            return dict(coul=k.astype(np.float32), rug=0.34, met=0.0, h=z + h * (0.3 + 0.7 * b) + v * 0.004)
        T.ombre(P, 0.004 * T.sens, -0.005, 0.010, 0.40, (4, 6, 26)); T.poly(P, fn=fn, flou=1.0, op=op)
    for typ, t, hh, e, rot in liste:
        c = np.array(T.place(t, hh), np.float32); r = math.radians(rot); pl = lambda q, a: pose2(q, c, 1.0, a)
        if typ == "coquelicot":
            for i, a in enumerate((0.4, 3.5, 1.9, 5.1)):
                q = lisse([(0, 0), (e * .45, e * .62), (e * .85, e * .55), (e * 1.02, e * .18), (e * .95, -e * .05), (e * 1.0, -e * .30), (e * .80, -e * .60), (e * .42, -e * .60)], 5, True); pet(pl(q * (1 + rng.normal(0, .02, q.shape)), r + a), c, 0, e, (196, 14, 24), (255, 84, 44), 0.09, 0.005, 0.001 * i)
            for i in range(4):
                a = r + (0.4, 3.5, 1.9, 5.1)[i]; T.rond(c + e * .27 * np.array((math.cos(a), math.sin(a))), e * .17, (34, 10, 40), op=0.85, flou=4)
            for i in range(16):
                a = i * 0.393 + rng.random() * .2; q = e * (.26 + .06 * rng.random()); T.rond(c + q * np.array((math.cos(a), math.sin(a))), e * .035 + .001, (24, 12, 34), dh=0.002)
            T.rond(c, e * .15, (120, 150, 84), rug=0.4, dh=0.004, bombe=True)
        elif typ == "marguerite":
            n = 15
            for i in range(n):
                a = r + i * 2 * math.pi / n + rng.normal(0, .05); pet(pl(petale(e * rng.uniform(.92, 1.04), e * .30, .2, 4), a), c, 0, e, (206, 204, 226), (255, 253, 246), 0.05, 0.004, 0.0004 * (i % 3))
            T.rond(c, e * .30, (246, 168, 16), rug=0.45, dh=0.006, bombe=True)
            for i in range(22):
                a, q = i * 2.4, e * .27 * math.sqrt((i + .5) / 22); T.rond(c + q * np.array((math.cos(a), math.sin(a))), e * .036, (255, 214, 60), dh=0.0012)
        elif typ == "bleuet":
            for i in range(10):
                a = r + i * 2 * math.pi / 10 + rng.normal(0, .07); l = e * rng.uniform(.9, 1.05); q = np.array([(0, 0), (l * .45, l * .10), (l * .82, l * .30), (l * .86, l * .14), (l, l * .13), (l * .92, 0), (l, -l * .13), (l * .86, -l * .14), (l * .82, -l * .30), (l * .45, -l * .10)], np.float32)
                pet(pl(q, a), c, 0, e, (52, 74, 230), (128, 172, 255), 0.05, 0.004, 0.0005 * (i % 2))
            for i in range(12):
                a = i * .52; T.trait([c + e * .08 * np.array((math.cos(a), math.sin(a))), c + e * .32 * np.array((math.cos(a), math.sin(a)))], e * .05, (138, 60, 206), dh=0.002)
            T.rond(c, e * .12, (92, 34, 150), dh=0.003)
        elif typ == "bouton":
            for i in range(5):
                a = r + i * 2 * math.pi / 5; pet(pl(petale(e, e * 1.05, 0, 5), a), c, 0, e, (250, 160, 0), (255, 224, 44), 0.05, 0.005, 0.0006 * (i % 2))
            T.rond(c, e * .24, (190, 150, 10), dh=0.004, bombe=True)
            for i in range(10):
                a = i * .63; T.rond(c + e * .30 * np.array((math.cos(a), math.sin(a))), e * .05, (255, 240, 120), dh=0.001)
        elif typ == "cosmos":
            for i in range(8):
                a = r + i * 2 * math.pi / 8; l = e; q = lisse([(0, 0), (l * .5, l * .24), (l * .9, l * .27), (l, l * .12), (l * .94, 0), (l, -l * .12), (l * .9, -l * .27), (l * .5, -l * .24)], 4, True); pet(pl(q, a), c, 0, e, (214, 40, 128), (255, 156, 200), 0.07, 0.004, 0.0005 * (i % 2))
            T.rond(c, e * .19, (250, 190, 30), dh=0.005, bombe=True)
        elif typ in ("tige", "feuille", "fougere", "lavande", "ombelle"):
            d = np.array((math.cos(r), math.sin(r)), np.float32); n = np.array((-d[1], d[0]), np.float32); cb = e * 0.12 * (1 if rng.random() > .5 else -1)
            A = bez(c, c + d * e * .5 + n * cb, c + d * e, n=16); vert, clair = ((44, 132, 84), (124, 196, 112)) if typ != "fougere" else ((40, 120, 96), (96, 184, 140))
            T.trait(A, np.linspace(.010, .005, len(A)), vert, rug=0.36, dh=0.002)
            if typ == "feuille":
                pet(pl(petale(e, e * .36, .9, 6), r), c, 0, e, vert, clair, .08, .003); T.trait([c, c + d * e * .92], .004, (190, 226, 160), op=.8)
            elif typ == "fougere":
                for i in range(3, 16):
                    k = (1 - i / 17) * e * .30
                    for sg in (-1, 1):
                        pet(pl(petale(k, k * .36, .6, 3), r + sg * 1.05) + A[i] - c, A[i], 0, k + 1e-4, vert, clair, .04, .002)
            elif typ == "lavande":
                for i in range(5, 16):
                    for sg in (-1, 0, 1):
                        q = A[i] + n * sg * e * .055 * (1.2 - i / 20); T.rond(q, e * .045, (128 + 5 * i, 70 + 5 * i, 214) if sg else (178, 130, 246), ell=.6, rot=r + sg * .7, dh=.004, bombe=True)
            elif typ == "ombelle":
                for i in range(9):
                    a = r + (i - 4) * .26; b = A[-1] + e * .42 * np.array((math.cos(a), math.sin(a))) * (1 - .05 * abs(i - 4)); T.trait([A[-1], b], .005, clair, dh=.001)
                    for j in range(7):
                        a2 = j * 1.05; T.rond(b + e * .062 * np.array((math.cos(a2), math.sin(a2))) * (j > 0), e * .036, (244, 244, 232), dh=.002, bombe=True)


def nuit_vernie(s, m, g=31):
    b = s.bruit(0.30, 3, g); c = rampe(b, [(0.2, (13, 20, 74)), (0.55, (20, 34, 112)), (0.9, (30, 58, 150))]); s.pose(m, c, 0.0, 0.26)
    k = bruit(s.pos / 0.0075, 3); s.pose(m * doux(k, 0.90, 0.96) * 0.55, (120, 160, 255), 0.0, 0.3)        # poussière brillante dans le vernis


def Wildflower(s, seed=5):
    rng = np.random.default_rng(seed); D, G = lames()
    nuit_vernie(s, np.ones(s.N, bool))
    L1 = [("fougere", .02, -.02, .34, 0), ("ombelle", .30, -.10, .26, 0), ("feuille", .34, .02, .17, 0), ("lavande", .42, .10, .34, 0), ("fougere", .80, -.02, .36, 0), ("feuille", .88, .06, .16, 0), ("ombelle", 1.0, .03, .26, 0), ("feuille", 1.10, -.10, .15, 0), ("lavande", 1.20, .06, .34, 0), ("fougere", 1.40, -.04, .30, 0),
          ("coquelicot", .20, .035, .118, 20), ("marguerite", .435, -.045, .092, 0), ("bouton", .335, .105, .044, 10), ("bleuet", .635, .035, .100, 0), ("cosmos", .80, -.065, .074, 10), ("bouton", .795, .085, .050, 0), ("coquelicot", .975, .035, .098, 80), ("marguerite", 1.135, .065, .070, 0), ("bleuet", 1.10, -.085, .056, 0), ("bouton", 1.27, .075, .046, 30), ("cosmos", 1.435, .015, .072, 0), ("marguerite", 1.57, -.01, .046, 0), ("bouton", 1.68, -.012, .026, 0)]
    for T, L in ((D, L1), (G, [(a, b, c, d, -e) for a, b, c, d, e in L1])):
        L = [(a, b, c, d, (180 - e if T.sens < 0 else e) if a in ("tige", "feuille", "fougere", "lavande", "ombelle") else e) for a, b, c, d, e in L]; fleurs(T, rng, L)
    s.toile_lame(D, G)
    M = manche(); LM = []
    for i, (x, y) in enumerate([(-.33, .08), (-.33, .36), (-.33, .64), (-.16, .22), (-.16, .52), (-.16, .80), (.0, .06), (.0, .36), (.0, .66), (.16, .22), (.16, .50), (.16, .80), (.32, .06), (.32, .36), (.32, .66), (.46, .22), (.46, .52), (.46, .80), (.60, .08), (.60, .36), (.60, .66)]):
        LM.append((("coquelicot", "marguerite", "bleuet", "bouton", "cosmos")[i % 5], x, y, (.085, .075, .085, .055, .070)[i % 5], i * 37))
    M.place = lambda t, h: (t, h); M.sens = 1; fleurs(M, rng, LM); s.toile_manche(M, s.est("Noir_Virole", "Noir_Strie_Bloc", "Noir_Arriere", "Noir_Strie_Pommeau"))
    g = s.est(*P_METAL, "Fonce_Plaquette"); metal_uni(s, g, LAITON, 1.0, 0.36, (255, 226, 160), (60, 34, 14)); s.acier(s.est("Acier_Vis"), (236, 200, 130)); s.pose(s.est("Noir_Ame"), (12, 18, 58), 0, 0.4)
    s.creux((6, 8, 34), 0.5, s.est(*P_MANCHE)); s.fil_poli(0.030, trait=(0.008, LAITON, 1.0, 0.34))


# ================================================================== DENIM
def Denim(s):
    D, G = lames(); or_ = (255, 150, 40); cuivre = (222, 128, 82)
    p = s.pos; r = np.where(s.lame, s.haut, s.theta * R_MANCHE); y = p[:, 1]
    d = (y * 0.75 + r * s.cote * 1.0) / 0.0105; k = 0.5 + 0.5 * np.sin(2 * math.pi * d); tr = bruit(plat(y / 0.006, r / 0.03), 4); ln = bruit(plat(y / 0.05, r / 0.004), 6)
    use = fbm(np.stack([p[:, 0] * 3, y / 0.25, r / 0.10], 1), 4, 12); c = rampe(np.clip(0.15 + 0.38 * k + 0.25 * (tr - .5) + 0.25 * (ln - .5) + 0.55 * (use - 0.42), 0, 1), [(0, (18, 26, 58)), (0.4, (38, 62, 118)), (0.75, (84, 122, 180)), (1, (186, 208, 232))])
    s.pose(np.ones(s.N), c, 0.0, 0.72, 0.0022 * k)
    for T in (D, G):
        F = lambda *q: np.array([T.place(t, h) for t, h in q], np.float32)

        def couture(P, L=0.030, w=0.0125, vide=0.013):
            P = reechantillonne(P, 0.004); n = int(round((L + vide) / 0.004)); m = int(round(L / 0.004)); T.trait(P, w * 1.9, (16, 24, 52), op=0.45, rug=0.75, dh=-0.002, flou=4)
            for i in range(0, len(P) - m, n):
                T.trait(P[i:i + m], w, or_, rug=0.55, dh=0.005, bombe=True)
        A = F((0.0, 0.052), (1.72, -0.018)); T.trait(A, 0.0045, (14, 20, 46), rug=0.8, dh=-0.003); couture(A + (0, 0.022)); couture(A + (0, -0.022))
        couture(F((0.12, -0.082), (1.02, -0.082))); (cy, cz), a, b, an = TROU
        o = [(1.256 + (a + .024) * math.cos(q), cz + (b + .024) * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 40)]
        for i in range(0, 39):
            u, v = o[i], ((1.256 + (o[i][0] - 1.256) * .72), cz + (o[i][1] - cz) * .62); T.trait(F(u, v), 0.0085, or_, rug=0.55, dh=0.005, bombe=True)
        q = lisse([(0.035, -0.135), (0.20, -0.14), (0.205, 0.035), (0.035, 0.035)], 1, True); T.ombre(F(*q), 0, -.006, .012, .6); T.poly(F(*q), (150, 84, 40), 0.0, 0.5, 0.006, arrondi=0.008); couture(F(*(list(q) + [q[0]])) * 1.0, 0.018, 0.008, 0.010)
        T.poly(pose2(etoile(5, .45), T.place(0.12, -0.05), .052), (92, 46, 20), rug=0.45, dh=-0.004)
        for t, h in ((0.265, 0.005), (1.50, -0.01)):
            T.ombre(pose2(cercle(1), T.place(t, h), .033), 0, -.004, .012, .7); T.rond(T.place(t, h), 0.032, cuivre, 1.0, 0.36, dh=0.010, bombe=True); T.rond(T.place(t, h), 0.014, (170, 84, 48), 1.0, 0.4, dh=-0.005)
    s.toile_lame(D, G)
    cu = s.est("Noir_Strie_Bloc", "Noir_Ame"); b = s.bruit(0.04, 4, 8); s.pose(cu, rampe(b, [(0.2, (116, 60, 26)), (0.8, (176, 104, 54))]), 0.0, 0.5); s.relief_grain(0.018, 0.005, cu)
    metal_uni(s, s.est(*P_METAL, "Fonce_Plaquette"), cuivre, 1.0, 0.36, (255, 190, 150), (60, 26, 12)); s.acier(s.est("Acier_Vis")); s.creux((20, 14, 20), 0.55, s.est(*P_MANCHE)); s.fil_poli(0.030)


# ================================================================== SUNBURST
def Sunburst(s):
    y, h = s.pos[:, 1], s.haut; lm = s.lame
    on = np.sin(2 * math.pi * (y + 0.05 * h + 0.03 * fbm(s.pos / 0.12, 2, 4)) / 0.050 + 5 * fbm(s.pos / 0.30, 2, 7)); on2 = np.sin(2 * math.pi * y / 0.021 + 7 * fbm(s.pos / 0.10, 2, 3))
    q = np.where(lm, np.minimum(s.d_bord, 0.2) / 0.155, 0.5 + 0.5 * np.cos(s.theta)); q = q * (1 - 0.55 * doux(np.abs(s.t - 0.75), 0.45, 1.1)) if lm.any() else q
    q = np.clip(q + 0.10 * on * 0.5, 0, 1); c = rampe(q, [(0, (22, 8, 8)), (0.22, (84, 14, 10)), (0.45, (196, 44, 12)), (0.70, (246, 132, 22)), (1, (255, 196, 70))]); c[:, 0] += 0.045 * on * (0.3 + q) + 0.02 * on2
    s.pose(np.ones(s.N), c, 0.0, 0.26); s.h += 0.0006 * on
    bas = s.haut + np.where(s.t < 0.99, 0.100, 0.100 + (np.minimum(s.t, 1.857) - 0.99) * -0.1240); s.pose(lm * (1 - doux(np.abs(bas), 0.007, 0.0095)), (250, 236, 206), 0.0, 0.34); s.pose(lm * (bas < -0.008), (26, 10, 10), 0.0, 0.3)
    m = s.est("Noir_Virole", "Noir_Strie_Bloc", "Noir_Ame"); v = fbm(s.pos / np.array((.02, .25, .02)), 4, 9); s.pose(m, rampe(v, [(.2, (44, 22, 16)), (.8, (104, 58, 38))]), 0.0, 0.42)
    M = manche(); 
    for x in (-.33, .0, .165, .325):
        for k in range(4):
            M.rond((x, PERIODE * (k + .5) / 4 + PERIODE / 8 * 0), .030, (236, 240, 236), 0.35, 0.33, dh=.001)
    s.toile_manche(M, m); s.acier(s.est("Fonce_Plaquette", "Acier_Vis", *P_METAL), (220, 222, 226), 0.33, 0.5); s.creux((20, 8, 8), .5, ~lm)
    s.fil_poli(0.030, trait=(0.012, (250, 236, 206), 0.0, 0.34))


# ================================================================== STICKER BOMB
def Stickers(s, seed=11):
    rng = np.random.default_rng(seed); s.acier(np.ones(s.N), (188, 194, 204), 0.36, 1.6); BL, N_ = (252, 252, 250), (26, 24, 36)

    def colle(T, nom, c, e, rot):
        r = math.radians(rot); f = lambda q, m=1.0, o=(0, 0): pose2(np.asarray(q, np.float32) * m + o, c, e, r); b = 0.0135; V = dict(met=0.0, rug=0.30)

        def base(q, col, bord=BL):
            P = f(q); T.ombre(P, 0.004 * T.sens, -0.006, b + 0.012, 0.60); T.poly(P, col, h=0.0035, contour=(b, bord, 0.0, 0.30), **V)
        P = lambda q, col, **k: T.poly(f(q), col, **{**V, **k}); L = lambda q, w, col: T.trait(f(q), w * e, col, **V); O = lambda x, y, q, col, **k: T.rond(f([(x, y)])[0], q * e, col, **{**V, **k})
        if nom == "etoile":
            base(etoile(5, .48), (255, 204, 24)); P(etoile(5, .48) * .62, (255, 236, 120))
        elif nom == "eclair":
            base(cercle(1), (110, 48, 220)); P(ECLAIR * .82, N_); P(ECLAIR * .72, (255, 226, 40))
        elif nom == "flamme":
            base(FLAMME, (242, 52, 24)); P(FLAMME * .68 + (0, -.24), (255, 146, 20)); P(FLAMME * .38 + (0, -.44), (255, 232, 90))
        elif nom == "cactus":
            base(cercle(1), (255, 176, 120)); O(.35, .35, .30, (255, 240, 200))
            for q, w in zip(CACTUS, CACTUS_L):
                T.trait(f(q * .82), (w * .82 + .12) * e, N_, **V)
            for q, w in zip(CACTUS, CACTUS_L):
                T.trait(f(q * .82), w * .82 * e, (34, 168, 92), **V)
            L(CACTUS[0] * .82 * (1, .8), .07, (130, 226, 140))
        elif nom == "chapeau":
            q = chemin(CALOTTE[::-1] * 1.0, BORD[:1]); base(BORD, (150, 86, 40)); T.poly(f(CALOTTE), (150, 86, 40), h=.0035, contour=(b, BL, 0, .3), **V); T.poly(f(BORD), (176, 106, 52), h=.0035, **V); L([(-.48, .02), (0, -.09), (.48, .02)], .17, (232, 48, 56))
        elif nom == "champi":
            base(PIED, (255, 236, 206)); base(CHAMPI, (230, 34, 44))
            for x, y, q in ((-.45, .26, .17), (.08, .58, .20), (.54, .16, .14)):
                O(x, y, q, BL)
            O(-.13, -.5, .07, N_); O(.13, -.5, .07, N_)
        elif nom == "smiley":
            base(cercle(1), (255, 216, 30)); O(-.34, .25, .14, N_, ell=.6, rot=1.57 + r); O(.34, .25, .14, N_, ell=.6, rot=1.57 + r); L(cercle(.60, 12, (0, 0), math.pi * 1.1, math.pi * 1.9), .13, N_)
        elif nom == "barillet":
            base(cercle(1), (232, 48, 56)); O(0, 0, .82, N_)
            for i in range(6):
                a = i * math.pi / 3 + .52; O(.52 * math.cos(a), .52 * math.sin(a), .21, (255, 196, 60)); O(.52 * math.cos(a), .52 * math.sin(a), .09, (196, 120, 20))
        elif nom == "fantome":
            base(FANTOME, (190, 236, 255), N_); O(-.25, .28, .13, N_, ell=.7, rot=1.57 + r); O(.25, .28, .13, N_, ell=.7, rot=1.57 + r); O(0, -.10, .12, (240, 70, 110))
        elif nom == "chat":
            base(CHAT, (38, 36, 54)); O(-.36, .02, .22, (120, 240, 120)); O(.36, .02, .22, (120, 240, 120)); O(-.36, .02, .18, N_, ell=.35, rot=1.57 + r); O(.36, .02, .18, N_, ell=.35, rot=1.57 + r); P(np.array([(-.1, -.3), (.1, -.3), (0, -.43)]), (255, 130, 160))
        elif nom == "coeur":
            base(COEUR, (255, 60, 120)); O(-.42, .42, .16, (255, 190, 212))
        elif nom == "damier":
            base(np.array([(-1.4, -.5), (1.4, -.5), (1.4, .5), (-1.4, .5)]), BL)
            for i in range(8):
                for j in range(3):
                    if (i + j) % 2:
                        x, y = -1.4 + i * .35, -.5 + j / 3; P(np.array([(x, y), (x + .35, y), (x + .35, y + 1 / 3), (x, y + 1 / 3)]), N_)
        elif nom == "danger":
            base(np.array([(-1.3, -.42), (1.3, -.42), (1.3, .42), (-1.3, .42)]), (255, 206, 20))
            for i in range(-1, 4):
                x = -1.1 + i * .62; P(np.clip(np.array([(x, -.42), (x + .3, -.42), (x + .75, .42), (x + .45, .42)]), -1.3, 1.3), N_)
        elif nom == "planete":
            base(cercle(1), (24, 30, 84)); O(0, 0, .56, (255, 124, 60)); L([(-.5, .12), (.48, .22)], .13, (255, 190, 110)); L([(-.45, -.22), (.42, -.16)], .10, (214, 74, 40)); L(cercle(1, 22, (0, 0), 2.7, 6.75) * (.92, .26), .11, (150, 232, 255))
            for x, y in ((-.6, .6), (.55, .68), (.7, -.55), (-.3, -.8)):
                O(x, y, .06, BL)
        elif nom == "oeil":
            q = chemin(bez((-1, 0), (0, 1.1), (1, 0), n=10), bez((1, 0), (0, -1.1), (-1, 0), n=10)[1:-1]); base(q, BL, N_); O(0, 0, .42, (0, 170, 180)); O(0, 0, .22, N_); O(.14, .14, .09, BL)
        elif nom == "serpent":
            base(cercle(1), (40, 190, 170)); q = SERPENT * .85; T.trait(f(q), np.linspace(.18, .40, len(q)) * e, N_, **V); T.trait(f(q), np.linspace(.08, .28, len(q)) * e, (255, 120, 70), **V)
        elif nom == "fusee":
            base(cercle(1), (60, 120, 255)); P(np.array([(.2, -.1), (.55, -.6), (.15, -.45)]), (232, 48, 56)); P(np.array([(-.2, -.1), (-.55, -.6), (-.15, -.45)]), (232, 48, 56)); P(FUSEE * .8 + (0, .08), BL); O(0, .28, .15, (60, 120, 255)); P(FLAMME * (.2, -.26) + (0, -.68), (255, 170, 30))
    TOUS = ["damier", "eclair", "cactus", "etoile", "champi", "flamme", "smiley", "chat", "danger", "barillet", "planete", "coeur", "chapeau", "oeil", "serpent", "fantome", "fusee"]
    D, G = lames()
    L1 = [("damier", .10, -.10, .085, 8), ("danger", .50, -.115, .085, -6), ("etoile", .30, .105, .070, 15), ("smiley", .66, .075, .082, -8), ("coeur", .86, .115, .052, 14), ("champi", .43, .035, .098, 8), ("cactus", .185, .02, .112, -6), ("eclair", .315, -.055, .080, 8), ("flamme", .575, -.03, .082, -12), ("chat", .80, -.02, .098, 6), ("oeil", .93, .055, .078, 12),
          ("barillet", 1.005, -.065, .085, 0), ("planete", 1.12, .055, .085, 0), ("fantome", 1.40, .015, .092, -12), ("etoile", 1.245, .085, .056, -10), ("fusee", 1.52, -.0, .058, 60), ("coeur", 1.62, -.01, .036, -20)]
    n = [a[0] for a in L1]; L2 = [(n[(i * 5 + 3) % len(n)], *a[1:4], -a[4]) for i, a in enumerate(L1)]
    for T, L in ((D, L1), (G, L2)):
        for a in L:
            colle(T, a[0], T.place(a[1], a[2]), a[3], a[4])
    s.toile_lame(D, G); M = manche(); M.sens = 1; k = 0
    for i, x in enumerate(np.arange(-.36, .70, .150)):
        for j in range(5):
            colle(M, TOUS[(k * 7 + 3) % len(TOUS)], (x + rng.normal(0, .015), (j + .5 * (i % 2)) * PERIODE / 5), .082 * rng.uniform(.9, 1.15), rng.uniform(-40, 40)); k += 1
    s.pose(s.est("Noir_Strie_Bloc", "Noir_Ame", "Noir_Virole", "Noir_Arriere", "Noir_Strie_Pommeau"), (34, 34, 44), 0, .45); s.toile_manche(M, s.est("Noir_Virole", "Noir_Strie_Bloc", "Noir_Arriere", "Noir_Strie_Pommeau"))
    metal_uni(s, s.est("Bordeaux_Garde", "Bordeaux_Capot"), (236, 40, 60), 0.0, .34, (206, 210, 220)); metal_uni(s, s.est("Bordeaux_Anneau", "Bordeaux_Bride", "Bordeaux_Ergot"), (255, 200, 30), 0.0, .34, (206, 210, 220)); s.pose(s.est("Fonce_Plaquette"), (34, 34, 44), 0, .4); s.creux((16, 14, 24), .5, ~s.lame); s.fil_poli(.030)


# ================================================================== BANDANA
def Bandana(s, seed=2):
    ROUGE, BL, N_ = (206, 18, 32), (252, 246, 236), (26, 14, 20); D, G = lames()

    def paisley(T, c, e, rot, mir=False):
        r = math.radians(rot); q = lisse([(.05, -1), (.62, -.72), (.78, -.10), (.42, .38), (.18, .72), (.42, 1.0), (.02, .98), (-.34, .62), (-.62, .10), (-.72, -.42), (-.42, -.88)], 6, True); f = lambda q, m=1., o=(0, 0): pose2(np.asarray(q, np.float32) * m + o, c, e, r, mir)
        k = dict(rug=.5, dh=.0012); T.poly(f(q, 1.12), N_, **k); T.poly(f(q), BL, **k); T.poly(f(q, .80, (.0, -.05)), ROUGE, **k); T.poly(f(q, .62, (.0, -.10)), N_, **k); T.poly(f(q, .50, (.0, -.13)), BL, **k)
        for i in range(6):
            a = i * math.pi / 3; T.rond(f([(.03 + .22 * math.cos(a), -.36 + .22 * math.sin(a))])[0], .10 * e, ROUGE)
        T.rond(f([(.03, -.36)])[0], .09 * e, N_)
        for p in reechantillonne(chemin(q, q[:1]) * 1.32, .26)[:-1]:
            T.rond(f([p])[0], .058 * e + .002, BL)

    def rosace(T, c, e, n=8):
        for i in range(n):
            a = i * 2 * math.pi / n; T.poly(pose2(petale(1, .52, .3, 4), c, e, a), BL, rug=.5)
        T.rond(c, e * .34, N_); T.rond(c, e * .20, BL)
    for T in (D, G):
        T.fond(ROUGE, 0, .5); 
        for a in ((.16, .0, .125, 60), (.45, .035, .118, -115), (.74, .005, .118, 62), (1.0, .02, .108, -118), (1.43, .01, .088, 75)):
            paisley(T, T.place(a[0], a[1]), a[2], a[3] * -T.sens, T.sens > 0)
        for a in ((.315, -.085, .046), (.30, .115, .040), (.60, -.085, .046), (.60, .118, .036), (.875, -.085, .044), (.87, .118, .036), (1.13, -.10, .040), (1.17, .075, .046), (1.30, .085, .030), (1.58, -.0, .034)):
            rosace(T, T.place(a[0], a[1]), a[2])
        for t in np.arange(.02, 1.85, .040):
            T.rond(T.place(t, -.148), .0075, BL)
    s.toile_lame(D, G); M = manche(); M.fond(ROUGE, 0, .7); M.sens = 1
    for i, x in enumerate(np.arange(-.33, .70, .165)):
        for j in range(3):
            y = (j + .5 * (i % 2)) * PERIODE / 3; paisley(M, (x, y), .085, 30 + 90 * j); rosace(M, (x + .08, y + .11), .034)
    m = s.est("Noir_Virole", "Noir_Strie_Bloc", "Noir_Arriere", "Noir_Strie_Pommeau", "Noir_Ame"); s.toile_manche(M, m); s.h += m * .0012 * np.sin(s.pos[:, 1] * 900) * np.sin(s.theta * 120)
    metal_uni(s, s.est(*P_METAL, "Fonce_Plaquette"), (86, 84, 92), .9, .36, (214, 216, 224)); s.acier(s.est("Acier_Vis")); s.creux((40, 4, 10), .5, ~s.lame); s.fil_poli(.030, trait=(.009, N_, 0, .4))


if __name__ == "__main__":
    import time
    for n in sys.argv[3:]:
        t0 = time.time(); s = Peinture(int(sys.argv[1])); globals()[n](s); s.ecrire(sys.argv[2], n); print("%s %.1f s" % (n, time.time() - t0), flush=True)
