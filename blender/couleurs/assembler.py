# -*- coding: utf-8 -*-
"""python.exe -I assembler.py : fiches des 18 skins -> docs/couleurs/palettes.json + PALETTES.md, puis tous les contrôles du contrat."""
import os, sys, json, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from planche import *
RACINE = os.path.normpath(os.path.join(ICI, "..", ".."))
DOC = os.path.join(RACINE, "docs", "couleurs")
JEU = """Service Frontier Marshal Ironclad Tactical Sovereign Glacier Venom Solaris Crimsonite Sakura Cobalt Viper Nebula Aegis Valkyrie Tempest Phantom Inferno
Chronos Ronin Pulse Eclipse Zenith Vortex Astral Obsidian Seraph Specter Plasma Kitsune Kraken Titan Nova Frostwyrm Gaia WaterGun Requiem Dawnlotus Reckoning
Wyrmfire Hollyquill Cyber Crimson Cobalt Gold Violet Mosquito Classic""".split()
# teintes d'effet des bases (AnimsEpic, finishers, tableau des tirs) : on garde leur rôle et leur clarté
BLANC = (240, 246, 252)
FX0 = {"Astral": ((110, 232, 255), BLANC, (54, 76, 146), (228, 190, 102)), "Obsidian": ((255, 96, 26), BLANC, (48, 44, 52), (186, 110, 68)), "Seraph": ((255, 224, 118), BLANC, None, None),
       "Specter": ((48, 255, 202), BLANC, (28, 36, 42), None), "Plasma": ((196, 74, 255), BLANC, None, None), "Kitsune": ((255, 76, 148), BLANC, None, None),
       "Kraken": ((28, 238, 224), BLANC, (32, 74, 82), None), "Titan": ((255, 174, 34), BLANC, (86, 92, 102), None), "Nova": ((255, 76, 224), BLANC, (132, 82, 226), None),
       "Frostwyrm": ((92, 208, 255), BLANC, None, None), "Gaia": ((255, 8, 24), BLANC, None, None), "WaterGun": ((24, 196, 255), (225, 248, 255), (10, 72, 190), (255, 104, 64)),
       "Requiem": ((122, 36, 255), (228, 186, 255), (26, 16, 42), (168, 172, 194)), "Dawnlotus": ((255, 120, 172), (255, 243, 228), (148, 88, 26), (255, 200, 84)),
       "Reckoning": ((255, 204, 112), (255, 246, 222), (104, 78, 40), (200, 198, 206)), "Wyrmfire": ((255, 110, 30), (255, 240, 200), (120, 24, 8), (255, 206, 96)),
       "Hollyquill": ((255, 196, 70), (244, 249, 255), (92, 60, 40), (60, 230, 110)),
       "Mosquito": ((255, 34, 58), None, (70, 8, 20), (150, 70, 255))}
LUM0 = dict(eteint=(70, 8, 20), allume=(255, 34, 58), plein_feu=(255, 96, 92), second=(150, 70, 255))          # fiche.json du Mosquito
ALERTES = []


def alerte(*a):
    ALERTES.append(" ".join(str(x) for x in a)); print("  ! " + ALERTES[-1])


def image(rel, canaux):
    f = os.path.join(RACINE, rel); b = oiio.ImageBuf(f); s = b.spec()
    if (s.width, s.height) != (1024, 1024) or s.nchannels not in ((3,) if canaux == 3 else (1, 3)):
        alerte(rel, s.width, s.height, s.nchannels, "canaux")
    return lire(f, canaux)


def assembler():
    T = []
    for b in ORDRE:
        F = fiches(b); K = {k["id"]: k for k in fiches("HollyquillCouteau")} if b == "Hollyquill" else {}
        if len(F) != 4:
            alerte(b, len(F), "couleurs")
        for f in F:
            f = dict(f)
            if K:
                k = K[f["id"]]; f["couteau"] = {c: k[c] for c in ("corps", "crosse", "detail", "accent", "textures")}
            T.append(f)
    return T


def controler(T):
    if len(T) != 4 * len(ORDRE):
        alerte(len(T), "couleurs au lieu de %d" % (4 * len(ORDRE)))
    noms = [f["court"].lower() for f in T]
    for f in T:
        c = f["court"]
        if noms.count(c.lower()) > 1 or c.lower().replace(" ", "") in [j.lower() for j in JEU]:
            alerte("nom déjà pris", c)
        if len(c.replace(" ", "")) > 14 or len(c.split()) > 2 or not c.replace(" ", "").isascii():
            alerte("nom trop long", c)
        if f["id"] != f["base"] + "_" + c.replace(" ", ""):
            alerte("id", f["id"])
        for k in ("pastille", "corps", "crosse", "detail", "accent"):
            if len(f[k]) != 3 or not all(isinstance(v, int) and 0 <= v <= 255 for v in f[k]):
                alerte(f["id"], k, f[k])
        # pièces unies : toutes celles de la base doivent avoir leur couleur
        prevues = [m for m, _, t in UNIS[f["base"]] if t != "sommets"]
        for m in prevues:
            if not any(k == m or m.startswith(k.rstrip("_")) or k.startswith(m) for k in f["unis"]):
                f.setdefault("_herite", []).append(m)
        if f["base"] == "WaterGun" and "sommets" not in f:
            alerte(f["id"], "eau sans couleurs")
        # Mosquito : les lumières gardent leur rôle (éteint sombre, allumé vif, plein feu plus vif encore)
        if f["base"] == "Mosquito":
            q = f.get("lumieres", {})
            if set(q) != set(LUM0):
                alerte(f["id"], "lumières", sorted(q))
            else:
                l = {k: L8(v)[0] for k, v in q.items()}
                if l["allume"] - l["eteint"] < 0.28 or l["plein_feu"] <= l["allume"] or min(q["plein_feu"]) > 150:
                    alerte(f["id"], "lumières mal étagées", {k: round(float(v), 2) for k, v in l.items()})
                for k in LUM0:
                    if abs(l[k] - L8(LUM0[k])[0]) > 0.20:
                        alerte(f["id"], "lumière", k, q[k], "clarté %.2f au lieu de %.2f" % (l[k], L8(LUM0[k])[0]))
            if not 0.40 <= f["unis"]["Membrane_"].get("transparence", 0) <= 0.66:
                alerte(f["id"], "transparence des ailes")
        # néons profonds : jamais blancs
        for k, d in f["unis"].items():
            if min(d["couleur"]) > 150 and "transparence" not in d and k not in ("Ressort", "Yeux", "Crete_Splash", "Nervure_"):
                alerte(f["id"], "lueur presque blanche", k, d["couleur"])
        # effets : même rôle, clarté proche de la base
        for k, ref in zip(("principal", "clair", "sombre", "second"), FX0[f["base"]]):
            L = L8(f["effets"][k])[0]
            if ref is not None and abs(L - L8(ref)[0]) > 0.20:
                alerte(f["id"], "effet", k, f["effets"][k], "clarté %.2f au lieu de %.2f" % (L, L8(ref)[0]))
    # textures : taille, canaux, clarté sur les texels utiles
    mesures = {}
    for f in T:
        for quoi, base, tx in [("", f["base"], f["textures"])] + ([("_Couteau", "HollyquillCouteau", f["couteau"]["textures"])] if "couteau" in f else []):
            A = ARMES.setdefault(base, Arme(base))
            C = image(tx["couleur"], 3); M = image(tx["metal"], 1)[..., 0] if "metal" in tx else A.M
            if "rugosite" in tx:
                image(tx["rugosite"], 1)
            v = A.vrai; mx = C[v].max(1) * 255
            met = M[v] > 0.45
            if met.any() and (mx[met] < 84).mean() > 0.003:
                alerte(f["id"] + quoi, "métal trop sombre sur %.1f %%" % (100 * (mx[met] < 84).mean()))
            if (mx < 42).mean() > 0.003:
                alerte(f["id"] + quoi, "trop sombre sur %.1f %% (min %d, pièces %s)" % (100 * (mx < 42).mean(), mx.min(), sorted({A.pieces[i] for i in np.unique(A.piece[v][mx < 42])})[:6]))
            La, Lb = lab(C[v])[:, 0], A.lab[v][:, 0]
            mesures[f["id"] + quoi] = (La.mean(), Lb.mean())
            if La.mean() < min(Lb.mean(), 0.42) - 0.03:
                alerte(f["id"] + quoi, "plus sombre que la base : %.2f < %.2f" % (La.mean(), Lb.mean()))
            # vraie variante : ce n'est pas la base tournée (la relation teinte -> teinte n'est pas une simple rotation)
            a = lab(C[v])[:, 1:]; b = A.lab[v][:, 1:]
            z = (a[:, 0] + 1j * a[:, 1]) * np.conj(b[:, 0] + 1j * b[:, 1]); coh = abs(z.sum()) / max(np.abs(z).sum(), 1e-6)
            dl = np.abs(La - Lb).mean()
            if coh > 0.97 and dl < 0.04:
                alerte(f["id"] + quoi, "ressemble à une rotation de teinte (cohérence %.2f, écart de clarté %.3f)" % (coh, dl))
    cartes = {}
    for f in T:
        for k in ("metal", "rugosite"):
            if k in f["textures"]:
                cartes.setdefault(f["base"], {}).setdefault(k, set()).add(os.path.basename(f["textures"][k]))
    if len(cartes) > 6:
        alerte(len(cartes), "skins avec une carte à eux (6 au plus)")
    # distances : pastilles d'une gamme, puis couleurs entre skins (histogramme des rendus)
    for b in ORDRE:
        G = [(b, PAST0[b], LUEUR[b])] + [(f["court"], f["pastille"], f["accent"]) for f in T if f["base"] == b]
        for (n1, p1, a1), (n2, p2, a2) in itertools.combinations(G, 2):
            dp, da = (float(np.linalg.norm(L8(x) - L8(y))) for x, y in ((p1, p2), (a1, a2)))
            if dp < 0.13:
                alerte("%s : pastilles %s / %s proches (%.2f ; lueurs %.2f)" % (b, n1, n2, dp, da))
    H = {}
    for ide in [b for b in ORDRE] + [f["id"] for f in T]:
        r = REN + ide + "_jeu.png"
        if os.path.exists(r):
            p = oiio.ImageBuf(r).get_pixels(oiio.FLOAT); m = p[..., 3] > 0.6; o = lab(np.clip(p[..., :3], 0, 1)[m])
            h, _ = np.histogramdd(np.clip(o, [0, -.3, -.3], [0.999, .299, .299]), bins=(8, 15, 15), range=((0, 1), (-.3, .3), (-.3, .3)))
            h = h / h.sum()
            for ax in range(3):                                             # léger flou : deux teintes voisines se recoupent
                h = 0.5 * h + 0.25 * np.roll(h, 1, ax) + 0.25 * np.roll(h, -1, ax)
            H[ide] = h
    paires = sorted(((float(np.minimum(H[a], H[b]).sum()), a, b) for a, b in itertools.combinations(H, 2)), reverse=True)
    print("paires de rendus les plus proches (recouvrement des couleurs, vue du jeu) :")
    for r, a, b in paires[:22]:
        print("   %.2f  %s  /  %s" % (r, a, b))
    ref = sorted(((float(np.minimum(H[f["id"]], H[f["base"]]).sum()), f["id"]) for f in T if f["id"] in H), reverse=True)
    for f in T:                                                             # dernier arrivé : ses voisins les plus proches dans tout le jeu
        if f["base"] == ORDRE[-1] and f["id"] in H:
            print("   voisins de %s :" % f["id"], ", ".join("%s %.2f" % (b if a == f["id"] else a, r) for r, a, b in [q for q in paires if f["id"] in q[1:]][:3]))
    print("les plus proches de leur base :", ", ".join("%s %.2f" % (n, r) for r, n in ref[:6]))
    return cartes


def ecrire_docs(T, cartes):
    propre = [{k: v for k, v in f.items() if not k.startswith("_") and k not in ("matiere", "lueur")} | {"matiere": f["matiere"], "lueur": f["lueur"]} for f in T]
    with open(os.path.join(DOC, "palettes.json"), "w", encoding="utf-8", newline="\n") as s:
        s.write("[\n" + ",\n".join(json.dumps(f, ensure_ascii=False) for f in propre) + "\n]\n")
    L = ["# Les %d couleurs à 10 Robux" % len(T), "", "Quatre par skin, %d skins. Tout le détail (teintes, pièces unies, effets, textures) est dans `palettes.json`." % len(ORDRE),
         "Planche générale : `blender/couleurs/planche_generale.png`. Planche d'un skin : `blender/couleurs/<Base>/planche.png`.", "",
         "Skins avec une carte métal à eux : " + ", ".join("%s (`%s`)" % (b, "`, `".join(sorted(x for v in c.values() for x in v))) for b, c in cartes.items()) + ".", ""]
    for b in ORDRE:
        L += ["## " + {"WaterGun": "Water Gun"}.get(b, b) + (" (Sheriff et couteau)" if b == "Hollyquill" else ""), "", "| Nom | Idée | Matière | Lueur |", "|---|---|---|---|"]
        L += ["| **%s** | %s | %s | %s |" % (f["court"], f["idee"], f["matiere"], f["lueur"]) for f in T if f["base"] == b] + [""]
    with open(os.path.join(DOC, "PALETTES.md"), "w", encoding="utf-8", newline="\n") as s:
        s.write("\n".join(L))


if __name__ == "__main__":
    ARMES = {}
    T = assembler(); cartes = controler(T); ecrire_docs(T, cartes)
    her = {}
    for f in T:
        for m in f.get("_herite", []):
            her.setdefault(m, []).append(f["id"])
    print("%d couleurs ; cartes à elles : %s" % (len(T), {b: {k: sorted(v) for k, v in c.items()} for b, c in cartes.items()}))
    print("pièces unies gardées comme la base :", her)
    print("%d alerte(s)" % len(ALERTES))
