# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff ANDROMEDA : LA PAIRE, L'ICÔNE, LES VOISINS. Rien que des FBX et des cartes livrés.
  bash .../lancer_blender.sh C:/.../paire_andromeda_sheriff.py -- [paire] [detail] [icone] [comparaison] [silhouettes] [coul=<Nom>] [dossier=<sortie>] [ech=<n>] [vite]
  paire : le karambit et le Sheriff, même plan, même lumière, même matériau. icone : 1024, fond transparent. comparaison / silhouettes : les voisins du jeu, même caméra.
"""
import bpy, os, sys, math, time
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Matrix, Vector
ICI = os.path.dirname(os.path.abspath(__file__))
BL = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
COUTEAU = os.path.normpath(os.path.join(ICI, "..", "couteau"))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import build_andromeda_sheriff as B
import rendre_andromeda_sheriff as R
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = lambda k, d: next((a[len(k) + 1:] for a in ARGS if a.startswith(k + "=")), d)
SORTIE, COUL, VITE, ECH = opt("dossier", os.path.join(ICI, "rendus")), opt("coul", ""), "vite" in ARGS, int(opt("ech", "0"))
K = 1 / 8.75                                                                # studs -> mètres


def importer(f, cartes, prefixe, monde, nom, secours=(ICI, "Andromeda")):
    """le FBX, habillé de ses cartes ; monde : matrice posée devant chaque pièce (ou dict par pièce)"""
    av = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=f)
    m = B.matiere(nom, cartes, prefixe, secours)
    O = {}
    for o in [o for o in bpy.data.objects if o not in av]:
        n = o.name.split(".")[0]
        if n.startswith("Marqueur") or o.type != "MESH":
            o.hide_render = True
            continue
        o.data.materials.clear()
        o.data.materials.append(m)
        o["lueur"] = R.LUEUR.get(n, 0.7)
        o.matrix_world = (monde[n] if isinstance(monde, dict) else monde) @ o.matrix_world
        O[n] = o
    return O


def scene(couteau=True, sheriff=True, pose=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    d_s = os.path.join(ICI, "couleurs") if COUL else ICI
    d_c = os.path.join(COUTEAU, "couleurs") if COUL else COUTEAU
    o_s = importer(B.FBX, d_s, "Andromeda" + ("_" + COUL if COUL else ""), B.matrices(**dict(dict(chien=24.0), **(pose or {}))), "M_Sheriff") if sheriff else {}
    f = os.path.join(COUTEAU, "Knife_Andromeda.fbx")
    o_c = {}
    if couteau and os.path.exists(f):
        # le couteau a le haut en -Z et l'œil en -X : demi-tour autour de Y, puis redressé dans le plan du Sheriff
        import importlib.util
        sp = importlib.util.spec_from_file_location("formes_couteau", os.path.join(COUTEAU, "formes_andromeda.py"))
        Fo = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(Fo)
        u, v, w = (Vector(x) for x in Fo.BASE)                              # le long du manche, vers le dos creux, vers l'œil
        L = Matrix(((*(-w), 0), (*(-u), 0), (*v, 0), (0, 0, 0, 1)))         # u -> -Y : les deux croissants pointent du même côté ; on voit le second plat de la lame, peint comme le premier
        if L.determinant() < 0:
            raise RuntimeError("repère du couteau gaucher")
        c = Vector(Fo.CENTRE)
        o_c = importer(f, d_c, ("K_Andromeda_" + COUL) if COUL else "Andromeda", Matrix.Translation(Vector((0, 0.085, -0.205))) @ Matrix.Rotation(math.radians(float(opt("penche", "-6"))), 4, "X") @ Matrix.Scale(K, 4) @ L @ Matrix.Translation(-c), "M_Couteau", (COUTEAU, "Andromeda"))
    return o_s, o_c


def tirer(objs, plan, nom, res, n, transparent=False, ambiance="studio", exposition=-1.3, sol=False):
    G = {"__name__": "studio"}
    exec(compile(open(R.C["STUDIO"], encoding="utf-8").read(), R.C["STUDIO"], "exec"), G)
    for o in objs:
        o["lueur"] = o["lueur"] * 2 ** -exposition
    centre, dim = G["studio"](cibles=[o.name for o in objs], ambiance=ambiance, exposition=exposition, sol=sol)
    G["PLANS"]["p"] = plan
    if transparent:                                                         # le studio remet le fond opaque dans moteur() : on repasse derrière lui
        m = G["moteur"]
        G["moteur"] = lambda *a, **k: (m(*a, **k), setattr(bpy.context.scene.render, "film_transparent", True))
    G["rendre"](SORTIE, plans=["p"], echantillons=ECH or n, prefixe="_t", resolution=res, **(dict(nom_moteur="EEVEE") if VITE else {}))
    f = os.path.join(SORTIE, nom + ".png")
    os.replace(os.path.join(SORTIE, "_t_p.png"), f)
    a = R.lire(f)
    print("IMAGE", f, flush=True)
    return a


def paire():
    r = (960, 860) if VITE else (1500, 1340)
    L = []
    for i, d in enumerate(((1.0, 0.0, 0.03), (1.0, -0.55, 0.30))):
        s, c = scene()
        L.append(tirer(list(s.values()) + list(c.values()), dict(dir=d, lens=100, cadre=0.62), "_p%d" % i, r, 64)[..., :3])
        os.remove(os.path.join(SORTIE, "_p%d.png" % i))
    R.ecrire(np.concatenate(L, 1), os.path.join(SORTIE, "paire.png"))


def detail():
    """les deux lames à la même échelle, puis les deux anneaux"""
    r = (960, 640) if VITE else (1500, 1000)
    L = []
    for q in ("couteau", "sheriff"):
        s, c = scene(q == "couteau", q == "sheriff")
        o = list((c if q == "couteau" else s).values())
        L.append(tirer(o, dict(dir=(1.0, -0.25, 0.16), lens=120, cadre=0.62 if q == "couteau" else 0.50, **({} if q == "couteau" else dict(vise=(0, -0.10, -0.02)))), "_d" + q, r, 64)[..., :3])
        os.remove(os.path.join(SORTIE, "_d%s.png" % q))
    R.ecrire(np.concatenate(L, 1), os.path.join(SORTIE, "paire_detail.png"))


def reduire(a, T):
    """moyenne par surfaces, vers T x T"""
    n = a.shape[0]
    b = np.linspace(0, n, T + 1)
    S = np.zeros((n + 1, n + 1, a.shape[2]), np.float64)
    S[1:, 1:] = a.cumsum(0).cumsum(1)
    def I(y, x):
        y0, x0 = np.minimum(y.astype(int), n - 1), np.minimum(x.astype(int), n - 1)
        fy, fx = (y - y0)[:, None, None], (x - x0)[None, :, None]
        g = lambda p, q: S[np.ix_(p, q)]
        return g(y0, x0) * (1 - fy) * (1 - fx) + g(y0 + 1, x0) * fy * (1 - fx) + g(y0, x0 + 1) * (1 - fy) * fx + g(y0 + 1, x0 + 1) * fy * fx
    J = I(b, b)
    return ((J[1:, 1:] - J[:-1, 1:] - J[1:, :-1] + J[:-1, :-1]) / (n / T) ** 2).astype(np.float32)


def icone():
    s, _ = scene(False, True, dict(anneau1=0, anneau2=0))
    a = tirer(list(s.values()), dict(dir=(1.0, -0.40, 0.30), lens=100, cadre=0.80), "_i", (900, 900) if VITE else (1800, 1800), 128, transparent=True, exposition=-1.3)
    os.remove(os.path.join(SORTIE, "_i.png"))
    al = a[..., 3]
    if max(al[:12].max(), al[-12:].max(), al[:, :12].max(), al[:, -12:].max()) > 0.02:
        raise RuntimeError("icône : l'arme touche le bord, ou le fond n'est pas transparent")
    im = np.dstack([a[..., :3] * al[..., None], al])
    t = math.radians(float(opt("roulis", "14")))                             # l'arme penche, canon vers le bas, comme les autres icônes
    H = im.shape[0]
    Y, X = np.mgrid[0:H, 0:H].astype(np.float32)
    x, y = X - H / 2, Y - H / 2
    u, v = np.clip(x * math.cos(t) - y * math.sin(t) + H / 2, 0, H - 1.001), np.clip(x * math.sin(t) + y * math.cos(t) + H / 2, 0, H - 1.001)
    i, j = v.astype(int), u.astype(int)
    fy, fx = (v - i)[..., None], (u - j)[..., None]
    im = im[i, j] * (1 - fy) * (1 - fx) + im[i + 1, j] * fy * (1 - fx) + im[i, j + 1] * (1 - fy) * fx + im[i + 1, j + 1] * fy * fx
    y, x = np.nonzero(im[..., 3] > 0.02)
    if min(y.min(), x.min(), H - 1 - y.max(), H - 1 - x.max()) < 6:
        raise RuntimeError("icône : l'arme penchée sort du cadre")
    w = int(max(np.ptp(x), np.ptp(y)) * 1.06)
    y0, x0 = int((y.min() + y.max()) / 2 - w / 2), int((x.min() + x.max()) / 2 - w / 2)
    q = np.zeros((w, w, 4), np.float32)
    ys, xs = slice(max(y0, 0), min(y0 + w, H)), slice(max(x0, 0), min(x0 + w, H))
    q[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0] = im[ys, xs]
    q = reduire(q, 512 if VITE else 1024)
    al = q[..., 3:]
    c = np.where(al > 1e-3, q[..., :3] / np.maximum(al, 1e-3), 0)
    c = np.clip(c, 0, 1) ** 0.84                                            # un rien plus clair et plus contrasté : elle se lit en petit
    c = np.clip(c + 1.2 * (c - 0.40) * c * (1 - c), 0, 1)
    g = c.mean(-1, keepdims=True)
    c = np.clip(g + (c - g) * 1.12, 0, 1)
    f = os.path.join(SORTIE, "Andromeda_Icone_vite.png") if VITE else os.path.join(ICI, "couleurs", "Andromeda_%s_Icone.png" % COUL) if COUL else os.path.join(ICI, "Andromeda_Icone.png")
    R.ecrire(np.dstack([c, al]), f, alpha=True)


def voisins():
    V = [("Andromeda", B.FBX, ICI, "Andromeda")]
    for n, d in (("Nova", "skins_epic_v2/Nova"), ("Astral", "skins_epic_v2/Astral"), ("Nebula", "skins_rare/Nebula"), ("Eclipse", "skins_epic_v2/Eclipse"), ("Specter", "skins_epic_v2/Specter"), ("Wingbeat", "bundles/wingbeat/sheriff"), ("LastTrain", "bundles/lasttrain/sheriff")):
        import glob
        f = glob.glob(os.path.join(BL, d, "Sheriff_%s.fbx" % n)) or glob.glob(os.path.join(BL, "**", "Sheriff_%s.fbx" % n), recursive=True)
        if f:
            V.append((n, f[0], os.path.dirname(f[0]), n))
    return V


def comparaison(noir=False):
    """même caméra, de profil ; noir : les contours pleins, pour juger la silhouette"""
    L = []
    for n, f, d, p in voisins():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        O = importer(f, d, p, B.matrices(chien=24.0) if n == "Andromeda" else Matrix.Identity(4), "M_" + n, (d, p))
        if noir:
            s = bpy.context.scene
            R.eevee(8)
            s.render.film_transparent = True
            s.render.resolution_x, s.render.resolution_y = 640, 440
            cam = bpy.data.objects.new("C", bpy.data.cameras.new("C"))
            s.collection.objects.link(cam)
            cam.data.type, cam.data.ortho_scale = "ORTHO", 0.46
            cam.matrix_world = Matrix(((0, 0, 1, 2), (1, 0, 0, -0.075), (0, 1, 0, 0.0), (0, 0, 0, 1)))
            s.camera = cam
            s.render.filepath = os.path.join(SORTIE, "_s.png")
            bpy.ops.render.render(write_still=True)
            a = R.lire(s.render.filepath)
            os.remove(s.render.filepath)
            L.append(np.repeat(0.92 * (1 - a[..., 3:]) + 0.03 * a[..., 3:], 3, 2))
        else:
            a = tirer(list(O.values()), dict(dir=(1.0, -0.35, 0.22), lens=100, cadre=1.0), "_v", (640, 440), 32)
            os.remove(os.path.join(SORTIE, "_v.png"))
            L.append(a[..., :3])
    while len(L) % 4:
        L.append(np.full_like(L[0], 0.9 if noir else 0.1))
    R.ecrire(np.concatenate([np.concatenate(L[i:i + 4], 1) for i in range(0, len(L), 4)], 0), os.path.join(SORTIE, "silhouettes.png" if noir else "comparaison.png"))


if __name__ == "__main__":
    os.makedirs(SORTIE, exist_ok=True)
    for q, f in (("paire", paire), ("detail", detail), ("icone", icone), ("comparaison", comparaison), ("silhouettes", lambda: comparaison(True))):
        if q in ARGS:
            t0 = time.time()
            f()
            print("  %s : %.0f s" % (q, time.time() - t0), flush=True)
