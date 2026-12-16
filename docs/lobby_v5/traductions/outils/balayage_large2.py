# -*- coding: utf-8 -*-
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
        ctx = ligne_de(src, a).strip()
        if re.search(r"IsA\(|FindFirstChild|GetAttribute|SetAttribute|Instance\.new|GetService|\.Name\s*=|Name = ", ctx): continue
        if re.match(r"^[a-z][A-Za-z0-9_]*$", t) or "_" in t and " " not in t: continue
        t2 = format_vers_modele(txt) if "%" in txt else txt
        if couvert(d, txt) or couvert(d, t2): continue
        print("%s:%d\t%r\t| %s" % (os.path.basename(f), ligne, txt, ctx[:130]))
