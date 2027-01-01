# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BIG CATCH : TOUTE LA CHAÎNE EN UN SEUL BLENDER (les places sont comptées).
  bash .../lancer_blender.sh C:/.../tout_sheriff_bigcatch.py -- [build=geo,uv,cuire,fbx] [peindre] [verif] [vues=a,b,c] [dossier=...] [ech=0.3] [source=geo] [direct]
Dans l'ordre : les volumes, la peinture, le FBX, le contrôle, les images. Chaque étape reste lançable seule (voir l'en-tête de chaque script).
"""
import os, sys, time, traceback, runpy
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
A = sys.argv[sys.argv.index("--") + 1:]
opt = lambda n: next((a[len(n) + 1:] for a in A if a.startswith(n + "=")), None)


def jouer(script, args):
    t = time.time()
    sys.argv = ["blender", "--"] + args
    print("=== %s %s" % (script, " ".join(args)), flush=True)
    try:
        runpy.run_path(os.path.join(ICI, script), run_name="__main__")
    except SystemExit:
        pass
    except Exception:
        traceback.print_exc()
        print("=== ÉCHEC", script, flush=True)
        return False
    print("=== %s : %.0f s" % (script, time.time() - t), flush=True)
    return True


while os.path.exists(os.path.join(ICI, "_cache", "peinture_en_cours")) and time.time() - os.path.getmtime(os.path.join(ICI, "_cache", "peinture_en_cours")) < 1500:
    time.sleep(3)                                          # la peinture se fait à côté, sans Blender : on attend ses cartes
e = (opt("build") or "").split(",")
avant = [x for x in e if x in ("geo", "uv", "cuire")]
ok = True
if avant:
    ok = jouer("build_sheriff_bigcatch.py", avant)
    if ok and "verifgeo" in A:
        jouer("verifier_sheriff_bigcatch.py", ["source=geo"])
if ok and "peindre" in A:
    import palettes_sheriff_bigcatch as Pal, peindre_sheriff_bigcatch as Pe
    Pe.peindre(Pal.palette(None))
if ok and "couleurs" in A:
    import peindre_couleurs_bigcatch as Pc
    Pc.peindre()
if ok and "fbx" in e:
    ok = jouer("build_sheriff_bigcatch.py", ["fbx"])
if ok and "verif" in A:
    jouer("verifier_sheriff_bigcatch.py", [a for a in A if a.startswith("source=")])
if ok and opt("vues"):
    jouer("rendre_sheriff_bigcatch.py", opt("vues").split(",") + [a for a in A if a.split("=")[0] in ("dossier", "ech", "source", "cartes", "noms")])
if "direct" in A:                                       # l'arme qui se monte pièce par pièce (ce que le pilote montrera au user), essayée dans une scène vide
    try:
        import bpy, build_sheriff_bigcatch as Bu
        sc = bpy.data.scenes.new("BigCatch_direct")
        co = bpy.data.collections.new("BigCatch_direct")
        sc.collection.children.link(co)
        bpy.context.window.scene = sc if bpy.context.window else sc
        t = time.time()
        Bu.monter_en_direct(co, 0)
        print("EN DIRECT : %d objets en %.1f s, %d triangles" % (len(co.all_objects), time.time() - t, sum(len(p.vertices) - 2 for o in co.all_objects if o.type == "MESH" for p in o.data.polygons)), flush=True)
    except Exception:
        traceback.print_exc()
        print("=== ÉCHEC monter_en_direct", flush=True)
print("CHAINE FINIE", flush=True)
