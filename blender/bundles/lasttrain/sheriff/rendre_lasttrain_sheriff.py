# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff LAST TRAIN : LES RENDUS.
  bash .../lancer_blender.sh C:/.../rendre_lasttrain_sheriff.py -- [volumes] [fbx] [dossier=<sortie>] [ech=<échantillons>] [vues=a,b,c]
  volumes : couleurs unies, sans texture (étape 1) ; fbx : on relit le FBX livré (sinon on reconstruit le modèle).
  vues : jeu, jeu5, clair, sombre, ads, ads5, hero, profil, droite, dos, detail, dessus, face, roues, dessous, meca, planche_roues, icone, paire ; rien = toutes celles de la livraison.
Caméra et lumière du jeu : skins_basiques/commun_basique.py (rendu_jeu). Vitrine : le studio de la skill blender-armes.
"""
import bpy, os, sys, math, time
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Matrix, Vector
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import build_lasttrain_sheriff as B
import formes_sheriff as F
BL = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = lambda k, d: next((a[len(k) + 1:] for a in ARGS if a.startswith(k + "=")), d)
VOLUMES, RELIRE = "volumes" in ARGS, "fbx" in ARGS
SORTIE = opt("dossier", os.path.join(ICI, "rendus"))
ECH = int(opt("ech", "0"))
PREFIXE = opt("prefixe", "LastTrain")                 # cartes d'une couleur : prefixe=LastTrain_GoldenSpike, cartes=<dossier>
sys.path.insert(0, os.path.normpath(os.path.join(ICI, "..", "couleurs")))
import lueurs as Lu                                                  # le feu de chaque couleur (les chiffres du couteau)
COUL = Lu.couleur(PREFIXE)
SERIE = Lu.serie(COUL)
SERIE_FEU = lambda s: SERIE[s]

P = os.path.join(BL, "skins_basiques", "commun_basique.py")
C = {"__name__": "commun_basique"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), C)


def charger():
    col = C["preparer"]("LastTrain")
    bpy.context.scene.render.film_transparent = False                # (une étape précédente a pu le laisser à vrai)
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
            o.data.materials.append(B.mat_feu() if o.name in B.FEUX else B.matiere(dossier=opt("cartes", ICI), prefixe=PREFIXE, teinte=Lu.TEINTES[COUL]))
        return objs
    B.geometrie(not VOLUMES)
    return B.objets(col, VOLUMES)


def repos(o):
    if "repos" not in o:
        return Matrix.Identity(4)
    v = list(o["repos"])
    return Matrix([v[i:i + 4] for i in (0, 4, 8, 12)])


def poser(objs, serie=0, **k):
    c, r = SERIE_FEU(serie)
    if not VOLUMES:
        B.mat_feu(c)
    else:
        b = next(n for n in B.mat_unie(B.FOYER).node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        b.inputs["Emission Color"].default_value = (*B.srgb(c), 1)
    for n, m in B.matrices(**k).items():
        objs[n].matrix_world = m @ repos(objs[n])
        objs[n]["reflet"] = r if n == "Corps_Carcasse" else 0.0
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


def jeu(objs, nom, mode="hanche", serie=0, n=96, roues=0.0, **kw):
    f = os.path.join(SORTIE, nom + ".png")
    # commun_basique arme le chien lui-même (0,42 rad) à partir de la pose courante
    poser(objs, serie=serie, roues=roues)
    C["rendu_jeu"](objs, f, mode=mode, echantillons=ECH or n, **kw)
    if "loupe" in ARGS:
        loupe(f, *((560, 330, 720, 490, 6) if mode == "ads" else (640, 350, 880, 570, 4)))


CLAIR = dict(ciel=(0.86, 0.93, 1.0), soleil=4.6)
SOMBRE = dict(ciel=(0.16, 0.18, 0.24), soleil=1.6)
PLANS = {   # direction de la caméra, objectif, cadre (part de la diagonale), point visé (m)
    "hero": ((1.0, -0.62, 0.34), 90, 1.0, None), "profil": ((1.0, 0.0, 0.05), 100, 1.0, None), "droite": ((-1.0, -0.42, 0.26), 90, 1.0, None),
    "dos": ((0.52, 0.86, 0.40), 100, 0.50, (0.004, 0.006, 0.052)), "detail": ((1.0, -0.30, 0.26), 135, 0.50, (0.012, -0.108, 0.050)), "derriere": ((0.0, 1.0, 0.16), 120, 0.42, (0.0, 0.0, 0.052)),
    "dessus": ((0.30, 0.22, 1.0), 100, 0.95, None), "face": ((0.55, -1.0, 0.16), 110, 0.46, (0.0, -0.200, 0.052)), "roues": ((1.0, 0.05, 0.03), 135, 0.48, (0.018, -0.130, 0.040)),
    "dessous": ((0.65, -0.35, -0.70), 110, 0.90, None), "foyer": ((1.0, 0.62, 0.24), 135, 0.30, (0.010, 0.022, 0.052)), "fps": ((0.53, 0.94, 0.45), 100, 0.95, (0.0, -0.08, 0.045)),
    "cheminee": ((0.8, 0.9, 0.7), 135, 0.28, (0.0, -0.205, 0.080)), "crosse": ((0.9, 0.35, 0.05), 110, 0.52, (0.0, 0.045, -0.045)), "bielles": ((1.0, -0.45, 0.22), 135, 0.36, (0.018, -0.150, 0.038)),
}


def vitrine(objs, plan, serie=3, n=112, res=(1920, 1080), prefixe="vitrine", ambiance="studio", exposition=-1.3, sol=True, chien=24.0, transparent=False, nom=None, **k):
    G = {"__name__": "studio"}
    exec(compile(open(C["STUDIO"], encoding="utf-8").read(), C["STUDIO"], "exec"), G)
    poser(objs, serie=serie, chien=chien, **k)
    f = 2 ** -exposition                                     # le feu garde sa couleur malgré la pose sombre du studio (en jeu : Neon)
    if not VOLUMES:
        e = next(n for n in B.mat_feu(SERIE[serie][0]).node_tree.nodes if n.type == "EMISSION")
        e.inputs[0].default_value = (*[v * f for v in B.srgb(SERIE[serie][0])], 1)
        objs["Corps_Carcasse"]["reflet"] = SERIE[serie][1] * f
        objs["Corps_Carcasse"].update_tag()
    arme = [o for b, o in objs.items() if not b.startswith("Marqueur")]
    centre, dim = G["studio"](cibles=[o.name for o in arme], ambiance=ambiance, exposition=exposition, sol=sol)
    d, l, c, v = PLANS[plan]
    G["PLANS"][plan] = dict(dir=d, lens=l, cadre=c)
    if v is not None:
        G["PLANS"][plan]["vise"] = tuple((Vector(v) - centre) / dim.length)
    bpy.context.scene.render.film_transparent = transparent
    G["rendre"](SORTIE, plans=[plan], echantillons=ECH or n, prefixe=prefixe, resolution=res)
    bpy.context.scene.render.film_transparent = False
    G["demonter"]()
    if nom:
        os.replace(os.path.join(SORTIE, "%s_%s.png" % (prefixe, plan)), os.path.join(SORTIE, nom + ".png"))


def meca(objs):
    K = dict(serie=3, n=64, res=(1280, 720), ambiance="doux", exposition=-1.1, prefixe="_m")      # (un autre préfixe : sinon il emporte vitrine_hero et vitrine_profil)
    vitrine(objs, "profil", nom="meca_repos_profil", **K)
    vitrine(objs, "profil", nom="meca_tir_profil", chien=0.0, detente=26, roues=90, **{k: v for k, v in K.items()})
    vitrine(objs, "profil", nom="meca_barillet30_profil", barillet=30, **K)
    vitrine(objs, "hero", nom="meca_ouvert_hero", ouverture=80, **K)
    vitrine(objs, "fps", nom="meca_ouvert_arriere", ouverture=80, **K)


def planche_roues(objs):
    """les deux flancs à 0, 60, 120, 180, 240, 300 degrés"""
    L = []
    for cote, plan in (("G", "roues"), ("D", "roues_d")):
        if plan == "roues_d":
            d, l, c, v = PLANS["roues"]
            PLANS[plan] = ((-d[0], d[1], d[2]), l, c, (-v[0], v[1], v[2]))
        for a in range(0, 360, 60):
            vitrine(objs, plan, serie=3, n=32, res=(800, 450), prefixe="_tmp", ambiance="doux", sol=False, roues=a)
            f = os.path.join(SORTIE, "_tmp_%s.png" % plan)
            L.append(lire(f)[..., :3])
            os.remove(f)
    R = []
    for i in range(0, 12, 3):
        R.append(np.concatenate(L[i:i + 3], 1))
    ecrire(np.concatenate(R, 0), os.path.join(SORTIE, "meca_roues_planche.png"))


def nettoyer():
    for t in ("_tmp",):
        for f in os.listdir(SORTIE):
            if f.startswith(t):
                os.remove(os.path.join(SORTIE, f))


if __name__ == "__main__":
    t0 = time.time()
    os.makedirs(SORTIE, exist_ok=True)
    VUES = opt("vues", "jeu,jeu5,clair,sombre,ads,ads5,hero,profil,droite,dos,detail,bielles,meca,planche_roues").split(",")
    O = charger()
    for v in VUES:
        t1 = time.time()
        if v == "jeu": jeu(O, "vue_jeu")
        elif v == "jeu5": jeu(O, "vue_jeu_5kills", serie=5, roues=40)
        elif v == "clair": jeu(O, "vue_jeu_clair", serie=2, **CLAIR)
        elif v == "sombre": jeu(O, "vue_jeu_sombre", serie=2, **SOMBRE)
        elif v == "ads": jeu(O, "vue_ads", mode="ads")
        elif v == "ads5": jeu(O, "vue_ads_5kills", mode="ads", serie=5, roues=40)
        elif v == "meca": meca(O)
        elif v == "planche_roues": planche_roues(O)
        elif v in PLANS:
            vitrine(O, v, serie={"dos": 5, "detail": 4, "profil": 2}.get(v, 3), res=(1280, 720) if "petit" in ARGS else (1920, 1080), sol=v not in ("droite", "dessous", "crosse"))
        print("  vue %s : %.0f s" % (v, time.time() - t1), flush=True)
    print("RENDUS : %.0f s" % (time.time() - t0))
