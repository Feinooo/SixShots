# -*- coding: utf-8 -*-
"""Lit une sortie de filtre.py (stdin ou fichier) ; pour chaque texte non couvert, dit si c'est un FRAGMENT d'une clé (fr+donnees) ou s'il est ABSENT."""
import sys, re, os, glob, importlib.util
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from lualib import *
ent = list(dico("fr"))
for f in sorted(glob.glob(os.path.join(ICI, "donnees_*.py"))):
    spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    for n in m.NOUVEAUX: ent.append((n["t"], n["tr"].get("fr", "x"), 0))
cles = [re.sub(r"\{#?\d+\}", "\x00", k) for k, v, n in ent]
for l in open(sys.argv[1], encoding="utf-8"):
    m = re.match(r"^(\S+:\d+)\t(.*?)\t\| (.*)$", l.rstrip("\n"))
    if not m: continue
    loc, rep, ctx = m.groups()
    try: txt = eval(rep)
    except Exception: txt = rep
    f = txt.strip()
    etat = "FRAG" if len(f) >= 3 and any(f in c for c in cles) else "ABSENT"
    print("%s\t%s\t%s\t| %s" % (etat, loc, repr(txt), ctx[:120]))
