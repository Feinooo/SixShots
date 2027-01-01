# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff LAST TRAIN (MYTHIC ; id « LastTrain ») : LE MODÈLE. La dernière locomotive à vapeur, devenue revolver.
Commande : docs/bundles/DIRECTION_ARTISTIQUE.md §3 ; contrat : docs/bundles/CONTRAT_SHERIFFS.md.

Lancer (toujours par lancer_blender.sh) :
  bash /c/Users/User/Documents/SixShots/blender/bundles/lancer_blender.sh C:/.../build_lasttrain_sheriff.py [-- etapes...]
  étapes : modele (pièces, atlas, FBX, fiche.json, triangles.txt, .blend) ; cuire (ombres et arêtes) ; peindre ; rien = tout.
  Les rendus : rendre_lasttrain_sheriff.py. La peinture seule : python -I -B peindre_lasttrain_sheriff.py
Blender ouvert : import build_lasttrain_sheriff as b ; b.monter_en_direct(collection, 0.15)

Construction en millimètres, objets en mètres. +X = flanc gauche, -Y = avant, +Z = haut. Chaque pièce est faite de volumes fermés.
Le flanc droit est le miroir du gauche et relit les mêmes textures, sauf la chaudière (le numéro se lit des deux côtés).
"""
import bpy, os, sys, math, json, time, hashlib, pickle
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Vector, Matrix
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_sheriff as F
import maille_sheriff as Ma
from maille_sheriff import (Maille, Repere, FLANC, DOS, DESSUS, PL, prisme, tour, loft, tube, lisse, rivet, boulon, anneau, decaler, arrondir, arc, trianguler, norme, cache, nc,
                            FONTE, LAITON, ROUGE, ACIER, POLI, BOIS, SUIE, CHARBON, FOYER, PLOMB)
Z = np.array
ID = "LastTrain"
FBX = os.path.join(ICI, "Sheriff_LastTrain.fbx")
CACHE = os.path.join(ICI, "_cache")

FIXES = ["Corps_Carcasse", "Corps_Canon", "Corps_Cheminee", "Corps_Crosse"]
FEUX = ["Lueur_Foyer_G", "Lueur_Foyer_D", "Lueur_Foyer_Dos"]
ROUES = ["Roue_%s_%d" % (c, i) for c in "GD" for i in (1, 2, 3)]
BIELLES = ["Bielle_G", "Bielle_D", "BielleAv_G", "BielleAv_D", "Coulisse_G", "Coulisse_D"]
CARTOUCHES = ["Barillet_Cartouche_%d" % i for i in range(1, 7)]
PIECES = FIXES + ["Barillet"] + CARTOUCHES + ["Grue", "Chien", "Detente"] + ROUES + BIELLES + FEUX
REPERES = {"Prise": F.PRISE, "Haut": F.HAUT, "Bout": F.BOUT, "Centre": F.CENTRE, "Visee": F.VISEE, "AxeChien": F.AXE_CHIEN, "AxeDetente": F.AXE_DETENTE, "AxeGrue": F.AXE_GRUE}
for _c, _s in (("G", 1), ("D", -1)):
    for _i, (_y, _z) in enumerate(F.ROUES):
        REPERES["AxeRoue_%s_%d" % (_c, _i + 1)] = (_s * sum(F.X_ROUE) / 2, _y, _z)
REPERES["Cheminee"] = (0, F.Y_CHEM, F.Z_CHEM)
AXE_Y = lambda x, z: Repere((x, 0, z), (1, 0, 0), (0, 0, 1), (0, 1, 0))            # tour autour d'un axe parallèle à Y ; h = y
AXE_X = lambda y, z: Repere((0, y, z), (0, 1, 0), (0, 0, 1), (1, 0, 0))            # axe parallèle à X ; h = x
AXE_Z = lambda x, y: Repere((x, y, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))


def sur(p, n, haut=(0, 0, 1)):
    """repère posé en p, normale n"""
    n = norme(n)
    u = np.cross(haut, n)
    if np.linalg.norm(u) < 1e-3:
        u = np.cross((0, 1, 0), n)
    u = norme(u)
    return Repere(p, u, np.cross(n, u), n)


# ------------------------------------------------------------------ LE CANON : chaudière, boîte à fumée, châssis, cylindres, chasse-pierres
def chaudiere(M):
    R, B = F.R_CH, F.R_BANDE
    p, m = [(F.Y_CH[0], 0), (F.Y_CH[0], R)], [FONTE]
    for y, l in F.BANDES:
        a, b = y + l / 2, y - l / 2
        p += [(a, R), (a - 0.4, B), (b + 0.4, B), (b, R)]
        m += [FONTE] + [LAITON] * 3
    p += [(F.Y_CH[1], R), (F.Y_CH[1], 0)]
    m += [FONTE, FONTE]
    tour(M, "chaudiere", AXE_Y(0, F.ZB), p, 30, m, angle0=-math.pi / 2, dens=1.05, caches=(0, len(p) - 2))
    # boulons des bandes, à la jointure, sur chaque flanc (au-dessus du numéro)
    for y, l in F.BANDES[1:]:
        for s in (1, -1):
            for a in ((66, 0),):
                t = math.radians(a[0])
                n = (s * math.cos(t), 0, math.sin(t))
                boulon(M, sur((n[0] * B, y, F.ZB + n[2] * B), n), 1.55, 1.3, LAITON, "boulon_b", tourne=0.3)
    # la boîte à fumée, sa porte ronde, la bouche
    R = F.R_FUMEE
    y0, y1 = F.Y_FUMEE
    p = [(y0 + 2.4, 0), (y0 + 2.4, R + 0.3), (y0 + 1.8, R + 1.0), (y0 - 1.6, R + 1.0), (y0 - 2.2, R), (y1 + 1.0, R), (y1, R - 1.0), (y1, 14.2), (y1 - 1.5, 13.6), (y1 - 3.3, 8.6), (F.Y_BOUCHE + 0.5, 8.2),
         (F.Y_BOUCHE, 7.6), (F.Y_BOUCHE, 5.5), (F.Y_BOUCHE + 0.8, F.R_AME), (-216.0, F.R_AME), (-216.0, 0)]
    m = [LAITON, LAITON, LAITON, LAITON, FONTE, FONTE, FONTE, FONTE, FONTE, LAITON, LAITON, LAITON, LAITON, SUIE, SUIE]
    tour(M, "fumee", AXE_Y(0, F.ZB), p, 24, m, angle0=-math.pi / 2, dens=0.9, etages={0: "dos", 6: "face", 7: "face", 8: "face"}, caches=(14,))
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        boulon(M, sur((15.9 * math.cos(a), y1, F.ZB + 15.9 * math.sin(a)), (0, -1, 0)), 1.35, 1.2, LAITON, "boulon_p", tourne=a)
    # deux pentures de laiton sur la porte (côté gauche) et le volant
    for z in (F.ZB + 6.4, F.ZB - 6.4):
        prisme(M, "penture", Repere((0, y1 - 1.3, z), (1, 0, 0), (0, 0, 1), (0, -1, 0)), arrondir([(7.0, -1.5), (15.6, -1.5), (15.6, 1.5), (7.0, 1.5)], 1.0, 1), -1.5, 2.2, LAITON, c1=0.5, dens=0.7)


def rail(M):
    """un vrai profil de rail, de la cabine à la cheminée"""
    z0, z1 = F.RAIL_Z
    S = [(-3.9, z0), (3.9, z0), (3.9, z0 + 1.2), (1.1, z0 + 2.3), (1.1, z1 - 2.5), (2.75, z1 - 2.0), (2.75, z1 - 0.55), (2.1, z1), (-2.1, z1), (-2.75, z1 - 0.55), (-2.75, z1 - 2.0), (-1.1, z1 - 2.5), (-1.1, z0 + 2.3), (-3.9, z0 + 1.2)]
    loft(M, "rail", [[(x, y, z) for x, z in S] for y in (F.RAIL_Y[0], (F.RAIL_Y[0] + F.RAIL_Y[1]) / 2, F.RAIL_Y[1])], POLI, 0.9, plans=S,
         mats=[FONTE, FONTE, FONTE, FONTE, POLI, POLI, POLI, POLI, POLI, POLI, POLI, FONTE, FONTE, FONTE])
    # tirefonds : des boulons sur le patin, par paires
    for y in (-68.0, -104.0, -182.0):
        for s in (1, -1):
            boulon(M, Repere((s * 4.4, y, z0 + 0.8), (1, 0, 0), (0, 1, 0)), 1.5, 1.5, LAITON, "boulon_b", tourne=0.2)


def dome(M):
    P = [(69.0, 0), (69.0, 9.3), (76.0, 9.3), (76.8, 7.1), (80.2, 6.8), (83.0, 5.3), (84.5, 2.2), (84.5, 0)]
    tour(M, "dome", AXE_Z(0, F.Y_DOME), P, 18, LAITON, dens=1.0, caches=(0,))


def chassis(M, debut):
    """longeron, tablier, cylindre, glissière, tuyaux, main courante : le flanc gauche (le droit est son miroir)"""
    X = F.X_LONGERON
    L = arrondir([(-49.6, 51), (-49.6, 25), (-62, 22.5), (-74, 26.5), (-142, 26.5), (-150, 20.5), (-176, 20.5), (-184, 25), (-200, 25), (-212, 18.6), (-223.5, 18.6), (-226, 34), (-226, 51)], 2.0, 1)
    prisme(M, "longeron", FLANC, L, -0.5, X, FONTE, c1=0.7, dens=0.8, dens_chant=0.35)
    # tablier au-dessus des roues, filet de laiton
    prisme(M, "tablier", DESSUS, [(9, -50), (16.0, -50), (16.0, -203), (9, -203)], 52.2, 54.8, FONTE, c1=0.4, dens=0.6, dens_chant=0.6)
    prisme(M, "filet_t", FLANC, [(-51, 52.6), (-51, 54.4), (-202, 54.4), (-202, 52.6)], 14.5, 16.6, LAITON, c1=0.35, dens=0.9, dens_chant=0.4)
    # cylindre à vapeur : bloc de fonte, couvercles ronds boulonnés, boîte à tiroir
    y0, y1 = F.Y_CYL
    xc, zc = F.X_CYL, F.Z_ROUE
    A = AXE_Y(xc, zc)
    S = arrondir([(10.0, 27.6), (26.6, 27.6), (26.6, 41.6), (10.0, 41.6)], [0, 4.2, 3.4, 0], 2)
    prisme(M, "bloc_v", DOS, S, y1 + 1.2, y0 - 1.2, FONTE, c0=0.5, c1=0.5, bout0=True, dens=0.8, trous=[dict(c=arc(xc, zc, 3.0, 0, 360, 8)[:-1], fond=y1 + 3.0, mat=SUIE, dens=0.1)])
    tour(M, "couv_ar", A, [(y0 - 3.0, F.R_BOURRAGE), (y0 - 3.0, 4.8), (y0 - 0.4, 4.8), (y0, 4.3), (y0, 2.9), (y0 + 1.2, 2.7), (y0 + 1.2, F.R_BOURRAGE)], 10, LAITON, plat=(2, 3, 4, 5), caches=(0, 6), ferme=True, dens=0.9)
    tour(M, "couv_av", A, [(y1 + 3.0, 0), (y1 + 3.0, 4.8), (y1 + 0.4, 4.8), (y1, 4.3), (y1 - 0.5, 1.4), (y1 - 0.5, 0)], 10, LAITON, plat=(2, 3, 4), caches=(0,), dens=0.9)
    prisme(M, "tiroir", FLANC, arrondir([(-178.5, 40.5), (-178.5, 45.8), (-197.5, 45.8), (-197.5, 40.5)], 1.2, 1), 13.0, 24.6, FONTE, c1=0.8, dens=0.8)
    for y in (-181.5, -188.0, -194.5):
        boulon(M, Repere((24.6, y, 43.6), (0, 1, 0), (0, 0, 1)), 1.35, 1.2, LAITON, "boulon_p")
    # glissière de la crosse de piston et son support
    prisme(M, "glissiere", FLANC, [(-146.6, 40.6), (-146.6, 43.2), (-177.5, 43.2), (-177.5, 40.6)], 20.6, 23.6, POLI, c0=0.3, c1=0.3, bout0=True, dens=0.7)
    prisme(M, "support", FLANC, arrondir([(-146.0, 41.8), (-146.0, 52.8), (-150.6, 52.8), (-150.6, 41.8)], 0.6, 1), 13.5, 24.4, FONTE, c1=0.5, dens=0.6)
    # tuyau de vapeur, de la boîte à fumée au cylindre
    tube(M, "tuyau", lisse([(13.0, -212.0, 52.5), (18.6, -209.0, 51.0), (21.6, -203.0, 48.5), (21.4, -196.0, 45.0), (20.8, -190.5, 42.5)], 2), 2.5, LAITON, 8, 0.8)
    # main courante de laiton et ses supports
    a = math.radians(50)
    hx, hz = 19.0 * math.cos(a), F.ZB + 19.0 * math.sin(a)
    tube(M, "courante", [(hx, y, hz) for y in (-53.0, -128.0, -204.0)], 1.2, LAITON, 8, 0.6)
    for y in (-70.0, -107.0, -185.0):
        u = (math.cos(a), 0, math.sin(a))
        tour(M, "pied", Repere((0, y, F.ZB), (0, 1, 0), np.cross(u, (0, 1, 0)), u), [(13.5, 0), (13.5, 1.0), (17.7, 1.0), (19.0, 2.05), (20.6, 1.1), (20.6, 0)], 6, LAITON, caches=(0,), copie=y != -70.0, dens=0.7)
    # traverse avant et chasse-pierres
    prisme(M, "traverse", DOS, arrondir([(-1, 31.5), (18.2, 31.5), (18.2, 42.5), (-1, 42.5)], [0, 1.0, 1.0, 0], 1), -221.5, -227.0, ROUGE, c1=0.7, c0=0.5, bout0=True, dens=0.7)
    prisme(M, "filet_tr", DOS, [(-0.5, 40.3), (17.4, 40.3), (17.4, 41.8), (-0.5, 41.8)], -225.0, -227.9, LAITON, c1=0.35, dens=0.7)
    for x in (5.6, 14.6):
        rivet(M, Repere((x, -227.0, 36.2), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 1.6, 1.2, nom="rivet_c")
    # le V : un soc plein et sombre, six lames rouges par flanc, filets de laiton
    nez_h, nez_b = Z((0, -228.9, 30.8)), Z((0, -236.2, 18.5))
    coin_h, coin_b = Z((16.3, -223.0, 30.8)), Z((18.4, -223.5, 18.5))
    M.volume()
    ar = lambda p, d: (p[0], -219.5, p[2])
    V = [(-0.3, nez_h[1] + 1.2, 33.5), (coin_h[0] - 0.8, coin_h[1] + 1.2, 33.5), (coin_b[0] - 0.8, coin_b[1] + 1.2, 18.9), (-0.3, nez_b[1] + 1.4, 18.9)]
    V2 = [(p[0], -218.0, p[2]) for p in V]
    n4 = nc(SUIE)
    M.face(V, [(p[0], p[2]) for p in V], "soc", SUIE, 0.5)
    M.face(V2, cache(4), n4, SUIE, 0.2)
    for i in range(4):
        j = (i + 1) % 4
        M.face([V[i], V[j], V2[j], V2[i]], cache(4), n4, SUIE, 0.2)
    for i in range(4):
        t = (i + 0.62) / 4.1
        h, b = nez_h + (coin_h - nez_h) * t, nez_b + (coin_b - nez_b) * t
        n = norme(np.cross(coin_b - nez_b, nez_h - nez_b))
        n = n * (1 if n[1] < 0 else -1)
        w = norme(coin_b - nez_b) * 1.25
        r = [[tuple(q + w * a_ + n * d) for a_, d in ((-1, -1.6), (-1, 0.5), (-0.5, 1.1), (0.5, 1.1), (1, 0.5), (1, -1.6))] for q in (h, b)]
        loft(M, "lame", r, ROUGE, 0.8, copie=i > 0)
    for (p, q), k, mt in (((nez_h, coin_h), 1.5, LAITON), ((nez_b, coin_b), 1.35, ROUGE)):
        e = norme(q - p)
        n = norme(np.cross(e, (0, 0, 1)))
        n = n * (1 if n[1] < 0 else -1)
        S_ = ((-k, -1.6), (-k, 1.2), (-k * 0.5, 1.7), (k * 0.5, 1.7), (k, 1.2), (k, -1.6))
        a0 = [tuple(Z((-0.4, 0, 0)) + Z((0, p[1], p[2])) + Z((0, 0, 1)) * a_ + Z((0, -1, 0)) * d * 1.06) for a_, d in S_]
        b0 = [tuple(q + e * 0.3 + Z((0, 0, 1)) * a_ + n * d) for a_, d in S_]
        loft(M, "barre_%d" % mt, [a0, b0], mt, 0.8, bouts=(False, True))
    M.miroir(debut)


def lettrage(M):
    """N° 5 en relief, enroulé sur la chaudière, lisible des deux côtés"""
    H, L = F.H_LETTRE, F.L_LETTRE
    for s in (1, -1):
        def pt(u, v, r):
            t = math.radians(F.A_LETTRE) + (0.5 - v) * H / (F.R_CH + 0.6)
            y = F.Y_LETTRE + s * (u * H - L / 2)
            return (s * r * math.cos(t), y, F.ZB + r * math.sin(t))
        for g, (nom, boucles) in enumerate(zip("No-5", F.lettres())):
            B = []
            for b in boucles:                                    # un point tous les 4,8 mm au plus : la lettre épouse la courbe
                q = []
                for p0, p1 in zip(b, b[1:] + b[:1]):
                    k = max(1, math.ceil(abs(p1[1] - p0[1]) * H / 4.8))
                    q += [(p0[0] + (p1[0] - p0[0]) * i / k, p0[1] + (p1[1] - p0[1]) * i / k) for i in range(k)]
                B.append(q)
            r0, r1, c = F.R_CH - 0.9, F.R_CH + F.RELIEF, 0.35
            D = [decaler(b, -c / H if i == 0 else c / H) for i, b in enumerate(B)]
            M.volume()
            nm, cp = "lettre_%d" % g, s < 0
            uv = lambda Q: [(p[0] * H, p[1] * H) for p in Q]
            for i, (b, d) in enumerate(zip(B, D)):
                e = decaler(b, (1.2 if i == 0 else -1.2) / H)
                M.bande([pt(*p, r0) for p in b], [pt(*p, r1) for p in d], uv(e), uv(d), nm, LAITON, True, 1.2, cp)
            M.pleine(D, [[pt(*p, r1) for p in d] for d in D], [uv(d) for d in D], nm, LAITON, 1.2, cp)
            M.pleine(B, [[pt(*p, r0) for p in b] for b in B], [cache(len(b)) for b in B], nc(LAITON), LAITON, 0.2, cp)


def canon(M):
    chaudiere(M)
    rail(M)
    dome(M)
    lettrage(M)
    chassis(M, len(M.f))


def cheminee(M):
    m = [FONTE, FONTE, FONTE, FONTE, LAITON, LAITON, LAITON, LAITON, LAITON, LAITON, LAITON, FONTE, LAITON, LAITON, LAITON, SUIE, SUIE]
    tour(M, "cheminee", AXE_Z(0, F.Y_CHEM), F.CHEM, 20, m, dens=1.15, caches=(0,), plat=(16,))
    # le guidon : une lame d'acier sur le bord arrière
    y = F.Y_CHEM + 11.0
    g = [(y + 0.9, 87.2), (y + 0.9, F.Z_GUIDON - 0.5), (y + 0.4, F.Z_GUIDON), (y - 0.9, F.Z_GUIDON), (y - 4.6, 91.0), (y - 4.6, 87.2)]
    prisme(M, "guidon", FLANC, g, -1.6, 1.6, POLI, c0=0.25, c1=0.25, bout0=True, dens=1.1)
    prisme(M, "mire", DOS, [(-1.25, 88.0), (1.25, 88.0), (1.25, F.Z_GUIDON - 0.6), (-1.25, F.Z_GUIDON - 0.6)], y - 0.4, y + 1.25, ROUGE, c1=0.2, dens=1.1)


# ------------------------------------------------------------------ LA CARCASSE ET LA CABINE
def cadre(M):
    """la carcasse du revolver : un seul bloc percé de la fenêtre du barillet"""
    X = F.X_CADRE
    C = [(-53.5, 76.5), (-53.5, 24), (-51.0, 17), (-50.5, 8.0), (-17.5, 8.0), (-17.5, 17.5), (4.5, 17.5), (4.5, 8.0), (13.5, 5.0), (14.6, -1.2), (48.2, -1.2), (43.6, 13.5), (39.8, 18.5), (39.8, F.Z_FENTE), (10.9, F.Z_FENTE), (10.9, 76.5)]
    C = arrondir(C, [1.5, 3, 4, 2.5, 0, 0, 0, 0, 2, 0, 0, 2, 0, 0, 0, 0], 2)
    f = arrondir([(-48.3, 69.4), (7.0, 69.4), (7.0, 23.4), (-43.0, 23.4), (-43.0, 10.4), (-48.3, 10.4)], [2.5, 1.0, 1.0, 0, 0.8, 0.8], 2)
    prisme(M, "cadre", FLANC, C, -X, X, FONTE, c1=0.8, c0=0.8, bout0=0.7, trous=[dict(c=f, fond=None, ct=0.6, deux=True, dens=0.45)], dens=1.0, dens_chant=0.6)
    # la fosse de la grue est fermée du côté droit
    prisme(M, "bouchon", FLANC, [(-50, 9.2), (-50, 24.4), (-42.8, 24.4), (-42.8, 9.2)], -11.2, 4.2, FONTE, dens=0.3, dens_chant=0.3)


def cabine(M, debut):
    """le flanc gauche de la cabine, son foyer, ses rivets ; le droit est son miroir"""
    y0, y1 = F.CAB_Y
    z0, z1 = F.CAB_Z
    fen = F.contour_fenetre()
    prisme(M, "joue", FLANC, arrondir([(y0, z0), (y0, z1), (y1, z1), (y1, z0)], [1.5, 0, 0, 0], 1), F.X_JOUE, F.X_CAB, FONTE, c1=0.7, c0=0.0, dens=1.3, dens_chant=0.9, bout0=0.35,
           trous=[dict(c=fen, fond=F.X_FOND, ct=0.4, mat=FONTE, dens=0.7)])
    anneau(M, "cadre_f", FLANC, F.contour_fenetre(2.5), F.contour_fenetre(0.15), F.X_CAB - 1.9, F.X_CAB + 1.1, 0.7, LAITON, 1.3)
    for i, y in enumerate(F.BARREAUX):
        barreau(M, "barreau", Repere((0, y, 0), (0, 1, 0), (0, 0, 1)), F.FEN[2] - 2.0, float(F.haut_fenetre(y)) + 2.0, 1.35, F.X_FEU - 0.9, F.X_FEU + 0.85, i > 0)
    charbon(M, "charbon", Repere((0, 0, 0), (0, 1, 0), (0, 0, 1)), F.FEN[0] - 1.5, F.FEN[1] + 1.5, F.FEN[2], 7, 4.6, F.X_FEU - 1.2, F.X_FEU + 0.5, 5)
    # moulures : bas de caisse, et le filet sous la fenêtre
    bas = [(y0 - 1.3, 15.2), (y0 - 1.3, 18.6), (y1 + 3.0, 18.6), (y1 + 3.0, 15.2)]
    prisme(M, "moulure_b", FLANC, bas, 9.0, F.X_CAB + 1.3, LAITON, c1=0.6, dens=0.9, dens_chant=0.5)
    # cornière de laiton à l'avant, comme les deux montants du bloc du couteau
    prisme(M, "corniere_av", FLANC, [(7.25, 18.0), (7.25, 84.6), (9.9, 84.6), (9.9, 18.0)], F.X_CAB - 2.0, F.X_CAB + 0.75, LAITON, c1=0.5, dens=1.2, dens_chant=0.5)
    # rivets autour du foyer et en bas de caisse
    for y, z in [(13.0, 76.0), (19.8, 78.4), (27.2, 78.4), (34.0, 76.0)] + [(y, 30.5) for y in (13.0, 23.5, 34.0)]:
        rivet(M, Repere((F.X_CAB, y, z), (0, 1, 0), (0, 0, 1)), 1.95, 1.5)
    # écharpe de fonte entre la carcasse et la cabine : flasques de la détente, boulon de l'axe
    prisme(M, "flasque", FLANC, arrondir([(-21.0, 7.2), (8.5, 7.2), (8.5, 20.2), (-21.0, 20.2)], [2.2, 0, 0, 3.5], 2), 3.1, X_FLASQUE, FONTE, c1=0.8, dens=0.9, dens_chant=0.5)
    boulon(M, Repere((X_FLASQUE, F.AXE_DETENTE[1], F.AXE_DETENTE[2]), (0, 1, 0), (0, 0, 1)), 2.9, 1.7, LAITON, "boulon_d", tourne=0.3)
    for y in (-17.6, 2.8):
        rivet(M, Repere((X_FLASQUE, y, 12.5), (0, 1, 0), (0, 0, 1)), 1.6, 1.2, nom="rivet_c")
    # filet de laiton le long de la fenêtre du barillet (bas), et rivets de l'avant de la carcasse
    for z in (31.0, 66.5):
        rivet(M, Repere((F.X_CADRE, -51.0, z), (0, 1, 0), (0, 0, 1)), 1.45, 1.1, nom="rivet_c")
    # le toit : voûte de fonte, rives de laiton
    xa, xb = F.TOIT_X
    xs = np.linspace(xa, xb, 6)
    T = [(x, float(F.toit(x))) for x in xs] + [(xb, float(F.toit(xb)) - 1.7), (xb - 1.6, 83.8), (xa, 83.8)]
    prisme(M, "toit", DOS, T, F.TOIT_Y[0], F.TOIT_Y[1] - 1.0, FONTE, c0=0.5, c1=0.5, bout0=True, dens=1.1, dens_chant=1.1)
    E = [(x, float(F.toit(x)) + 0.05 + 0.5 * min(1.0, (x - xa) / 6)) for x in xs] + [(xb + 0.7, float(F.toit(xb)) - 1.8), (xb - 1.2, 84.6), (xb - 3.0, 86.2)] + [(x, float(F.toit(x)) - 1.9) for x in xs[::-1][2:]]
    prisme(M, "rive", DOS, E, F.TOIT_Y[1] - 2.6, F.TOIT_Y[1], LAITON, c0=0.35, c1=0.45, bout0=True, dens=1.2, dens_chant=0.9)
    M.miroir(debut)


X_FLASQUE = 13.4


def barreau(M, nom, G, z0, z1, l, h0, h1, copie):
    """barreau vertical à trois pans, face au regard ; G : u = travers, v = haut, h = vers l'oeil"""
    M.volume()
    c = l * 0.30
    S = [(-l / 2, h0), (-l / 2, h1 - c), (-l / 2 + c, h1), (l / 2 - c, h1), (l / 2, h1 - c), (l / 2, h0)]
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Z(S), axis=0).T))])
    a, b = [G(u, z0, h) for u, h in S], [G(u, z1, h) for u, h in S]
    cp = copie
    M.bande(a, b, [(u, 0) for u in L], [(u, z1 - z0) for u in L], nom, FONTE, False, 1.3, cp)
    M.face([a[0], a[-1], b[-1], b[0]], cache(4), nc(FONTE), FONTE, 0.2, cp)
    for f in (a, b):
        M.pleine([S], [f], [cache(6)], nc(FONTE), FONTE, 0.2, cp)


def charbon(M, nom, G, u0, u1, z, n, haut, h0, h1, graine):
    rng = np.random.default_rng(graine)
    us = np.linspace(u0, u1, n)
    zs = z + haut * np.where(np.arange(n) % 2 == 0, 0.52, 1.0) * rng.uniform(0.80, 1.0, n)
    us[1:-1] += rng.uniform(-0.5, 0.5, n - 2)
    prisme(M, nom, G, [(u0, z - 2.0)] + list(zip(us, zs)) + [(u1, z - 2.0)], h0, h1, CHARBON, c1=0.4, dens=1.0, dens_chant=0)


def dos(M):
    """le dos de la cabine, face au joueur : deux foyers étroits de part et d'autre du passage du chien"""
    y0, y1 = F.Y_DOS
    X, f = F.X_DOS, F.X_JOUE
    C = [(-X, 15.6), (X, 15.6), (X, 86.0), (f, 86.0), (f, F.Z_FENTE), (-f, F.Z_FENTE), (-f, 86.0), (-X, 86.0)]
    C = arrondir(C, [1.5, 1.5, 0, 0, 2.6, 2.6, 0, 0], 2)
    g = F.contour_fenetre(0, 6, F.FEN_D, F.FL_D)
    d = [(-u, v) for u, v in g]
    prisme(M, "dos", DOS, C, y0, y1, FONTE, c1=0.8, dens=1.45, dens_chant=0.8, trous=[dict(c=c, fond=F.Y_FOND, ct=0.4, dens=0.7) for c in (g, d)])
    G = Repere((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0))
    d0 = len(M.f)
    anneau(M, "cadre_d", DOS, F.contour_fenetre(1.75, 6, F.FEN_D, F.FL_D), F.contour_fenetre(0.12, 6, F.FEN_D, F.FL_D), y1 - 1.5, y1 + 1.1, 0.55, LAITON, 1.45)
    for i, x in enumerate(F.BARREAUX_D):
        barreau(M, "barreau_d", Repere((x, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)), F.FEN_D[2] - 1.6, float(F.haut_fenetre(x, 0, F.FEN_D, F.FL_D)) + 1.6, 1.45, F.Y_FEU - 0.8, F.Y_FEU + 0.85, i > 0)
    charbon(M, "charbon_d", G, F.FEN_D[0] - 1.2, F.FEN_D[1] + 1.2, F.FEN_D[2], 5, 4.4, F.Y_FEU - 1.0, F.Y_FEU + 0.5, 9)
    # pas de gros rivet ici : avec la boule du chien, deux points de laiton faisaient un visage (rangées de petits rivets de fonte, peintes)
    prisme(M, "moulure_d", DOS, [(-0.5, 15.2), (X + 0.7, 15.2), (X + 0.7, 18.6), (-0.5, 18.6)], y1 - 4.0, y1 + 1.2, LAITON, c1=0.6, dens=1.0, dens_chant=0.5)
    # cornières de laiton aux deux angles du dos
    prisme(M, "corniere", DOS, [(X - 2.3, 18.0), (X + 0.7, 18.0), (X + 0.7, 84.6), (X - 2.3, 84.6)], y1 - 3.4, y1 + 0.7, LAITON, c1=0.5, dens=1.2, dens_chant=0.8)
    M.miroir(d0)


def pont(M):
    """le fond du cran de mire : une pièce d'acier entre les deux voûtes du toit"""
    prisme(M, "pont", FLANC, [(1.0, 75.0), (1.0, 84.6), (3.5, F.Z_CRAN), (11.5, F.Z_CRAN), (12.5, 86.6), (12.5, 75.0)], -3.9, 3.9, ACIER, c0=0.3, c1=0.3, bout0=True, dens=0.8)


PONTET = [(-47.0, 12.0), (-50.0, 3.0), (-50.6, -7.0), (-47.0, -17.0), (-38.0, -24.2), (-25.0, -27.6), (-10.0, -27.6), (3.0, -24.2), (12.5, -16.5), (18.0, -7.0), (20.5, 2.0)]


def pontet(M):
    """un rail plié : champignon dehors, âme, patin dedans"""
    P = lisse(PONTET, 2)
    T = np.gradient(P, axis=0)
    S = [(-3.6, -2.9), (3.6, -2.9), (3.6, -1.7), (1.15, -1.0), (1.15, 1.0), (2.9, 1.5), (2.9, 2.6), (2.2, 3.1), (-2.2, 3.1), (-2.9, 2.6), (-2.9, 1.5), (-1.15, 1.0), (-1.15, -1.0), (-3.6, -1.7)]
    R = []
    for p, t in zip(P, T):
        t = norme(t)
        n = Z((t[1], -t[0]))                       # vers le dehors de la boucle
        c = Z((-15.0, 0.0))
        n = n if (p - c) @ n > 0 else -n
        R.append([(x, *(p + n * h)) for x, h in S])
    loft(M, "pontet", R, ACIER, 0.65, plans=S, mats=[ACIER, ACIER, FONTE, FONTE, FONTE, POLI, POLI, POLI, POLI, POLI, FONTE, FONTE, FONTE, ACIER])


def carcasse(M):
    cadre(M)
    pont(M)
    pontet(M)
    dos(M)
    cabine(M, len(M.f))


# ------------------------------------------------------------------ LA CROSSE
CROSSE = [  # y, z du centre ; demi-profondeur ; demi-largeur
    (29.6, 7.0, 13.6, 10.8), (30.6, -3.0, 15.0, 11.4), (32.0, -13.0, 14.2, 11.7), (35.4, -28.0, 14.3, 12.2), (40.8, -45.0, 16.2, 13.3), (47.4, -62.0, 17.8, 14.0), (54.4, -78.0, 17.2, 13.7), (59.4, -89.0, 15.4, 13.4)]


def crosse(M):
    C = Z(CROSSE)
    T = np.gradient(C[:, :2], axis=0)
    R = []
    th = np.linspace(0.20, math.pi - 0.20, 9)
    for (y, z, d, w), t in zip(C, T):
        t = norme(t)
        n = Z((-t[1], t[0]))                       # vers l'arrière (+Y)
        n = n if n[0] > 0 else -n
        s = [(1.9, d + 0.25)] + [(1.9 + (w - 1.9) * math.sin(a) ** 0.66, d * math.copysign(abs(math.cos(a)) ** 0.82, math.cos(a))) for a in th] + [(1.9, -d - 0.25)]
        s = s + [(-x, v) for x, v in s[::-1]]
        R.append([(x, y + n[0] * v, z + n[1] * v) for x, v in s])
    k = len(R[0])
    acier = {0, 9, 10, 11, 20, 21}
    d0 = len(M.f)
    loft(M, "crosse", R, BOIS, 0.62, mats=[ACIER if j in acier else BOIS for j in range(k)])
    # rivets de laiton du manche
    d1 = len(M.f)
    for i in (2.2, 3.4, 4.6, 5.8):
        a = int(i)
        y, z, d, w = C[a] + (C[a + 1] - C[a]) * (i - a)
        rivet(M, Repere((w - 0.25, y, z), (0, 1, 0), (0, 0, 1)), 2.7, 1.3, nom="rivet_m", enfonce=2.6)
    M.miroir(d1)
    # talon : virole, fût, tampon de wagon (le pommeau du couteau)
    e = norme(C[-1][:2] - C[-3][:2])
    G = Repere((0, C[-1][0], C[-1][1]), (1, 0, 0), np.cross((0, *e), (1, 0, 0)), (0, *e))
    p = [(-3.4, 0), (-3.4, 15.4), (-2.9, 16.0), (1.3, 16.0), (1.8, 15.4), (1.8, 9.4), (5.8, 9.0), (6.5, 15.4), (7.4, 16.6), (10.6, 16.6), (12.0, 15.8), (15.8, 9.8), (17.0, 0)]
    m = [LAITON, LAITON, LAITON, LAITON, LAITON, FONTE, FONTE, ROUGE, ROUGE, ACIER, ACIER, ACIER]
    tour(M, "tampon", G, p, 18, m, dens=0.62, plat=(10, 11), caches=(0,))


# ------------------------------------------------------------------ LE BARILLET, les cartouches, la grue
def barillet(M):
    y0, y1 = F.CY
    R, zc = F.R_BAR, F.CENTRE[2]
    # une gorge entre deux chambres ; le chant porte un rivet
    demi = 20.0                                   # demi-ouverture de la gorge (degrés)
    an = [(-demi, 0.0), (-13.5, 0.68), (0.0, 1.0), (13.5, 0.68), (demi, 0.0)]
    sect = [(60 * q + 30 + a, g) for q in range(6) for a, g in an]
    corps = R - 0.9
    st = [(y0, R - 0.7, 0), (y0 - 0.7, R, 0), (y0 - 6.2, R, 0), (y0 - 6.9, corps, 0), (y0 - 10.0, corps, 0.78), (y0 - 14.0, corps, 1.0), (y1 + 14.0, corps, 1.0), (y1 + 10.0, corps, 0.78),
          (y1 + 6.9, corps, 0), (y1 + 6.2, R, 0), (y1 + 0.7, R, 0), (y1, R - 0.7, 0)]
    A = [(math.radians(a), g) for a, g in sect]
    n = len(A)
    ring = lambda y, r, k: [((r - 5.2 * g * k) * math.sin(a), y, zc + (r - 5.2 * g * k) * math.cos(a)) for a, g in A]
    M.volume()
    U = [R * (a - A[0][0]) for a, _ in A] + [R * 2 * math.pi]
    v = 0.0
    for i, (s, t) in enumerate(zip(st, st[1:])):
        a, b = ring(*s), ring(*t)
        l = math.hypot(s[0] - t[0], s[1] - t[1])
        for j in range(n):
            q = (j + 1) % n
            gorge = A[j][1] + A[q][1] > 0.01
            m = ROUGE if gorge and 3 <= i <= 7 else ACIER
            M.face([a[j], a[q], b[q], b[j]], [(U[j], v), (U[j + 1], v), (U[j + 1], v + l), (U[j], v + l)], "barillet", m, 1.15)
        v += l
    ch = [(60 * i) for i in range(6)]
    xz = lambda P: [(p[0], p[2] - zc) for p in P]
    trous = [[(F.R_CERCLE * math.sin(math.radians(c)) + F.R_CHAMBRE * math.sin(math.radians(t)), F.R_CERCLE * math.cos(math.radians(c)) + F.R_CHAMBRE * math.cos(math.radians(t))) for t in np.linspace(0, 360, 13)[:-1]] for c in ch]
    for y, r, nm in ((y0, ring(*st[0]), "bar_ar"), (y1, ring(*st[-1]), "bar_av")):
        B = [xz(r)] + trous
        M.pleine(B, [[(u, y, zc + w) for u, w in b] for b in B], B, nm, ACIER, 0.75)
    for i, t in enumerate(trous):
        a, b = [(u, y0, zc + w) for u, w in t], [(u, y1, zc + w) for u, w in t]
        M.bande(a, b, [(2.5 * k, 0) for k in range(13)], [(2.5 * k, 48) for k in range(13)], "chambre", SUIE, True, 0.16, i > 0)
    # un rivet de laiton sur chaque chant, entre les gorges
    for c in ch:
        a = math.radians(c)
        for y in ((y0 + y1) / 2,):
            rivet(M, sur((corps * math.sin(a), y, zc + corps * math.cos(a)), (math.sin(a), 0, math.cos(a)), (0, 1, 0)), 2.2, 1.5, 7, nom="rivet_b", enfonce=1.0)
    # étoile d'éjection, moyeu de laiton (comme celui des roues), tige
    tour(M, "etoile", AXE_Y(0, zc), [(y0 - 1.0, 0), (y0 - 1.0, 7.6), (y0 + 0.8, 7.3), (y0 + 0.8, 4.0), (y0 + 1.3, 3.4), (y0 + 1.3, 0)], 14, [ROUGE, ROUGE, ROUGE, LAITON, LAITON], plat=(2, 3, 4), caches=(0, 1), dens=0.8)
    tour(M, "tige", AXE_Y(0, zc), [(y1 + 2.0, 0), (y1 + 2.0, 2.2), (-48.0, 2.2), (-48.0, 0)], 10, ACIER, dens=0.3, caches=(0, 2))


def cartouche(M, i):
    a = math.radians(60 * i)
    A = AXE_Y(F.R_CERCLE * math.sin(a), F.CENTRE[2] + F.R_CERCLE * math.cos(a))
    y = F.CY[0]
    p = [(-36.5, 0), (-34.0, 2.5), (-28.6, 4.05), (-28.5, 4.35), (y + 0.02, 4.35), (y + 0.05, 5.15), (y + 1.1, 5.0), (y + 1.25, 4.6), (y + 1.25, 0)]
    m = [PLOMB, PLOMB, LAITON, LAITON, LAITON, LAITON, LAITON, LAITON]
    tour(M, "cartouche", A, p, 10, m, plat=(6, 7), copie=i > 0, dens=0.55)


def grue(M):
    ym = -45.75
    bras = lisse([(2.7, 44.0, 2.0, 2.9), (4.6, 42.0, 2.0, 2.9), (8.4, 34.5, 2.0, 2.8), (10.2, 25.0, 2.0, 2.9), (9.9, 18.0, 2.0, 3.0), (9.0, 14.0, 2.0, 2.8)], 2)
    T = np.gradient(bras[:, :2], axis=0)
    R = []
    for (x, z, a, b), t in zip(bras, T):
        n = norme((t[1], -t[0]))
        R.append([(x + n[0] * b * c, ym + a * s_, z + n[1] * b * c) for c, s_ in ((1, -0.55), (1, 0.55), (0.6, 1), (-0.6, 1), (-1, 0.55), (-1, -0.55), (-0.6, -1), (0.6, -1))])
    loft(M, "grue", R, FONTE, 0.6)
    tour(M, "grue_t", AXE_Y(0, F.CENTRE[2]), [(-43.4, 2.7), (-43.4, 4.6), (-47.6, 4.6), (-48.0, 4.2), (-48.0, 2.7)], 14, ACIER, dens=0.5, ferme=True, caches=(4,))
    tour(M, "grue_p", AXE_Y(F.AXE_GRUE[0], F.AXE_GRUE[2]), [(-43.3, 0), (-43.3, 3.1), (-47.9, 3.1), (-47.9, 0)], 12, ACIER, dens=0.5, plat=(0, 2))


# ------------------------------------------------------------------ CHIEN (levier de régulateur) et DÉTENTE
BOULE = (48.8, 75.0)


def chien(M):
    cy, cz = F.AXE_CHIEN[1:]
    b = Z(BOULE)
    e = norme(b - Z((cy, cz)))
    n = Z((-e[1], e[0]))                           # vers le haut et l'avant
    o = Z((cy, cz))
    g = lambda a, t: tuple(o + e * a + n * t)
    bas = arc(cy, cz, 6.4, 165, 320, 8)
    C = bas + [g(9.0, -3.6), g(20.0, -2.6), g(33.5, -2.2), g(33.5, 2.2), g(20.0, 2.6), g(12.0, 4.4), (22.5, 60.0), (19.0, 63.4), (12.6, 63.2), (11.5, 62.0), (11.5, 58.0), (12.6, 56.4), (14.2, 50.0)]
    prisme(M, "levier", FLANC, C, -2.6, 2.6, ACIER, c0=0.6, c1=0.6, bout0=True, dens=1.0)
    for s in (1, -1):
        A = Repere((0, cy, cz), (0, 1, 0), (0, 0, 1), (s, 0, 0))
        tour(M, "moyeu_c", A, [(1.5, 0), (1.5, 4.0), (3.1, 3.7), (3.1, 0)], 10, LAITON, plat=(2,), caches=(0, 1), copie=s < 0, dens=0.5)
    A = Repere((0, *o), (1, 0, 0), (0, *n), (0, *e))
    L = float(np.linalg.norm(b - o))
    r = 5.3
    p = [(L - 9.5, 0), (L - 9.5, 2.9), (L - 8.9, 3.2), (L - 7.0, 3.2), (L - 6.4, 2.7)] + [(L + r * math.sin(math.radians(a)), r * math.cos(math.radians(a))) for a in (-56, -34, -12, 10, 32, 54, 74)] + [(L + r, 0)]
    tour(M, "boule", A, p, 12, LAITON, dens=1.1, caches=(0,))


DETENTE = [(-11.4, 14.6), (-3.6, 14.6), (-2.9, 8.0), (-4.0, 1.0), (-6.4, -6.0), (-10.2, -11.8), (-15.0, -15.4), (-18.4, -15.6), (-18.6, -13.4), (-15.2, -11.6), (-12.3, -6.6), (-11.0, 0.0), (-11.2, 8.0)]


def detente(M):
    P = lisse([DETENTE[i] for i in (2, 3, 4, 5, 6)], 2)
    Q = lisse([DETENTE[i] for i in (8, 9, 10, 11, 12)], 2)
    C = [DETENTE[0], DETENTE[1]] + [tuple(p) for p in P] + [DETENTE[7]] + [tuple(p) for p in Q]
    prisme(M, "detente", FLANC, C, -2.5, 2.5, ACIER, c0=0.7, c1=0.7, bout0=True, dens=0.7)


# ------------------------------------------------------------------ ROUES, BIELLES, COULISSES
def roue(M, c, R, Rb, a0, grande=True, moteur=False, copie=False):
    """une roue du couteau : boudin, bandage d'acier, jante rouge, cinq rayons, moyeu à chapeau de laiton ; grandes roues : contrepoids et maneton"""
    x0, x1 = F.X_ROUE
    k = R / F.R_ROUE
    G = AXE_X(*c)
    nm = "roue" if grande else "petite"
    jb, ji, cr = (14.1, 12.1, 11.5) if grande else (R - 1.9, R - 3.1, R - 3.6)
    p = [(x0, 0), (x0, Rb), (x0 + 0.9, Rb), (x0 + 1.5, R), (x1 - 0.6, R), (x1, R - 0.6), (x1, jb), (x1 - 0.45, jb - 0.35), (x1 - 0.7, ji), (x0 + 1.4, cr), (x0 + 1.4, 0)]
    m = [ACIER] * 7 + [ROUGE] * 3
    tour(M, nm, G, p, 26 if grande else 16, m, dens=1.3, etages={4: "jante", 5: "jante", 6: "jante", 7: "jante", 8: "fond", 9: "fond"}, caches=(0,), copie=copie, angle0=a0)
    fond = x0 + 0.6
    l0, l1, r0, r1 = (1.75, 1.25, 3.0, ji - 0.1) if grande else (1.25, 0.95, 1.8, ji + 0.1)
    for i in range(5):
        a = a0 + 2 * math.pi * i / 5
        ca, sa = math.cos(a), math.sin(a)
        M.volume()
        S = [(-1.0, fond), (-0.92, x1 - 1.9), (-0.50, x1 - 1.1), (0.50, x1 - 1.1), (0.92, x1 - 1.9), (1.0, fond)]
        B = []
        for r, l in ((r0, l0), (r1, l1)):
            w = [(r * ca - l * s * sa, r * sa + l * s * ca) for s, _ in S]
            wu = [(r * ca - l * s * (1.35 if abs(s) == 1 else 1) * sa, r * sa + l * s * (1.35 if abs(s) == 1 else 1) * ca) for s, _ in S]
            B.append(([G(u, v, h) for (u, v), (_, h) in zip(w, S)], wu))
        M.bande(B[0][0], B[1][0], B[0][1], B[1][1], nm + "_rayons", ROUGE, False, 1.3, copie)
        M.face([B[0][0][0], B[0][0][-1], B[1][0][-1], B[1][0][0]], cache(4), nc(ROUGE), ROUGE, 0.2, copie)
        for b in B:
            M.pleine([S], [b[0]], [cache(6)], nc(ROUGE), ROUGE, 0.2, copie)
    if grande:
        # contrepoids : un croissant en face du maneton
        n = 6
        t = [a0 + math.pi + math.radians(-52 + 104 * i / (n - 1)) for i in range(n)]
        Q = Z([(12.2 * math.cos(a), 12.2 * math.sin(a)) for a in t] + [((8.5 - 1.2 * math.cos((a - a0 - math.pi) * 1.8)) * math.cos(a), (8.5 - 1.2 * math.cos((a - a0 - math.pi) * 1.8)) * math.sin(a)) for a in t[::-1]])
        prisme(M, "poids", G, Q, fond, x1 - 0.75, ROUGE, c1=0.45, dens=1.3, dens_chant=0, copie=copie)
    # moyeu, chapeau de laiton
    h = (4.4, 4.2, 3.7, 2.6, 2.5, 1.9) if grande else (2.7, 2.6, 2.2, 1.7, 1.6, 1.1)
    tour(M, nm + "_moyeu", G, [(fond, 0), (fond, h[0]), (x1 - 0.1, h[1]), (x1 + 0.2, h[2]), (x1 + 0.2, h[3]), (x1 + 0.6, h[5]), (x1 + 0.65, 0)], 10 if grande else 8, [ROUGE] * 4 + [LAITON] * 2, plat=(2, 3, 4, 5), caches=(0,), copie=copie, dens=1.3)
    if grande:
        y, z = c[0] + F.R_MANETON * math.cos(a0), c[1] + F.R_MANETON * math.sin(a0)
        H = AXE_X(y, z)
        tour(M, "bossage", H, [(fond, 0), (fond, 3.1), (x1 + 0.6, 2.8), (x1 + 0.6, 0)], 8, [ROUGE, ROUGE, ACIER], plat=(2,), caches=(0,), copie=copie, dens=1.1)
        xe = (F.X_MOT if moteur else F.X_ACC)[1] + 0.25
        # un seul dessin de la tête d'écrou pour les deux roues
        tour(M, "ecrou", H, [(x1 - 1.0, 0), (x1 - 1.0, F.R_TOUR), (xe, F.R_TOUR), (xe, 2.6), (xe + 1.0, 2.3), (xe + 1.0, 0)], 6, ACIER, plat=(3, 4), caches=(0, 1, 2), copie=copie or moteur, dens=1.3)
    tour(M, "essieu", G, [(F.X_LONGERON + 0.35, 0), (F.X_LONGERON + 0.35, F.R_ESSIEU), (x0 + 0.6, F.R_ESSIEU), (x0 + 0.6, 0)], 6, ACIER, caches=(0, 1, 2), copie=copie)


def bielle_acc(M, a0):
    """bielle d'accouplement du couteau : deux têtes percées, un corps en I"""
    y1, z1 = F.ROUES[0][0] + F.R_MANETON * math.cos(a0), F.ROUES[0][1] + F.R_MANETON * math.sin(a0)
    E = F.ROUES[1][0] - F.ROUES[0][0]
    G = AXE_X(y1, z1)
    R, h = 3.65, 2.25
    a = math.degrees(math.asin(h / R))
    C = arc(E, 0, R, a, 360 - a, 9) + arc(0, 0, R, 180 + a, 540 - a, 9)
    gg = 1.05
    gorge = [(E + R + 1.6, -gg), (-R - 1.6, -gg), (-R - 0.6, 0), (-R - 1.6, gg), (E + R + 1.6, gg), (E + R + 0.6, 0)]
    x0, x1 = F.X_ACC
    trous = [dict(c=arc(u, 0, F.R_ALES, 15, 375, 8)[:-1], fond=None, dens=0) for u in (0, E)] + [dict(c=gorge, fond=x1 - 0.8, ct=0.35, dens=0.9, fond_dessine=True)]
    prisme(M, "bielle", G, C, x0, x1, LAITON, c1=0.5, trous=trous, dens=1.3, dens_chant=0.9)


def bielle_mot(M, a0):
    """bielle motrice, d'acier : grosse tête au maneton de la roue 2, petite tête à la crosse de piston"""
    y1, z1 = F.ROUES[1][0] + F.R_MANETON * math.cos(a0), F.ROUES[1][1] + F.R_MANETON * math.sin(a0)
    yc = F.y_coulisse(math.degrees(a0))
    u = norme((0, yc - y1, F.Z_ROUE - z1))
    G = Repere((0, y1, z1), u, np.cross((1, 0, 0), u), (1, 0, 0))
    L, R, r = F.L_BIELLE_AV, 3.75, 2.95
    C = arc(0, 0, R, 32, 328, 9) + arc(L, 0, r, -142, 142, 8)
    gorge = [(R + 1.2, -1.0), (L - r - 1.2, -0.72), (L - r - 0.5, 0), (L - r - 1.2, 0.72), (R + 1.2, 1.0), (R + 0.5, 0)]
    x0, x1 = F.X_MOT
    trous = [dict(c=arc(w, 0, F.R_ALES, 15, 375, 8)[:-1], fond=None, dens=0) for w in (0, L)] + [dict(c=gorge, fond=x1 - 0.7, ct=0.3, dens=0.9, fond_dessine=True)]
    prisme(M, "motrice", G, C, x0, x1, ACIER, c1=0.45, trous=trous, dens=1.2, dens_chant=0.9)


def coulisse(M, a0):
    """crosse de piston (elle glisse sous sa règle) et tige, qui entre dans le cylindre"""
    yc, z = F.y_coulisse(math.degrees(a0)), F.Z_ROUE
    G = AXE_X(yc, z)
    C = [(-3.8, -2.6), (-2.6, -3.9), (2.6, -3.9), (3.8, -2.6), (3.8, 4.6), (4.6, 4.9), (4.6, 5.9), (-4.6, 5.9), (-4.6, 4.9), (-3.8, 4.6)]
    prisme(M, "crossette", G, C, 20.75, 23.25, ACIER, c1=0.35, c0=0.0, dens=1.1, dens_chant=0.8)
    xe = F.X_MOT[1] + 0.2
    tour(M, "axe_c", G, [(22.0, 0), (22.0, F.R_TOUR), (xe, F.R_TOUR), (xe, 2.4), (xe + 0.8, 2.05), (xe + 0.8, 0)], 7, LAITON, plat=(3, 4), caches=(0, 1, 2), dens=1.1)
    tour(M, "tige_p", AXE_Y(F.X_CYL, z), [(yc - 2.0, 0), (yc - 2.0, F.R_TIGE), (yc - F.L_TIGE, F.R_TIGE), (yc - F.L_TIGE, 0)], 8, POLI, dens=0.8, caches=(0, 2))


def tourner_x(p, c, a):
    y, z = p[1] - c[0], p[2] - c[1]
    return (p[0], c[0] + y * math.cos(a) - z * math.sin(a), c[1] + y * math.sin(a) + z * math.cos(a))


def feu(M, flancs):
    if flancs == "Dos":
        g = F.contour_fenetre(0.9, 6, F.FEN_D, F.FL_D)
        for s in (1, -1):
            C = [(s * u, v) for u, v in g]
            prisme(M, "feu", DOS, C, F.Y_FOND - 0.8, F.Y_FEU, FOYER, dens=0.05, dens_chant=0, bout1=False)
    else:
        s = 1 if flancs == "G" else -1
        prisme(M, "feu", Repere((0, 0, 0), (0, 1, 0), (0, 0, 1), (s, 0, 0)), F.contour_fenetre(0.9), F.X_FOND - 0.8, F.X_FEU, FOYER, dens=0.05, dens_chant=0, bout1=False)


def construire():
    Ma.remise_a_zero()
    M = {n: Maille(n) for n in PIECES}
    carcasse(M["Corps_Carcasse"])
    canon(M["Corps_Canon"])
    cheminee(M["Corps_Cheminee"])
    crosse(M["Corps_Crosse"])
    barillet(M["Barillet"])
    for i in range(6):
        cartouche(M[CARTOUCHES[i]], i)
    grue(M["Grue"])
    chien(M["Chien"])
    detente(M["Detente"])
    g, d = math.radians(F.A0_G), math.radians(F.A0_D)
    roue(M["Roue_G_1"], F.ROUES[0], F.R_ROUE, F.R_BOUDIN, g)
    roue(M["Roue_G_2"], F.ROUES[1], F.R_ROUE, F.R_BOUDIN, g, moteur=True, copie=True)
    roue(M["Roue_G_3"], F.ROUES[2], F.R_PORT, F.R_PORT_B, g, grande=False)
    for i in range(3):                                  # le flanc droit : miroir, et les manetons un quart de tour plus loin
        M["Roue_D_%d" % (i + 1)].f = []
        src = M["Roue_G_%d" % (i + 1)]
        cible = M["Roue_D_%d" % (i + 1)]
        cible.f, cible.np = list(src.f), src.np
        k = len(cible.f)
        cible.transformer(0, lambda p, c=F.ROUES[i]: tourner_x((-p[0], p[1], p[2]), c, d - g))
        cible.f = cible.f[k:]
    for nom, f in (("Bielle", bielle_acc), ("BielleAv", bielle_mot), ("Coulisse", coulisse)):
        f(M[nom + "_G"], g)
        t = Maille("t")
        f(t, d)
        t.miroir()
        k = len(t.f) // 2
        M[nom + "_D"].f = t.f[k:]
    for c in ("G", "D", "Dos"):
        feu(M["Lueur_Foyer_" + c], c)
    return M


# ------------------------------------------------------------------ MATIÈRES DE BLENDER
def srgb(c):
    return tuple(v / 255 / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in c)


def matiere(nom="LastTrain_Sheriff_PBR", dossier=ICI, prefixe=ID, teinte=(235, 96, 24)):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, b = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeBsdfPrincipled")
    l.new(b.outputs[0], o.inputs[0])

    def tex(suf, nc_):
        t = n.new("ShaderNodeTexImage")
        f = os.path.join(dossier, "%s_%s.png" % (prefixe, suf))
        if not os.path.exists(f):                            # une couleur ne livre que ses cartes qui changent
            f = os.path.join(ICI, "%s_%s.png" % (ID, suf))
        if os.path.exists(f):
            t.image = bpy.data.images.load(f, check_existing=True)
            t.image.reload()
            t.image.colorspace_settings.name = "Non-Color" if nc_ else "sRGB"
        return t.outputs[0]
    coul = tex("Couleur", False)
    l.new(coul, b.inputs["Base Color"])
    l.new(tex("Metal", True), b.inputs["Metallic"])
    l.new(tex("Rugosite", True), b.inputs["Roughness"])
    nm = n.new("ShaderNodeNormalMap")
    l.new(tex("Normale", True), nm.inputs["Color"])
    l.new(nm.outputs[0], b.inputs["Normal"])
    # le reflet du feu : carte émissive (un masque gris, comme le couteau) x force (propriété « reflet » de l'objet : 0 = éteint) x teinte de la couleur x carte de couleur (comme Roblox)
    t = n.new("ShaderNodeAttribute")
    t.attribute_type, t.attribute_name = "OBJECT", "reflet"
    f = n.new("ShaderNodeMath")
    f.operation = "MULTIPLY"
    l.new(tex("Emissif", True), f.inputs[0])
    l.new(t.outputs["Fac"], f.inputs[1])
    x = n.new("ShaderNodeVectorMath")
    x.operation = "MULTIPLY"
    l.new(coul, x.inputs[0])
    x.inputs[1].default_value = srgb(teinte)
    l.new(x.outputs[0], b.inputs["Emission Color"])
    l.new(f.outputs[0], b.inputs["Emission Strength"])
    return m


UNIES = {FONTE: ((72, 82, 102), 0.65, 0.55), LAITON: ((216, 160, 70), 1, 0.36), ROUGE: ((142, 22, 12), 0, 0.5), ACIER: ((186, 192, 201), 1, 0.40), POLI: ((214, 219, 227), 1, 0.33), BOIS: ((88, 48, 30), 0, 0.6),
         SUIE: ((30, 28, 30), 0, 0.8), CHARBON: ((38, 34, 36), 0, 0.66), FOYER: ((204, 70, 16), 0, 0.7), PLOMB: ((150, 120, 96), 0.8, 0.45)}


def mat_unie(k):
    nom = "Uni_%d" % k
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c, me, r = UNIES[k]
    b.inputs["Base Color"].default_value, b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = (*srgb(c), 1), me, r
    if k == FOYER:
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*srgb(c), 1), 1.0
    return m


def mat_feu(c=(70, 16, 6)):
    """comme le Neon de Roblox : couleur propre, il n'éclaire pas ses voisins"""
    m = bpy.data.materials.get("LastTrain_Foyer") or bpy.data.materials.new("LastTrain_Foyer")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, e, p = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeEmission"), n.new("ShaderNodeLightPath")
    l.new(p.outputs["Is Camera Ray"], e.inputs[1])
    l.new(e.outputs[0], o.inputs[0])
    e.inputs[0].default_value = (*srgb(c), 1)
    m.diffuse_color = (*srgb(c), 1)
    return m


def repere_cube(nom, p):
    h = 0.0015
    v = [(p[0] / 1000 + a * h, p[1] / 1000 + b * h, p[2] / 1000 + d * h) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    me = bpy.data.meshes.new("Marqueur_" + nom)
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.uv_layers.new(name="UVMap")
    return me


GEO, PLACE, DENS = {}, {}, [0]


def geometrie(atlas=True):
    """atlas=False : pas de rangement (aperçu des volumes). Gardée dans _cache/ tant que les scripts ne changent pas."""
    t0 = time.time()
    h = hashlib.md5()
    for f in ("formes_sheriff.py", "maille_sheriff.py"):
        h.update(open(os.path.join(ICI, f), "rb").read())
    src = open(os.path.join(ICI, "build_lasttrain_sheriff.py"), encoding="utf-8").read()
    h.update(src[:src.index("# ------------------------------------------------------------------ MATIÈRES DE BLENDER")].encode())
    f = os.path.join(CACHE, "geometrie.pkl")
    if os.path.exists(f):
        d = pickle.load(open(f, "rb"))
        if d[0] == h.hexdigest() and (d[1] or not atlas):
            GEO.update(d[2]); PLACE.update(d[3]); DENS[0] = d[4]
            print("  géométrie relue", flush=True)
            return GEO
    M = construire()
    PLACE.clear()
    pl, DENS[0] = Ma.ranger(PL.d) if atlas else ({n: (0, 0, 1, False, d[0], d[1]) for n, d in PL.d.items()}, 1)
    PLACE.update(pl)
    for n in PIECES:
        GEO[n] = Ma.souder(M[n], PLACE)
    os.makedirs(CACHE, exist_ok=True)
    pickle.dump((h.hexdigest(), atlas, dict(GEO), dict(PLACE), DENS[0]), open(f, "wb"))
    print("  géométrie : %.1f s" % (time.time() - t0), flush=True)
    return GEO


def detail_triangles():
    """triangles par dessin, pour savoir où va le budget (les faces cachées vont au dessin qui les précède)"""
    out = {}
    for n in PIECES:
        g = GEO[n]
        nom = {}
        for p, v in zip(g["pl"], g["vol"]):
            if not p.startswith("cache_") and v not in nom:
                nom[v] = p.split("_chant")[0].split("_tour")[0]
        for v in g["vol"]:
            k = (n, nom.get(v, "?"))
            out[k] = out.get(k, 0) + 1
    return out


def objets(collection, unies=False, noms=None):
    """pose les pièces (en mètres) et les repères dans la collection ; unies = couleurs plates par matière"""
    mat = None if unies else matiere()
    objs = {}
    for n in noms or PIECES:
        g = GEO[n]
        me = Ma.maillage(n, g, mat_unie(0) if unies else (mat_feu() if n in FEUX else mat))
        if unies:
            me.materials.clear()
            for k in range(10):
                me.materials.append(mat_unie(k))
            me.polygons.foreach_set("material_index", g["mat"].astype(np.int32))
        o = bpy.data.objects.new(n, me)
        collection.objects.link(o)
        objs[n] = o
    for nom, p in REPERES.items():
        o = bpy.data.objects.new("Marqueur_" + nom, repere_cube(nom, p))
        collection.objects.link(o)
        o.hide_render, o.display_type = True, "WIRE"
        objs[o.name] = o
    return objs


def monter_en_direct(collection, pause=0.15):
    """Pour le pilote, dans le Blender ouvert : pose les pièces une à une dans SA collection (ou son nom), sans rien effacer d'autre."""
    if isinstance(collection, str):
        c = bpy.data.collections.get(collection) or bpy.data.collections.new(collection)
        if c.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(c)
        collection = c
    if not GEO:
        geometrie()
    ordre = ["Corps_Carcasse", "Lueur_Foyer_G", "Lueur_Foyer_D", "Lueur_Foyer_Dos", "Corps_Crosse", "Detente", "Chien", "Grue", "Barillet"] + CARTOUCHES + ["Corps_Canon", "Corps_Cheminee"] + \
            [n for p in zip(ROUES[:3], ROUES[3:]) for n in p] + BIELLES
    out = {}
    for n in ordre:
        o = bpy.data.objects.new(n, Ma.maillage(n, GEO[n], mat_feu((204, 70, 16)) if n in FEUX else matiere()))
        collection.objects.link(o)
        o["reflet"] = 0.32 if n == "Corps_Carcasse" else 0.0
        out[n] = o
        try:
            bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
        except Exception:
            pass
        time.sleep(pause)
    return out


# ------------------------------------------------------------------ POSES : les mêmes axes que fiche.json
def pivot(p, axe, deg):
    p = Vector(p) / 1000
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, Vector(axe)) @ Matrix.Translation(-p)


def matrices(roues=0.0, chien=0.0, detente=0.0, barillet=0.0, ouverture=0.0):
    """degrés. roues : 0 = pose modélisée, + = le train avance (vers la bouche). chien : 24 = armé. ouverture : 80 = barillet sorti à gauche."""
    T = {}
    g = pivot(F.AXE_GRUE, (0, 1, 0), ouverture)
    b = g @ pivot(F.CENTRE, (0, 1, 0), -barillet)
    for n in PIECES:
        T[n] = b if n.startswith("Barillet") else g if n == "Grue" else Matrix.Identity(4)
    T["Chien"] = pivot(F.AXE_CHIEN, (1, 0, 0), -chien)
    T["Detente"] = pivot(F.AXE_DETENTE, (1, 0, 0), detente)
    for c, a0 in (("G", F.A0_G), ("D", F.A0_D)):
        for i, (y, z) in enumerate(F.ROUES):
            k = 1.0 if i < 2 else F.R_ROUE / F.R_PORT
            T["Roue_%s_%d" % (c, i + 1)] = pivot((0, y, z), (1, 0, 0), roues * k)
        a = a0 + roues
        m = lambda t: Vector((0, F.R_MANETON * math.cos(math.radians(t)), F.R_MANETON * math.sin(math.radians(t)))) / 1000
        T["Bielle_" + c] = Matrix.Translation(m(a) - m(a0))
        y2, z2 = F.ROUES[1]
        p0 = (0, y2 + F.R_MANETON * math.cos(math.radians(a0)), z2 + F.R_MANETON * math.sin(math.radians(a0)))
        T["BielleAv_" + c] = Matrix.Translation(m(a) - m(a0)) @ pivot(p0, (1, 0, 0), F.a_bielle(a) - F.a_bielle(a0))
        T["Coulisse_" + c] = Matrix.Translation(Vector((0, F.y_coulisse(a) - F.y_coulisse(a0), 0)) / 1000)
    return T


def poser(objs, **k):
    for n, m in matrices(**k).items():
        if n in objs:
            objs[n].matrix_world = m


# ------------------------------------------------------------------ EXPORT
def exporter(objs):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs.values():
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs["Corps_Carcasse"]
    bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=True,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP")
    print("EXPORT :", FBX, os.path.getsize(FBX), "octets", flush=True)


if __name__ == "__main__" and "direct" in sys.argv:                 # essai de monter_en_direct, en arrière-plan : un cube étranger doit rester là
    bpy.ops.wm.read_factory_settings(use_empty=True)
    temoin = bpy.data.objects.new("Temoin", bpy.data.meshes.new("Temoin"))
    bpy.context.scene.collection.objects.link(temoin)
    X = monter_en_direct("LAST TRAIN", 0.0)
    print("DIRECT : %d pièces dans la collection, témoin %s, matériaux %s" % (len(bpy.data.collections["LAST TRAIN"].objects), "intact" if "Temoin" in bpy.data.objects else "EFFACÉ", sorted({m.name for o in X.values() for m in o.data.materials})), flush=True)
    sys.argv = sys.argv[:1] + ["--", "compte"]
if __name__ == "__main__":
    ETAPES = set(sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else set()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    geometrie(ETAPES != {"compte"})
    if "compte" in ETAPES:
        print("\n".join("   %-18s %-16s %5d" % (*k, t) for k, t in sorted(detail_triangles().items(), key=lambda x: (x[0][0], -x[1])) if k[0][:6] not in ("Roue_D",) and k[0][-1] not in "23456"))
    tri = {n: len(GEO[n]["faces"]) for n in PIECES}
    print("\n".join("   %-22s %5d" % (n, t) for n, t in tri.items()), "\n   TOTAL", sum(tri.values()), flush=True)
    col = bpy.context.scene.collection
    if not ETAPES or ETAPES & {"cuire"}:
        import cuire_lasttrain_sheriff as Cu
        Cu.cuire(sys.modules["__main__"])
        bpy.ops.wm.read_factory_settings(use_empty=True)
        col = bpy.context.scene.collection
    if not ETAPES or ETAPES & {"peindre"}:
        import peindre_lasttrain_sheriff as Pe
        Pe.peindre()
    if not ETAPES or ETAPES & {"modele", "fiche"}:
        O = objets(col)
        for o in O.values():
            o["reflet"] = 0.0
        import verifier_lasttrain_sheriff as Ve
        if not ETAPES or "modele" in ETAPES:
            exporter(O)
        Ve.tout(sys.modules["__main__"], O)
        if not ETAPES or "modele" in ETAPES:
            bpy.context.preferences.filepaths.save_version = 0
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ICI, "LastTrain_Sheriff.blend"), compress=True, relative_remap=True)
    if ETAPES == {"blend"}:                                          # seulement le .blend (matériau changé, même géométrie : le FBX livré ne bouge pas)
        for o in objets(col).values():
            o["reflet"] = 0.0
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ICI, "LastTrain_Sheriff.blend"), compress=True, relative_remap=True)
