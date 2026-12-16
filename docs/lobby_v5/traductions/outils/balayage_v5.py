# -*- coding: utf-8 -*-
"""Balayage LARGE de src/ : chaînes avec >= 2 lettres non couvertes par le fr.lua de reference.
Usage : python -I balayage_v5.py [--liv] fichier...   (--liv : contre livraison/fr.lua au lieu de src/.../fr.lua)"""
import sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lualib import *
from balayage import *
from balayage2 import ligne_de
LIV = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "livraison"))
args = sys.argv[1:]
if args and args[0] == "--liv":
    ent = entrees_dico(lire(os.path.join(LIV, "fr.lua"))); args = args[1:]
else:
    ent = dico("fr")
d = compiler(ent)
for f in args:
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
