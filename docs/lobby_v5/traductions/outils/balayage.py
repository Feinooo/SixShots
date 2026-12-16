# -*- coding: utf-8 -*-
"""Balayage des textes affichés : extrait chaque chaîne Lua des scripts et dit si elle est couverte par le dictionnaire fr
(même logique que ReplicatedStorage.Traduction : exact, modèle {n}/{#n}, RichText morceau par morceau, ligne par ligne)."""
import sys, re, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lualib import *

def chaines(src):
    """[(ligne, texte, debut, fin)] : chaînes Lua (guillemets simples / doubles, longues [[ ]]) hors commentaires."""
    res, i, n, ligne = [], 0, len(src), 1
    while i < n:
        c = src[i]
        if c == "\n":
            ligne += 1; i += 1; continue
        if src.startswith("--", i):
            m = re.match(r"--\[(=*)\[", src[i:])
            if m:
                fin = "]" + m.group(1) + "]"
                j = src.find(fin, i)
                j = n if j < 0 else j + len(fin)
                ligne += src.count("\n", i, j); i = j; continue
            j = src.find("\n", i)
            i = n if j < 0 else j; continue
        if c in "\"'":
            q, j, buf = c, i + 1, []
            while j < n and src[j] != q:
                if src[j] == "\\" and j + 1 < n:
                    nx = src[j + 1]
                    if nx == "z":
                        j += 2
                        while j < n and src[j] in " \t\r\n":
                            if src[j] == "\n": ligne += 1
                            j += 1
                        continue
                    if nx == "\n":
                        buf.append("\n"); ligne += 1; j += 2; continue
                    m = re.match(r"u\{([0-9a-fA-F]+)\}", src[j + 1:])
                    if m:
                        buf.append(chr(int(m.group(1), 16))); j += 1 + m.end(); continue
                    m = re.match(r"\d{1,3}", src[j + 1:])
                    if m:
                        buf.append(chr(int(m.group(0)))); j += 1 + m.end(); continue
                    buf.append({"n": "\n", "t": "\t", "r": "\r", '"': '"', "'": "'", "\\": "\\"}.get(nx, nx)); j += 2; continue
                if src[j] == "\n": break  # chaîne non fermée : on s'arrête
                buf.append(src[j]); j += 1
            res.append((ligne, "".join(buf), i, j)); i = j + 1; continue
        if c == "[":
            m = re.match(r"\[(=*)\[", src[i:])
            if m:
                fin = "]" + m.group(1) + "]"
                j = src.find(fin, i)
                j = n if j < 0 else j
                txt = src[i + m.end():j]
                res.append((ligne, txt, i, j)); ligne += src.count("\n", i, j); i = j + len(fin); continue
        i += 1
    return res

def compiler(entrees):
    exact, modeles = {}, []
    for k, v, _ in entrees:
        if re.search(r"\{#?\d+\}", k):
            fixe = re.sub(r"\{#?\d+\}", "", k)
            if not re.search(r"[A-Za-z]", fixe): continue
            parts = re.split(r"(\{#?\d+\})", k)
            motif = ""
            for part in parts:
                if re.fullmatch(r"\{#\d+\}", part): motif += r"([\d.,]+)"
                elif re.fullmatch(r"\{\d+\}", part): motif += r"(.*?)"
                else: motif += re.escape(part)
            modeles.append(re.compile("^" + motif + "$", re.S))
        else:
            exact[k] = v
    return exact, modeles

def morceau(d, s):
    exact, modeles = d
    coeur = s.strip()
    if not coeur or not re.search(r"[A-Za-z]", coeur): return True  # rien à traduire
    if coeur in exact: return True
    for m in modeles:
        if m.match(coeur): return True
    return False

def bout(d, s):
    if morceau(d, s): return True
    if "\n" in s:
        return all(morceau(d, l) for l in s.split("\n"))
    return False

def couvert(d, texte):
    if bout(d, texte): return True
    if re.search(r"<[^<>]*>", texte):
        morceaux = re.split(r"<[^<>]*>", texte)
        return all(bout(d, m) for m in morceaux)
    return False

def format_vers_modele(s):
    """string.format : %d %s %.1f ... -> {1} {2}"""
    n = [0]
    def r(m):
        n[0] += 1
        return "{%d}" % n[0]
    return re.sub(r"%[-+ 0#]*\d*(?:\.\d+)?[dsfiuxXgG]", r, s)

if __name__ == "__main__":
    fichiers = sys.argv[1:]
    d = compiler(dico("fr"))
    for f in fichiers:
        src = lire(f)
        for ligne, txt, a, b in chaines(src):
            if not re.search(r"[A-Za-z]{2}", txt): continue
            t2 = format_vers_modele(txt) if "%" in txt else txt
            if couvert(d, txt) or couvert(d, t2): continue
            print("%s:%d\t%r" % (os.path.basename(f), ligne, txt))
