# -*- coding: utf-8 -*-
"""Comme balayage3.py mais contre le fr.lua LIVRÉ (livraison/), pour voir ce qui reste non couvert après la livraison."""
import sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lualib import *
from balayage import *
from balayage2 import ligne_de
from balayage3 import candidat
LIV = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "livraison"))
ent = entrees_dico(lire(os.path.join(LIV, "fr.lua")))
d = compiler(ent)
cles_nettoyees = [re.sub(r"\{#?\d+\}", "\x00", k) for k, v, n in ent]
for f in sys.argv[1:]:
    src = lire(f)
    for ligne, txt, a, b in chaines(src):
        if not candidat(txt): continue
        t2 = format_vers_modele(txt) if "%" in txt else txt
        if couvert(d, txt) or couvert(d, t2): continue
        ctx = ligne_de(src, a).strip()
        etiq = ""
        if re.search(r"\b(warn|print|error|assert)\s*\(", ctx): etiq = "[DBG] "
        frag = txt.strip()
        if len(frag) >= 3 and any(frag in c for c in cles_nettoyees): etiq += "[FRAG] "
        print("%s:%d\t%s%r\t| %s" % (os.path.basename(f), ligne, etiq, txt, ctx[:170]))
