# -*- coding: utf-8 -*-
"""
SixShot Revolvers -- la caisse FIRST SHOT CRATE (id : Premiere), 2026-12-23.
Contrats : docs/lobby_v4/CONTRAT_CAISSES_V4.md, docs/lobby_v3/CONTRAT_CAISSES_V3.md (pièces, marqueurs, fiche.json).

L'histoire : une caisse de cérémonie blanc nacré, 4 canons d'acier brossé dressés aux angles (la salve d'honneur), et
en façade un VRAI barillet à 6 chambres : 5 vides, 1 cartouche de laiton. Au-dessus, un chien noir, armé. À
l'ouverture : le barillet avance d'un cran (la cartouche arrive à midi), le chien tombe sur l'amorce -- le premier tir --
et le couvercle s'ouvre.

Lancer (arrière-plan) :
  blender.exe -b --factory-startup -P caisse_Premiere.py -- [options]
  --rapide        petits rendus d'essai, sans FBX ni fiche
  --sans-cuisson  réutilise les 4 textures déjà écrites (la géométrie ne doit pas avoir changé)
  --rendus=a,b    sous-ensemble de : vitrine, sombre, ouverte, gros_plan, lobby, sequence, viewport, dos, icone (ou « aucun »)
  --essais=<dir>  dossier des rendus d'essai
  --compte        triangles par appel, rien d'autre
"""
import os
import sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, ICI)
import outils3d as O
from outils3d import *

ID = "Premiere"
NOM_JEU = "FIRST SHOT CRATE"
DOSSIER = ICI
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RAPIDE = "--rapide" in ARGS
TOUS = ["vitrine", "sombre", "ouverte", "gros_plan", "lobby", "sequence", "viewport", "dos", "icone"]
RENDUS = next((a.split("=", 1)[1].split(",") for a in ARGS if a.startswith("--rendus=")), TOUS)
ESSAIS = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--essais=")), None)

# ------------------------------------------------------------------------------------------------- DIMENSIONS
X, Y = 1.85, 1.15                # demi-largeur, demi-profondeur des murs
CX, CY, RCOL = 1.81, 1.11, 0.25  # canons d'angle
SOCLE = (2.16, 1.46, 0.44)       # demi-tailles et arrondi du socle
HS = 0.42                        # haut du socle
HC = 2.16                        # haut du corps
HL = 2.22                        # bas du couvercle (fente 0,06)
ZV = HL + 0.34                   # fin de la partie droite du couvercle
ZT = 2.95                        # dessus du couvercle
CAV = (1.56, 0.86, 0.16)         # cavité
Z_FOND = 0.52                    # fond lumineux
Z_PLAF = HL + 0.17               # plafond du couvercle (dessous)
ZBAR, RB = 1.29, 0.70            # barillet : centre, rayon
YB0, YB1 = -1.53, -1.225          # barillet : face avant, arrière
RCH, R_TROU, R_CULOT = 0.437, 0.165, 0.156
A_CHARGE = 150.0                 # chambre chargée au repos (10 h, vue de face) ; +60 k pour les autres
BAGUE = (0.748, 0.865)            # lunette autour du barillet
PC = (-1.50, 2.52)               # axe du chien (y, z)
ARME = 32.0                      # angle du chien armé (repos)
YAXE, ZAXE, XH = 1.47, HC + 0.03, 0.95   # charnières
Z_POIG, X_POIG = 1.42, X + 0.24
Z_CANON = 3.06                   # bouche des canons d'angle
Z_MED = 3.035                    # cadran du médaillon

O.PRE = "PREM_"
O.ZONES[:] = ["Nacre", "Acier", "Graphite", "Laiton", "Barillet", "Chambre", "Cartouche", "Satin", "Dessous",
              "Neon_Interieur", "Neon_Fente", "Neon_Socle", "Neon_Cartouche", "Neon_Cabochon_C", "Neon_Canons_C"]
O.ACCENT = ACCENT = (255, 200, 104)          # blanc chaud
RARETE_OUVERTE = (255, 226, 170)             # rendu « ouverte » : la lumière neutre de la caisse (rien n'est trahi)
TEXTUREES = ["Corps", "Couvercle", "Serrure", "Anim_Barillet", "Anim_Percuteur", "Anim_Mire_C"]
SUIT = {"Anim_Barillet": "Corps", "Neon_Cartouche": "Corps", "Anim_Percuteur": "Serrure", "Anim_Mire_C": "Couvercle",
        "Neon_Interieur": "Corps", "Neon_Fente": "Corps", "Neon_Socle": "Corps", "Neon_Cabochon_C": "Couvercle",
        "Neon_Canons_C": "Couvercle"}
AVANT, DROITE, HAUT = (0, -1, 0), (1, 0, 0), (0, 0, 1)
PLANZ = ((0, 0, 0), (1, 0, 0), (0, 1, 0), HAUT)     # O, U, V, W : profils vus de dessus


def suit(nom):
    return nom if nom in ("Couvercle", "Serrure") else SUIT.get(nom, "Corps")


def chambre(k):
    a = math.radians(A_CHARGE + 60 * k)
    return RCH * math.cos(a), RCH * math.sin(a)


# ===================================================================================================  GÉOMÉTRIE
def dans_murs(p):
    return abs(p.x) < X - 0.005 and abs(p.y) < Y - 0.005


def etape_socle():
    def s(d):
        return rect_rond(SOCLE[0] - d, SOCLE[1] - d, SOCLE[2] - d * 0.9, 4)

    def bande(piece, zone, pts, **k):
        ajouter(piece, bm_empile([(s(d), z) for d, z in pts], haut=False, **k), zone)
    bande("Corps", "Graphite", [(0.10, 0.0), (0.08, 0.02), (0.08, 0.095)])
    bande("Neon_Socle", "Neon_Socle", [(0.075, 0.085), (0.045, 0.092), (0.045, 0.128), (0.075, 0.135)], bas=False)
    bande("Corps", "Graphite", [(0.10, 0.125), (0.02, 0.125), (0.0, 0.145), (0.0, 0.285), (0.018, 0.305), (0.045, 0.312)], bas=False)
    bande("Corps", "Laiton", [(0.045, 0.312), (0.03, 0.325), (0.03, 0.355), (0.045, 0.368), (0.10, 0.372)], bas=False)
    bande("Corps", "Graphite", [(0.10, 0.372), (0.10, HS - 0.01), (0.11, HS), (0.40, HS)], bas=False)


def profil_canon_bas():
    r = RCOL
    return [(0.0, HC + 0.003), (r - 0.03, HC + 0.003), (r, HC - 0.03), (r, 2.035), (r + 0.028, 2.022), (r + 0.028, 1.945), (r, 1.932),
            (r, 0.66), (r + 0.028, 0.647), (r + 0.028, 0.57), (r, 0.557), (r, HS - 0.02)]


def rayon_canon(c):
    return math.hypot(abs(c.x) - CX, abs(c.y) - CY)


def panneau(orig, U, V, W, dx, dz, cote):
    """panneau nacré bombé et son cadre de laiton, posés sur un mur ; cote(p) = distance au mur"""
    poly = rect_rond(dx, dz, 0.12, 2)
    ajouter("Corps", bm_prisme_plan(poly, -0.01, 0.045, orig, U, V, W), "Nacre", 0.03, 2,
            filtre=lambda e: all(cote(v.co) > 0.03 for v in e.verts), cachee=lambda p: cote(p) < 0)
    ajouter("Corps", bm_cadre_plan(poly, 0.0, 0.045, 0.0, 0.034, orig, U, V, W), "Laiton")


def etape_corps():
    # murs (les angles sont derrière les canons)
    ajouter("Corps", bm_tube_plan(rect(X, Y), HS - 0.01, HC, *PLANZ), "Nacre")
    cav = rect_rond(*CAV, 3)
    ajouter("Corps", bm_plaque_trouee(rect(X, Y), [cav], (0, 0, HC), (1, 0, 0), (0, 1, 0)), "Graphite")
    ajouter("Corps", bm_tube_plan(cav, Z_FOND - 0.02, HC, *PLANZ, dedans=True), "Satin")
    ajouter("Neon_Interieur", bm_polygone(rect_rond(CAV[0] - 0.01, CAV[1] - 0.01, CAV[2], 3), (0, 0, Z_FOND), (1, 0, 0), (0, 1, 0)),
            "Neon_Interieur")
    # canons d'angle + pastilles de lumière dans la fente
    for sx in (-1, 1):
        for sy in (-1, 1):
            bm = bm_revolution(profil_canon_bas(), (sx * CX, sy * CY, 0), HAUT, 12, depart=math.pi / 12)
            ajouter("Corps", bm, "Nacre", lissage=40, cachee=dans_murs,
                    zones_faces=lambda f: "Laiton" if rayon_canon(f.calc_center_median()) > RCOL * 0.99 + 0.003 else None)
            ajouter("Neon_Fente", bm_cyl((sx * CX, sy * CY, (HC + HL) / 2), HAUT, RCOL - 0.045, 0.046, 12), "Neon_Fente")
    ajouter("Neon_Fente", bm_anneau(rect(X - 0.045, Y - 0.045), rect(X - 0.105, Y - 0.105), HC + 0.004, HL - 0.006), "Neon_Fente")
    # flancs et dos
    for sx in (-1, 1):
        panneau((sx * X, 0, 1.29), (0, sx, 0), HAUT, (sx, 0, 0), 0.68, 0.68, lambda p, s=sx: p.x * s - X)
    panneau((0, Y, 1.17), (-1, 0, 0), HAUT, (0, 1, 0), 1.30, 0.60, lambda p: p.y - Y)
    # poignées : deux platines rondes, une barre coudée d'acier, manchon noir
    for sx in (-1, 1):
        yb, xm = 0.40, sx * (X + 0.045)
        for sy in (-1, 1):
            ajouter("Corps", bm_revolution([(0, 0.05), (0.105, 0.05), (0.125, 0.03), (0.125, -0.005)],
                                           (xm, sy * yb, Z_POIG), (sx, 0, 0), 12), "Laiton", lissage=40)
        chemin = [(xm + sx * 0.02, -yb, Z_POIG), (sx * (X_POIG - 0.05), -yb, Z_POIG), (sx * X_POIG, -yb + 0.06, Z_POIG),
                  (sx * X_POIG, yb - 0.06, Z_POIG), (sx * (X_POIG - 0.05), yb, Z_POIG), (xm + sx * 0.02, yb, Z_POIG)]
        ajouter("Corps", bm_balaye(cercle(0, 0, 0.052, 8), chemin, bouts=False), "Acier", lissage=60)
        ajouter("Corps", bm_cyl((sx * X_POIG, 0, Z_POIG), (0, 1, 0), 0.068, 0.30, 10), "Graphite", 0.015, 1, angle=60)
    # charnières (partie fixe)
    for sx in (-1, 1):
        bras = [(Y - 0.01, 1.86), (Y + 0.05, 1.86), (YAXE, 2.10), (YAXE, HC + 0.02), (YAXE - 0.06, HC - 0.005), (Y - 0.01, HC - 0.02)]
        ajouter("Corps", bm_prisme(bras, sx * XH - 0.10, sx * XH + 0.10, axe="x"), "Acier")
        ajouter("Corps", bm_cyl((sx * XH, YAXE, ZAXE), (1, 0, 0), 0.075, 0.20, 10), "Laiton")


def etape_facade():
    yf = -Y
    # joncs nacrés (cannelures) de part et d'autre du barillet ; ils passent derrière la lunette
    larg = 0.1425
    pts = [(-larg / 2, 0.0), (-larg * 0.40, 0.040), (-larg * 0.17, 0.060), (larg * 0.17, 0.060), (larg * 0.40, 0.040), (larg / 2, 0.0)]
    for sx in (-1, 1):
        for k in range(8):
            xc = sx * (0.35 + larg * (k + 0.5))
            bm = bmesh.new()
            b = [bm.verts.new((xc + a, yf - h, HS + 0.05)) for a, h in pts]
            t = [bm.verts.new((xc + a, yf - h, HC - 0.06)) for a, h in pts]
            for i in range(len(pts) - 1):
                bm.faces.new((b[i], b[i + 1], t[i + 1], t[i]))
            ajouter("Corps", bm, "Nacre", lissage=70)
    # lisses de laiton haute et basse
    for z0, z1 in ((HS - 0.005, HS + 0.065), (HC - 0.075, HC - 0.002)):
        for s in (-1, 1):
            ajouter("Corps", bm_boite(s * 0.90 - 0.66, s * 0.90 + 0.66, yf - 0.085, yf + 0.01, z0, z1), "Laiton", 0.018, 1,
                    filtre=lambda e: all(v.co.y < yf - 0.08 for v in e.verts), cachee=lambda p: p.y > yf)
    # lunette du barillet : lèvre de laiton + couronne d'acier ; fond noir derrière le barillet
    c = (0, yf, ZBAR)
    ri, re = BAGUE
    ajouter("Corps", bm_revolution([(ri, 0.05), (ri, 0.175), (ri + 0.012, 0.195), (ri + 0.034, 0.195), (ri + 0.045, 0.172)], c, AVANT, 40),
            "Laiton", lissage=50)
    ajouter("Corps", bm_revolution([(ri + 0.045, 0.172), (re - 0.024, 0.150), (re, 0.118), (re, -0.01)], c, AVANT, 40), "Laiton", lissage=40)
    ajouter("Corps", bm_polygone(cercle(0, 0, ri + 0.01, 24), (0, yf - 0.066, ZBAR), DROITE, HAUT), "Graphite")


def contour_barillet(R=RB, n=60, creux=0.085, larg=0.27, d=0.0):
    """cercle à 6 cannelures (entre les chambres)"""
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        r = R - d
        for f in range(6):
            af = math.radians(A_CHARGE + 30 + 60 * f)
            e = math.atan2(math.sin(a - af), math.cos(a - af))
            if abs(e) < larg:
                r -= creux * math.cos(e / larg * math.pi / 2) ** 1.5
        pts.append((r * math.cos(a), r * math.sin(a)))
    return pts


def bm_couronne(p0, y0, p1, y1):
    """bande entre deux contours (x, z) de même nombre de points, aux profondeurs y0 et y1, tournée vers le joueur"""
    bm = bmesh.new()
    a = [bm.verts.new((p[0], y0, ZBAR + p[1])) for p in p0]
    b = [bm.verts.new((p[0], y1, ZBAR + p[1])) for p in p1]
    for i in range(len(a)):
        j = (i + 1) % len(a)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.normal_update()
    for f in bm.faces:
        if f.normal.y > 0:
            f.normal_flip()
    bm.normal_update()
    return bm


def etape_barillet():
    c0, c1 = contour_barillet(), contour_barillet(d=0.035)
    orig = (0, 0, ZBAR)
    U, V, W = DROITE, HAUT, AVANT             # W vers le joueur : la cote w = -y
    ajouter("Anim_Barillet", bm_tube_plan(c0, -YB1, -YB0 - 0.035, orig, U, V, W), "Barillet", lissage=40)
    ajouter("Anim_Barillet", bm_couronne(c0, YB0 + 0.035, c1, YB0), "Barillet", lissage=40)
    n, dec = 16, math.pi / 16
    ouv = [cercle(*chambre(k), R_TROU + 0.020, n, dec) for k in range(6)]
    ajouter("Anim_Barillet", bm_plaque_trouee(c1, ouv, (0, YB0, ZBAR), U, V), "Barillet", lissage=30)
    for k in range(6):
        trou = cercle(*chambre(k), R_TROU, n, dec)
        ajouter("Anim_Barillet", bm_couronne(ouv[k], YB0, trou, YB0 + 0.018), "Barillet", lissage=20)
        prof = 0.05 if k == 0 else 0.30
        ajouter("Anim_Barillet", bm_tube_plan(trou, -YB0 - prof, -YB0 - 0.018, orig, U, V, W, dedans=True), "Chambre", lissage=60)
        if k:
            ajouter("Anim_Barillet", bm_polygone(trou, (0, YB0 + prof, ZBAR), U, V), "Chambre")
    # la cartouche : culot de laiton, gorge, amorce bombée ; l'anneau de lumière autour
    cx, cz = chambre(0)
    r = R_CULOT
    prof = [(0.0, 0.040), (0.030, 0.036), (0.048, 0.022), (0.052, 0.026), (0.062, 0.034), (r - 0.022, 0.034), (r, 0.018), (r, -0.05)]
    ajouter("Anim_Barillet", bm_revolution(prof, (cx, YB0, ZBAR + cz), AVANT, 20), "Cartouche", lissage=50)
    ann = [(R_TROU + 0.006, -0.012), (R_TROU + 0.012, 0.014), (R_TROU + 0.046, 0.014), (R_TROU + 0.054, -0.004)]
    ajouter("Neon_Cartouche", bm_revolution(ann, (cx, YB0, ZBAR + cz), AVANT, 24), "Neon_Cartouche")
    # étoile de l'extracteur + axe de laiton
    et = []
    for k in range(24):
        t = 2 * math.pi * k / 24
        rr = 0.165 + 0.042 * math.cos(6 * (t - math.radians(A_CHARGE + 30)))
        et.append((rr * math.cos(t), rr * math.sin(t)))
    ajouter("Anim_Barillet", bm_prisme_plan(et, 0.0, 0.028, (0, YB0, ZBAR), U, V, W), "Graphite", 0.010, 1,
            filtre=lambda e: all(v.co.y < YB0 - 0.02 for v in e.verts), cachee=lambda p: p.y > YB0 - 0.001)
    ajouter("Anim_Barillet", bm_revolution([(0, 0.075), (0.045, 0.068), (0.072, 0.045), (0.078, 0.02)], (0, YB0, ZBAR), AVANT, 14),
            "Laiton", lissage=70)


def profil_couvercle():
    """(retrait, z) de la coque, de bas en haut"""
    pts = [(0.0, HL), (0.0, ZV)]
    af = math.radians(82)
    for k in range(1, 6):
        a = af * k / 5
        pts.append((0.62 * (1 - math.cos(a)) / (1 - math.cos(af)), ZV + (ZT - ZV) * math.sin(a) / math.sin(af)))
    return pts


def etape_couvercle():
    secs = [(rect_rond(X - d, Y - d, max(0.30 - d * 0.25, 0.1), 3), z) for d, z in profil_couvercle()]
    ajouter("Couvercle", bm_empile(secs, bas=False), "Nacre", lissage=60)
    # dessous : rebord + creux + plafond (l'emblème) ; U x V = vers le bas
    cav = rect_rond(*CAV, 3)
    ajouter("Couvercle", bm_plaque_trouee(rect_rond(X, Y, 0.30, 3), [cav], (0, 0, HL), (1, 0, 0), (0, -1, 0)), "Nacre")
    ajouter("Couvercle", bm_tube_plan(cav, HL, Z_PLAF, *PLANZ, dedans=True), "Satin")
    ajouter("Couvercle", bm_polygone(cav, (0, 0, Z_PLAF), (1, 0, 0), (0, -1, 0)), "Dessous")
    # jonc de laiton au bas du couvercle
    zj, ep = (HL + 0.035, HL + 0.085), 0.022
    for s in (-1, 1):
        y0, y1 = sorted((s * (Y - 0.01), s * (Y + ep)))
        ajouter("Couvercle", bm_boite(-1.56, 1.56, y0, y1, *zj), "Laiton", 0.01, 1, cachee=lambda p, s=s: p.y * s < Y,
                filtre=lambda e, s=s: all(v.co.y * s > Y + 0.01 for v in e.verts))
        x0, x1 = sorted((s * (X - 0.01), s * (X + ep)))
        ajouter("Couvercle", bm_boite(x0, x1, -0.86, 0.86, *zj), "Laiton", 0.01, 1, cachee=lambda p, s=s: p.x * s < X,
                filtre=lambda e, s=s: all(v.co.x * s > X + 0.01 for v in e.verts))
    # canons d'angle (haut) : la bouche ouverte, une pastille de lumière au fond
    r, zc = RCOL, Z_CANON
    prof = [(0.155, zc - 0.06), (0.155, zc - 0.012), (0.170, zc), (r - 0.02, zc), (r + 0.012, zc - 0.032), (r + 0.012, zc - 0.115),
            (r - 0.012, zc - 0.140), (r - 0.012, 2.80), (r + 0.028, 2.785), (r + 0.028, 2.705), (r, 2.69), (r, HL + 0.03),
            (r - 0.03, HL - 0.005), (0.0, HL - 0.005)]

    def zone(f):
        c = f.calc_center_median()
        rr = rayon_canon(c)
        return "Laiton" if (rr > r * 0.99 + 0.003 or c.z > zc - 0.035) else None

    def cache(p):
        return abs(p.x) < X - 0.03 and abs(p.y) < Y - 0.03 and HL + 0.001 < p.z < 2.56
    for sx in (-1, 1):
        for sy in (-1, 1):
            ajouter("Couvercle", bm_revolution(prof, (sx * CX, sy * CY, 0), HAUT, 12, depart=math.pi / 12), "Acier",
                    zones_faces=zone, lissage=40, cachee=cache)
            ajouter("Neon_Canons_C", bm_polygone(cercle(0, 0, 0.156, 10), (sx * CX, sy * CY, zc - 0.045), (1, 0, 0), (0, 1, 0)),
                    "Neon_Canons_C")
    # bande d'acier (la bande de visée du revolver), du devant au dos, chants de laiton
    ch = [(0, -Y + d, z) for d, z in profil_couvercle()[1:]]
    ch = [(0, -Y, HL + 0.09)] + ch + [(x, -y, z) for x, y, z in reversed(ch)] + [(0, Y, HL + 0.09)]
    sec = [(-0.050, -0.20), (-0.050, 0.20), (-0.028, 0.245), (0.02, 0.245), (0.02, -0.245), (-0.028, -0.245)]
    ajouter("Couvercle", bm_balaye(sec, ch, haut=(1, 0, 0)), "Acier", lissage=30,
            zones_faces=lambda f: "Laiton" if abs(f.normal.x) > 0.4 else None)
    # médaillon : cadran noir, lunette de laiton, cabochon de lumière, mire tournante
    prof = [(0.0, Z_MED), (0.405, Z_MED), (0.405, Z_MED + 0.03), (0.42, Z_MED + 0.05), (0.465, Z_MED + 0.05), (0.50, Z_MED + 0.015),
            (0.52, Z_MED - 0.075)]
    ajouter("Couvercle", bm_revolution(prof, (0, 0, 0), HAUT, 28), "Laiton", lissage=35,
            zones_faces=lambda f: "Graphite" if f.calc_center_median().z < Z_MED + 0.001 and f.calc_center_median().xy.length < 0.40 else None)
    ajouter("Neon_Cabochon_C", bm_revolution([(0, Z_MED + 0.095), (0.055, Z_MED + 0.085), (0.10, Z_MED + 0.055), (0.125, Z_MED)],
                                             (0, 0, 0), HAUT, 14), "Neon_Cabochon_C")
    zm = Z_MED + 0.045
    ajouter("Anim_Mire_C", bm_tore((0, 0, zm), HAUT, 0.265, 0.020, 24, 5), "Laiton", lissage=80)
    for k in range(4):
        bm = bm_boite(0.165, 0.375, -0.017, 0.017, zm - 0.016, zm + 0.020)
        ajouter("Anim_Mire_C", transformer(bm, Matrix.Rotation(math.radians(90 * k), 4, "Z")), "Laiton", 0.006, 1)
    # charnières (partie qui tourne)
    for sx in (-1, 1):
        bras = [(Y - 0.01, HL + 0.10), (Y - 0.01, HL + 0.33), (Y + 0.05, HL + 0.33), (YAXE, HL + 0.045), (YAXE, HL - 0.05), (YAXE - 0.06, HL + 0.02)]
        for d0, d1 in ((-0.22, -0.11), (0.11, 0.22)):
            ajouter("Couvercle", bm_prisme(bras, sx * XH + d0, sx * XH + d1, axe="x"), "Acier")
            ajouter("Couvercle", bm_cyl((sx * XH + (d0 + d1) / 2, YAXE, ZAXE), (1, 0, 0), 0.075, 0.11, 10), "Laiton")


def etape_serrure():
    y0, z0 = PC
    # deux joues d'acier + platine noire entre elles + têtes d'axe en laiton
    joue = [(-1.02, 2.245), (y0 + 0.08, 2.245)]
    for k in range(7):
        a = math.radians(-65 - 27 * k)
        joue.append((y0 + 0.150 * math.cos(a), z0 + 0.150 * math.sin(a)))
    joue += [(y0 + 0.10, z0 + 0.19), (-1.20, z0 + 0.27), (-1.02, z0 + 0.27)]
    joue = joue[::-1]
    for s in (-1, 1):
        a, b = sorted((s * 0.115, s * 0.205))
        ajouter("Serrure", bm_prisme(joue, a, b, axe="x"), "Acier", 0.020, 1, angle=40, cachee=lambda p: p.y > -Y + 0.06 and p.z < 2.6)
        ajouter("Serrure", bm_revolution([(0, 0.045), (0.05, 0.042), (0.088, 0.028), (0.098, 0.0), (0.098, -0.03)],
                                         (s * 0.205, y0, z0), (s, 0, 0), 14), "Laiton", lissage=50)
    plat = [(-1.02, 2.255), (-1.31, 2.255), (-1.31, z0 + 0.10), (-1.24, z0 + 0.22), (-1.02, z0 + 0.22)]
    ajouter("Serrure", bm_prisme(plat[::-1], -0.12, 0.12, axe="x"), "Graphite", cachee=lambda p: p.y > -Y + 0.06)


def profil_chien():
    """(dy, dz) par rapport à l'axe, chien ABATTU : bossage, bras cintré, tête, crête en crochet (l'ergot du pouce)"""
    pts = []
    for k in range(8):
        a = math.radians(-40 + 32 * k)
        pts.append((0.118 * math.cos(a), 0.118 * math.sin(a)))
    return pts + [(-0.150, -0.15), (-0.205, -0.33), (-0.235, -0.52), (-0.262, -0.635), (-0.315, -0.665), (-0.375, -0.630), (-0.425, -0.545),
                  (-0.465, -0.425), (-0.505, -0.430), (-0.505, -0.575), (-0.465, -0.715), (-0.390, -0.825), (-0.320, -0.895), (-0.250, -0.925),
                  (-0.185, -0.915), (-0.160, -0.880), (-0.155, -0.700), (-0.130, -0.520), (-0.085, -0.340), (0.005, -0.200)]


def etape_chien():
    y0, z0 = PC

    def arme(bm):
        return tourner(bm, (0, y0, z0), "X", -ARME)
    bm = bm_prisme([(y0 + a, z0 + b) for a, b in profil_chien()], -0.095, 0.095, axe="x")
    ajouter("Anim_Percuteur", arme(bm), "Graphite", 0.022, 1, angle=50, lissage=50)
    # le percuteur de laiton, qui frappe l'amorce ; une rondelle de laiton sur chaque flanc de la tête
    prof = [(0.080, -0.180), (0.080, -0.128), (0.066, -0.112), (0.046, -0.104), (0.040, -0.084), (0, -0.078)]
    ajouter("Anim_Percuteur", arme(bm_revolution(prof, (0, y0, ZBAR + RCH), (0, 1, 0), 14)), "Laiton", lissage=45)
    for s in (-1, 1):
        bm = bm_revolution([(0, 0.016), (0.040, 0.014), (0.056, 0.0), (0.056, -0.01)], (s * 0.095, y0 - 0.245, ZBAR + RCH), (s, 0, 0), 12)
        ajouter("Anim_Percuteur", arme(bm), "Laiton", lissage=60)


def marqueurs():
    cx, cz = chambre(0)
    return {
        "Marqueur_Charniere_A": (XH + 0.30, YAXE, ZAXE), "Marqueur_Charniere_B": (-XH - 0.30, YAXE, ZAXE),
        "Marqueur_Centre": (0, 0, 1.55), "Marqueur_Dessous": (0, 0, 0.0), "Marqueur_Avant": (0, -Y - 1.0, 1.55),
        "Marqueur_Pivot_Barillet": (0, (YB0 + YB1) / 2, ZBAR),
        "Marqueur_Pivot_Percuteur": (0, PC[0], PC[1]),
        "Marqueur_Pivot_Mire": (0, 0, Z_MED + 0.045),
        "Marqueur_Percussion": (0, YB0 - 0.05, ZBAR + RCH),
        "Marqueur_Eclat_1": (cx, YB0 - 0.06, ZBAR + cz),
        "Marqueur_Eclat_2_C": (-CX, -CY, Z_CANON + 0.05),
        "Marqueur_Eclat_3_C": (CX, -CY, Z_CANON + 0.05),
        "Marqueur_Eclat_4_C": (0.0, -0.44, Z_MED + 0.08),
        "Marqueur_Eclat_5": (-X_POIG - 0.05, -0.30, Z_POIG + 0.05),
        "Marqueur_Eclat_6": (0.60, -Y - 0.21, ZBAR + 0.56),
        "Marqueur_Eclat_7": (-CX - 0.20, -CY - 0.24, 0.61),
        "Marqueur_Lueur": (0.0, -Y - 1.6, 3.45), "Marqueur_Jaillissement": (0.0, 0.0, Z_FOND + 0.05),
    }


def construire(coll):
    for f in (etape_socle, etape_corps, etape_facade, etape_barillet, etape_couvercle, etape_serrure, etape_chien):
        f()
    objs = poser_pieces(coll, ["Corps", "Couvercle", "Serrure"])
    for n, p in marqueurs().items():
        objs[n] = poser_marqueur(coll, n, p)
    t = {n: triangles(o) for n, o in objs.items() if not n.startswith("Marqueur")}
    print("   triangles :", t, "TOTAL", sum(t.values()))
    return objs


# ===================================================================================================  PEINTURE
R_ACIER = [(0.0, (34, 37, 47)), (0.24, (82, 89, 104)), (0.42, (138, 147, 163)), (0.58, (190, 199, 213)), (0.76, (232, 237, 245)), (1.0, (255, 255, 255))]
R_BARIL = [(0.0, (18, 21, 30)), (0.24, (42, 48, 63)), (0.44, (76, 85, 106)), (0.62, (126, 138, 162)), (0.80, (198, 208, 226)), (1.0, (250, 252, 255))]
R_LAITON = [(0.0, (110, 58, 10)), (0.24, (178, 110, 28)), (0.42, (228, 164, 56)), (0.60, (250, 204, 98)), (0.80, (255, 236, 164)), (1.0, (255, 251, 226))]
R_OR = [(0.0, (120, 58, 8)), (0.24, (196, 116, 24)), (0.46, (246, 176, 48)), (0.66, (255, 212, 92)), (0.84, (255, 238, 160)), (1.0, (255, 252, 226))]
R_GRAPHITE = [(0.0, (16, 18, 25)), (0.3, (32, 36, 46)), (0.5, (50, 55, 68)), (0.75, (92, 100, 118)), (1.0, (168, 178, 198))]


def f_metal(Tl, pts, force=1.0, ao=0.65, ombre=(20, 20, 30), arete=0.55, rugo=0.24, metal=0.25, plus=0.0, strie=None):
    e = 0.44 + (reflets(Tl.NL) - 0.44) * force + plus
    if strie is not None:
        e = e + strie
    ar = usure_claire(Tl)
    e = e + ar * arete * 0.5
    C = rampe(np.clip(e, 0, 1), pts)
    k = 1 - ao * (1 - np.clip(Tl.AO, 0, 1))
    Tl.C[:] = mix(c01(ombre)[None, :], C, k)
    Tl.R[:] = rugo - 0.05 * ar
    Tl.M[:] = metal


def brosse(P, axe, pas=0.035, g=3):
    """fines stries de brossage : bruit serré le long de l'axe donné, très étiré sur les deux autres"""
    e1, e2 = [6.0] * 3, [3.0] * 3
    e1[axe], e2[axe] = pas, pas * 2.7
    return (bruit(P, e1, g) - 0.5) * 0.6 + (bruit(P, e2, g + 1) - 0.5) * 0.4


def degres15(x, y, r, pas=15.0, dec=0.0):
    """distance (studs) au plus proche rayon d'une graduation tous les « pas » degrés"""
    a = np.degrees(np.arctan2(y, x)) - dec
    return np.abs((a / pas + 0.5) % 1 - 0.5) * pas * math.pi / 180 * r


LARG_JONC = 0.1425


def s_nacre(Tl):
    P, NL = Tl.P, Tl.NL
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    # nacre : grandes ondes douces rose pêche / bleu glacier / vert d'eau, très claires, sur un blanc chaud
    w1 = bruit(P, (1.2, 1.2, 0.9), 11)
    w2 = bruit(P, (0.45, 0.45, 0.36), 12)
    ph = 1.9 * w1 + 0.55 * w2 + 0.20 * (x + 0.6 * z)
    b = 0.5 + 0.5 * np.sin(2 * np.pi * ph)
    b2 = 0.5 + 0.5 * np.sin(2 * np.pi * (ph + 0.36))
    base = mix(c01((240, 231, 218))[None, :], c01((252, 246, 236))[None, :], sstep(HS, 2.7, z))
    iris = mix(c01((255, 208, 188))[None, :], c01((188, 226, 248))[None, :], b)
    iris = mix(iris, c01((208, 246, 216))[None, :], b2 * 0.40)
    C = mix(base, iris, np.full(len(z), 0.62, np.float32))
    C = C * (1.0 + 0.18 * (np.clip(reflets(NL), 0, 1) - 0.40))[:, None]
    C = mix(C, c01((255, 254, 252))[None, :], usure_claire(Tl) * 0.6)
    k = (1 - 0.62 * (1 - np.clip(Tl.AO, 0, 1))) * (1 - 0.30 * (1 - np.clip(Tl.AOC, 0, 1)))
    C = mix(c01((150, 124, 112))[None, :], C, k)
    Tl.C[:] = C
    Tl.R[:] = 0.20
    Tl.M[:] = 0.0
    # façade : filet d'or au creux de chaque cannelure
    u = (np.abs(x) - 0.35) / LARG_JONC
    creux = np.abs(u - np.round(u)) * LARG_JONC
    m = (y < -Y + 0.002) & (z < HC - 0.05) & (z > HS + 0.04) & (np.abs(x) > 0.34) & (np.abs(x) < 1.50)
    Tl.poser((214, 150, 58), lisse_bande(creux, 0.013, 0.012) * m * 0.95)
    # couvercle : double filet d'or incrusté qui suit le bord, de part et d'autre de la bande
    d = np.minimum(X - np.abs(x), Y - np.abs(y))
    ax, ay = X - np.abs(x), Y - np.abs(y)
    rc = 0.62                                                      # coins arrondis du filet
    coin = (ax < rc) & (ay < rc)
    d = np.where(coin, rc - np.hypot(rc - ax, rc - ay), d)
    haut = (z > HL + 0.30) & (np.abs(x) > 0.24)
    Tl.poser((224, 160, 66), np.maximum(lisse_bande(d - 0.205, 0.014, 0.012), lisse_bande(d - 0.255, 0.006, 0.010) * 0.8) * haut)
    # flancs : filet d'or fin dans le panneau
    pan = np.maximum(np.abs(y), np.abs(z - 1.29))
    Tl.poser((224, 160, 66), lisse_bande(pan - 0.575, 0.008, 0.010) * (np.abs(x) > X + 0.03) * 0.9)


def s_acier(Tl):
    P = Tl.P
    z = P[:, 2]
    canon = np.hypot(np.abs(P[:, 0]) - CX, np.abs(P[:, 1]) - CY) < RCOL + 0.05
    f_metal(Tl, R_ACIER, 1.05, strie=np.where(canon, brosse(P, 2, 0.030) * 0.05, brosse(P, 0, 0.030) * 0.09), rugo=0.26)
    # canons : reflets francs le long du tube, lus sur l'azimut de la normale (la vue des vitrines est à -35°)
    az = np.degrees(np.arctan2(Tl.NL[:, 0], -Tl.NL[:, 1]))

    def bande(c, demi, flou):
        return lisse_bande((az - c + 180) % 360 - 180, demi, flou)
    e = 0.50 - 0.30 * bande(-14, 13, 26) - 0.22 * bande(-92, 10, 22) + 0.22 * bande(-52, 22, 24) + 0.42 * bande(-60, 7.5, 6)
    e = e + 0.30 * bande(27, 6, 8) - 0.26 * bande(62, 14, 26) + 0.30 * bande(118, 9, 10) + 0.25 * bande(170, 16, 24) - 0.20 * bande(-130, 18, 26)
    h = np.where(z < HC, sstep(HS, HC, z), sstep(HL, Z_CANON, z))
    e = e * (0.82 + 0.22 * h) + brosse(P, 2, 0.030) * 0.05
    tube = canon & (np.abs(Tl.N[:, 2]) < 0.3)
    k = (1 - 0.55 * (1 - np.clip(Tl.AO, 0, 1)))[:, None]
    Tl.C[:] = np.where(tube[:, None], rampe(np.clip(e, 0, 1), R_ACIER) * k + c01((20, 20, 30))[None, :] * (1 - k), Tl.C)
    # reflets francs en biais sur la bande du couvercle
    bandeau = (z > HL + 0.05) & (np.abs(Tl.N[:, 0]) < 0.3) & ~canon & (np.abs(P[:, 0]) < 0.25)
    t = z * 0.9 - P[:, 1] * 0.8 + P[:, 0] * 0.55
    f = np.maximum(lisse_bande((t - 0.10) % 1.55 - 0.40, 0.12, 0.05), lisse_bande((t - 0.10) % 1.55 - 0.62, 0.03, 0.03) * 0.8)
    Tl.poser((246, 249, 255), f * bandeau * 0.62)
    # bande du couvercle : deux filets gravés
    b = (np.abs(P[:, 0]) < 0.26) & (z > HL + 0.05) & (np.abs(Tl.N[:, 0]) < 0.3) & ~canon & (np.abs(P[:, 1]) < Y + 0.08)
    f1 = lisse_bande(np.abs(P[:, 0]) - 0.185, 0.008, 0.008)
    Tl.poser((40, 45, 58), f1 * b * 0.8)
    Tl.H[:] -= 0.006 * f1 * b


def s_laiton(Tl):
    f_metal(Tl, R_LAITON, 1.1, ao=0.6, ombre=(60, 30, 14), rugo=0.22, strie=brosse(Tl.P, 2, 0.028) * 0.06,
            plus=0.03 + 0.20 * (Tl.P[:, 1] < YB0 - 0.12))         # la masse du chien : plus claire (vue par-dessous)
    # lunette du barillet : graduation noire gravée dans l'or (un trait tous les 15°, six grands), reflets tournés
    P = Tl.P
    x, y, z = P[:, 0], P[:, 1], P[:, 2] - ZBAR
    r, a = np.hypot(x, z), np.arctan2(z, x)
    face = (y < -Y - 0.05) & (y > YB0 + 0.05) & (r > BAGUE[0] - 0.01) & (r < BAGUE[1] + 0.004) & (Tl.N[:, 1] < -0.5)
    e = 0.56 + 0.26 * np.cos(2 * (a - math.radians(128))) + 0.10 * np.cos(4 * (a - math.radians(20))) + 0.08 * z
    Tl.C[:] = np.where(face[:, None], rampe(np.clip(e, 0, 1), R_LAITON), Tl.C)
    m = face & (r > BAGUE[0] + 0.050)
    d60 = degres15(x, z, r, 60, 30)
    t = np.maximum(lisse_bande(degres15(x, z, r), 0.0075, 0.009) * (r > BAGUE[0] + 0.066) * (d60 > 0.05), lisse_bande(d60, 0.018, 0.009))
    Tl.poser((62, 36, 16), t * m * 0.9)
    Tl.H[:] -= 0.006 * t * m


def s_graphite(Tl):
    f_metal(Tl, R_GRAPHITE, 0.85, ao=0.7, ombre=(6, 6, 10), rugo=0.36, metal=0.15, arete=0.9, plus=0.02, strie=(bruit(Tl.P, 0.05, 5) - 0.5) * 0.05)
    P, z = Tl.P, Tl.P[:, 2]
    x, y = P[:, 0], P[:, 1]
    # chien : la crête (l'ergot du pouce) est dorée, striée ; lue dans la pose « abattue »
    ca, sa = math.cos(math.radians(ARME)), math.sin(math.radians(ARME))
    dy, dz = y - PC[0], z - PC[1]
    ly, lz = dy * ca - dz * sa, dy * sa + dz * ca
    crete = (y < -1.62) & (np.abs(x) < 0.12) & (ly < -0.285)
    or_ = rampe(np.clip(0.62 + (reflets(Tl.NL) - 0.44) * 0.9, 0.22, 1), R_LAITON)
    Tl.C[:] = np.where(crete[:, None], or_, Tl.C)
    strie = lisse_bande((lz % 0.052) - 0.026, 0.008, 0.008) * crete * (lz > -0.72) * (np.abs(x) < 0.082) * (Tl.N[:, 1] < -0.2)
    Tl.poser((150, 88, 22), strie * 0.8)
    Tl.poser((236, 178, 78), lisse_bande(ly + 0.272, 0.007, 0.008) * (y < -1.62) * (np.abs(x) < 0.12))
    # cadran du médaillon : graduation claire
    r = np.hypot(P[:, 0], P[:, 1])
    m = (Tl.N[:, 2] > 0.9) & (np.abs(z - Z_MED) < 0.01) & (r < 0.41)
    Tl.poser((238, 206, 140), lisse_bande(degres15(P[:, 0], P[:, 1], r), 0.006, 0.010) * lisse_bande(r - 0.375, 0.018, 0.008) * m * 0.9)
    Tl.poser((238, 206, 140), lisse_bande(r - 0.17, 0.007, 0.010) * m * 0.9)


def s_barillet(Tl):
    P = Tl.P
    x, z = P[:, 0], P[:, 2] - ZBAR
    r, a = np.hypot(x, z), np.arctan2(z, x)
    face = Tl.N[:, 1] < -0.95
    cone = 0.50 + 0.24 * np.cos(2 * (a - math.radians(128))) + 0.08 * np.cos(4 * (a - math.radians(20)))
    rond = (bruit(np.stack([r, r * 0, r * 0], -1), (0.020, 9, 9), 7) - 0.5) * 0.07
    f_metal(Tl, R_BARIL, 1.15, plus=0.06, strie=np.where(face, 0.0, brosse(P, 1, 0.030) * 0.08), rugo=0.24, ao=0.7)
    C = rampe(np.clip(cone + rond + 0.10 * sstep(-0.6, 0.6, z), 0, 1), R_BARIL) * (1 - 0.35 * (1 - np.clip(Tl.AOC, 0, 1)))[:, None]
    # ombre douce autour des bouches + filet gravé entre les chambres et l'axe
    dmin = np.full_like(r, 9.0)
    for k in range(6):
        cx, cz = chambre(k)
        dmin = np.minimum(dmin, np.hypot(x - cx, z - cz))
    C = C * (1 - 0.22 * (1 - sstep(R_TROU + 0.02, R_TROU + 0.075, dmin)))[:, None]
    Tl.C[:] = np.where(face[:, None], C, Tl.C)
    g = lisse_bande(r - 0.235, 0.006, 0.008) * face
    Tl.poser((20, 23, 32), g * 0.8)
    Tl.H[:] -= 0.005 * g


def s_chambre(Tl):
    P = Tl.P
    canon = P[:, 2] > 2.7
    t = np.clip((P[:, 1] - YB0) / 0.30, 0, 1)
    C = rampe(t, [(0.0, (70, 76, 92)), (0.12, (40, 44, 56)), (0.45, (18, 20, 27)), (1.0, (9, 10, 15))])
    C = C * (1 + 0.5 * np.clip(Tl.N[:, 2], 0, 1) * (t < 0.9))[:, None]
    Tl.C[:] = np.where(canon[:, None], c01((46, 46, 54))[None, :], C)
    Tl.R[:] = 0.6


def s_cartouche(Tl):
    P = Tl.P
    cx, cz = chambre(0)
    x, z = P[:, 0] - cx, P[:, 2] - ZBAR - cz
    r, a = np.hypot(x, z), np.arctan2(z, x)
    f_metal(Tl, R_OR, 1.1, ao=0.35, ombre=(120, 60, 10), rugo=0.16, plus=0.10)
    face = Tl.N[:, 1] < -0.9
    e = 0.62 + 0.26 * np.cos(2 * (a - math.radians(125))) + 0.10 * sstep(-0.12, 0.12, z)
    Tl.C[:] = np.where((face & (r > 0.055))[:, None], rampe(np.clip(e, 0, 1), R_OR), Tl.C)
    g = lisse_bande(r - 0.104, 0.0055, 0.007) * face
    Tl.poser((168, 92, 16), g * 0.85)
    Tl.H[:] -= 0.004 * g
    cuivre = [(0, (176, 92, 44)), (0.5, (246, 178, 120)), (1, (255, 244, 224))]
    Tl.C[:] = mix(Tl.C, rampe(np.clip(0.72 + 1.6 * z - 0.9 * x, 0, 1), cuivre), 1 - sstep(0.044, 0.050, r))


def s_satin(Tl):
    P, N = Tl.P, Tl.N
    z = P[:, 2]
    bas = z < HC
    base = mix(c01((244, 226, 194))[None, :], c01((196, 176, 150))[None, :], sstep(Z_FOND, HC, z))
    u = P[:, 0] * (-N[:, 1]) + P[:, 1] * N[:, 0]
    s = 0.44
    a, b = (u + z) / s, (u - z) / s
    da, db = np.abs(a - np.round(a)) * s, np.abs(b - np.round(b)) * s
    m = (bas & (z > Z_FOND + 0.02) & (z < HC - 0.17)).astype(np.float32)
    k = np.clip(np.minimum(da, db) / (s * 0.354), 0, 1)
    piq = lisse_bande(np.minimum(da, db), 0.010, 0.012) * m
    bou = (1 - sstep(0.024, 0.032, np.hypot(da, db))) * m
    C = base * (1 + m * (0.30 * np.sqrt(k) - 0.18))[:, None]
    Tl.C[:] = mix(c01((110, 88, 70))[None, :], C, 1 - 0.35 * (1 - np.clip(Tl.AO, 0, 1)))
    Tl.poser((150, 122, 92), piq * 0.6)
    Tl.poser((250, 206, 120), bou)
    Tl.H[:] += m * 0.014 * np.sqrt(k) - 0.006 * piq + 0.008 * bou
    Tl.R[:] = np.where(bou > 0.5, 0.25, 0.62)
    Tl.poser((236, 190, 104), lisse_bande(z - (HC - 0.11), 0.014, 0.010) * bas)


def s_dessous(Tl):
    """plafond du couvercle (vu en grand à l'ouverture) : soleil champagne, barillet, UNE cartouche"""
    P = Tl.P
    x, y = P[:, 0], P[:, 1]
    s_nacre(Tl)
    Tl.C[:] = Tl.C * 0.97
    r, a = np.hypot(x, y), np.arctan2(-y, x)
    bord = np.minimum(CAV[0] - np.abs(x), CAV[1] - np.abs(y))
    ray = sstep(-0.12, 0.12, np.cos(24 * a)) * sstep(0.56, 0.60, r) * sstep(0.135, 0.150, bord)
    Tl.poser((240, 190, 104), ray * 0.85)
    Tl.poser((196, 146, 74), np.maximum(lisse_bande(bord - 0.105, 0.012, 0.010), lisse_bande(bord - 0.065, 0.006, 0.008)))
    con = 0.52 + 0.22 * np.cos(2 * (a - math.radians(125)))
    Tl.C[:] = mix(Tl.C, rampe(np.clip(con, 0, 1), R_ACIER), 1 - sstep(0.530, 0.540, r))
    Tl.poser((206, 154, 78), lisse_bande(r - 0.548, 0.022, 0.010))
    for k in range(6):
        t = math.radians(90 + 60 * k)
        zz = -y - 0.33 * math.sin(t)
        d = np.hypot(x - 0.33 * math.cos(t), zz)
        Tl.poser((236, 242, 250), lisse_bande(d - 0.130, 0.010, 0.008) * 0.9)
        trou = 1 - sstep(0.122, 0.130, d)
        if k == 0:
            Tl.C[:] = mix(Tl.C, rampe(np.clip(0.62 + 2.0 * zz, 0, 1), R_OR), trou)
            Tl.poser((160, 86, 14), lisse_bande(d - 0.086, 0.006, 0.007))
            Tl.poser((255, 236, 206), 1 - sstep(0.036, 0.043, d))
        else:
            Tl.poser((22, 24, 32), trou)
    Tl.poser((206, 154, 78), 1 - sstep(0.070, 0.078, r))
    Tl.R[:] = 0.3


SPECS = {"Nacre": s_nacre, "Acier": s_acier, "Graphite": s_graphite, "Laiton": s_laiton, "Barillet": s_barillet, "Chambre": s_chambre,
         "Cartouche": s_cartouche, "Satin": s_satin, "Dessous": s_dessous}


def poids_uv(objet, zone, f):
    c = f.calc_center_median()
    if f.normal.z < -0.7 and c.z < 0.2:
        return 0.2
    k = {"Chambre": 0.6, "Satin": 0.62, "Cartouche": 3.0, "Dessous": 0.95, "Graphite": 0.85}.get(zone, 1.0)
    if objet == "Anim_Barillet":
        k *= 1.7
    elif objet in ("Serrure", "Anim_Percuteur", "Anim_Mire_C"):
        k *= 1.35
    if c.y > Y - 0.01 and f.normal.y > 0.5:
        k *= 0.6                                 # le dos
    if c.z < 0.1:
        k *= 0.5
    if objet == "Corps" and c.y < -Y - 0.09 and math.hypot(c.x, c.z - ZBAR) < 0.88:
        k *= 1.9                                 # la lunette
    if objet == "Corps" and zone == "Nacre" and abs(c.y + Y) < 0.002:
        k *= 0.25                                # le mur caché derrière les joncs
    if objet == "Corps" and zone == "Graphite" and (abs(c.z - HC) < 0.01 or abs(c.z - HS) < 0.02):
        k *= 0.6
    return k


# ===================================================================================================  MOUVEMENTS + CONTRÔLES
def mat_autour(p, axe, ang):
    p = Vector(p)
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(ang), 4, Vector(axe)) @ Matrix.Translation(-p)


def mat_ouverture(ang):
    return mat_autour((XH + 0.30, YAXE, ZAXE), (-1, 0, 0), ang)


def mat_cran(ang):
    return mat_autour((0, 0, ZBAR), AVANT, ang)


def mat_chien(ang):
    return mat_autour((0, PC[0], PC[1]), (1, 0, 0), ang)


def poser(objs, ouvert=0.0, cran=0.0, chute=0.0, mire=0.0):
    """ouvert (deg), cran (deg, -60 = la cartouche à midi), chute du chien (deg, ARME = abattu), mire (deg)"""
    L = mat_ouverture(ouvert)
    for n, o in objs.items():
        o.matrix_world = L if suit(n) in ("Couvercle", "Serrure") else Matrix.Identity(4)
    objs["Anim_Barillet"].matrix_world = objs["Neon_Cartouche"].matrix_world = mat_cran(cran)
    objs["Anim_Percuteur"].matrix_world = L @ mat_chien(chute)
    objs["Anim_Mire_C"].matrix_world = L @ mat_autour((0, 0, 0), HAUT, mire)


def controles(objs):
    r = {}
    vis = {n: o for n, o in objs.items() if not n.startswith("Marqueur")}

    def pres(c):
        return math.hypot(c.y - YAXE, c.z - ZAXE) < 0.14
    tf = bvh([o for n, o in vis.items() if suit(n) == "Corps"], exclure=pres)
    mob = [o for n, o in vis.items() if suit(n) == "Couvercle"]
    libre = 0
    for ang in range(4, 181, 4):
        if tf.overlap(bvh(mob, M=mat_ouverture(ang), exclure=pres)):
            break
        libre = ang
    r["ouverture_libre_deg"] = libre
    bari = [objs["Anim_Barillet"], objs["Neon_Cartouche"]]
    corps = bvh([objs["Corps"]])
    r["barillet_contacts"] = [a for a in range(0, 61, 5) if corps.overlap(bvh(bari, M=mat_cran(-a)))]
    # le chien tombe sans rien toucher (barillet déjà tourné d'un cran)
    decor, bar, ser = bvh([objs["Corps"], objs["Couvercle"]]), bvh(bari, M=mat_cran(-60)), bvh([objs["Serrure"]])
    chien = {a: bvh([objs["Anim_Percuteur"]], M=mat_chien(a)) for a in list(range(-6, int(ARME), 3)) + [ARME]}
    r["chien_contacts"] = [a for a, t in chien.items() if t.overlap(decor) or t.overlap(bar)]
    r["chien_dans_joues"] = [a for a, t in chien.items() if t.overlap(ser)]
    M = mat_chien(ARME)
    r["chien_abattu_distance_amorce"] = round(min(bar.find_nearest(M @ v.co)[3] for v in objs["Anim_Percuteur"].data.vertices), 3)
    r["mire_touche_medaillon"] = bool(bvh([objs["Anim_Mire_C"]]).overlap(bvh([objs["Couvercle"], objs["Neon_Cabochon_C"]])))
    return r


# ===================================================================================================  RENDUS
AZ, EL = -35.0, 22.0             # caméra commune aux caisses (contrat)
FOND_CLAIR = dict(bas=(222, 234, 255), haut=(108, 172, 255), halo=(255, 255, 255), halo_force=0.5)
FOND_SOMBRE = dict(bas=(20, 24, 40), haut=(7, 9, 16), halo=(96, 78, 44), halo_force=0.55)
# la caisse est claire : la clé est plus douce que pour les 5 autres (sinon le blanc brûle)
CLAIR = dict(cle=1300, appoint=780, contour=1600, dessus=80)
SOMBRE = dict(sombre=True, cle=1250, appoint=420, contour=2400, dessus=60)
PARTIES = ("Serrure", "Anim_Percuteur")       # ce qui s'envole à l'ouverture


def neons(objs, couleur, force):
    for n, o in objs.items():
        if n.startswith("Neon_"):
            un_seul_materiau(o, mat_neon("Studio_Neon_" + n, couleur, force))


def studio(sc, coll, c, sombre=False, cle=2000, appoint=800, contour=2400, dessus=120):
    nettoyer_studio(coll)
    sol_ombre(coll)
    monde(sc, (40, 44, 60) if sombre else (196, 206, 236), force=0.35 if sombre else 0.45)
    lampe(coll, "Studio_Cle", c + direction(-78, 52) * 11, c, cle, 5.5, (1.0, 0.97, 0.92))
    lampe(coll, "Studio_Appoint", c + direction(38, 14) * 12, c, appoint, 8.0, (0.94, 0.96, 1.0))
    lampe(coll, "Studio_Contour", c + direction(100, 18) * 10, c, contour, 3.0, (0.72, 0.84, 1.0))
    lampe(coll, "Studio_Dessus", c + Vector((0.0, 1.5, 9.0)), c, dessus, 8.0)


def cacher(objs, oui):
    for n in PARTIES:
        objs[n].hide_render = oui


def rendus(sc, coll, objs):
    vis = [o for n, o in objs.items() if not n.startswith("Marqueur")]
    poser(objs)
    mn, mx, _ = boite(vis)
    c = (mn + mx) / 2
    ech = 24 if RAPIDE else 160
    R = ESSAIS or os.path.join(DOSSIER, "rendus")
    os.makedirs(R, exist_ok=True)
    T = (960, 540) if RAPIDE else (1920, 1080)

    if "vitrine" in RENDUS:
        regler_rendu(sc, ech, transparent=True)
        studio(sc, coll, c, **CLAIR)
        neons(objs, ACCENT, 1.6)
        camera(sc, coll, direction(AZ, EL), 50, (0.55, 0.74), T, vis)
        rendu_compose(sc, coll, os.path.join(R, "vitrine.png"), FOND_CLAIR)

    if "sombre" in RENDUS:
        regler_rendu(sc, ech, transparent=True)
        studio(sc, coll, c, **SOMBRE)
        neons(objs, ACCENT, 2.2)
        camera(sc, coll, direction(AZ, EL), 50, (0.55, 0.74), T, vis)
        rendu_compose(sc, coll, os.path.join(R, "vitrine_sombre.png"), FOND_SOMBRE, ombre=0.7)

    if "dos" in RENDUS:
        regler_rendu(sc, ech, transparent=True)
        studio(sc, coll, c, **CLAIR)
        lampe(coll, "Studio_Dos", c + direction(150, 40) * 11, c, 420, 5.0)
        neons(objs, ACCENT, 1.6)
        camera(sc, coll, direction(145, 24), 50, (0.55, 0.74), T, vis)
        rendu_compose(sc, coll, os.path.join(R, "dos.png"), FOND_CLAIR)

    if "ouverte" in RENDUS:
        regler_rendu(sc, ech, transparent=True)
        studio(sc, coll, c, sombre=True, cle=1000, appoint=360, contour=2200, dessus=60)
        poser(objs, ouvert=110, cran=-60)
        cacher(objs, True)
        neons(objs, RARETE_OUVERTE, 3.0)
        ci = Vector((0, 0, Z_FOND + 0.5))
        lampe(coll, "Lueur_Jaillit", ci + Vector((0, -0.3, 2.6)), ci + Vector((0, 0, 5)), 40, 1.6, tuple(lin(RARETE_OUVERTE)[:3]), typ="POINT")
        camera(sc, coll, direction(AZ + 5, 34), 50, (0.56, 0.80), T, [o for o in vis if o.name not in PARTIES])
        rendu_compose(sc, coll, os.path.join(R, "ouverte.png"), dict(FOND_SOMBRE, halo=(150, 124, 76)), ombre=0.7)
        poser(objs)
        cacher(objs, False)

    if "gros_plan" in RENDUS:
        regler_rendu(sc, ech, transparent=True)
        studio(sc, coll, c, **CLAIR)
        neons(objs, ACCENT, 1.6)
        cam = camera(sc, coll, direction(-26, 12), 85, (0.46, 0.80), T, [objs["Serrure"], objs["Anim_Barillet"]])
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = (cam.location - Vector((0, YB0, ZBAR))).length
        cam.data.dof.aperture_fstop = 4.0
        rendu_compose(sc, coll, os.path.join(R, "gros_plan.png"), FOND_CLAIR)

    if "lobby" in RENDUS:
        nettoyer_studio(coll)
        regler_rendu(sc, ech)
        monde(sc, (118, 182, 255), (226, 238, 255), force=1.0)
        cyclo(coll, (240, 244, 252), (188, 196, 246), rugo=0.7, hauteur_degrade=(0.0, 14.0),
              damier=((214, 212, 208), (200, 200, 204), 4.0), avec_mur=False)
        lampe(coll, "Studio_Soleil", c + direction(-55, 58) * 20, c, 3.0, 2.0, (1.0, 0.97, 0.9), typ="SUN")
        sc.view_settings.exposure = -0.6
        neons(objs, ACCENT, 1.8)
        camera(sc, coll, direction(AZ, 18), 35, (0.36, 0.5), T, vis)
        rendre(sc, os.path.join(R, "lobby.png"))
        sc.view_settings.exposure = 0.0

    if "viewport" in RENDUS:     # contrôle : lumière plate façon ViewportFrame
        nettoyer_studio(coll)
        regler_rendu(sc, 24)
        monde(sc, (150, 150, 150), force=0.9)
        cyclo(coll, (7, 9, 16), (7, 9, 16), rugo=1.0)
        lampe(coll, "Studio_Soleil", c + direction(-40, 50) * 20, c, 2.2, 1.0, typ="SUN")
        neons(objs, ACCENT, 1.8)
        camera(sc, coll, direction(AZ + 10, 26), 50, (0.5, 0.68), (640, 360), vis)
        rendre(sc, os.path.join(R, "controle_viewport.png"))

    if "sequence" in RENDUS:     # planche : repos, cran, percussion, ouverture
        regler_rendu(sc, 16 if RAPIDE else 96, transparent=True)
        t = (480, 480) if RAPIDE else (720, 720)
        vues = []
        for k, e in enumerate([dict(), dict(cran=-60), dict(cran=-60, chute=ARME), dict(cran=-60, chute=ARME, ouvert=100)]):
            studio(sc, coll, c, **SOMBRE)
            poser(objs, ouvert=100)
            camera(sc, coll, direction(-24, 24), 50, (0.80, 0.86), t, vis)      # même cadre pour les 4 images
            poser(objs, **e)
            neons(objs, ACCENT, [1.2, 2.2, 5.0, 4.0][k])
            cacher(objs, k == 3)
            p = os.path.join(R, "_seq%d.png" % k)
            rendu_compose(sc, coll, p, FOND_SOMBRE, ombre=0.7)
            vues += [lire_png(p)[..., :3], np.full((t[1], 6, 3), 0.35, np.float32)]
            os.remove(p)
        poser(objs)
        cacher(objs, False)
        sauver_png(os.path.join(R, "sequence_ouverture.png"), np.concatenate(vues[:-1], axis=1), True)

    if "icone" in RENDUS:
        nettoyer_studio(coll)
        regler_rendu(sc, 48 if RAPIDE else 224, transparent=True)
        monde(sc, (206, 210, 232), force=0.55)
        lampe(coll, "Studio_Cle", c + direction(-80, 55) * 11, c, 1550, 5.5, (1.0, 0.97, 0.92))
        lampe(coll, "Studio_Appoint", c + direction(20, 10) * 12, c, 1000, 8.0, (1.0, 0.97, 0.94))
        lampe(coll, "Studio_Contour", c + direction(100, 18) * 10, c, 1900, 3.0, (0.80, 0.88, 1.0))
        neons(objs, ACCENT, 1.6)
        camera(sc, coll, direction(AZ, EL), 35, (0.86, 0.85), (1024, 1024), vis)
        brut = os.path.join(R, "_icone_brute.png")
        rendre(sc, brut)
        icone(brut, os.path.join(R if RAPIDE else DOSSIER, "icone_%s.png" % ID))
        os.remove(brut)
    nettoyer_studio(coll)


# ===================================================================================================  FICHE
def animations():
    b = {"piece": "Anim_Barillet", "pivot": "Marqueur_Pivot_Barillet", "axe_roblox": [0, 0, 1]}
    p = {"piece": "Anim_Percuteur", "pivot": "Marqueur_Pivot_Percuteur", "axe_roblox": [1, 0, 0]}
    m = {"piece": "Anim_Mire_C", "pivot": "Marqueur_Pivot_Mire", "axe_roblox": [0, 1, 0]}
    return [
        dict(b, type="oscillation", angle=2.5, duree=3.4, phase=0, moment="attente", va_et_vient=True, suit="Corps",
             note="le barillet hésite (+-2,5°) : la cartouche reste à 10 h, elle attend."),
        dict(p, type="oscillation", angle=1.6, duree=1.7, phase=0, moment="attente", va_et_vient=True, suit="Serrure",
             note="le chien armé vibre à peine."),
        dict(m, type="rotation", angle=360, duree=14, moment="attente", va_et_vient=False, suit="Couvercle",
             note="la mire du dessus tourne lentement autour du cabochon."),
        dict(b, type="rotation", angle=-60, duree=0.24, moment="secousses", va_et_vient=False, suit="Corps",
             note="2e secousse : UN cran, sec (petit rebond), sens des aiguilles vu de face : la cartouche passe de 10 h à "
                  "midi, pile sous le chien. Cette entrée doit rester AVANT celle du chien (ordre des secousses)."),
        dict(p, type="rotation", angle=ARME, duree=0.10, moment="secousses", va_et_vient=False, suit="Serrure",
             note="3e secousse : le chien tombe sur l'amorce, LE PREMIER TIR (coup de feu + éclair à Marqueur_Percussion si le "
                  "jeu veut) ; puis la Serrure et le chien s'envolent avec le saut du couvercle. Le barillet reste sur le Corps."),
        dict(m, type="rotation", angle=360, duree=0.9, moment="ouverture", va_et_vient=False, suit="Couvercle",
             note="un tour rapide pendant que le couvercle s'ouvre."),
    ]


EFFETS = {
    "couleur_signature": [255, 214, 140],
    "couleur_secondaire": [255, 246, 226],
    "couleur_neons_attente": [255, 222, 165],
    "eclats": ["Marqueur_Eclat_1", "Marqueur_Eclat_2_C", "Marqueur_Eclat_3_C", "Marqueur_Eclat_4_C", "Marqueur_Eclat_5",
               "Marqueur_Eclat_6", "Marqueur_Eclat_7"],
    "lueur": "Marqueur_Lueur",
    "jaillissement": "Marqueur_Jaillissement",
    "ambiance": "En attente : de rares paillettes d'or pâle qui montent des 4 canons d'angle, une lueur blanc chaud devant "
                "la caisse, l'anneau de la cartouche qui respire. À l'ouverture : une douille de laiton saute du barillet en "
                "tournoyant, les 4 canons crachent chacun une gerbe de paillettes (la salve d'honneur), puis la couleur de la "
                "rareté prend tout.",
}

ROLES = {"Corps": "fixe (tout ce qui ne bouge pas)", "Couvercle": "s'ouvre autour de la charnière",
         "Serrure": "les 2 joues du chien, posées sur le couvercle : saute à l'ouverture",
         "Anim_Barillet": "le barillet (5 chambres vides, 1 cartouche) : il tourne d'un cran et RESTE sur le Corps",
         "Anim_Percuteur": "le chien armé : il tombe sur l'amorce, puis part avec la Serrure",
         "Anim_Mire_C": "réticule de laiton qui tourne sur le couvercle",
         "Neon_Cartouche": "Neon : anneau autour de la cartouche. IL TOURNE AVEC LE BARILLET : dans Roblox, le mettre ENFANT de "
                           "Anim_Barillet (le code le fait alors suivre tout seul)",
         "Neon_Interieur": "Neon : fond lumineux de la caisse",
         "Neon_Fente": "Neon : la fente sous le couvercle + 4 pastilles sous les canons",
         "Neon_Socle": "Neon : filet de lumière sous le socle", "Neon_Cabochon_C": "Neon : cabochon au centre de la mire",
         "Neon_Canons_C": "Neon : le fond des 4 canons d'angle"}


def ecrire_fiche(objs, ctl, tex_s, fbx_ok):
    pieces = {n: o for n, o in objs.items() if not n.startswith("Marqueur")}
    mn, mx, _ = boite(list(pieces.values()))
    mk = marqueurs()
    A, B = Vector(mk["Marqueur_Charniere_A"]), Vector(mk["Marqueur_Charniere_B"])
    f = {
        "id": ID, "nom_jeu": NOM_JEU, "version": "v1 (2026-12-23), même structure que les caisses v4",
        "unites": "1 unité Blender = 1 stud. Roblox (x, y, z) = Blender (x, z, -y) : l'avant de la caisse regarde +Z "
                  "dans Roblox (-Y dans Blender). Contrôle d'échelle : distance Charniere_A-Charniere_B ci-dessous.",
        "taille_studs": {"x_largeur": round(mx.x - mn.x, 3), "y_hauteur": round(mx.z - mn.z, 3), "z_profondeur": round(mx.y - mn.y, 3)},
        "pieces": {},
        "enfants": {"Neon_Cartouche": "Anim_Barillet"},
        "marqueurs_blender": {n: [round(float(x), 4) for x in p] for n, p in mk.items()},
        "marqueurs_roblox": {n: vers_roblox(p) for n, p in mk.items()},
        "charniere": {
            "axe": "Marqueur_Charniere_A -> Marqueur_Charniere_B", "axe_roblox": [-1.0, 0.0, 0.0],
            "distance_A_B_studs": round((B - A).length, 3),
            "ouverture": "rotation POSITIVE (main droite) autour de l'axe A -> B, pivot = Marqueur_Charniere_A : le bord "
                         "avant du couvercle monte puis part vers l'arrière. Roblox : pivot = CFrame.new(A.Position) ; "
                         "couvercle.CFrame = pivot * CFrame.fromAxisAngle((B.Position - A.Position).Unit, "
                         "math.rad(angle)) * pivot:Inverse() * couvercleFerme",
            "angle_rendu_ouverte_deg": 110, "angle_max_sans_collision_deg": ctl["ouverture_libre_deg"],
            "pieces_qui_tournent": [n for n in pieces if suit(n) == "Couvercle"]},
        "serrure": "2 joues d'acier sur le devant du couvercle ; le chien Anim_Percuteur pivote entre elles et part AVEC elles. Le "
                   "barillet, lui, reste en façade du Corps quand la caisse est ouverte.",
        "barillet": {"chambre_chargee_au_repos": "10 h (vue de face)", "apres_le_cran": "midi, sous le chien",
                     "cran_deg": -60, "axe_roblox": [0, 0, 1], "chute_du_chien_deg": ARME},
        "animations": animations(), "effets": EFFETS,
        "textures": {"Couleur": ID + "_Couleur.png", "Normale": ID + "_Normale.png", "Rugosite": ID + "_Rugosite.png",
                     "Metal": ID + "_Metal.png", "sur": TEXTUREES,
                     "note": "un seul atlas 1024 pour les %d pièces texturées (SurfaceAppearance identique) ; normale tangente OpenGL (Y+) ; "
                             "métal <= 0,25 (lisible dans un ViewportFrame) ; les Neon_* n'ont pas de texture" % len(TEXTUREES),
                     "studs_par_pixel": round(tex_s, 4)},
        "accent_vitrine": list(ACCENT), "triangles_total": sum(triangles(o) for o in pieces.values()),
        "controles": dict(ctl, fbx_reimporte=fbx_ok),
    }
    for n, o in pieces.items():
        a, b, _ = boite([o])
        e = {"triangles": triangles(o), "role": ROLES.get(n, ""), "centre_blender": [round(x, 3) for x in (a + b) / 2]}
        if n in SUIT:
            e["suit"] = SUIT[n]
        f["pieces"][n] = e
    with open(os.path.join(DOSSIER, "fiche.json"), "w", encoding="utf-8") as fh:
        json.dump(f, fh, ensure_ascii=False, indent=2)
    return f


def principal():
    t0 = time.time()
    sc, coll = nouvelle_scene("Caisse_" + ID)
    objs = construire(coll)
    if "--compte" in ARGS:
        for k, v in sorted(COMPTES.items(), key=lambda kv: -kv[1]):
            print("   COMPTE %5d  %s" % (v, k))
        return
    tex = [objs[n] for n in TEXTUREES]
    uv_atlas(tex, poids_uv)
    s = taille_texel(tex)                        # studs par pixel de la carte CUITE (2048)
    fin = s * O.RES / O.RES_FINALE
    print("   texel livré : %.4f stud/px (%.0f px/stud)" % (fin, 1 / fin))
    if "--sans-cuisson" not in ARGS:
        gr = [[o for n, o in objs.items() if suit(n) == "Couvercle" and n != "Anim_Mire_C"], [objs["Serrure"]],
              [objs["Anim_Percuteur"]], [objs["Anim_Mire_C"]]]
        D = cuire_donnees(sc, tex, gr)
        ecrire_textures(DOSSIER, ID, *peindre(D, SPECS, s))
    mc = mat_cuit(DOSSIER, ID)
    for n, o in objs.items():
        neon = n.startswith("Neon_")
        un_seul_materiau(o, mc if n in TEXTUREES else mat_neon(O.PRE + ("Neon" if neon else "Marqueur"),
                                                             ACCENT if neon else (40, 40, 40), 3.0 if neon else 0.0))
    ctl = controles(objs)
    print("   contrôles :", ctl)
    if not RAPIDE:
        ch = os.path.join(DOSSIER, "Caisse_%s.fbx" % ID)
        exporter_fbx(sc, objs, ch)
        rf = verifier_fbx(ch, objs)
        f = ecrire_fiche(objs, ctl, fin, rf)
        print("   fiche : %s, %d triangles" % (json.dumps(f["taille_studs"]), f["triangles_total"]))
    if RENDUS != ["aucun"]:
        rendus(sc, coll, objs)
    if "--blend" in ARGS:
        nettoyer_studio(coll)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(DOSSIER, "Caisse_%s.blend" % ID), copy=True, compress=True)
    print("   %s fini en %.0f s" % (ID, time.time() - t0))


if __name__ == "__main__":
    principal()
