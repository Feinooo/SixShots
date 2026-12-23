# -*- coding: utf-8 -*-
"""
Fige l'état ACTUEL du jeu : lit src/ReplicatedStorage/LobbyCommun.lua et écrit entrees_avant.json (à côté).
À lancer AVANT de modifier LobbyCommun (déjà fait le 2026-12-23) ; ne pas relancer après l'intégration.
"""
import json, os, re, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import lua_mini as L

SRC = open(os.path.join(ICI, "..", "..", "src", "ReplicatedStorage", "LobbyCommun.lua"), encoding="utf-8").read()
env = {**L.env_passe(), "entrees": L.entrees, "lot": lambda a: {"id": a[0], "rarete": a[1], "r": a[2]}}
for nom in ("PEU_COMMUNS", "RARES", "EPIQUES", "MYTHIQUES"):
    env[nom] = L.lire(SRC, f"local {nom} = ", env)
groupes = {n: env[n] for n in ("PEU_COMMUNS", "RARES", "EPIQUES", "MYTHIQUES")}
rar = {r["id"]: {"rang": i + 1, "direct": r.get("direct"), "vente": r.get("vente"), "doublon": r.get("doublon"), "prixEq": r.get("prixEq")}
       for i, r in enumerate(L.lire(SRC, "C.RARETES = ", env))}
objets = {o["id"]: {"rarete": o["rarete"], "source": o["source"]} for o in L.lire(SRC, "C.OBJETS = ", env)
          if o.get("source") != "couleur" and o.get("type") == "sheriff"}
lots = {l["id"]: {"rarete": l["rarete"], "r": l["r"]} for l in L.lire(SRC, "C.LOTS = ", env)}
caisses = {c["id"]: {"nom": c["nom"], "prix": c.get("prix"), "chances": c["chances"], "fixe": c.get("fixe", {}), "objets": c["objets"],
                     "accroche": c.get("accroche")} for c in L.lire(SRC, "C.CAISSES = ", env)}
passe = {"F": L.lire(SRC, "C.PASSE.GRATUIT = ", env), "P": L.lire(SRC, "C.PASSE.PREMIUM = ", env)}
robux = {m.group(1): int(m.group(2)) for m in re.finditer(r'cle = "(\w+)"[^\n]*?robux = (\d+)', SRC) if not m.group(1).startswith("COULEUR")}
packs = {m.group(1): int(m.group(2)) for m in re.finditer(r'cle = "(COINS_\w+)"[^\n]*?[ {]n = (\d+)', SRC)}
eco = {k: int(re.search(rf"\b{k} = (\d+)", SRC).group(1)) for k in ("PIECES_PREMIUM_DOUBLE", "PIECES_PALIER_EN_TROP", "PIECES_PAR_ROBUX", "XP_BONUS", "BONUS_PIECES")}
res = {"groupes": groupes, "raretes": rar, "objets": objets, "lots": lots, "caisses": caisses, "passe": passe, "robux": robux, "packs": packs, "eco": eco}
json.dump(res, open(os.path.join(ICI, "entrees_avant.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(objets), "skins", len(lots), "lots", list(caisses), len(passe["F"]), len(passe["P"]))
print(robux, packs, eco)
