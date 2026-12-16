# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lualib import *
cles = sys.argv[1:]
tab = {c: {k: v for k, v, n in dico(c)} for c in LANGS}
for k in cles:
    print("##", k)
    for c in LANGS:
        print("  %-6s %s" % (c, tab[c].get(k, "<ABSENT>")))
