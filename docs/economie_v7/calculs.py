# -*- coding: utf-8 -*-
"""
SIX SHOTS - économie v7 : tous les calculs (exacts + grands tirages). Lit entrees_avant.json (le jeu avant), proposition.json
(caisses proposées) et passe_propose.lua (passe proposé). Écrit resultats.txt et tableau_passe.md, rien d'autre.
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I calculs.py
"""
import copy, json, os, sys, time
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import lua_mini as L

lire = lambda n: open(os.path.join(ICI, n), encoding="utf-8").read()
AV, PR = json.loads(lire("entrees_avant.json")), json.loads(lire("proposition.json"))
RAR, ROBUX, PACKS, ECO, LOTS = AV["raretes"], AV["robux"], AV["packs"], AV["eco"], {k: v for k, v in AV["lots"].items()}
RANGS = ["LIMITED", "MYTHIC", "LEGENDARY", "EPIC", "RARE", "UNCOMMON", "COMMON"]
rng = np.random.default_rng(20261223)
N = 2_000_000
sorties, echecs = [], []
t0 = time.time()


def dire(s=""):
    sorties.append(s)


def titre(s):
    dire(); dire("=" * 110); dire(s); dire("=" * 110)


def verifier(nom, ok, detail=""):
    dire(f"  [{'OK' if ok else 'ECHEC'}] {nom}" + (f" : {detail}" if detail else ""))
    if not ok:
        echecs.append(nom)


def f(x, d=4):
    return f"{x:.{d}f}".rstrip("0").rstrip(".") if d else f"{x:.0f}"


def esp(x):
    return f"{x:,.0f}".replace(",", " ")


# ---------------------------------------------------------------------------------------- versions du jeu
def version(cle):
    """cle = 'avant' | 'A' | 'B' -> { rarete par skin, caisses }"""
    r = {i: o["rarete"] for i, o in AV["objets"].items()}
    c = copy.deepcopy(AV["caisses"])
    if cle != "avant":
        r.update(PR["raretes_changees"])
        g = PR["groupes"]
        for cid, t in PR[cle].items():
            anciens = c[cid]["objets"]
            nouv = []
            for e in anciens:   # mêmes entrées qu'avant ; les 4 MYTHIC et les LEGENDARY sont remplacés à leur place
                if e in AV["groupes"]["MYTHIQUES"]:
                    if e == AV["groupes"]["MYTHIQUES"][0]:
                        nouv += g["MYTHIQUES"]
                elif e == "Gaia":
                    nouv += g["LEGENDAIRES"]
                elif e != "Mosquito":
                    nouv.append(e)
            c[cid] = dict(c[cid], chances=t["chances"], fixe=t.get("fixe", {}), objets=nouv)
    return {"rarete": r, "caisses": c}


V = {k: version(k) for k in ("avant", "B", "A")}


def rar(v, e):
    return LOTS[e]["rarete"] if e in LOTS else V[v]["rarete"][e]


# ---------------------------------------------------------------------------------------- C.chances, ligne pour ligne
def chances(v, cid, luck=1, indispo=()):
    c = V[v]["caisses"][cid]
    par = {}
    for e in c["objets"]:
        if e in LOTS or e not in indispo:
            par.setdefault(rar(v, e), []).append(e)
    total = sum(p for r, p in c["chances"].items() if r in par)
    part = {r: c["chances"].get(r, 0) * 100 / total for r in par}
    fixe = c["fixe"]
    somme = {r: sum(fixe[e] * 100 / total for e in l if e in fixe) for r, l in par.items()}
    libres = {r: sum(1 for e in l if e not in fixe) for r, l in par.items()}
    avec = [r for r in part if libres[r] > 0]
    if avec:
        commune = min(avec, key=lambda r: RAR[r]["rang"])
        for r in list(part):
            if libres[r] == 0 and part[r] > somme[r]:
                part[commune] += part[r] - somme[r]
                part[r] = somme[r]
    sans = dict(part)
    if luck > 1:
        plus = 0.0
        for r in part:
            if RAR[r]["rang"] >= 5:
                plus += part[r] * (luck - 1)
                part[r] *= luck
        for r in sorted((r for r in part if RAR[r]["rang"] < 5), key=lambda r: RAR[r]["rang"]):
            pris = min(plus, part[r]); part[r] -= pris; plus -= pris
        if plus > 1e-9:
            s = sum(part.values()); part = {r: p * 100 / s for r, p in part.items()}
    res = {}
    for r, l in par.items():
        k = part[r] / sans[r] if sans[r] > 0 else 0
        for e in l:
            if e not in fixe:
                res[e] = max(0, part[r] - somme[r] * k) / libres[r]
            elif libres[r] > 0:
                res[e] = fixe[e] * 100 / total * k
            else:
                res[e] = part[r] * (fixe[e] * 100 / total) / somme[r]
    return res


def par_rarete(v, ch):
    res = {}
    for e, p in ch.items():
        res[rar(v, e)] = res.get(rar(v, e), 0) + p
    return res


# valeur moyenne d'UNE ouverture (les caisses gagnées sont ouvertes à leur tour)
#   revente : pièces + chaque skin vendu (joueur qui possède DÉJÀ TOUT : le pire cas)
#   direct  : pièces + chaque skin à son prix du « skin shop » (Hollyquill, invendable, compte 0)
def valeur(v, cid, luck=1, mode="revente", indispo=()):
    x = 0.0
    for e, p in chances(v, cid, luck, indispo).items():
        if e in LOTS:
            r = LOTS[e]["r"]
            y = r["n"] if r["t"] == "pieces" else valeur(v, r["id"], luck, mode, indispo) if r["t"] == "caisse" else 0
        else:
            y = RAR[rar(v, e)]["vente" if mode == "revente" else "direct"] or 0
        x += p / 100 * y
    return x


VENDUES = ["Outlaw", "Bounty", "Vault", "Noel"]
CHANGEES = ["Bounty", "Vault", "Noel", "NoelX2"]
TOUTES = ["Starter", "Outlaw", "Bounty", "Vault", "Noel", "NoelX2", "Premiere"]
PRIX = {c: AV["caisses"][c]["prix"] for c in TOUTES}
RS = {"Outlaw": ROBUX["CAISSE_OUTLAW"], "Bounty": ROBUX["CAISSE_BOUNTY"], "Vault": ROBUX["CAISSE_VAULT"], "Noel": ROBUX["CAISSE_NOEL"]}

dire("SIX SHOTS - ÉCONOMIE V7 - RÉSULTATS (écrit par calculs.py ; ne pas modifier à la main)")

titre("1. CHANCES PAR RARETÉ, sans luck puis luck x2")
for v, nom in (("avant", "AVANT"), ("B", "PROPOSITION (B : parts par rareté inchangées)"), ("A", "VARIANTE (A : chaque légendaire garde sa chance)")):
    dire(); dire(f"--- {nom} ---")
    dire(f"{'caisse':<10}{'luck':>5}" + "".join(f"{r:>11}" for r in RANGS) + f"{'total':>9}")
    for cid in CHANGEES:
        for luck in (1, 2):
            pr = par_rarete(v, chances(v, cid, luck))
            dire(f"{cid:<10}{'x' + str(luck):>5}" + "".join(f"{f(pr[r]) if r in pr else '-':>11}" for r in RANGS) + f"{f(sum(pr.values()), 9):>9}")

titre("2. CHANCE DE CHAQUE ENTRÉE (en %) : avant x1 / B x1 / B x2 / A x1 / A x2")
for cid in CHANGEES:
    dire(); dire(cid)
    cols = [chances("avant", cid), chances("B", cid), chances("B", cid, 2), chances("A", cid), chances("A", cid, 2)]
    vus = {}
    for e in list(cols[1]):
        cle = (rar("B", e), tuple(f(c.get(e, 0)) for c in cols), rar("avant", e) if e != "Pirate" else "-")
        vus.setdefault(cle, []).append(e)
    for (r, vals, ra), l in sorted(vus.items(), key=lambda x: (-RAR[x[0][0]]["rang"], x[1])):
        dire(f"   {r:<10}" + "".join(f"{x:>10}" for x in vals) + "   " + ", ".join(l) + (f"   (avant {ra})" if ra != r else ""))

titre("3. CONTRÔLES DES CAISSES (toutes, luck 1 / 1,5 / 2, avec et sans Pirate installé, avec et sans HOLLYQUILL)")
CAS = {"normal": (), "Pirate pas encore installé": ("Pirate",), "HOLLYQUILL épuisé": ("Hollyquill",), "les deux": ("Pirate", "Hollyquill")}
for v in ("B", "A"):
    dire(f"--- {v} ---")
    ok100 = okneg = okrgx = okmy = True
    for cid in TOUTES:
        for ind in CAS.values():
            for luck in (1, 1.5, 2):
                ch = chances(v, cid, luck, ind)
                ok100 &= abs(sum(ch.values()) - 100) < 1e-9
                okneg &= min(ch.values()) >= 0
                my = [p for e, p in ch.items() if rar(v, e) == "MYTHIC"]
                le = [p for e, p in ch.items() if rar(v, e) == "LEGENDARY"]
                if my and le:
                    okmy &= max(my) < min(le)
                    pr = par_rarete(v, ch); okmy &= pr["MYTHIC"] < pr["LEGENDARY"]
    verifier("chaque caisse fait 100 % dans tous les cas", ok100)
    verifier("aucune chance négative", okneg)
    verifier("un MYTHIC est toujours plus rare qu'un LEGENDARY (par skin ET par rareté)", okmy)
    for cid, e, x in (("Bounty", "RGX_Green", 4.5), ("Vault", "RGX_Green", 10), ("Noel", "Hollyquill", 0.2), ("NoelX2", "Hollyquill", 0.4)):
        a, b = chances(v, cid)[e], chances(v, cid, 2)[e]
        verifier(f"{e} dans {cid}", abs(a - x) < 1e-12 and abs(b - 2 * x) < 1e-12, f"{a:.6f} % ; luck x2 {b:.6f} %")
        if e == "RGX_Green":
            verifier(f"{e} dans {cid}, Pirate pas installé", abs(chances(v, cid, 1, ('Pirate',))[e] - x) < 1e-12)
dire()
for cid in ("Bounty", "Vault", "Noel", "NoelX2"):
    dire(f"Pirate pas encore installé, {cid} : Gaia et Water Gun {f(chances('B', cid, 1, ('Pirate',))['Gaia'])} % chacun")
dire()
dire("HOLLYQUILL épuisé : où va sa part (B, par rareté)")
for cid in ("Noel", "NoelX2"):
    for luck in (1, 2):
        pr = par_rarete("B", chances("B", cid, luck, ("Hollyquill",)))
        dire(f"   {cid:<8}x{luck}  " + "  ".join(f"{r} {f(pr[r])}" for r in RANGS if r in pr))

titre("4. REVENDRE : pièces rendues par caisse à un joueur qui possède DÉJÀ TOUT (le pire cas), et valeur « skin shop »")
dire(f"{'caisse':<10}{'prix':>8}" + "".join(f"{n:>16}" for n in ("avant x1", "avant x2", "B x1", "B x2", "A x1", "A x2")) + f"{'skin shop B x1':>17}{'B x2':>10}")
for cid in ["Starter"] + VENDUES + ["NoelX2"]:
    p = PRIX[cid]
    cel = []
    for v in ("avant", "B", "A"):
        for luck in (1, 2):
            x = valeur(v, cid, luck)
            cel.append(f"{x:.0f}" + (f" ({x / p * 100:.0f} %)" if p else ""))
    dire(f"{cid:<10}{esp(p) if p else '-':>8}" + "".join(f"{x:>16}" for x in cel) + f"{valeur('B', cid, 1, 'direct'):>17.0f}{valeur('B', cid, 2, 'direct'):>10.0f}")
for v in ("B", "A"):
    pire = max((valeur(v, c, l, "revente", i) / PRIX[c], c, l) for c in VENDUES for l in (1, 2) for i in CAS.values())
    verifier(f"{v} : la revente ne dépasse jamais le prix de la caisse", pire[0] < 1, f"pire cas {pire[0] * 100:.1f} % ({pire[1]}, luck x{pire[2]})")
    # cas extrême : même la MEILLEURE entrée vendable de la caisse contre le prix
    for c in VENDUES:
        m = max((RAR[rar(v, e)]["vente"] or 0) for e in V[v]["caisses"][c]["objets"] if e not in LOTS)
        if v == "B":
            dire(f"       {c} : meilleur doublon = {m} pièces pour une caisse à {PRIX[c]}")


# ---------------------------------------------------------------------------------------- grands tirages
def tirer(ch, n):
    noms = list(ch)
    cum = np.cumsum([ch[e] for e in noms]) / sum(ch.values()); cum[-1] = 1.0
    return noms, np.searchsorted(cum, rng.random(n), side="right")


def revente_mc(v, cid, luck, n):
    noms, idx = tirer(chances(v, cid, luck), n)
    val = np.array([(LOTS[e]["r"]["n"] if e in LOTS and LOTS[e]["r"]["t"] == "pieces" else 0) if e in LOTS else RAR[rar(v, e)]["vente"] or 0 for e in noms], float)
    r = val[idx]
    for i, e in enumerate(noms):
        if e in LOTS and LOTS[e]["r"]["t"] == "caisse":
            m = np.flatnonzero(idx == i)
            if len(m):
                r[m] = revente_mc(v, LOTS[e]["r"]["id"], luck, len(m))[0]
    return r, noms, idx


titre(f"5. GRANDS TIRAGES de la proposition B : {esp(N)} ouvertures par ligne")
dire("écart = plus grand écart entre tirage et chance affichée (en points de %) ; sigmas = le même en écarts-types (normal : < 4,5)")
pire = 0
for cid in TOUTES:
    for luck in (1, 2):
        ch = chances("B", cid, luck)
        r, noms, idx = revente_mc("B", cid, luck, N)
        fr = np.bincount(idx, minlength=len(noms)) / N * 100
        p = np.array([ch[e] for e in noms])
        with np.errstate(divide="ignore", invalid="ignore"):
            z = np.where(p > 0, np.abs(fr - p) / np.sqrt(p * (100 - p) / N), 0)
        pire = max(pire, z.max())
        sp = [e for e in ("RGX_Green", "Hollyquill", "Mosquito", "WaterGun", "Pirate") if e in noms]
        dire(f"  {cid:<9}x{luck}  écart {np.abs(fr - p).max():.4f}  sigmas {z.max():.2f}  revente {r.mean():.0f} (exact {valeur('B', cid, luck):.0f})  "
             + "  ".join(f"{e} {fr[noms.index(e)]:.3f}/{ch[e]:.3f}" for e in sp))
verifier("les tirages donnent les chances affichées", pire < 4.5, f"pire écart {pire:.2f} sigmas")


def joueur_neuf(v, cid, luck, k, n):
    """n joueurs partis de zéro ouvrent k caisses : pièces des doublons vendus / prix payé."""
    noms = [e for e in V[v]["rarete"]]
    pos = {e: i for i, e in enumerate(noms)}
    vente = np.array([RAR[V[v]["rarete"][e]]["vente"] or 0 for e in noms], float)
    compte, pieces = np.zeros((n, len(noms)), int), np.zeros(n)

    def ouvrir(c, qui):
        ids, idx = tirer(chances(v, c, luck), len(qui))
        for i, e in enumerate(ids):
            q = qui[idx == i]
            if not len(q):
                continue
            if e in LOTS:
                r = LOTS[e]["r"]
                if r["t"] == "pieces":
                    np.add.at(pieces, q, r["n"])
                elif r["t"] == "caisse":
                    ouvrir(r["id"], q)
            else:
                np.add.at(compte, (q, pos[e]), 1)
    ouvrir(cid, np.repeat(np.arange(n), k))
    return pieces + (np.maximum(compte - 1, 0) * vente).sum(1), compte


dire()
dire("Joueur parti de zéro qui vend chaque doublon (moyenne de 2 000 joueurs, B) : part du prix qui revient")
okn = True
for cid in VENDUES:
    cel = []
    for luck in (1, 2):
        for k in (10, 50, 200):
            g, _ = joueur_neuf("B", cid, luck, k, 2000)
            part = g.mean() / (k * PRIX[cid]) * 100
            okn &= part < 100 and g.max() < k * PRIX[cid]
            cel.append(f"x{luck} {k} caisses {part:5.1f} %")
    dire(f"   {cid:<8}" + " | ".join(cel))
verifier("aucun joueur (même le plus chanceux des 2 000) ne récupère le prix payé", okn)

# ---------------------------------------------------------------------------------------- PASSE
env = L.env_passe()
LUA = lire("passe_propose.lua")
AP = {"F": L.lire(LUA, "C.PASSE.GRATUIT = ", env), "P": L.lire(LUA, "C.PASSE.PREMIUM = ", env)}
PA = {"avant": AV["passe"], "apres": AP}
STARTER = valeur("B", "Starter")          # pas de prix : on compte ce qu'elle rend à qui possède déjà tout (le minimum)
MEILLEUR = max(PACKS[c] / ROBUX[c] for c in PACKS)  # pièces par Robux du meilleur pack


def aplatir(r):
    return [y for x in r["liste"] for y in aplatir(x)] if r["t"] == "lot" else [r]


def bilan(piste, jusqua=50):
    b = {"pieces": 0, "caisses": {}, "skins": []}
    for r in piste[:jusqua]:
        for x in aplatir(r):
            if x["t"] == "pieces": b["pieces"] += x["n"]
            elif x["t"] == "caisse": b["caisses"][x["id"]] = b["caisses"].get(x["id"], 0) + x["n"]
            else: b["skins"].append(x["id"])
    return b


def val_pieces(b):   # valeur en pièces : pièces + caisses à leur prix en pièces (STARTER : ce qu'elle rend au minimum)
    return b["pieces"] + sum(n * (PRIX[c] or STARTER) for c, n in b["caisses"].items())


def val_robux(b):    # en R$ : caisses à leur prix boutique, pièces au meilleur pack ; STARTER (plus vendue) = 0
    return sum(n * RS.get(c, 0) for c, n in b["caisses"].items()), b["pieces"] / MEILLEUR


def nom(r):
    l = []
    for x in aplatir(r):
        if x["t"] == "pieces": l.append(f"{x['n']} pièces")
        elif x["t"] == "objet": l.append(x["id"].upper())
        else: l.append((f"{x['n']} x " if x["n"] > 1 else "") + {"Noel": "CHRISTMAS", "Vault": "LEGEND VAULT"}.get(x["id"], x["id"].upper()))
    return " + ".join(l)


def genre(r):
    x = aplatir(r)[0]
    return "pieces" if x["t"] == "pieces" else "skin" if x["t"] == "objet" else x["id"]


def suites(piste):
    g = [genre(r) for r in piste]
    m = {}
    k = 1
    for i in range(1, len(g) + 1):
        if i < len(g) and g[i] == g[i - 1]: k += 1
        else: m[g[i - 1]] = max(m.get(g[i - 1], 0), k); k = 1
    return m


titre("6. PASSE DE COMBAT, avant / après")
dire(f"STARTER comptée {STARTER:.0f} pièces (ce qu'elle rend à qui possède déjà tout) ; pièces en R$ au meilleur pack : {MEILLEUR:.1f} pièces par R$")
for p, np_ in (("F", "GRATUIT"), ("P", "PREMIUM")):
    for q in ("avant", "apres"):
        b = bilan(PA[q][p]); seules = sum(all(x["t"] == "pieces" for x in aplatir(r)) for r in PA[q][p])
        cr, pr_ = val_robux(b)
        dire(f"  {np_} {q:<6} paliers {len(PA[q][p])} ; pièces seules {seules} ; pièces {esp(b['pieces'])} ; caisses {sum(b['caisses'].values())} {b['caisses']} ; skins {b['skins']}")
        dire(f"          valeur {esp(val_pieces(b))} pièces ; {cr} R$ de caisses + {pr_:.0f} R$ de pièces = {cr + pr_:.0f} R$ ; plus longues suites {suites(PA[q][p])}")
dire()
lignes = ["| Palier | Gratuit avant | Gratuit après | Premium avant | Premium après |", "|---|---|---|---|---|"]
for i in range(50):
    c = [nom(PA[q][p][i]) for p in "FP" for q in ("avant", "apres")]
    g = lambda a, b: f"**{b}**" if a != b else b
    lignes.append(f"| {i + 1} | {c[0]} | {g(c[0], c[1])} | {c[2]} | {g(c[2], c[3])} |")
    dire(f"  {i + 1:>2}  {c[0]:<28}{'->' if c[0] != c[1] else '  '} {c[1]:<18}| {c[2]:<12}{'->' if c[2] != c[3] else '  '} {c[3]}")
open(os.path.join(ICI, "tableau_passe.md"), "w", encoding="utf-8", newline="\n").write(
    "# Passe de combat, palier par palier (écrit par calculs.py)\n\nEn gras : ce qui change.\n\n" + "\n".join(lignes) + "\n")
dire()
F, P = AP["F"], AP["P"]
verifier("50 paliers par piste", len(F) == len(P) == 50)
verifier("palier 50 gratuit = une LEGEND VAULT et rien d'autre", F[49] == {"t": "caisse", "id": "Vault", "n": 1})
noel = [i + 1 for i, r in enumerate(P) for x in aplatir(r) if x.get("id") == "Noel"]
verifier("premium : 5 CHRISTMAS CRATE, une par palier", len(noel) == 5 and all(P[n - 1]["n"] == 1 for n in noel), str(noel))
verifier("aucune CHRISTMAS (ni X2) dans le gratuit, aucune X2 dans le premium",
         not any(x.get("id") in ("Noel", "NoelX2") for r in F for x in aplatir(r)) and not any(x.get("id") == "NoelX2" for r in P for x in aplatir(r)))
verifier("les skins ne bougent pas", all([(i, x["id"]) for i, r in enumerate(PA["avant"][p]) for x in aplatir(r) if x["t"] == "objet"]
         == [(i, x["id"]) for i, r in enumerate(PA["apres"][p]) for x in aplatir(r) if x["t"] == "objet"] for p in "FP"))
verifier("palier 1 premium (offert à tous) : des pièces, pas une caisse", genre(P[0]) == "pieces")
verifier("aucune STARTER dans le premium", not any(x.get("id") == "Starter" for r in P for x in aplatir(r)))
moins = [(p, i + 1) for p in "FP" for i in range(50) if val_pieces(bilan([PA["apres"][p][i]])) < val_pieces(bilan([PA["avant"][p][i]])) - 1e-9]
verifier("aucun palier ne vaut moins qu'avant, sauf le 50 gratuit (500 pièces retirées exprès)", moins == [("F", 50)], str(moins))
retirees = [(p, i + 1) for p in "FP" for i in range(50) if any(x["t"] == "caisse" and x not in aplatir(PA["apres"][p][i]) for x in aplatir(PA["avant"][p][i]))]
verifier("aucune caisse d'avant n'est retirée", not retirees)
s = {p: suites(PA["apres"][p]) for p in "FP"}
verifier("jamais plus de 2 paliers de suite du même genre", max(max(x.values()) for x in s.values()) <= 2, str(s))
deux = [i + 1 for i in range(50) if genre(F[i]) == genre(P[i]) == "pieces"]
dire(f"       paliers où les DEUX pistes ne donnent que des pièces : {deux} (avant : {sum(genre(PA['avant']['F'][i]) == genre(PA['avant']['P'][i]) == 'pieces' for i in range(50))})")

titre("7. PAYS SANS CAISSES PAYANTES : chaque caisse PREMIUM remplacée par son prix en pièces")
bP = bilan(P)
rempl = {c: n * PRIX[c] for c, n in bP["caisses"].items()}
dire(f"  remplacement par caisse : " + ", ".join(f"{c} {esp(PRIX[c])}" for c in bP["caisses"]))
tot = bP["pieces"] + sum(rempl.values())
dire(f"  premium entier : {esp(bP['pieces'])} pièces + {esp(sum(rempl.values()))} de remplacement = {esp(tot)} pièces")
sh = sum(n * valeur("B", c, 1, "direct") for c, n in bP["caisses"].items())
dire(f"  ailleurs, les mêmes caisses donnent en moyenne {esp(sh)} pièces de skins au prix du skin shop (HOLLYQUILL compté 0) : le remplacement vaut {sum(rempl.values()) / sh * 100:.0f} %")
for c in bP["caisses"]:
    dire(f"     {c:<8} remplacement {PRIX[c]:>6}  contre {valeur('B', c, 1, 'direct'):>6.0f} en skins")
cat = {}
for e, r in V["B"]["rarete"].items():
    if e == "Pirate" or AV["objets"][e]["source"] == "caisse":
        cat.setdefault(r, []).append(e)
dire("  skin shop complet : " + ", ".join(f"{len(l)} {r} x {RAR[r]['direct']}" for r, l in cat.items()) + f" = {esp(sum(len(l) * RAR[r]['direct'] for r, l in cat.items()))} pièces")
dire(f"  les 4 MYTHIC au skin shop = {esp(4 * RAR['MYTHIC']['direct'])} pièces : {'possible' if tot >= 4 * RAR['MYTHIC']['direct'] else 'impossible'} avec un premium entier")

titre("8. MIGRATION (versionPasse 4) : au pire, tout est déjà réclamé")
for p in "FP":
    garde = [(i + 1, PA["avant"][p][i]["n"]) for i in range(50) if genre(PA["avant"][p][i]) == "pieces" and genre(PA["apres"][p][i]) not in ("pieces",)]
    plus = [(i + 1, PA["apres"][p][i]["n"] - PA["avant"][p][i]["n"]) for i in range(50) if genre(PA["avant"][p][i]) == genre(PA["apres"][p][i]) == "pieces" and PA["apres"][p][i]["n"] != PA["avant"][p][i]["n"]]
    dons = bilan([PA["apres"][p][n - 1] for n, _ in garde])
    dire(f"  {p} : {len(garde)} paliers pièces -> caisse {[n for n, _ in garde]} ; pièces déjà reçues et gardées : {esp(sum(x for _, x in garde))} ; caisses données : {dons['caisses']}")
    dire(f"      {len(plus)} paliers de pièces augmentés, différence totale {esp(sum(x for _, x in plus))}")
    dire("      table AVANT (Luau) : { " + ", ".join(f"[{i + 1}] = {PA['avant'][p][i]['n']}" for i in range(50) if genre(PA["avant"][p][i]) == "pieces" and PA["avant"][p][i] != PA["apres"][p][i]) + " }")

# ---- la migration proposée, jouée sur des profils au hasard (même logique que le Luau de PROPOSITION.md)
AV4 = {p: {i + 1: PA["avant"][p][i]["n"] for i in range(50) if genre(PA["avant"][p][i]) == "pieces" and PA["avant"][p][i] != PA["apres"][p][i]} for p in "FP"}


def donner(d, r):
    for x in aplatir(r):
        if x["t"] == "pieces": d["pieces"] += x["n"]
        elif x["t"] == "caisse": d["caisses"][x["id"]] = d["caisses"].get(x["id"], 0) + x["n"]
        else: d["skins"].append(x["id"])


def reclamer_tout(d, q):
    for n in range(1, d["niveau"] + 1):
        for p in "FP":
            if (p == "F" or d["premium"] or n == 1) and n not in d[p]:
                d[p].add(n); donner(d, PA[q][p][n - 1])


def migrer(d):
    if d["version"] >= 4: return
    if d["niveau"] >= 50 and 50 not in d["F"]: d["pieces"] += 500       # palier 50 gagné mais pas réclamé
    for p, tab in AV4.items():
        for n, avant in tab.items():
            if n in d[p]:
                r = PA["apres"][p][n - 1]
                if r["t"] == "pieces": d["pieces"] += r["n"] - avant       # la différence
                else: d[p].discard(n)                                       # la caisse est à réclamer (les pièces reçues restent)
    d["version"] = 4


alea = np.random.default_rng(7)
ok_perte = ok_double = ok_deux = True
pire_plus = 0
for essai in range(20000):
    niv, prem = int(alea.integers(1, 51)), bool(alea.integers(0, 2))
    d = {"niveau": niv, "premium": prem, "F": set(), "P": set(), "pieces": 0, "caisses": {}, "skins": [], "version": 3}
    part = alea.random()                                                    # il a réclamé une partie seulement de ses paliers
    for n in range(1, niv + 1):
        for p in "FP":
            if (p == "F" or prem or n == 1) and alea.random() < part:
                d[p].add(n); donner(d, PA["avant"][p][n - 1])
    sans = copy.deepcopy(d); reclamer_tout(sans, "avant")                  # ce qu'il aurait eu sans le changement
    deja = sum(AV4[p][n] for p in "FP" for n in d[p] if n in AV4[p] and PA["apres"][p][n - 1]["t"] == "caisse")
    bonus50 = 500 if niv >= 50 else 0                                       # déjà reçu, ou donné par la migration
    migrer(d); avant2 = copy.deepcopy(d); migrer(d); ok_deux &= d == avant2
    reclamer_tout(d, "apres"); fin = copy.deepcopy(d); reclamer_tout(d, "apres"); ok_deux &= d == fin
    neuf = {"niveau": niv, "premium": prem, "F": set(), "P": set(), "pieces": 0, "caisses": {}, "skins": [], "version": 4}
    reclamer_tout(neuf, "apres")                                             # un joueur neuf arrivé au même point
    ok_double &= d["caisses"] == neuf["caisses"] and sorted(d["skins"]) == sorted(neuf["skins"]) and d["pieces"] == neuf["pieces"] + deja + bonus50
    ok_perte &= val_pieces(d) >= val_pieces(sans) - 1e-9 and all(d["caisses"].get(k, 0) >= v for k, v in sans["caisses"].items()) and sorted(d["skins"]) == sorted(sans["skins"])
    pire_plus = max(pire_plus, deja)
verifier("20 000 profils au hasard : personne ne finit avec moins qu'avant", ok_perte)
verifier("mêmes caisses et mêmes skins qu'un joueur neuf au même palier (rien en double), plus les pièces déjà reçues", ok_double, f"au plus {pire_plus} pièces gardées dans ces tirages, {sum(AV4[p][n] for p in 'FP' for n in AV4[p] if PA['apres'][p][n - 1]['t'] == 'caisse')} au maximum possible")
verifier("migrer ou réclamer deux fois ne donne rien de plus", ok_deux)
V2 = {"rf": [4, 5, 7, 9, 11, 13, 14, 16, 18, 19, 21, 23, 26, 27, 30], "rp": [4, 6, 7, 8, 14, 16, 17, 18, 32, 33, 34, 36, 37]}
for ch, l in V2.items():
    pi_ = PA["avant"]["P" if ch == "rp" else "F"]
    dire(f"  figer dans l'ancienne migration 2 -> 3, V3.{ch} = {{ " + ", ".join(f"[{n}] = {pi_[n - 1]['n'] if genre(pi_[n - 1]) == 'pieces' else 0}" for n in l) + " }")

titre("9. ABUS : ce que l'on obtient pour des Robux")
cr, pi = val_robux(bP)
dire(f"  5 CHRISTMAS CRATE = {5 * RS['Noel']} R$ en boutique ; premium = {ROBUX['PASS_PREMIUM']} R$")
dire(f"  autres caisses du premium = {cr - 5 * RS['Noel']} R$ ; pièces du premium = {pi:.0f} R$ (avant : {val_robux(bilan(PA['avant']['P']))[1]:.0f} R$)")


def cout_paliers(k):   # le moins cher pour k paliers : packs de 10 et paliers à l'unité
    return min((a * ROBUX["PALIER_10"] + max(0, k - 10 * a) * ROBUX["PALIER_1"], a, max(0, k - 10 * a)) for a in range(0, 7))


c50 = cout_paliers(49); cp = cout_paliers(39)
dire(f"  arriver au palier 50 sans jouer : PREMIUM {ROBUX['PASS_PREMIUM']} + {c50[1]} x 10 paliers + {c50[2]} x 1 = {ROBUX['PASS_PREMIUM'] + c50[0]} R$ ; "
     f"PREMIUM + 10 {ROBUX['PASS_PREMIUM_PLUS']} + {cp[1]} x 10 + {cp[2]} x 1 = {ROBUX['PASS_PREMIUM_PLUS'] + cp[0]} R$")
mini = min(ROBUX["PASS_PREMIUM"] + c50[0], ROBUX["PASS_PREMIUM_PLUS"] + cp[0])
for q in ("avant", "apres"):
    bf, bp = bilan(PA[q]["F"]), bilan(PA[q]["P"])
    t = sum(val_robux(bf)) + sum(val_robux(bp))
    dire(f"  les deux pistes entières ({q}) = {t:.0f} R$ de caisses et de pièces, pour {mini} R$ au plus rapide (x{t / mini:.1f})")
dire(f"  coût d'une CHRISTMAS CRATE par ce chemin : {mini / 5:.0f} R$ (boutique {RS['Noel']}), si tout le reste compte zéro")
bs = 5 * valeur("B", "Noel", 2)
for luck in (1, 2):
    r = bP["pieces"] + sum(n * valeur("B", c, luck) for c, n in bP["caisses"].items())
    dire(f"  premium entier revendu par qui possède déjà tout, luck x{luck} : {esp(r)} pièces (dont CHRISTMAS {esp(5 * valeur('B', 'Noel', luck))}) ; avant {esp(bilan(PA['avant']['P'])['pieces'])} ; "
         f"soit {r / ROBUX['PASS_PREMIUM']:.0f} pièces par R$ sur le premium seul, {(r + bilan(F)['pieces'] + sum(n * valeur('B', c, luck) for c, n in bilan(F)['caisses'].items())) / mini:.0f} avec les paliers achetés (gratuit compris) ; meilleur pack {MEILLEUR:.0f}")
dire(f"  paliers achetés au-delà du 50 : {10 * ECO['PIECES_PALIER_EN_TROP']} pièces pour {ROBUX['PALIER_10']} R$ = {10 * ECO['PIECES_PALIER_EN_TROP'] / ROBUX['PALIER_10']:.1f} par R$ (meilleur pack {MEILLEUR:.1f}, pack au même prix {PACKS['COINS_3']})")
dire(f"     au taux du code (PIECES_PAR_ROBUX) un palier du pack de 10 vaudrait {int(ECO['PIECES_PAR_ROBUX'] * ROBUX['PALIER_10'] / 10)} pièces")
dire(f"  pièces du premium sans le palier 1 (offert à tous) : {esp(bP['pieces'] - P[0]['n'])}")
dire(f"  premium racheté : {ECO['PIECES_PREMIUM_DOUBLE']} pièces pour {ROBUX['PASS_PREMIUM']} R$ = {ECO['PIECES_PREMIUM_DOUBLE'] / ROBUX['PASS_PREMIUM']:.1f} par R$")
for luck in (1, 2):
    h = 1 - (1 - chances('B', 'Noel', luck)['Hollyquill'] / 100) ** 5
    dire(f"  HOLLYQUILL : 5 CHRISTMAS CRATE, luck x{luck} -> {h * 100:.3f} % d'en avoir au moins un ; {100 / (5 * chances('B', 'Noel', luck)['Hollyquill'] / 100):.0f} premium entiers pour sortir les 100")

dire("  temps pour atteindre chaque CHRISTMAS CRATE en jouant (joueur moyen, 280 XP par partie de 4,6 min, XP x2 sur 3 parties par jour, 13 parties par jour) :")
for n in noel:
    x = sum(min(150 + 75 * (k - 1), 2250) for k in range(1, n))
    parties, j = 0, 0
    while x > 0:
        x -= 280 * (2 if parties % 13 < 3 else 1); parties += 1
    dire(f"     palier {n:>2} : {parties:>4} parties = {parties * 4.6 / 60:.1f} h ; premium + ces {noel.index(n) + 1} caisse(s) = {ROBUX['PASS_PREMIUM'] / (noel.index(n) + 1):.0f} R$ la caisse")
for luck in (1, 2):
    ch5 = chances("B", "Noel", luck)
    dire(f"  ce que donnent 5 CHRISTMAS CRATE (luck x{luck}) : " + ", ".join(f"au moins un {r} (skin) {100 * (1 - (1 - sum(p for e, p in ch5.items() if e not in LOTS and rar('B', e) == r) / 100) ** 5):.0f} %" for r in ("MYTHIC", "LEGENDARY", "EPIC")))

titre("9 bis. AFFICHAGE DES CHANCES (règle Roblox : 4 décimales après le premier chiffre non nul, ou plus)")


def ancien_affichage(p):
    return f"{p:.2f}%" if p < 1 else f"{p:.1f}%" if p < 10 else f"{p:.1f}%".replace(".0%", "%")


def nouvel_affichage(p):
    d_ = 4 if p >= 1 else min(8, 4 + int(np.ceil(-np.log10(p))))
    return f"{p:.{d_}f}".rstrip("0").rstrip(".") + "%"


pa_ = pn_ = 0
for cid in TOUTES:
    for luck in (1, 2):
        for ind in CAS.values():
            ch = [p for p in chances("B", cid, luck, ind).values() if p > 0]
            pa_ = max(pa_, abs(sum(float(ancien_affichage(p)[:-1]) for p in ch) - 100))
            pn_ = max(pn_, abs(sum(float(nouvel_affichage(p)[:-1]) for p in ch) - 100))
dire("  exemples (VAULT) : " + " ; ".join(f"{e} {ancien_affichage(p)} -> {nouvel_affichage(p)}" for e, p in chances("B", "Vault").items() if e in ("RGX_Green", "Pirate", "Mosquito", "Astral")))
dire(f"  somme des chances AFFICHÉES : écart à 100 jusqu'à {pa_:.2f} point avec l'affichage d'aujourd'hui, {pn_:.4f} avec le nouveau")

titre("10. CE QUE GAGNE UN JOUEUR AVEC LE PASSE ENTIER (100 000 joueurs simulés, sans luck, B)")


def passe_simule(q, pistes, n=100_000, v="B"):
    noms = [e for e, r in V[v]["rarete"].items() if r != "COMMON"]
    pos = {e: i for i, e in enumerate(noms)}
    compte = np.zeros((n, len(noms)), np.int16)

    def ouvrir(c, qui):
        ids, idx = tirer(chances(v, c), len(qui))
        for i, e in enumerate(ids):
            qq = qui[idx == i]
            if e in LOTS:
                if LOTS[e]["r"]["t"] == "caisse" and len(qq): ouvrir(LOTS[e]["r"]["id"], qq)
            else:
                np.add.at(compte, (qq, pos[e]), 1)
    for p in pistes:
        b = bilan(PA[q][p])
        for sk in b["skins"]:
            if sk in pos: compte[:, pos[sk]] += 1
        for c, k in b["caisses"].items(): ouvrir(c, np.repeat(np.arange(n), k))
    diff = compte > 0
    r = {x: [pos[e] for e in noms if V[v]["rarete"][e] == x] for x in RANGS + ["SEASON1"]}
    return {"differents": diff.sum(1).mean(), "doublons": (compte.sum(1) - diff.sum(1)).mean(),
            **{x: (diff[:, l].any(1).mean() * 100) for x, l in r.items() if l}, "catalogue": len(noms)}


for q, v in (("avant", "avant"), ("apres", "B")):
    for pistes, n_ in (("F", "gratuit seul"), ("FP", "gratuit + premium")):
        r = passe_simule(q, pistes, v=v)
        dire(f"  {q:<6}{n_:<18} skins différents {r['differents']:.1f} sur {r['catalogue']} ; doublons {r['doublons']:.1f} ; au moins un LEGENDARY {r['LEGENDARY']:.0f} %, MYTHIC {r['MYTHIC']:.0f} %, HOLLYQUILL {r['LIMITED']:.2f} %")
sauve = PA["apres"]["P"]
for n_, garde in (("CHRISTMAS seules", ("Noel",)), ("sans la VAULT ni les BOUNTY", ("Noel", "Outlaw")), ("sans les OUTLAW", ("Noel", "Bounty", "Vault"))):
    PA["apres"]["P"] = [r if not (r["t"] == "caisse" and r["id"] not in garde) else {"t": "pieces", "n": 0} for r in sauve]
    r = passe_simule("apres", "FP")
    dire(f"  pour comparer : premium avec {n_:<28} skins différents {r['differents']:.1f} ; doublons {r['doublons']:.1f} ; MYTHIC {r['MYTHIC']:.0f} %")
PA["apres"]["P"] = sauve
xp = sum(min(150 + 75 * (n - 1), 2250) for n in range(1, 50))
dire(f"  XP pour le palier 50 : {esp(xp)}. Joueur moyen (132 pièces et 280 XP par partie de 4,6 min, hypothèses v6), 13 parties par jour dont 3 en XP x2 :")
jours = xp / (280 * 16); pieces = jours * 13 * 132
dire(f"     palier 50 en {jours:.0f} jours de 1 h, avec {esp(pieces)} pièces gagnées en jouant ; gratuit entier = {esp(val_pieces(bilan(F)))} pièces de valeur (avant {esp(val_pieces(bilan(PA['avant']['F'])))}), "
     f"premium = {esp(val_pieces(bP))} dont {esp(5 * PRIX['Noel'])} de CHRISTMAS (avant {esp(val_pieces(bilan(PA['avant']['P'])))})")

dire(); dire("ÉCHECS : " + (", ".join(echecs) if echecs else "aucun")); dire(f"durée {time.time() - t0:.0f} s")
open(os.path.join(ICI, "resultats.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(sorties) + "\n")
print("\n".join(sorties))
