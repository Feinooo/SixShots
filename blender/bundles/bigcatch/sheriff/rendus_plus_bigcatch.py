# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff BIG CATCH : les planches (appelées par rendre_sheriff_bigcatch.py) : mécanique, comparaison avec les voisins, icône."""
import os, math
import numpy as np
import bpy
from mathutils import Matrix, Vector
import rendre_sheriff_bigcatch as R
RK = R.RK
RAC = R.BL.replace("\\", "/") + "/"


def sous(a, texte, h=30):
    """une légende en bas à gauche (petites lettres blanches, sans police : 5 x 7)"""
    return a


def planche(nom, images, col, fondu=(0.16, 0.17, 0.20)):
    h, w = images[0].shape[:2]
    lig = math.ceil(len(images) / col)
    P = np.zeros((lig * (h + 8) + 8, col * (w + 8) + 8, 3), np.float32)
    P[:] = fondu
    for i, a in enumerate(images):
        y, x = (i // col) * (h + 8) + 8, (i % col) * (w + 8) + 8
        P[y:y + h, x:x + w] = a[:h, :w]
    RK.ecrire(P, os.path.join(R.SORTIE, nom + ".png"))


def prise_de_vue(d, c, fov, w, h, pose, lum="studio", n=96):
    R.poser(Matrix.Identity(4), pose)
    R.lumiere(lum)
    cam = RK.camera(R.viser(d, c, 1.5), fov=fov)
    cam.data.clip_start = 0.01
    return R.fond(RK.tirer(cam, w, h, n=max(8, int(n * R.ECH))))


TOUT = ((0.90, -0.30, 0.26), (0, -73, -12), 9.4, 1000, 640)
GUEULE = ((0.80, -0.62, 0.20), (2, -182, 60), 4.4, 760, 640)
ARRIERE = ((0.55, 0.80, 0.34), (4, -40, 44), 8.4, 760, 640)
MIL = ((0.88, 0.40, 0.24), (6, -14, 40), 6.0, 760, 640)


def meca():
    V = [("repos", TOUT, dict(chien=24, nag=20)), ("tir", TOUT, dict(chien=0, detente=26, machoire=18, nag=0)), ("barillet_30", MIL, dict(chien=12, barillet=30)), ("ouvert", TOUT, dict(ouverture=80, machoire=18, nag=20)),
         ("machoire_0", GUEULE, dict(machoire=0)), ("machoire_18", GUEULE, dict(machoire=18)), ("nageoires_0", ARRIERE, dict(nag=0)), ("nageoires_20", ARRIERE, dict(nag=20)), ("nageoires_55", ARRIERE, dict(nag=55)),
         ("oeil_devant", GUEULE, dict(oeil=(8, 0))), ("oeil_derriere", GUEULE, dict(oeil=(-8, 0))), ("chien_detente", MIL, dict(chien=0, detente=26))]
    L = []
    for nom, (d, c, f, w, h), p in V:
        a = prise_de_vue(d, c, f, w, h, p)
        RK.ecrire(a, os.path.join(R.SORTIE, "meca_%s.png" % nom))
        if w != 760:                                      # la vue entière tient dans la case
            k = (np.arange(760) * w / 760).astype(int)
            b = a[(np.arange(486) * w / 760).astype(int)][:, k]
            a = np.concatenate([np.repeat(b[:1], 77, 0), b, np.repeat(b[-1:], 77, 0)])
        L.append(a)
    planche("meca_planche", L, 4)


VOISINS = [("Wyrmfire", "wyrmfire/sheriff/Sheriff_Wyrmfire.fbx", "wyrmfire/sheriff/Wyrmfire"), ("Kraken", "skins_epic_v2/Kraken/Sheriff_Kraken.fbx", "skins_epic_v2/Kraken/Kraken"),
           ("Pirate", "pirate/sheriff/Sheriff_Pirate.fbx", "pirate/sheriff/Pirate"), ("Mosquito", "moustique/sheriff/Sheriff_Mosquito.fbx", "moustique/sheriff/Mosquito"),
           ("Dawnlotus", "dawnlotus/sheriff/Sheriff_Dawnlotus.fbx", "dawnlotus/sheriff/Dawnlotus")]


def comparaison():
    """ligne 1 : la vue du jeu, à la vraie taille x2 ; ligne 2 : silhouette noire de la vue du jeu ; ligne 3 : profil. Même caméra, même lumière."""
    cad = (600, 330, 920, 590)
    c_jeu = lambda: RK.camera(Matrix.Rotation(math.pi / 2, 4, "X"), 80)
    L1, L2, L3 = [], [], []

    def jeu():
        R.lumiere("soleil")
        a = RK.tirer(c_jeu(), 1280, 720, cad, 2, max(8, int(64 * R.ECH)))
        t = a[..., 3]
        im = np.zeros(a.shape[:2] + (3,), np.float32) + np.array((0.66, 0.72, 0.78), np.float32)
        im = im * (1 - t[..., None]) + a[..., :3] * t[..., None]
        trait = np.maximum(RK.dilater(t, 2.2) - t, 0)
        L1.append(im * (1 - trait[..., None]))
        L2.append(np.repeat((0.93 * (1 - t))[..., None], 3, 2).astype(np.float32))

    def profil(k):
        R.lumiere("studio")
        cam = RK.camera(R.viser((1.0, -0.02, 0.06), (0, -74, -6), 1.5), fov=13.2)
        cam.data.clip_start = 0.01
        L3.append(R.fond(RK.tirer(cam, 640, 520, n=max(8, int(64 * R.ECH)))))
    R.poser(RK.C_CAM @ R.HANCHE @ R.OUTIL, {})
    jeu()
    R.poser(Matrix.Identity(4), {})
    profil(1)
    R.montrer(False, False)
    for nom, f, pref in VOISINS:
        if not os.path.exists(RAC + f):
            continue
        objs = RK.importer(RAC + f)
        bpy.context.view_layer.update()
        rep = {o.name.split("_")[1].split(".")[0]: sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8 for o in objs if o.name.startswith("Marqueur_")}
        m = R.matiere_cartes(RAC + pref, nom) if os.path.exists(RAC + pref + "_Couleur.png") else None
        base = {}
        for o in objs:
            o.hide_render = o.name.startswith("Marqueur") or "Lueur" in o.name or "Halo" in o.name
            base[o] = o.matrix_world.copy()
            if m and not o.hide_render:
                o.data.materials.clear()
                o.data.materials.append(m)
                for p in o.data.polygons:
                    p.material_index = 0
        pr, bo = rep["Prise"], rep["Bout"]
        k = 2.3 / (pr.y - bo.y)
        out = Matrix(((-k, 0, 0, 0), (0, 0, k, 0), (0, k, 0, 0), (0, 0, 0, 1))) @ Matrix.Translation(-pr)
        for o in objs:
            o.matrix_world = RK.C_CAM @ R.HANCHE @ out @ base[o]
        jeu()
        e = 0.263 / (pr.y - bo.y)
        for o in objs:
            o.matrix_world = Matrix.Translation((0, 0.028, -0.014)) @ Matrix.Scale(e, 4) @ Matrix.Translation(-pr) @ base[o]
        profil(1)
        for o in objs:
            bpy.data.objects.remove(o, do_unlink=True)
    R.montrer()
    planche("comparaison", L1 + L2 + L3, len(L1))


def icone(f=None, taille=1024, pose=None):
    """1024 x 1024 sans fond : l'arme vue de la gauche, la bouche en bas à gauche, la crosse en bas à droite, comme les autres icônes de Sheriffs"""
    R.poser(Matrix.Identity(4), pose or dict(chien=24, nag=20))
    R.lumiere("vitrine")
    cam = RK.camera(R.viser((1.0, -0.20, 0.16), (0, -74, -10), 1.5, -15), fov=15.5)
    cam.data.clip_start = 0.01
    a = RK.tirer(cam, 1700, 1700, n=max(8, int(160 * R.ECH)))
    y, x = np.nonzero(a[..., 3] > 0.02)
    w = int(max(np.ptp(x), np.ptp(y)) * 1.05)
    x0, y0 = int((x.min() + x.max()) / 2 - w / 2), int((y.min() + y.max()) / 2 - w / 2)
    q = np.zeros((w, w, 4), np.float32)
    im = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
    ys, xs = slice(max(y0, 0), min(y0 + w, a.shape[0])), slice(max(x0, 0), min(x0 + w, a.shape[1]))
    q[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0] = im[ys, xs]
    c, al = RK.reduire(q[..., :3], taille), RK.reduire(np.repeat(q[..., 3:], 3, 2), taille)[..., :1]
    c = np.where(al > 1e-3, c / np.maximum(al, 1e-3), 0)
    im = bpy.data.images.new("icone", taille, taille, alpha=True)
    im.colorspace_settings.name = "Non-Color"
    im.alpha_mode = "STRAIGHT"
    im.pixels.foreach_set(np.clip(np.dstack([c, al]), 0, 1)[::-1].astype(np.float32).ravel())
    im.filepath_raw = f or os.path.join(R.ICI if os.path.basename(R.SORTIE) == "rendus" else R.SORTIE, "BigCatch_Icone.png")
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)


VUES = {"meca": meca, "comparaison": comparaison, "icone": icone}
