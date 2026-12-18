# -*- coding: utf-8 -*-
"""Contrôle des fichiers livrés par generer_v5.py. Usage : python -I verifier_v5.py [--src]
Sans option : contrôle ../livraison/*.lua ; avec --src : contrôle les fichiers réellement installés dans src/ et docs/traduction/.
Compare toujours aux ORIGINAUX sauvés dans ../livraison/avant_v5/.
  1. octets : UTF-8 sans BOM, LF, une seule fin de ligne finale ;
  2. lexer Lua (guillemets, commentaires, accolades) ; forme de chaque ligne de la table textes ;
  3. aucune clé en double ; les 15 dictionnaires ont EXACTEMENT les mêmes clés = (clés de fr avant) + (clés nouvelles) ;
  4. marqueurs {n} / {#n} identiques entre la clé et chaque valeur ; valeur non vide ;
  5. les valeurs des clés d'avant n'ont pas bougé ; aucune ligne inattendue ;
  6. textes_source.lua : entrées lisibles, sans doublon, avec ou + max ; clés nouvelles présentes ;
  7. le moteur (même logique que Traduction.lua) traduit chaque nouveau texte d'exemple avec chaque dictionnaire ;
  8. longueur <= max conseillé (avertissement seulement : le moteur rétrécit le texte)."""
import sys, os, re, glob, importlib.util
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from lualib import *
import balayage
import verifier as V
import generer_v5 as G

LIV = os.path.normpath(os.path.join(ICI, "..", "livraison"))
AVANT = os.path.join(LIV, "avant_v5")
ERR, AVERT = [], []
def err(m): ERR.append(m)

def octets(chemin, ori):
    b = open(chemin, "rb").read()
    nom = os.path.basename(chemin)
    if b.startswith(b"\xef\xbb\xbf"): err(nom + " : BOM")
    if b"\r" in b: err(nom + " : retours chariot CR")
    try: b.decode("utf-8")
    except Exception as e: err(nom + " : pas de l'UTF-8 : %s" % e)
    o = open(ori, "rb").read()
    if o.endswith(b"\n") != b.endswith(b"\n") or b.endswith(b"\n\n"): err(nom + " : fin de fichier différente de l'original")

def main(src):
    nouveaux, ordre, titres = G.charger()
    err_d = G.verifier_donnees(nouveaux)
    for e in err_d: err("données : " + e)
    cles_nouvelles = {n["t"] for n in nouveaux}
    orig = {c: entrees_dico(lire(os.path.join(AVANT, c + ".lua"))) for c in LANGS}
    cles_fr_avant = [k for k, v, n in orig["fr"]]
    attendu = set(cles_fr_avant) | cles_nouvelles
    liv = {}
    for c in LANGS:
        chemin = os.path.join(DICO, c + ".lua") if src else os.path.join(LIV, c + ".lua")
        octets(chemin, os.path.join(AVANT, c + ".lua"))
        pm, e = V.lexer(chemin)
        for x in e: err("%s.lua : %s" % (c, x))
        V.ERR = ERR  # même liste
        V.controle_forme_dico(chemin, c + ".lua")
        entrees = entrees_dico(lire(chemin))
        liv[c] = entrees
        cles = [k for k, v, n in entrees]
        if len(cles) != len(set(cles)): err("%s.lua : clés en double : %s" % (c, sorted({k for k in cles if cles.count(k) > 1})[:3]))
        ks = set(cles)
        if ks != attendu: err("%s.lua : en trop %s, manquantes %s" % (c, sorted(ks - attendu)[:3], sorted(attendu - ks)[:3]))
        for k, v, n in entrees:
            if sorted(V.MARQ.findall(k)) != sorted(V.MARQ.findall(v)): err("%s.lua l.%d : marqueurs différents : %s -> %s" % (c, n, k[:50], v[:50]))
            if not v.strip(): err("%s.lua l.%d : valeur vide" % (c, n))
        o = {k: v for k, v, n in orig[c]}
        for k, v, n in entrees:
            if k in o and o[k] != v: err("%s.lua : valeur modifiée pour %s" % (c, k[:50]))
        # anciennes clés toutes gardées
        manq = [k for k in o if k not in ks]
        if manq: err("%s.lua : clés d'avant perdues : %s" % (c, manq[:3]))
    # nombre d'entrées
    nb = {c: len(liv[c]) for c in LANGS}
    if len(set(nb.values())) != 1: err("nombres d'entrées différents : %s" % nb)
    # source
    chemin_src = SRC if src else os.path.join(LIV, "textes_source.lua")
    octets(chemin_src, os.path.join(AVANT, "textes_source.lua"))
    pm, e = V.lexer(chemin_src)
    for x in e: err("textes_source.lua : %s" % x)
    cles_src, ent_src = [], {}
    for n, l in enumerate(lire(chemin_src).split("\n"), 1):
        if l.startswith("\t{ t ="):
            m = SRC_LIGNE.match(l)
            if not m: err("textes_source.lua l.%d : entrée illisible : %s" % (n, l[:80])); continue
            t = unesc(m.group(1) if m.group(1) is not None else m.group(2))
            cles_src.append(t); ent_src[t] = int(m.group(5))
    if len(cles_src) != len(set(cles_src)): err("textes_source.lua : clés en double")
    for t in cles_nouvelles:
        if t not in ent_src: err("textes_source.lua : nouvelle clé absente : " + t[:50])
    d_sans_s = sorted(attendu - set(cles_src)); s_sans_d = sorted(set(cles_src) - attendu)
    # moteur + longueurs
    for c in LANGS:
        d = balayage.compiler(liv[c])
        vals = {k: v for k, v, n in liv[c]}
        for nn in nouveaux:
            t = nn["t"]
            if c not in G.langues_de(nn): continue
            ex = re.sub(r"\{#\d+\}", "42", t); ex = re.sub(r"\{\d+\}", "ON", ex)
            if not balayage.couvert(d, ex): err("%s : le moteur ne couvre pas « %s »" % (c, ex[:50]))
            v = vals[t]
            lon = len(re.sub(r"\{#?\d+\}", "xxx", v))
            if lon > nn["max"]: AVERT.append("%s : « %s » (%d car.) dépasse max %d" % (c, t[:30], lon, nn["max"]))
    # clés des nouvelles traductions identiques à l'anglais (sauf cas voulus)
    ident = []
    for nn in nouveaux:
        for c in G.langues_de(nn):
            if nn["tr"] and {G.code_langue(k): v for k, v in nn["tr"].items()}.get(c) == nn["t"]: ident.append((c, nn["t"]))
    return nb, d_sans_s, s_sans_d, ident, len(nouveaux), len(cles_src)

if __name__ == "__main__":
    nb, d_sans_s, s_sans_d, ident, nn, ns = main("--src" in sys.argv)
    print("entrées par dictionnaire :", set(nb.values()), "| entrées textes_source :", ns)
    print("clés des dictionnaires absentes de textes_source (%d) : %s" % (len(d_sans_s), d_sans_s[:6]))
    print("clés de textes_source absentes des dictionnaires (%d) : %s" % (len(s_sans_d), s_sans_d[:6]))
    print("traductions identiques à l'anglais (voulu ?) : %d ; clés : %s" % (len(ident), sorted({t for c, t in ident})[:12]))
    if AVERT: print("avertissements de longueur (%d) :" % len(AVERT)); [print("  ~", a) for a in AVERT[:12]]
    if ERR:
        print("PROBLEMES (%d) :" % len(ERR))
        for e in ERR[:60]: print(" -", e)
        sys.exit(1)
    print("OK : tout est cohérent.")
