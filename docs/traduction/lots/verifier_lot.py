# -*- coding: utf-8 -*-
"""Contrôle un lot de traductions (réutilisable).

  python -I verifier_lot.py lot.txt lot.json [--remplacer "CLE" ...] [--dicos DOSSIER]

- lot.txt : une ligne = clé anglaise ||| où on la voit ||| longueur conseillée ; « # » = commentaire.
- lot.json : { "de": { "clé": "traduction", ... }, ..., "zh-tw": {...} }.
- --remplacer "CLE" : la clé existe déjà dans les dictionnaires et on change SA traduction exprès
  (sinon c'est un conflit). Option répétable.
- --dicos : dossier des dictionnaires (défaut : src/ReplicatedStorage/Traductions). Lu seulement.
Longueur comptée : chaque {n} vaut 3 (comme textes_source.lua), les signes thaïs au-dessus / au-dessous ne comptent pas.
Code de sortie : 1 s'il y a au moins une ERREUR, 0 sinon (les avertissements ne bloquent pas).
"""
import argparse, collections, io, json, os, re, sys, unicodedata

sys.stdout.reconfigure(encoding="utf-8")

LANGUES = "de es fr id it ja ko pl pt ru th tr vi zh-cn zh-tw".split()
NON_LATINES = {
    "ja": r"[\u3040-\u30ff\u4e00-\u9fff]", "ko": r"[\uac00-\ud7a3]", "ru": r"[\u0400-\u04ff]",
    "th": r"[\u0e00-\u0e7f]", "zh-cn": r"[\u4e00-\u9fff]", "zh-tw": r"[\u4e00-\u9fff]",
}
LATIN_PERMIS = {"vip", "xp", "robux", "roblox", "six", "shots", "x"}
# noms à recopier tels quels (majuscules ou non)
NOMS = ["[VIP]", "Robux", "Roblox", "Six Shots"]
# mots anglais qui, dans une traduction, trahissent un oubli (aucune des 15 langues ne les emploie)
MOTS_ANGLAIS = set("the you your yours and with until forever every from this when ends already does never "
                   "luck coins golden title wear take later buy friend friends crate crates gift first sold traded finished waiting".split())
# termes déjà traduits : la traduction d'une clé qui contient le terme devrait contenir la même traduction
TERMES = ["2X LUCK", "2X COINS", "SHOP", "OUTLAW CRATE", "CRATES", "Battle Pass"]
PH = re.compile(r"\{#?\d+\}")
ENTREE = re.compile(r'^\s*\["((?:[^"\\]|\\.)*)"\]\s*=\s*"((?:[^"\\]|\\.)*)"\s*,?', re.M)


def desechapper(s):
    return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t"}.get(m.group(1), m.group(1)), s)


def lire_lot(chemin):
    lot = []
    for n, ligne in enumerate(open(chemin, encoding="utf-8-sig"), 1):
        if ligne.startswith("#") or not ligne.strip():
            continue
        champs = [c.strip() for c in ligne.split("|||")]
        if len(champs) != 3 or not champs[2].isdigit():
            sys.exit("Ligne %d du lot illisible : %r" % (n, ligne))
        lot.append((champs[0], champs[1], int(champs[2])))
    return lot


def lire_dico(dossier, langue):
    t = open(os.path.join(dossier, langue + ".lua"), encoding="utf-8-sig").read().split("bots = {")[0]
    return {desechapper(k): desechapper(v) for k, v in ENTREE.findall(t)}


def sans_doublons(paires):
    d = {}
    for k, v in paires:
        if k in d:
            sys.exit("Clé en double dans le JSON : %r" % k)
        d[k] = v
    return d


def longueur(s):
    s = PH.sub("xxx", s)
    return sum(1 for c in s if unicodedata.category(c) != "Mn")


def largeur(s):  # écrans : un idéogramme prend environ deux lettres
    s = PH.sub("xxx", s)
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s if unicodedata.category(c) != "Mn")


def mots(s):
    return [m.lower() for m in re.findall(r"[^\W\d_]+", PH.sub(" ", s))]


def modele(cle):
    """Même règle que ReplicatedStorage.Traduction : (motif, poids) ou None si la clé n'est pas un modèle."""
    if not PH.search(cle):
        return None
    fixe = PH.sub("", cle)
    if not re.search(r"[A-Za-z]", fixe):
        return None
    motif = ""
    for bout in re.split(r"(\{#?\d+\})", cle):
        if re.fullmatch(r"\{#\d+\}", bout):
            motif += r"([0-9.,]+)"
        elif re.fullmatch(r"\{\d+\}", bout):
            motif += r"(.*?)"
        else:
            motif += re.escape(bout)
    return re.compile("^" + motif + "$", re.S), len(fixe)


def exemple(cle):
    return re.sub(r"\{(\d+)\}", r"Zz\1", re.sub(r"\{#\d+\}", "7", cle))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lot")
    ap.add_argument("json")
    ap.add_argument("--remplacer", action="append", default=[])
    ap.add_argument("--dicos", default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                    "..", "..", "..", "src", "ReplicatedStorage", "Traductions"))
    a = ap.parse_args()

    lot = lire_lot(a.lot)
    cles = [c for c, _, _ in lot]
    trad = json.load(io.open(a.json, encoding="utf-8"), object_pairs_hook=sans_doublons)
    dicos = {l: lire_dico(a.dicos, l) for l in LANGUES}

    erreurs, avert, longs, larges, remplacements, deja = [], [], [], [], [], collections.Counter()

    if len(set(cles)) != len(cles):
        erreurs.append("Le lot contient des clés en double.")
    for l in LANGUES:
        if l not in trad:
            erreurs.append("[%s] langue absente du JSON" % l)
    for l in trad:
        if l not in LANGUES:
            erreurs.append("[%s] langue inconnue dans le JSON" % l)

    for l in LANGUES:
        d = trad.get(l)
        if d is None:
            continue
        for k in cles:
            if k not in d:
                erreurs.append("[%s] clé absente : %s" % (l, k))
        for k in d:
            if k not in cles:
                erreurs.append("[%s] clé en trop : %s" % (l, k))
        if [k for k in d if k in cles] != [k for k in cles if k in d]:
            avert.append("[%s] les clés ne sont pas dans l'ordre du lot" % l)

        # mots anglais que cette langue garde déjà dans son dictionnaire (ex. id : SEASON, match, lobby)
        gardes = set(LATIN_PERMIS)
        for k, v in dicos[l].items():
            gardes |= set(mots(k)) & set(mots(v))

        for k, ou, maxi in lot:
            if k not in d:
                continue
            v = d[k]
            ici = "[%s] %s => %s" % (l, k, v)
            if not isinstance(v, str) or not v.strip():
                erreurs.append("[%s] traduction vide : %s" % (l, k))
                continue
            # parties variables, noms à garder, VIP, chiffres
            if collections.Counter(PH.findall(k)) != collections.Counter(PH.findall(v)):
                erreurs.append("parties {..} différentes : " + ici)
            if "{" in PH.sub("", v) or "}" in PH.sub("", v):
                erreurs.append("accolade en trop : " + ici)
            for fixe in NOMS:
                if k.lower().count(fixe.lower()) != v.lower().count(fixe.lower()):
                    erreurs.append("%s pas conservé : %s" % (fixe, ici))
            if "VIP" in k and "VIP" not in v:
                erreurs.append("VIP perdu : " + ici)
            manque = collections.Counter(re.findall(r"\d", PH.sub("", k))) - collections.Counter(re.findall(r"\d", PH.sub("", v)))
            if manque:
                erreurs.append("chiffre(s) %s perdu(s) : %s" % ("".join(manque.elements()), ici))
            # restée en anglais ?
            if v.lower() == k.lower() and not set(mots(k)) <= gardes:
                erreurs.append("restée en anglais : " + ici)
            reste = sorted(set(mots(v)) & MOTS_ANGLAIS)
            if reste:
                erreurs.append("mot(s) anglais %s : %s" % (reste, ici))
            if l in NON_LATINES:
                if not re.search(NON_LATINES[l], v):
                    erreurs.append("aucune lettre de la langue : " + ici)
                latins = sorted(set(m for m in re.findall(r"[A-Za-z]+", PH.sub(" ", v))
                                    if len(m) > 1 and m.lower() not in gardes))
                if latins:
                    avert.append("mot(s) en lettres latines %s : %s" % (latins, ici))
            # forme
            if "\u2014" in v or "\u2013" in v:
                erreurs.append("tiret long : " + ici)
            if any(ord(c) >= 0x1F000 or unicodedata.category(c) == "So" for c in v):
                erreurs.append("emoji ou symbole : " + ici)
            if v != v.strip():
                erreurs.append("espace au début ou à la fin : " + ici)
            if '"' in v or "\\" in v or "\n" in v:
                avert.append("à échapper dans le .lua : " + ici)
            # longueur
            if longueur(v) > maxi:
                longs.append("[%s] %d > %d : %s => %s" % (l, longueur(v), maxi, k, v))
            elif largeur(v) > maxi:
                larges.append("[%s] %d > %d : %s => %s" % (l, largeur(v), maxi, k, v))
            # mêmes mots que le dictionnaire
            for terme in TERMES:
                if re.search(r"(?<![A-Za-z])" + terme + r"(?![A-Za-z])", k) and k != terme:
                    connu = dicos[l].get(terme)
                    if connu and connu.lower() not in v.lower():
                        avert.append("« %s » est « %s » dans le dictionnaire : %s" % (terme, connu, ici))
            # conflit avec une clé déjà présente
            if k in dicos[l]:
                ancien = dicos[l][k]
                if ancien == v:
                    deja[k] += 1
                elif k in a.remplacer:
                    remplacements.append("[%s] %s : « %s » -> « %s »" % (l, k, ancien, v))
                else:
                    erreurs.append("CONFLIT, clé déjà dans %s.lua avec « %s » : %s" % (l, ancien, ici))

        # conflits entre modèles : un ancien modèle qui prendrait un texte du lot, ou l'inverse
        anciens = [(k, modele(k)) for k in dicos[l] if k not in cles and modele(k)]
        nouveaux = [(k, modele(k)) for k in cles if modele(k)]
        for kn, (rn, pn) in nouveaux:
            for ka, (ra, pa) in anciens:
                if pa >= pn and ra.match(exemple(kn)):
                    erreurs.append("[%s] CONFLIT de modèles : « %s » (déjà là) peut prendre « %s »" % (l, ka, kn))
                if pn >= pa and rn.match(exemple(ka)):
                    erreurs.append("[%s] CONFLIT de modèles : « %s » (nouveau) peut prendre « %s »" % (l, kn, ka))

    def bloc(titre, lignes):
        print("\n== %s : %d" % (titre, len(lignes)))
        for x in lignes:
            print("  " + x)

    print("Lot : %d clés, %d langues" % (len(cles), len([l for l in LANGUES if l in trad])))
    bloc("ERREURS", erreurs)
    bloc("Remplacements voulus d'une traduction existante", remplacements)
    bloc("Longueurs conseillées dépassées", longs)
    bloc("Idéogrammes : longueur respectée en caractères, mais large à l'écran", larges)
    bloc("Avertissements à relire", avert)
    if deja:
        print("\nClés déjà dans les dictionnaires avec la même traduction : "
              + ", ".join("%s (%d langues)" % (k, n) for k, n in deja.items()))
    print("\nRÉSULTAT : " + ("ÉCHEC" if erreurs else "OK"))
    sys.exit(1 if erreurs else 0)


if __name__ == "__main__":
    main()
