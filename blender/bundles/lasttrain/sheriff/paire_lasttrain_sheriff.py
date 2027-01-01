# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff LAST TRAIN : LA PAIRE, LA COMPARAISON, L'ICÔNE. Rien que des FBX et des cartes livrés.
  bash .../lancer_blender.sh C:/.../paire_lasttrain_sheriff.py -- [paire] [icone] [comparaison] [dossier=<sortie>] [ech=<n>] [petit]
  paire : le couteau et le Sheriff, même plan, même lumière, mêmes matériaux (la scène de studio du couteau) ; icone : l'angle et la lumière de l'icône du couteau.
  comparaison : même caméra de jeu, à côté de Titan, Titan « Locomotive », Pirate, Plasma, Reckoning.
"""
import bpy, os, sys, math, time
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Matrix, Vector
ICI = os.path.dirname(os.path.abspath(__file__))
BL = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = lambda k, d: next((a[len(k) + 1:] for a in ARGS if a.startswith(k + "=")), d)
SORTIE = opt("dossier", os.path.join(ICI, "rendus"))
PREFIXE, CARTES = opt("prefixe", "LastTrain"), opt("cartes", ICI)
PETIT = "petit" in ARGS
sys.path.insert(0, os.path.join(BL, "couteaux", "lasttrain"))
sys.path.insert(0, ICI)
import rendre_lasttrain as R                                   # la scène, les ciels et les matériaux du couteau
import build_lasttrain_sheriff as B
K = 8.75                                                       # mètres -> studs
sys.path.insert(0, os.path.normpath(os.path.join(ICI, "..", "couleurs")))
import lueurs as Lu
COUL = Lu.couleur(PREFIXE)
SERIE = Lu.serie(COUL)


def sheriff(serie=3, **pose):
    """le FBX livré, en studs, posé ; -> {nom : objet}"""
    av = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=B.FBX)
    O = {}
    T = B.matrices(**dict(dict(chien=24.0), **pose))
    c, r = SERIE[serie]
    feu, mat = B.mat_feu(c), B.matiere(dossier=CARTES, prefixe=PREFIXE, teinte=Lu.TEINTES[COUL])
    for o in [o for o in bpy.data.objects if o not in av]:
        n = o.name.split(".")[0]
        if n.startswith("Marqueur"):
            o.hide_render = True
            continue
        o.data.materials.clear()
        o.data.materials.append(feu if n in B.FEUX else mat)
        o["reflet"] = r if n == "Corps_Carcasse" else 0.0
        o.matrix_world = Matrix.Scale(K, 4) @ T[n] @ o.matrix_world
        O[n] = o
    return O


def fond(a, coul=((96, 104, 118), (38, 41, 50))):
    H, W = a.shape[:2]
    Y, X = np.mgrid[0:H, 0:W]
    q = np.clip(np.hypot((X - W * 0.5) / W, (Y - H * 0.45) / H) / 0.72, 0, 1)[..., None]
    im = np.array(coul[0], np.float32) / 255 * (1 - q) + np.array(coul[1], np.float32) / 255 * q
    return im * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]


def vers(c, d, dist, roul=0.0):
    """caméra en c + d x dist, qui regarde c, le haut en +Z"""
    d = Vector(d).normalized()
    x = Vector((0, 0, 1)).cross(d).normalized()
    y = d.cross(x)
    p = Vector(c) + d * dist
    return Matrix(((x.x, y.x, d.x, p.x), (x.y, y.y, d.y, p.y), (x.z, y.z, d.z, p.z), (0, 0, 0, 1))) @ Matrix.Rotation(math.radians(roul), 4, "Z")


def scene(serie=3):
    R.scene()
    R.poser("train", dict(serie=serie), False)
    R.S.world = R.LUM["studio"]
    R.LUM["lampe"].hide_render = True
    # le couteau a le haut en -Z : demi-tour autour de Y, il montre le même flanc que le Sheriff, et la lumière vient du dessus pour les deux
    for o in R.OBJ["train"]:
        o.matrix_world = Matrix.Rotation(math.pi, 4, "Y") @ o.matrix_world
    if COUL != "base":                                         # le couteau dans la même couleur : ses cartes, son feu
        for m in bpy.data.materials:
            for t in (m.node_tree.nodes if m.node_tree else ()):
                if t.type == "TEX_IMAGE" and t.image:
                    for suf in ("Couleur", "Metal"):
                        f = os.path.join(BL, "couteaux", "couleurs", "LastTrain", "LastTrain_%s_%s.png" % (COUL, suf))
                        if t.image.filepath.replace("\\", "/").endswith("couteaux/lasttrain/LastTrain_%s.png" % suf) and os.path.exists(f):
                            t.image = bpy.data.images.load(f)
                            t.image.colorspace_settings.name = "sRGB" if suf == "Couleur" else "Non-Color"
        next(n for n in R.FEU.node_tree.nodes if n.type == "EMISSION").inputs[0].default_value = (*R.lin(SERIE[serie][0]), 1)
        for o in R.OBJ["train"]:
            o["teinte_lueur"] = [v * SERIE[serie][1] for v in R.lin(Lu.TEINTES[COUL])] if o.name.startswith("Corps_Chassis") else [0.0, 0.0, 0.0]


def paire():
    L = []
    w, h = (1000, 760) if PETIT else (1500, 1140)
    for d in ((1.0, -0.06, 0.04), (1.0, -0.62, 0.34)):
        scene()
        for o in R.OBJ["train"]:
            o.matrix_world = Matrix.Translation((0, 0.02, -1.50)) @ o.matrix_world
        sheriff()
        a = R.tirer(R.camera(vers((0, -0.70, -0.58), d, 12), fov=14.6), w, h, n=int(opt("ech", "96")))
        L.append(fond(a))
    R.ecrire(np.concatenate(L, 1), os.path.join(SORTIE, "paire.png"))
    if "vite" in ARGS:                                         # (les couleurs : la vue d'ensemble suffit)
        return
    # les deux foyers, les roues et les lettres, côte à côte et à la même échelle
    L = []
    for quoi, c in (("couteau", (0.10, -0.72, 0.02)), ("sheriff", (0.15, -0.40, 0.36))):
        scene()
        for o in R.OBJ["train"]:
            o.hide_render = quoi != "couteau"
        if quoi == "sheriff":
            sheriff()
        a = R.tirer(R.camera(vers(c, (1.0, -0.30, 0.22), 9), fov=8.4), w, int(h * 0.72), n=int(opt("ech", "96")))
        L.append(fond(a))
    R.ecrire(np.concatenate(L, 1), os.path.join(SORTIE, "paire_detail.png"))


def eclat(c):
    """du contraste et un peu de couleur : l'icône est petite, sur fond quelconque"""
    c = np.clip(c + 0.55 * (c - 0.40) * c * (1 - c) * 2.2, 0, 1)
    g = c.mean(-1, keepdims=True)
    return np.clip(g + (c - g) * 1.16, 0, 1)


def icone():
    scene()
    R.S.world = R.LUM["vitrine"]
    for o in R.OBJ["train"]:
        o.hide_render = True
    sheriff()
    a = R.tirer(R.camera(vers((0, -0.70, -0.06), (1.0, -0.42, 0.42), 9, float(opt("roulis", "-14"))), fov=22.5), *((900, 900) if PETIT else (1600, 1600)), n=int(opt("ech", "160")))
    y, x = np.nonzero(a[..., 3] > 0.02)
    w = int(max(np.ptp(x), np.ptp(y)) * 1.06)
    x0, y0 = int((x.min() + x.max()) / 2 - w / 2), int((y.min() + y.max()) / 2 - w / 2)
    q = np.zeros((w, w, 4), np.float32)
    im = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
    ys, xs = slice(max(y0, 0), min(y0 + w, a.shape[0])), slice(max(x0, 0), min(x0 + w, a.shape[1]))
    q[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0] = im[ys, xs]
    T = 512 if PETIT else 1024
    c, al = R.reduire(q[..., :3], T), R.reduire(np.repeat(q[..., 3:], 3, 2), T)[..., :1]
    c = np.where(al > 1e-3, c / np.maximum(al, 1e-3), 0)
    c = np.clip(c, 0, 1) ** 0.82                                 # un rien plus clair, comme l'icône du couteau (elle se lit en petit)
    c = eclat(c)
    im = bpy.data.images.new("icone", T, T, alpha=True)
    im.colorspace_settings.name = "Non-Color"
    im.alpha_mode = "STRAIGHT"
    im.pixels.foreach_set(np.clip(np.dstack([c, al]), 0, 1)[::-1].astype(np.float32).ravel())
    f = os.path.join(CARTES if os.path.basename(SORTIE) == "rendus" or CARTES != ICI else SORTIE, PREFIXE + "_Icone.png")
    im.filepath_raw, im.file_format = f, "PNG"
    im.save()
    print("IMAGE", f, flush=True)


def comparaison():
    """le script de comparaison du Pirate, avec nos voisins ; l'image va dans notre dossier"""
    f = os.path.join(BL, "pirate", "sheriff", "comparaison_pirate.py")
    src = open(f, encoding="utf-8").read()
    a, b = src.index("SKINS = ["), src.index("\n]\n", src.index("SKINS = [")) + 3
    T4 = lambda d, p: [os.path.join(BL, d, p + "_" + x + ".png").replace("\\", "/") for x in ("Couleur", "Metal", "Rugosite", "Normale")]
    froid = [("Lueur_Foyer", (204, 70, 16))]
    voisins = [("LastTrain", "bundles/lasttrain/sheriff/Sheriff_LastTrain.fbx", T4("bundles/lasttrain/sheriff", "LastTrain"), froid)] + VOISINS(T4)
    src = src[:a] + "SKINS = " + repr(voisins) + "\n" + src[b:]
    src = src.replace('D = R + "pirate/sheriff/"', 'D = %r' % (ICI.replace("\\", "/") + "/")).replace("rendus/comparaison.png", "rendus/comparaison.png")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    exec(compile(src, f, "exec"), {"__name__": "__main__", "__file__": f})


def VOISINS(T4):
    L = [("Titan", "skins_epic_v2/Titan/Sheriff_Titan.fbx", T4("skins_epic_v2/Titan", "Titan"), [("*Lueur", (255, 150, 60))]),
         ("Titan Locomotive", "skins_epic_v2/Titan/Sheriff_Titan.fbx", T4("skins_epic_v2/Titan", "Titan"), [("*Lueur", (255, 150, 60))]),
         ("Pirate", "pirate/sheriff/Sheriff_Pirate.fbx", T4("pirate/sheriff", "Pirate"), [("Lueur_Vitrail", (70, 44, 16)), ("Lueur_Sabord", (70, 44, 16)), ("Barillet_Halo", (255, 176, 52)), ("Lueur_Gravure", (16, 84, 78)), ("Chien_Silex", (38, 214, 190))]),
         ("Plasma", "skins_epic_v2/Plasma/Sheriff_Plasma.fbx", T4("skins_epic_v2/Plasma", "Plasma"), [("*Lueur", (196, 74, 255))]),
         ("Reckoning", "reckoning/sheriff/Sheriff_Reckoning.fbx", T4("reckoning/sheriff", "Reckoning"), [("Iris_", (150, 112, 52)), ("Lueur_", (150, 112, 52)), ("Pupille_", (10, 8, 12))])]
    d = os.path.join(BL, "couleurs", "Titan")
    for r, _, fs in os.walk(d):
        for x in fs:
            if x == "Titan_Peint_Metal.png":
                L[1][2][1] = os.path.join(r, x).replace("\\", "/")
            if "ocomotive" in x and x.endswith("Couleur.png"):
                L[1][2][0] = os.path.join(r, x).replace("\\", "/")
                m = L[1][2][0].replace("_Couleur.png", "_Metal.png")
                if os.path.exists(m):
                    L[1][2][1] = m
    return [v for v in L if os.path.exists(os.path.join(BL, v[1]))]


if __name__ == "__main__":
    os.makedirs(SORTIE, exist_ok=True)
    t0 = time.time()
    for q, f in (("paire", paire), ("icone", icone), ("comparaison", comparaison)):
        if q in ARGS or not any(a in ("paire", "icone", "comparaison") for a in ARGS):
            f()
            print("  %s : %.0f s" % (q, time.time() - t0), flush=True)
