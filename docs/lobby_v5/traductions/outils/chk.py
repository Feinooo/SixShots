# -*- coding: utf-8 -*-
"""Teste si des textes COMPOSES (exemples) sont couverts par fr.lua (+ donnees_*.py si --d). Usage : python -I chk.py [--d] "texte" ... ; ou lit les lignes de stdin avec -"""
import sys, re, os, glob, importlib.util
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from lualib import *
from balayage import *
args = sys.argv[1:]
ent = list(dico("fr"))
if args and args[0] == "--d":
    args = args[1:]
    for f in sorted(glob.glob(os.path.join(ICI, "donnees_*.py"))):
        spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        for n in m.NOUVEAUX: ent.append((n["t"], n["tr"].get("fr", "x"), 0))
d = compiler(ent)
if args == ["-"]:
    args = [l.rstrip("\n").replace("\\n", "\n") for l in sys.stdin if l.strip()]
for a in args:
    a = a.replace("\\n", "\n")
    print(("OK   " if couvert(d, a) else "MANQ ") + repr(a))
