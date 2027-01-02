# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff SWITCHBACK : tous les rendus dans UN SEUL Blender (la file d'attente est longue), depuis le .blend, le FBX et les cartes livrés.
  lancer_blender.sh tout_switchback.py -- [verif] [blend] [comparaison] [couleurs] [icone] [ech=32] [res=1.0] [rapide] [noms des vues, voir rendre_switchback.finir ; rien = toutes]
L'ordre complet : sans_blender.py fiche, build_switchback.py -- modele, peindre_switchback.py, couleurs_switchback.py, puis ce fichier.
Une étape qui échoue n'arrête pas les autres ; le bilan est à la dernière ligne (et le code de sortie vaut 1)."""
import sys, os, traceback
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.stdout.reconfigure(line_buffering=True)
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
import build_switchback as W
if "verif" in a:
    import verifier_fbx_switchback
    verifier_fbx_switchback.verifier()
if "sans" not in a:
    import bpy, runpy
    import rendre_switchback as R
    e = next((int(x[4:]) for x in a if x.startswith("ech=")), 96)
    q = next((float(x[4:]) for x in a if x.startswith("res=")), 1.0)
    L = [x for x in a if "=" not in x and not x.startswith("ech=") and x not in ("rapide", "verif", "blend", "comparaison")]
    rates = []

    def etape(nom, f):
        bpy.ops.wm.read_factory_settings(use_empty=True)              # on repart du fichier livré, rien d'autre
        R._W.clear()
        R.RAPIDE = False
        try:
            f()
            print("ÉTAPE %s : faite" % nom)
        except BaseException as x:
            rates.append(nom)
            print("ÉTAPE %s : ÉCHEC %r" % (nom, x))
            traceback.print_exc()

    def blend():
        """le .blend livré reprend les matières (masque gris x teinte) ; Blender refuse d'écrire sur un fichier dont il vient de prendre les objets : on passe par un autre nom"""
        neuf = W.BLEND.replace(".blend", "_neuf.blend")
        R.charger(W)
        bpy.ops.wm.save_as_mainfile(filepath=neuf, compress=True)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        os.replace(neuf, W.BLEND)

    def direct():
        n = W.monter_en_direct(pause=0.001)                          # essai à blanc du montage en direct (sans fenêtre)
        print("monter_en_direct : %d pièces posées, scènes : %s" % (len(n), [x.name for x in bpy.data.scenes]))
    if L or not [x for x in a if "=" not in x]:
        etape("vues", lambda: R.finir(W, L, e, "rapide" in a, q))
    if "comparaison" in a:
        etape("comparaison", lambda: runpy.run_path(os.path.join(ICI, "comparaison_switchback.py"), run_name="__main__"))
    if "blend" in a:
        etape("blend", blend)
        etape("direct", direct)
    print("BILAN :", "tout est fait" if not rates else "ÉCHECS : " + ", ".join(rates))
    if rates:
        sys.stdout.flush()
        os._exit(1)
