# -*- coding: utf-8 -*-
"""Pour chaque clé des donnees_*.py : ses morceaux fixes apparaissent-ils dans le code actuel ? (sinon : clé probablement morte ou à réécrire)"""
import sys, os, re, glob, importlib.util
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from lualib import *
from balayage import chaines
fichiers = [f for f in glob.glob(RACINE + r"\src\**\*.lua", recursive=True) if "\\Traductions\\" not in f]
tous = []
for f in fichiers:
    for ligne, txt, a, b in chaines(lire(f)):
        tous.append(txt)
blob = "\n\x01".join(tous).lower()
for f in sorted(glob.glob(os.path.join(ICI, "donnees_*.py"))):
    spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    for n in m.NOUVEAUX:
        k = n["t"]
        morceaux = [p for p in re.split(r"\{#?\d+\}", k) if re.search(r"[A-Za-z]{2}", p)]
        if not morceaux: morceaux = [k]
        manque = [p for p in morceaux if p.strip().lower() not in blob and not any(l.strip().lower() in blob for l in p.split("\n") if l.strip())]
        if manque: print(os.path.basename(f), repr(k), "-> manque", manque)
