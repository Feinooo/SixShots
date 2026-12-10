"""
SIX SHOTS — skin « Sakura » : génération du MOTIF branches de cerisier + fleurs (numpy), en headless.

    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P motif_sakura.py

1) rend, pour chaque vue de projection, une carte des zones du RGX (orthographique, couleurs plates) :
   D = flanc droit (vu de -X, celui de la vue FPS), G = flanc gauche (+X, celui des vitrines),
   H = dessus (+Z), A = arrière (+Y, face à la caméra FPS) ;
2) dessine dans chaque vue des branches gravées et des fleurs de cerisier à 5 pétales échancrés,
   placées sur les surfaces du `corps` (jamais derrière le verre), en laissant respirer la nacre ;
3) écrit motif/Sakura_Motif_<vue>.png (RGBA « channel packed », Non-Color) :
   R = branche (gravure), G = pétale (couverture), B = ton du pétale (0 cœur foncé -> 1 bord clair),
   A = cœur de la fleur (étamines or rose)  ;  + Sakura_Motif_B.png : un secteur du barillet (1/6 de tour).
Le matériau `corps` de skin_sakura.py relit ces images par projection (coordonnées monde = Object de
Handle_Frame + son origine) : le motif est continu d'une pièce à l'autre et aligné sur les cartes de zones.
"""
import bpy
import math
import os
import sys
import numpy as np

ID = "Sakura"
DOSSIER = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else \
    r"C:\Users\User\Documents\SixShots\blender\skins_simples\Sakura"
MOTIF = os.path.join(DOSSIER, "motif")
P_COMMUN = r"C:\Users\User\Documents\SixShots\blender\skins_simples\commun_skin.py"

# ------------------------------------------------------------------ CADRES DE PROJECTION (mètres, monde)
PXMM = 5.0                       # 5 px par mm (texel de l'atlas ~0,6 mm : 3x sur-échantillonné)
YMIN, YMAX = -0.26, 0.10
ZMIN, ZMAX = -0.13, 0.11
XMIN, XMAX = -0.03, 0.03
VUES = {
    # nom : (taille px (larg, haut), u(x,y,z), v(x,y,z)) ; u -> droite de l'image, v -> haut
    "D": ((1800, 1200), "(YMAX - y) / (YMAX - YMIN)", "(z - ZMIN) / (ZMAX - ZMIN)"),
    "G": ((1800, 1200), "(y - YMIN) / (YMAX - YMIN)", "(z - ZMIN) / (ZMAX - ZMIN)"),
    "H": ((1800, 300), "(y - YMIN) / (YMAX - YMIN)", "(XMAX - x) / (XMAX - XMIN)"),
    "A": ((300, 1200), "(XMAX - x) / (XMAX - XMIN)", "(z - ZMIN) / (ZMAX - ZMIN)"),
}
# barillet : secteur de 60° déroulé (u = angle, v = le long de l'axe Y)
BAR_CENTRE = (0.0, -0.0185, 0.0465)
BAR_Y = (-0.043, 0.007)
BAR_TAILLE = (240, 500)


def _zones_ortho(objs, C):
    """Rend les cartes de zones des 4 vues (rouge = corps, vert = détail, bleu = cuivre, jaune = crosse,
    gris = verre, blanc = néon, noir = vide). Renvoie {vue: tableau (h, w, 3) float, ligne 0 = BAS}."""
    def emis(nom, c):
        m, n, l, b = C["nouveau_mat"](nom)
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = 1.0
        return m
    zc = {"corps": (1, 0, 0, 1), "detail": (0, 1, 0, 1), "cuivre": (0, 0, 1, 1), "crosse": (1, 1, 0, 1),
          "interne": (0, 1, 1, 1), "interne_clair": (1, 0, 1, 1)}
    C["appliquer_zones"](objs, {z: emis("SAKZ_" + z, c) for z, c in zc.items()})
    mv, mn = emis("SAKZ_verre", (0.5, 0.5, 0.5, 1)), emis("SAKZ_neon", (1, 1, 1, 1))
    for b in C["VERRES"]:
        if b in objs:
            objs[b].data.materials.clear()
            objs[b].data.materials.append(mv)
    for b in C["NEONS"]:
        if b in objs:
            objs[b].data.materials.clear()
            objs[b].data.materials.append(mn)
    s = bpy.context.scene
    C["cycles"](4)
    s.cycles.samples = 4
    s.cycles.use_denoising = False
    s.render.filter_size = 0.01
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format = "PNG"
    w = bpy.data.worlds.new("SAKZ_Noir")
    try:
        w.use_nodes = True
    except Exception:
        pass
    next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[1].default_value = 0.0
    s.world = w
    cd = bpy.data.cameras.new("SAKZ_Cam")
    cd.type = "ORTHO"
    cd.clip_start, cd.clip_end = 0.01, 5.0
    co = bpy.data.objects.new("SAKZ_Cam", cd)
    C["COLL"].objects.link(co)
    s.camera = co
    cy, cz = (YMIN + YMAX) / 2, (ZMIN + ZMAX) / 2
    poses = {"D": ((-1.0, cy, cz), (90, 0, -90)), "G": ((1.0, cy, cz), (90, 0, 90)),
             "H": ((0.0, cy, 1.0), (0, 0, 90)), "A": ((0.0, 1.0, cz), (90, 0, 180))}
    cartes = {}
    os.makedirs(MOTIF, exist_ok=True)
    for vue, ((lx, ly), _, _) in VUES.items():
        pos, rot = poses[vue]
        co.location = pos
        co.rotation_euler = tuple(math.radians(a) for a in rot)
        cd.ortho_scale = max(lx, ly) / PXMM / 1000.0
        s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = lx, ly, 100
        f = os.path.join(MOTIF, "zones_%s.png" % vue)
        s.render.filepath = f
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(f)
        a = np.array(img.pixels[:], dtype=np.float32).reshape(ly, lx, 4)[:, :, :3]
        bpy.data.images.remove(img)
        cartes[vue] = a
    bpy.data.objects.remove(co, do_unlink=True)
    return cartes


# ------------------------------------------------------------------ OUTILS NUMPY
def distance_px(masque, maxi=60):
    """distance (px, approchée en 8-voisinage) de chaque pixel du masque au bord, plafonnée à maxi."""
    d = np.zeros(masque.shape, np.float32)
    m = masque.copy()
    for i in range(maxi):
        if not m.any():
            break
        d += m
        e = m.copy()
        e[1:, :] &= m[:-1, :]
        e[:-1, :] &= m[1:, :]
        e[:, 1:] &= m[:, :-1]
        e[:, :-1] &= m[:, 1:]
        if i % 2:
            e[1:, 1:] &= m[:-1, :-1]
            e[:-1, :-1] &= m[1:, 1:]
            e[1:, :-1] &= m[:-1, 1:]
            e[:-1, 1:] &= m[1:, :-1]
        m = e
    return d


def dilater(m, n):
    m = m.copy()
    for _ in range(n):
        e = m.copy()
        e[1:, :] |= m[:-1, :]
        e[:-1, :] |= m[1:, :]
        e[:, 1:] |= m[:, :-1]
        e[:, :-1] |= m[:, 1:]
        m = e
    return m


class Toile:
    """4 couches du motif (ligne 0 = bas de l'image, x vers la droite, y vers le HAUT, en px)."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.br = np.zeros((h, w), np.float32)    # branche
        self.pe = np.zeros((h, w), np.float32)    # pétale
        self.to = np.zeros((h, w), np.float32)    # ton du pétale
        self.he = np.zeros((h, w), np.float32)    # cœur (étamines)

    def fenetre(self, x0, x1, y0, y1):
        x0, x1 = max(0, int(math.floor(x0))), min(self.w, int(math.ceil(x1)) + 1)
        y0, y1 = max(0, int(math.floor(y0))), min(self.h, int(math.ceil(y1)) + 1)
        if x0 >= x1 or y0 >= y1:
            return None
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        return (slice(y0, y1), slice(x0, x1)), xx + 0.5, yy + 0.5

    # --- branche : capsule de rayon variable (r0 -> r1) entre deux points
    def segment(self, p0, p1, r0, r1):
        m = max(r0, r1) + 2
        f = self.fenetre(min(p0[0], p1[0]) - m, max(p0[0], p1[0]) + m, min(p0[1], p1[1]) - m, max(p0[1], p1[1]) + m)
        if f is None:
            return
        sl, xx, yy = f
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L2 = max(1e-6, dx * dx + dy * dy)
        t = np.clip(((xx - p0[0]) * dx + (yy - p0[1]) * dy) / L2, 0.0, 1.0)
        d = np.hypot(xx - (p0[0] + t * dx), yy - (p0[1] + t * dy))
        r = r0 + (r1 - r0) * t
        cov = np.clip(r - d + 0.5, 0.0, 1.0)
        self.br[sl] = np.maximum(self.br[sl], cov)

    def chemin(self, pts, rayons):
        for i in range(len(pts) - 1):
            self.segment(pts[i], pts[i + 1], rayons[i], rayons[i + 1])

    # --- fleur de cerisier : 5 pétales échancrés, vue de face (aplatie si incl < 1)
    def fleur(self, c, R, rot, incl=1.0, incl_dir=0.0, ouverte=1.0, coeur=True, petales=5, garder=None):
        m = R + 3
        f = self.fenetre(c[0] - m, c[0] + m, c[1] - m, c[1] + m)
        if f is None:
            return
        sl, xx, yy = f
        x, y = xx - c[0], yy - c[1]
        # inclinaison : on « redresse » l'ellipse (compression selon incl_dir)
        ca, sa = math.cos(incl_dir), math.sin(incl_dir)
        a = x * ca + y * sa
        b = -x * sa + y * ca
        a = a / max(0.25, incl)
        x, y = a * ca - b * sa, a * sa + b * ca
        rho = np.hypot(x, y)
        th = np.arctan2(y, x) - rot
        secteur = 2 * math.pi / petales
        tp = (np.mod(th + secteur / 2, secteur) - secteur / 2) / (secteur / 2)     # -1..1 dans le pétale
        prof = 0.40 + 0.60 * np.power(np.clip(1.0 - tp * tp, 0.0, 1.0), 0.33)
        encoche = 0.17 * np.clip(1.0 - np.abs(tp) / 0.16, 0.0, 1.0)
        rb = R * ouverte * (prof - encoche)
        cov = np.clip((rb - rho) / max(1.0, 0.9) + 0.5, 0.0, 1.0)
        if garder is not None:
            cov = cov * garder[sl]
        # ton : foncé au cœur, clair vers le bord, un liseré un peu plus soutenu au ras du bord
        q = np.clip(rho / np.maximum(rb, 1e-3), 0.0, 1.0)
        ton = np.clip(0.12 + 0.95 * q - 0.62 * np.clip((q - 0.80) / 0.12, 0, 1), 0.0, 1.0)
        # séparation des pétales : un peu plus foncé dans l'axe entre deux pétales près du cœur
        ton = ton - 0.25 * np.clip(np.abs(tp) - 0.75, 0, 1) / 0.25 * (q < 0.7)
        self.pe[sl] = np.maximum(self.pe[sl], cov)
        self.to[sl] = self.to[sl] * (1 - cov) + np.clip(ton, 0, 1) * cov
        self.br[sl] = self.br[sl] * (1 - cov)
        h = self.he[sl] * (1 - cov)
        if coeur:
            hc = np.clip(R * 0.17 - rho + 0.5, 0, 1)
            for k in range(7):                       # étamines : petits points sur un anneau
                ang = rot + (k + 0.5) * 2 * math.pi / 7
                px, py = math.cos(ang) * R * 0.33, math.sin(ang) * R * 0.33
                hc = np.maximum(hc, np.clip(R * 0.065 + 0.6 - np.hypot(x - px, y - py), 0, 1))
            h = np.maximum(h, hc * cov)
        self.he[sl] = h

    # --- bouton : petit ovale fermé rose soutenu (légèrement pointu vers ang)
    def bouton(self, c, R, ang, garder=None):
        m = R * 1.6 + 3
        f = self.fenetre(c[0] - m, c[0] + m, c[1] - m, c[1] + m)
        if f is None:
            return
        sl, xx, yy = f
        x, y = xx - c[0], yy - c[1]
        ca, sa = math.cos(ang), math.sin(ang)
        a = (x * ca + y * sa) / 1.3
        b = (-x * sa + y * ca) / (0.9 - 0.12 * np.clip(a / R, 0, 1))
        rho = np.hypot(a, b)
        cov = np.clip((R - rho) * 1.0 + 0.5, 0, 1)
        if garder is not None:
            cov = cov * garder[sl]
        self.pe[sl] = np.maximum(self.pe[sl], cov)
        self.to[sl] = self.to[sl] * (1 - cov) + np.clip(0.05 + 0.35 * (1 - rho / R), 0, 1) * cov
        self.br[sl] = self.br[sl] * (1 - cov)
        self.he[sl] = self.he[sl] * (1 - cov)

    # --- pétale seul qui tombe : exactement un pétale de la fleur (échancré), longueur ~R
    def petale(self, c, R, ang, garder=None):
        m = R * 1.2 + 3
        f = self.fenetre(c[0] - m, c[0] + m, c[1] - m, c[1] + m)
        if f is None:
            return
        sl, xx, yy = f
        bx, by = c[0] - math.cos(ang) * R * 0.5, c[1] - math.sin(ang) * R * 0.5    # base du pétale
        x, y = xx - bx, yy - by
        rho = np.hypot(x, y)
        dth = np.mod(np.arctan2(y, x) - ang + math.pi, 2 * math.pi) - math.pi
        tp = dth / math.radians(42)
        prof = 0.40 + 0.60 * np.power(np.clip(1.0 - tp * tp, 0.0, 1.0), 0.33)
        encoche = 0.17 * np.clip(1.0 - np.abs(tp) / 0.16, 0.0, 1.0)
        rb = R * (prof - encoche)
        cov = np.clip(rb - rho + 0.5, 0, 1) * (np.abs(tp) < 1.0)
        if garder is not None:
            cov = cov * garder[sl]
        q = np.clip(rho / np.maximum(rb, 1e-3), 0, 1)
        self.pe[sl] = np.maximum(self.pe[sl], cov)
        self.to[sl] = self.to[sl] * (1 - cov) + np.clip(0.22 + 0.85 * q - 0.6 * np.clip((q - 0.8) / 0.14, 0, 1), 0, 1) * cov
        self.br[sl] = self.br[sl] * (1 - cov)
        self.he[sl] = self.he[sl] * (1 - cov)


# ------------------------------------------------------------------ CROISSANCE D'UNE BRANCHE
def pousser_par(rng, passages, r0_mm, r1_mm, dist=None, guidage=0.5, coude=(6, 11), torsion=18):
    """Branche de cerisier qui passe par des points de passage : tronçons presque droits, coudés aux nœuds
    (tous les 6-11 mm, nouvelle direction = vers le prochain point ± torsion), attirée vers le milieu du corps
    (dist = carte de distance, guidage = poids)."""
    pts = [np.array(passages[0], np.float64)]
    cible = 1
    d0 = np.array(passages[1]) - pts[0]
    ang = math.atan2(d0[1], d0[0])
    pas = 1.0 * PXMM
    prochain = rng.uniform(*coude) * PXMM
    fait = 0.0
    noeuds = []
    cap = 5.0 * PXMM

    def d_en(q):
        if dist is None:
            return 0.0
        ix, iy = int(q[0]), int(q[1])
        return float(dist[iy, ix]) if 0 <= iy < dist.shape[0] and 0 <= ix < dist.shape[1] else 0.0
    for _ in range(4000):
        p = pts[-1]
        while cible < len(passages) and np.hypot(*(np.array(passages[cible]) - p)) < 3.0 * PXMM:
            cible += 1
        if cible >= len(passages):
            break
        dv = np.array(passages[cible]) - p
        voulu = math.atan2(dv[1], dv[0])
        if fait >= prochain:
            noeuds.append(len(pts) - 1)
            prochain += rng.uniform(*coude) * PXMM
            ang = voulu + math.radians(float(np.clip(rng.normal(0, torsion), -1.6 * torsion, 1.6 * torsion)))
        else:
            best, bs = ang, -1e9
            for da in (-3.0, -1.5, 0.0, 1.5, 3.0):
                a = ang + math.radians(da)
                q = p + np.array([math.cos(a), math.sin(a)]) * 3.0 * PXMM
                ecart = abs((a - voulu + math.pi) % (2 * math.pi) - math.pi)
                s = -0.35 * ecart + guidage * min(d_en(q), cap) / cap + rng.normal(0, 0.03)
                if s > bs:
                    best, bs = a, s
            ang = best
        pts.append(p + np.array([math.cos(ang), math.sin(ang)]) * pas)
        fait += pas
    n = len(pts)
    rayons = [(r0_mm + (r1_mm - r0_mm) * (i / max(1, n - 1)) ** 0.8) * PXMM for i in range(n)]
    return pts, rayons, noeuds


def pousser(rng, depart, angle, longueur_mm, r0_mm, r1_mm, dist=None, guidage=0.0, coude=(7, 13), torsion=16):
    """Branche de cerisier : tronçons droits et coudés (nœuds tous les 7-13 mm), rayon qui s'affine.
    guidage > 0 : à chaque nœud, préfère la direction qui reste dans le corps (dist = carte de distance)."""
    pts = [np.array(depart, np.float64)]
    ang = math.radians(angle)
    fait = 0.0
    noeuds = []
    pas = 1.2 * PXMM
    prochain = rng.uniform(*coude) * PXMM
    total = longueur_mm * PXMM
    while fait < total:
        p = pts[-1]
        if fait >= prochain:
            noeuds.append(len(pts) - 1)
            prochain += rng.uniform(*coude) * PXMM
            cand = [ang + math.radians(d) for d in (-torsion * 1.6, -torsion, 0, torsion, torsion * 1.6)]
            if dist is not None and guidage > 0:
                sc = []
                for a in cand:
                    q = p + np.array([math.cos(a), math.sin(a)]) * 6 * PXMM
                    ix, iy = int(q[0]), int(q[1])
                    v = dist[iy, ix] if 0 <= iy < dist.shape[0] and 0 <= ix < dist.shape[1] else 0
                    sc.append(guidage * min(v, 25) + rng.normal(0, 4))
                ang = cand[int(np.argmax(sc))]
            else:
                ang = rng.choice(cand)
        ang += rng.normal(0, 0.035)
        pts.append(p + np.array([math.cos(ang), math.sin(ang)]) * pas)
        fait += pas
    n = len(pts)
    rayons = [(r0_mm + (r1_mm - r0_mm) * (i / max(1, n - 1)) ** 0.8) * PXMM for i in range(n)]
    return pts, rayons, noeuds


# ------------------------------------------------------------------ COMPOSITION PAR VUE
# Coordonnées en px DE L'IMAGE AFFICHÉE (x vers la droite, y vers le BAS, comme zones_<vue>.png),
# angle en degrés à l'écran (0 = droite, 90 = haut). r0/r1 = rayon de la branche (mm) au départ / au bout.
# fl = densité de rameaux fleuris (0-1), guide = tendance à rester dans le corps, Rmax = rayon max des fleurs (mm).
COMPO = {
    # flanc droit (vue FPS, canon à droite) : une grande branche qui monte le long de l'avant de la crosse, passe
    # sous les fenêtres et file vers le carénage bas ; un rameau fin sur le haut du carénage
    "D": dict(graine=11, petales=7, branches=[
        dict(par=[(322, 1022), (350, 880), (372, 740), (398, 612), (432, 516), (530, 484), (650, 476),
                  (745, 467), (830, 440), (930, 414), (1050, 400)],
             r0=2.1, r1=0.6, fl=0.8, guide=0.55, Rmax=7.0, bout=3),
        dict(par=[(1552, 150), (1350, 153), (1150, 151), (950, 151), (800, 149)],
             r0=0.75, r1=0.3, fl=0.5, guide=0.8, Rmax=4.0, bout=2),
    ]),
    # flanc gauche (vitrines, canon à gauche) : même idée, tracé différent
    "G": dict(graine=23, petales=8, branches=[
        dict(par=[(1462, 1022), (1442, 880), (1426, 740), (1402, 612), (1368, 516), (1270, 484), (1150, 476),
                  (1055, 467), (970, 440), (870, 414), (745, 400)],
             r0=2.1, r1=0.6, fl=0.8, guide=0.55, Rmax=7.0, bout=3),
        dict(par=[(1025, 150), (850, 153), (650, 152), (450, 150), (262, 152)],
             r0=0.8, r1=0.3, fl=0.55, guide=0.8, Rmax=4.0, bout=2),
    ]),
    # dessus (canon à gauche ; haut de l'image = flanc droit) : la branche part de l'arrière du carénage
    # (le plus proche de la caméra FPS), longe les fentes des néons et finit en grappe vers la bouche
    "H": dict(graine=5, petales=4, branches=[
        dict(par=[(1018, 150), (905, 196), (780, 206), (640, 200), (520, 196), (400, 178), (300, 150),
                  (190, 112)], r0=1.65, r1=0.5, fl=0.7, guide=0.5, Rmax=7.5, bout=3),
        dict(par=[(985, 110), (880, 94), (700, 93), (540, 95)], r0=0.7, r1=0.3, fl=0.4, guide=0.6, Rmax=4.5,
             bout=1),
        dict(par=[(1530, 150), (1450, 192), (1372, 202)], r0=0.8, r1=0.35, fl=0.4, guide=0.8, Rmax=5.0, bout=2),
    ]),
    # arrière (face à la caméra FPS) : une branche monte le long du dos de la crosse et s'ouvre de part et
    # d'autre du chien (les fleurs les plus visibles en jeu)
    "A": dict(graine=7, petales=3, branches=[
        dict(par=[(150, 1035), (150, 800), (150, 600), (150, 462)], r0=1.5, r1=0.8, fl=0.45, guide=1.0,
             Rmax=4.8, bout=0),
        dict(par=[(146, 462), (104, 420), (90, 330), (92, 250)], r0=0.8, r1=0.4, fl=0.3, guide=0.8, Rmax=7.0,
             bout=2),
        dict(par=[(154, 462), (196, 420), (210, 330), (208, 250)], r0=0.8, r1=0.4, fl=0.3, guide=0.8, Rmax=7.0,
             bout=2),
    ]),
}


def masque_corps(z):
    return (z[:, :, 0] > 0.5) & (z[:, :, 1] < 0.35) & (z[:, :, 2] < 0.35)


def dessiner_vue(vue, zone):
    h, w = zone.shape[:2]
    cfg = COMPO[vue]
    rng = np.random.default_rng(cfg["graine"])
    corps = masque_corps(zone)
    dist = distance_px(corps, maxi=int(8 * PXMM))
    garde = np.clip(distance_px(dilater(corps, 2), maxi=2) / 2.0, 0, 1)   # bord doux
    T = Toile(w, h)
    fleurs = []

    def d_en(q):
        ix, iy = int(q[0]), int(q[1])
        return float(dist[iy, ix]) if 0 <= iy < h and 0 <= ix < w else 0.0

    def placer(c, Rmax_mm, force=False):
        best = (np.array(c, np.float64), d_en(c))
        for _ in range(16):
            q = np.array(c, np.float64) + rng.normal(0, 1.4 * PXMM, 2)
            dq = d_en(q)
            if dq > best[1] + 1.5:
                best = (q, dq)
        q, d = best
        if d < 1.5 * PXMM:
            if d >= 0.8 * PXMM:          # trop étroit pour une fleur : un bouton
                T.bouton(q, max(1.3 * PXMM, d * 0.9), rng.uniform(0, 2 * math.pi))
            return False
        # la fleur peut déborder un peu sous les liserés (comme une gravure recoupée par les pièces)
        R = float(np.clip(d * 1.6, 3.8 * PXMM, Rmax_mm * PXMM)) * rng.uniform(0.9, 1.04)
        for p, r in fleurs:
            if np.hypot(*(q - p)) < 0.78 * (R + r):
                return False
        T.fleur(q, R, rng.uniform(0, 2 * math.pi), incl=rng.uniform(0.72, 1.0), incl_dir=rng.uniform(0, math.pi),
                ouverte=rng.uniform(0.92, 1.0))
        fleurs.append((q, R))
        return True

    def grappe(c, direction, Rmax, n):
        """grappe de n fleurs au bout d'un rameau (+ un bouton)"""
        for i in range(n):
            a = direction + rng.normal(0, 0.9)
            off = np.array([math.cos(a), math.sin(a)]) * (0 if i == 0 else rng.uniform(4.5, 7.5) * PXMM)
            placer(np.array(c) + off, Rmax)
        a = direction + rng.choice([-1, 1]) * rng.uniform(0.6, 1.2)
        q = np.array(c) + np.array([math.cos(a), math.sin(a)]) * rng.uniform(5, 8) * PXMM
        if d_en(q) > 0.8 * PXMM and not any(np.hypot(*(q - p)) < r + 1.5 * PXMM for p, r in fleurs):
            T.bouton(q, 1.6 * PXMM, a)

    rameaux = []
    for b in cfg["branches"]:
        par = [(x, h - y) for x, y in b["par"]]
        pts, ray, noeuds = pousser_par(rng, par, b["r0"], b["r1"], dist, b["guide"])
        T.chemin(pts, ray)
        # rameaux secondaires aux nœuds (alternés), avec fleurs ou boutons au bout
        cote = rng.choice([-1, 1])
        for k in noeuds[1:]:
            if rng.random() > b["fl"]:
                continue
            cote = -cote
            d = pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]
            a0 = math.atan2(d[1], d[0])
            a = math.degrees(a0) + cote * rng.uniform(35, 62)
            L = rng.uniform(5, 13)
            rp, rr, _ = pousser(rng, pts[k], a, L, max(0.6, ray[k] / PXMM * 0.6), 0.4, None, 0, coude=(4, 7), torsion=14)
            T.chemin(rp, rr)
            rameaux.append((rp[-1], math.radians(a), b["Rmax"]))
        if b["bout"]:
            d = pts[-1] - pts[-3]
            rameaux.append((pts[-1], math.atan2(d[1], d[0]), b["Rmax"], b["bout"]))
    # fleurs : d'abord les grappes de bout de branche (les plus grosses), puis les rameaux
    for r in sorted(rameaux, key=lambda r: -len(r)):
        if len(r) == 4:
            grappe(r[0], r[1], r[2], r[3])
        else:
            if rng.random() < 0.72:
                grappe(r[0], r[1], r[2], 1 if rng.random() < 0.6 else 2)
            else:
                T.bouton(r[0], 1.5 * PXMM, r[1])
    # pétales qui tombent, poussés vers la bouche du canon (le « vent »)
    vent = {"D": 0.0, "G": math.pi, "H": math.pi, "A": -math.pi / 2}[vue]
    n_pet = 0
    for _ in range(400):
        if n_pet >= cfg["petales"] or not fleurs:
            break
        p, r = fleurs[rng.integers(len(fleurs))]
        a = vent + rng.normal(0, 0.7)
        q = p + np.array([math.cos(a), math.sin(a)]) * rng.uniform(9, 26) * PXMM
        if d_en(q) < 2.0 * PXMM:
            continue
        if any(np.hypot(*(q - pp)) < rr + 3.0 * PXMM for pp, rr in fleurs):
            continue
        T.petale(q, rng.uniform(4.2, 5.2) * PXMM, rng.uniform(0, 2 * math.pi))
        fleurs.append((q, 2.8 * PXMM))
        n_pet += 1
    # rien en dehors du corps visible (ni derrière le verre, ni sur l'or)
    T.br *= garde
    T.pe *= garde
    T.he *= garde
    print("  vue %s : %d fleurs/pétales" % (vue, len(fleurs)))
    return T


def dessiner_barillet():
    """1/6 du barillet déroulé (se répète 6 fois, donc le motif est le même après chaque rotation de 60°)."""
    w, h = BAR_TAILLE
    T = Toile(w, h)
    rng = np.random.default_rng(3)
    k = w / 24.0                       # px par mm (~10)
    pts = [np.array([w * 0.5 + 6 * k * math.sin(t * 2.2) * 0.25, 30 + t * (h - 60)]) for t in np.linspace(0, 1, 40)]
    ray = [(0.9 - 0.5 * i / 39) * k for i in range(40)]
    T.chemin(pts, ray)
    T.fleur((w * 0.5, h * 0.42), 5.6 * k, 0.3, incl=0.95, incl_dir=0.5)
    T.bouton((w * 0.5 + 3.2 * k, h * 0.72), 1.7 * k, 1.1)
    T.petale((w * 0.5 - 4.5 * k, h * 0.16), 4.2 * k, 2.4)
    return T


def _boite(a, r, axe):
    pad = [(r + 1, r) if i == axe else (0, 0) for i in range(2)]
    c = np.cumsum(np.pad(a, pad, mode="edge"), axis=axe, dtype=np.float64)
    if axe == 0:
        return ((c[2 * r + 1:] - c[:-2 * r - 1]) / (2 * r + 1)).astype(np.float32)
    return ((c[:, 2 * r + 1:] - c[:, :-2 * r - 1]) / (2 * r + 1)).astype(np.float32)


def flou(a, r=2, passes=2):
    for _ in range(passes):
        a = _boite(_boite(a, r, 0), r, 1)
    return a


def adoucir(T, r=2):
    """anti-crénelage avant le bake : l'atlas n'a que ~1,5-2 texels par mm, un masque net y fait des escaliers.
    Flou ~0,4 mm (r=2 px à 5 px/mm, 2 passes) ; le ton est moyenné en pondérant par la couverture des pétales."""
    pe_b = flou(T.pe, r)
    T.to = np.where(pe_b > 1e-3, flou(T.to * T.pe, r) / np.maximum(pe_b, 1e-3), 0.0).astype(np.float32)
    T.pe = pe_b
    T.br = flou(T.br, r)
    T.he = flou(T.he, r)
    return T


def sauver(T, f):
    h, w = T.br.shape
    img = bpy.data.images.new(os.path.basename(f), w, h, alpha=True, float_buffer=False)
    img.colorspace_settings.name = "Non-Color"
    img.alpha_mode = "CHANNEL_PACKED"
    px = np.stack([T.br, T.pe, T.to, T.he], axis=-1).astype(np.float32)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = f
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def apercu(T, zone, f):
    """aperçu de contrôle : nacre sur le corps, zones assombries ailleurs, motif en couleur"""
    h, w = T.br.shape
    corps = masque_corps(zone)[:, :, None]
    fond = zone * 0.25 + 0.08
    nacre = np.array([0.88, 0.80, 0.77])
    c = np.where(corps, nacre, fond)
    rose_f, rose_c = np.array([0.66, 0.12, 0.28]), np.array([0.92, 0.55, 0.65])
    pet = rose_f + (rose_c - rose_f) * T.to[:, :, None]
    c = c * (1 - T.br[:, :, None]) + np.array([0.08, 0.025, 0.035]) * T.br[:, :, None]
    c = c * (1 - T.pe[:, :, None]) + pet * T.pe[:, :, None]
    c = c * (1 - T.he[:, :, None]) + np.array([0.78, 0.42, 0.28]) * T.he[:, :, None]
    img = bpy.data.images.new(os.path.basename(f), w, h, alpha=False)
    px = np.concatenate([c, np.ones((h, w, 1))], axis=-1).astype(np.float32)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = f
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def main():
    C = {"__name__": "commun_skin"}
    exec(compile(open(P_COMMUN, encoding="utf-8").read(), P_COMMUN, "exec"), C)
    objs = C["preparer"](ID + "_Motif")
    cartes = _zones_ortho(objs, C)
    if "--zones" in sys.argv:
        return
    for vue in VUES:
        T = adoucir(dessiner_vue(vue, cartes[vue]))
        sauver(T, os.path.join(MOTIF, "%s_Motif_%s.png" % (ID, vue)))
        apercu(T, cartes[vue], os.path.join(MOTIF, "apercu_%s.png" % vue))
    T = adoucir(dessiner_barillet(), r=4)
    sauver(T, os.path.join(MOTIF, "%s_Motif_B.png" % ID))
    apercu(T, np.ones((T.h, T.w, 3)) * np.array([1.0, 0, 0]), os.path.join(MOTIF, "apercu_B.png"))
    print("MOTIF OK")


if __name__ == "__main__":
    main()
