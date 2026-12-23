# -*- coding: utf-8 -*-
"""
SIX SHOTS - etude economie v6 : calcul EXACT + SIMULATION des caisses et du passe (avant / apres).
Lit proposition.json (a cote), ecrit resultats.txt (a cote). Rien d'autre n'est touche.
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I simulation.py
"""
import json, os, sys, time
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
J = json.load(open(os.path.join(ICI, "proposition.json"), encoding="utf-8"))
RAR, LOTS, SKINS = J["raretes"], J["lots"], J["skins"]
ORDRE = ["Starter", "Outlaw", "Bounty", "Vault", "Noel", "NoelX2"]
NOMS = {"Starter": "STARTER", "Outlaw": "OUTLAW", "Bounty": "BOUNTY", "Vault": "VAULT", "Noel": "NOEL", "NoelX2": "NOEL X2"}
RANGS = ["LIMITED", "MYTHIC", "LEGENDARY", "EPIC", "RARE", "UNCOMMON", "COMMON"]
N_TIRAGES = 2_000_000          # ouvertures simulees par caisse et par luck (apres) ; 1 000 000 pour l'etat actuel
N_JOUEURS = 4000               # joueurs simules par scenario (temps pour un premier skin)
rng = np.random.default_rng(20261223)
sorties, echecs = [], []


def dire(s=""):
    sorties.append(s)


def titre(s):
    dire(); dire("=" * 100); dire(s); dire("=" * 100)


def verifier(nom, ok, detail=""):
    dire(f"  [{'OK' if ok else 'ECHEC'}] {nom}" + (f" : {detail}" if detail else ""))
    if not ok:
        echecs.append(nom)


def rarete(e):
    return LOTS[e]["rarete"] if e in LOTS else SKINS[e]


def entrees(c):
    res = []
    for e in c["entrees"]:
        res += J["groupes"][e[1:]] if e.startswith("@") else [e]
    return res


CAISSES = {v: {k: dict(c, liste=entrees(c)) for k, c in J[v]["caisses"].items()} for v in ("avant", "apres")}


# --------------------------------------------------------------------------------------------------
# CHANCES : meme formule que C.chances (LobbyCommun.lua), plus la table facultative « fixe »
# --------------------------------------------------------------------------------------------------
def chances(c, luck=1.0, manquants=()):
    par = {}
    for e in c["liste"]:
        if e not in manquants:
            par.setdefault(rarete(e), []).append(e)
    total = sum(p for r, p in c["pct"].items() if r in par)
    part = {r: c["pct"].get(r, 0) * 100 / total for r in par}
    if luck > 1:
        plus = 0.0
        for r in part:
            if RAR[r]["rang"] >= 5:
                plus += part[r] * (luck - 1)
                part[r] *= luck
        for r in sorted((r for r in part if RAR[r]["rang"] < 5), key=lambda r: RAR[r]["rang"]):
            pris = min(plus, part[r])
            part[r] -= pris
            plus -= pris
        if plus > 1e-9:
            s = sum(part.values())
            part = {r: p * 100 / s for r, p in part.items()}
    res = {}
    for r, l in par.items():
        k = part[r] / c["pct"][r] if c["pct"][r] else 0
        fx = {e: v * k for e, v in c.get("fixe", {}).items() if e in l}
        autres = [e for e in l if e not in fx]
        for e in l:
            res[e] = fx[e] if (e in fx and autres) else (part[r] - sum(fx.values())) / len(autres) if autres else part[r] / len(l)
    return res


def par_rarete(ch):
    res = {}
    for e, p in ch.items():
        res[rarete(e)] = res.get(rarete(e), 0) + p
    return res


def fmt(p):
    return f"{p:.3f}".rstrip("0").rstrip(".")


# valeur exacte de ce que rend UNE ouverture, caisses gagnees ouvertes a leur tour.
# mode "revente" : pieces + chaque skin vendu au prix d'un doublon (joueur qui possede deja tout : le pire cas)
# mode "direct"      : pieces + chaque skin a son prix « skin shop » (ce que vaut un skin qu'on n'a pas encore)
# mode "echangeable" : seulement les skins (les pieces et l'XP d'un 2e compte ne se donnent pas)
def valeur(version, cid, luck, mode="revente"):
    v = 0.0
    for e, p in chances(CAISSES[version][cid], luck).items():
        if e in LOTS:
            l = LOTS[e]
            x = valeur(version, l["caisse"], luck, mode) if "caisse" in l else (0 if mode == "echangeable" else l.get("pieces", 0))
        elif mode == "direct":
            x = RAR[SKINS[e]]["direct"]
        else:
            x = RAR[SKINS[e]]["vente"]
        v += p / 100 * x
    return v


# --------------------------------------------------------------------------------------------------
t0 = time.time()
dire("SIX SHOTS - ETUDE ECONOMIE V6 - RESULTATS (fichier ecrit par simulation.py, ne pas modifier a la main)")

titre("1. CHANCES PAR RARETE (exact), sans luck / avec luck x2")
for v in ("avant", "apres"):
    dire(); dire(f"--- {v.upper()} ---")
    dire(f"{'caisse':<9}{'luck':>5}" + "".join(f"{r:>11}" for r in RANGS) + f"{'total':>9}{'skin':>9}")
    for cid in ORDRE:
        for luck in (1, 2):
            ch = chances(CAISSES[v][cid], luck)
            pr = par_rarete(ch)
            sk = sum(p for e, p in ch.items() if e not in LOTS)
            dire(f"{NOMS[cid]:<9}{'x' + str(luck):>5}" + "".join(f"{fmt(pr[r]) if r in pr else '-':>11}" for r in RANGS)
                 + f"{fmt(sum(ch.values())):>9}{fmt(sk):>9}")

titre("2. CHANCE DE CHAQUE ENTREE, APRES (exact, en %)")
for cid in ORDRE:
    c = CAISSES["apres"][cid]
    a, b = chances(c, 1), chances(c, 2)
    dire(); dire(f"{NOMS[cid]} ({len(a)} entrees)")
    for e in sorted(a, key=lambda e: -RAR[rarete(e)]["rang"]):
        dire(f"   {rarete(e):<10}{e:<16}{fmt(a[e]):>9}{fmt(b[e]):>10}")

titre("3. SIMULATION DES OUVERTURES : chances tirees contre chances exactes")
dire("ecart = plus grand ecart entre tirage et calcul, en points de % ; sigmas = le meme en ecarts-types (normal : < 4)")


def tirer(ch, n):
    noms = list(ch)
    cum = np.cumsum([ch[e] for e in noms]) / sum(ch.values())
    cum[-1] = 1.0
    return noms, np.searchsorted(cum, rng.random(n), side="right")


def revente_simulee(version, cid, luck, n):
    noms, idx = tirer(chances(CAISSES[version][cid], luck), n)
    val = np.zeros(len(noms))
    for i, e in enumerate(noms):
        val[i] = LOTS[e].get("pieces", 0) if e in LOTS else RAR[SKINS[e]]["vente"]
    r = val[idx]
    for i, e in enumerate(noms):
        if e in LOTS and "caisse" in LOTS[e]:
            m = np.flatnonzero(idx == i)
            if len(m):
                r[m] = revente_simulee(version, LOTS[e]["caisse"], luck, len(m))[0]
    return r, noms, idx


pire = 0
revente_mc = {}
for v in ("avant", "apres"):
    n = N_TIRAGES if v == "apres" else 1_000_000
    dire(); dire(f"--- {v.upper()} ({n:,} ouvertures par ligne) ---".replace(",", " "))
    for cid in ORDRE:
        for luck in (1, 2):
            ch = chances(CAISSES[v][cid], luck)
            r, noms, idx = revente_simulee(v, cid, luck, n)
            f = np.bincount(idx, minlength=len(noms)) / n * 100
            p = np.array([ch[e] for e in noms])
            z = np.abs(f - p) / np.sqrt(p * (100 - p) / n)
            pire = max(pire, z.max())
            revente_mc[v, cid, luck] = (r.mean(), r.std() / np.sqrt(n))
            pr = {}
            for e, x in zip(noms, f):
                pr[rarete(e)] = pr.get(rarete(e), 0) + x
            dire(f"  {NOMS[cid]:<8} x{luck}  ecart {np.abs(f - p).max():.4f}  sigmas {z.max():.2f}  "
                 + "  ".join(f"{q[:4]} {pr[q]:.3f}" for q in RANGS if q in pr)
                 + (f"  | RGX {f[noms.index('RGX_Green')]:.3f}" if "RGX_Green" in noms else "")
                 + (f"  | HOLLYQUILL {f[noms.index('Hollyquill')]:.3f}" if "Hollyquill" in noms else ""))

titre("4. OUVRIR POUR REVENDRE : pieces rendues par caisse a un joueur qui possede DEJA TOUT")
dire("(chaque skin tire est vendu au prix du doublon ; caisses gagnees ouvertes aussi). HOLLYQUILL ne se vend pas.")
dire(f"{'caisse':<9}{'prix':>7}{'version':>9}{'luck':>6}{'exact':>10}{'simule':>10}{'+/-':>7}{'% du prix':>11}{'pieces par Robux':>18}")
rendu = {}
for cid in ORDRE:
    for v in ("avant", "apres"):
        for luck in (1, 2):
            x = valeur(v, cid, luck)
            m, se = revente_mc[v, cid, luck]
            prix = J["prix"].get(cid)
            rendu[v, cid, luck] = x
            dire(f"{NOMS[cid]:<9}{prix['pieces'] if prix else 'cadeau':>7}{v:>9}{'x' + str(luck):>6}{x:>10.1f}{m:>10.1f}{2 * se:>7.1f}"
                 + (f"{100 * x / prix['pieces']:>10.1f}%{x / prix['robux']:>18.1f}" if prix else ""))
dire("Repere : le meilleur pack de pieces donne 45,1 pieces par Robux (18 000 pour 399).")

titre("4 bis. A QUOI SERT CHAQUE CAISSE : skins obtenus en moyenne pour la meme depense (apres, sans luck)")


def skins_moyens(version, cid, luck=1):
    """nombre moyen de skins de chaque rarete dans UNE caisse, caisses gagnees comprises"""
    res = {}
    for e, p in chances(CAISSES[version][cid], luck).items():
        if e in LOTS and "caisse" in LOTS[e]:
            for r, x in skins_moyens(version, LOTS[e]["caisse"], luck).items():
                res[r] = res.get(r, 0) + p / 100 * x
        elif e in SKINS:
            res[SKINS[e]] = res.get(SKINS[e], 0) + p / 100
    return res


dire("(caisses gagnees comprises ; « valeur » d'UNE caisse = pieces + skins au prix du skin shop, HOLLYQUILL compte 0)")
dire(f"{'':<34}" + "".join(f"{r:>12}" for r in ("UNCOMMON", "RARE", "EPIC", "LEGENDARY", "MYTHIC", "LIMITED")) + f"{'valeur':>10}{'% prix':>8}{'avant':>8}")
for unite, div in (("pour 10 000 pieces", 10000), ("pour 100 Robux", 100)):
    for cid in ("Outlaw", "Bounty", "Vault", "Noel"):
        px = J["prix"][cid]["pieces" if div == 10000 else "robux"]
        m = skins_moyens("apres", cid)
        d = valeur("apres", cid, 1, "direct")
        dire(f"{NOMS[cid] + ' ' + unite:<34}" + "".join(f"{m.get(r, 0) * div / px:>12.3f}" for r in ("UNCOMMON", "RARE", "EPIC", "LEGENDARY", "MYTHIC", "LIMITED"))
             + (f"{d:>10.0f}{100 * d / px:>7.0f}%{100 * valeur('avant', cid, 1, 'direct') / px:>7.0f}%" if div == 10000 else ""))
dire()
for v in ("avant", "apres"):
    ch = chances(CAISSES[v]["Starter"])
    dire(f"Une STARTER {v} donne en moyenne : {sum(p / 100 * LOTS[e].get('pieces', 0) for e, p in ch.items() if e in LOTS):.0f} pieces, "
         f"{sum(p / 100 * LOTS[e].get('xp', 0) for e, p in ch.items() if e in LOTS):.0f} XP, {sum(p for e, p in ch.items() if e not in LOTS) / 100:.2f} skin UNCOMMON, "
         f"{ch['L_CRATE_Outlaw'] / 100:.3f} OUTLAW, {ch['L_CRATE_Bounty'] / 100:.3f} BOUNTY")
for v in ("avant", "apres"):
    dire(f"Cadeau du 10e jour pendant Noel, 5 NOEL X2, {v} : skins {', '.join(f'{r} {5 * x:.2f}' for r, x in skins_moyens(v, 'NoelX2').items())}"
         f" ; valeur {5 * valeur(v, 'NoelX2', 1, 'direct'):.0f} (hors HOLLYQUILL)")

titre("5. PASSE : AVANT / APRES")


def lire(r):
    d = {"P": 0, "Starter": 0, "Outlaw": 0, "Bounty": 0, "Vault": 0, "skins": []}
    for x in r.split("+"):
        if x.startswith("P") and x[1:].isdigit():
            d["P"] += int(x[1:])
        elif x.startswith("O:"):
            d["skins"].append(x[2:])
        else:
            nom, _, k = x.partition("*")
            d[nom] += int(k or 1)
    return d


def cout(n):
    return min(150 + 75 * (max(1, n) - 1), 2250)


XP_CUMUL = [0, 0]
for n in range(1, 50):
    XP_CUMUL.append(XP_CUMUL[-1] + cout(n))
TYPES = ["P", "Starter", "Outlaw", "Bounty", "Vault"]
PISTE = {(v, p): [lire(r) for r in J[v][p]] for v in ("avant", "apres") for p in ("gratuit", "premium")}
dire(f"{'palier':>6}{'XP total':>9}  {'GRATUIT avant':<16}{'GRATUIT apres':<16}{'PREMIUM avant':<16}{'PREMIUM apres':<16}")
for n in range(50):
    g0, g1, p0, p1 = J["avant"]["gratuit"][n], J["apres"]["gratuit"][n], J["avant"]["premium"][n], J["apres"]["premium"][n]
    dire(f"{n + 1:>6}{XP_CUMUL[n + 1]:>9}  {g0:<16}{g1 + (' *' if g1 != g0 else ''):<16}{p0:<16}{p1 + (' *' if p1 != p0 else ''):<16}")
dire("(* = palier change)")
dire()
for p in ("gratuit", "premium"):
    for v in ("avant", "apres"):
        L = PISTE[v, p]
        tot = {t: sum(x[t] for x in L) for t in TYPES}
        sk = [s for x in L for s in x["skins"]]
        caisses = sum(tot[t] * J["prix"][t]["pieces"] for t in ("Outlaw", "Bounty", "Vault"))
        direct = sum(RAR[SKINS[s]]["direct"] for s in sk if SKINS[s] != "COMMON")
        st = tot["Starter"] * valeur(v, "Starter", 1, "direct")
        dire(f"{p:<8} {v:<6} pieces {tot['P']}, STARTER {tot['Starter']}, OUTLAW {tot['Outlaw']}, BOUNTY {tot['Bounty']}, VAULT {tot['Vault']}"
             f" | caisses au prix en pieces (hors STARTER) {caisses} | skins hors depart au prix direct {direct} | TOTAL {tot['P'] + caisses + direct}, avec le contenu moyen des STARTER {tot['P'] + caisses + direct + st:.0f}"
             f" | skins : {', '.join(sk)}")

titre("6. TEMPS DE JEU POUR UN PREMIER SKIN DE CHAQUE RARETE, SANS RIEN PAYER")
CYCLE = 4.6 / 60               # heures par partie (4 min de match + vote + chargement)
PAR_JOUR = 13                  # parties par jour (1 h)
PROFILS = {"debutant": (54, 120), "moyen": (132, 280), "fort": (305, 655)}   # pieces, XP par partie (voir HYPOTHESES.md)
CONNEXION = [("P", 50), ("P", 75), ("Starter", 1), ("P", 100), ("XP", 300), ("P", 125), ("Outlaw", 1), ("XP", 500), ("P", 200), ("BP", 250)]
SUIVIS = ["UNCOMMON", "RARE", "EPIC", "LEGENDARY", "MYTHIC"]
K = list(SKINS)
IDX = {s: i for i, s in enumerate(K)}
RK = np.array([SUIVIS.index(SKINS[s]) if SKINS[s] in SUIVIS else -1 for s in K])
VENTE = np.array([RAR[SKINS[s]]["vente"] for s in K])
COUTS = np.array([10 ** 12] + [cout(n) for n in range(1, 50)] + [10 ** 12])
POUR = ["Starter", "Outlaw", "Bounty", "Vault"]
PRIX = [0] + [J["prix"][c]["pieces"] for c in POUR[1:]]


def simuler(version, profil, achat, n, max_jeux, saison=False):
    """n joueurs ; toutes les pieces vont dans la caisse « achat » ; doublons vendus ; piste gratuite, connexion du jour,
    1re caisse EPIC (apres) ; renvoie les parties du 1er skin de chaque rarete (et l'inventaire a la fin si saison)."""
    g_p, g_x = PROFILS[profil]
    ach = POUR.index(achat)
    tables = []
    for cid in POUR:
        ch = chances(CAISSES[version][cid], 1)
        noms = list(ch)
        cum = np.cumsum([ch[e] for e in noms]) / 100
        cum[-1] = 1
        tables.append((cum,
                       np.array([IDX.get(e, -1) for e in noms]),
                       np.array([LOTS.get(e, {}).get("pieces", 0) for e in noms]),
                       np.array([LOTS.get(e, {}).get("xp", 0) for e in noms]),
                       np.array([POUR.index(LOTS[e]["caisse"]) if e in LOTS and "caisse" in LOTS[e] else -1 for e in noms])))
    L = PISTE[version, "gratuit"]
    cumul = np.zeros((51, 5), int)
    for i in range(50):
        cumul[i + 1] = cumul[i] + [L[i][t] for t in TYPES]
    skins_passe = [(i + 1, IDX[s]) for i in range(50) for s in L[i]["skins"]]
    prem1 = PISTE[version, "premium"][0]["P"]          # palier 1 premium offert a tous
    ids = np.arange(n)
    premier = np.full((n, 5), np.inf)
    epic2 = np.full(n, np.inf)
    P = np.full(n, prem1 + cumul[1][0]); X = np.zeros(n, int); niv = np.ones(n, int)
    stock = np.tile(cumul[1][1:], (n, 1)); eu = np.zeros((n, len(K)), bool); pas50 = np.full(n, np.inf)

    def gagner(l, s, t, bienvenue=False):
        """joueurs l (sans repetition) recoivent le skin s"""
        nonlocal P
        r = RK[s]
        deja = eu[l, s]
        P[l] += np.where(deja, VENTE[s], 0)
        eu[l, s] = True
        ok = r >= 0
        premier[ids[l[ok]], r[ok]] = np.minimum(premier[ids[l[ok]], r[ok]], t)
        if not bienvenue:
            ep = r == 2
            epic2[ids[l[ep]]] = np.minimum(epic2[ids[l[ep]]], t)

    for t in range(1, max_jeux + 1):
        k = (t - 1) % PAR_JOUR
        if k == 0:
            quoi, q = CONNEXION[((t - 1) // PAR_JOUR) % 10]
            if quoi == "P": P += q
            elif quoi == "XP": X += q
            elif quoi == "BP": P += q; stock[:, 2] += 1
            else: stock[:, POUR.index(quoi)] += q
        P += g_p
        X += g_x * (2 if k < 3 else 1)
        if version == "apres" and t == 1:
            ep = np.array([IDX[s] for s in J["groupes"]["9_EPIC"]])
            gagner(np.arange(len(P)), ep[rng.integers(0, 9, len(P))], t, True)
        while True:
            monte = X >= COUTS[niv]
            if monte.any():
                m = np.flatnonzero(monte)
                X[m] -= COUTS[niv[m]]
                niv[m] += 1
                d = cumul[niv[m]] - cumul[niv[m] - 1]
                P[m] += d[:, 0]
                stock[m] += d[:, 1:]
                for pal, s in skins_passe:
                    q = m[niv[m] == pal]
                    if len(q): gagner(q, np.full(len(q), s), t)
                q = m[niv[m] == 50]
                pas50[ids[q]] = t
                continue
            fin = (niv == 50) & (X >= 2250)
            if fin.any():
                P[fin] += 100 * (X[fin] // 2250); X[fin] %= 2250
            a = P // PRIX[ach]
            if a.any():
                P -= a * PRIX[ach]; stock[:, ach] += a
            if not stock.any():
                break
            for c in range(4):
                while True:
                    m = np.flatnonzero(stock[:, c])
                    if not len(m): break
                    stock[m, c] -= 1
                    cum, isk, pc, xp, ca = tables[c]
                    e = np.searchsorted(cum, rng.random(len(m)), side="right")
                    P[m] += pc[e]; X[m] += xp[e]
                    q = isk[e] >= 0
                    if q.any(): gagner(m[q], isk[e][q], t)
                    q = ca[e] >= 0
                    if q.any(): np.add.at(stock, (m[q], ca[e][q]), 1)
        if not saison and t % 50 == 0:
            vise = [2, 3, 4] if version == "apres" else [3, 4]
            reste = ~np.isfinite(premier[ids][:, vise]).all(1) | (~np.isfinite(epic2[ids]) if version == "apres" else False)
            if not reste.any(): break
            if reste.mean() < 0.8:
                ids, P, X, niv, stock, eu = ids[reste], P[reste], X[reste], niv[reste], stock[reste], eu[reste]
    return premier, epic2, eu, pas50


def heures(x):
    """moyenne et mediane en heures ; un joueur jamais servi avant la limite rend la moyenne « au moins »"""
    x = np.asarray(x, float)
    fini = np.isfinite(x)
    if not fini.any(): return "jamais"
    med = np.median(x) * CYCLE
    moy = np.where(fini, x, x[fini].max()).mean() * CYCLE
    s = f"{moy:.1f} h" if moy >= 1 else f"{moy * 60:.0f} min"
    m = "> limite" if not np.isfinite(med) else f"{med:.1f} h" if med >= 1 else f"{med * 60:.0f} min"
    return ("" if fini.all() else ">= ") + f"{s} (med. {m})"


dire(f"Moyenne (mediane) en heures de jeu, {N_JOUEURS} joueurs par ligne. 1 h par jour (13 parties de 4,6 min), piste gratuite du passe,")
dire("cadeaux de connexion (hors Noel), doublons vendus, et TOUTES les pieces dans une seule sorte de caisse.")
dire("« EPIC (2e) » = premier EPIC sans compter celui de la premiere caisse. « >= » : quelques joueurs pas servis a la limite de la simulation.")
dire()
dire(f"{'profil':<10}{'version':<8}{'pieces dans':<13}{'RARE':<24}{'EPIC':<24}{'EPIC (2e)':<24}{'LEGENDARY':<24}{'MYTHIC':<26}")
moyennes = {}
for prof in ("debutant", "moyen", "fort"):
    for v in ("avant", "apres"):
        for ach in ("Outlaw", "Bounty", "Vault"):
            if prof != "moyen" and ach == "Outlaw":
                continue
            n = N_JOUEURS if prof == "moyen" else N_JOUEURS // 2
            pr, e2, _, p50 = simuler(v, prof, ach, n, {"debutant": 30000, "moyen": 14000, "fort": 8000}[prof])
            moyennes[prof, v, ach] = pr.mean(0) * CYCLE
            dire(f"{prof:<10}{v:<8}{ach:<13}{heures(pr[:, 1]):<24}{heures(pr[:, 2]):<24}{heures(e2 if v == 'apres' else pr[:, 2]):<24}"
                 f"{heures(pr[:, 3]):<24}{heures(pr[:, 4]):<26}")

dire(); dire("Heures de jeu (profil moyen, bonus du jour compris, sans les XP des STARTER) pour atteindre les paliers a skin :")
xp, t, lim = 0, 0, {}
while xp < XP_CUMUL[50]:
    t += 1
    if (t - 1) % PAR_JOUR == 0:
        q, val = CONNEXION[((t - 1) // PAR_JOUR) % 10]
        xp += val if q == "XP" else 0
    xp += 280 * (2 if (t - 1) % PAR_JOUR < 3 else 1)
    for pal in (8, 10, 13, 18, 20, 23, 27, 30, 37, 40, 50):
        if pal not in lim and xp >= XP_CUMUL[pal]: lim[pal] = t * CYCLE
dire("   " + ", ".join(f"palier {p} : {h:.1f} h" for p, h in lim.items()))

for nom, x1, x3 in (("sans VIP", 1, 2), ("avec le VIP (XP x2, x3 au plus sur les 3 premieres du jour)", 2, 3)):
    xp = t = 0
    while xp < XP_CUMUL[50]:
        xp += 280 * (x3 if t % PAR_JOUR < 3 else x1); t += 1
    dire(f"   passe fini (profil moyen, 1 h par jour) {nom} : {t * CYCLE:.1f} h, soit {t / PAR_JOUR:.0f} jours sur 60")

dire(); dire("Skins DIFFERENTS possedes en moyenne (hors Sheriffs de depart), a 1 h par jour sans payer ; 60 jours = la saison")
dire(f"{'profil':<10}{'version':<8}{'jours':>6} {'pieces dans':<13}{'UNCOMMON /10':>14}{'RARE /10':>10}{'EPIC /10':>10}{'LEGEND. /3':>12}{'MYTHIC /4':>11}{'au moins 1 MYTHIC':>19}")
for prof, v, jours, ach in ([("moyen", v, j, "Bounty") for v in ("avant", "apres") for j in (5, 10, 20, 60)]
                            + [("moyen", "apres", 60, a) for a in ("Outlaw", "Vault")]
                            + [(p, v, 60, "Bounty") for p in ("debutant", "fort") for v in ("avant", "apres")]):
            _, _, eu, p50 = simuler(v, prof, ach, 2000, jours * PAR_JOUR, True)
            nb = [eu[:, RK == i].sum(1) for i in range(5)]
            dire(f"{prof:<10}{v:<8}{jours:>6} {ach:<13}{nb[0].mean():>14.1f}{nb[1].mean():>10.1f}{nb[2].mean():>10.1f}{nb[3].mean():>12.1f}{nb[4].mean():>11.2f}{100 * (nb[4] > 0).mean():>18.0f}%")

titre("7. ABUS : ce que rapporterait chaque combine (avant toute parade)")
jeu_h = 132 / CYCLE
dire(f"Repere : un joueur moyen gagne {jeu_h:.0f} pieces par heure en jouant (132 par partie).")
ech = {c: valeur("apres", c, 1, "echangeable") for c in ORDRE}
ech0 = {c: valeur("avant", c, 1, "echangeable") for c in ORDRE}
ech2 = {c: valeur("apres", c, 2, "echangeable") for c in ORDRE}
dire("Valeur ECHANGEABLE d'une caisse (skins seulement, au prix de revente) : ce qu'un 2e compte peut passer au compte principal")
dire("   " + ", ".join(f"{NOMS[c]} {ech0[c]:.0f} -> {ech[c]:.0f}" for c in ORDRE) + "   (pieces, avant -> apres)")
sm = skins_moyens("apres", "NoelX2")
login = ech["Starter"] * 2 + ech["Outlaw"] + ech["Bounty"]
login0 = ech0["Starter"] * 2 + ech0["Outlaw"] + ech0["Bounty"]
noel = ech["Starter"] * 2 + ech["Outlaw"] + 5 * ech["NoelX2"]
dire(f"a) 2e compte qui ne fait que se connecter 10 jours (2 STARTER, 1 OUTLAW, 1 BOUNTY) : {login:.0f} pieces de skins"
     f" = {login / 0.25:.0f} pieces/h si un passage dure 1,5 min ({login / 0.25 / jeu_h:.1f} x le jeu ; avec les caisses d'avant : {login0:.0f} pieces)")
dire(f"   pendant Noel (5 NOEL X2 au lieu de la BOUNTY) : {noel:.0f} pieces de skins, dont {5 * sm['EPIC']:.1f} EPIC, {5 * sm['LEGENDARY']:.1f} LEGENDARY, {5 * sm['MYTHIC']:.2f} MYTHIC ;"
     f" HOLLYQUILL : {100 * (1 - 0.996 ** 5):.2f} % par compte, soit 1 pour {1 / (1 - 0.996 ** 5):.0f} comptes")
dire(f"b) chaine d'invitations (1 compte neuf = 1 partie de 6 min = 1 OUTLAW) : {ech['Outlaw'] * 10:.0f} pieces/h ({ech['Outlaw'] * 10 / jeu_h:.1f} x le jeu)")
dire(f"   5 OUTLAW au plus par compte = {5 * ech['Outlaw']:.0f} pieces de skins au total sur le compte principal")
dire(f"c) premiere caisse si l'EPIC etait echangeable : 1 EPIC (1 000) par 6 min = 10000 pieces/h ({10000 / jeu_h:.1f} x le jeu)")
dire(f"d) robot qui bouge sans jouer (20 pieces + 50 XP par partie) : {20 / CYCLE:.0f} pieces/h ; 10 comptes jour et nuit = {20 / CYCLE * 240:.0f} pieces/jour"
     f" = {20 / CYCLE * 240 / 3250:.1f} BOUNTY/jour")
xp_st = sum(p / 100 * LOTS[e].get("xp", 0) for e, p in chances(CAISSES["apres"]["Starter"]).items() if e in LOTS)
j10 = (XP_CUMUL[10] - 2 * xp_st) / ((800 + xp_st) / 10)
dire(f"a2) le meme 2e compte sur 60 jours : {6 * login:.0f} pieces de skins pour 1,5 h de connexions ; + 10 parties pour debloquer les echanges :"
     f" {6 * login / (1.5 + 10 * CYCLE):.0f} pieces/h ; si chaque cadeau du jour demande 1 partie finie : {login / (10 * (1.5 / 60 + CYCLE)):.0f} pieces/h")
dire(f"e) verrou pour echanger, palier 10 = {XP_CUMUL[10]} XP : un compte qui ne fait que se connecter y arrive quand meme en {j10:.0f} jours environ, d'ou"
     " la 2e condition : 10 parties finies")
for prof, (gp, gx) in PROFILS.items():
    n, x = 0, 0
    while x < XP_CUMUL[10]:
        x += gx * (2 if n % PAR_JOUR < 3 else 1); n += 1
    pal = max(n, 10) * CYCLE
    dire(f"   {prof:<9}: palier 10 en {n} parties, verrou ouvert apres {max(n, 10)} parties = {pal:.1f} h ; chaine d'invitations avec ce verrou : "
         f"{5 * ech['Outlaw'] / (pal + 0.5):.0f} pieces/h (jouer normalement : {gp / CYCLE:.0f})")
lib = [("Outlaw", 5), ("Bounty", 3), ("Vault", 1)]
for luck in (1, 2):
    x = sum(k * sum(skins_moyens("apres", c, luck).get(r, 0) for r in ("LEGENDARY", "MYTHIC")) for c, k in lib)
    dire(f"f) garder toutes les caisses du passe gratuit et les ouvrir en luck x{luck} : {x:.2f} skin LEGENDARY ou MYTHIC en moyenne")
for luck in (1, 2):
    dire(f"f) luck x{luck}, depenser 100 000 pieces en BOUNTY : {100000 / 3250 * chances(CAISSES['apres']['Bounty'], luck)['RGX_Green'] / 100:.2f} RGX ;"
         f" en VAULT : {100000 / 8000 * chances(CAISSES['apres']['Vault'], luck)['RGX_Green'] / 100:.2f} RGX"
         f" et {100000 / 8000 * par_rarete(chances(CAISSES['apres']['Vault'], luck))['MYTHIC'] / 100:.2f} MYTHIC")
dire(f"g) pieces par Robux : +10 paliers achetes au palier 49 = {9 * 500 / 99:.1f} (plus la VAULT du 50) ; remboursement 45 ; meilleur pack {18000 / 399:.1f}")
dire(f"h) couleur a 10 R$ echangee contre un vrai skin : EPIC {1000 / 10:.0f}, LEGENDARY {2500 / 10:.0f}, MYTHIC {5000 / 10:.0f} pieces par Robux")
vb, vv = par_rarete(chances(CAISSES["apres"]["Bounty"]))["LEGENDARY"], par_rarete(chances(CAISSES["apres"]["Vault"]))["MYTHIC"]
for k in (45, 100, 150):
    g = k * 7 + 20 + 30
    dire(f"j) {k} kills a la tete payes dans une partie (aucun plafond aujourd'hui) : {g} pieces, {2 * g} avec x2, soit {2 * g / CYCLE:.0f} pieces/h = {2 * g / CYCLE / 8000:.1f} VAULT/h")
dire(f"i) pays sans caisses : MYTHIC au choix 25 000 pieces, contre {8000 / vv * 100:.0f} en moyenne pour UN MYTHIC au hasard en VAULT ;"
     f" LEGENDARY au choix 12 000, contre {3250 / vb * 100:.0f} en BOUNTY")

titre("8. CONTROLE DES CONTRAINTES (proposition)")
A = CAISSES["apres"]
AL = {k: dict(c, pct=dict(c["pct"], **J["apres"]["en_attendant_mosquito"].get(k, {})), liste=[e for e in c["liste"] if e != "Mosquito"]) for k, c in A.items()}
for nom, T in (("avec Mosquito", A), ("en attendant Mosquito", AL)):
    dire(); dire(f"--- {nom} ---")
    verifier("total 100 % sans et avec luck, aucune part negative",
             all(abs(sum(chances(c, l).values()) - 100) < 1e-9 and min(chances(c, l).values()) >= 0 for c in T.values() for l in (1, 2)))
    verifier("total des % par rarete = 100", all(abs(sum(c["pct"].values()) - 100) < 1e-9 for c in T.values()))
    verifier("RGX 4,5 % BOUNTY et 10 % VAULT (9 % et 20 % en luck x2)",
             all(abs(chances(T[c], l)["RGX_Green"] - x * l) < 1e-9 for c, x in (("Bounty", 4.5), ("Vault", 10)) for l in (1, 2)))
    verifier("HOLLYQUILL 0,2 % (NOEL) et 0,4 % (X2), double en luck x2",
             all(abs(chances(T[c], l)["Hollyquill"] - x * l) < 1e-9 for c, x in (("Noel", 0.2), ("NoelX2", 0.4)) for l in (1, 2)))
    verifier("luck x2 = exactement x2 sur chaque entree LEGENDARY et plus",
             all(abs(chances(c, 2)[e] - 2 * p) < 1e-9 for c in T.values() for e, p in chances(c, 1).items() if RAR[rarete(e)]["rang"] >= 5))
    verifier("aucune rarete sous LEGENDARY n'augmente avec la luck",
             all(chances(c, 2)[e] <= p + 1e-9 for c in T.values() for e, p in chances(c, 1).items() if RAR[rarete(e)]["rang"] < 5))
    verifier("aucun skin du passe dans une caisse", not any(s in c["liste"] for c in T.values() for s in J["reserves_au_passe"]))
    my = {k: sum(p for e, p in chances(c).items() if rarete(e) == "MYTHIC") for k, c in T.items()}
    mysk = {k: sum(p for e, p in chances(c).items() if e not in LOTS and SKINS[e] == "MYTHIC") for k, c in T.items()}
    verifier("accroche VAULT « Best Mythic odds » : la VAULT a la plus forte chance de MYTHIC",
             all(my["Vault"] > my[k] and mysk["Vault"] > mysk[k] for k in T if k != "Vault"), f"{my}")
    verifier("accroches OUTLAW (Gaia), BOUNTY (MYTHIC), NOEL et X2 (HOLLYQUILL), STARTER (pieces, XP, caisses) vraies",
             "Gaia" in T["Outlaw"]["liste"] and mysk["Bounty"] > 0 and "Hollyquill" in T["Noel"]["liste"] and "Hollyquill" in T["NoelX2"]["liste"]
             and {"L_COINS_100", "L_XP_300", "L_CRATE_Outlaw"} <= set(T["Starter"]["liste"]))
dire()
maxi = max((rendu["apres", c, l] / J["prix"][c]["pieces"], NOMS[c], l) for c in J["prix"] for l in (1, 2))
verifier("revendre n'est jamais rentable (possede tout, luck x2 comprise)", maxi[0] < 1, f"pire cas {100 * maxi[0]:.1f} % du prix ({maxi[1]}, luck x{maxi[2]})")
verifier("une caisse en Robux ne donne jamais plus de pieces par Robux qu'un pack",
         max(rendu["apres", c, 2] / J["prix"][c]["robux"] for c in J["prix"]) < 800 / 25)
sans = {k: chances(c, 1, ("Mosquito",)) for k, c in A.items()}
verifier("table « fixe » : si le modele Mosquito manque, le RGX reste a 4,5 / 10 %",
         abs(sans["Bounty"]["RGX_Green"] - 4.5) < 1e-9 and abs(sans["Vault"]["RGX_Green"] - 10) < 1e-9)
nf = {k: chances({x: y for x, y in c.items() if x != "fixe"}, 1, ("Mosquito",)) for k, c in A.items()}
dire(f"      sans la table « fixe » il monterait a {fmt(nf['Bounty']['RGX_Green'])} % (BOUNTY) et {fmt(nf['Vault']['RGX_Green'])} % (VAULT)")
durables = {e for k in ("Starter", "Outlaw", "Bounty", "Vault") for e in A[k]["liste"] if e not in LOTS}
passe_s = {s for p in ("gratuit", "premium") for x in PISTE["apres", p] for s in x["skins"]}
verifier("chaque skin a une source apres Noel (caisses normales ou passe)", set(SKINS) - durables - passe_s == {"Hollyquill"}, "seul HOLLYQUILL est propre a Noel (voulu)")
for p in ("gratuit", "premium"):
    a0, a1 = np.zeros(5, int), np.zeros(5, int)
    ok = True
    for x, y in zip(PISTE["avant", p], PISTE["apres", p]):
        a0 += [x[t] for t in TYPES]; a1 += [y[t] for t in TYPES]
        ok &= bool((a1 >= a0).all())
    verifier(f"piste {p} : a CHAQUE palier, cumul de pieces et de chaque sorte de caisse >= avant", ok, f"fin : {dict(zip(TYPES, map(int, a1)))}")
verifier("piste premium : aucune caisse ni XP", all(x["Starter"] + x["Outlaw"] + x["Bounty"] + x["Vault"] == 0 for x in PISTE["apres", "premium"]))
pos = sorted((i + 1, s, p) for p in ("gratuit", "premium") for i, x in enumerate(PISTE["apres", p]) for s in x["skins"] if SKINS[s] != "COMMON")
verifier("6 skins + Wyrmfire, jamais a moins de 5 paliers l'un de l'autre (deux pistes ensemble)",
         len(pos) == 7 and min(b[0] - a[0] for a, b in zip(pos, pos[1:])) >= 5, ", ".join(f"{a} {b} ({c})" for a, b, c in pos))
verifier("tirages simules conformes (< 4,5 sigmas)", pire < 4.5, f"pire {pire:.2f}")
dire(); dire(f"BILAN : {'TOUT EST RESPECTE' if not echecs else 'A REVOIR : ' + ' ; '.join(echecs)}")

with open(os.path.join(ICI, "resultats.txt"), "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(sorties) + "\n")
print(f"fini en {time.time() - t0:.1f} s ; echecs : {echecs or 'aucun'} ; pire ecart {pire:.2f} sigmas")
