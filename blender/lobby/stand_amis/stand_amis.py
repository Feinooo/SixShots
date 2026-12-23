# -*- coding: utf-8 -*-
"""
SixShot Revolvers -- STAND « SOUTENIR LE JEU » du lobby (id : Stand_Amis), 2026-12-23. Tout est calculé ici.
  blender.exe -b --factory-startup -P stand_amis.py                 -> textures, FBX, fiche.json, grands rendus
  ... -P stand_amis.py -- --rapide --essais=<dossier> [--rendus=face,trois_quarts,...] [--sans-cuisson] [--compte]
Unités : 1 unité = 1 stud. Origine = centre de l'emprise, au sol. Avant = -Y (Blender) ; Roblox (x, y, z) = Blender (x, z, -y).
"""
import bpy
import bmesh
import math
import os
import sys
import json
import time
import numpy as np
from mathutils import Vector, Matrix

ICI = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, ICI)
import outils3d as O                                                                     # noqa: E402
from outils3d import *                                                                   # noqa: E402,F403

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RAPIDE = "--rapide" in ARGS
OPT = {a.split("=")[0]: a.split("=", 1)[1] for a in ARGS if "=" in a}
ESSAIS = OPT.get("--essais", os.path.join(ICI, "rendus"))
IDENT = "Stand_Amis"
O.PRE = "SA_"
O.ZONES[:] = ["Pierre", "Ivoire", "Graphite", "Champagne", "Bois", "Niche", "Laiton", "Balle", "Bleu", "Cyan", "Plus", "Vert",
              "Manchette", "Etoile", "Ecran"]
LED_CHAUD = (255, 214, 170)
NEONS = {"Neon_Led": LED_CHAUD, "Neon_Symbole_Amis": (90, 170, 255), "Neon_Symbole_Pouce": (90, 225, 120),
         "Neon_Symbole_Etoile": (255, 200, 60)}
CART_ALLUME, CART_ETEINT = (72, 184, 255), (62, 64, 74)

HAUT, AVANT = (0, 0, 1), (0, -1, 0)
# socle bas
SX, SY, SH = 4.45, 2.25, 0.30
# monolithe
MX, YF, YB, ZT, RM = 2.80, 0.38, 1.86, 5.62, 0.50
NX, NZ0, NZ1, NY = 2.50, 1.60, 3.14, 1.28            # niche des cartouches (demi-largeur, bas, haut, fond)
BZ0, BZ1 = 0.44, 1.44                                # lattes
PX, PZ, PL, PH = 0.0, 4.28, 5.0, 2.0                 # Panneau_Texte : centre, taille
YP = YF - 0.06                                       # plan du panneau
# colonnes
CX, CY, CR, CZ = 3.50, -0.45, 0.72, 2.90
# socle de la caisse
KY, KR, KZ = -0.90, 1.30, 0.46
# cartouches
PAS, CYC, CART_R, CART_H = 0.98, 0.80, 0.32, 1.40
Z_CART = NZ0 + 0.02
# symboles : pivots (= centre de la boîte englobante)
PIVOTS = {"Symbole_Amis": (0.0, (YF + YB) / 2, 7.20), "Symbole_Pouce": (-CX, CY, 4.42), "Symbole_Etoile": (CX, CY, 4.42)}
TAILLES = {"Symbole_Amis": (3.80, 2.42), "Symbole_Pouce": (1.84, 2.15), "Symbole_Etoile": (1.88, 2.15)}     # largeur, hauteur maxi


# ===================================================================================================  FORMES
def arrondir(poly, rayons, seg=2):
    """congé sur chaque coin d'un polygone CCW (saillant ou rentrant) ; rayons = nombre ou liste"""
    n = len(poly)
    res = []
    for i in range(n):
        r = rayons[i] if hasattr(rayons, "__len__") else rayons
        s = seg[i] if hasattr(seg, "__len__") else seg
        p0, p, p1 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        a, b = (p0 - p), (p1 - p)
        la, lb = a.length, b.length
        a.normalize()
        b.normalize()
        ang = a.angle(b)
        if r <= 0 or ang > math.radians(178):
            res.append((p.x, p.y))
            continue
        t = min(r / math.tan(ang / 2), la * 0.49, lb * 0.49)
        rr = t * math.tan(ang / 2)
        c = p + (a + b).normalized() * (rr / math.sin(ang / 2))
        v0, v1 = (p + a * t) - c, (p + b * t) - c
        tot = v0.angle_signed(v1)                       # sens horaire positif dans mathutils : on repart de l'angle
        a0 = math.atan2(v0.y, v0.x)
        for k in range(s + 1):
            aa = a0 - tot * k / s
            res.append((c.x + rr * math.cos(aa), c.y + rr * math.sin(aa)))
    return res


def bm_galet(contour, demi, r, seg=2, y=0.0):
    """contour (x, z) CCW épaissi en Y de -demi à +demi, chants arrondis de rayon r (forme pleine, douce)"""
    bm = bmesh.new()
    rangs = []
    for sg in (-1, 1):
        for k in range(seg + 1):
            a = math.radians(90 * k / seg) if sg < 0 else math.radians(90 - 90 * k / seg)
            p = inset(contour, r * (1 - math.sin(a)))
            yy = sg * (demi - r + r * math.cos(a))
            rangs.append([bm.verts.new((q[0], y + yy, q[1])) for q in p])
    n = len(contour)
    for a, b in zip(rangs[:-1], rangs[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rangs[0])
    bm.faces.new(list(reversed(rangs[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.connect_verts_concave(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    return bm


def bm_boule(c, r, n=16, m=8):
    prof = [(r * math.sin(math.pi * k / m), r * math.cos(math.pi * k / m)) for k in range(m + 1)]
    prof[0], prof[-1] = (0.0, r), (0.0, -r)
    return bm_revolution(prof, c, HAUT, n)


def bm_etoile(R, r, H, conge=0.135):
    pts, ray, seg = [], [], []
    for k in range(10):
        a = math.radians(90 + 36 * k)
        rr = R if k % 2 == 0 else r
        pts.append((rr * math.cos(a), rr * math.sin(a)))
        ray.append(conge if k % 2 == 0 else conge * 0.9)
        seg.append((3 if k % 2 == 0 else 2) * FIN)
    c = arrondir(pts, ray, seg)
    bm = bmesh.new()
    n = len(c)
    prof = [(1.0, 0.10), (0.965, 0.185), (0.86, 0.27), (0.55, 0.36)] if FIN == 1 else [(1.0, 0.09), (0.99, 0.14), (0.96, 0.19), (0.91, 0.24), (0.84, 0.28), (0.70, 0.325), (0.52, 0.365), (0.30, 0.395), (0.12, 0.415)]
    for s in (-1, 1):
        rangs = [[bm.verts.new((p[0] * k, s * h * H / 0.42, p[1] * k)) for p in c] for k, h in prof]
        ctr = bm.verts.new((0, s * H, 0))
        for a, b in zip(rangs[:-1], rangs[1:]):
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new((a[i], a[j], b[j], b[i]))
        for i in range(n):
            bm.faces.new((rangs[-1][i], rangs[-1][(i + 1) % n], ctr))
        if s < 0:
            premier = rangs[0]
        else:
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new((premier[i], premier[j], rangs[0][j], rangs[0][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


FIN = 1                                             # 1 = stand (triangles comptés) ; 2 = icônes


def bonhomme(ech, x, y, z):
    """tête ronde + buste aux épaules rondes (pictogramme universel, en volume)"""
    M = Matrix.Translation((x, y, z)) @ Matrix.Diagonal((ech, ech, ech, 1))
    tete = transformer(bm_boule((0, 0, 0.70), 0.43, 18 * FIN, 9 * FIN), M)
    prof = [(0.0, 0.215), (0.20, 0.205), (0.40, 0.135), (0.555, 0.0), (0.645, -0.19), (0.67, -0.42), (0.665, -0.66), (0.60, -0.76), (0.0, -0.78)]
    buste = transformer(bm_revolution(prof, (0, 0, 0), HAUT, 20 * FIN), M @ Matrix.Diagonal((1, 0.66, 1, 1)))
    return tete, buste


def bm_plus(demi, larg, ep, r=0.10):
    a, b = demi, larg
    p = [(-b, -a), (b, -a), (b, -b), (a, -b), (a, b), (b, b), (b, a), (-b, a), (-b, b), (-a, b), (-a, -b), (-b, -b)]
    return bm_galet(arrondir(p, [r, r, 0.03, r, r, 0.03, r, r, 0.03, r, r, 0.03], [2, 2, 1, 2, 2, 1, 2, 2, 1, 2, 2, 1]), ep, 0.075, 2)


def bm_doigt(x0, x1, z0, z1, demi, r):
    """doigt replié : coussin aux arêtes rondes"""
    bm = bm_boite(x0, x1, -demi, demi, z0, z1)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=2 * FIN, profile=0.5, affect="EDGES", clamp_overlap=True)
    bm.normal_update()
    return bm


def symboles():
    """[(pièce, bmesh, zone)] autour de l'origine, face à -Y ; sert au stand ET aux icônes"""
    r = []
    # deux amis + un plus
    t, b = bonhomme(0.92, -0.72, 0.36, 0.08)
    r += [("Symbole_Amis", t, "Cyan"), ("Symbole_Amis", b, "Cyan")]
    t, b = bonhomme(1.06, 0.24, -0.26, 0.0)
    r += [("Symbole_Amis", t, "Bleu"), ("Symbole_Amis", b, "Bleu")]
    r.append(("Symbole_Amis", transformer(bm_plus(0.57, 0.215, 0.22), Matrix.Translation((1.36, -0.26, 0.62))), "Plus"))
    # pouce levé : manchette, paume, quatre doigts repliés, pouce
    r.append(("Symbole_Pouce", bm_galet(arrondir([(-1.06, -0.80), (-0.62, -0.80), (-0.62, 0.24), (-1.06, 0.24)], 0.12, 2), 0.42, 0.09, 2), "Manchette"))
    r.append(("Symbole_Pouce", bm_galet(arrondir([(-0.70, -0.70), (0.44, -0.80), (0.44, 0.30), (-0.70, 0.14)], 0.14, 2), 0.38, 0.12, 2), "Vert"))
    for x1, z1 in ((0.90, 0.36), (0.97, 0.055), (0.91, -0.25), (0.78, -0.555)):
        r.append(("Symbole_Pouce", bm_doigt(-0.06, x1, z1 - 0.305, z1, 0.46, 0.135), "Vert"))
    pouce = [(-0.70, -0.10), (0.30, 0.10), (0.34, 0.34), (0.24, 0.62), (0.30, 1.02), (0.20, 1.27), (-0.06, 1.30), (-0.20, 1.12), (-0.26, 0.74), (-0.46, 0.44), (-0.70, 0.18)]
    r.append(("Symbole_Pouce", bm_galet(arrondir(pouce, [0.05, 0.05, 0.12, 0.2, 0.2, 0.15, 0.15, 0.15, 0.2, 0.2, 0.05], [1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 1]), 0.27, 0.13, 2), "Vert"))
    # étoile
    r.append(("Symbole_Etoile", bm_etoile(1.0, 0.52, 0.40), "Etoile"))
    # chaque symbole : centré sur sa boîte englobante, mis à la taille
    for nom, (L, H) in TAILLES.items():
        parts = [bm for n, bm, z in r if n == nom]
        co = [v.co for bm in parts for v in bm.verts]
        mn, mx = [Vector(f(c[i] for c in co) for i in range(3)) for f in (min, max)]
        k = min(L / (mx.x - mn.x), H / (mx.z - mn.z))
        for bm in parts:
            transformer(bm, Matrix.Diagonal((k, k, k, 1)) @ Matrix.Translation(-(mn + mx) / 2))
    return r


# ===================================================================================================  LE MEUBLE
def contour_monolithe(d=0.0, z0=SH):
    """(x, z) CCW : bas droit, coins hauts arrondis ; d = marge vers l'intérieur"""
    x, zt, r = MX - d, ZT - d, max(RM - d, 0.05)
    pts = [(-x, z0), (x, z0)]
    for cx, a0 in ((x - r, 0), (-x + r, 90)):
        for k in range(6):
            a = math.radians(a0 + 18 * k)
            pts.append((cx + r * math.cos(a), zt - r + r * math.sin(a)))
    return pts


def etape_socle():
    def s(d, z):
        return (rect_rond(SX - d, SY - d, 1.15 - d, 6), z)
    ajouter(IDENT, bm_empile([s(0.20, 0.0), s(0.20, 0.075)], bas=False, haut=False), "Graphite")
    ajouter(IDENT, bm_empile([s(0.20, 0.075), s(0.0, 0.075), s(0.0, SH - 0.05), s(0.05, SH)], bas=False), "Pierre", lissage=50)
    e, i = rect_rond(SX - 0.06, SY - 0.06, 1.09, 6), rect_rond(SX - 0.19, SY - 0.19, 0.96, 6)
    ajouter("Neon_Led", bm_anneau(e, i, 0.012, 0.070, sans_interieur=True), "Ivoire")


def etape_monolithe():
    U, V = (1, 0, 0), (0, 0, 1)
    c = contour_monolithe()

    def trou(z0, z1, x=NX):
        return [(-x, z0), (x, z0), (x, z1), (-x, z1)]
    # façade ivoire percée (lattes, niche), flancs, dos chanfreiné
    ajouter(IDENT, bm_plaque_trouee(c, [trou(BZ0, BZ1), trou(NZ0, NZ1)], (0, YF, 0), U, V), "Ivoire", lisse=False)
    ajouter(IDENT, bm_tube_plan(c, 0.0, YB - YF - 0.08, (0, YF, 0), U, V, (0, 1, 0)), "Ivoire", lissage=40, cachee=lambda p: p.z < SH + 0.001 and abs(p.x) < MX - 0.01)
    bm = bmesh.new()
    a, b = [[bm.verts.new((p[0], y, p[1])) for p in contour_monolithe(d, SH)] for d, y in ((0, YB - 0.08), (0.08, YB))]
    n = len(a)
    for i in range(1, n):
        j = (i + 1) % n
        bm.faces.new((a[j], a[i], b[i], b[j]))
    bm.faces.new(list(reversed(b)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ajouter(IDENT, bm, "Ivoire", lissage=30)
    # filet champagne sur l'arête avant, ruban de lumière juste à l'intérieur
    ext, mil = contour_monolithe(-0.035)[1:] + contour_monolithe(-0.035)[:1], contour_monolithe(0.045)[1:] + contour_monolithe(0.045)[:1]
    ajouter(IDENT, bm_bande(ext, mil, YF - 0.055, YF + 0.05, axe="y"), "Champagne", lissage=40)
    e2, i2 = contour_monolithe(0.055)[1:] + contour_monolithe(0.055)[:1], contour_monolithe(0.115)[1:] + contour_monolithe(0.115)[:1]
    ajouter("Neon_Led", bm_bande(e2, i2, YF - 0.030, YF + 0.01, axe="y"), "Ivoire", lissage=40)
    # lattes de bois devant un fond noir
    ajouter(IDENT, bm_polygone(trou(BZ0, BZ1), (0, YF + 0.13, 0), U, V), "Niche")
    ajouter(IDENT, bm_tube_plan(trou(BZ0, BZ1), 0.0, 0.13, (0, YF, 0), U, V, (0, 1, 0), dedans=True), "Graphite")
    nb = 21
    pas = 2 * NX / nb
    for k in range(nb):
        x = -NX + pas * (k + 0.5)
        bm = bm_boite(x - 0.082, x + 0.082, YF - 0.005, YF + 0.13, BZ0, BZ1)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y > 0.5 or abs(f.normal.z) > 0.5], context="FACES")
        ajouter(IDENT, bm, "Bois", lisse=False)
    # niche des cartouches
    n0 = trou(NZ0, NZ1)
    ajouter(IDENT, bm_polygone(n0, (0, NY, 0), U, V), "Niche")
    ajouter(IDENT, bm_tube_plan(n0, 0.0, NY - YF, (0, YF, 0), U, V, (0, 1, 0), dedans=True), "Niche", lisse=False)
    ajouter(IDENT, bm_cadre_plan(n0, 0.0, 0.045, -0.01, 0.045, (0, YF, 0), U, V, AVANT), "Champagne", lissage=30)
    ajouter("Neon_Led", bm_boite(-NX + 0.08, NX - 0.08, YF + 0.05, YF + 0.13, NZ1 - 0.035, NZ1 + 0.01), "Ivoire", lisse=False)
    # cadre du panneau
    p = [(PX - PL / 2, PZ - PH / 2), (PX + PL / 2, PZ - PH / 2), (PX + PL / 2, PZ + PH / 2), (PX - PL / 2, PZ + PH / 2)]
    ajouter(IDENT, bm_cadre_plan(p, 0.0, 0.055, -0.01, 0.105, (0, YF, 0), U, V, AVANT), "Graphite", lisse=False)
    ajouter(IDENT, bm_cadre_plan(p, 0.055, 0.092, -0.01, 0.085, (0, YF, 0), U, V, AVANT), "Champagne", lisse=False)
    bm = bm_boite(PX - PL / 2, PX + PL / 2, YP, YF + 0.02, PZ - PH / 2, PZ + PH / 2)
    ajouter("Panneau_Texte", bm, "Ecran", lisse=False)


def coupelle(c, r, nom, n=24):
    """petit projecteur rond d'où flotte un symbole : bord champagne, fin anneau de lumière, coeur ivoire bombé"""
    ajouter(IDENT, bm_revolution([(r - 0.09, 0.075), (r - 0.02, 0.075), (r, 0.050), (r, -0.005)], c, HAUT, n), "Champagne", lissage=40)
    ajouter(nom, bm_revolution([(r - 0.20, 0.05), (r - 0.18, 0.065), (r - 0.09, 0.065)], c, HAUT, n), "Ivoire", lissage=60)
    ajouter(IDENT, bm_revolution([(0, 0.105), (r * 0.42, 0.090), (r - 0.20, 0.050)], c, HAUT, n), "Champagne", lissage=60)


def rayon_colonne(z):
    """tulipe : pied large, taille fine, sommet évasé"""
    t = np.clip((z - SH - 0.12) / (CZ - 0.12 - SH - 0.12), 0, 1)
    return 0.70 - 0.20 * np.clip(np.sin(np.pi * t ** 0.80), 0, 1) ** 1.15


def etape_colonnes():
    coupelle((0, PIVOTS["Symbole_Amis"][1], ZT), 0.66, "Neon_Symbole_Amis")
    for s, nom in ((-1, "Neon_Symbole_Pouce"), (1, "Neon_Symbole_Etoile")):
        c = (s * CX, CY, 0)
        ajouter("Neon_Led", bm_revolution([(0.64, SH + 0.10), (0.64, SH + 0.01)], c, HAUT, 24), "Ivoire", lissage=60)
        z0, z1 = SH + 0.12, CZ - 0.12
        zs = [z0 + (z1 - z0) * k / 7 for k in range(8)]
        prof = [(float(rayon_colonne(z)), z) for z in reversed(zs)] + [(0.64, SH + 0.09)]
        ajouter(IDENT, bm_revolution(prof, c, HAUT, 24), "Ivoire", lissage=50)
        ajouter(IDENT, bm_revolution([(CR, CZ), (CR + 0.02, CZ - 0.03), (CR + 0.02, CZ - 0.10), (0.69, CZ - 0.125)], c, HAUT, 24), "Champagne", lissage=40)
        coupelle((s * CX, CY, CZ - 0.05), CR + 0.005, nom)


def etape_socle_caisse():
    c = (0, KY, 0)
    ajouter(IDENT, bm_revolution([(KR - 0.13, SH + 0.055), (KR - 0.13, SH - 0.005)], c, HAUT, 32), "Graphite", lissage=60)
    ajouter("Neon_Led", bm_revolution([(KR - 0.05, SH + 0.048), (KR - 0.05, SH + 0.008)], c, HAUT, 32), "Ivoire", lissage=60)
    prof = [(KR, KZ - 0.07), (KR, SH + 0.055), (KR - 0.13, SH + 0.055)]
    ajouter(IDENT, bm_revolution(prof, c, HAUT, 32), "Ivoire", lissage=40)
    prof = [(KR - 0.10, KZ), (KR + 0.01, KZ), (KR + 0.03, KZ - 0.02), (KR + 0.03, KZ - 0.07), (KR, KZ - 0.07)]
    ajouter(IDENT, bm_revolution(prof, c, HAUT, 32), "Champagne", lissage=40)
    ajouter(IDENT, bm_revolution([(0, KZ - 0.004), (KR - 0.10, KZ - 0.004), (KR - 0.10, KZ - 0.02)], c, HAUT, 32), "Graphite", lissage=40)


def x_cart(i):
    return (i - 3) * PAS


def etape_cartouche():
    """Cartouche_1 : douille à gorge et bourrelet, balle ogivale cuivrée ; 2 à 5 = copies exactes (mêmes UV)"""
    r, h = CART_R, CART_H
    c = (x_cart(1), CYC, Z_CART)
    zd = h * 0.62
    douille = [(r - 0.035, zd), (r - 0.012, zd - 0.018), (r - 0.012, 0.20), (r - 0.055, 0.165), (r - 0.055, 0.115), (r + 0.040, 0.092), (r + 0.045, 0.0)]
    ajouter("Cartouche_1", bm_revolution(douille, c, HAUT, 16), "Laiton", lissage=35)
    rb = r - 0.045
    balle = [(0, h), (rb * 0.36, h - 0.018), (rb * 0.68, h - 0.085), (rb * 0.90, h - 0.20), (rb, h - 0.33), (rb, zd - 0.02)]
    ajouter("Cartouche_1", bm_revolution(balle, c, HAUT, 16), "Balle", lissage=60)
    for i in range(1, 6):
        c = (x_cart(i), CYC, NZ0)
        prof = [(r + 0.055, 0.095), (r + 0.105, 0.095), (r + 0.120, 0.0)]
        ajouter("Neon_Cartouche_%d" % i, bm_revolution(prof, c, HAUT, 20), "Ivoire", lissage=60)
        zc = NZ1 - 0.09 - 0.43
        demi = [math.radians(180 - 22.5 * k) for k in range(9)]
        ext, itr = [[(x_cart(i) - q, NZ0 + 0.005)] + [(x_cart(i) + q * math.cos(a), zc + q * math.sin(a)) for a in demi] + [(x_cart(i) + q, NZ0 + 0.005)] for q in (0.445, 0.385)]
        bm = bmesh.new()
        e, n = [[bm.verts.new((u[0], NY - 0.02, u[1])) for u in li] for li in (ext, itr)]
        for k in range(len(e) - 1):
            bm.faces.new((e[k], n[k], n[k + 1], e[k + 1]))
        bm.normal_update()
        for f in bm.faces:
            if f.normal.y > 0:
                f.normal_flip()
        ajouter("Neon_Cartouche_%d" % i, bm, "Ivoire", lisse=False)


def etape_symboles():
    for nom, bm, zone in symboles():
        ajouter(nom, transformer(bm, Matrix.Translation(PIVOTS[nom])), zone, lissage=62)


MARQUEURS = {
    "Marqueur_Origine": (0, 0, 0),
    "Marqueur_Pivot_Amis": PIVOTS["Symbole_Amis"], "Marqueur_Pivot_Pouce": PIVOTS["Symbole_Pouce"], "Marqueur_Pivot_Etoile": PIVOTS["Symbole_Etoile"],
    "Marqueur_Socle_Caisse": (0, KY, KZ), "Marqueur_Panneau": (PX, YP, PZ), "Marqueur_Rond": (0, -SY - 6.0, 0),
}
ORDRE = [IDENT, "Panneau_Texte", "Symbole_Amis", "Symbole_Pouce", "Symbole_Etoile"]


def construire(coll):
    for f in (etape_socle, etape_monolithe, etape_colonnes, etape_socle_caisse, etape_cartouche, etape_symboles):
        f()
    return poser_pieces(coll, ORDRE)


def cloner_cartouches(coll, objs):
    src = objs["Cartouche_1"]
    for i in range(2, 6):
        me = src.data.copy()
        me.name = "Cartouche_%d" % i
        me.transform(Matrix.Translation((x_cart(i) - x_cart(1), 0, 0)))
        o = bpy.data.objects.new("Cartouche_%d" % i, me)
        coll.objects.link(o)
        objs[o.name] = o


# ===================================================================================================  PEINTURE
R_CHAMP = [(0.0, (92, 66, 40)), (0.25, (150, 116, 74)), (0.45, (198, 164, 112)), (0.65, (226, 198, 150)), (0.85, (250, 232, 198)), (1.0, (255, 250, 236))]
R_LAITON = [(0.0, (120, 62, 14)), (0.25, (196, 122, 30)), (0.45, (242, 178, 58)), (0.65, (255, 210, 98)), (0.85, (255, 238, 168)), (1.0, (255, 252, 230))]
R_CUIVRE = [(0.0, (104, 44, 24)), (0.25, (176, 84, 46)), (0.45, (228, 128, 78)), (0.65, (250, 168, 116)), (0.85, (255, 214, 178)), (1.0, (255, 244, 230))]
R_GRAPHITE = [(0.0, (22, 24, 31)), (0.35, (36, 40, 50)), (0.6, (54, 59, 72)), (0.85, (92, 99, 116)), (1.0, (140, 148, 168))]


def f_metal(Tl, pts, force=1.0, ao=0.65, ombre=(30, 24, 22), arete=0.55, rugo=0.28, metal=0.25, plus=0.0, strie=0.0):
    e = 0.44 + (reflets(Tl.NL) - 0.44) * force + plus + strie
    ar = usure_claire(Tl)
    C = rampe(np.clip(e + ar * arete * 0.5, 0, 1), pts)
    Tl.C[:] = mix(c01(ombre)[None, :], C, 1 - ao * (1 - np.clip(Tl.AO, 0, 1)))
    Tl.R[:] = rugo - 0.05 * ar
    Tl.M[:] = metal


def brosse(P, axe, pas=0.035, g=3):
    e1, e2 = [6.0] * 3, [3.0] * 3
    e1[axe], e2[axe] = pas, pas * 2.7
    return (bruit(P, e1, g) - 0.5) * 0.6 + (bruit(P, e2, g + 1) - 0.5) * 0.4


def mat_douce(Tl, bas, haut, z0, z1, ao=0.55, ombre=(120, 104, 96), rugo=0.32, relief=0.10):
    """surface satinée claire : dégradé vertical discret, occlusion chaude, arêtes plus claires"""
    C = mix(c01(bas)[None, :], c01(haut)[None, :], sstep(z0, z1, Tl.P[:, 2]))
    C = C * (1.0 + relief * (np.clip(reflets(Tl.NL), 0, 1) - 0.42))[:, None]
    C = mix(C, c01((255, 253, 248))[None, :], usure_claire(Tl) * 0.45)
    k = (1 - ao * (1 - np.clip(Tl.AO, 0, 1))) * (1 - 0.25 * (1 - np.clip(Tl.AOC, 0, 1)))
    Tl.C[:] = mix(c01(ombre)[None, :], C, k)
    Tl.R[:] = rugo


def joint(Tl, d, masque, demi=0.014, couleur=(74, 74, 80), force=0.9):
    """joint creux entre deux panneaux"""
    m = lisse_bande(d, demi, 0.012) * masque
    Tl.poser(couleur, m * force)
    Tl.H[:] -= 0.010 * m


def s_pierre(Tl):
    mat_douce(Tl, (196, 194, 194), (216, 213, 210), 0.0, SH, ao=0.6, ombre=(96, 90, 92), rugo=0.26, relief=0.08)
    P = Tl.P
    # terrazzo discret : éclats clairs, gris et champagne
    for ech, g, c, s in ((0.115, 21, (244, 240, 234), 0.86), (0.10, 22, (150, 148, 156), 0.885), (0.13, 23, (206, 178, 136), 0.90)):
        Tl.poser(c, sstep(s, s + 0.03, bruit(P, ech, g)) * 0.75)
    # filet champagne incrusté, parallèle au bord
    x, y = np.abs(P[:, 0]), np.abs(P[:, 1])
    ax, ay, rc = SX - x, SY - y, 1.15
    d = np.where((ax < rc) & (ay < rc), rc - np.hypot(rc - ax, rc - ay), np.minimum(ax, ay))
    Tl.poser((206, 172, 116), lisse_bande(d - 0.17, 0.020, 0.012) * (Tl.N[:, 2] > 0.9))


def s_ivoire(Tl):
    P, N = Tl.P, Tl.N
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    mat_douce(Tl, (230, 224, 215), (243, 239, 231), SH, 5.0)
    # colonnes et socle de la caisse : joints creux verticaux
    for cx, cy, r, pas, dec in ((-CX, CY, CR, 45, 22.5), (CX, CY, CR, 45, 22.5), (0, KY, KR, 45, 22.5)):
        if cx:
            r = rayon_colonne(z)
        rr = np.hypot(x - cx, y - cy)
        a = np.degrees(np.arctan2(x - cx, -(y - cy))) - dec
        d = np.abs((a / pas + 0.5) % 1 - 0.5) * pas * math.pi / 180 * r
        joint(Tl, d, (np.abs(rr - r) < 0.03) & (np.abs(N[:, 2]) < 0.4))
    # dos et flancs du monolithe : trois panneaux, un bandeau champagne
    dos = (N[:, 1] > 0.9) & (y > YB - 0.01)
    joint(Tl, np.abs(np.abs(x) - 0.93), dos & (z < 4.30))
    flanc = (np.abs(x) > MX - 0.01) & (np.abs(N[:, 0]) > 0.9)
    joint(Tl, np.abs(y - 1.12), flanc & (z < 4.30))
    Tl.poser((205, 172, 118), lisse_bande(z - 4.36, 0.055, 0.012) * (dos | flanc))


def s_graphite(Tl):
    f_metal(Tl, R_GRAPHITE, 0.8, ao=0.6, ombre=(8, 8, 12), rugo=0.42, metal=0.10, arete=0.8, strie=(bruit(Tl.P, 0.06, 5) - 0.5) * 0.03)
    P = Tl.P
    # dessus du socle de la caisse : filet champagne
    r = np.hypot(P[:, 0], P[:, 1] - KY)
    Tl.poser((206, 172, 116), lisse_bande(r - (KR - 0.22), 0.016, 0.012) * (np.abs(P[:, 2] - KZ) < 0.02) * (Tl.N[:, 2] > 0.9))


def s_champagne(Tl):
    f_metal(Tl, R_CHAMP, 1.0, ao=0.55, ombre=(70, 46, 28), rugo=0.26, metal=0.30, plus=0.05, strie=brosse(Tl.P, 2, 0.028) * 0.05)


def s_bois(Tl):
    P = Tl.P
    k = np.floor((P[:, 0] + NX) / (2 * NX / 21))
    ton = (_hash(k, 3) - 0.5)
    Q = P + np.stack([k * 3.7, k * 0, k * 1.9], -1).astype(np.float32)
    v = bruit(Q, (0.030, 9, 0.9), 31) * 0.6 + bruit(Q, (0.075, 9, 1.7), 32) * 0.4
    C = rampe(np.clip(0.5 + (v - 0.5) * 0.9 + ton * 0.30, 0, 1), [(0, (150, 106, 68)), (0.5, (198, 154, 108)), (1, (226, 188, 142))])
    C = C * (1 + 0.16 * usure_claire(Tl))[:, None]
    Tl.C[:] = mix(c01((58, 36, 24))[None, :], C, 1 - 0.75 * (1 - np.clip(Tl.AO, 0, 1)))
    Tl.R[:] = 0.46
    Tl.H[:] = (v - 0.5) * 0.004


def _hash(k, g):
    q = np.sin(k * 12.9898 + g * 78.233) * 43758.5453
    return (q - np.floor(q)).astype(np.float32)


def s_niche(Tl):
    P, z = Tl.P, Tl.P[:, 2]
    C = np.broadcast_to(c01((30, 33, 42))[None, :], Tl.C.shape).copy()
    haut = z > NZ0 - 0.1
    # la lumière du ruban descend du haut de la niche ; un halo doux derrière chaque cartouche
    f = sstep(NZ0 - 0.2, NZ1, z) ** 1.5 * 0.30
    fond = (Tl.N[:, 1] < -0.9) & (np.abs(P[:, 1] - NY) < 0.01)
    u = (P[:, 0] / PAS) - np.round(P[:, 0] / PAS)
    f = f + fond * np.exp(-((u * PAS / 0.34) ** 2 + ((z - NZ0 - 0.75) / 0.65) ** 2)) * 0.26
    f = f + (Tl.N[:, 2] > 0.9) * 0.10
    C = mix(C, c01((206, 168, 122))[None, :], f * haut)
    Tl.C[:] = mix(c01((9, 9, 13))[None, :], C, 1 - 0.55 * (1 - np.clip(Tl.AO, 0, 1)))
    Tl.R[:] = 0.45


def s_laiton(Tl):
    P = Tl.P
    f_metal(Tl, R_LAITON, 1.15, ao=0.45, ombre=(96, 46, 12), rugo=0.20, metal=0.28, plus=0.15, strie=brosse(P, 2, 0.022) * 0.05)
    x = P[:, 0] - x_cart(1)
    az = np.degrees(np.arctan2(x, -(P[:, 1] - CYC)))
    tube = np.abs(Tl.N[:, 2]) < 0.2
    Tl.poser((255, 252, 228), lisse_bande(az + 34, 8, 7) * tube * 0.85)
    Tl.poser((255, 238, 170), lisse_bande(az + 14, 2.5, 4) * tube * 0.6)
    Tl.poser((168, 92, 18), lisse_bande(az - 30, 22, 34) * tube * 0.42)


def s_balle(Tl):
    P = Tl.P
    f_metal(Tl, R_CUIVRE, 1.15, ao=0.35, ombre=(80, 30, 16), rugo=0.20, metal=0.28, plus=0.13)
    az = np.degrees(np.arctan2(P[:, 0] - x_cart(1), -(P[:, 1] - CYC)))
    Tl.poser((255, 238, 220), lisse_bande(az + 34, 8, 8) * (P[:, 2] < Z_CART + CART_H - 0.08) * 0.8)


def plastique(Tl, sombre, base, clair, piv, h, ombre=None, ao=0.55):
    """jouet laqué : couleur franche, dégradé clair en haut, reflet doux en haut à gauche, contour assombri"""
    NL = Tl.NL
    z = (Tl.P[:, 2] - piv[2]) / h
    e = 0.46 + 0.20 * sstep(-0.5, 0.5, z) + 0.30 * NL[:, 2] * 0.6 + 0.10 * NL[:, 0] * -1
    C = rampe(np.clip(e, 0, 1), [(0.0, sombre), (0.48, base), (1.0, clair)])
    # reflets lus en symétrie avant/arrière : le symbole tourne, il doit rester beau des deux côtés
    for s in (1, -1):
        n = NL * np.array([s, s, 1], np.float32)[None, :]
        C = mix(C, c01((255, 255, 255))[None, :], np.clip(lobe(n, -38, 38, 30.0) * 0.75 + lobe(n, -20, 55, 90.0) * 0.35, 0, 0.85))
    C = mix(C, c01(clair)[None, :], usure_claire(Tl) * 0.35)
    Tl.C[:] = mix(c01(ombre or sombre)[None, :] * 0.75, C, 1 - ao * (1 - np.clip(Tl.AO, 0, 1)))
    Tl.R[:] = 0.22


PA, PP, PE = PIVOTS["Symbole_Amis"], PIVOTS["Symbole_Pouce"], PIVOTS["Symbole_Etoile"]
SPECS = {
    "Pierre": s_pierre, "Ivoire": s_ivoire, "Graphite": s_graphite, "Champagne": s_champagne, "Bois": s_bois, "Niche": s_niche,
    "Laiton": s_laiton, "Balle": s_balle,
    "Bleu": lambda T: plastique(T, (18, 70, 200), (44, 122, 255), (120, 186, 255), PA, 2.5),
    "Cyan": lambda T: plastique(T, (24, 128, 206), (70, 190, 250), (170, 232, 255), PA, 2.5),
    "Plus": lambda T: plastique(T, (20, 132, 62), (58, 208, 96), (160, 246, 170), PA, 2.5),
    "Vert": lambda T: plastique(T, (18, 126, 66), (54, 200, 98), (152, 242, 168), PP, 2.1),
    "Manchette": lambda T: plastique(T, (18, 62, 178), (40, 112, 236), (120, 182, 255), PP, 2.1),
    "Etoile": lambda T: plastique(T, (222, 118, 12), (255, 188, 34), (255, 234, 130), PE, 2.1),
}


def s_ecran(Tl):
    Tl.C[:] = c01((30, 33, 42))[None, :]
    Tl.R[:] = 0.5


SPECS["Ecran"] = s_ecran


def poids_uv(objet, zone, f):
    c = f.calc_center_median()
    if objet == "Panneau_Texte":
        return 0.10
    if zone in ("Laiton", "Balle"):
        return 1.9
    k = {"Bois": 1.15, "Niche": 0.45, "Champagne": 1.0, "Graphite": 0.75, "Pierre": 0.85}.get(zone, 1.0)
    if objet.startswith("Symbole_"):
        return 1.05
    if zone == "Ivoire" and (f.normal.y > 0.7 or abs(f.normal.x) > 0.95 and abs(c.x) > MX - 0.02) and c.y > YF - 0.01 and abs(c.x) < MX + 0.05:
        k *= 0.55
    if zone == "Ivoire" and abs(c.x) > MX + 0.1:
        k *= 1.35
    if zone == "Niche" and c.z < BZ1:
        k *= 0.5
    return k


# ===================================================================================================  RENDUS
def poser_neons(objs, allumes=5, force=2.2):
    for n, o in objs.items():
        if n.startswith("Neon_Cartouche_"):
            on = int(n[-1]) <= allumes
            un_seul_materiau(o, mat_neon("Studio_N_%s" % ("on" if on else "off"), CART_ALLUME if on else CART_ETEINT, 1.25 if on else 0.25))
        elif n.startswith("Neon_"):
            un_seul_materiau(o, mat_neon("Studio_" + n, NEONS[n], force if n == "Neon_Led" else 1.7))


def mat_simple(nom, c, rugo=0.5, emi=0.0):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = lin(c)
    b.inputs["Roughness"].default_value = rugo
    if emi:
        b.inputs["Emission Color"].default_value = lin(c)
        b.inputs["Emission Strength"].default_value = emi
    return m


def bloc(coll, nom, x0, x1, y0, y1, z0, z1, m, biseau=0.0):
    bm = bm_boite(x0, x1, y0, y1, z0, z1)
    if biseau:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=biseau, segments=2, profile=0.5, affect="EDGES")
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new("Studio_" + nom, me)
    coll.objects.link(o)
    return o


def decor(coll, joueur=(-6.4, -2.0)):
    """morceau de lobby pour juger : sol en pierre claire, mur ivoire, deux panneaux de classement sombres, un joueur"""
    sol = mat_simple("Studio_SolM", (214, 206, 202), 0.22)
    nt = sol.node_tree
    if not any(n.type == "TEX_NOISE" for n in nt.nodes):
        geo, no, rp = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB")
        no.inputs["Scale"].default_value = 3.2
        nt.links.new(geo.outputs["Position"], no.inputs["Vector"])
        nt.links.new(no.outputs[0], rp.inputs["Fac"])
        rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.66, 0.70
        rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = lin((214, 206, 202)), lin((172, 164, 166))
        nt.links.new(rp.outputs[0], next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"])
    bloc(coll, "Sol", -70, 70, -70, 16.0, -0.5, 0, sol)
    iv, gr, ch = mat_simple("Studio_Iv", (236, 230, 222)), mat_simple("Studio_Gr", (40, 44, 54)), mat_simple("Studio_Ch", (205, 175, 125), 0.3)
    bloc(coll, "Mur", -70, 70, 15.5, 16.5, 0, 24, iv)
    bloc(coll, "Plinthe", -70, 70, 15.35, 15.6, 0, 0.8, gr)
    bloc(coll, "Bandeau", -70, 70, 15.38, 15.6, 14.6, 14.9, ch)
    for x in (-9, 9):
        bloc(coll, "Classement", x - 6.5, x + 6.5, 15.2, 15.6, 3.2, 13.2, gr)
        bloc(coll, "ClassementCadre", x - 6.7, x + 6.7, 15.3, 15.6, 3.0, 13.4, ch)
    if joueur:
        x, y = joueur
        r, p, g = mat_simple("Studio_Rouge", (224, 52, 60)), mat_simple("Studio_Peau", (244, 204, 160)), mat_simple("Studio_Noir", (42, 44, 54))
        bloc(coll, "Torse", x - 1, x + 1, y - .5, y + .5, 2, 4, r, .06)
        bloc(coll, "Tete", x - .6, x + .6, y - .6, y + .6, 4.02, 5.2, p, .12)
        for s in (-1, 1):
            bloc(coll, "Bras", x + s * 1.5 - .48, x + s * 1.5 + .48, y - .5, y + .5, 2, 4, p, .06)
            bloc(coll, "Jambe", x + s * .5 - .48, x + s * .5 + .48, y - .5, y + .5, 0, 2, g, .06)


def caisse_outlaw(coll):
    """la vraie OUTLAW CRATE, réduite à 2 studs, posée sur Marqueur_Socle_Caisse (pour les rendus seulement)"""
    d = os.path.normpath(os.path.join(ICI, "..", "caisses_v4", "Outlaw"))
    fbx = [f for f in os.listdir(d) if f.lower().endswith(".fbx")]
    if not fbx:
        return
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(d, fbx[0]))
    neufs = [o for o in bpy.data.objects if o not in avant]
    tex = {}
    for f in os.listdir(d):
        for s in ("Couleur", "Rugosite", "Metal", "Normale"):
            if f.lower().endswith(".png") and s.lower() in f.lower():
                tex[s] = f
    pref = tex["Couleur"][: tex["Couleur"].index("_Couleur")]
    m = mat_cuit(d, pref)
    mail = [o for o in neufs if o.type == "MESH" and not o.name.startswith("Marqueur")]
    mn, mx, _ = boite(mail)
    k = 2.0 / (mx.x - mn.x)
    M = Matrix.Translation((0, KY, KZ)) @ Matrix.Diagonal((k, k, k, 1)) @ Matrix.Translation((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z))
    for o in neufs:
        if o not in mail:
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        o.matrix_world = M @ o.matrix_world
        o.name = "Studio_" + o.name
        un_seul_materiau(o, mat_neon("Studio_NeonOutlaw", (140, 220, 255), 1.6) if "Neon_" in o.name else m)
        if o.name not in coll.objects:
            coll.objects.link(o)


def textes(coll):
    """faux textes d'essai (le jeu met les vrais) : seulement pour juger la place"""
    for t, z, h, c in (("INVITE YOUR FRIENDS", 4.75, 0.44, (255, 236, 200)), ("1 friend = 1 OUTLAW CRATE   (max 5)", 4.15, 0.25, (236, 238, 244)),
                       ("Like + favorite the game", 3.65, 0.22, (160, 214, 255))):
        cu = bpy.data.curves.new("Studio_T", "FONT")
        cu.body, cu.size, cu.align_x, cu.align_y = t, h, "CENTER", "CENTER"
        cu.offset = 0.006
        o = bpy.data.objects.new("Studio_T", cu)
        coll.objects.link(o)
        o.location, o.rotation_euler = (0, YP - 0.006, z), (math.pi / 2, 0, 0)
        cu.materials.append(mat_simple("Studio_T%d" % int(z * 100), c, 0.5, 0.9))


def camera_jeu(sc, coll, pos, vise, vfov=70.0, res=(1920, 1080)):
    cd = bpy.data.cameras.new("Studio_Cam")
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 24
    cd.lens = 12 / math.tan(math.radians(vfov / 2))
    cd.clip_end = 600
    o = bpy.data.objects.new("Studio_Cam", cd)
    coll.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = o
    sc.render.resolution_x, sc.render.resolution_y = res


def rendus(sc, coll, objs):
    liste = OPT.get("--rendus", "face,trois_quarts,loin,dos,detail,jauge").split(",")
    dos = ESSAIS if RAPIDE else os.path.join(ICI, "rendus")
    ech, k = (40, 0.5) if RAPIDE else (160, 1.0)
    vis = [o for n, o in objs.items()]

    def taille(w, h):
        return (int(w * k), int(h * k))
    vues = {
        "face": dict(pos=(0, -17, 5.6), vise=(0, 0, 4.0), vfov=36, res=(1600, 1200)),
        "trois_quarts": dict(pos=(-10.5, -14.5, 7.2), vise=(-0.1, 0, 3.9), vfov=36, res=(1600, 1200)),
        "droite": dict(pos=(12, -13, 6.4), vise=(0, 0, 3.9), vfov=36, res=(1600, 1200)),
        "loin": dict(pos=(-6, -40, 7.5), vise=(0, 0, 5.2), vfov=70, res=(1920, 1080)),
        "dos": dict(pos=(9, 13.5, 6.8), vise=(0, 0, 3.8), vfov=36, res=(1600, 1200)),
        "detail": dict(pos=(-3.6, -7.2, 4.0), vise=(-0.2, 0.4, 2.2), vfov=36, res=(1600, 1000)),
        "symboles": dict(pos=(-3.0, -12.5, 7.4), vise=(0, 0.0, 6.0), vfov=34, res=(1600, 1000)),
        "jauge": dict(pos=(0, -9.5, 3.8), vise=(0, 0.5, 2.6), vfov=36, res=(1600, 1000), allumes=2),
        "joueur": dict(pos=(-3.5, -13, 7.2), vise=(-0.3, 0, 4.2), vfov=70, res=(1920, 1080)),
    }
    for nom in liste:
        if nom not in vues:
            continue
        v = dict(vues[nom])
        nettoyer_studio(coll)
        poser_neons(objs, v.pop("allumes", 5))
        decor(coll, None if nom in ("detail", "jauge", "symboles") else ((-6.6, -1.2) if nom != "dos" else (6.8, -1.0)))
        caisse_outlaw(coll)
        textes(coll)
        sc.world.node_tree.nodes.clear()
        monde(sc, (206, 214, 236), force=0.75)
        s = 1 if nom != "dos" else -1
        lampe(coll, "Studio_Cle", (-9, -14 * s, 17), (0, 0, 3), 2300, 6, (1.0, 0.95, 0.88))
        lampe(coll, "Studio_App", (12, -12 * s, 10), (0, 0, 3), 900, 8, (0.92, 0.95, 1.0))
        lampe(coll, "Studio_Dessus", (0, 6, 20), (0, 0, 4), 900, 6, (1.0, 0.97, 0.92))
        v["res"] = taille(*v["res"])
        camera_jeu(sc, coll, **v)
        regler_rendu(sc, ech)
        rendre(sc, os.path.join(dos, nom + ".png"))
    nettoyer_studio(coll)
    if "loin" in liste:                                      # loupe : ce que voit le joueur à 40 studs, agrandi 3 fois
        a = lire_png(os.path.join(dos, "loin.png"))
        h, w = a.shape[:2]
        c = a[int(h * .30):int(h * .72), int(w * .36):int(w * .64), :3]
        sauver_png(os.path.join(dos, "loin_loupe.png"), np.repeat(np.repeat(c, 3, 0), 3, 1), True)


# ===================================================================================================  CONTRÔLES + FICHE
COLLISIONS = [
    ("Socle", (0, 0, SH / 2), (2 * SX, 2 * SY, SH)),
    ("Monolithe", (0, (YF + YB) / 2, (SH + ZT) / 2), (2 * MX + 0.07, YB - YF + 0.05, ZT - SH)),
    ("Colonnes", (0, (CY - CR + YF) / 2, (SH + CZ) / 2), (2 * (CX + CR), YF - CY + CR, CZ - SH)),
    ("Caisse", (0, (KY - 0.90 + CY - CR) / 2, (SH + KZ + 1.55) / 2), (2.2, (CY - CR) - (KY - 0.90), KZ + 1.55 - SH)),
]


def controles(objs):
    r = {}
    fixe = bvh([objs[IDENT], objs["Panneau_Texte"], objs["Neon_Led"]] + [o for n, o in objs.items() if n.startswith("Neon_Symbole")])
    for n, p in PIVOTS.items():
        t = [a for a in range(0, 360, 10) if fixe.overlap(bvh([objs[n]], M=Matrix.Translation(p) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Translation(-Vector(p))))]
        mn, mx, _ = boite([objs[n]])
        r[n] = {"contacts_en_tournant": t, "ecart_centre_pivot": round(((mn + mx) / 2 - Vector(p)).length, 4),
                "taille": [round(v, 3) for v in (mx - mn)]}
    ray = [max(math.hypot(v.co.x - PIVOTS[n][0], v.co.y - PIVOTS[n][1]) for v in objs[n].data.vertices) for n in PIVOTS]
    r["rayon_de_rotation"] = dict(zip(PIVOTS, [round(x, 3) for x in ray]))
    mn, mx, _ = boite([o for n, o in objs.items()])
    r["boite"] = [[round(v, 3) for v in mn], [round(v, 3) for v in mx]]
    me = objs["Panneau_Texte"].data
    av = [p for p in me.polygons if p.normal.y < -0.99]
    r["panneau"] = {"faces_avant": len(av), "aire": round(sum(p.area for p in av), 4)}
    return r


def ecrire_fiche(objs, ctl, tex_s, fbx):
    vr = vers_roblox
    pieces = {}
    for n, o in objs.items():
        mn, mx, _ = boite([o])
        c, t = (mn + mx) / 2, mx - mn
        pieces[n] = {"triangles": triangles(o), "centre_roblox": vr(c), "taille_roblox": [round(t.x, 4), round(t.z, 4), round(t.y, 4)],
                     "matiere": "Neon (sans texture)" if n.startswith("Neon_") else "SurfaceAppearance (planche Stand_Amis)"}
    f = {
        "id": IDENT, "version": "v1 (2026-12-23)", "fbx": "Stand_Amis.fbx",
        "textures": {k: "%s_%s.png" % (IDENT, k) for k in ("Couleur", "Metal", "Normale", "Rugosite")},
        "repere": "1 unité = 1 stud ; origine = centre de l'emprise, au sol ; coordonnées Roblox locales (x, y, z) ; l'AVANT du stand regarde +Z",
        "pose_conseillee": {"position": [21.2, 0, 33.9], "regarde": [0, 0, 0],
                            "cframe": "CFrame.lookAt(Vector3.new(21.2, sol, 33.9), Vector3.new(0, sol, 0)) * CFrame.Angles(0, math.pi, 0)",
                            "note": "à (24, 32) le coin du stand passe à 0,25 stud de l'estrade basse du podium ; ici : 3,3 studs libres côté podium, 4,3 côté classements"},
        "taille_studs": {"largeur_x": round(2 * SX, 3), "profondeur_z": round(2 * SY, 3), "hauteur_y": round(ctl["boite"][1][2], 3)},
        "triangles_total": sum(p["triangles"] for p in pieces.values()),
        "texel_px_par_stud": round(1 / tex_s, 1),
        "pieces": pieces,
        "panneau_texte": {"piece": "Panneau_Texte", "centre": vr((PX, YP, PZ)), "normale": [0, 0, 1], "haut": [0, 1, 0], "taille": [PL, PH],
                          "surface_gui": "Face = Enum.NormalId.Back (la face +Z de la pièce), rectangle plat et vertical, 5 x 2 studs",
                          "couleur_fond": [30, 33, 42]},
        "marqueurs": {n: vr(p) for n, p in MARQUEURS.items()},
        "socle_caisse": {"marqueur": "Marqueur_Socle_Caisse", "rayon_libre": round(KR - 0.10, 2), "largeur_caisse": 2.0, "echelle_outlaw": round(2 / 4.5, 4),
                         "hauteur_libre": round(NZ1 - KZ, 2), "note": "poser le dessous de la caisse sur ce point, face à +Z"},
        "animations": [
            {"piece": n, "pivot": vr(PIVOTS[n]), "axe": [0, 1, 0], "type": "oscillation", "angle": a, "duree": d, "flotte_y": y,
             "rayon_de_rotation": ctl["rayon_de_rotation"][n], "note": "tour complet possible sans rien toucher ; conseillé : balancer, un symbole vu de profil ne se lit plus"}
            for n, a, d, y in (("Symbole_Amis", 22, 5.0, 0.10), ("Symbole_Pouce", 26, 4.2, 0.12), ("Symbole_Etoile", 26, 4.6, 0.12))],
        "jauge": {"cartouches": ["Cartouche_%d" % i for i in range(1, 6)], "anneaux": ["Neon_Cartouche_%d" % i for i in range(1, 6)],
                  "centres": [vr((x_cart(i), CYC, Z_CART + CART_H / 2)) for i in range(1, 6)], "ordre": "1 = à gauche pour le joueur qui regarde le stand",
                  "allume": list(CART_ALLUME), "eteint": list(CART_ETEINT), "note": "éteint : passer l'anneau en SmoothPlastic, gris"},
        "neons": {k: list(v) for k, v in NEONS.items()},
        "collisions": [{"t": "box", "zone": z, "c": vr(c), "s": [round(s[0], 3), round(s[2], 3), round(s[1], 3)], "r": [0, 0, 0]} for z, c, s in COLLISIONS],
        "collisions_note": "toutes les pièces du modèle en CanCollide = false ; ces 4 boîtes invisibles suffisent (l'espace entre la caisse et les colonnes est rempli, on ne s'y coince pas)",
        "controles": dict(ctl, fbx_reimporte=fbx),
    }
    with open(os.path.join(ICI, "fiche.json"), "w", encoding="utf-8") as h:
        json.dump(f, h, ensure_ascii=False, indent=1)
    print("   fiche :", f["taille_studs"], f["triangles_total"], "triangles")


def principal():
    t0 = time.time()
    sc, coll = nouvelle_scene(IDENT)
    objs = construire(coll)
    n = {k: triangles(o) for k, o in objs.items()}
    total = sum(n.values()) + 4 * n["Cartouche_1"]
    print("   triangles :", n, "TOTAL", total)
    if "--compte" in ARGS:
        for k, v in sorted(O.COMPTES.items(), key=lambda q: -q[1])[:26]:
            print("     ", v, k)
        return
    tex = [o for k, o in objs.items() if not k.startswith("Neon_")]
    dossier = ICI if not RAPIDE else ESSAIS
    os.makedirs(dossier, exist_ok=True)
    uv_atlas(tex, poids_uv)
    s = taille_texel(tex)
    tex_s = s * O.RES / O.RES_FINALE
    print("   texel livré : %.4f stud/px (%.0f px/stud)" % (tex_s, 1 / tex_s))
    if "--sans-cuisson" not in ARGS:
        D = cuire_donnees(sc, tex, [[objs["Symbole_Amis"]], [objs["Symbole_Pouce"]], [objs["Symbole_Etoile"]], [objs["Cartouche_1"]]], dist_ao=0.9)
        ecrire_textures(dossier, IDENT, *peindre(D, SPECS, s))
    cloner_cartouches(coll, objs)
    ctl = controles(objs)
    print("   contrôles :", ctl)
    m = mat_cuit(dossier, IDENT)
    for k, o in objs.items():
        if not k.startswith("Neon_"):
            un_seul_materiau(o, m)
    if not RAPIDE:
        poser_neons(objs)
        tout = dict(objs)
        for k, p in MARQUEURS.items():
            tout[k] = poser_marqueur(coll, k, p)
        chemin = os.path.join(ICI, "Stand_Amis.fbx")
        exporter_fbx(sc, tout, chemin)
        ecrire_fiche(objs, ctl, tex_s, verifier_fbx(chemin, tout))
        for k in MARQUEURS:
            bpy.data.objects.remove(tout[k], do_unlink=True)
    rendus(sc, coll, objs)
    print("   %s fini en %.0f s" % (IDENT, time.time() - t0))


if __name__ == "__main__":
    principal()
