# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff ANDROMEDA : LES RENDUS.
  bash .../lancer_blender.sh C:/.../rendre_andromeda_sheriff.py -- [volumes] [fbx] [vite] [dossier=<sortie>] [ech=<échantillons>] [vues=a,b,c] [prefixe=Andromeda_Pulsar cartes=<dossier>]
  volumes : couleurs unies (étape 1) ; fbx : on relit le FBX livré ; vite : EEVEE, 960 x 540.
Caméra et lumière du jeu : skins_basiques/commun_basique.py (rendu_jeu). Vitrine : le studio de la skill blender-armes.
"""
import bpy, os, sys, math, time
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Matrix, Vector
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import build_andromeda_sheriff as B
import formes_andromeda as F
BL = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = lambda k, d: next((a[len(k) + 1:] for a in ARGS if a.startswith(k + "=")), d)
VOLUMES, RELIRE, VITE = "volumes" in ARGS, "fbx" in ARGS, "vite" in ARGS
SORTIE = opt("dossier", os.path.join(ICI, "rendus"))
ECH = int(opt("ech", "0"))
PREFIXE, CARTES = opt("prefixe", "Andromeda"), opt("cartes", ICI)

P = os.path.join(BL, "skins_basiques", "commun_basique.py")
C = {"__name__": "commun_basique"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), C)


def eevee(n=32):
    s = bpy.context.scene
    for m in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            s.render.engine = m
            break
        except TypeError:
            pass
    try:
        s.eevee.taa_render_samples = min(n, 32)
    except Exception:
        pass


if VITE:
    C["cycles"] = lambda n=32, *a, **k: eevee(n)
# forces de la carte émissive par pièce (comme fiche.json)
LUEUR = {"Galaxie_G": 1.0, "Galaxie_D": 1.0, "Corps_Croissant": 0.9, "Corps_Carcasse": 0.7, "Corps_Crosse": 0.7, "Barillet": 0.8, "Planete": 0.5, "Corps_Canon": 0.7}


def charger():
    col = C["preparer"]("Andromeda")
    bpy.context.scene.render.film_transparent = False
    if RELIRE:
        av = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=B.FBX)
        objs = {}
        for o in [o for o in bpy.data.objects if o not in av]:
            C["lier"](o)
            objs[o.name.split(".")[0]] = o
            o["repos"] = [v for r in o.matrix_world for v in r]
            if o.name.startswith("Marqueur"):
                o.hide_render = True
                continue
            o.data.materials.clear()
            o.data.materials.append(B.matiere(dossier=CARTES, prefixe=PREFIXE))
        return objs
    B.geometrie(not VOLUMES)
    return B.objets(col, VOLUMES)


def repos(o):
    if "repos" not in o:
        return Matrix.Identity(4)
    v = list(o["repos"])
    return Matrix([v[i:i + 4] for i in (0, 4, 8, 12)])


def poser(objs, lueur=1.0, **k):
    for n, m in B.matrices(**k).items():
        objs[n].matrix_world = m @ repos(objs[n])
        objs[n]["lueur"] = LUEUR.get(n, 0.6) * lueur
        objs[n].update_tag()
    bpy.context.view_layer.update()


# ------------------------------------------------------------------ images
def lire(f):
    im = bpy.data.images.load(f, check_existing=False)
    im.colorspace_settings.name = "Non-Color"
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], 4)[::-1].copy()
    bpy.data.images.remove(im)
    return a


def ecrire(a, f, alpha=False):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    a = np.clip(a, 0, 1)
    h, w = a.shape[:2]
    if a.shape[2] == 3:
        a = np.dstack([a, np.ones((h, w), np.float32)])
    im = bpy.data.images.new("ecrit", w, h, alpha=alpha)
    im.colorspace_settings.name = "Non-Color"
    im.alpha_mode = "STRAIGHT"
    im.pixels.foreach_set(a[::-1].astype(np.float32).ravel())
    im.filepath_raw, im.file_format = f, "PNG"
    im.save()
    bpy.data.images.remove(im)
    print("IMAGE", f, flush=True)


def loupe(f, x0, y0, x1, y1, k):
    """recadrage agrandi k fois, pour l'auto-critique"""
    a = lire(f)[y0:y1, x0:x1]
    ecrire(np.repeat(np.repeat(a, k, 0), k, 1), f[:-4] + "_loupe.png")


def jeu(objs, nom, mode="hanche", lueur=1.0, n=64, pose=None, **kw):
    f = os.path.join(SORTIE, nom + ".png")
    poser(objs, lueur=lueur, **(pose or {}))                                 # commun_basique arme le chien lui-même (0,42 rad)
    C["rendu_jeu"](objs, f, mode=mode, echantillons=ECH or n, **kw)
    if "loupe" in ARGS:
        loupe(f, *((560, 330, 720, 490, 6) if mode == "ads" else (640, 350, 880, 570, 4)))


CLAIR = dict(ciel=(0.86, 0.93, 1.0), soleil=4.6)
SOMBRE = dict(ciel=(0.16, 0.18, 0.24), soleil=1.6)
PLANS = {   # direction de la caméra, objectif, cadre (part de la diagonale), point visé (m)
    "hero": ((1.0, -0.62, 0.34), 90, 1.0, None), "profil": ((1.0, 0.0, 0.05), 100, 1.0, None), "droite": ((-1.0, -0.42, 0.26), 90, 1.0, None),
    "dos": ((0.52, 0.86, 0.40), 100, 0.50, (0.004, 0.006, 0.048)), "detail": ((1.0, -0.30, 0.26), 135, 0.55, (0.006, -0.120, 0.030)), "derriere": ((0.0, 1.0, 0.16), 120, 0.42, (0.0, 0.0, 0.052)),
    "dessus": ((0.30, 0.22, 1.0), 100, 0.95, None), "face": ((0.55, -1.0, 0.16), 110, 0.46, (0.0, -0.200, 0.040)), "medaillon": ((1.0, 0.50, 0.22), 135, 0.30, (0.010, 0.022, 0.048)),
    "dessous": ((0.65, -0.35, -0.70), 110, 0.90, None), "fps": ((0.53, 0.94, 0.45), 100, 0.95, (0.0, -0.08, 0.040)), "gyro": ((1.0, 0.40, 0.25), 135, 0.26, (0.0, -0.112, 0.0327)),
    "crosse": ((0.9, 0.35, 0.05), 110, 0.52, (0.0, 0.045, -0.050)), "culots": ((0.75, 0.9, 0.35), 135, 0.26, (0.010, 0.006, 0.046)),
}


def vitrine(objs, plan, n=64, res=(1920, 1080), prefixe="vitrine", ambiance="studio", exposition=-1.3, sol=True, chien=24.0, transparent=False, nom=None, lueur=1.0, **k):
    G = {"__name__": "studio"}
    exec(compile(open(C["STUDIO"], encoding="utf-8").read(), C["STUDIO"], "exec"), G)
    poser(objs, lueur=lueur * 2 ** -exposition, chien=chien, **k)            # les étoiles gardent leur éclat malgré la pose sombre du studio
    arme = [o for b, o in objs.items() if not b.startswith("Marqueur")]
    centre, dim = G["studio"](cibles=[o.name for o in arme], ambiance=ambiance, exposition=exposition, sol=sol)
    d, l, c, v = PLANS[plan]
    G["PLANS"][plan] = dict(dir=d, lens=l, cadre=c)
    if v is not None:
        G["PLANS"][plan]["vise"] = tuple((Vector(v) - centre) / dim.length)
    if transparent:                                                         # le studio remet le fond opaque dans moteur() : on repasse derrière lui
        m = G["moteur"]
        G["moteur"] = lambda *a, **k: (m(*a, **k), setattr(bpy.context.scene.render, "film_transparent", True))
    if VITE:
        res = (960, 540)
    G["rendre"](SORTIE, plans=[plan], echantillons=ECH or n, prefixe=prefixe, resolution=res, **(dict(nom_moteur="EEVEE") if VITE else {}))
    bpy.context.scene.render.film_transparent = False
    G["demonter"]()
    if nom:
        os.replace(os.path.join(SORTIE, "%s_%s.png" % (prefixe, plan)), os.path.join(SORTIE, nom + ".png"))


def meca(objs):
    K = dict(n=48, res=(1280, 720), ambiance="doux", exposition=-1.1, prefixe="_m")
    vitrine(objs, "profil", nom="meca_repos_profil", **K)
    vitrine(objs, "profil", nom="meca_tir_profil", chien=0.0, detente=26, **K)
    vitrine(objs, "profil", nom="meca_barillet30_profil", barillet=30, **K)
    vitrine(objs, "hero", nom="meca_ouvert_hero", ouverture=80, **K)
    vitrine(objs, "fps", nom="meca_ouvert_arriere", ouverture=80, **K)


def planche_gyro(objs):
    """le gyroscope et la galaxie, six positions"""
    L = []
    for i in range(6):
        vitrine(objs, "gyro", n=32, res=(640, 480), prefixe="_tmp", ambiance="doux", exposition=-1.1, sol=False, anneau1=60 * i, anneau2=-60 * i, planete=60 * i, galaxie=60 * i)
        f = os.path.join(SORTIE, "_tmp_gyro.png")
        L.append(lire(f)[..., :3])
        os.remove(f)
    ecrire(np.concatenate([np.concatenate(L[:3], 1), np.concatenate(L[3:], 1)], 0), os.path.join(SORTIE, "meca_gyroscope_planche.png"))


if __name__ == "__main__":
    t0 = time.time()
    os.makedirs(SORTIE, exist_ok=True)
    VUES = opt("vues", "jeu,clair,sombre,ads,hero,profil,droite,dos,detail,meca,planche_gyro").split(",")
    O = charger()
    for v in VUES:
        t1 = time.time()
        if v == "jeu": jeu(O, "vue_jeu")
        elif v == "clair": jeu(O, "vue_jeu_clair", **CLAIR)
        elif v == "sombre": jeu(O, "vue_jeu_sombre", **SOMBRE)
        elif v == "ads": jeu(O, "vue_ads", mode="ads")
        elif v == "adstir": jeu(O, "vue_ads_tir", mode="ads", chien=0.0)
        elif v == "meca": meca(O)
        elif v == "planche_gyro": planche_gyro(O)
        elif v in PLANS:
            vitrine(O, v, sol=v not in ("droite", "dessous", "crosse"))
        print("  vue %s : %.0f s" % (v, time.time() - t1), flush=True)
    print("RENDUS : %.0f s" % (time.time() - t0))
