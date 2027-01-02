# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff ANDROMEDA : plusieurs étapes dans une seule session de Blender (les places de lancer_blender.sh sont comptées).
  Si _cache/ordres.txt existe (une étape par ligne), c'est lui qui commande, relu après chaque étape : on peut changer d'avis pendant qu'on attend son tour.
  bash .../lancer_blender.sh C:/.../tout_andromeda_sheriff.py -- "build:cuire peindre modele" "rendre:loupe vite vues=jeu,ads" "paire:paire petit"
"""
import gc, os, sys, runpy, time, traceback
import bpy
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
NOMS = dict(build="build_andromeda_sheriff.py", rendre="rendre_andromeda_sheriff.py", paire="paire_andromeda_sheriff.py")
BILAN = []
ORDRES = os.path.join(ICI, "_cache", "ordres.txt")
LISTE = sys.argv[sys.argv.index("--") + 1:]


def suite():
    if not os.path.exists(ORDRES):
        yield from LISTE
        return
    while os.path.exists(ORDRES):
        L = [x.strip() for x in open(ORDRES, encoding="utf-8") if x.strip()]
        if not L:
            return
        open(ORDRES, "w", encoding="utf-8").write("\n".join(L[1:]))
        yield L[0]


for c in suite():
    k, a = c.split(":", 1)
    t = time.time()
    for m in [m for m in sys.modules if m.endswith(("andromeda_sheriff", "_andromeda"))]:
        del sys.modules[m]
    sys.argv = [NOMS[k], "--"] + a.split()
    bpy.ops.wm.read_factory_settings(use_empty=True)          # on rend la mémoire de l'étape d'avant
    gc.collect()
    try:
        runpy.run_path(os.path.join(ICI, NOMS[k]), run_name="__main__")
        BILAN.append("ok %s (%.0f s)" % (c, time.time() - t))
    except BaseException:
        traceback.print_exc()
        BILAN.append("RATÉ %s" % c)
    print(BILAN[-1], flush=True)
print("BILAN :", " | ".join(BILAN), flush=True)
