# -*- coding: utf-8 -*-
"""Contre-calcul independant de l'economie v6 (Six Shots).

Entree : ../proposition.json (tables avant / apres). Regles : LobbyCommun.lua (C.chances, C.ECO, C.PASSE) et
HYPOTHESES.md. Aucune autre source.

Usage : python -I contre_calcul.py <partie>
  chances   somme 100 %, luck, RGX/Hollyquill, skins absents, contraintes (exact, fractions)
  revente   valeur de revente exacte + Monte-Carlo
  passe     pistes avant / apres
  abus      multi-comptes, invitations, connexion, robot (exact + simulation courte)
  temps <table> <strategie> <profil> <parties_par_jour> <essais>   temps du premier skin (simulation)
"""
import io
import itertools
import json
import math
import os
import random
import sys
from bisect import bisect_right
from fractions import Fraction as F
from functools import lru_cache

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

ICI = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(ICI, "..", "proposition.json"), encoding="utf-8"))
RAR = D["raretes"]
LOTS = D["lots"]
SKINS = D["skins"]
GROUPES = D["groupes"]
PRIX = {k: v["pieces"] for k, v in D["prix"].items()}


def frac(x):
    return F(x).limit_denominator(100000)


def rar_de(e):
    return LOTS[e]["rarete"] if e in LOTS else SKINS[e]


def entrees(table, caisse):
    res = []
    for e in D[table]["caisses"][caisse]["entrees"]:
        res += GROUPES[e[1:]] if e.startswith("@") else [e]
    return res


CAISSES = list(D["apres"]["caisses"].keys())


# ---------------------------------------------------------------------------
# C.chances (+ table 'fixe' de la proposition)
# ---------------------------------------------------------------------------
def chances(table, caisse, absent=frozenset(), luck=1, attente=True):
    """-> ({id: pct Fraction}, perte) ; perte = % sans destinataire (fixe + rarete sans autre entree)."""
    c = D[table]["caisses"][caisse]
    par = {}
    for e in entrees(table, caisse):
        if e in LOTS or e not in absent:
            par.setdefault(rar_de(e), []).append(e)
    pct = {r: frac(v) for r, v in c["pct"].items()}
    if table == "apres" and attente and "Mosquito" in absent:
        for r, v in D["apres"]["en_attendant_mosquito"].get(caisse, {}).items():
            pct[r] = frac(v)
    total = sum((v for r, v in pct.items() if r in par), F(0))
    part = {r: pct.get(r, F(0)) * 100 / total for r in par}
    if luck > 1:
        plus = F(0)
        autres = []
        for r, p in list(part.items()):
            if RAR[r]["rang"] >= 5:
                part[r] = p * luck
                plus += p * (luck - 1)
            elif p > 0:
                autres.append(r)
        autres.sort(key=lambda r: RAR[r]["rang"])
        for r in autres:
            if plus <= 0:
                break
            pris = min(plus, part[r])
            part[r] -= pris
            plus -= pris
        if plus > 0:
            s = sum(part.values())
            part = {r: p * 100 / s for r, p in part.items()}
    fixe = c.get("fixe", {})
    res = {}
    perte = F(0)
    for r, ids in par.items():
        fx = [i for i in ids if i in fixe]
        lib = [i for i in ids if i not in fixe]
        reste = part[r]
        for i in fx:
            mult = luck if (RAR[r]["rang"] >= 5 and luck > 1) else 1
            res[i] = frac(fixe[i]) * mult
            reste -= res[i]
        if lib:
            for i in lib:
                res[i] = reste / len(lib)
        else:
            perte += reste
    return res, perte


# ---------------------------------------------------------------------------
# Valeur d'une ouverture : (skins a la revente, pieces des lots, XP), caisses dans les caisses suivies
# ---------------------------------------------------------------------------
def valeur(table, caisse, luck=1, absent=frozenset(), mode="vente"):
    ch, _ = chances(table, caisse, absent, luck)
    s = co = xp = F(0)
    for e, p in ch.items():
        p = p / 100
        if e in LOTS:
            l = LOTS[e]
            if "pieces" in l:
                co += p * l["pieces"]
            elif "xp" in l:
                xp += p * l["xp"]
            else:
                a, b, c = valeur(table, l["caisse"], luck, absent, mode)
                s += p * a
                co += p * b
                xp += p * c
        else:
            s += p * RAR[SKINS[e]][mode]
    return s, co, xp


SCENARIOS = {
    "tout installe": frozenset(),
    "sans Mosquito": frozenset({"Mosquito"}),
    "Hollyquill epuise": frozenset({"Hollyquill"}),
    "sans Mosquito + Hollyquill epuise": frozenset({"Mosquito", "Hollyquill"}),
}


def f4(x):
    return ("%.4f" % float(x)).rstrip("0").rstrip(".")


# ---------------------------------------------------------------------------
def partie_chances():
    print("=== 1/2. Chances : sommes, negatifs, luck x2, RGX, Hollyquill ===")
    for table in ("avant", "apres"):
        for nom, absent in SCENARIOS.items():
            if table == "avant" and "Mosquito" in nom:
                continue
            for caisse in CAISSES:
                a, pa = chances(table, caisse, absent, 1)
                b, pb = chances(table, caisse, absent, 2)
                sa, sb = sum(a.values()), sum(b.values())
                neg = [e for d in (a, b) for e, p in d.items() if p < 0]
                pasx2 = [e for e in a if RAR[rar_de(e)]["rang"] >= 5 and b[e] != 2 * a[e]]
                if sa != 100 or sb != 100 or neg or pasx2:
                    print("  ECHEC", table, nom, caisse, float(sa), float(sb), neg, pasx2)
        print("  ", table, ": controle fini")
    print("\n  Detail apres (sans luck / luck x2), RGX + Hollyquill + part la plus petite :")
    for nom, absent in SCENARIOS.items():
        print("  --", nom)
        for caisse in CAISSES:
            a, _ = chances("apres", caisse, absent, 1)
            b, _ = chances("apres", caisse, absent, 2)
            parr, parr2 = {}, {}
            for e in a:
                parr[rar_de(e)] = parr.get(rar_de(e), 0) + a[e]
                parr2[rar_de(e)] = parr2.get(rar_de(e), 0) + b[e]
            ordre = sorted(parr, key=lambda r: -RAR[r]["rang"])
            extra = ""
            if "RGX_Green" in a:
                extra += " RGX=%s/%s" % (f4(a["RGX_Green"]), f4(b["RGX_Green"]))
            if "Hollyquill" in a:
                extra += " HQ=%s/%s" % (f4(a["Hollyquill"]), f4(b["Hollyquill"]))
            print("     %-8s %s | x2 : %s |%s | min x2 %s" % (
                caisse, " ".join("%s %s" % (r[:4], f4(parr[r])) for r in ordre),
                " ".join("%s %s" % (r[:4], f4(parr2[r])) for r in ordre), extra, f4(min(b.values()))))
    print("\n  Sans la table d'attente (Mosquito absent, chiffres 'apres' bruts) :")
    for caisse in ("Bounty", "Vault", "Noel", "NoelX2"):
        a, _ = chances("apres", caisse, frozenset({"Mosquito"}), 1, attente=False)
        print("     %-8s Gaia=%s RGX=%s" % (caisse, f4(a.get("Gaia", 0)), f4(a.get("RGX_Green", 0))))

    print("\n  Balayage : 1 ou 2 skins absents (en plus ou non du Mosquito), luck 1 et 2")
    tous = sorted(SKINS)
    pbs = {}
    n = 0
    combos = [frozenset(c) for k in (1, 2) for c in itertools.combinations(tous, k)]
    combos += [frozenset(g) for g in GROUPES.values()]
    combos += [frozenset(g) | {"Mosquito"} for g in GROUPES.values()]
    for absent in combos:
        for caisse in CAISSES:
            if not (set(entrees("apres", caisse)) & absent):
                continue
            for luck in (1, 2):
                n += 1
                ch, perte = chances("apres", caisse, absent, luck)
                probleme = None
                if sum(ch.values()) != 100:
                    probleme = "somme %s" % f4(sum(ch.values()))
                if any(p < 0 for p in ch.values()):
                    probleme = "part negative"
                fx = D["apres"]["caisses"][caisse].get("fixe", {})
                for i, v in fx.items():
                    if i in ch and ch[i] != frac(v) * (luck if luck > 1 else 1):
                        probleme = "RGX %s" % f4(ch[i])
                if probleme:
                    cle = (caisse, luck, probleme)
                    if cle not in pbs or len(absent) < len(pbs[cle]):
                        pbs[cle] = absent
    print("     ", n, "cas testes")
    for cle, a in sorted(pbs.items()):
        print("      PROBLEME", cle, "ex. absents =", sorted(a))
    if not pbs:
        print("      aucun probleme")

    print("\n=== Contraintes 6, 7, 8 ===")
    for caisse in CAISSES:
        x = set(entrees("apres", caisse)) & set(D["reserves_au_passe"])
        if x:
            print("  C6 ECHEC", caisse, x)
    print("  C6 : aucun skin reserve dans une caisse")
    permanentes = set()
    for c in ("Starter", "Outlaw", "Bounty", "Vault"):
        permanentes |= set(entrees("apres", c))
    voulus = GROUPES["7_UNCOMMON"] + GROUPES["8_RARE"] + GROUPES["9_EPIC"] + [
        "Gaia", "RGX_Green", "Mosquito", "WaterGun", "Requiem", "Dawnlotus", "Reckoning"]
    print("  C7 manquants :", [s for s in voulus if s not in permanentes])
    autres = [s for s in SKINS if s not in permanentes and s not in D["reserves_au_passe"]]
    print("  skins hors caisses permanentes et hors passe :", autres)
    # MYTHIC effectif (skin), caisses gagnees suivies
    def p_skin(caisse, rarete, luck, absent=frozenset()):
        ch, _ = chances("apres", caisse, absent, luck)
        t = F(0)
        for e, p in ch.items():
            if e in LOTS:
                if "caisse" in LOTS[e]:
                    t += p / 100 * p_skin(LOTS[e]["caisse"], rarete, luck, absent)
            elif SKINS[e] == rarete:
                t += p
        return t
    print("\n  Chance REELLE d'obtenir un skin (sous-caisses suivies), en % : sans luck / x2")
    for absent, nom in ((frozenset(), "tout installe"), (frozenset({"Mosquito"}), "sans Mosquito")):
        print("  --", nom)
        for caisse in CAISSES:
            print("     %-8s " % caisse + "  ".join("%s %s/%s" % (r[:4], f4(p_skin(caisse, r, 1, absent)), f4(p_skin(caisse, r, 2, absent)))
                  for r in ("MYTHIC", "LEGENDARY", "EPIC", "RARE", "UNCOMMON")))


# ---------------------------------------------------------------------------
def mc_valeur(table, caisse, luck, absent, n, rng):
    import numpy as np
    ch, _ = chances(table, caisse, absent, luck)
    ids = list(ch)
    p = np.array([float(ch[i]) for i in ids])
    compte = rng.multinomial(n, p / p.sum())
    total = 0.0
    for i, k in zip(ids, compte):
        if k == 0:
            continue
        if i in LOTS:
            l = LOTS[i]
            if "pieces" in l:
                total += k * l["pieces"]
            elif "caisse" in l:
                total += mc_valeur(table, l["caisse"], luck, absent, int(k), rng)
        else:
            total += k * RAR[SKINS[i]]["vente"]
    return total


def partie_revente():
    import numpy as np
    rng = np.random.default_rng(12345)
    print("=== 3. Revente moyenne quand on possede tout (exact), pieces ; % du prix ===")
    pire = {}
    for table in ("avant", "apres"):
        print("\n  --", table)
        for nom, absent in SCENARIOS.items():
            if table == "avant" and "Mosquito" in nom:
                continue
            for caisse in ("Outlaw", "Bounty", "Vault", "Noel"):
                ligne = "     %-34s %-7s" % (nom, caisse)
                for luck in (1, 2):
                    s, c, _ = valeur(table, caisse, luck, absent)
                    t = s + c
                    pc = 100 * t / PRIX[caisse]
                    mc = mc_valeur(table, caisse, luck, absent, 4_000_000, rng) / 4_000_000
                    ligne += " | x%d skins %7.1f + pieces %7.1f = %7.1f (%5.2f %%) MC %7.1f" % (luck, s, c, t, pc, mc)
                    if pc > pire.get(table, (0,))[0]:
                        pire[table] = (float(pc), caisse, luck, nom)
                print(ligne)
    print("\n  PIRES CAS :", pire)
    print("\n  Caisses non achetables (STARTER, X2) : valeur d'une ouverture sans / x2")
    for table in ("avant", "apres"):
        for caisse in ("Starter", "NoelX2"):
            for luck in (1, 2):
                s, c, xp = valeur(table, caisse, luck)
                print("     %s %-7s x%d : skins %.1f + pieces %.1f ; XP %.0f" % (table, caisse, luck, s, c, xp))
    print("\n  Pieces sorties d'une ouverture (hors revente), sans luck : avant -> apres")
    for caisse in CAISSES:
        a = valeur("avant", caisse)
        b = valeur("apres", caisse)
        print("     %-7s pieces %7.1f -> %7.1f | skins (revente si double) %7.1f -> %7.1f | XP %5.0f -> %5.0f" % (
            caisse, a[1], b[1], a[0], b[0], a[2], b[2]))


# ---------------------------------------------------------------------------
def lire_recompense(txt):
    """-> liste de (type, valeur, n)"""
    res = []
    for m in txt.split("+"):
        if m.startswith("P") and m[1:].isdigit():
            res.append(("pieces", int(m[1:]), 1))
        elif m.startswith("O:"):
            res.append(("skin", m[2:], 1))
        else:
            n = 1
            if "*" in m:
                m, k = m.split("*")
                n = int(k)
            res.append(("caisse", m, n))
    return res


def cout(n):
    return min(150 + 75 * (n - 1), 2250)


def partie_passe():
    print("=== 5. Passe ===")
    for piste in ("gratuit", "premium"):
        print("\n  -- piste", piste)
        cum = {}
        pertes_palier, pertes_cumul = [], []
        for table in ("avant", "apres"):
            pieces = 0
            caisses = {}
            skins = []
            hist = []
            for txt in D[table][piste]:
                for t, v, n in lire_recompense(txt):
                    if t == "pieces":
                        pieces += v
                    elif t == "caisse":
                        caisses[v] = caisses.get(v, 0) + n
                    else:
                        skins.append(v)
                hist.append((pieces, dict(caisses), list(skins)))
            cum[table] = hist
            p, c, s = hist[-1]
            direct = sum(RAR[SKINS[x]]["direct"] for x in s if x in SKINS)
            vente = sum(RAR[SKINS[x]]["vente"] for x in s if x in SKINS)
            prixc = sum(PRIX.get(k, 0) * n for k, n in c.items())
            ev_s = ev_c = ev_xp = F(0)
            for k, n in c.items():
                a, b, x = valeur(table, k)
                ev_s += n * a
                ev_c += n * b
                ev_xp += n * x
            print("     %s : pieces %d ; caisses %s (prix boutique %d) ; skins %s" % (table, p, c, prixc, s))
            print("             skins : prix direct %d, revente si double %d ; contenu moyen des caisses : pieces %.0f, revente skins %.0f, XP %.0f"
                  % (direct, vente, ev_c, ev_s, ev_xp))
            print("             pieces directes + pieces moyennes des caisses = %.0f ; + revente de tous les skins tires en double = %.0f"
                  % (p + ev_c, p + ev_c + ev_s))
        for i in range(50):
            a, b = cum["avant"][i], cum["apres"][i]
            if b[0] < a[0]:
                pertes_cumul.append((i + 1, "pieces", a[0], b[0]))
            for k, n in a[1].items():
                if b[1].get(k, 0) < n:
                    pertes_cumul.append((i + 1, k, n, b[1].get(k, 0)))
            ra, rb = lire_recompense(D["avant"][piste][i]), lire_recompense(D["apres"][piste][i])
            pa = sum(v for t, v, n in ra if t == "pieces")
            pb = sum(v for t, v, n in rb if t == "pieces")
            ca = {v: n for t, v, n in ra if t == "caisse"}
            cb = {v: n for t, v, n in rb if t == "caisse"}
            if pb < pa or any(cb.get(k, 0) < n for k, n in ca.items()):
                pertes_palier.append((i + 1, D["avant"][piste][i], D["apres"][piste][i]))
        print("     paliers ou la recompense DU PALIER perd des pieces ou une caisse :", pertes_palier)
        print("     pertes en CUMUL (au palier n, tout ce qui est recu de 1 a n) :", pertes_cumul)
    print("\n  Palier des nouveaux skins (apres) :")
    for piste in ("gratuit", "premium"):
        print("    ", piste, [(i + 1, t[2:]) for i, t in enumerate(D["apres"][piste]) if t.startswith("O:")])
    xp = [sum(cout(n) for n in range(1, p)) for p in range(1, 51)]
    print("  XP pour les paliers 13/23/30/50 :", xp[12], xp[22], xp[29], xp[49])


# ---------------------------------------------------------------------------
# Simulation d'un compte
# ---------------------------------------------------------------------------
PROFILS = {"debutant": (54, 120), "moyen": (132, 280), "fort": (305, 655), "robot": (20, 50)}
CONNEXION = [[("pieces", 50)], [("pieces", 75)], [("caisse", "Starter", 1)], [("pieces", 100)], [("xp", 300)],
             [("pieces", 125)], [("caisse", "Outlaw", 1)], [("xp", 500)], [("pieces", 200)],
             [("caisse", "Bounty", 1), ("pieces", 250)]]


@lru_cache(maxsize=None)
def table_tirage(table, caisse, absent):
    ch, _ = chances(table, caisse, absent, 1)
    ids = list(ch)
    cum, t = [], 0.0
    for i in ids:
        t += float(ch[i]) / 100
        cum.append(t)
    cum[-1] = 1.0
    ent = []
    for i in ids:
        if i in LOTS:
            l = LOTS[i]
            if "pieces" in l:
                ent.append((0, l["pieces"]))
            elif "xp" in l:
                ent.append((1, l["xp"]))
            else:
                ent.append((2, l["caisse"]))
        else:
            ent.append((3, i))
    return cum, ent


class Compte:
    def __init__(self, table, rng, absent, achat="Outlaw", premium_offert=True):
        self.table, self.r, self.absent, self.achat = table, rng, absent, achat
        self.pieces = 0
        self.xp = 0
        self.niveau = 1
        self.skins = {}          # id -> nombre
        self.premier = {}        # rarete -> instant
        self.file = []
        self.t = 0
        self.ouvertes = 0
        self.donner_palier("gratuit", 1)
        if premium_offert:
            self.donner_palier("premium", 1)

    def skin(self, i, vendable):
        self.premier.setdefault(SKINS[i], self.t)
        self.skins[i] = self.skins.get(i, 0) + 1

    def donner_palier(self, piste, n):
        for t, v, k in lire_recompense(D[self.table][piste][n - 1]):
            if t == "pieces":
                self.pieces += v
            elif t == "caisse":
                self.file += [v] * k
            elif SKINS.get(v) != "COMMON" and v in SKINS:
                self.skin(v, False)

    def donner_xp(self, m):
        self.xp += m
        while self.niveau < 50 and self.xp >= cout(self.niveau):
            self.xp -= cout(self.niveau)
            self.niveau += 1
            self.donner_palier("gratuit", self.niveau)
        if self.niveau >= 50:
            while self.xp >= 2250:
                self.xp -= 2250
                self.pieces += 100

    def ouvrir(self, caisse):
        cum, ent = table_tirage(self.table, caisse, self.absent)
        k, v = ent[bisect_right(cum, self.r.random())]
        self.ouvertes += 1
        if k == 0:
            self.pieces += v
        elif k == 1:
            self.donner_xp(v)
        elif k == 2:
            self.file.append(v)
        else:
            self.skin(v, True)
            if self.skins.get(v, 0) > 1:  # double : vendu tout de suite
                self.pieces += RAR[SKINS[v]]["vente"]
                self.skins[v] -= 1

    def vider(self):
        while True:
            if self.file:
                self.ouvrir(self.file.pop())
            elif self.achat and self.pieces >= PRIX[self.achat]:
                self.pieces -= PRIX[self.achat]
                self.ouvrir(self.achat)
            else:
                return

    def connexion(self, jour, noel=False):
        r = CONNEXION[jour % 10]
        if noel and jour % 10 == 9:
            r = [("caisse", "NoelX2", 5)]
        for x in r:
            if x[0] == "pieces":
                self.pieces += x[1]
            elif x[0] == "xp":
                self.donner_xp(x[1])
            else:
                self.file += [x[1]] * x[2]

    def partie(self, profil, du_jour, epic_bienvenue):
        pieces, xp = PROFILS[profil]
        self.pieces += pieces
        self.donner_xp(xp * (2 if du_jour < 3 else 1))
        if epic_bienvenue:
            self.skin(self.r.choice(GROUPES["9_EPIC"]), True)


def temps_un(table, achat, profil, par_jour, rng, absent, cibles, max_parties, bienvenue=True):
    c = Compte(table, rng, absent, achat)
    jour = 0
    n = 0
    while n < max_parties:
        c.t = n + 1
        c.connexion(jour)
        c.vider()
        for i in range(par_jour):
            n += 1
            c.t = n
            c.partie(profil, i, table == "apres" and n == 1 and bienvenue)
            c.vider()
            if all(x in c.premier for x in cibles):
                return c.premier
        jour += 1
    return c.premier


def partie_temps(table, achat, profil, par_jour, essais, absent_nom="sans Mosquito", bienvenue=1):
    absent = SCENARIOS[absent_nom]
    cibles = ["LEGENDARY", "MYTHIC"] + (["RARE", "EPIC"] if table == "apres" else [])
    rng = random.Random(hash((table, achat, profil, par_jour, absent_nom)) & 0xffffffff)
    rng.seed("%s|%s|%s|%d|%s|%d" % (table, achat, profil, par_jour, absent_nom, bienvenue))
    maxp = 40000
    res = {x: [] for x in ("RARE", "EPIC", "LEGENDARY", "MYTHIC")}
    import time
    t0 = time.time()
    fait = 0
    for _ in range(essais):
        p = temps_un(table, achat, profil, par_jour, rng, absent, cibles, maxp, bool(bienvenue))
        for x in res:
            res[x].append(p.get(x, math.inf))
        fait += 1
        if time.time() - t0 > 50:
            break
    print("  %s | achete %s | %s | %d parties/j | %s | bienvenue=%d | %d essais" % (table, achat, profil, par_jour, absent_nom, bienvenue, fait))
    for x, v in res.items():
        v.sort()
        fini = [a for a in v if a != math.inf]
        if not fini:
            print("     %-9s jamais" % x)
            continue
        moy = sum(fini) / len(fini)
        med = v[len(v) // 2]
        p90 = v[int(len(v) * .9)]
        h = lambda parties: parties * 4.6 / 60
        print("     %-9s moyenne %8.1f parties = %7.2f h (%6.1f j) | mediane %7.2f h | 9 sur 10 avant %7.2f h | pas obtenu %d"
              % (x, moy, h(moy), moy / par_jour, h(med), h(p90), len(v) - len(fini)))


# ---------------------------------------------------------------------------
def ratio_transfert(table, absent, luck=1):
    """skins (revente) obtenus par piece du compte secondaire, pieces des lots reinvesties."""
    best = (F(0), None)
    for c in ("Outlaw", "Bounty", "Vault"):
        s, co, _ = valeur(table, c, luck, absent)
        r = s / (PRIX[c] - co)
        if r > best[0]:
            best = (r, c)
    return best


class CompteAbus(Compte):
    """compte secondaire : tout skin echangeable tire est envoye au compte principal (qui possede tout)."""

    def __init__(self, *a, passe_vendable=False, **k):
        self.valeur = 0
        self.passe_vendable = passe_vendable
        super().__init__(*a, **k)

    def skin(self, i, vendable):
        if vendable or self.passe_vendable:
            self.valeur += RAR[SKINS[i]]["vente"]


def abus_premiere_session(table, profil, absent, n, rng, bienvenue=True):
    tot = 0
    pieces = 0
    for _ in range(n):
        c = CompteAbus(table, rng, absent, None)
        c.connexion(0)
        c.vider()
        c.partie(profil, 0, table == "apres" and bienvenue)
        c.vider()
        tot += c.valeur
        pieces += c.pieces
    return tot / n, pieces / n


def abus_connexion(table, jours, absent, n, rng, noel=False, parties=0, profil="moyen", bienvenue=True, passe_vendable=False):
    tot = pieces = 0
    for _ in range(n):
        c = CompteAbus(table, rng, absent, None, passe_vendable=passe_vendable)
        for j in range(jours):
            c.connexion(j, noel)
            c.vider()
            for i in range(parties):
                c.partie(profil, i, table == "apres" and bienvenue and j == 0 and i == 0)
                c.vider()
        tot += c.valeur
        pieces += c.pieces
    return tot / n, pieces / n


def partie_abus():
    rng = random.Random(7)
    ab = SCENARIOS["sans Mosquito"]
    print("=== 6. Abus (valeur = pieces que le compte principal tire en revendant les skins recus) ===")
    for table in ("avant", "apres"):
        r, c = ratio_transfert(table, ab)
        s = valeur(table, "Outlaw", 1, ab)
        r2, c2 = ratio_transfert(table, ab, 2)
        print("\n  -- %s | 1 piece d'un 2e compte -> %.3f piece au principal (via %s ; x2 luck %.3f via %s) | 1 OUTLAW : skins %.1f + pieces %.1f"
              % (table, float(r), c, float(r2), c2, float(s[0]), float(s[1])))
        for profil in ("robot", "debutant", "moyen"):
            v, p = abus_premiere_session(table, profil, ab, 40000, rng)
            tot = v + float(r) * p
            print("     compte neuf, 1re partie (%-8s, 6 min) : skins %7.1f + pieces restantes %6.1f x ratio = %7.1f -> %7.0f / heure"
                  % (profil, v, p, tot, tot * 10))
        inv = float(s[0])
        v, p = abus_premiere_session(table, "moyen", ab, 40000, rng)
        print("     + invitation : OUTLAW a l'inviteur = %.1f skins (+ %.1f pieces si l'inviteur est le principal)" % (s[0], s[1]))
        print("       5 comptes invites par le principal (30 min) : %.0f ; en chaine, par compte de 6 min : %.0f -> %.0f / heure"
              % (5 * (v + float(r) * p + float(s[0] + s[1])), v + float(r) * p + inv, 10 * (v + float(r) * p + inv)))
        for jours, noel in ((10, False), (30, False), (10, True)):
            v, p = abus_connexion(table, jours, ab, 20000 if jours == 10 else 8000, rng, noel)
            tot = v + float(r) * p
            minutes = 1.5 * jours
            print("     connexion seule %2d jours%s : skins %7.1f + pieces %6.0f x ratio = %7.1f pour %.0f min -> %6.0f / heure"
                  % (jours, " (Noel)" if noel else "       ", v, p, tot, minutes, tot * 60 / minutes))
        # robot 24 h/24 : 313 parties par jour
        v, p = abus_connexion(table, 30, ab, 150, rng, False, parties=313, profil="robot", bienvenue=False)
        tot = v + float(r) * p
        print("     robot 24 h/24, 30 jours (313 parties/j) : skins des cadeaux %.0f + pieces %.0f x ratio = %.0f -> %.0f / jour"
              % (v, p, tot, tot / 30))
        for achat_abs in ("moyen",):
            pi, xp = PROFILS[achat_abs]
            print("     reference : joueur moyen honnete 1 h = %d pieces (parties seules)" % (13 * pi))
    # sources echangeables des skins du passe
    print("\n  Si les skins de la piste gratuite gardent source='caisse' (echangeables) :")
    v1, _ = abus_connexion("apres", 30, ab, 4000, random.Random(3), False, parties=13, bienvenue=True, passe_vendable=False)
    v2, _ = abus_connexion("apres", 30, ab, 4000, random.Random(3), False, parties=13, bienvenue=True, passe_vendable=True)
    print("     compte secondaire joue 1 h/j pendant 30 j : skins transferables %.0f (passe bloque) / %.0f (passe echangeable)" % (v1, v2))
    # Hollyquill
    hq = chances("apres", "NoelX2")[0]["Hollyquill"] / 100
    p5 = 1 - (1 - float(hq)) ** 5
    print("\n  Hollyquill : 5 X2 au 10e jour = %.2f %% par compte secondaire ; %.0f comptes pour 1 en moyenne (15 min chacun = %.1f h)"
          % (100 * p5, 1 / (5 * float(hq)), 0.25 / (5 * float(hq))))
    for t in ("avant", "apres"):
        s = valeur(t, "NoelX2", 1, ab)
        print("     5 X2 %s : revente skins %.0f + pieces %.0f" % (t, 5 * s[0], 5 * s[1]))
    n = 9
    print("  EPIC de bienvenue : comptes neufs pour avoir les 9 EPIC (moyenne) = %.1f (= %.1f h a 6 min)"
          % (n * sum(1 / k for k in range(1, n + 1)), n * sum(1 / k for k in range(1, n + 1)) * 0.1))
    # graphe des caisses : pas de boucle
    for t in ("avant", "apres"):
        g = {c: [LOTS[e]["caisse"] for e in entrees(t, c) if e in LOTS and "caisse" in LOTS[e]] for c in CAISSES}

        def prof(c, vus):
            assert c not in vus, "BOUCLE"
            return 1 + max([prof(x, vus | {c}) for x in g[c]] or [0])
        print("  caisses dans les caisses (%s) : %s ; aucune boucle, profondeur max %d"
              % (t, {c: v for c, v in g.items() if v}, max(prof(c, set()) for c in CAISSES)))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "chances":
        partie_chances()
    elif a[0] == "revente":
        partie_revente()
    elif a[0] == "passe":
        partie_passe()
    elif a[0] == "abus":
        partie_abus()
    elif a[0] == "temps":
        partie_temps(a[1], a[2], a[3], int(a[4]), int(a[5]), a[6] if len(a) > 6 else "sans Mosquito",
                     int(a[7]) if len(a) > 7 else 1)


def partie_mois():
    """joueur gratuit moyen, 30 jours a 13 parties : caisses ouvertes, pieces, skins differents."""
    absent = SCENARIOS["sans Mosquito"]
    for table in ("avant", "apres"):
        for achat in ("Outlaw", "Bounty", "Vault"):
            rng = random.Random(11)
            n = 1500
            ouvertes = skins = achats = 0
            rar = {}
            for _ in range(n):
                c = Compte(table, rng, absent, achat)
                achete = [0]
                ancien = c.ouvrir

                def ouvrir(x, c=c, ancien=ancien):
                    ancien(x)
                c.ouvrir = ouvrir
                k = 0
                for j in range(30):
                    c.connexion(j)
                    c.vider()
                    for i in range(13):
                        k += 1
                        c.t = k
                        c.partie("moyen", i, table == "apres" and k == 1)
                        c.vider()
                ouvertes += c.ouvertes
                skins += len(c.skins)
                for s in c.skins:
                    rar[SKINS[s]] = rar.get(SKINS[s], 0) + 1
            print("  %s %-6s : %.1f caisses ouvertes, %.2f skins differents (hors communs) ; %s" % (
                table, achat, ouvertes / n, skins / n, {r: round(v / n, 2) for r, v in sorted(rar.items(), key=lambda z: RAR[z[0]]["rang"])}))


if __name__ == "__main__" and sys.argv[1] == "mois":
    partie_mois()


def partie_remedes():
    """Deux remedes, chiffres par le meme simulateur."""
    absent = SCENARIOS["sans Mosquito"]
    rng = random.Random(5)
    r = float(ratio_transfert("apres", absent)[0])
    n = 20000
    for nom, bienvenue, niveau in (("aucun remede", True, 1), ("EPIC de bienvenue non echangeable", False, 1),
                                   ("echange seulement au palier 10", True, 10)):
        tot = parties = 0
        for _ in range(n):
            c = CompteAbus("apres", rng, absent, None)
            c.connexion(0)
            c.vider()
            k = 0
            while k == 0 or c.niveau < niveau:
                c.partie("moyen", k, bienvenue and k == 0)
                c.vider()
                k += 1
            tot += c.valeur + r * c.pieces
            parties += k
        minutes = 6 + 4.6 * (parties / n - 1)
        print("  %-36s : %.0f par compte neuf, %.0f min -> %.0f / heure" % (nom, tot / n, minutes, 60 * tot / n / minutes))


if __name__ == "__main__" and sys.argv[1] == "remedes":
    partie_remedes()
