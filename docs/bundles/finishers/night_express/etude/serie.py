# -*- coding: utf-8 -*-
"""Plusieurs rendus d'etude.py dans un seul Blender.  blender.exe -b --factory-startup -P serie.py -- <liste.txt>   (une ligne = les arguments d'un rendu)"""
import os
import runpy
import sys
import traceback

ICI = os.path.dirname(os.path.abspath(__file__))
for l in open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"):
    a = l.split()
    if a and not a[0].startswith("#"):
        sys.argv = ["blender", "--"] + a
        script = "etude.py"
        if a[0].endswith(".py"):
            script, sys.argv = a[0], ["blender", "--"] + a[1:]
        try:
            runpy.run_path(os.path.join(ICI, script), run_name="__main__")
        except Exception:
            traceback.print_exc()
print("SERIE FINIE")
