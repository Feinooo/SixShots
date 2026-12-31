# -*- coding: utf-8 -*-
"""python -I -B assembler.py : fiches.py + <Couteau>/palettes.py -> docs/couteaux/couleurs/palettes_couteaux.json et COULEURS.md, puis les contrôles."""
import importlib.util, itertools, json, math, os, re, sys
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ICI]
import commun_couleurs as Co
from fiches import FICHES
from ancres import ANCRES
import teintes as Te
DOC = os.path.join(Co.RACINE, "docs", "couteaux", "couleurs")
AFFICHE = {"Monarch": "Wingbeat", "BigCatch": "Big Catch", "LastTrain": "Last Train"}
PASTILLE0 = {"Monarch": (226, 100, 12), "BigCatch": (108, 138, 76), "LastTrain": (72, 82, 102)}
ALERTES = []


def alerte(*a):
    ALERTES.append(" ".join(str(x) for x in a))
    print("  ! " + ALERTES[-1])


def palettes(base):
    s = importlib.util.spec_from_file_location("palettes_" + base, os.path.join(ICI, base, "palettes.py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def assembler():
    T, Pa = [], {}
    for f in FICHES:
        b, cle = f["base"], f["cle"]
        ident = b + "_" + cle
        Pa.setdefault(b, palettes(b))
        rel = "blender/couteaux/couleurs/%s/%s_" % (b, ident)
        tex = {k: rel + n + ".png" for k, n in (("couleur", "Couleur"), ("metal", "Metal"), ("rugosite", "Rugosite")) if os.path.exists(os.path.join(Co.RACINE, rel + n + ".png"))}
        e = dict(id=ident, base=b, nom=AFFICHE[b] + " " + f["court"], court=f["court"], idee=f["idee"], matiere=f["matiere"], lueur=f["lueur"])
        for k in ("pastille", "corps", "crosse", "detail", "accent"):
            e[k] = list(f[k])
        e["effets"] = {k: list(v) for k, v in f["effets"].items()}
        e["textures"], e["unis"] = tex, {}
        e["couteau"] = dict(textures=dict(tex), unis=f.get("unis", {}))
        em = Pa[b].emissif(cle) if hasattr(Pa[b], "emissif") else None
        if em:
            e["couteau"]["emissif"] = em
        if f.get("lumieres"):
            e["lumieres"] = {k: list(v) for k, v in f["lumieres"].items()}
        T.append(e)
    return T


def controler(T):
    # noms : 14 lettres au plus, 2 mots au plus, ni un skin, ni une des 76 couleurs, ni un camouflage
    prises = {p["court"].lower() for p in json.load(open(os.path.join(Co.RACINE, "docs", "couleurs", "palettes.json"), encoding="utf-8"))}
    lobby = open(os.path.join(Co.RACINE, "src", "ReplicatedStorage", "LobbyCommun.lua"), encoding="utf-8").read()
    prises |= {n.lower() for n in re.findall(r'nom = "([^"]+)"', lobby)} | {"oil slick", "dazzle", "doodle", "wildflower"}
    vus = set()
    for e in T:
        c = e["court"]
        if c.lower() in prises | vus or len(c.replace(" ", "")) > 14 or len(c.split()) > 2 or not c.isascii():
            alerte("nom", c)
        vus.add(c.lower())
    import OpenImageIO as oiio
    base, plus = {}, 0
    for e in T:
        for k, rel in e["couteau"]["textures"].items():
            s = oiio.ImageBuf(os.path.join(Co.RACINE, rel)).spec()
            if (s.width, s.height, s.nchannels) != (1024, 1024, 3):
                alerte(rel, s.width, s.height, s.nchannels)
            plus += k != "couleur"
        b = e["base"]
        if b not in base:
            d = os.path.join(Co.COUTEAUX, b.lower(), b + "_")
            base[b] = [Co.moitie(Co.lire(d + n + ".png"), n == "Couleur") for n in ("Couleur", "Metal")]
        K = Co.lire(os.path.join(Co.RACINE, e["couteau"]["textures"]["couleur"]))
        M = Co.lire(os.path.join(Co.RACINE, e["couteau"]["textures"]["metal"]))[..., 0] if "metal" in e["couteau"]["textures"] else base[b][1][..., 0]
        noir = float(((M > 0.86) & (K.max(-1) < 80 / 255)).mean())
        kb, mb = np.asarray(base[b][0]), np.asarray(base[b][1])[..., 0]
        if noir > 0.002 + float(((mb > 0.86) & (kb.max(-1) < 80 / 255)).mean()):                  # (la base a déjà des creux noirs)
            alerte(e["id"], "métal trop sombre sur %.1f %% de la carte" % (noir * 100))
        # clarté moyenne : pas plus discret que la base ; et « pas un filtre » : la variante n'est pas la base tournée d'un angle fixe
        A, B = Te.lab(K.reshape(-1, 3)[::37]), Te.lab(np.asarray(base[b][0], np.float32).reshape(-1, 3)[::37])
        ch = np.minimum(np.hypot(A[:, 1], A[:, 2]), np.hypot(B[:, 1], B[:, 2]))
        an = np.arctan2(A[:, 2], A[:, 1]) - np.arctan2(B[:, 2], B[:, 1])
        w = ch * (ch > 0.03)
        fixe = abs((w * np.exp(1j * an)).sum()) / max(w.sum(), 1e-6)
        print("  %-22s clarté moyenne %.2f (base %.2f), contraste %.2f (base %.2f), angle de teinte constant à %.0f %%, cartes %s" % (
            e["id"], A[:, 0].mean(), B[:, 0].mean(), A[:, 0].std(), B[:, 0].std(), 100 * fixe, "+".join(e["couteau"]["textures"])))
        if A[:, 0].mean() < B[:, 0].mean() - 0.03:
            alerte(e["id"], "plus sombre que la base")
        # effets : clarté proche de celle du repère qu'ils remplacent ; Neon jamais plus haut que le repère
        for r, g, v, role in ANCRES[b]:
            for ro in role.split("|")[-1:]:                          # (« a|b » : b, le finisher ; a n'est que la garde de l'arme en main)
                but = e["effets"].get(ro) or e.get("lumieres", {}).get(ro)
                if ro == "garde" or but is None:
                    if ro != "garde":
                        alerte(e["id"], "rôle sans teinte :", ro)
                    continue
                d = float(Te.lab(np.array([but], np.float32) / 255)[0, 0] - Te.lab(np.array([(r, g, v)], np.float32) / 255)[0, 0])
                if abs(d) > 0.20:
                    alerte(e["id"], ro, "clarté %+.2f par rapport au repère" % d)
                if max(but) > max(r, g, v) + 1 and max(r, g, v) >= 200 and "vapeur" not in ro and ro != "fumee":   # (la vapeur n'est pas en Neon)
                    alerte(e["id"], ro, "plus vif que le repère Neon (%d > %d)" % (max(but), max(r, g, v)))
    if plus > 6:
        alerte(plus, "cartes en plus (6 au plus)")
    print("  cartes en plus :", plus)
    # pastilles : écart OKLab dans une gamme (base comprise)
    for b in PASTILLE0:
        L = [("base", PASTILLE0[b])] + [(e["court"], e["pastille"]) for e in T if e["base"] == b]
        for (n1, a), (n2, c) in itertools.combinations(L, 2):
            d = float(np.linalg.norm(np.diff(Te.lab(np.array([a, c], np.float32) / 255), axis=0)))
            if d < 0.13:
                alerte(b, "pastilles trop proches", n1, n2, "%.3f" % d)


def tableau(T):
    o = ["# Les 12 couleurs à 10 Robux des couteaux", "", "Fabriqué par `blender/couteaux/couleurs/assembler.py`. Teintes exactes : `palettes_couteaux.json`. Champs : `CONTRAT.md`. Repères des effets : `ANCRES.lua`.", ""]
    for b in PASTILLE0:
        L = [e for e in T if e["base"] == b]
        if not L:
            continue
        o += ["## %s (`%s`)" % (AFFICHE[b].upper(), b), "", "| Nom affiché | Idée | Matière | Lueur | Effets (principal, clair, sombre, second) | Cartes à elle |", "|---|---|---|---|---|---|"]
        for e in L:
            o.append("| **%s** | %s | %s | %s | %s | %s |" % (e["nom"], e["idee"], e["matiere"], e["lueur"], " ; ".join(",".join(map(str, e["effets"][k])) for k in ("principal", "clair", "sombre", "second")),
                                                       " + ".join(e["couteau"]["textures"])))
        o.append("")
    o += ["## Le foyer et la vapeur du LAST TRAIN", "", "Le foyer monte avec la série, du sombre au vif, dans les quatre palettes (paliers 1, 2 et 4 calculés : `planches/teintes_lasttrain.png`).", "",
          "| Couleur | 0 kill | 3 kills | 5 kills | Reflet sur le châssis | Bouffées | Vapeur du finisher | Volume du train |", "|---|---|---|---|---|---|---|---|"]
    for e in T:
        if "lumieres" in e:
            l = e["lumieres"]
            o.append("| **%s** | %s |" % (e["court"], " | ".join(",".join(map(str, c)) for c in (l["eteint"], l["allume"], l["plein_feu"], e["couteau"]["emissif"]["pieces"]["Corps_Chassis"]["teinte"], l["vapeur"], l["fumee"], l["volume"]))))
    o += ["", "## Règle vérifiée : pas de rouge sur la victime", "",
          "Jugé en jeu : un croissant rouge en travers de la victime fait penser à un coup de lame. Donc, avec `teintes.py` :", "",
          "- Peacock : le voile et les croissants d'air prennent la teinte claire (236,176,92), les écailles sont bleues. Restent rouges : les vitraux, la lumière et la traînée du papillon.",
          "- Glasswing : les écailles du finisher vont du cuivre rose clair au bleu profond (elles finissaient en brun-rouge).",
          "- Bobber : la ligne de pêche est blanche à bord bleu nuit, l'eau est bleue. Aucun rouge.",
          "- Fire Tiger, Bluegill, Rainbow Trout : jaune-vert, orangé, rose pâle ; bords verts, bleus ou violets. Aucun rouge.",
          "- LAST TRAIN : la braise rouge de la base devient ivoire, orange, corail pâle ou jaune ; le voile et la vapeur restent clairs.", ""]
    o += ["Icônes de produit (512 x 512) : `blender/couteaux/couleurs/icones/<id>.png`.", ""]
    o += ["Planches : `blender/couteaux/couleurs/planches/planche_monarch.png`, `planche_bigcatch.png`, `planche_lasttrain.png`, `planche_generale.png`.", ""]
    open(os.path.join(DOC, "COULEURS.md"), "w", encoding="utf-8", newline="\n").write("\n".join(o))


if __name__ == "__main__":
    T = assembler()
    with open(os.path.join(DOC, "palettes_couteaux.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write("[\n" + ",\n".join(json.dumps(e, ensure_ascii=False) for e in T) + "\n]\n")
    tableau(T)
    controler(T)
    print(len(T), "couleurs ;", len(ALERTES), "alerte(s)")
