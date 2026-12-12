# -*- coding: utf-8 -*-
# mots seuls (Capitalisés / minuscules) dans des lignes qui ressemblent à de l'affichage
import sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lualib import *
from balayage import *
from balayage2 import ligne_de
ent = dico("fr"); d = compiler(ent)
CTX = re.compile(r"Text\s*=|toast\(|msg|etiquette\(|bouton\w*\(|texte\(|titre\(|pilule\(|\bligne\b|\binfo\b|\bsous\b|txt\(|confirmer\(|\bnom\s*=|statut|aide|ActionText|ObjectText|PlaceholderText", re.I)
for f in sys.argv[1:]:
    src = lire(f)
    for ligne, txt, a, b in chaines(src):
        t = txt.strip()
        if not re.match(r"^[A-Za-z][A-Za-z']*$", t) or len(t) < 3: continue
        if re.match(r"^[A-Z]{3,}$", t): continue   # déjà vus par balayage3
        if couvert(d, txt): continue
        ctx = ligne_de(src, a).strip()
        if not CTX.search(ctx): continue
        if re.search(r"\b(GetAttribute|SetAttribute|FindFirstChild|WaitForChild|Name\s*=|IsA|GetService)\b", ctx): continue
        print("%s/%s:%d\t%r\t| %s" % (os.path.basename(os.path.dirname(f))[:3], os.path.basename(f), ligne, txt, ctx[:150]))
