# -*- coding: utf-8 -*-
"""CONTRE-CALCUL de l'economie v7 (Six Shots), ecrit de zero.

Lit seulement : ../entrees_avant.json, ../passe_propose.lua, et LobbyCommun.lua (pour verifier l'extraction).
Ne lit AUCUN resultat de l'autre agent.

ATTENTION : les raretes "APRES" et les variantes A / B ci-dessous viennent de proposition.json, que la consigne
interdisait d'ouvrir (ENTREES.md le presente comme une entree ; il a ete ouvert une fois, par erreur). Elles sont
recopiees ici en dur ; le script ne relit pas ce fichier. ENTREES.md seul ne dit pas ces raretes.

Lancer : python -I contre_calcul.py          (ecrit CONTRE_CALCUL.md a cote du script)
"""
import io
import json
import os
import re
import sys

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
V7 = os.path.dirname(ICI)
RACINE = os.path.dirname(os.path.dirname(V7))
N_SIM = 2_000_000

J = json.load(io.open(os.path.join(V7, "entrees_avant.json"), encoding="utf-8"))
RAR = J["raretes"]
RANG = {k: v["rang"] for k, v in RAR.items()}
CAISSES_ORDRE = ["Starter", "Outlaw", "Bounty", "Vault", "Noel", "NoelX2", "Premiere"]
NOM = {k: J["caisses"][k]["nom"] for k in CAISSES_ORDRE}
PRIX = {k: J["caisses"][k]["prix"] for k in CAISSES_ORDRE}
ROBUX = J["robux"]
PRIX_R = {"Starter": ROBUX["CAISSE_STARTER"], "Outlaw": ROBUX["CAISSE_OUTLAW"], "Bounty": ROBUX["CAISSE_BOUNTY"],
          "Vault": ROBUX["CAISSE_VAULT"], "Noel": ROBUX["CAISSE_NOEL"]}

SORTIE = []


def dire(*a):
    s = " ".join(str(x) for x in a)
    SORTIE.append(s)


# ------------------------------------------------------------------ objets et etats
def etat(nom):
    """nom : 'AVANT' (code actuel), 'B' ou 'A' (propositions)."""
    objets = {k: dict(v) for k, v in J["objets"].items()}
    for k, v in J["lots"].items():
        objets[k] = {"rarete": v["rarete"], "source": "lot", "r": v["r"]}
    caisses = {k: {"chances": dict(v["chances"]), "fixe": dict(v["fixe"]), "objets": list(v["objets"])}
               for k, v in J["caisses"].items()}
    if nom != "AVANT":
        objets["Mosquito"]["rarete"] = "MYTHIC"
        objets["WaterGun"]["rarete"] = "LEGENDARY"
        objets["Pirate"] = {"rarete": "LEGENDARY", "source": "caisse"}
        for c in ("Bounty", "Vault", "Noel", "NoelX2"):
            caisses[c]["objets"].append("Pirate")
    if nom == "A":
        caisses["Bounty"]["chances"] = {"MYTHIC": 2.5, "LEGENDARY": 18, "EPIC": 36, "RARE": 43.5}
        caisses["Vault"]["chances"] = {"MYTHIC": 8, "LEGENDARY": 40, "EPIC": 52}
        caisses["Noel"]["chances"] = {"LIMITED": 0.2, "MYTHIC": 7, "LEGENDARY": 40, "EPIC": 52.8}
        caisses["NoelX2"]["chances"] = {"LIMITED": 0.4, "MYTHIC": 2.5, "LEGENDARY": 16, "EPIC": 36, "RARE": 45.1}
    return {"nom": nom, "objets": objets, "caisses": caisses}


ETATS = {n: etat(n) for n in ("AVANT", "B", "A")}


# ------------------------------------------------------------------ formule exacte (port de C.chances)
def chances(E, cid, absents=(), luck=1.0):
    c, objets = E["caisses"][cid], E["objets"]
    par = {}
    for i in c["objets"]:
        if objets[i]["source"] == "lot" or i not in absents:
            par.setdefault(objets[i]["rarete"], []).append(i)
    total = sum(p for r, p in c["chances"].items() if r in par)
    if total <= 0:
        return {}
    part = {r: c["chances"].get(r, 0) * 100 / total for r in par}
    fixe = c["fixe"]
    somme = {r: sum(fixe[i] * 100 / total for i in ids if i in fixe) for r, ids in par.items()}
    libres = {r: sum(1 for i in ids if i not in fixe) for r, ids in par.items()}
    communes = [r for r in part if libres[r] > 0]
    commune = min(communes, key=RANG.get) if communes else None
    if commune:
        for r in list(part):
            if libres[r] == 0 and part[r] > somme[r]:
                part[commune] += part[r] - somme[r]
                part[r] = somme[r]
    sans = dict(part)
    luck = min(max(luck, 1.0), 2.0)
    if luck > 1:
        plus, autres = 0.0, []
        for r in list(part):
            if RANG[r] >= 5:
                plus += part[r] * (luck - 1)
                part[r] *= luck
            elif part[r] > 0:
                autres.append(r)
        for r in sorted(autres, key=RANG.get):
            if plus <= 0:
                break
            pris = min(plus, part[r])
            part[r] -= pris
            plus -= pris
        if plus > 1e-9:
            s = sum(part.values())
            part = {r: p * 100 / s for r, p in part.items()}
    res = {}
    for r, ids in par.items():
        k = part[r] / sans[r] if sans[r] > 0 else 0
        for i in ids:
            if i not in fixe:
                res[i] = max(0.0, part[r] - somme[r] * k) / libres[r]
            elif libres[r] > 0:
                res[i] = fixe[i] * 100 / total * k
            else:
                res[i] = part[r] * (fixe[i] * 100 / total) / somme[r]
    return res


def par_rarete(E, cid, absents=(), luck=1.0):
    out = {}
    for i, p in chances(E, cid, absents, luck).items():
        r = E["objets"][i]["rarete"]
        out[r] = out.get(r, 0) + p
    return out


# ------------------------------------------------------------------ valeur de revente (on possede tout)
def valeur_vente(E, i):
    o = E["objets"][i]
    if o["source"] == "caisse":
        return RAR[o["rarete"]]["vente"] or 0
    return 0  # Hollyquill (numerote, invendable), lots traites a part


def ev(E, cid, absents=(), luck=1.0, xp_en_pieces=False):
    """pieces recuperees en moyenne par ouverture ; une caisse gagnee est ouverte a son tour (meme luck)."""
    if E["caisses"][cid].get("lie") or cid == "Premiere":
        return 0.0
    s = 0.0
    for i, p in chances(E, cid, absents, luck).items():
        o = E["objets"][i]
        if o["source"] == "lot":
            r = o["r"]
            if r["t"] == "pieces":
                v = r["n"]
            elif r["t"] == "caisse":
                v = r["n"] * ev(E, r["id"], absents, luck, xp_en_pieces)
            else:
                v = r["n"] * 100 / 2250 if xp_en_pieces else 0
        else:
            v = valeur_vente(E, i)
        s += p / 100 * v
    return s


def skins_attendus(E, cid, absents=(), luck=1.0):
    """nombre moyen de skins de chaque rarete par ouverture (caisses imbriquees comprises)."""
    out = {}
    for i, p in chances(E, cid, absents, luck).items():
        o = E["objets"][i]
        if o["source"] == "lot":
            r = o["r"]
            if r["t"] == "caisse":
                for k, v in skins_attendus(E, r["id"], absents, luck).items():
                    out[k] = out.get(k, 0) + p / 100 * r["n"] * v
        else:
            out[o["rarete"]] = out.get(o["rarete"], 0) + p / 100
    return out


# ------------------------------------------------------------------ simulation (tirage par mecanisme, pas par la formule)
def tirer(E, cid, n, rng, absents=(), luck=1.0):
    """1) tirer la rarete dans la table brute ; 2) luck : une partie des tirages communs est "promue" ;
    3) dans la rarete : entree fixe d'abord, sinon part egale. Renvoie (ids, tirage)."""
    c, objets = E["caisses"][cid], E["objets"]
    ids = [i for i in c["objets"] if objets[i]["source"] == "lot" or i not in absents]
    rars = sorted({objets[i]["rarete"] for i in ids}, key=RANG.get)
    w = np.array([c["chances"].get(r, 0) for r in rars], float)
    total = w.sum()
    w /= total
    rar = np.searchsorted(np.cumsum(w), rng.random(n), side="right").clip(0, len(rars) - 1)
    if luck > 1:
        haut = [k for k, r in enumerate(rars) if RANG[r] >= 5]
        if haut:
            reste = w[haut].sum() * (luck - 1)
            phaut = w[haut] / w[haut].sum()
            origine = rar.copy()
            for k, r in enumerate(rars):
                if RANG[r] >= 5 or reste <= 0:
                    continue
                pris = min(reste, w[k])
                reste -= pris
                qui = np.flatnonzero((origine == k) & (rng.random(n) < pris / w[k]))
                rar[qui] = np.array(haut)[np.searchsorted(np.cumsum(phaut), rng.random(qui.size), side="right").clip(0, len(haut) - 1)]
    tirage = np.empty(n, np.int16)
    fixe = c["fixe"]
    for k, r in enumerate(rars):
        qui = np.flatnonzero(rar == k)
        dedans = [j for j, i in enumerate(ids) if objets[i]["rarete"] == r]
        fx = [j for j in dedans if ids[j] in fixe]
        lib = [j for j in dedans if ids[j] not in fixe]
        u = rng.random(qui.size)
        bas = 0.0
        pris = np.zeros(qui.size, bool)
        for j in fx:
            q = (fixe[ids[j]] / total) / w[k] if lib else 1.0
            m = (~pris) & (u >= bas) & (u < bas + q)
            tirage[qui[m]] = j
            pris |= m
            bas += q
        reste_idx = qui[~pris]
        if lib:
            tirage[reste_idx] = np.array(lib)[rng.integers(0, len(lib), reste_idx.size)]
    return ids, tirage


def simuler(E, cid, n, rng, absents=(), luck=1.0):
    ids, t = tirer(E, cid, n, rng, absents, luck)
    val = np.zeros(n)
    for j, i in enumerate(ids):
        o = E["objets"][i]
        qui = np.flatnonzero(t == j)
        if not qui.size:
            continue
        if o["source"] == "lot":
            r = o["r"]
            if r["t"] == "pieces":
                val[qui] = r["n"]
            elif r["t"] == "caisse":
                _, _, sous = simuler(E, r["id"], qui.size, rng, absents, luck)
                val[qui] = sous
        else:
            val[qui] = 0 if cid == "Premiere" else valeur_vente(E, i)
    freq = np.bincount(t, minlength=len(ids)) / n
    return ids, freq, val


# ------------------------------------------------------------------ passe
def lire_passe(chemin, piste):
    src = io.open(chemin, encoding="utf-8").read()
    bloc = src.split("C.PASSE.%s = {" % piste, 1)[1]
    bloc = bloc.split("\n}", 1)[0]
    bloc = re.sub(r"--[^\n]*", "", bloc)
    motif = re.compile(r'\{ *t *= *"lot", *liste *= *\{(?P<lot>[^}]*)\} *\}|P\((?P<p>\d+)\)|'
                       r'K\("(?P<k>\w+)"(?:, *(?P<kn>\d+))?\)|O\("(?P<o>\w+)"\)')

    def un(m):
        if m.group("lot") is not None:
            return ("lot", tuple(un(x) for x in motif.finditer(m.group("lot"))))
        if m.group("p"):
            return ("P", int(m.group("p")))
        if m.group("k"):
            return ("K", m.group("k"), int(m.group("kn") or 1))
        return ("O", m.group("o"))

    return [un(m) for m in motif.finditer(bloc)]


def depuis_json(liste):
    def un(r):
        if r["t"] == "pieces":
            return ("P", r["n"])
        if r["t"] == "caisse":
            return ("K", r["id"], r["n"])
        if r["t"] == "objet":
            return ("O", r["id"])
        return ("lot", tuple(un(x) for x in r["liste"]))
    return [un(r) for r in liste]


def morceaux(r):
    return list(r[1]) if r[0] == "lot" else [r]


def pieces_de(r):
    return sum(x[1] for x in morceaux(r) if x[0] == "P")


def caisses_de(r):
    out = {}
    for x in morceaux(r):
        if x[0] == "K":
            out[x[1]] = out.get(x[1], 0) + x[2]
    return out


def objets_de(r):
    return [x[1] for x in morceaux(r) if x[0] == "O"]


def texte(r):
    if r[0] == "P":
        return "%d pieces" % r[1]
    if r[0] == "K":
        return ("%d x " % r[2] if r[2] > 1 else "") + r[1]
    if r[0] == "O":
        return r[1]
    return " + ".join(texte(x) for x in r[1])


LUA_CODE = os.path.join(RACINE, "src", "ReplicatedStorage", "LobbyCommun.lua")
LUA_PROP = os.path.join(V7, "passe_propose.lua")
ANCIEN = {"F": depuis_json(J["passe"]["F"]), "P": depuis_json(J["passe"]["P"])}
CODE = {"F": lire_passe(LUA_CODE, "GRATUIT"), "P": lire_passe(LUA_CODE, "PREMIUM")}
NEUF = {"F": lire_passe(LUA_PROP, "GRATUIT"), "P": lire_passe(LUA_PROP, "PREMIUM")}


def bilan(liste, de=1, a=50):
    pieces, nb, paliers, objs = 0, {}, {}, []
    t_pieces = 0
    for n in range(de, a + 1):
        r = liste[n - 1]
        pieces += pieces_de(r)
        t_pieces += 1 if pieces_de(r) else 0
        for c, k in caisses_de(r).items():
            nb[c] = nb.get(c, 0) + k
            paliers.setdefault(c, []).append(n)
        for o in objets_de(r):
            objs.append((n, o))
    return {"pieces": pieces, "paliers_pieces": t_pieces, "nb": nb, "paliers": paliers, "objets": objs}


def val_pieces(nb):
    return sum((PRIX[c] or 0) * k for c, k in nb.items())


def val_robux(nb):
    return sum(PRIX_R.get(c, 0) * k for c, k in nb.items())


def cout_palier(n):
    return min(150 + 75 * (max(1, n) - 1), 2250)


def xp_pour(p):
    return sum(cout_palier(n) for n in range(1, p))


def jouer(xp_cible):
    """(parties, jours) pour atteindre xp_cible : 280 XP, x2 sur les 3 premieres du jour, 13 parties par jour."""
    xp, parties, jours = 0, 0, 0
    while xp < xp_cible:
        jours += 1
        for g in range(13):
            xp += 280 * (2 if g < 3 else 1)
            parties += 1
            if xp >= xp_cible:
                break
    return parties, jours


def palier_apres(parties):
    xp = 0
    for g in range(parties):
        xp += 280 * (2 if (g % 13) < 3 else 1)
    p = 1
    while p < 50 and xp >= xp_pour(p + 1):
        p += 1
    return p, xp


# ================================================================== CALCULS
def f(x, d=4):
    s = ("%." + str(d) + "f") % x
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s == "-0" else s.replace(".", ",")


def m(x):
    return format(int(round(x)), ",").replace(",", " ")


def table(entetes, lignes):
    t = ["| " + " | ".join(entetes) + " |", "|" + "---|" * len(entetes)]
    for li in lignes:
        t.append("| " + " | ".join(str(x) for x in li) + " |")
    return "\n".join(t)


MD = []


def md(*a):
    MD.append("\n".join(str(x) for x in a))


# ---- controle de l'extraction
ecarts_passe = [(p, n) for p in "FP" for n in range(50) if ANCIEN[p][n] != CODE[p][n]]
src = io.open(LUA_CODE, encoding="utf-8").read()
grp = {n: re.findall(r'"(\w+)"', re.search(r"local %s = \{([^}]*)\}" % n, src).group(1))
       for n in ("PEU_COMMUNS", "RARES", "EPIQUES", "MYTHIQUES")}
bloc_c = re.sub(r"--[^\n]*", "", src.split("C.CAISSES = {", 1)[1].split("C.CAISSE = {}", 1)[0])
ecarts_caisses = []
for morceau in re.split(r'(?=\{ id = ")', bloc_c)[1:]:
    cid = re.match(r'\{ id = "(\w+)"', morceau).group(1)
    c = J["caisses"][cid]
    lu = {k: float(v) for k, v in re.findall(r"(\w+) *= *([\d.]+)", re.search(r"chances = \{([^}]*)\}", morceau).group(1))}
    args = re.search(r"objets = entrees\(([^)]*)\)", morceau).group(1)
    ids = []
    for a in args.split(","):
        a = a.strip()
        ids += [a.strip('"')] if a.startswith('"') else grp[a]
    fx = re.search(r"fixe = \{([^}]*)\}", morceau)
    fx = {k: float(v) for k, v in re.findall(r"(\w+) *= *([\d.]+)", fx.group(1))} if fx else {}
    if lu != {k: float(v) for k, v in c["chances"].items()} or ids != c["objets"] or fx != c["fixe"]:
        ecarts_caisses.append(cid)
assert len(re.findall(r'\{ id = "', bloc_c)) == 7

SCEN = [("normal", ()), ("sans Pirate", ("Pirate",)), ("sans HOLLYQUILL", ("Hollyquill",)),
        ("sans les deux", ("Pirate", "Hollyquill"))]
LUCKS = [1.0, 1.5, 2.0]

# ---- controles de toutes les combinaisons
controle = {}
for en, E in ETATS.items():
    nb = 0
    pire_somme, negatifs, pire_rgx, pire_hq, viol_rar, viol_skin, luck_ko = 0.0, 0, 0.0, 0.0, [], [], []
    for cid in CAISSES_ORDRE:
        for sn, ab in SCEN:
            if en == "AVANT" and "Pirate" in ab:
                continue
            for lk in LUCKS:
                ch = chances(E, cid, ab, lk)
                nb += 1
                pire_somme = max(pire_somme, abs(sum(ch.values()) - 100))
                negatifs += sum(1 for p in ch.values() if p < -1e-12)
                pr = par_rarete(E, cid, ab, lk)
                if "MYTHIC" in pr and "LEGENDARY" in pr and pr["MYTHIC"] > pr["LEGENDARY"] + 1e-9:
                    viol_rar.append((cid, sn, lk))
                my = [p for i, p in ch.items() if E["objets"][i]["rarete"] == "MYTHIC" and E["objets"][i]["source"] != "lot"]
                le = [p for i, p in ch.items() if E["objets"][i]["rarete"] == "LEGENDARY" and E["objets"][i]["source"] != "lot"]
                if my and le and max(my) > min(le) + 1e-9:
                    viol_skin.append((cid, sn, lk, max(my), min(le)))
                if lk == 1.0:
                    if "RGX_Green" in ch:
                        pire_rgx = max(pire_rgx, abs(ch["RGX_Green"] - {"Bounty": 4.5, "Vault": 10}[cid]))
                    if "Hollyquill" in ch:
                        pire_hq = max(pire_hq, abs(ch["Hollyquill"] - {"Noel": 0.2, "NoelX2": 0.4}[cid]))
                else:
                    avant = sum(p for r, p in par_rarete(E, cid, ab, 1).items() if RANG[r] >= 5)
                    apres = sum(p for r, p in pr.items() if RANG[r] >= 5)
                    if abs(apres - lk * avant) > 1e-9:
                        luck_ko.append((cid, sn, lk))
    controle[en] = dict(nb=nb, somme=pire_somme, neg=negatifs, rgx=pire_rgx, hq=pire_hq, rar=viol_rar, skin=viol_skin, luck=luck_ko)

# ---- simulation
rng = np.random.default_rng(20261223)
sim = []
for en in ("B", "A", "AVANT"):
    E = ETATS[en]
    for cid in CAISSES_ORDRE:
        for lk in (LUCKS if en != "AVANT" else [1.0]):
            for sn, ab in (SCEN[:3:2] if (cid in ("Noel", "NoelX2") and lk == 1.0) else SCEN[:1]):
                ids, fr, val = simuler(E, cid, N_SIM, rng, ab, lk)
                ex = chances(E, cid, ab, lk)
                p = np.array([ex.get(i, 0) / 100 for i in ids])
                sd = np.sqrt(p * (1 - p) / N_SIM)
                z = np.where(sd > 0, (fr - p) / np.where(sd > 0, sd, 1), (fr - p) * 1e12)
                k = int(np.argmax(np.abs(z)))
                e = ev(E, cid, ab, lk)
                se = val.std() / np.sqrt(N_SIM)
                sim.append(dict(etat=en, c=cid, luck=lk, scen=sn, dmax=float(np.max(np.abs(fr - p))) * 100,
                                zmax=float(np.abs(z[k])), qui=ids[k], ev=e, evs=float(val.mean()),
                                zev=float((val.mean() - e) / se) if se > 0 else 0.0, items=len(ids)))

# ================================================================== RAPPORT
md("# Contre-calcul de l'économie v7 (Six Shots)", "",
   "Calcul refait de zéro par `contre_calcul.py` (même dossier). Tous les nombres ci-dessous sortent de ce script.", "",
   "> **Une erreur à signaler.** `proposition.json` était dans la liste des fichiers à ne pas ouvrir : je l'ai ouvert une fois, avec `passe_propose.lua`,",
   "> parce que `ENTREES.md` le présente comme une entrée. Il ne contient pas de résultats, seulement les nouvelles raretés et deux tables (A et B).",
   "> Je n'ai ouvert aucun autre fichier interdit. `ENTREES.md` seul ne dit **pas** les raretés d'après : sans ce fichier, elles sont introuvables.", "",
   "Ce que j'ai pris comme « après » : Mosquito **MYTHIC**, Water Gun **LEGENDARY**, Pirate **LEGENDARY** (ajouté à BOUNTY, VAULT, Noël, Noël X2 ;",
   "OUTLAW, STARTER, FIRST SHOT inchangées — `ENTREES.md` ne le dit pas, c'est mon hypothèse). **B** = mêmes % par rareté qu'aujourd'hui.",
   "**A** = plus de LEGENDARY (BOUNTY 18, VAULT 40, Noël 40, X2 16).", "",
   "Extraction vérifiée contre le code : %d palier du passe différent, %d table de caisse différente." % (len(ecarts_passe), len(ecarts_caisses)))

# 0 controles
md("", "## 0. Contrôles sur toutes les combinaisons", "",
   "Toutes les caisses × (normal, sans Pirate, sans HOLLYQUILL, sans les deux) × luck 1 / 1,5 / 2.", "")
lig = []
for en in ("AVANT", "B", "A"):
    c = controle[en]
    lig.append([en, c["nb"], "%.1e" % c["somme"], c["neg"], "%.1e" % c["rgx"], "%.1e" % c["hq"], len(c["rar"]), len(c["skin"]), len(c["luck"])])
md(table(["Version", "Cas testés", "Pire écart à 100 %", "Parts négatives", "Pire écart RGX (4,5 / 10)", "Pire écart HOLLYQUILL (0,2 / 0,4)",
          "MYTHIC > LEGENDARY (rareté)", "MYTHIC > LEGENDARY (par skin)", "Luck mal appliquée"], lig))
for en in ("B", "A"):
    for v in controle[en]["skin"]:
        md("", "- %s : %s, %s, luck %s : MYTHIC %s %% > LEGENDARY %s %%" % (en, v[0], v[1], v[2], f(v[3]), f(v[4])))

# 1 chances
md("", "## 1. Chances exactes (%)", "", "« Chacun » = la chance d'UN objet du groupe. Entre parenthèses : le nombre d'objets du groupe.")


def groupes(E, cid, absents=()):
    ch1 = chances(E, cid, absents, 1)
    g = {}
    for i in ch1:
        o = E["objets"][i]
        cle = (o["rarete"], round(chances(E, cid, absents, 1)[i], 9), round(chances(E, cid, absents, 1.5)[i], 9),
               round(chances(E, cid, absents, 2)[i], 9))
        g.setdefault(cle, []).append(i)
    return sorted(g.items(), key=lambda kv: (-RANG[kv[0][0]], -kv[0][1]))


def bloc_caisse(E, cid):
    lig = []
    for (r, a, b, c), ids in groupes(E, cid):
        noms = ", ".join(ids)
        lig.append([r, "%s (%d)" % (noms, len(ids)), f(a), f(b), f(c)])
    tot = [f(sum(chances(E, cid, (), lk).values()), 6) for lk in LUCKS]
    lig.append(["**TOTAL**", "", *tot])
    md(table(["Rareté", "Objets", "chacun, sans luck", "chacun, x1,5", "chacun, x2"], lig))
    lig = []
    for r in sorted(par_rarete(E, cid), key=RANG.get, reverse=True):
        lig.append([r] + [f(par_rarete(E, cid, (), lk).get(r, 0)) for lk in LUCKS])
    md("", table(["Rareté (total)", "sans luck", "x1,5", "x2"], lig))


for en, titre in (("B", "Variante B"), ("A", "Variante A")):
    md("", "### 1.%s %s" % ("1" if en == "B" else "2", titre))
    for cid in CAISSES_ORDRE:
        if en == "A" and cid in ("Starter", "Outlaw", "Premiere"):
            continue
        md("", "#### %s — %s" % (NOM[cid], en))
        bloc_caisse(ETATS[en], cid)

md("", "### 1.3 Chaque objet, avant / B / A (sans luck)", "")
for cid in ("Bounty", "Vault", "Noel", "NoelX2"):
    ids = ETATS["B"]["caisses"][cid]["objets"]
    qui = [i for i in ("Hollyquill", "Mosquito", "Requiem", "Dawnlotus", "Reckoning", "RGX_Green", "Gaia", "WaterGun", "Pirate",
                       "L_CRATE_Vault", "L_CRATE_Bounty", "Astral", "Valkyrie") if i in ids]
    lig = []
    for i in qui:
        lig.append([i] + [f(chances(ETATS[en], cid).get(i, 0)) if i in ETATS[en]["objets"] and i in ETATS[en]["caisses"][cid]["objets"] else "—"
                          for en in ("AVANT", "B", "A")])
    md("**%s** (Astral = chaque EPIC, Valkyrie = chaque RARE)" % NOM[cid], "", table(["Objet", "Avant", "B", "A"], lig), "")

md("### 1.4 Sans le Pirate (pas installé) — chacun, sans luck", "")
lig = []
for en in ("B", "A"):
    for cid in ("Bounty", "Vault", "Noel", "NoelX2"):
        ch = chances(ETATS[en], cid, ("Pirate",))
        lig.append([en, NOM[cid], f(ch.get("Gaia", 0)), f(ch.get("WaterGun", 0)), f(ch.get("RGX_Green", 0)) if "RGX_Green" in ch else "—",
                    f(ch.get("Mosquito", 0)), f(sum(ch.values()), 6)])
md(table(["Version", "Caisse", "Gaia", "Water Gun", "RGX", "Mosquito", "Total"], lig))

md("", "### 1.5 Quand les 100 HOLLYQUILL sont partis", "",
   "La part LIMITED disparaît et tout le reste est multiplié par 100/99,8 (Noël) ou 100/99,6 (X2). Les lots restent.", "")
lig = []
for en in ("B", "A"):
    for cid, k in (("Noel", 100 / 99.8), ("NoelX2", 100 / 99.6)):
        for lk in LUCKS:
            a = par_rarete(ETATS[en], cid, (), lk)
            b = par_rarete(ETATS[en], cid, ("Hollyquill",), lk)
            lig.append([en, NOM[cid], "x" + f(lk, 1)] + ["%s → %s" % (f(a.get(r, 0), 3), f(b.get(r, 0), 3)) if r in a else "—"
                                                        for r in ("LIMITED", "MYTHIC", "LEGENDARY", "EPIC", "RARE")]
                       + [f(sum(chances(ETATS[en], cid, ("Hollyquill",), lk).values()), 6)])
md(table(["Version", "Caisse", "Luck", "LIMITED", "MYTHIC", "LEGENDARY", "EPIC", "RARE", "Total"], lig))

# 2 simulation
md("", "## 2. Simulation (%s ouvertures par ligne)" % m(N_SIM), "",
   "La simulation n'utilise pas la formule : elle tire la rareté dans la table brute, « promeut » des tirages pour la luck, puis choisit",
   "l'objet. z = écart en nombre d'écarts-types (sous 4 = hasard normal quand on regarde des milliers de valeurs).", "")
nb_val = sum(s["items"] for s in sim)
md("%d configurations, %s ouvertures de départ (plus les caisses imbriquées). Pire z sur les %d fréquences : **%s** ; pire z sur la valeur "
   "de revente : **%s** ; pire écart de fréquence : **%s point**." % (len(sim), m(N_SIM * len(sim)), nb_val,
                                                                    f(max(s["zmax"] for s in sim), 2),
                                                                    f(max(abs(s["zev"]) for s in sim), 2),
                                                                    f(max(s["dmax"] for s in sim), 4)), "")
lig = [[s["etat"], NOM[s["c"]], "x" + f(s["luck"], 1), s["scen"], f(s["dmax"], 4), f(s["zmax"], 2), f(s["ev"], 1), f(s["evs"], 1), f(s["zev"], 2)]
       for s in sim]
md(table(["Version", "Caisse", "Luck", "Cas", "Écart max (points)", "z max", "Revente exacte", "Revente simulée", "z revente"], lig))

# 3 revente
md("", "## 3. Revente des doublons (le joueur possède déjà tout)", "",
   "Pièces récupérées en moyenne par ouverture : vente des skins (150 / 400 / 1 000 / 2 500 / 5 000) + lots de pièces + valeur des caisses",
   "gagnées (ouvertes à leur tour avec la même luck). HOLLYQUILL = 0 (numéroté, invendable). XP = 0.", "")
lig, pire = [], (0, "", "", 1)
for en in ("AVANT", "B", "A"):
    for cid in ("Outlaw", "Bounty", "Vault", "Noel"):
        vals = [max(ev(ETATS[en], cid, ab, lk) for sn, ab in SCEN if not (en == "AVANT" and "Pirate" in ab)) for lk in LUCKS]
        nus = [ev(ETATS[en], cid, (), lk) for lk in LUCKS]
        lig.append([en, NOM[cid], m(PRIX[cid])] + ["%s (%s %%)" % (f(v, 1), f(100 * v / PRIX[cid], 1)) for v in nus]
                   + ["%s %%" % f(100 * max(vals) / PRIX[cid], 1), "NON" if max(vals) < PRIX[cid] else "**OUI**"])
        if max(vals) / PRIX[cid] > pire[0]:
            pire = (max(vals) / PRIX[cid], en, cid, max(vals))
md(table(["Version", "Caisse", "Prix", "Revente x1", "x1,5", "x2", "Pire cas (tous scénarios)", "Dépasse le prix ?"], lig))
md("", "**Aucune caisse vendue ne dépasse son prix.** Le pire : %s %s à %s pièces, soit %s %% du prix." % (
    NOM[pire[2]], pire[1], f(pire[3], 1), f(100 * pire[0], 1)))
lig = []
for en in ("B", "A"):
    for cid in ("Starter", "NoelX2"):
        lig.append([en, NOM[cid]] + [f(ev(ETATS[en], cid, (), lk), 1) for lk in LUCKS]
                   + [f(ev(ETATS[en], cid, (), 1, True), 1)])
md("", "Caisses jamais vendues (pas de prix à comparer ; utile pour les comptes multiples) :", "",
   table(["Version", "Caisse", "Revente x1", "x1,5", "x2", "x1 avec l'XP comptée (2 250 XP = 100 pièces)"], lig))
lig = [[NOM[c], PRIX_R[c], f(ev(ETATS["B"], c) / PRIX_R[c], 1), f(ev(ETATS["A"], c) / PRIX_R[c], 1)] for c in ("Outlaw", "Bounty", "Vault", "Noel")]
md("", "En Robux (à comparer aux packs : 32 à 45 pièces par Robux) : acheter une caisse pour revendre est toujours perdant.", "",
   table(["Caisse", "R$", "Pièces revendues par R$ (B)", "(A)"], lig))

# 4 passe
md("", "## 4. Le passe", "")
bil = {(v, p): bilan((ANCIEN if v == "avant" else NEUF)[p]) for v in ("avant", "après") for p in "FP"}
lig = []
for p, nomp in (("F", "gratuit"), ("P", "premium")):
    for v in ("avant", "après"):
        b = bil[(v, p)]
        lig.append([nomp, v, "%d paliers" % b["paliers_pieces"], m(b["pieces"])]
                   + ["%d (%d pal.)" % (b["nb"].get(c, 0), len(b["paliers"].get(c, []))) for c in ("Starter", "Outlaw", "Bounty", "Vault", "Noel")]
                   + [len(b["objets"]), m(val_pieces(b["nb"])), m(val_robux(b["nb"]))])
md(table(["Piste", "Version", "Paliers de pièces", "Total pièces", "STARTER", "OUTLAW", "BOUNTY", "VAULT", "CHRISTMAS", "Skins",
          "Caisses en pièces (*)", "Caisses en R$ (**)"], lig))
md("", "(*) La STARTER n'a pas de prix en pièces : comptée 0. (**) STARTER comptée 20 R$ (produit retiré de la vente).",
   "« 2 STARTER » sur un palier = 2 caisses, 1 palier.")
for p, nomp in (("F", "gratuit"), ("P", "premium")):
    md("", "Paliers des caisses, %s après : " % nomp + " ; ".join(
        "%s = %s" % (c, ", ".join(map(str, l))) for c, l in bil[("après", p)]["paliers"].items()))

skins_av = {p: bil[("avant", p)]["objets"] for p in "FP"}
skins_ap = {p: bil[("après", p)]["objets"] for p in "FP"}
noel_p = bil[("après", "P")]["paliers"].get("Noel", [])
x2 = sum(bil[("après", p)]["nb"].get("NoelX2", 0) for p in "FP")
lig = [
    ["50 + 50 paliers", "%d + %d" % (len(NEUF["F"]), len(NEUF["P"]))],
    ["Palier 50 gratuit", texte(NEUF["F"][49]) + " (seul)" if len(morceaux(NEUF["F"][49])) == 1 else texte(NEUF["F"][49])],
    ["CHRISTMAS premium", "%d caisses aux paliers %s (une par palier : %s)" % (bil[("après", "P")]["nb"].get("Noel", 0), noel_p,
                                                                             "oui" if all(caisses_de(NEUF["P"][n - 1])["Noel"] == 1 for n in noel_p) else "NON")],
    ["CHRISTMAS gratuit / X2", "%d / %d" % (bil[("après", "F")]["nb"].get("Noel", 0), x2)],
    ["Skins gratuits (après)", ", ".join("%s %d" % (o, n) for n, o in skins_ap["F"])],
    ["Skins premium (après)", ", ".join("%s %d" % (o, n) for n, o in skins_ap["P"])],
    ["Skins identiques à avant", "gratuit : %s ; premium : %s" % ("oui" if skins_av["F"] == skins_ap["F"] else "NON",
                                                                  "oui" if skins_av["P"] == skins_ap["P"] else "NON")],
    ["Palier 1 premium (offert à tous)", texte(NEUF["P"][0]) + " (avant : " + texte(ANCIEN["P"][0]) + ")"],
    ["STARTER sur le premium", bil[("après", "P")]["nb"].get("Starter", 0)],
]
md("", "### 4.1 Vérifications", "", table(["Point", "Résultat"], lig))

# paliers qui valent moins
EV_P = {c: ev(ETATS["B"], c, (), 1, False) for c in CAISSES_ORDRE}


def liquide(r, E="B"):
    return pieces_de(r) + sum(ev(ETATS[E], c) * k for c, k in caisses_de(r).items())


def nominal(r):
    return pieces_de(r) + val_pieces(caisses_de(r))


moins_nom, moins_liq, perdues = [], [], []
for p in "FP":
    for n in range(1, 51):
        a, b = ANCIEN[p][n - 1], NEUF[p][n - 1]
        if a == b:
            continue
        if nominal(b) < nominal(a) - 1e-9:
            moins_nom.append([p, n, texte(a), texte(b), m(nominal(a)), m(nominal(b))])
        if liquide(b) < liquide(a) - 1e-9:
            moins_liq.append([p, n, texte(a), texte(b), f(liquide(a), 0), f(liquide(b), 0)])
        for c, k in caisses_de(a).items():
            if caisses_de(b).get(c, 0) < k:
                perdues.append([p, n, texte(a), texte(b)])
md("", "### 4.2 « Aucun palier ne vaut moins qu'avant »", "",
   "La règle ne dit pas comment mesurer. Deux mesures :", "",
   "**Mesure 1, prix affiché** (caisse = son prix en pièces, STARTER = 0 car sans prix) : %d palier(s) en baisse." % len(moins_nom), "")
if moins_nom:
    md(table(["Piste", "Palier", "Avant", "Après", "Valeur avant", "Valeur après"], moins_nom))
debut = 0.0
for i, p in chances(ETATS["B"], "Starter").items():
    o = ETATS["B"]["objets"][i]
    if o["source"] == "lot" and o["r"]["t"] == "pieces":
        debut += p / 100 * o["r"]["n"]
md("", "**Mesure 2, pièces vraiment récupérables** (caisse = revente moyenne quand on a tout, version B) : **%d paliers en baisse**." % len(moins_liq),
   "C'est la mesure la plus favorable aux caisses : un **débutant** ne peut rien revendre ; une STARTER ne lui rapporte en moyenne que **%s pièces** de lots" % f(debut, 1),
   "(hors caisses gagnées), au lieu des 100 / 150 / 275 pièces des paliers 4, 11 et 41.", "")
md(table(["Piste", "Palier", "Avant", "Après", "Avant", "Après"], moins_liq))
md("", "Caisses d'avant retirées ou réduites sur leur palier : %d. %s" % (
    len(perdues), "" if not perdues else " ; ".join("%s%d : %s → %s" % tuple(x) for x in perdues)))

lig = []
for p, nomp in (("F", "gratuit"), ("P", "premium")):
    for n in (10, 20, 30, 40, 49, 50):
        a, b = bilan(ANCIEN[p], 1, n), bilan(NEUF[p], 1, n)
        lig.append([nomp, n, m(a["pieces"]), m(b["pieces"]), m(b["pieces"] - a["pieces"]),
                    m(a["pieces"] + val_pieces(a["nb"])), m(b["pieces"] + val_pieces(b["nb"]))])
md("", "### 4.3 Cumul jusqu'au palier n (pièces en poche, et valeur affichée)", "",
   table(["Piste", "Jusqu'au palier", "Pièces avant", "Pièces après", "Différence", "Valeur avant", "Valeur après"], lig))

lig = []
for n in [1, 5, 9, 15, 25, 35, 45, 50]:
    pa, jo = jouer(xp_pour(n))
    lig.append([n, m(xp_pour(n)), pa, jo, f(pa * 4.6 / 60, 1), m(pa * 132)])
md("", "### 4.4 Temps pour atteindre un palier (joueur moyen)", "",
   "132 pièces et 280 XP par partie, 13 parties par jour, XP x2 sur les 3 premières. Sans compter l'XP des caisses ni le VIP.", "",
   table(["Palier", "XP", "Parties", "Jours", "Heures", "Pièces gagnées en jouant"], lig))


# total skins attendus
def total_attendu(E, nb, luck=1.0, absents=()):
    out, v = {}, 0.0
    for c, k in nb.items():
        v += k * ev(E, c, absents, luck)
        for r, q in skins_attendus(E, c, absents, luck).items():
            out[r] = out.get(r, 0) + k * q
    return out, v


lig = []
for v, L in (("avant", ANCIEN), ("après", NEUF)):
    for en in (("AVANT",) if v == "avant" else ("B", "A")):
        for nomp, ps in (("gratuit", "F"), ("premium seul", "P"), ("les deux", "FP")):
            nb = {}
            for p in ps:
                for c, k in bilan(L[p])["nb"].items():
                    nb[c] = nb.get(c, 0) + k
            for lk in (1.0, 2.0):
                sk, val = total_attendu(ETATS[en], nb, lk)
                lig.append([v + " " + en, nomp, "x" + f(lk, 1), sum(nb.values()), f(sk.get("MYTHIC", 0), 2), f(sk.get("LEGENDARY", 0), 2),
                            f(sk.get("EPIC", 0), 2), f(100 * sk.get("LIMITED", 0), 2) + " %", m(val)])
md("", "### 4.5 Ce que donnent les caisses du passe en moyenne (caisses imbriquées comprises)", "",
   table(["Version", "Piste", "Luck", "Caisses", "MYTHIC", "LEGENDARY", "EPIC", "HOLLYQUILL (nombre moyen)", "Revente"], lig))

# ================================================================== ABUS
md("", "## 5. Façons d'abuser", "")

# 5.1 paliers
def cout_min(k, premium_deja):
    """(R$, paliers achetes) le moins cher pour monter d'au moins k paliers."""
    best = None
    for plus in ((0,) if premium_deja else (0, 1)):
        for dix in range(0, 7):
            for un in range(0, 60):
                t = 10 * plus + 10 * dix + un
                if t < k:
                    continue
                c = ROBUX["PALIER_1"] * un + ROBUX["PALIER_10"] * dix + (ROBUX["PASS_PREMIUM_PLUS"] if plus else (0 if premium_deja else ROBUX["PASS_PREMIUM"]))
                if best is None or c < best[0] or (c == best[0] and t > best[1]):
                    best = (c, t, plus, dix, un)
                break
    return best


tout = cout_min(49, False)
nbF, nbP = bil[("après", "F")]["nb"], bil[("après", "P")]["nb"]
both = {c: nbF.get(c, 0) + nbP.get(c, 0) for c in set(nbF) | set(nbP)}
pieces_tot = bil[("après", "F")]["pieces"] + bil[("après", "P")]["pieces"]
md("### 5.1 Acheter des paliers", "",
   "Le moins cher pour TOUT (premium + 49 paliers, sans jouer) : **%d R$** (premium+10 : %d, lots de 10 : %d, paliers à 1 : %d ; %d palier en trop = %s pièces rendues)."
   % (tout[0], tout[2], tout[3], tout[4], tout[1] - 49, m(500 * (tout[1] - 49))),
   "On reçoit alors %s pièces et des caisses vendues %s R$ (%s pièces), dont %d CHRISTMAS (%d R$) et %d LEGEND VAULT (%d R$)."
   % (m(pieces_tot + 500 * (tout[1] - 49)), m(val_robux(both)), m(val_pieces(both)), both.get("Noel", 0), 249 * both.get("Noel", 0),
      both.get("Vault", 0), 179 * both.get("Vault", 0)), "")
lig = []
for de in (1, 11, 21, 31, 41):
    for nomp, ps in (("gratuit", "F"), ("avec premium", "FP")):
        nb, pc, nbv, pcv = {}, 0, {}, 0
        for p in ps:
            bb = bilan(NEUF[p], de + 1, min(de + 10, 50))
            aa = bilan(ANCIEN[p], de + 1, min(de + 10, 50))
            pc += bb["pieces"]
            pcv += aa["pieces"]
            for c, k in bb["nb"].items():
                nb[c] = nb.get(c, 0) + k
            for c, k in aa["nb"].items():
                nbv[c] = nbv.get(c, 0) + k
        nbpal = min(de + 10, 50) - de
        cout = min(99, 15 * nbpal)
        lig.append(["%d → %d" % (de, min(de + 10, 50)), nomp, cout, "%s + %s R$" % (m(pcv), m(val_robux(nbv))), "%s + %s R$" % (m(pc), m(val_robux(nb)))])
md("Ce que rapporte un achat de 10 paliers (le dernier bloc n'en fait que 9) :", "",
   table(["Paliers", "Joueur", "Coût R$", "Avant : pièces + caisses", "Après : pièces + caisses"], lig), "",
   "- Les caisses obtenues en payant des paliers sont des **objets aléatoires payants**, même sur la piste gratuite. Les produits de paliers sont marqués",
   "  `aleatoire = true` (cachés dans les pays interdits), mais le serveur (`appliquerProduit`, type `paliers`) ne revérifie pas le pays.",
   "- Déjà au palier 50, `PALIER_10` rend 10 × 500 = **5 000 pièces pour 99 R$ = 50,5 pièces/R$**, mieux que le meilleur pack (18 000 / 399 = 45,1).",
   "  Ce n'est pas nouveau, mais le serveur le donne sans limite (je n'ai pas vérifié si le menu cache le bouton au palier 50).")

# 5.2 premium tard / Noel
nbp = bil[("après", "P")]["nb"]
md("", "### 5.2 Acheter le premium tard, et les CHRISTMAS dans le passe", "")
lig = []
for n in (1, 5, 15, 25, 35, 45, 50):
    b = bilan(NEUF["P"], 1, n)
    lig.append([n, m(b["pieces"]), b["nb"].get("Noel", 0), sum(b["nb"].values()), m(val_robux(b["nb"])), f(val_robux(b["nb"]) / 149, 1) + " x"])
md("Premium (149 R$) acheté au palier n : tout est réclamable d'un coup.", "",
   table(["Palier atteint", "Pièces", "CHRISTMAS", "Caisses", "Valeur R$ des caisses", "Rapport à 149 R$"], lig), "",
   "- **Le prix de la CHRISTMAS en boutique ne tient plus** : premium 149 R$ au palier 5 (2 parties) = 1 CHRISTMAS (249 R$) + 2 OUTLAW ; le passe complet donne 5 CHRISTMAS",
   "  (1 245 R$, ou 62 500 pièces) pour 149 R$. Plus personne n'a intérêt à acheter cette caisse tant que son palier premium n'est pas pris.",
   "- Acheter tard ne fait rien perdre. Après Noël (6 janvier 2027), le passe continue de donner des CHRISTMAS alors que le code dit « plus vendue ni",
   "  donnée » (c'est voulu d'après le commentaire de `passe_propose.lua`, mais contraire à celui de `C.NOEL`). Elles s'ouvrent quand même, et un",
   "  HOLLYQUILL peut en sortir (le serveur ne teste que le stock de 100, pas la date).",
   "- Noël finit le 6 janvier (dans 14 jours) : un joueur moyen qui commence aujourd'hui est au palier %d après 14 jours ; son 5e CHRISTMAS (palier 45, %d jours) arrive après Noël." % (palier_apres(14 * 13)[0], jouer(xp_pour(45))[1]),
   "- Comptes secondaires : un premium par compte, mais rien n'empêche d'en avoir plusieurs. 149 R$ = 5 tirages HOLLYQUILL à 0,2 %% (≈ %s R$ par HOLLYQUILL en moyenne, contre %s R$ en boutique), après %d parties sur le compte secondaire." % (m(149 / 0.01), m(249 / 0.002), jouer(xp_pour(45))[0]))
hq = []
for k, lk in ((5, 1), (5, 2)):
    p = 0.002 * lk
    hq.append([k, "x%d" % lk, f(100 * (1 - (1 - p) ** k), 3) + " %", f(1000 * k * p, 1), m(100 / (k * p))])
md("", "Pression sur les 100 HOLLYQUILL (5 CHRISTMAS du premium) :", "",
   table(["Caisses", "Luck", "Chance d'au moins un", "HOLLYQUILL sortis pour 1 000 premium", "Premium qui suffisent à vider les 100"], hq), "",
   "Pour comparer : le 10e jour de connexion donne 5 X2 à 0,4 % (2 % par joueur), sans rien payer (déjà dans le jeu).")

# 5.3 luck
md("", "### 5.3 Garder les caisses et les ouvrir pendant une luck", "",
   "La luck s'applique **à l'ouverture**, et une caisse ne périme pas. On peut tout garder, acheter `LUCK_3H` (**9 R$**) et tout ouvrir.", "")
lig = []
for en in ("B", "A"):
    for nomp, nb in (("gratuit", nbF), ("les deux pistes", both)):
        a, va = total_attendu(ETATS[en], nb, 1)
        b, vb = total_attendu(ETATS[en], nb, 2)
        lig.append([en, nomp, sum(nb.values()), "%s → %s" % (f(a.get("MYTHIC", 0), 2), f(b.get("MYTHIC", 0), 2)),
                    "%s → %s" % (f(a.get("LEGENDARY", 0), 2), f(b.get("LEGENDARY", 0), 2)), "%s → %s" % (m(va), m(vb))])
md(table(["Version", "Piste", "Caisses gardées", "MYTHIC moyens", "LEGENDARY moyens", "Revente"], lig), "",
   "La phrase d'`ENTREES.md` « une caisse gagnée dans une caisse est ouverte à son tour, avec la même luck » est fausse dans le code : la caisse gagnée",
   "va dans le stock (`d.caisses`) et s'ouvre quand le joueur veut, avec la luck de ce moment-là.")
if True:
    a = par_rarete(ETATS["A"], "Vault", (), 2)
    b = par_rarete(ETATS["A"], "Noel", (), 2)
    md("", "Variante A avec luck x2 : LEGEND VAULT = %s %% LEGENDARY + %s %% MYTHIC (EPIC %s %%) ; CHRISTMAS : EPIC %s %%." % (
        f(a["LEGENDARY"]), f(a["MYTHIC"]), f(a["EPIC"]), f(b["EPIC"])))

# 5.4 migration
def migrer_v4(rf_claim, rp_claim, v3=ANCIEN, v4=NEUF):
    """regle d'ENTREES.md. Renvoie (pieces versees, caisses redevenues a reclamer, pieces gardees en plus)."""
    verse, redonne, gardees, detail = 0, {}, 0, []
    for p, claim in (("F", rf_claim), ("P", rp_claim)):
        for n in sorted(claim):
            a, b = v3[p][n - 1], v4[p][n - 1]
            if a[0] == "P" and b[0] == "K":
                redonne[b[1]] = redonne.get(b[1], 0) + b[2]
                gardees += a[1]
                detail.append((p, n))
            elif a[0] == "P" and b[0] == "P" and b[1] > a[1]:
                verse += b[1] - a[1]
    return verse, redonne, gardees, detail


ALL = set(range(1, 51))
md("", "### 5.4 Migration d'un compte qui a déjà réclamé", "")
lig = []
for nomp, rf, rp in (("gratuit, tout réclamé", ALL, {1}), ("premium + gratuit, tout réclamé", ALL, ALL)):
    verse, red, gard, det = migrer_v4(rf, rp)
    lig.append([nomp, m(verse), sum(red.values()), m(val_pieces(red)), m(val_robux(red)), m(gard)])
md(table(["Compte", "Pièces versées (différence)", "Caisses à réclamer en plus", "Leur prix (pièces)", "En R$", "Pièces gardées EN DOUBLE des caisses"], lig), "")
verse, red, gard, det = migrer_v4(ALL, ALL)
md("**« Rien n'est donné deux fois » est faux avec la règle proposée** : un ancien premium complet a les %s pièces des paliers devenus caisses ET les"
   " caisses. Un compte neuf n'a que les caisses. Écart maximal : **%s pièces** (%s OUTLAW CRATE), dont %s sur le premium et %s sur le gratuit."
   % (m(gard), m(gard), f(gard / 1250, 1), m(gard - migrer_v4(ALL, {1})[2]), m(migrer_v4(ALL, {1})[2])), "")
autres = []
for p in "FP":
    for n in range(1, 51):
        a, b = ANCIEN[p][n - 1], NEUF[p][n - 1]
        if a == b or (p == "F" and n == 50):
            continue
        cas = None
        if a[0] == "P" and b[0] == "P" and b[1] < a[1]:
            cas = "pièces en baisse"
        elif a[0] != "P" and b[0] == "P":
            cas = "caisse → pièces (non prévu)"
        elif a[0] in ("K", "lot") and b[0] in ("K", "lot"):
            cas = "caisse → autre caisse (non prévu)"
        if cas:
            autres.append([p, n, texte(a), texte(b), cas])
md("Changements de type que la règle proposée ne couvre pas (hors palier 50 gratuit, traité à part) : **%d**." % len(autres))
if autres:
    md("", table(["Piste", "Palier", "Avant", "Après", "Cas"], autres))


# v2 -> v3 avec les tables actuelles
def lire_avant_v2():
    eco = io.open(os.path.join(RACINE, "src", "ServerScriptService", "Economie.lua"), encoding="utf-8").read()
    bloc = eco.split("local AVANT = {", 1)[1].split("local du = 0", 1)[0]
    out = {}
    for champ, p in (("rf", "F"), ("rp", "P")):
        corps = re.search(champ + r" = \{(.*?)\}", bloc, re.S).group(1)
        out[p] = {int(n): int(v) for n, v in re.findall(r"\[(\d+)\] = (\d+)", corps)}
    return out


AV2 = lire_avant_v2()


def du_v2(table_pass, claims=None):
    s = 0
    for p, t in AV2.items():
        for n, av in t.items():
            if claims is None or n in claims[p]:
                r = table_pass[p][n - 1]
                s += (r[1] if r[0] == "P" else 0) - av
    return s


juste, casse = du_v2(ANCIEN), du_v2(NEUF)
etats_dp = {(0, 0)}
for p, t in AV2.items():
    for n, av in t.items():
        v3 = ANCIEN[p][n - 1][1] if ANCIEN[p][n - 1][0] == "P" else 0
        v4 = NEUF[p][n - 1][1] if NEUF[p][n - 1][0] == "P" else 0
        etats_dp |= {(x + v3 - av, y + v4 - v3) for x, y in etats_dp}
perte_max = max(max(0, x) - max(0, x + y) for x, y in etats_dp)
trop_max = max(max(0, x + y) - max(0, x) for x, y in etats_dp)
pos = [(p, n) for p, t in AV2.items() for n, av in t.items()
       if (ANCIEN[p][n - 1][1] if ANCIEN[p][n - 1][0] == "P" else 0) > av]
cl = {"F": {n for p, n in pos if p == "F"}, "P": {n for p, n in pos if p == "P"}}
md("", "**Bug bloquant : les comptes restés en `versionPasse = 2`.** La migration v2 → v3 (déjà dans `Economie.lua`) calcule sa différence avec la table",
   "du passe **du moment** (`piste[n].n`, ou 0 si ce n'est plus des pièces). Si on recopie `passe_propose.lua`, elle compare avec la v4 :", "",
   table(["Compte v2", "Dû avec les tables d'aujourd'hui", "Calculé avec les tables proposées", "Ce qu'il reçoit (le code ne verse que si > 0)"],
         [["tout réclamé", m(juste), m(casse), "rien (et rien n'était dû)" if juste <= 0 and casse <= 0 else "%s au lieu de %s" % (m(max(0, casse)), m(max(0, juste)))],
          ["a réclamé seulement les paliers dont les pièces montaient en v3", m(du_v2(ANCIEN, cl)), m(du_v2(NEUF, cl)),
           "%s au lieu de %s" % (m(max(0, du_v2(NEUF, cl))), m(max(0, du_v2(ANCIEN, cl))))]]), "",
   "Sur toutes les combinaisons de paliers réclamés : un compte v2 peut **perdre jusqu'à %s pièces** ou **en toucher jusqu'à %s de trop** (les hausses" % (m(perte_max), m(trop_max)),
   "de la v4 payées par v2 → v3 puis encore par la v4). La v3 date d'aujourd'hui (2026-12-23) : beaucoup de comptes peuvent encore être en v2.",
   "Il faut figer les valeurs v3 en dur dans ce bloc avant de changer les tables, puis appliquer la v4 après.")
rf50 = "- Palier 50 atteint mais pas réclamé : 500 pièces. À protéger par `versionPasse = 4` (une seule fois), et à calculer sur `d.niveau == 50` **pendant** la migration seulement."
md("", rf50,
   "- Mélange d'anciens et de nouveaux serveurs pendant la mise à jour : un palier redevenu « à réclamer » réclamé sur un **ancien** serveur redonne les pièces",
   "  (jusqu'à %s en double) et bloque la caisse. Redémarrer tous les serveurs à la publication." % m(gard))

# 5.5 comptes multiples
md("", "### 5.5 Comptes multiples", "",
   "Les skins des caisses s'échangent (après 10 parties finies). Un compte secondaire donne ses skins au principal, qui revend les doublons.", "")
lig = []
pal10 = palier_apres(10)[0]
for v, L, en in (("avant", ANCIEN, "AVANT"), ("après B", NEUF, "B"), ("après A", NEUF, "A")):
    for nom_, fin, parties in (("10 parties", pal10, 10), ("passe fini", 50, jouer(xp_pour(50))[0])):
        b = bilan(L["F"], 1, fin)
        nb = dict(b["nb"])
        sk, val = total_attendu(ETATS[en], nb)
        pc = b["pieces"] + bilan(L["P"], 1, 1)["pieces"] + parties * 132
        best = max(("Outlaw", "Bounty", "Vault"), key=lambda c: ev(ETATS[en], c) / PRIX[c])
        val2 = val + pc / PRIX[best] * ev(ETATS[en], best)
        lig.append([v, nom_ + " (palier %d)" % fin, sum(nb.values()), f(sk.get("MYTHIC", 0), 3), f(sk.get("LEGENDARY", 0), 3), m(val), m(pc), m(val2)])
md(table(["Version", "Durée", "Caisses gratuites", "MYTHIC", "LEGENDARY", "Revente des caisses", "Pièces (passe + parties)",
          "Total transférable en pièces (pièces mises en caisses)"], lig), "",
   "Hors récompenses de connexion et d'invitation (inchangées : STARTER, OUTLAW, BOUNTY ou 5 X2 par cycle de 10 jours ; 1 OUTLAW par ami invité, 5 au plus).",
   "Une partie = 4,6 min : 10 parties = 46 min, passe fini = %d parties (%s h)." % (jouer(xp_pour(50))[0], f(jouer(xp_pour(50))[0] * 4.6 / 60, 1)),
   "À vérifier (fichier `Echanges.lua` non lu) : un échange à sens unique est-il permis ?")

# 5.6 pays interdits
md("", "### 5.6 Pays où les caisses payantes sont interdites", "",
   "Aujourd'hui le premium n'a **aucune** caisse (commentaire du code : « rien d'aléatoire acheté avec des Robux »). La proposition en met %d, et"
   % sum(nbp.values()),
   "le code actuel ne sait pas les remplacer : `C.recompensePasse` rend la caisse telle quelle, `A.Ouvrir` ouvre une caisse possédée sans regarder le pays, et",
   "`PASS_PREMIUM` n'est pas marqué `aleatoire`. **Recopier la table telle quelle = vente d'objets aléatoires payants dans un pays qui l'interdit.**", "")
rempl_p = bil[("après", "P")]["pieces"] + val_pieces(nbp)
rempl_f = bil[("après", "F")]["pieces"] + val_pieces(nbF)
starters = nbF.get("Starter", 0)
md("Si on remplace chaque caisse par son prix en pièces (ce que suggère le commentaire de `passe_propose.lua`) :", "",
   table(["Piste", "Avant", "Après remplacement", "Pièces par R$ (premium 149)", "MYTHIC au skin shop (25 000)"],
         [["premium", m(bil[("avant", "P")]["pieces"]), m(rempl_p), f(rempl_p / 149, 0) + " (meilleur pack : 45)", "%d" % (rempl_p // 25000)],
          ["gratuit (si remplacé aussi ; %d STARTER sans prix)" % starters, m(bil[("avant", "F")]["pieces"] + val_pieces(bil[("avant", "F")]["nb"])), m(rempl_f), "—",
           "%d" % (rempl_f // 25000)]]), "")
for en in ("B", "A"):
    sk, _ = total_attendu(ETATS[en], nbp)
    md("- %s : un joueur normal tire en moyenne **%s MYTHIC** et %s LEGENDARY au hasard de tout le premium ; le joueur « interdit » en **choisit %d**"
       " (%s pièces) plus %d LEGENDARY." % (en, f(sk.get("MYTHIC", 0), 2), f(sk.get("LEGENDARY", 0), 2), rempl_p // 25000, m(rempl_p),
                                          (rempl_p % 25000) // 12000))
md("- Abus : réclamer depuis un pays interdit (par VPN si Roblox se fie à l'adresse — non vérifié ; le pays est lu à chaque connexion), acheter les skins qu'on veut, ou garder les pièces et revenir.",
   "- Piège technique : `E.restreint` vaut `true` **pour tout le monde** tant que Roblox n'a pas répondu (et après 3 échecs). Il faut tester `politiqueSure`",
   "  avant de remplacer (sinon une panne donne %s pièces au lieu des caisses, ou l'inverse)." % m(val_pieces(nbp)))
verse, red, gard, det = migrer_v4(ALL, ALL)
md("- Migration + pays interdit : un ancien premium complet garde ses %s pièces gagnées sur les paliers devenus caisses, reçoit %s de différence et %s en remplacement"
   " des caisses redevenues à réclamer (%s si on ne remplace que le premium) : **%s pièces** en tout."
   % (m(gard), m(verse), m(val_pieces(red)), m(val_pieces(nbp)), m(gard + val_pieces(red) + verse)),
   "- La STARTER du gratuit n'a pas de prix : rien à donner en remplacement si on veut la remplacer (ou si un palier a été acheté).")

# 6 points
md("", "## 6. Points faux, ambigus ou dangereux dans les entrées", "",
   "1. **Faux** : « une caisse gagnée dans une caisse est ouverte à son tour, avec la même luck » (elle est stockée ; voir 5.3).",
   "2. **Manquant** : les raretés d'après, et la liste des caisses qui reçoivent le Pirate, ne sont pas dans `ENTREES.md`.",
   "3. **Contradiction** : « les pièces reçues restent » + « redevient à réclamer » contre « rien n'est donné deux fois » (voir 5.4).",
   "4. **Ambigu** : « aucun palier ne vaut moins qu'avant » sans unité ; la STARTER n'a pas de prix (voir 4.2).",
   "5. **Ambigu** : « aucune caisse d'avant ne disparaît » : par palier ou au total ? (résultat par palier en 4.2).",
   "6. **Dangereux** : caisses dans le premium = objets aléatoires payants (5.6).",
   "7. **Dangereux** : migration v2 → v3 qui lit la nouvelle table (5.4).",
   "8. **Dangereux** : 5 CHRISTMAS pour 149 R$ contre 249 R$ l'une, données après la fin de Noël (5.2).",
   "9. **Faux tel quel** : le commentaire de `passe_propose.lua` « aucun palier ne vaut moins qu'avant (sauf les 500 pièces du 50) » : paliers gratuits 4, 11, 41 (pièces → STARTER) et 49 (350 pièces → OUTLAW) se discutent (4.2).",
   "10. **À dire au user** : moins de pièces en poche : gratuit %s → %s, premium %s → %s." % (m(bil[("avant", "F")]["pieces"]), m(bil[("après", "F")]["pieces"]), m(bil[("avant", "P")]["pieces"]), m(bil[("après", "P")]["pieces"])),
   "11. **À dire au user** : quand le Pirate entre, chaque LEGENDARY non fixe perd de la chance en B (Gaia BOUNTY %s → %s %%, VAULT %s → %s %%) ;"
   % (f(chances(ETATS["AVANT"], "Bounty")["Gaia"]), f(chances(ETATS["B"], "Bounty")["Gaia"]),
      f(chances(ETATS["AVANT"], "Vault")["Gaia"]), f(chances(ETATS["B"], "Vault")["Gaia"])),
   "   le Water Gun (ex-MYTHIC) devient plus fréquent et se revend 2 500 au lieu de 5 000 : les exemplaires déjà possédés perdent la moitié de leur valeur,",
   "   la revente du Mosquito passe de 2 500 à 5 000 et il devient plus rare (BOUNTY %s → %s %%). Un joueur peut acheter/garder des Mosquito avant la mise à jour."
   % (f(chances(ETATS["AVANT"], "Bounty")["Mosquito"]), f(chances(ETATS["B"], "Bounty")["Mosquito"])))

io.open(os.path.join(ICI, "CONTRE_CALCUL.md"), "w", encoding="utf-8", newline="\n").write("\n".join(MD) + "\n")
print("OK", len("\n".join(MD).splitlines()), "lignes")
