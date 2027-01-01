# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff LAST TRAIN : plusieurs étapes dans une seule session de Blender (les places de lancer_blender.sh sont comptées).
  bash .../lancer_blender.sh C:/.../tout_lasttrain_sheriff.py -- "build:cuire peindre modele" "rendre:loupe petit vues=jeu,ads" "paire:paire petit"
"""
import gc, os, sys, runpy, time, traceback
import bpy
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
NOMS = dict(build="build_lasttrain_sheriff.py", rendre="rendre_lasttrain_sheriff.py", paire="paire_lasttrain_sheriff.py")
for c in sys.argv[sys.argv.index("--") + 1:]:
    k, a = c.split(":", 1)
    t = time.time()
    for m in [m for m in sys.modules if m.endswith(("lasttrain_sheriff", "_sheriff", "_lasttrain"))]:
        del sys.modules[m]
    sys.argv = [NOMS[k], "--"] + a.split()
    bpy.ops.wm.read_factory_settings(use_empty=True)          # on rend la mémoire de l'étape d'avant
    gc.collect()
    try:
        runpy.run_path(os.path.join(ICI, NOMS[k]), run_name="__main__")
    except Exception:
        traceback.print_exc()
        print("ERREUR dans", c, flush=True)
        break
    print("== %s : %.0f s" % (c, time.time() - t), flush=True)
