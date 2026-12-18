# -*- coding: utf-8 -*-
"""Remplace la table TEXTES de ReplicatedFirst/ChargementLangue.client.lua par chargement/textes_chargement.lua.txt
et applique les 3 petits changements de code (astuce d'hiver retirée hors événement, mot de l'astuce qui rétrécit).
Part TOUJOURS de ChargementLangue.avant_v5.lua.txt (copie de l'original) : relançable sans rien casser."""
import os, io, re
ICI = os.path.dirname(os.path.abspath(__file__))
CIBLE = os.path.normpath(os.path.join(ICI, "..", "..", "..", "..", "src", "ReplicatedFirst", "ChargementLangue.client.lua"))
avant = open(os.path.join(ICI, "ChargementLangue.avant_v5.lua.txt"), "rb").read().decode("utf-8")
crlf = "\r\n" in avant
t = avant.replace("\r\n", "\n")
bloc = open(os.path.join(ICI, "textes_chargement.lua.txt"), "rb").read().decode("utf-8").replace("\r\n", "\n")
a = t.index("local TEXTES = {")
b = t.index("local function langueDuCompte()")
t = t[:a] + bloc + "\n" + t[b:]

def une_fois(t, ancien, nouveau):
    assert t.count(ancien) == 1, ancien
    return t.replace(ancien, nouveau)

t = une_fois(t, "\tlocal listeAstuces = pack.astuces or TEXTES.en.astuces\n",
 "\t-- (2026-12-18) l'astuce n° 6 (événement d'hiver, Hollyquill) n'a de sens que pendant l'événement : on la retire ensuite\n"
 "\tlocal listeAstuces = table.clone(pack.astuces or TEXTES.en.astuces)\n"
 "\tif not noelActif and #listeAstuces >= 6 then table.remove(listeAstuces, 6) end\n")
t = une_fois(t, "\tlblTag.TextSize = 14\n",
 "\tlblTag.TextSize = 14\n"
 "\tlblTag.TextScaled = true -- (2026-12-18) mot long (CONSIGLIO, WSKAZÓWKA...) : il rétrécit pour tenir dans la pastille\n"
 "\tlocal limTag = Instance.new(\"UITextSizeConstraint\")\n"
 "\tlimTag.MaxTextSize = 14\n"
 "\tlimTag.MinTextSize = 8\n"
 "\tlimTag.Parent = lblTag\n")
t = une_fois(t, "\t  - astuces de combat rotatives dans la langue du compte (16 langues prises en charge).\n",
 "\t  - astuces de combat rotatives dans la langue du compte (16 langues prises en charge) ;\n"
 "\t    (2026-12-18) les 16 langues ont les mêmes 6 astuces, toutes vérifiées dans le code (voir le bloc TEXTES) ;\n"
 "\t    l'astuce d'hiver (n° 6) n'est montrée que pendant l'événement.\n")
if crlf: t = t.replace("\n", "\r\n")
open(CIBLE, "wb").write(t.encode("utf-8"))
print("OK", CIBLE, "CRLF" if crlf else "LF")
