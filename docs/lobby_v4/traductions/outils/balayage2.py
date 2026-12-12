# -*- coding: utf-8 -*-
import sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lualib import *
from balayage import *

def ligne_de(src, a):
    d = src.rfind("\n", 0, a) + 1
    f = src.find("\n", a)
    return src[d:f if f >= 0 else len(src)]

def candidat(txt):
    t = txt.strip()
    if not re.search(r"[A-Za-z]{2}", t): return False
    if re.match(r"^[A-Za-z_][A-Za-z0-9_.:\-]*$", t):
        # un seul mot : garde les mots TOUT EN MAJUSCULES (>= 3 lettres, sans _) ou un mot capitalisé court
        if re.match(r"^[A-Z]{2,}[A-Z!?.]*$", t): return True
        if re.match(r"^[A-Z][a-z]+$", t): return True   # « Close », « Yes »
        return False
    if t.startswith("rbxasset") or t.startswith("http"): return False
    return True

if __name__ == "__main__":
    d = compiler(dico("fr"))
    for f in sys.argv[1:]:
        src = lire(f)
        for ligne, txt, a, b in chaines(src):
            if not candidat(txt): continue
            t2 = format_vers_modele(txt) if "%" in txt else txt
            if couvert(d, txt) or couvert(d, t2): continue
            ctx = ligne_de(src, a).strip()
            debug = bool(re.search(r"\b(warn|print|error|assert)\s*\(", ctx))
            print("%s:%d\t%s%r\t| %s" % (os.path.basename(f), ligne, "[DBG] " if debug else "", txt, ctx[:140]))
