# -*- coding: utf-8 -*-
"""
Plusieurs rendus d'etude.py dans un seul Blender (un seul tour dans la file d'attente).
    bash .../lancer_blender.sh serie.py -- <liste.txt> <dossier des scènes JSON> <dossier de sortie>
Chaque ligne de la liste : scene vue temps largeur decor options [peinture] (« - » : aucune option)
"""
import os
import sys
import traceback
ICI = os.path.dirname(os.path.abspath(__file__))
liste, scenes, sortie = sys.argv[sys.argv.index("--") + 1:][:3]
code = compile(open(os.path.join(ICI, "etude.py"), encoding="utf-8").read(), os.path.join(ICI, "etude.py"), "exec")
for l in open(liste, encoding="utf-8"):
    c = l.split()
    if not c or l.startswith("#"):
        continue
    scene, vue, temps, larg, decor, opt = c[:6]
    ou = sortie
    os.environ.pop("SB_PEINTURE", None)
    if len(c) > 6:
        os.environ["SB_PEINTURE"] = os.path.join(os.path.dirname(ICI), "couleurs", "SB_Leurre_%s.png" % c[6])
        ou = os.path.join(sortie, c[6])
    if temps.startswith("ips:"):
        ou = os.path.join(sortie, "film_" + vue)
    os.makedirs(ou, exist_ok=True)
    sys.argv = ["x", "--", os.path.join(scenes, "gulp_%s.json" % scene), ou, vue, temps, larg, decor] + ([opt] if opt != "-" else [])
    try:
        exec(code, {"__file__": os.path.join(ICI, "etude.py"), "__name__": "__main__"})
    except Exception:
        traceback.print_exc()
print("SERIE FINIE")
