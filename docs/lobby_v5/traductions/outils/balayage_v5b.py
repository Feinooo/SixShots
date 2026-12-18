# -*- coding: utf-8 -*-
"""Comme balayage_v5.py mais contre fr.lua + toutes les clés des donnees_*.py (NOUVEAUX), pour voir ce qui reste non couvert.
Usage : python -I balayage_v5b.py fichier..."""
import sys, re, os, glob, importlib.util
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from lualib import *
from balayage import *
from balayage2 import ligne_de
ent = list(dico("fr"))
for f in sorted(glob.glob(os.path.join(ICI, "donnees_*.py"))):
    spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    for n in m.NOUVEAUX: ent.append((n["t"], n["tr"].get("fr", "x"), 0))
d = compiler(ent)
for f in sys.argv[1:]:
    src = lire(f)
    for ligne, txt, a, b in chaines(src):
        t = txt.strip()
        if not re.search(r"[A-Za-z]{2}", t): continue
        if t.startswith("rbxasset") or t.startswith("http"): continue
        ctx = ligne_de(src, a).strip()
        if re.search(r"IsA\(|FindFirstChild|GetAttribute|SetAttribute|Instance\.new|GetService|WaitForChild|require\(|\.Name\s*=|Name = |FireServer|InvokeServer|\.Event:|:Fire\(|OnClientEvent|ClassName", ctx): continue
        if re.match(r"^[a-z][A-Za-z0-9_]*$", t) or ("_" in t and " " not in t): continue
        t2 = format_vers_modele(txt) if "%" in txt else txt
        if couvert(d, txt) or couvert(d, t2): continue
        dbg = "[DBG] " if re.search(r"\b(warn|print|error|assert)\s*\(", ctx) else ""
        print("%s:%d\t%s%r\t| %s" % (os.path.basename(f), ligne, dbg, txt, ctx[:130]))
