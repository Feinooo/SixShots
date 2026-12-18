# -*- coding: utf-8 -*-
"""Contrôle de ReplicatedFirst/ChargementLangue.client.lua : Luau « lu » à la main (pas d'interpréteur ici)."""
import sys, os, re
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import verifier as V
F = os.path.normpath(os.path.join(ICI, "..", "..", "..", "..", "src", "ReplicatedFirst", "ChargementLangue.client.lua"))
pm, e = V.lexer(F)
print("lexer (guillemets, commentaires, accolades) :", "OK" if not e else e)
t = open(F, "rb").read().decode("utf-8")
print("fins de ligne CRLF seulement :", "\r\n" in t and t.count("\n") == t.count("\r\n"), "| BOM :", t.startswith("\ufeff"))
t = t.replace("\r\n", "\n")
bloc = t[t.index("local TEXTES = {"):t.index("local function langueDuCompte()")]
mots = re.search(r"local MOTS = \{(.*?)\n\t?\}", t, re.S).group(1)
codes_mots = re.findall(r'(?:\["([a-z\-]+)"\]|\b([a-z]{2})\b)\s*=\s*"', mots)
codes_mots = sorted({a or b for a, b in codes_mots})
# découpe par langue (clés au niveau 1 de la table)
langs = re.findall(r'^\t(?:\["([a-z\-]+)"\]|([a-z]{2})) = \{$', bloc, re.M)
langs = [a or b for a, b in langs]
print("langues dans TEXTES (%d) :" % len(langs), langs)
print("MOTS couvre les mêmes codes :", sorted(langs) == codes_mots, "(MOTS : %d)" % len(codes_mots))
problemes = []
for i, l in enumerate(langs):
    deb = re.search(r'^\t(?:\["%s"\]|%s) = \{$' % (l, l), bloc, re.M).start()
    fin = bloc.index("\n\t},", deb)
    b = bloc[deb:fin]
    for cle in ("badgeNoel", "badgeBase", "labelAstuce"):
        m = re.search(r'\b%s = "([^"]+)"' % cle, b)
        if not m: problemes.append("%s : %s manquant" % (l, cle))
    et = re.search(r"etapes = \{(.*?)\}", b, re.S)
    n_et = len(re.findall(r'"((?:[^"\\]|\\.)*)"', et.group(1))) if et else 0
    am = re.search(r"astuces = \{(.*?)\n\t\t\}", b, re.S)
    ast = re.findall(r'"((?:[^"\\]|\\.)*)"', am.group(1)) if am else []
    lon_max = max((len(a) for a in ast), default=0)
    print("  %-6s etapes=%d astuces=%d  astuce la plus longue=%3d car." % (l, n_et, len(ast), lon_max))
    if n_et != 6: problemes.append("%s : %d étapes" % (l, n_et))
    if len(ast) != 6: problemes.append("%s : %d astuces" % (l, len(ast)))
    cjk = l in ("ja", "ko", "zh-cn", "zh-tw")
    for a in ast:
        if len(a) > (60 if cjk else 120): problemes.append("%s : astuce trop longue (%d) : %s" % (l, len(a), a[:40]))
    if l in ("th",):
        for a in ast:
            if len(a) > 80: problemes.append("th : astuce longue (%d)" % len(a))
print("PROBLEMES :", problemes or "aucun")
print("table.clone / UITextSizeConstraint présents :", "table.clone(pack.astuces" in t, "UITextSizeConstraint" in t)
print("accolades du fichier équilibrées (lexer) :", not e)
