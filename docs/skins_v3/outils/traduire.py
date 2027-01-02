# -*- coding: utf-8 -*-
"""Ajoute aux 15 dictionnaires (src/ReplicatedStorage/Traductions) les textes des fichiers textes_*.json d'à côté, et retire ceux de
RETIRES quand plus aucun script ne les écrit.   python.exe -I -B docs/skins_v3/outils/traduire.py
(relançable : un texte déjà là est remplacé ; les fins de ligne sont gardées)"""
import glob, json, os, re, sys
ICI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(ICI + "/../../../src")
TR = SRC + "/ReplicatedStorage/Traductions/"
LANGUES = ["fr", "es", "pt", "de", "it", "pl", "tr", "ru", "id", "vi", "th", "ja", "ko", "zh-cn", "zh-tw"]
RETIRES = ["INVITE FRIENDS", "INVITE", "INVITE A FRIEND", "Your friend must be new to Six Shots, join from your invite and finish a first match.",
           "Once per account. Your steps are saved, and your friend counts even if you are offline.", "You can't send invites right now",
           "Your friend finished a first match!", "DO ALL 3, GET 1 OUTLAW CRATE!", "3 QUICK STEPS", "Skins, coins and XP",
           "DO BOTH, GET 1 OUTLAW CRATE!", "ADD TO FAVORITES, GET 1 OUTLAW CRATE!", "1 QUICK STEP"]
def lua(s): return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
textes = {}
for f in sorted(glob.glob(ICI + "/textes_*.json")):
    textes.update(json.load(open(f, encoding="utf-8")))
for t, d in textes.items():
    m = [l for l in LANGUES if not d.get(l)]
    if m: sys.exit(f"{t!r} : il manque {m}")
    for l in LANGUES:
        if sorted(re.findall(r"\{#?\d\}", t)) != sorted(re.findall(r"\{#?\d\}", d[l])): sys.exit(f"{t!r} en {l} : parties variables différentes")
code = "".join(open(os.path.join(r, f), encoding="utf-8").read() for r, _, fs in os.walk(SRC) if "Traductions" not in r for f in fs if f.endswith(".lua"))
encore = [t for t in RETIRES if lua(t) in code]
if encore: print("encore écrits par un script, gardés :", encore)
for l in LANGUES:
    b = open(TR + l + ".lua", "rb").read()
    crlf = b"\r\n" in b
    lignes = b.decode("utf-8").replace("\r\n", "\n").split("\n")
    lignes = [x for x in lignes if not any(x.startswith("\t\t[" + lua(t) + "] = ") for t in list(textes) + [t for t in RETIRES if t not in encore])]
    repere = "\t\t-- (2027-01-02, SKINS V3) caisses, caisse gratuite, bundles"
    if repere not in lignes:
        i = next(i for i, x in enumerate(lignes) if x.startswith('\t\t["2 QUICK STEPS"]'))
        lignes.insert(i + 1, repere)
    i = lignes.index(repere) + 1
    lignes[i:i] = ["\t\t[" + lua(t) + "] = " + lua(d[l]) + "," for t, d in textes.items()]
    s = "\n".join(lignes)
    cles = re.findall(r'^\t\t\["((?:[^"\\]|\\.)*)"\] = ', s, re.M)
    doubles = {c for c in cles if cles.count(c) > 1} if len(cles) != len(set(cles)) else set()
    if doubles: print(l, "clés en double :", doubles)
    open(TR + l + ".lua", "wb").write((s.replace("\n", "\r\n") if crlf else s).encode("utf-8"))
print(len(textes), "textes dans", len(LANGUES), "langues")
