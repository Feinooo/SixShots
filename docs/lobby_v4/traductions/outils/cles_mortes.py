# -*- coding: utf-8 -*-
# clés du dictionnaire fr qu'AUCUN littéral du code ne peut produire (candidates à « plus utilisée »)
import sys, os, re, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lualib import *
from balayage import *
fichiers = glob.glob(RACINE + r"\src\**\*.lua", recursive=True)
fichiers = [f for f in fichiers if "\\Traductions\\" not in f]
tous = []
for f in fichiers:
    for ligne, txt, a, b in chaines(lire(f)):
        tous.append(txt)
blob = "\n\x01".join(tous)
bloblow = blob.lower()
ent = dico(sys.argv[1] if len(sys.argv) > 1 else "fr")
mortes = []
for k, v, n in ent:
    if re.search(r"\{#?\d+\}", k):
        morceaux = [p.strip() for p in re.split(r"\{#?\d+\}", k) if re.search(r"[A-Za-z]{2}", p)]
        ok = all(p.lower() in bloblow for p in morceaux)
    else:
        ok = k.lower() in bloblow or any(l.strip().lower() in bloblow for l in k.split("\n") if l.strip())
    if not ok: mortes.append((n, k))
print(len(mortes), "clés sans littéral correspondant")
for n, k in mortes: print(n, repr(k))
