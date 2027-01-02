# -*- coding: utf-8 -*-
"""
SIX SHOTS - mission SKINS V3 : chances avant / après l'arrivée des 4 couteaux ET des 3 Sheriffs assortis (BLACKTHORN, EPIC, à la place de LAST TRAIN) (même date), caisses sans pièces ni XP, contrôles,
revente, grands tirages. Même calcul que docs/couteaux/calculs/calculs_couteaux.py, avec 7 objets au lieu de 4.
Lit les VRAIES tables de src/ReplicatedStorage/LobbyCommun.lua (avec le petit lecteur docs/economie_v7/lua_mini.py), rien d'autre.
Écrit resultats.txt (à côté). Ne modifie rien dans src/.
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I calculs_v3.py
« avant » = rien de tout ça n'est encore sorti (c'est le jeu d'aujourd'hui) ; « après » = ce que dit le code, date passée.
"""
import itertools, os, re, sys, time
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ICI, "..", "..", "economie_v7"))
import lua_mini as L

CHEMIN = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, "..", "..", "..", "src", "ReplicatedStorage", "LobbyCommun.lua")
SRC = open(CHEMIN, encoding="utf-8").read()

# ------------------------------------------------------------------------------------------------ LECTURE DU CODE
env = {**L.env_passe(), "entrees": L.entrees, "lot": lambda a: {"id": a[0], "rarete": a[1], "r": a[2]}}
for m in re.finditer(r"^local ([A-Z_]+) = \{ \"", SRC, re.M):      # listes d'ids : PEU_COMMUNS, RARES, EPIQUES...
    try:
        env[m.group(1)] = L.lire(SRC, f"local {m.group(1)} = ", env)
    except Exception:
        pass
RAR = {r["id"]: dict(r, rang=i + 1) for i, r in enumerate(L.lire(SRC, "C.RARETES = ", env))}
OBJ = {o["id"]: o["rarete"] for o in L.lire(SRC, "C.OBJETS = ", env)}
SOURCE = {o["id"]: o["source"] for o in L.lire(SRC, "C.OBJETS = ", env)}
TYPE = {o["id"]: o["type"] for o in L.lire(SRC, "C.OBJETS = ", env)}
LOTS = {l["id"]: l for l in L.lire(SRC, "C.LOTS = ", env)}
CAI = {c["id"]: c for c in L.lire(SRC, "C.CAISSES = ", env)}
_l = SRC[SRC.index("C.LUCK = {"):][:400]
LUCK = {k: int(re.search(rf"\b{k} = (\d+)", _l).group(1)) for k in ("MAX", "RANG_MIN")}
ROBUX = {m.group(1): int(m.group(2)) for m in re.finditer(r'cle = "(\w+)"[^\n]*?robux = (\d+)', SRC)}
ORDRE = list(CAI)
RANGS = sorted((r for r in RAR if r != "SEASON1"), key=lambda r: -RAR[r]["rang"])
# les objets qui sortent ce jour-là : les couteaux des caisses, et les Sheriffs qui ont une `paire`
PAIRE = {o["id"]: o["paire"] for o in L.lire(SRC, "C.OBJETS = ", env) if o.get("paire")}
DEJA = [o for o in OBJ if SOURCE[o] == "caisse" and (TYPE[o] == "couteau" or o in PAIRE)]
NOMS = {o["id"]: o["nom"].upper() + (" (couteau)" if o["type"] == "couteau" else " (Sheriff)") for o in L.lire(SRC, "C.OBJETS = ", env) if o["id"] in DEJA}
COUTEAUX = {k: OBJ[k] for k in DEJA}
AJOUTS = {cid: [e for e in c["objets"] if e in COUTEAUX] for cid, c in CAI.items() if any(e in COUTEAUX for e in c["objets"])}
APRES = {}
for cid, c in CAI.items():
    APRES[cid] = list(c["objets"])
for k, r in COUTEAUX.items():
    OBJ.setdefault(k, r); SOURCE.setdefault(k, "caisse"); TYPE.setdefault(k, "couteau")

sorties, echecs = [], []
def dire(s=""): sorties.append(s)
def titre(s): dire(); dire("=" * 118); dire(s); dire("=" * 118)
def verifier(nom, ok, detail=""):
    dire(f"  [{'OK' if ok else 'ECHEC'}] {nom}" + (f" : {detail}" if detail else ""))
    if not ok: echecs.append(nom)
def f(x, d=4): return f"{x:.{d}f}".rstrip("0").rstrip(".")
def esp(x): return f"{x:,.0f}".replace(",", " ")
def rar(e): return LOTS[e]["rarete"] if e in LOTS else OBJ[e]


# ------------------------------------------------------------------------------------------------ C.chances, ligne pour ligne
def chances(cid, luck=1, sortis=(), indispo=()):
    """sortis = couteaux déjà sortis ; les autres couteaux sont « indispo » (la règle de date proposée dans E.indispo)."""
    c = CAI[cid]
    par = {}
    for e in APRES[cid]:
        if e in COUTEAUX and e not in sortis: continue
        if e in LOTS or e not in indispo: par.setdefault(rar(e), []).append(e)
    total = sum(p for r, p in c["chances"].items() if r in par)
    part = {r: c["chances"].get(r, 0) * 100 / total for r in par}
    fixe = c.get("fixe", {})
    somme = {r: sum(fixe[e] * 100 / total for e in l if e in fixe) for r, l in par.items()}
    libres = {r: sum(1 for e in l if e not in fixe) for r, l in par.items()}
    avec = [r for r in part if libres[r] > 0]
    if avec:
        commune = min(avec, key=lambda r: RAR[r]["rang"])
        for r in list(part):
            if libres[r] == 0 and part[r] > somme[r]:
                part[commune] += part[r] - somme[r]; part[r] = somme[r]
    sans = dict(part)
    luck = min(max(luck, 1), LUCK["MAX"])
    if luck > 1:
        plus = 0.0
        for r in part:
            if RAR[r]["rang"] >= LUCK["RANG_MIN"]:
                plus += part[r] * (luck - 1); part[r] *= luck
        for r in sorted((r for r in part if RAR[r]["rang"] < LUCK["RANG_MIN"]), key=lambda r: RAR[r]["rang"]):
            pris = min(plus, part[r]); part[r] -= pris; plus -= pris
        if plus > 1e-9:
            s = sum(part.values()); part = {r: p * 100 / s for r, p in part.items()}
    res = {}
    for r, l in par.items():
        k = part[r] / sans[r] if sans[r] > 0 else 0
        for e in l:
            if e not in fixe: res[e] = max(0, part[r] - somme[r] * k) / libres[r]
            elif libres[r] > 0: res[e] = fixe[e] * 100 / total * k
            else: res[e] = part[r] * (fixe[e] * 100 / total) / somme[r]
    return res
def par_rarete(ch):
    res = {}
    for e, p in ch.items(): res[rar(e)] = res.get(rar(e), 0) + p
    return res
TOUS = tuple(COUTEAUX)
VOULU = {"K_Quickdraw": ("RARE", {"Outlaw", "Bounty", "NoelX2", "Premiere"}), "K_Andromeda": ("MYTHIC", {"Bounty", "Vault", "Noel", "NoelX2"}),
         "K_Switchback": ("LEGENDARY", {"Bounty", "Vault", "Noel", "NoelX2"}), "K_Blackthorn": ("EPIC", {"Outlaw", "Bounty", "Vault", "Noel", "NoelX2", "Premiere"})}
for _s, _k in (("Andromeda", "K_Andromeda"), ("Switchback", "K_Switchback"), ("Blackthorn", "K_Blackthorn")):
    VOULU[_s] = VOULU[_k]  # les deux moitiés d'un bundle : même rareté, mêmes caisses


dire("SIX SHOTS - MISSION SKINS V3 - RÉSULTATS (écrit par calculs_v3.py ; ne pas modifier à la main)")
dire(f"Objets qui sortent ce jour-là (LobbyCommun.lua) : {', '.join(DEJA)}")
verifier("chaque bundle a ses deux moitiés : un Sheriff, un couteau, même rareté", len(PAIRE) == 3 and all(
    TYPE[a] == "sheriff" and TYPE.get(b) == "couteau" and OBJ[a] == OBJ[b] for a, b in PAIRE.items()), ", ".join(f"{a} + {b}" for a, b in PAIRE.items()))

titre("1. PART DE CHAQUE RARETÉ (en %) : avant = après, sans luck et avec luck x2")
dire(f"{'caisse':<10}{'luck':>5}" + "".join(f"{r:>11}" for r in RANGS) + f"{'total':>9}   avant = après ?")
for cid in ORDRE:
    for luck in (1, 2):
        a, b = par_rarete(chances(cid, luck)), par_rarete(chances(cid, luck, TOUS))
        meme = set(a) == set(b) and all(abs(a[r] - b[r]) < 1e-9 for r in a)
        dire(f"{cid:<10}{'x' + str(luck):>5}" + "".join(f"{f(b[r]) if r in b else '-':>11}" for r in RANGS) + f"{f(sum(b.values()), 6):>9}   {'oui' if meme else 'NON'}")

titre("2. CHANCE DE CHAQUE ENTRÉE (en %), objet par objet : avant x1 -> après x1 | avant x2 -> après x2")
for cid in ORDRE:
    c = CAI[cid]
    dire(); dire(f"--- {c['nom']} ({cid}) ---" + ("   (ne change pas)" if chances(cid) == chances(cid, 1, TOUS) else ""))
    cols = [chances(cid), chances(cid, 1, TOUS), chances(cid, 2), chances(cid, 2, TOUS)]
    dire(f"   {'entrée':<24}{'rareté':<11}{'avant x1':>10}{'après x1':>10}{'avant x2':>11}{'après x2':>10}")
    pos = {e: i for i, e in enumerate(APRES[cid])}
    for e in sorted(cols[1], key=lambda e: (-RAR[rar(e)]["rang"], e in LOTS, e in COUTEAUX, pos[e])):
        n = ("* " + NOMS[e]) if e in COUTEAUX else e
        dire(f"   {n:<24}{rar(e):<11}" + "".join(f"{f(x[e]) if e in x else '-':>{w}}" for x, w in zip(cols, (10, 10, 11, 10))))
    dire(f"   {'TOTAL':<35}" + "".join(f"{f(sum(x.values()), 6):>{w}}" for x, w in zip(cols, (10, 10, 11, 10))))

titre("3. LES 7 OBJETS, en résumé : chance directe par caisse (sans luck / luck x2)")
dire(f"{'':<22}" + "".join(f"{CAI[c]['nom'][:18]:>20}" for c in AJOUTS))
for k in COUTEAUX:
    dire(f"{NOMS[k]:<22}" + "".join(f"{(f(chances(c, 1, TOUS)[k]) + ' / ' + f(chances(c, 2, TOUS)[k])) if k in chances(c, 1, TOUS) else '-':>20}" for c in AJOUTS))
def totale(cid, k, luck):
    """chance d'avoir le couteau k en ouvrant cid, caisses gagnées dedans comprises"""
    x = 0
    for e, p in chances(cid, luck, TOUS).items():
        if e == k: x += p
        elif e in LOTS and LOTS[e]["r"]["t"] == "caisse": x += p / 100 * totale(LOTS[e]["r"]["id"], k, luck)
    return x
dire(); dire("Même chose en comptant la caisse qu'on peut gagner dans la caisse (sans luck), et le nombre moyen de caisses pour l'avoir :")
for k in COUTEAUX:
    cel = []
    for c in ["Starter"] + list(AJOUTS):
        t = totale(c, k, 1)
        prix = CAI[c].get("prix")
        cel.append(f"{c} {f(t)} % (1 sur {100 / t:.0f}" + (f", {esp(prix * 100 / t)} pièces)" if prix else ")") if t else f"{c} -")
    dire(f"  {NOMS[k]:<21}" + " | ".join(cel))

titre("4. CONTRÔLES : les 128 mélanges de dates possibles x luck 1 / 1,5 / 2 x HOLLYQUILL épuisé ou non, sur les 7 caisses")
ok = dict(total=True, neg=True, parts=True, rgx=True, holly=True, ordre=True, hors=True)
ncas = 0
for cid in ORDRE:
    for n in range(len(COUTEAUX) + 1):
        for sortis in itertools.combinations(COUTEAUX, n):
            for luck in (1, 1.5, 2):
                for ind in ((), ("Hollyquill",)):
                    ncas += 1
                    ch, av = chances(cid, luck, sortis, ind), chances(cid, luck, (), ind)
                    ok["total"] &= abs(sum(ch.values()) - 100) < 1e-9
                    ok["neg"] &= min(ch.values()) >= 0
                    a, b = par_rarete(av), par_rarete(ch)
                    ok["parts"] &= set(a) == set(b) and all(abs(a[r] - b[r]) < 1e-9 for r in a)
                    if "RGX_Green" in ch: ok["rgx"] &= abs(ch["RGX_Green"] - av["RGX_Green"]) < 1e-9
                    if "Hollyquill" in ch: ok["holly"] &= abs(ch["Hollyquill"] - av["Hollyquill"]) < 1e-9
                    my = [p for e, p in ch.items() if rar(e) == "MYTHIC"]; le = [p for e, p in ch.items() if rar(e) == "LEGENDARY"]
                    if my and le: ok["ordre"] &= max(my) < min(le)
                    ok["hors"] &= not any(k in ch and k not in sortis for k in COUTEAUX)
verifier(f"100 % dans les {ncas} cas", ok["total"]); verifier("aucune chance négative", ok["neg"])
verifier("la part de chaque rareté ne bouge dans aucun mélange", ok["parts"])
verifier("RGX : même chance avec ou sans eux", ok["rgx"]); verifier("HOLLYQUILL : même chance avec ou sans eux", ok["holly"])
verifier("un MYTHIC est toujours plus rare qu'un LEGENDARY", ok["ordre"])
verifier("un objet pas sorti n'a aucune chance", ok["hors"])
for cid, e, x in (("Bounty", "RGX_Green", 4.5), ("Vault", "RGX_Green", 10), ("Noel", "Hollyquill", 0.2), ("NoelX2", "Hollyquill", 0.4)):
    a, b = chances(cid, 1, TOUS)[e], chances(cid, 2, TOUS)[e]
    verifier(f"{e} dans {cid}", abs(a - x) < 1e-12 and abs(b - 2 * x) < 1e-12, f"{a:.6f} % ; luck x2 {b:.6f} %")
verifier("les 7 objets ont la bonne rareté et sont dans les bonnes caisses", len(COUTEAUX) == 7 and all(
    VOULU.get(k) == (r, {c for c in AJOUTS if k in AJOUTS[c]}) for k, r in COUTEAUX.items()), ", ".join(f"{NOMS[k]} {r}" for k, r in COUTEAUX.items()))
leg = [e for e in APRES["Outlaw"] if rar(e) == "LEGENDARY"]
verifier("OUTLAW : la place LEGENDARY reste à Gaia (et à la BOUNTY CRATE)", leg == ["Gaia", "L_CRATE_Bounty"], ", ".join(leg))
for _s in ((), TOUS):
    _p = par_rarete(chances("Premiere", 1, _s))
    verifier("FIRST SHOT CRATE : 40 % EPIC, 60 % RARE, rien d'autre" + (" (couteaux sortis)" if _s else " (avant la sortie)"), set(_p) == {"EPIC", "RARE"} and abs(_p["EPIC"] - 40) < 1e-9 and abs(_p["RARE"] - 60) < 1e-9)
verifier("FIRST SHOT CRATE : la luck n'y change rien", chances("Premiere", 1, TOUS) == chances("Premiere", 2, TOUS))
verifier("FIRST SHOT CRATE : des Sheriffs et des couteaux", {TYPE[e] for e in APRES["Premiere"]} == {"sheriff", "couteau"}, f"{len(APRES['Premiere'])} objets, un couteau dans {f(sum(p for e, p in chances('Premiere', 1, TOUS).items() if TYPE[e] == 'couteau'), 2)} % des cas une fois sortis")
verifier("aucune caisse ne donne de pièces ni d'XP", all(LOTS[e]["r"]["t"] == "caisse" for c in ORDRE for e in APRES[c] if e in LOTS) and all(l["r"]["t"] == "caisse" for l in LOTS.values()))
verifier("STARTER : inchangée par la sortie", all(chances("Starter", l) == chances("Starter", l, TOUS) for l in (1, 2)))
verifier("toute entrée de caisse a la source « caisse » ou « noel »", all(e in LOTS or SOURCE[e] in ("caisse", "noel") for c in ORDRE for e in APRES[c]))

# ------------------------------------------------------------------------------------------------ REVENTE
def vente(e): return RAR[rar(e)].get("vente") or 0
def revente(cid, luck, sortis):
    """pièces rendues par UNE caisse à qui possède DÉJÀ TOUT (tout est doublon, tout est vendu) ; caisses gagnées ouvertes aussi"""
    x = 0.0
    for e, p in chances(cid, luck, sortis).items():
        if e in LOTS:
            r = LOTS[e]["r"]
            y = r["n"] if r["t"] == "pieces" else revente(r["id"], luck, sortis) if r["t"] == "caisse" else 0
        else: y = vente(e)
        x += p / 100 * y
    return x
VENDUES = [c for c in ORDRE if CAI[c].get("prix")]
titre("5. REVENDRE LES DOUBLONS : moyenne rendue par caisse à un joueur qui possède DÉJÀ TOUT (le pire cas)")
dire(f"{'caisse':<10}{'prix':>8}{'avant x1':>18}{'après x1':>18}{'avant x2':>18}{'après x2':>18}{'meilleur doublon':>18}")
pire = 0
for cid in ORDRE:
    p = CAI[cid].get("prix")
    v = [revente(cid, l, s) for l in (1, 2) for s in ((), TOUS)]
    if p: pire = max(pire, max(v) / p)
    dire(f"{cid:<10}{esp(p) if p else '-':>8}" + "".join(f"{f'{x:.2f}' + (f' ({x / p * 100:.1f} %)' if p else ''):>18}" for x in v)
         + f"{max(vente(e) for e in APRES[cid] if e not in LOTS):>18}")
pires = max((revente(c, l, s) / CAI[c]["prix"], c, l) for c in VENDUES for l in (1, 1.5, 2) for n in range(len(COUTEAUX) + 1) for s in itertools.combinations(COUTEAUX, n))
verifier("en moyenne, revendre rend toujours moins que le prix de la caisse (128 mélanges de dates, 3 lucks)", pires[0] < 1,
         f"pire cas {pires[0] * 100:.1f} % ({pires[1]}, luck x{pires[2]})")
ecart = max(((revente(c, l, TOUS) - revente(c, l, ())) / CAI[c]["prix"] * 100, c, l) for c in VENDUES for l in (1, 1.5, 2))
verifier("leur arrivée change la revente de moins de 1 point du prix (limite de 0,5 pour les 4 couteaux seuls)", abs(ecart[0]) < 1, f"au plus +{ecart[0]:.2f} point ({ecart[1]}, luck x{ecart[2]})")
dire("  (Elle monte un tout petit peu : une caisse gagnée DANS une caisse vaut moins à la revente qu'un skin de sa rareté, et sa part baisse")
dire("  quand un objet s'ajoute à cette rareté. La part des raretés, elle, ne bouge pas.)")
dire("  À savoir : c'est vrai EN MOYENNE. Une ouverture très chanceuse peut rendre plus que le prix (Gaia en double dans l'OUTLAW : 2 500")
dire("  pièces pour 1 250 ; un MYTHIC en double dans la BOUNTY : 5 000 pour 3 250). C'était déjà vrai avant, et les chances n'en changent pas.")

titre("6. CHAQUE OBJET : vente d'un doublon, skin shop, et ce que ça vaut")
dire(f"{'objet':<22}{'rareté':<11}{'vente doublon':>14}{'skin shop':>11}{'vente / shop':>13}   Sheriffs de la même rareté")
for k, r in COUTEAUX.items():
    v, d = RAR[r]["vente"], RAR[r]["direct"]
    dire(f"{NOMS[k]:<22}{r:<11}{esp(v):>14}{esp(d):>11}{v / d * 100:>12.1f}%   mêmes prix : ils sont lus dans C.RARETES")
eco = int(re.search(r"\bPIECES_PAR_ROBUX = (\d+)", SRC).group(1))
dire(f"  Camouflage ou couleur (10 R$) : ne se vend pas ; reçu en trop = {10 * eco} pièces ({eco} par R$, comme le meilleur pack de pièces).")

# ------------------------------------------------------------------------------------------------ GRANDS TIRAGES
N = 2_000_000
rng = np.random.default_rng(20270108)
titre(f"7. GRANDS TIRAGES (après) : {esp(N)} ouvertures par ligne, comparées aux chances affichées")
dire("sigmas = plus grand écart entre tirage et chance affichée, en écarts-types (normal : moins de 4,5)")
def ouvrir(cid, luck, n):
    ch = chances(cid, luck, TOUS); noms = list(ch)
    cum = np.cumsum([ch[e] for e in noms]) / 100; cum[-1] = 1.0
    idx = np.searchsorted(cum, rng.random(n), side="right")
    gain = np.array([(LOTS[e]["r"].get("n", 0) if LOTS[e]["r"]["t"] == "pieces" else 0) if e in LOTS else vente(e) for e in noms], float)[idx]
    for i, e in enumerate(noms):
        if e in LOTS and LOTS[e]["r"]["t"] == "caisse":
            m = np.flatnonzero(idx == i)
            if len(m): gain[m] = ouvrir(LOTS[e]["r"]["id"], luck, len(m))[0]
    return gain, noms, idx, ch
mx = 0
for cid in ORDRE:
    for luck in (1, 2):
        g, noms, idx, ch = ouvrir(cid, luck, N)
        fr = np.bincount(idx, minlength=len(noms)) / N * 100; p = np.array([ch[e] for e in noms])
        z = np.abs(fr - p) / np.sqrt(np.maximum(p * (100 - p), 1e-12) / N); mx = max(mx, z.max())
        dire(f"  {cid:<9}x{luck}  sigmas {z.max():.2f}  revente {g.mean():8.1f} (exact {revente(cid, luck, TOUS):8.1f})   "
             + "  ".join(f"{NOMS[e]} {fr[noms.index(e)]:.3f}/{ch[e]:.3f}" for e in COUTEAUX if e in noms))
verifier("les tirages donnent les chances affichées", mx < 4.5, f"pire écart {mx:.2f} sigmas")
# séries : personne ne rembourse ses caisses en vendant tout
dire(); dire("Séries de caisses, tout revendu (joueur qui possède déjà tout), 20 000 joueurs : part du prix rendue, moyenne / le plus chanceux")
okS = True
for cid in VENDUES:
    cel = []
    for luck in (1, 2):
        for k in (10, 50, 200):
            g = ouvrir(cid, luck, 20000 * k)[0].reshape(20000, k).sum(1) / (k * CAI[cid]["prix"]) * 100
            cel.append(f"x{luck} {k}: {g.mean():.0f} / {g.max():.0f} %")
            if k >= 50: okS &= g.max() < 100
    dire(f"  {cid:<8}" + " | ".join(cel))
verifier("à partir de 50 caisses, même le plus chanceux des 20 000 perd des pièces", okS)

titre("BILAN"); dire("Tout est bon." if not echecs else "ÉCHECS : " + " ; ".join(echecs))
if len(sys.argv) < 2:  # (un autre fichier donné en argument : affiché seulement)
    open(os.path.join(ICI, "resultats.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(sorties) + "\n")
sys.stdout.reconfigure(encoding="utf-8"); print("\n".join(sorties))
