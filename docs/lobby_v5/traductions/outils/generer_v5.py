# -*- coding: utf-8 -*-
"""LOBBY v5 (2026-12-18) : ajoute les clés des donnees_v5_*.py aux 15 dictionnaires et à textes_source.lua.
Usage :  python -I generer_v5.py            -> écrit les nouvelles versions dans ../livraison/ (rien dans src/)
         python -I generer_v5.py --appliquer -> idem puis copie vers src/ReplicatedStorage/Traductions/ et docs/traduction/
Les originaux sont sauvés une fois dans ../livraison/avant_v5/ (jamais écrasés). Refuse de tourner si une clé existe déjà
(donc pas relançable deux fois sur les fichiers déjà modifiés : relancer depuis avant_v5/ au besoin : --depuis-avant)."""
import sys, os, re, glob, shutil, importlib.util

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from lualib import *
from balayage import chaines

LIVRAISON = os.path.normpath(os.path.join(ICI, "..", "livraison"))
AVANT = os.path.join(LIVRAISON, "avant_v5")
os.makedirs(LIVRAISON, exist_ok=True)
DATE = "2026-12-18"
ENTETE = "LOBBY v5 (%s) : luck, VIP, couleurs à 10 R$, FEATURED, podium, marque WINTER 2026, ouverture des caisses, choix du Sheriff de départ" % DATE

def code_langue(c):  # zh_cn -> zh-cn
    return c.replace("_", "-")

def charger():
    nouveaux, ordre, titres = [], [], {}
    for f in sorted(glob.glob(os.path.join(ICI, "donnees_*.py"))):
        spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        nouveaux += getattr(m, "NOUVEAUX", [])
        for g in getattr(m, "ORDRE_GROUPES", []):
            if g not in ordre: ordre.append(g)
        titres.update(getattr(m, "TITRES_GROUPES", {}))
    for n in nouveaux:
        if n["rubrique"] not in ordre: ordre.append(n["rubrique"])
    return nouveaux, ordre, titres

MARQUEUR = re.compile(r"\{#?\d+\}")

def langues_de(n):
    sauf = {code_langue(c) for c in n.get("sauf", [])}
    return [c for c in LANGS if c not in sauf]

def verifier_donnees(nouveaux):
    err, vus = [], set()
    for n in nouveaux:
        t = n["t"]
        if t in vus: err.append("clé en double dans les données : " + t)
        vus.add(t)
        tr = {code_langue(k): v for k, v in n["tr"].items()}
        attendues = langues_de(n)
        manque = [c for c in attendues if c not in tr]
        en_trop = [c for c in tr if c not in attendues]
        if manque or en_trop: err.append("%s : langues manquantes %s, en trop %s" % (t[:40], manque, en_trop))
        marq = sorted(MARQUEUR.findall(t))
        for c, v in tr.items():
            if sorted(MARQUEUR.findall(v)) != marq:
                err.append("%s [%s] : marqueurs %s != %s" % (t[:40], c, MARQUEUR.findall(v), marq))
            if not v.strip(): err.append("%s [%s] : vide" % (t[:40], c))
            if "\n" in v and "\n" not in t: err.append("%s [%s] : retour à la ligne en trop" % (t[:40], c))
            if '"' in v and False: err.append("%s [%s] : guillemet" % (t[:40], c))
    return err

def bloc_dico(code, nouveaux, ordre, titres):
    lignes = []
    for g in ordre:
        liste = [n for n in nouveaux if n["rubrique"] == g and code in langues_de(n)]
        if not liste: continue
        lignes.append("\t\t-- " + titres.get(g, g))
        for n in liste:
            v = {code_langue(k): x for k, x in n["tr"].items()}[code]
            lignes.append('\t\t["%s"] = "%s",' % (esc(n["t"]), esc(v)))
    if not lignes: return []
    return ["\t\t---------------------------------------------------------------------------",
            "\t\t-- " + ENTETE,
            "\t\t---------------------------------------------------------------------------"] + lignes

def retirer_doublons(lignes, code):
    """Retire les clés répétées à l'identique (garde la 1re) ; une clé répétée avec une AUTRE valeur = erreur."""
    vues, sortie, retirees = {}, [], []
    for l in lignes:
        m = LIGNE.match(l)
        if m:
            k = unesc(m.group(2) if m.group(2) is not None else m.group(3))
            v = unesc(m.group(4) if m.group(4) is not None else m.group(5))
            if k in vues:
                if vues[k] != v: raise SystemExit("%s : clé en double avec deux valeurs différentes : %s" % (code, k))
                retirees.append(k); continue
            vues[k] = v
        sortie.append(l)
    return sortie, retirees

def fabriquer_dico(code, nouveaux, ordre, titres, depuis):
    texte = lire(os.path.join(depuis, code + ".lua"))
    lignes, retirees = retirer_doublons(texte.split("\n"), code)
    existantes = {k for k, v, n in entrees_dico("\n".join(lignes))}
    for n in nouveaux:
        if code in langues_de(n) and n["t"] in existantes:
            raise SystemExit("%s : la clé existe déjà : %s" % (code, n["t"]))
    idx = None
    for i, l in enumerate(lignes):
        if l == "\tbots = {":
            idx = i - 1
            break
    if idx is None or lignes[idx] != "\t},":
        raise SystemExit("%s : fin de la table textes introuvable" % code)
    lignes[idx:idx] = bloc_dico(code, nouveaux, ordre, titres)
    ecrire(os.path.join(LIVRAISON, code + ".lua"), "\n".join(lignes))
    return retirees

# ---------------------------------------------------------------------------------------------------- textes_source
SRC_T = re.compile(r'^\t\{\s*t\s*=\s*' + STR)
_cache_lit = None
def litteraux():
    global _cache_lit
    if _cache_lit is None:
        _cache_lit = []
        for f in glob.glob(RACINE + r"\src\**\*.lua", recursive=True):
            if "\\Traductions\\" in f or f.endswith("AdminLobby.lua") or f.endswith("Admin.lua"): continue
            nom = os.path.relpath(f, RACINE + r"\src").replace("\\", "/")
            nom = re.sub(r"^(StarterPlayerScripts|ServerScriptService|ReplicatedStorage|ReplicatedFirst)/", "", nom)
            nom = re.sub(r"\.(client|server)\.lua$|\.lua$", "", nom)
            for ligne, txt, a, b in chaines(lire(f)):
                _cache_lit.append((nom, ligne, txt.strip()))
    return _cache_lit

def refs(t):
    """fichier:ligne des littéraux du code qui sont (ou contiennent) le texte ou son plus long morceau fixe"""
    parts = [p.strip() for p in MARQUEUR.split(t)]
    parts = [p for p in parts if len(re.findall(r"[A-Za-z]", p)) >= 3]
    if not parts: return []
    part = max(parts, key=len)
    res = []
    for nom, ligne, txt in litteraux():
        if txt == part or (len(part) >= 8 and part in txt):
            r = "%s:%d" % (os.path.basename(nom), ligne)
            if r not in res: res.append(r)
    return res[:4]

def fabriquer_source(nouveaux, ordre, titres, depuis_source):
    texte = lire(depuis_source)
    lignes = texte.split("\n")
    existantes = set()
    for l in lignes:
        m = SRC_T.match(l)
        if m: existantes.add(unesc(m.group(1) if m.group(1) is not None else m.group(2)))
    deja = [n["t"] for n in nouveaux if n["t"] in existantes]
    if deja: raise SystemExit("textes_source : déjà présentes : %s" % deja[:5])
    for i, l in enumerate(lignes):
        if l == "]]":
            lignes.insert(i, "\t- (%s, LOBBY v5) section « LOBBY v5 » en bas : luck, VIP, couleurs à 10 R$, FEATURED, podium, WINTER 2026, ouverture des caisses, choix du Sheriff de départ." % DATE)
            break
    idx = max(i for i, l in enumerate(lignes) if l == "}")
    bloc = ["\t---------------------------------------------------------------------------",
            "\t-- " + ENTETE,
            "\t---------------------------------------------------------------------------"]
    for g in ordre:
        liste = [n for n in nouveaux if n["rubrique"] == g]
        if not liste: continue
        bloc.append("\t-- " + titres.get(g, g))
        for n in liste:
            ou = n["ou"]
            r = refs(n["t"])
            if r: ou += "  [lignes vérifiées le %s : %s]" % (DATE, ", ".join(r))
            champs = 't = "%s", ou = "%s", max = %d' % (esc(n["t"]), esc(ou), n["max"])
            if n.get("riche"): champs += ", riche = true"
            note = n.get("note")
            if n.get("sauf"): note = (note + " ; " if note else "") + "déjà dans fr.lua depuis le 2026-12-16 (commit 12d1762)"
            if note: champs += ', note = "%s"' % esc(note)
            bloc.append("\t{ %s }," % champs)
    lignes[idx:idx] = bloc
    ecrire(os.path.join(LIVRAISON, "textes_source.lua"), "\n".join(lignes))

if __name__ == "__main__":
    appliquer = "--appliquer" in sys.argv
    nouveaux, ordre, titres = charger()
    err = verifier_donnees(nouveaux)
    if err:
        print("\n".join(err)); raise SystemExit("données invalides")
    # sauvegarde des originaux (une seule fois)
    os.makedirs(AVANT, exist_ok=True)
    for code in LANGS + ["en"]:
        d = os.path.join(AVANT, code + ".lua")
        if not os.path.exists(d): shutil.copy(os.path.join(DICO, code + ".lua"), d)
    if not os.path.exists(os.path.join(AVANT, "textes_source.lua")): shutil.copy(SRC, os.path.join(AVANT, "textes_source.lua"))
    depuis = AVANT if "--depuis-avant" in sys.argv else DICO
    depuis_source = os.path.join(AVANT, "textes_source.lua") if "--depuis-avant" in sys.argv else SRC
    retirees_tot = {}
    for code in LANGS:
        r = fabriquer_dico(code, nouveaux, ordre, titres, depuis)
        if r: retirees_tot[code] = r
    fabriquer_source(nouveaux, ordre, titres, depuis_source)
    print("OK : %d clés (%d x 15 langues - exclusions) -> %s" % (len(nouveaux), len(nouveaux), LIVRAISON))
    if retirees_tot: print("doublons retirés :", retirees_tot)
    if appliquer:
        for code in LANGS:
            shutil.copy(os.path.join(LIVRAISON, code + ".lua"), os.path.join(DICO, code + ".lua"))
        shutil.copy(os.path.join(LIVRAISON, "textes_source.lua"), SRC)
        print("APPLIQUÉ dans src/ReplicatedStorage/Traductions/ et docs/traduction/textes_source.lua")
