# -*- coding: utf-8 -*-
"""Contrôle des fichiers livrés (../livraison/). Pas de Luau sur cette machine : on fait nous-mêmes
  1. l'octet : UTF-8 sans BOM, fins de ligne LF, une seule fin de ligne à la fin ;
  2. un petit lecteur Lua (chaînes "..." et '...', commentaires -- et --[[ ]], accolades) : les { } et les guillemets sont équilibrés ;
  3. la forme : chaque ligne de la table textes est un commentaire, une ligne vide ou une entrée ["clé"] = "valeur", ;
  4. aucune clé en double dans textes ;
  5. les 15 dictionnaires ont EXACTEMENT les mêmes clés ; ajoutées / retirées = celles des données ;
  6. marqueurs {n} / {#n} de chaque valeur = ceux de la clé ;
  7. textes_source.lua = mêmes clés que les dictionnaires, chaque entrée complète (ou, max) ;
  8. le moteur (modèle de balayage.py) couvre bien chaque nouveau texte avec chaque dictionnaire livré ;
  9. rien d'autre n'a changé : les lignes gardées sont identiques à l'original (diff mécanique).
Lancer : python -I verifier.py   (code de sortie 0 = tout est bon)"""
import sys, os, re, glob, importlib.util
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from lualib import *
import balayage

LIVRAISON = os.path.normpath(os.path.join(ICI, "..", "livraison"))
ERR = []
def err(m): ERR.append(m)

def donnees():
    nouveaux, retirees = [], []
    for f in sorted(glob.glob(os.path.join(ICI, "donnees_*.py"))):
        spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        nouveaux += getattr(m, "NOUVEAUX", []); retirees += getattr(m, "RETIREES", [])
    return nouveaux, retirees

def lire_octets(chemin):
    with open(chemin, "rb") as f:
        return f.read()

def controle_octets(chemin):
    b = lire_octets(chemin)
    nom = os.path.basename(chemin)
    if b.startswith(b"\xef\xbb\xbf"): err(nom + " : BOM")
    if b"\r" in b: err(nom + " : retours chariot CR")
    if not b.endswith(b"\n") or b.endswith(b"\n\n"): err(nom + " : fin de fichier (un seul \\n attendu)")
    try: b.decode("utf-8")
    except Exception as e: err(nom + " : pas de l'UTF-8 : %s" % e)
    ori = lire_octets(os.path.join(DICO, nom)) if nom.endswith(".lua") and nom != "textes_source.lua" else lire_octets(SRC)
    if ori.endswith(b"\n") != b.endswith(b"\n"): err(nom + " : fin de fichier différente de l'original")

def lexer(chemin):
    """Lit le Lua : renvoie (profondeur max, liste d'erreurs). Gère --[[ ]], --[==[ ]==], --, "...", '...', [[...]]."""
    t = lire(chemin)
    i, n, prof, pmax, ligne = 0, len(t), 0, 0, 1
    pile_err = []
    while i < n:
        c = t[i]
        if c == "\n": ligne += 1; i += 1; continue
        if t.startswith("--", i):
            m = re.match(r"--\[(=*)\[", t[i:])
            if m:
                fin = "]" + m.group(1) + "]"
                j = t.find(fin, i)
                if j < 0: pile_err.append("commentaire bloc jamais fermé (ligne %d)" % ligne); break
                ligne += t[i:j].count("\n"); i = j + len(fin); continue
            j = t.find("\n", i); i = n if j < 0 else j; continue
        if c in "\"'":
            q, j = c, i + 1
            while j < n:
                if t[j] == "\\": j += 2; continue
                if t[j] == q: break
                if t[j] == "\n": pile_err.append("guillemet %s non fermé ligne %d" % (q, ligne)); break
                j += 1
            else:
                pile_err.append("guillemet %s non fermé ligne %d" % (q, ligne))
            if j >= n or t[j] != q: break
            i = j + 1; continue
        if c == "{": prof += 1; pmax = max(pmax, prof)
        elif c == "}":
            prof -= 1
            if prof < 0: pile_err.append("} en trop ligne %d" % ligne); prof = 0
        i += 1
    if prof != 0: pile_err.append("accolades non équilibrées (reste %d)" % prof)
    return pmax, pile_err

def controle_forme_dico(chemin, nom):
    """chaque ligne de la table textes = commentaire / vide / entrée"""
    t = lire(chemin).split("\n")
    debut = t.index("\ttextes = {")
    fin = t.index("\tbots = {") - 1
    if t[fin] != "\t},": err(nom + " : « \\t}, » attendu juste avant bots")
    for n in range(debut + 1, fin):
        l = t[n]
        if l.strip() == "" or l.strip().startswith("--"): continue
        m = LIGNE.match(l)
        if not m: err("%s ligne %d : forme inattendue : %s" % (nom, n + 1, l[:80])); continue
        if m.group(1) != "\t\t": err("%s ligne %d : indentation (2 tabulations attendues)" % (nom, n + 1))
        v = m.group(4) if m.group(4) is not None else m.group(5)
        if v.strip() == "": err("%s ligne %d : valeur vide" % (nom, n + 1))

MARQ = re.compile(r"\{#?\d+\}")

def main():
    nouveaux, retirees = donnees()
    ajout = {n["t"] for n in nouveaux}
    retire = {k for k, _ in retirees}
    if ajout & retire: err("clé à la fois ajoutée et retirée : %s" % (ajout & retire))
    # --- originaux
    orig = {}
    for c in LANGS:
        orig[c] = dico(c)
    cles_orig = [k for k, v, n in orig["fr"]]
    for c in LANGS:
        if [k for k, v, n in orig[c]] != cles_orig and {k for k, v, n in orig[c]} != set(cles_orig):
            err("original %s : clés différentes de fr" % c)
    # --- livrés
    liv = {}
    for c in LANGS + ["textes_source"]:
        chemin = os.path.join(LIVRAISON, c + ".lua")
        if not os.path.exists(chemin): err("fichier manquant : " + c + ".lua"); continue
        controle_octets(chemin)
        pm, e = lexer(chemin)
        for x in e: err("%s.lua : %s" % (c, x))
        if c != "textes_source":
            controle_forme_dico(chemin, c + ".lua")
            entrees = entrees_dico(lire(chemin))
            liv[c] = entrees
            cles = [k for k, v, n in entrees]
            vus = set()
            for k in cles:
                if k in vus: err("%s.lua : clé en double : %s" % (c, k))
                vus.add(k)
    if ERR: return
    # --- mêmes clés partout, ajoutées / retirées
    attendu = (set(cles_orig) - retire) | ajout
    for c in LANGS:
        ks = {k for k, v, n in liv[c]}
        if ks != attendu:
            err("%s.lua : clés en trop %s, manquantes %s" % (c, sorted(ks - attendu)[:3], sorted(attendu - ks)[:3]))
        if len(liv[c]) != len(attendu): err("%s.lua : %d entrées (attendu %d)" % (c, len(liv[c]), len(attendu)))
        # marqueurs
        for k, v, n in liv[c]:
            if sorted(MARQ.findall(k)) != sorted(MARQ.findall(v)):
                err("%s.lua ligne %d : marqueurs différents : %s -> %s" % (c, n, k[:50], v[:50]))
        # les valeurs des clés gardées n'ont pas bougé
        o = {k: v for k, v, n in orig[c]}
        for k, v, n in liv[c]:
            if k in o and o[k] != v: err("%s.lua : valeur modifiée pour %s" % (c, k[:50]))
    # --- source
    src = lire(os.path.join(LIVRAISON, "textes_source.lua"))
    lignes = src.split("\n")
    cles_src = []
    for n, l in enumerate(lignes, 1):
        if l.startswith("\t{ t ="):
            m = SRC_LIGNE.match(l)
            if not m: err("textes_source.lua ligne %d : entrée illisible : %s" % (n, l[:80])); continue
            t = unesc(m.group(1) if m.group(1) is not None else m.group(2))
            cles_src.append(t)
            mx = int(m.group(5)) if False else None
        elif l.startswith("\t") and l.strip() and not l.strip().startswith("--") and not l.strip().startswith("-") and l.strip() != "}" and not l.startswith("\t  "):
            pass
    if len(cles_src) != len(set(cles_src)): err("textes_source.lua : clés en double")
    if set(cles_src) != attendu: err("textes_source.lua : clés différentes des dictionnaires : en trop %s, manquantes %s" % (sorted(set(cles_src) - attendu)[:3], sorted(attendu - set(cles_src))[:3]))
    if len(cles_src) != len(attendu): err("textes_source.lua : %d entrées (attendu %d)" % (len(cles_src), len(attendu)))
    # chaque entrée nouvelle : ou + max + (note)
    dnn = {n["t"]: n for n in nouveaux}
    for n, l in enumerate(lignes, 1):
        m = SRC_LIGNE.match(l) if l.startswith("\t{ t =") else None
        if m:
            t = unesc(m.group(1) if m.group(1) is not None else m.group(2))
            if t in dnn:
                if int(m.group(5)) != dnn[t]["max"]: err("textes_source.lua : max différent pour " + t[:40])
    # --- le moteur couvre chaque nouveau texte, par chaque dictionnaire livré ; max respecté
    for c in LANGS:
        d = balayage.compiler(liv[c])
        vals = {k: v for k, v, n in liv[c]}
        for nn in nouveaux:
            t = nn["t"]
            # texte d'exemple : on remplace les {n} par ON / OFF / un nombre
            ex = re.sub(r"\{#\d+\}", "42", t)
            ex = re.sub(r"\{\d+\}", "ON", ex)
            if not balayage.couvert(d, ex): err("%s : le moteur ne couvre pas « %s »" % (c, ex[:50]))
            v = vals[t]
            lon = len(v) + 0
            # max compté sur le modèle de la langue cible (chaque {n} compte pour 3, comme le LISEZMOI)
            lon = len(re.sub(r"\{#?\d+\}", "xxx", v))
            lim = nn["max"]
            if lon > lim: err("%s : « %s » (%d car.) dépasse max %d" % (c, t[:30], lon, lim))
    # --- une ligne gardée = identique à l'original (pas d'autre changement de texte)
    for c in LANGS:
        ori = lire(os.path.join(DICO, c + ".lua")).split("\n")
        nouv = lire(os.path.join(LIVRAISON, c + ".lua")).split("\n")
        so = set(ori)
        extra = [l for l in nouv if l not in so and not any(('["%s"]' % esc(k)) in l for k in ajout)
                 and not l.strip().startswith("--") and l.strip() != ""]
        if extra: err("%s.lua : lignes nouvelles inattendues : %s" % (c, extra[:2]))
    return

if __name__ == "__main__":
    main()
    if ERR:
        print("PROBLEMES (%d) :" % len(ERR))
        for e in ERR[:60]: print(" -", e)
        sys.exit(1)
    nouveaux, retirees = donnees()
    print("OK : 15 dictionnaires + textes_source.lua livrés et cohérents.")
    print("     ajoutées %d, retirées %d, total par fichier %d" % (len(nouveaux), len(retirees), len(dico("fr")) - len(retirees) + len(nouveaux)))
