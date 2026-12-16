# -*- coding: utf-8 -*-
import sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lualib import *
from balayage import *
from balayage2 import ligne_de

def candidat(txt):
    t = txt.strip()
    if not re.search(r"[A-Za-z]{2}", t): return False
    if t.startswith("rbxasset") or t.startswith("http"): return False
    if re.match(r"^[A-Za-z_][A-Za-z0-9_.:\-]*$", t):
        return bool(re.match(r"^[A-Z]{3,}[A-Z!?.]*$", t))   # mots TOUT EN MAJUSCULES seulement
    return True

if __name__ == "__main__":
    ent = dico("fr")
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
            print("%s:%d\t%s%r\t| %s" % (os.path.basename(os.path.dirname(f))[:3] + "/" + os.path.basename(f), ligne, etiq, txt, ctx[:150]))
