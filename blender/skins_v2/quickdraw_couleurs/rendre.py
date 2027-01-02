# -*- coding: utf-8 -*-
"""
SIX SHOTS, les couleurs du QUICKDRAW : LES RENDUS, sur le FBX livré, avec la pose, la caméra, les ciels et le contour de rendre_quickdraw.py.
  bash /c/Users/User/Documents/SixShots/blender/bundles/lancer_blender.sh <ce fichier> -- [base Outlaw ...] [vues=a,b] [sortie=<dossier>] [rugo=base] [moteur=cycles]
Vues : celles de rendre_quickdraw (taille_*, gros_*, hero...), plus « icone » -> K_Quickdraw_<Nom>_Icone.png (1024, fond transparent, dans
ce dossier). « base » = les cartes d'origine, pour comparer. rugo=base : la rugosité d'origine au lieu de la nôtre.
"""
import bpy, os, sys, math, time
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Matrix, Vector
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
BASE = os.path.join(RACINE, "blender", "couteaux", "quickdraw")
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.argv = sys.argv[:sys.argv.index("--")] if "--" in sys.argv else sys.argv     # le script d'origine ne doit pas lire nos mots
sys.path.insert(0, BASE)
import rendre_quickdraw as R
B = R.B
opt = lambda k, d=None: next((a[len(k) + 1:] for a in A if a.startswith(k + "=")), d)
NOMS = [a for a in A if "=" not in a] or ["Outlaw", "GoldRush", "Copperhead", "DesertRose"]
VUES = opt("vues", "taille_soleil,taille_ombre,gros_soleil").split(",")
SORTIE = opt("sortie", os.path.join(ICI, "_cache"))
RUGO_BASE = opt("rugo") == "base"
MOTEUR = opt("moteur", "eevee")
TIR = R.tirer


def carte(nom, suf):
    rb = RUGO_BASE or nom.endswith("_rb")                      # « Outlaw_rb » : la même couleur avec la rugosité d'origine
    nom = nom[:-3] if nom.endswith("_rb") else nom
    f = os.path.join(ICI, "K_Quickdraw_%s_%s.png" % (nom, suf))
    if nom == "base" or (suf == "Rugosite" and rb) or not os.path.exists(f):
        f = os.path.join(BASE, "Quickdraw_%s.png" % suf)
    return f


def habiller(nom):
    m = bpy.data.materials["Quickdraw_PBR"]
    for k in m.node_tree.nodes:
        if k.type != "TEX_IMAGE":
            continue
        suf = k.label
        k.image = bpy.data.images.load(carte(nom, suf), check_existing=True)
        k.image.colorspace_settings.name = "sRGB" if suf == "Couleur" else "Non-Color"


def eevee():
    for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            R.S.render.engine = e
            return
        except TypeError:
            pass


def tirer(cam, w, h, cadre=None, ech=1, n=128):
    R.S.eevee.taa_render_samples = 16 if n <= 16 else 32
    k = 1
    if not cadre:                                               # vues entières : 960 px au plus
        k = 960 / max(w, h)
    R.S.cycles.samples = 48
    return TIR_(cam, int(w * k), int(h * k), cadre, ech, R.S.cycles.samples)


def TIR_(cam, w, h, cadre, ech, n):
    return TIR(cam, w, h, cadre, ech, n)


def icone(nom):
    """même cadrage et même lumière que Quickdraw_Icone.png (ciel « vitrine », pas de lampe), en 1024"""
    R.poser("quickdraw", {}, False)
    R.S.world = R.LUM["vitrine"]
    R.LUM["lampe"].hide_render = True
    d, c, dist, fov, roul = (-1.0, -0.42, -0.42), (0, -0.90, 0.0), 9, 19.0, -32
    d, c = Vector(d).normalized(), Vector(c)
    Xc = Vector((0, 0, -1)).cross(d).normalized()
    Yc = d.cross(Xc)
    p = c + d * dist
    M = Matrix(((Xc.x, Yc.x, d.x, p.x), (Xc.y, Yc.y, d.y, p.y), (Xc.z, Yc.z, d.z, p.z), (0, 0, 0, 1))) @ Matrix.Rotation(math.radians(roul), 4, "Z")
    if MOTEUR == "cycles":                                      # (l'original : Cycles. Trop long quand le PC est chargé : EEVEE par défaut)
        R.S.render.engine = "CYCLES"
        R.S.cycles.samples = 48
    else:
        eevee()
        R.S.eevee.taa_render_samples = 64
    a = TIR(R.camera(M, fov=fov), 1700, 1700, None, 1, 48)
    eevee()
    y, x = np.nonzero(a[..., 3] > 0.02)
    w = int(max(np.ptp(x), np.ptp(y)) * 1.06)
    x0, y0 = int((x.min() + x.max()) / 2 - w / 2), int((y.min() + y.max()) / 2 - w / 2)
    q = np.zeros((w, w, 4), np.float32)
    im = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
    ys, xs = slice(max(y0, 0), min(y0 + w, a.shape[0])), slice(max(x0, 0), min(x0 + w, a.shape[1]))
    q[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0] = im[ys, xs]
    cc, al = R.reduire(q[..., :3], 1024), R.reduire(np.repeat(q[..., 3:], 3, 2), 1024)[..., :1]
    cc = np.where(al > 1e-3, cc / np.maximum(al, 1e-3), 0)
    f = os.path.join(ICI, "K_Quickdraw_%s_Icone.png" % nom) if nom != "base" else os.path.join(SORTIE, "base", "icone.png")
    os.makedirs(os.path.dirname(f), exist_ok=True)
    im = bpy.data.images.new("icone", 1024, 1024, alpha=True)
    im.colorspace_settings.name = "Non-Color"
    im.alpha_mode = "STRAIGHT"
    im.pixels.foreach_set(np.clip(np.dstack([cc, al]), 0, 1)[::-1].astype(np.float32).ravel())
    im.filepath_raw, im.file_format = f, "PNG"
    im.save()
    bpy.data.images.remove(im)
    print("ICONE", f, flush=True)


R.scene()
R.S = bpy.context.scene
for k in bpy.data.materials["Quickdraw_PBR"].node_tree.nodes:
    if k.type == "TEX_IMAGE" and k.image:
        k.label = k.image.filepath.rsplit("_", 1)[1][:-4]          # Couleur, Metal, Rugosite, Normale
eevee()
R.S.render.use_persistent_data = False
if MOTEUR != "cycles":
    R.tirer = tirer
for nom in NOMS:
    habiller(nom)
    R.SORTIE = os.path.join(SORTIE, nom)
    for v in VUES:
        t = time.time()
        # reprise : une image déjà refaite après la dernière peinture n'est pas rendue de nouveau (Blender peut tomber quand le GPU est chargé)
        sortie_ = (os.path.join(ICI, "K_Quickdraw_%s_Icone.png" % nom) if nom != "base" else os.path.join(SORTIE, "base", "icone.png")) if v == "icone" \
            else os.path.join(SORTIE, nom, v + ".png")
        if os.path.exists(sortie_) and os.path.getmtime(sortie_) > os.path.getmtime(carte(nom, "Couleur")):
            continue
        if v == "icone":
            if not nom.endswith("_rb"):
                icone(nom)
        else:
            if MOTEUR != "cycles":
                eevee()
            R.vue(v, R.VUES[v])
