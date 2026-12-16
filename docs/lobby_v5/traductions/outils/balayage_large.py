# -*- coding: utf-8 -*-
"""Balayage LARGE (sans le filtre « mot tout en majuscules ») contre le fr.lua livré : toutes les chaînes avec au moins 2 lettres non couvertes."""
import sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lualib import *
from balayage import *
from balayage2 import ligne_de
LIV = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "livraison"))
ent = entrees_dico(lire(os.path.join(LIV, "fr.lua")))
d = compiler(ent)
for f in sys.argv[1:]:
    src = lire(f)
    for ligne, txt, a, b in chaines(src):
        t = txt.strip()
        if not re.search(r"[A-Za-z]{2}", t): continue
        if t.startswith("rbxasset") or t.startswith("http"): continue
        t2 = format_vers_modele(txt) if "%" in txt else txt
        if couvert(d, txt) or couvert(d, t2): continue
        ctx = ligne_de(src, a).strip()
        print("%s:%d\t%r\t| %s" % (os.path.basename(f), ligne, txt, ctx[:120]))
