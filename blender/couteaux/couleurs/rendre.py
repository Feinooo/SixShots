# -*- coding: utf-8 -*-
"""
SIX SHOTS, les 12 couleurs des couteaux : LES RENDUS, sur le vrai modèle (FBX livré) avec les cartes livrées.
  blender -b --factory-startup -P rendre.py -- <Monarch|BigCatch|LastTrain> [couleurs... | base] [vues=a,b,c]
Reprend tel quel le script de rendu du couteau (pose du jeu, caméra 80°, bras, ciels, contour noir), mais en EEVEE, peu d'échantillons, et
avec la formule de lueur de Roblox : (masque x force x teinte + lumière) x carte de couleur. Sorties : _cache/rendus/<id>/<vue>.png
"""
import bpy, os, sys, time
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
COUT = os.path.dirname(ICI)
A = sys.argv[sys.argv.index("--") + 1:]
sys.argv = sys.argv[:sys.argv.index("--")]                      # le script d'origine ne doit pas lire nos mots
COUTEAU = A[0]
VUES_ = next((a[5:].split(",") for a in A if a.startswith("vues=")), None)
sys.path[:0] = [ICI, os.path.join(ICI, COUTEAU), os.path.join(COUT, COUTEAU.lower())]
import importlib
import palettes as Pa
R = importlib.import_module("rendre_" + COUTEAU.lower())
B = R.B
NOMS = [a for a in A[1:] if "=" not in a] or ["base"] + list(Pa.COULEURS)
CARTES = ("Couleur", "Metal", "Rugosite", "Normale", "Emissif")
MAT = None


def ident(nom):
    return COUTEAU if nom == "base" else COUTEAU + "_" + nom


def carte(nom, suf):
    """la carte de la couleur si elle a la sienne, sinon celle du modèle"""
    f = os.path.join(ICI, COUTEAU, "%s_%s.png" % (ident(nom), suf))
    if nom == "base" or not os.path.exists(f):
        f = os.path.join(COUT, COUTEAU.lower(), "%s_%s.png" % (COUTEAU, suf))
    return f if os.path.exists(f) else None


def habiller(nom):
    for suf, t in MAT.items():
        t.image = bpy.data.images.load(carte(nom, suf), check_existing=True)
        t.image.colorspace_settings.name = "sRGB" if suf == "Couleur" else "Non-Color"


def preparer():
    global MAT
    R.scene()
    s = R.S = bpy.context.scene
    for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            s.render.engine = e
            break
        except TypeError:
            pass
    s.render.use_persistent_data = False
    if "cargo" not in R.LUM:                                    # le hangar bleu de PORT CARGO n'existe que dans le script du BIG CATCH
        w = R.monde("ombre", 2.4)
        t = next(n for n in w.node_tree.nodes if n.type == "TEX_ENVIRONMENT")
        import numpy as np
        a = np.empty(len(t.image.pixels), np.float32)
        t.image.pixels.foreach_get(a)
        a = a.reshape(-1, 4)
        a[:, :3] *= (0.42, 0.70, 1.25)
        t.image.pixels.foreach_set(a.ravel())
        t.image.update()
        t.image.pack()
        R.LUM["cargo"] = w
    m = bpy.data.materials[COUTEAU + "_PBR"]
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(k for k in n if k.type == "BSDF_PRINCIPLED")
    MAT = {}
    for k in n:
        if k.type == "TEX_IMAGE" and k.image:
            MAT[next(c for c in CARTES if k.image.filepath.endswith("_%s.png" % c))] = k
    if "Emissif" in MAT:
        src = b.inputs["Emission Color"].links[0].from_socket
        x = n.new("ShaderNodeVectorMath")
        x.operation = "MULTIPLY"
        l.new(src, x.inputs[0])
        l.new(MAT["Couleur"].outputs[0], x.inputs[1])
        l.new(x.outputs[0], b.inputs["Emission Color"])


def tirer(cam, w, h, cadre=None, ech=1, n=128):
    R.S.eevee.taa_render_samples = 16 if n <= 16 else 40
    k = 1
    if not cadre:                                               # vues entières : 800 px au plus
        k = (1200 if w == h == 1500 else 800) / max(w, h)     # (1500 x 1500 : la vue « icone »)
    return TIR(cam, int(w * k), int(h * k), cadre, ech, n)


def poser(arme, pose, jeu):
    POSE(arme, pose, jeu)
    Pa.lueur(EN_COURS, R, pose)


POSE, TIR = R.poser, R.tirer
R.poser, R.tirer = poser, tirer
EN_COURS = "base"

if __name__ == "__main__":
    preparer()
    V = Pa.vues(R)
    for nom in NOMS:
        EN_COURS = nom
        habiller(nom)
        R.SORTIE = os.path.join(ICI, "_cache", "rendus", ident(nom))
        for v in VUES_ or list(V):
            t = time.time()
            R.vue(v, V[v])
