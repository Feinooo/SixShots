# -*- coding: utf-8 -*-
"""Petit lecteur des dictionnaires Traductions/<code>.lua (table `textes`) et de textes_source.lua.
Pas un vrai interpréteur Lua : il lit les lignes `["clé"] = "valeur",` (le format du projet)."""
import re, io, os

LANGS = ["fr", "es", "pt", "de", "it", "pl", "tr", "ru", "id", "vi", "th", "ja", "ko", "zh-cn", "zh-tw"]
RACINE = r"C:\Users\User\Documents\SixShots"
DICO = os.path.join(RACINE, "src", "ReplicatedStorage", "Traductions")
SRC = os.path.join(RACINE, "docs", "traduction", "textes_source.lua")

STR = r"""(?:"((?:[^"\\]|\\.)*)"|'((?:[^'\\]|\\.)*)')"""
LIGNE = re.compile(r'^(\s*)\[' + STR + r'\]\s*=\s*' + STR + r',\s*(--.*)?$')

def unesc(s):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            n = s[i + 1]
            out.append({"n": "\n", "t": "\t", '"': '"', "\\": "\\", "'": "'"}.get(n, "\\" + n))
            i += 2
        else:
            out.append(c); i += 1
    return "".join(out)

def esc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\t", "\\t")

def lire(chemin):
    with io.open(chemin, "r", encoding="utf-8", newline="") as f:
        return f.read()

def ecrire(chemin, texte):
    with io.open(chemin, "w", encoding="utf-8", newline="") as f:
        f.write(texte)

def entrees_dico(texte):
    """liste de (clé, valeur, numéro de ligne) dans la table textes (avant `bots`)."""
    res = []
    fin = texte.find("\tbots = {")
    for n, l in enumerate(texte.split("\n"), 1):
        m = LIGNE.match(l)
        if m:
            k = m.group(2) if m.group(2) is not None else m.group(3)
            v = m.group(4) if m.group(4) is not None else m.group(5)
            res.append((unesc(k), unesc(v), n))
    return res

def dico(code):
    return entrees_dico(lire(os.path.join(DICO, code + ".lua")))

SRC_LIGNE = re.compile(r'^\t\{\s*t\s*=\s*' + STR + r',\s*ou\s*=\s*' + STR + r',\s*max\s*=\s*(\d+)(.*)\},?\s*$')

def entrees_source(texte):
    res = []
    for n, l in enumerate(texte.split("\n"), 1):
        if l.startswith("\t{ t ="):
            m = SRC_LIGNE.match(l)
            if not m:
                res.append((None, None, n, l)); continue
            t = m.group(1) if m.group(1) is not None else m.group(2)
            res.append((unesc(t), None, n, l))
    return res
