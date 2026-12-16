# -*- coding: utf-8 -*-
"""Filtre un fichier de sortie de balayage_v5.py : garde seulement ce qui ressemble a un texte affiche."""
import sys, re
for l in open(sys.argv[1], encoding="utf-8"):
    m = re.match(r"^(\S+:\d+)\t(\[DBG\] )?(.*?)\t\| (.*)$", l.rstrip("\n"))
    if not m: continue
    loc, dbg, rep, ctx = m.groups()
    if dbg: continue
    try: txt = eval(rep)
    except Exception: txt = rep
    t = txt.strip()
    if re.match(r"^[A-Z][a-z]+([A-Z][a-z]+)+$", t): continue          # PascalCase
    if re.match(r"^[a-z]+[A-Z]\w*$", t): continue                       # camelCase
    ok = False
    if " " in t and re.search(r"[A-Za-z]{2}", t): ok = True
    if re.match(r"^[A-Z][A-Z0-9 !?.:+\-']{2,}$", t): ok = True
    if re.match(r"^[A-Z][a-z]+[!?.:]$", t): ok = True
    if re.search(r"[!?.]$", t) and len(t) > 3: ok = True
    if re.match(r"^\s", txt) or re.search(r"\s$", txt): ok = ok or bool(re.search(r"[A-Za-z]{2}", t))
    if t in ("VIP",): ok = True
    if not ok: continue
    print("%s\t%r\t| %s" % (loc, txt, ctx[:110]))
