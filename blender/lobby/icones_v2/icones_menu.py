# -*- coding: utf-8 -*-
# ICÔNES DES MENUS du lobby v2 (rangée du HUD « façon Arène » sous PLAY) — SixShot Revolvers, 2026-12-12.
# 8 PNG 512 x 512 fond transparent (menu_inventaire, menu_caisses, menu_connexion, menu_passe, menu_classe,
# menu_boutique, menu_classements, menu_reglages) + planche_menu.png (pour juger seulement).
#
# MÊME MAIN que la famille du lobby : ce script CHARGE blender/lobby/icones/icones.py et réutilise son shader toon
# (lumière fixe en haut à gauche de l'écran), ses formes (écusson, couronne, revolver, cadeau, pièces...), son
# cadrage automatique et son contour numpy (encre ENCRE 30,22,34, 12 px à 512). Aucun texte dans les images.
#
# Réglages COMMUNS aux 8 (ne pas les changer pour une seule icône) :
#   - caméra 3/4 légère plongée : azimut -30°, élévation 22°, 55 mm ;
#   - même orientation pour tous : la face avant de l'objet est tournée de 22° à GAUCHE de la caméra (LACET -52°),
#     donc éclairée par la lumière toon, et on voit le flanc droit (dans l'ombre) + le dessus (clair) ; les objets
#     plats (écusson, badge, engrenage, armes) sont debout et penchés de 12° en arrière (RECUL) ;
#   - objet cadré dans la même boîte BOITE (80 % du carré, un peu remonté pour laisser la place à l'ombre), à un
#     petit facteur ECHELLE près pour que le POIDS visuel soit le même (un cube plein paraît plus gros qu'un écusson) ;
#   - même ombre portée douce sous l'objet (ellipse ENCRE décalée vers la droite : lumière en haut à gauche).
#
# Lancer (headless, chemins absolus) :
#   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <dossier>\icones_menu.py -- <dossier_sortie> [noms ...]
# Sans nom : les 8 icônes + la planche. Avec des noms (ex. menu_caisses) : seulement celles-là (+ la planche).
import bpy, math, os, sys, time, tempfile, importlib.util
import numpy as np
from mathutils import Vector

ICI = os.path.dirname(os.path.abspath(__file__))
FAMILLE = os.path.normpath(os.path.join(ICI, "..", "icones", "icones.py"))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SORTIE = os.path.abspath(ARGS[0]) if ARGS else ICI
CHOIX = ARGS[1:]

# --- la famille (icones.py) chargée comme un module : ses fonctions écrivent dans NOTRE dossier ---------------------
sys.dont_write_bytecode = True          # pas de __pycache__ dans blender/lobby/icones/
_spec = importlib.util.spec_from_file_location("icones_famille", FAMILLE)
ic = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ic)
ic.SORTIE = SORTIE
ic.TRAVAIL = os.path.join(tempfile.gettempdir(), "sixshot_icones_menu_travail")
os.makedirs(ic.TRAVAIL, exist_ok=True)
os.makedirs(SORTIE, exist_ok=True)

mat, boite, prisme, cylindre, sphere, tore, tour, objet = ic.mat, ic.boite, ic.prisme, ic.cylindre, ic.sphere, ic.tore, ic.tour, ic.objet
OR, OR_OMBRE, OR_CLAIR, OR_ECLAT = ic.OR, ic.OR_OMBRE, ic.OR_CLAIR, ic.OR_ECLAT
melange = ic.melange
SUR, TAILLE = ic.SUR, ic.TAILLE
R = math.radians

# ----------------------------------------------------------------------------------------------------------------
# Réglages communs
# ----------------------------------------------------------------------------------------------------------------
CAM_AZIMUT, CAM_ELEVATION, CAM_DIST, CAM_FOCALE = -30, 22, 14, 55
BOITE = (0.10, 0.07, 0.90, 0.87)     # x0, y0, x1, y1 (fractions, y vers le bas) : l'objet y tient, 80 % du carré
LACET = -52                          # rotation (°) autour de Z de chaque objet (la caméra est à -30°)
RECUL = 12                           # objets plats : penchés de 12° en arrière (face un peu vers le haut)
OMBRE_FORCE = 0.5
# poids visuel : les objets carrés et pleins un peu plus petits, les fins un peu plus grands (taille de la boîte)
ECHELLE = {"menu_inventaire": 1.07, "menu_caisses": 0.94, "menu_connexion": 0.97, "menu_passe": 1.05,
           "menu_classe": 1.05, "menu_boutique": 0.95, "menu_classements": 1.0, "menu_reglages": 1.06}

def boite_de(nom):
    k = ECHELLE.get(nom, 1.0)
    cx, cy = (BOITE[0] + BOITE[2]) / 2, (BOITE[1] + BOITE[3]) / 2
    dx, dy = (BOITE[2] - BOITE[0]) / 2 * k, (BOITE[3] - BOITE[1]) / 2 * k
    return (cx - dx, cy - dy, cx + dx, cy + dy)

def camera_menu(cible=(0, 0, 0.8)):
    return ic.camera_34(cible=cible, azimut=CAM_AZIMUT, elevation=CAM_ELEVATION, dist=CAM_DIST, focale=CAM_FOCALE)

class Groupe:
    """with Groupe("Nom") as g: ... -> tous les objets créés dedans (sans parent) sont accrochés à g.piv (Empty)."""
    def __init__(self, nom):
        self.nom = nom
    def __enter__(self):
        self.avant = set(o.name for o in bpy.data.objects)
        return self
    def __exit__(self, *exc):
        self.piv = bpy.data.objects.new(self.nom, None)
        ic.sc.collection.objects.link(self.piv)
        for o in bpy.data.objects:
            if o.name not in self.avant and o is not self.piv and o.parent is None:
                o.parent = self.piv
        return False

def debout(piv, lacet=LACET, recul=RECUL, loc=(0, 0, 0)):
    """Objet dessiné à plat (plan XY, face vers +Z) -> debout face à -Y, penché de 'recul' degrés en arrière puis
    tourné de 'lacet' degrés autour de Z."""
    piv.rotation_euler = (R(90 - recul), 0, R(lacet))
    piv.location = loc

def orienter(piv):
    """Objet 3D modélisé face à -Y : même orientation que les autres (LACET)."""
    piv.rotation_euler = (0, 0, R(LACET))

def monde(piv, p):
    bpy.context.view_layer.update()
    return piv.matrix_world @ Vector(p)

def vers_cam_local(cam, loc, lacet=0.0, tangage=0.0):
    """Comme ic.vers_cam, mais dans le repère d'un objet qui sera tourné de LACET (direction vers la caméra)."""
    from mathutils import Matrix
    c = Matrix.Rotation(R(-LACET), 3, 'Z') @ cam.location
    v = c - Vector(loc)
    v.z = 0
    v.normalize()
    v = Matrix.Rotation(R(lacet), 3, 'Z') @ v
    t = R(tangage)
    return Vector((v.x * math.cos(t), v.y * math.cos(t), math.sin(t)))

def ombre_sol(nom, force=OMBRE_FORCE):
    """Ombre portée douce sous l'objet (calculée sur la silhouette rendue) : ellipse ENCRE sous le bas de l'objet,
    décalée vers la droite (lumière en haut à gauche). Même recette pour les 8."""
    C = ic.lire_png(os.path.join(ic.TRAVAIL, nom + "_c.png"))
    a = C[..., 3] > 0.5
    ys = np.where(a.any(axis=1))[0]
    xs = np.where(a.any(axis=0))[0]
    y0, y1 = ys.min(), ys.max()
    x0, x1 = xs.min(), xs.max()
    H, W = y1 - y0, x1 - x0
    bande = a[int(y1 - 0.14 * H):y1 + 1]
    xb = np.where(bande.any(axis=0))[0]
    cx = (xb.min() + xb.max()) / 2 + 0.05 * W
    rx = max((xb.max() - xb.min()) / 2 + 26 * SUR, 0.36 * W)
    rx = min(rx, min(cx, ic.RES - cx) - 6 * SUR)
    ry = 26 * SUR
    cy = y1 - 4 * SUR
    def f(c):
        d = np.hypot((ic.XX - cx) / rx, (ic.YY - cy) / ry)
        c.peindre(force * np.clip((1 - d) / 0.6, 0, 1) ** 1.5, ic.ENCRE)
    return f

def rayons_haut(calque, cx, cy, r, coul, n=7, force=0.55, largeur=0.42, ouverture=62, r0=0.12):
    """Faisceaux de lumière en éventail vers le haut seulement (centre en px 512)."""
    dx, dy = ic.XX - cx * SUR, ic.YY - cy * SUR
    d = np.hypot(dx, dy) / (r * SUR)
    ang = np.arctan2(dx, -dy)                      # 0 = vers le haut
    lim = math.radians(ouverture)
    pas = 2 * lim / n
    f = np.cos(2 * math.pi * ang / pas) * 0.5 + 0.5
    bord = np.clip((f - (1 - largeur)) / 0.05, 0, 1)
    dans = np.clip((lim - np.abs(ang)) / 0.2, 0, 1)
    calque.peindre(force * bord * dans * np.clip(1 - d, 0, 1) ** 1.2 * np.clip((d - r0) / 0.1, 0, 1), coul)

def fondu_bords(calque, marge=40):
    """Les effets 2D (rayons, lueurs) s'éteignent avant le bord du carré : jamais de coupe nette dans le jeu."""
    d = np.minimum(np.minimum(ic.XX, ic.YY), np.minimum(ic.RES - ic.XX, ic.RES - ic.YY)) / (marge * SUR)
    calque.a = calque.a * np.clip(d, 0, 1) ** 1.5

def terminer(nom, cam, dessous=(), dessus=(), avant_finir=None):
    ic.cadrer(cam, boite_de(nom))
    ic.rendre(nom)
    effets_dessous, effets_dessus = list(dessous), list(dessus)
    if avant_finir:                                  # effets placés d'après des points 3D projetés (après cadrage)
        d2, h2 = avant_finir(cam)
        effets_dessous += d2
        effets_dessus += h2
    out = ic.finaliser(nom, [ombre_sol(nom)] + effets_dessous + [fondu_bords], effets_dessus + [fondu_bords])
    C = ic.lire_png(os.path.join(ic.TRAVAIL, nom + "_c.png"))
    a = C[..., 3] > 0.5
    ys, xs = np.where(a.any(axis=1))[0], np.where(a.any(axis=0))[0]
    print("MESURE %-18s remplissage %.3f  largeur %.2f  hauteur %.2f" % (nom, a.mean(), (xs.max() - xs.min()) / ic.RES,
                                                                      (ys.max() - ys.min()) / ic.RES))

# ----------------------------------------------------------------------------------------------------------------
# INVENTORY : notre revolver (celui de mode_normal, acier bleuté, crosse cyan) + petit couteau croisé derrière
# ----------------------------------------------------------------------------------------------------------------
def couteau(prefixe, m_lame, m_fil, m_garde, m_manche):
    """Couteau dessiné de profil (lame vers +X, tranchant vers +Y), épaisseur en Z. Rend un Empty parent."""
    piv = bpy.data.objects.new(prefixe, None)
    ic.sc.collection.objects.link(piv)
    objs = []
    tranchant = ic.bez2((1.92, 0.06), (1.5, 0.3), (0.85, 0.25), 14) + [(0.0, 0.24)]
    lame = [(0.0, -0.17), (1.28, -0.17)] + tranchant
    objs.append(prisme(prefixe + "_lame", lame, -0.06, 0.06, m_lame, biseau=0.03))
    fil = tranchant + [(x, y - 0.11) for x, y in reversed(tranchant[2:])]
    objs.append(prisme(prefixe + "_fil", fil, -0.072, 0.072, m_fil, biseau=0.02))
    objs.append(boite(prefixe + "_garde", 0.2, 0.74, 0.24, m_garde, biseau=0.06, loc=(-0.08, 0.035, 0)))
    manche = [(-0.16, -0.15), (-1.16, -0.19), (-1.32, -0.08), (-1.32, 0.13), (-1.16, 0.23), (-0.16, 0.19)]
    objs.append(prisme(prefixe + "_manche", manche, -0.15, 0.15, m_manche, biseau=0.07, seg=4))
    objs.append(boite(prefixe + "_pommeau", 0.18, 0.5, 0.26, m_garde, biseau=0.06, loc=(-1.38, 0.02, 0)))
    for o in objs:
        o.parent = piv
    return piv

def capsule(c, ang, demi, r, n=12):
    """Pilule (deux demi-cercles) centrée en c, d'axe 'ang', demi-longueur 'demi', rayon r."""
    pts = []
    for k in range(n + 1):
        a = -math.pi / 2 + math.pi * k / n
        pts.append((demi + r * math.cos(a), r * math.sin(a)))
    for k in range(n + 1):
        a = math.pi / 2 + math.pi * k / n
        pts.append((-demi + r * math.cos(a), r * math.sin(a)))
    return [(c[0] + x, c[1] + y) for x, y in ic.tourner2(pts, ang)]

def icone_inventaire(nom):
    m_acier = mat("Acier", (176, 204, 232), ombre=(84, 110, 156), clair=(214, 230, 246), eclat=(252, 254, 255))
    m_acier2 = mat("Acier2", (140, 172, 210), ombre=(68, 92, 138), clair=(190, 212, 238), eclat=(246, 250, 255))
    m_poi = mat("Poignee", (38, 168, 238), ombre=(16, 88, 172), clair=(112, 208, 252), eclat=(220, 246, 255))
    m_det = mat("Detail", OR, ombre=OR_OMBRE, eclat=OR_ECLAT)
    m_som = mat("Sombre", (30, 40, 62), ombre=(18, 24, 40), degrade=0.0)
    m_lame = mat("Lame", (206, 222, 242), ombre=(104, 126, 168), clair=(232, 242, 252), eclat=(255, 255, 255))
    m_fil = mat("Fil", (240, 248, 255), ombre=(150, 170, 206), clair=(255, 255, 255), eclat=(255, 255, 255))
    m_manche = mat("Manche", (44, 80, 178), ombre=(22, 40, 112), clair=(90, 134, 222), eclat=(200, 220, 255))
    with Groupe("Armes") as g:
        rev = ic.revolver("Revolver", m_acier, m_acier2, m_poi, m_det, m_som)
        m_plaq = mat("Plaquette", (92, 206, 250), ombre=(30, 120, 200), clair=(160, 232, 255), eclat=(230, 250, 255))
        cap = capsule((-0.6, -0.45), R(-123), 0.4, 0.165)
        plaq = prisme("Revolver_plaquette", cap, 0.16, 0.25, m_plaq, biseau=0.04)
        plaq.parent = rev
        bpy.data.objects["Revolver_medaillon"].location.z = 0.27
        rev.location = (-0.2, -0.2, 0.0)
        rev.rotation_euler = (0, 0, R(16))
        cou = couteau("Couteau", m_lame, m_fil, m_acier2, m_manche)
        cou.location = (0.13, 0.05, -0.5)
        cou.rotation_euler = (0, 0, R(130))
    debout(g.piv)
    terminer(nom, camera_menu((0, 0, 0)))

# ----------------------------------------------------------------------------------------------------------------
# CRATES : caisse de skins dorée, couvercle entrouvert, lumière qui jaillit
# ----------------------------------------------------------------------------------------------------------------
def icone_caisses(nom):
    l, p, h = 2.4, 1.8, 1.4
    racine = Groupe("Caisse").__enter__()
    m_or = mat("Or", (255, 198, 50), ombre=(222, 118, 22), clair=(255, 230, 122), eclat=(255, 250, 214), degrade=0.10)
    m_cadre = mat("Cadre", (240, 146, 32), ombre=(172, 74, 14), clair=(255, 188, 86), eclat=(255, 232, 176), degrade=0.08)
    m_lum = mat("Lumiere", (255, 250, 214), ombre=(255, 240, 170), clair=(255, 254, 236), eclat=(255, 255, 255),
                degrade=0.0, trait=False)
    m_gem = mat("Gemme", (80, 214, 255), ombre=(20, 118, 210), clair=(170, 240, 255), eclat=(255, 255, 255))
    boite("Corps", l - 0.08, p - 0.08, h - 0.1, m_or, biseau=0.06, loc=(0, 0, h / 2))
    t = 0.38
    for sx in (-1, 1):
        for sy in (-1, 1):
            boite("Coin%d%d" % (sx, sy), t, t, h + 0.02, m_cadre, biseau=0.09, loc=(sx * (l / 2 - t / 2 + 0.09), sy * (p / 2 - t / 2 + 0.09), h / 2))
    boite("Socle", l + 0.08, p + 0.08, 0.26, m_cadre, biseau=0.08, loc=(0, 0, 0.13))
    boite("Rebord", l + 0.08, p + 0.08, 0.22, m_cadre, biseau=0.08, loc=(0, 0, h - 0.11))
    boite("Lumiere", l - 0.36, p - 0.36, 0.08, m_lum, biseau=0.0, loc=(0, 0, h))
    # couvercle articulé sur l'arête arrière, ouvert de 24°
    hl = 0.56
    with Groupe("Couvercle") as g:
        boite("CouvBord", l + 0.12, p + 0.12, 0.24, m_cadre, biseau=0.08, loc=(0, -(p + 0.12) / 2, 0.12))
        boite("CouvHaut", l - 0.06, p - 0.06, hl - 0.2, m_or, biseau=0.09, loc=(0, -(p + 0.12) / 2, 0.24 + (hl - 0.24) / 2 - 0.02))
    g.piv.location = (0, p / 2 + 0.06, h + 0.02)
    g.piv.rotation_euler = (R(-19), 0, 0)
    # plaque + gemme sur la face avant
    with Groupe("Embleme") as g2:
        cylindre("Plaque", 0.42, 0.14, m_cadre, n=48, biseau=0.05, loc=(0, 0, 0.07))
        ic.gemme("Gemme", 0.3, 0.12, m_gem, n=8, haut=0.12)
    debout(g2.piv, lacet=0, recul=0, loc=(0, -p / 2 + 0.02, h * 0.5))
    racine.__exit__(None, None, None)
    orienter(racine.piv)
    cam = camera_menu((0, 0, 1.0))
    def effets(cam):
        cx, cy = ic.projeter(cam, monde(racine.piv, (0, -0.1, h + 0.25)))
        fx, fy = ic.projeter(cam, monde(racine.piv, (0, -0.15, h + 0.06)))
        return ([lambda c: rayons_haut(c, cx, cy, 330, (255, 246, 196), n=7, force=0.95, largeur=0.46, ouverture=66),
                 lambda c: ic.lueur(c, cx, cy, 240, (255, 222, 110), 0.7, 1.4)],
                [lambda c: ic.lueur(c, fx, fy, 105, (255, 255, 244), 0.75, 1.7),
                 lambda c: ic.etincelle(c, fx + 150, fy - 80, 24)])
    terminer(nom, cam, avant_finir=effets)

# ----------------------------------------------------------------------------------------------------------------
# REWARDS : le cadeau de la famille (cadeau.png) en rouge à ruban doré + une étoile dorée appuyée devant
# ----------------------------------------------------------------------------------------------------------------
def icone_connexion(nom):
    racine = Groupe("Tout").__enter__()
    ic.cadeau("Cadeau", ((240, 52, 74), (150, 18, 48), (255, 118, 130), (255, 216, 224)),
              (OR, OR_OMBRE, OR_CLAIR, OR_ECLAT), l=1.8, h=1.35, gros=True)
    m_et = mat("Etoile", (255, 214, 60), ombre=(224, 124, 20), clair=(255, 236, 140), eclat=(255, 252, 222))
    with Groupe("Etoile") as g:
        ic.etoile_facettes("EtoileF", 5, 0.66, 0.33, 0.0, 0.16, 0.18, m_et)
    g.piv.rotation_euler = (R(90 - 14), R(-12), R(14))
    g.piv.location = (1.05, -1.15, 0.64)
    racine.__exit__(None, None, None)
    orienter(racine.piv)
    terminer(nom, camera_menu((0, 0, 1.0)))

# ----------------------------------------------------------------------------------------------------------------
# BATTLE PASS : badge de saison doré (médaillon hexagonal du passe) à étoile violette + rubans violets
# ----------------------------------------------------------------------------------------------------------------
def icone_passe(nom):
    m_cadre = mat("Cadre", OR, ombre=OR_OMBRE, clair=OR_CLAIR, eclat=OR_ECLAT)
    m_champ = mat("Champ", (255, 212, 84), ombre=(232, 146, 30), degrade=0.22)
    m_et = mat("Etoile", (160, 84, 246), ombre=(84, 30, 170), clair=(200, 150, 255), eclat=(244, 232, 255), degrade=0.05)
    m_rub = mat("Ruban", (166, 92, 248), ombre=(94, 38, 176), degrade=0.12)
    m_rub2 = mat("Ruban2", (140, 70, 226), ombre=(84, 30, 160), degrade=0.12)
    m_riv = mat("Rivet", OR_CLAIR, ombre=OR_OMBRE, eclat=(255, 255, 255))
    cy = 0.32
    with Groupe("Badge") as g:
        prisme("Champ", [(x, y + cy) for x, y in ic.hexagone(1.2)], 0, 0.22, m_champ, biseau=0.0)
        objet("Cadre", ic.bm_anneau(ic.ccw([(x, y + cy) for x, y in ic.hexagone(1.32)]),
                                     ic.ccw([(x, y + cy) for x, y in ic.hexagone(1.04)]), 0, 0.38), m_cadre, biseau=0.05, seg=3)
        for o in ic.etoile_facettes("Etoile", 5, 0.8, 0.36, 0.22, 0.36, 0.24, m_et):
            o.location.y += cy
        for i, (x, y) in enumerate(ic.hexagone(1.18)):
            sphere("Rivet%d" % i, 0.075, m_riv, loc=(x, y + cy, 0.4), echelle=(1, 1, 0.6))
        prisme("RubanG", ic.ruban_queue(-0.42, cy - 0.7, R(-17), 1.5, 0.62), -0.4, -0.22, m_rub, biseau=0.03)
        prisme("RubanD", ic.ruban_queue(0.42, cy - 0.7, R(17), 1.5, 0.62), -0.36, -0.18, m_rub2, biseau=0.03)
    debout(g.piv)
    cam = camera_menu((0, 0, 0))
    terminer(nom, cam, dessus=[lambda c: ic.etincelle(c, 410, 86, 24)])

# ----------------------------------------------------------------------------------------------------------------
# RANKED : l'écusson des rangs (famille rang_*) violet, bord et étoile de shérif dorés, couronne du classement
# ----------------------------------------------------------------------------------------------------------------
def icone_classe(nom):
    m_bord = mat("Bord", OR, ombre=OR_OMBRE, clair=OR_CLAIR, eclat=OR_ECLAT, degrade=0.10)
    m_or2 = mat("Or2", (246, 176, 36), ombre=(196, 96, 18), clair=OR_CLAIR, eclat=OR_ECLAT)
    m_champ = mat("Champ", (128, 54, 222), ombre=(72, 22, 150), degrade=0.24)
    m_et = mat("Etoile", OR, ombre=OR_OMBRE, clair=melange(OR, (255, 255, 255), 0.3), eclat=melange(OR, (255, 255, 255), 0.8), degrade=0.06)
    m_gem = mat("GemmeR", (255, 60, 100), ombre=(150, 10, 50), eclat=(255, 235, 240))
    with Groupe("Ecusson") as g:
        ext = ic.profil_ecusson()
        intr = ic.decaler(ext, -0.17)
        prisme("Champ", ic.decaler(ext, -0.06), 0, 0.22, m_champ, biseau=0.0)
        objet("Bord", ic.bm_anneau(ic.ccw(ext), intr, 0, 0.36), m_bord, biseau=0.045, seg=3)
        ic.etoile_facettes("Etoile", 6, 0.66, 0.37, 0.22, 0.34, 0.18, m_et, boules=0.11)
        ic.couronne3d("Couronne", 0.7, 1.64, 0.3, m_bord, m_bandeau=m_or2, m_gemme=m_gem)
    debout(g.piv)
    terminer(nom, camera_menu((0, 0, 0)), dessus=[lambda c: ic.etincelle(c, 418, 120, 22)])

# ----------------------------------------------------------------------------------------------------------------
# SHOP : petite échoppe, comptoir vert, store rayé vert / blanc à festons, pièces du jeu sur le comptoir
# ----------------------------------------------------------------------------------------------------------------
VERT = ((78, 198, 104), (26, 124, 64), (146, 236, 160), (230, 255, 236))

def icone_boutique(nom):
    cam = camera_menu((0, 0, 1.5))
    racine = Groupe("Tout").__enter__()
    m_v = mat("Vert", VERT[0], ombre=VERT[1], clair=VERT[2], eclat=VERT[3])
    m_v2 = mat("Vert2", (58, 170, 86), ombre=(20, 104, 54), clair=(118, 214, 140), eclat=VERT[3])
    m_b = mat("Blanc", (250, 248, 238), ombre=(186, 200, 196), clair=(255, 255, 255), eclat=(255, 255, 255))
    m_bois = mat("Bois", ic.BOIS[0], ombre=ic.BOIS[1], clair=ic.BOIS[2])
    m_plateau = mat("Plateau", ic.BOIS_CLAIR[0], ombre=ic.BOIS_CLAIR[1], clair=ic.BOIS_CLAIR[2])
    m_mur = mat("Mur", (255, 236, 198), ombre=(214, 176, 130), clair=(255, 246, 222), degrade=0.06)
    l, p, h = 2.6, 1.3, 1.1
    boite("Comptoir", l, p, h, m_v, biseau=0.06, loc=(0, 0, h / 2))
    boite("Panneau", l - 0.56, 0.08, h - 0.46, m_v2, biseau=0.03, loc=(0, -p / 2 - 0.02, h / 2 + 0.02))
    boite("Plateau", l + 0.22, p + 0.22, 0.18, m_plateau, biseau=0.05, loc=(0, 0, h + 0.09))
    zt = h + 0.18
    H = 1.4
    boite("Mur", l - 0.04, 0.18, H, m_mur, biseau=0.04, loc=(0, p / 2 - 0.12, zt + H / 2))
    m_mur2 = mat("Mur2", (240, 214, 170), ombre=(196, 156, 110), clair=(255, 236, 200), degrade=0.06)
    for sx in (-1, 1):
        boite("Flanc%d" % sx, 0.12, p - 0.3, H * 0.62, m_mur2, biseau=0.03, loc=(sx * (l / 2 - 0.1), 0.02, zt + H * 0.31))
    for sx in (-1, 1):
        boite("Poteau%d" % sx, 0.22, 0.22, H + 0.1, m_bois, biseau=0.05, loc=(sx * (l / 2 - 0.08), -p / 2 + 0.14, zt + H / 2))
    # le store : rayures inclinées (de l'arrière haut vers l'avant bas) + festons en demi-disques
    n = 6
    L = l + 0.5
    w = L / n
    y_ar, z_ar = p / 2 + 0.05, zt + H + 0.45
    y_av, z_av = -p / 2 - 0.5, zt + H - 0.02
    pente = math.atan2(z_ar - z_av, y_ar - y_av)
    lg = math.hypot(z_ar - z_av, y_ar - y_av)
    for i in range(n):
        x = -L / 2 + w * (i + 0.5)
        m = m_v if i % 2 == 0 else m_b
        boite("Rayure%d" % i, w, lg, 0.16, m, biseau=0.04, loc=(x, (y_ar + y_av) / 2, (z_ar + z_av) / 2), rot=(pente, 0, 0))
        demi = [((w / 2) * math.cos(math.pi * k / 16), -(w / 2) * 0.9 * math.sin(math.pi * k / 16)) for k in range(17)]
        o = prisme("Feston%d" % i, demi, -0.08, 0.08, m, biseau=0.035)
        o.rotation_euler = (R(90), 0, 0)
        o.location = (x, y_av + 0.02, z_av - 0.04)
    # les pièces du jeu sur le comptoir
    ic.pile_pieces("Pile", 0.62, -0.05, zt, 4, 51, r=0.36, ep=0.11)
    q = (-0.45, -0.12, zt + 0.36)
    ic.piece_debout("Debout", q, vers_cam_local(cam, q, lacet=-10, tangage=10), r=0.36, ep=0.11)
    racine.__exit__(None, None, None)
    orienter(racine.piv)
    terminer(nom, cam)

# ----------------------------------------------------------------------------------------------------------------
# LEADERBOARDS : trophée doré sur un podium bleu à 3 marches (sans chiffres)
# ----------------------------------------------------------------------------------------------------------------
def icone_classements(nom):
    m_p1 = mat("Podium1", (66, 136, 255), ombre=(30, 66, 192), clair=(128, 180, 255), eclat=(214, 232, 255))
    m_p2 = mat("Podium2", (52, 112, 236), ombre=(24, 52, 168), clair=(108, 160, 250), eclat=(210, 228, 255))
    s_or = {"O0": 0.6, "O1": 0.65}
    m_or = mat("Or", OR, ombre=OR_OMBRE, clair=OR_CLAIR, eclat=OR_ECLAT, seuils=s_or)
    m_or2 = mat("Or2", (246, 172, 34), ombre=(192, 92, 16), clair=OR_CLAIR, eclat=OR_ECLAT, seuils=s_or)
    m_int = mat("Interieur", (232, 146, 30), ombre=(196, 104, 18), clair=(246, 172, 50), degrade=0.0)
    racine = Groupe("Tout").__enter__()
    hp = 0.95
    boite("Marche1", 1.2, 1.2, hp, m_p1, biseau=0.08, loc=(0, 0, hp / 2))
    boite("Marche2", 1.05, 1.2, hp * 0.68, m_p2, biseau=0.08, loc=(-1.12, 0, hp * 0.34))
    boite("Marche3", 1.05, 1.2, hp * 0.44, m_p2, biseau=0.08, loc=(1.12, 0, hp * 0.22))
    S = 1.3
    z = hp
    def P(pts):
        return [(r * S, zz * S) for r, zz in pts]
    cylindre("Socle", 0.5 * S, 0.22 * S, m_or2, n=48, biseau=0.05, loc=(0, 0, z + 0.11 * S))
    tour("Pied", P([(0, 0.2), (0.32, 0.22), (0.15, 0.34), (0.12, 0.5), (0.22, 0.58), (0.22, 0.64), (0.12, 0.72), (0.0, 0.72)]),
         m_or, n=48, loc=(0, 0, z))
    tour("Coupe", P([(0, 0.68), (0.2, 0.7), (0.44, 0.82), (0.6, 1.04), (0.66, 1.32), (0.66, 1.56), (0.0, 1.56)]),
         m_or, n=64, loc=(0, 0, z), angle=60)
    cylindre("Ouverture", 0.58 * S, 0.03 * S, m_int, n=64, biseau=0.0, loc=(0, 0, z + 1.56 * S))
    tore("Levre", 0.63 * S, 0.065 * S, m_or, n=64, loc=(0, 0, z + 1.56 * S))
    for s in (-1, 1):
        tore("Anse%d" % s, 0.26 * S, 0.075 * S, m_or2, n=48, loc=(s * 0.68 * S, 0, z + 1.17 * S), rot=(R(90), 0, 0),
             echelle=(0.9, 1.15, 1))
    racine.__exit__(None, None, None)
    orienter(racine.piv)
    terminer(nom, camera_menu((0, 0, 1.2)))

# ----------------------------------------------------------------------------------------------------------------
# SETTINGS : gros engrenage gris-bleu (moyeu creux) + petit engrenage derrière
# ----------------------------------------------------------------------------------------------------------------
def profil_engrenage(n, re, ri, tete=0.36, pied=0.6, par_dent=48, a0=math.pi / 2):
    """Engrenage en r(angle) : dent pleine sur 'tete' de la période, pied sur 'pied', raccords en smoothstep (dents
    arrondies, aucun angle vif : seuls les bords des faces avant/arrière sont biseautés)."""
    pts = []
    N = n * par_dent
    for i in range(N):
        a = a0 + 2 * math.pi * i / N
        u = ((i / par_dent) + 0.5) % 1.0 - 0.5          # -0.5..0.5, 0 = milieu de la dent
        x = (pied / 2 - abs(u)) / ((pied - tete) / 2)
        x = min(1.0, max(0.0, x))
        sm = x * x * (3 - 2 * x)
        r = ri + (re - ri) * sm
        pts.append((r * math.cos(a), r * math.sin(a)))
    return pts

def icone_reglages(nom):
    m_g = mat("Engrenage", (180, 198, 224), ombre=(96, 114, 152), clair=(216, 228, 244), eclat=(250, 252, 255))
    m_g2 = mat("Engrenage2", (146, 166, 200), ombre=(78, 94, 134), clair=(188, 204, 230), eclat=(244, 248, 255))
    m_moyeu = mat("Moyeu", (98, 150, 236), ombre=(44, 82, 176), clair=(150, 190, 250), eclat=(226, 238, 255))
    m_trou = mat("Trou", (40, 50, 78), ombre=(26, 32, 52), degrade=0.0)
    with Groupe("Engrenages") as g:
        prisme("Grand", profil_engrenage(8, 1.0, 0.76), 0, 0.4, m_g, biseau=0.06, seg=3, angle=40)
        objet("Moyeu", ic.bm_anneau(ic.cercle(0.46, 64), ic.cercle(0.27, 64), 0.36, 0.54), m_moyeu, biseau=0.04)
        cylindre("Trou", 0.29, 0.06, m_trou, n=48, biseau=0.0, loc=(0, 0, 0.41))
        petit = prisme("Petit", profil_engrenage(7, 0.6, 0.44, a0=math.pi / 2 + 0.2), -0.36, 0.0, m_g2, biseau=0.05, seg=3, angle=40)
        petit.location = (1.0, 0.9, -0.12)
        o = objet("PetitMoyeu", ic.bm_anneau(ic.cercle(0.24, 48), ic.cercle(0.12, 48), 0.0, 0.1), m_g2, biseau=0.03)
        o.location = (1.0, 0.9, -0.12)
        o = cylindre("PetitTrou", 0.13, 0.04, m_trou, n=32, biseau=0.0, loc=(1.0, 0.9, -0.1))
    debout(g.piv)
    terminer(nom, camera_menu((0, 0, 0)))

# ----------------------------------------------------------------------------------------------------------------
# Registre (ordre de la rangée du HUD)
# ----------------------------------------------------------------------------------------------------------------
ICONES = {
    "menu_inventaire": icone_inventaire,
    "menu_caisses": icone_caisses,
    "menu_connexion": icone_connexion,
    "menu_passe": icone_passe,
    "menu_classe": icone_classe,
    "menu_boutique": icone_boutique,
    "menu_classements": icone_classements,
    "menu_reglages": icone_reglages,
}
ETIQUETTES = ["INVENTORY", "CRATES", "REWARDS", "BATTLE PASS", "RANKED", "SHOP", "LEADERBOARDS", "SETTINGS"]

# ----------------------------------------------------------------------------------------------------------------
# Planche (pour juger seulement) : grand + 64 px + 48 px sur fond sombre et clair, puis la rangée façon HUD
# ----------------------------------------------------------------------------------------------------------------
def matrice_reduction(n_in, n_out):
    M = np.zeros((n_out, n_in), np.float32)
    k = n_in / n_out
    for i in range(n_out):
        a, b = i * k, (i + 1) * k
        for j in range(int(a), int(math.ceil(b - 1e-9))):
            w = min(b, j + 1) - max(a, j)
            if w > 0:
                M[i, j] = w
        M[i] /= M[i].sum()
    return M

def redim(rgb, a, taille):
    """Réduction par moyenne de zones (couleurs pondérées par l'opacité). rgb 0-255, a 0-1."""
    M = matrice_reduction(rgb.shape[0], taille)
    pm = rgb * a[..., None]
    pm = np.einsum("ij,jkc->ikc", M, pm)
    pm = np.einsum("ij,kjc->kic", M, pm)
    a2 = M @ a @ M.T
    return pm, a2          # pm = couleur prémultipliée

def coller(P, pm, a2, x, y):
    h, w = a2.shape
    zone = P[y:y + h, x:x + w]
    zone[:] = pm + zone * (1 - a2[..., None])

def rendre_etiquettes(textes, largeur, haut_ligne=26, taille=15.0, contour=2.0):
    """Les noms en blanc gras (police ronde Windows), contour ENCRE : une image (h, largeur) par nom, en 1x."""
    ic.scene_neuve()
    police = None
    for f in ("Rubik-Bold.ttf", "arialbd.ttf"):
        chemin = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", f)
        if os.path.exists(chemin):
            police = bpy.data.fonts.load(chemin, check_existing=True)
            break
    m = bpy.data.materials.new("Texte")
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (1, 1, 1, 1)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs[0])
    n = len(textes)
    for i, t in enumerate(textes):
        cu = bpy.data.curves.new("Etiq%d" % i, "FONT")
        cu.body = t
        if police:
            cu.font = police
        cu.align_x = 'CENTER'
        cu.align_y = 'CENTER'
        cu.size = taille
        o = bpy.data.objects.new("Etiq%d" % i, cu)
        ic.sc.collection.objects.link(o)
        o.data.materials.append(m)
        o.location = (0, -(i + 0.5) * haut_ligne, 0)
    bpy.context.view_layer.update()
    for i in range(n):
        o = bpy.data.objects["Etiq%d" % i]
        if o.dimensions.x > largeur - 2 * contour - 4:
            k = (largeur - 2 * contour - 4) / o.dimensions.x
            o.scale = (k, k, 1)
    cd = bpy.data.cameras.new("CamTexte")
    cd.type = 'ORTHO'
    cd.sensor_fit = 'HORIZONTAL'
    cd.ortho_scale = largeur
    cam = bpy.data.objects.new("CamTexte", cd)
    ic.sc.collection.objects.link(cam)
    cam.location = (0, -n * haut_ligne / 2, 50)
    ic.sc.camera = cam
    rx, ry, spp, fw = ic.sc.render.resolution_x, ic.sc.render.resolution_y, ic.sc.cycles.samples, ic.sc.cycles.filter_width
    ic.sc.render.resolution_x = largeur * 2
    ic.sc.render.resolution_y = n * haut_ligne * 2
    ic.sc.cycles.samples = 16
    ic.sc.cycles.filter_width = 1.5
    chemin = os.path.join(ic.TRAVAIL, "etiquettes.png")
    ic.sc.render.filepath = chemin
    bpy.ops.render.render(write_still=True)
    ic.sc.render.resolution_x, ic.sc.render.resolution_y = rx, ry
    ic.sc.cycles.samples, ic.sc.cycles.filter_width = spp, fw
    T = ic.lire_png(chemin)
    a = T[..., 3]
    Rr = contour * 2
    oa = np.clip(Rr + 0.5 - ic.distance(a > 0.5, Rr + 1), 0, 1)
    rgb, aa = ic.sur(np.full(a.shape + (3,), 255.0, np.float32), a,
                     np.broadcast_to(np.array(ic.ENCRE, np.float32), a.shape + (3,)), oa)
    H2, W2 = a.shape
    pm = (rgb * aa[..., None]).reshape(H2 // 2, 2, W2 // 2, 2, 3).mean(axis=(1, 3))
    a1 = aa.reshape(H2 // 2, 2, W2 // 2, 2).mean(axis=(1, 3))
    return [(pm[i * haut_ligne:(i + 1) * haut_ligne], a1[i * haut_ligne:(i + 1) * haut_ligne]) for i in range(n)]

def planche(noms):
    icones = []
    for n in noms:
        im = ic.lire_png(os.path.join(SORTIE, n + ".png"))
        icones.append((im[..., :3] * 255.0, im[..., 3]))
    N = len(icones)
    marge, cel = 24, 200
    W = marge * 2 + cel * N
    bandes = []
    # 1-2 : fond sombre puis fond clair : en grand (192) + 64 px + 48 px
    for fond, carte in (((22, 24, 32), (40, 42, 56)), ((226, 230, 238), (246, 247, 250))):
        B = np.zeros((300, W, 3), np.float32)
        B[:] = fond
        for i, (rgb, a) in enumerate(icones):
            x0 = marge + i * cel
            B[8:292, x0 + 4:x0 + cel - 4] = carte
            pm, a2 = redim(rgb, a, 192)
            coller(B, pm, a2, x0 + 4, 12)
            pm, a2 = redim(rgb, a, 64)
            coller(B, pm, a2, x0 + 30, 214)
            pm, a2 = redim(rgb, a, 48)
            coller(B, pm, a2, x0 + 116, 222)
        bandes.append(B)
    # 3 : la rangée façon HUD (fond de lobby bleuté, barre sombre, icônes 64 px, noms dessous) en 1x et loupe 2x
    pas, ic_t, hl = 96, 64, 26
    etiq = rendre_etiquettes(ETIQUETTES[:N] if N == len(ETIQUETTES) else [n.replace("menu_", "").upper() for n in noms], pas, hl)
    rw, rh = pas * N + 24, ic_t + hl + 20
    rangee = np.zeros((rh, rw, 3), np.float32)
    t = np.linspace(0, 1, rh)[:, None, None]
    rangee[:] = np.array((112, 138, 186), np.float32) * (1 - t) + np.array((64, 78, 116), np.float32) * t
    barre = np.zeros((rh, rw), np.float32)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    rr = 14.0
    qx = np.clip(xx, 6 + rr, rw - 6 - rr)
    qy = np.clip(yy, 30 + rr, rh - 4 - rr)
    barre = np.clip(rr + 0.5 - np.hypot(xx - qx, yy - qy), 0, 1) * 0.62
    rangee = rangee * (1 - barre[..., None]) + np.array((16, 18, 26), np.float32) * barre[..., None]
    for i, (rgb, a) in enumerate(icones):
        x0 = 12 + i * pas
        pm, a2 = redim(rgb, a, ic_t)
        coller(rangee, pm, a2, x0 + (pas - ic_t) // 2, 6)
        pm, a2 = etiq[i]
        coller(rangee, pm, a2, x0, 6 + ic_t + 4)
    B3 = np.zeros((rh * 3 + 60, W, 3), np.float32)
    B3[:] = (22, 24, 32)
    B3[16:16 + rh, (W - rw) // 2:(W - rw) // 2 + rw] = rangee
    loupe = np.repeat(np.repeat(rangee, 2, axis=0), 2, axis=1)
    lw = min(loupe.shape[1], W)
    B3[40 + rh:40 + rh * 3, (W - lw) // 2:(W - lw) // 2 + lw] = loupe[:, :lw]
    P = np.concatenate([np.full((marge // 2, W, 3), 22, np.float32)] + bandes + [B3], axis=0)
    ic.ecrire_png(os.path.join(SORTIE, "planche_menu.png"), P)

def principal():
    ic.regler_rendu()
    ic.texture_face_piece()
    noms = CHOIX or list(ICONES.keys())
    for n in noms:
        t0 = time.time()
        ic.scene_neuve()
        ic._cache_piece.clear()
        ICONES[n](n)
        print("ICONE", n, "%.1f s" % (time.time() - t0))
    planche([n for n in ICONES.keys() if os.path.exists(os.path.join(SORTIE, n + ".png"))])
    print("PLANCHE OK")

if __name__ == "__main__":
    principal()
