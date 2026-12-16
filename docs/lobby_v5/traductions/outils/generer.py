# -*- coding: utf-8 -*-
"""Fabrique les NOUVELLES VERSIONS COMPLÈTES des 15 dictionnaires + textes_source.lua dans ../livraison/.
Ne modifie JAMAIS les fichiers d'origine (src/... et docs/traduction/...). Relançable à volonté.
Données : tous les outils/donnees_*.py (NOUVEAUX + RETIREES). Lancer : python -I generer.py"""
import sys, os, re, glob, importlib.util

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from lualib import *

LIVRAISON = os.path.normpath(os.path.join(ICI, "..", "livraison"))
os.makedirs(LIVRAISON, exist_ok=True)

def code_langue(c):  # zh_cn -> zh-cn
    return c.replace("_", "-")

def charger():
    nouveaux, retirees, ordre, titres = [], [], [], {}
    for f in sorted(glob.glob(os.path.join(ICI, "donnees_*.py"))):
        spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        nouveaux += getattr(m, "NOUVEAUX", [])
        retirees += getattr(m, "RETIREES", [])
        for g in getattr(m, "ORDRE_GROUPES", []):
            if g not in ordre: ordre.append(g)
        titres.update(getattr(m, "TITRES_GROUPES", {}))
    for n in nouveaux:
        if n["rubrique"] not in ordre: ordre.append(n["rubrique"])
    return nouveaux, retirees, ordre, titres

MARQUEUR = re.compile(r"\{#?\d+\}")

def verifier_donnees(nouveaux):
    err = []
    vus = set()
    for n in nouveaux:
        t = n["t"]
        if t in vus: err.append("clé en double dans les données : " + t)
        vus.add(t)
        tr = {code_langue(k): v for k, v in n["tr"].items()}
        manque = [c for c in LANGS if c not in tr]
        en_trop = [c for c in tr if c not in LANGS]
        if manque or en_trop: err.append("%s : langues manquantes %s, en trop %s" % (t[:40], manque, en_trop))
        marq = sorted(MARQUEUR.findall(t))
        for c, v in tr.items():
            if sorted(MARQUEUR.findall(v)) != marq:
                err.append("%s [%s] : marqueurs %s != %s" % (t[:40], c, MARQUEUR.findall(v), marq))
            if not v.strip(): err.append("%s [%s] : vide" % (t[:40], c))
            if "\n" in v and "\n" not in t: err.append("%s [%s] : retour à la ligne en trop" % (t[:40], c))
    return err

def entete_section(ordre, titres, nouveaux):
    return ["\t\t---------------------------------------------------------------------------",
            "\t\t-- LOBBY v4 (2026-12-12) : portail PLAY fermé hors match, PREVIEW, ouverture des caisses, accroches du ménage, outils de test du panneau admin, vitrine des armes",
            "\t\t---------------------------------------------------------------------------"]

def bloc_dico(code, nouveaux, ordre, titres):
    lignes = entete_section(ordre, titres, nouveaux)
    for g in ordre:
        liste = [n for n in nouveaux if n["rubrique"] == g]
        if not liste: continue
        lignes.append("\t\t-- " + titres.get(g, g))
        for n in liste:
            v = {code_langue(k): x for k, x in n["tr"].items()}[code]
            lignes.append('\t\t["%s"] = "%s",' % (esc(n["t"]), esc(v)))
    return lignes

def fabriquer_dico(code, nouveaux, retirees, ordre, titres):
    chemin = os.path.join(DICO, code + ".lua")
    texte = lire(chemin)
    lignes = texte.split("\n")
    a_retirer = {k for k, _ in retirees}
    trouvees = {}
    sortie = []
    for l in lignes:
        m = LIGNE.match(l)
        if m:
            k = m.group(2) if m.group(2) is not None else m.group(3)
            k = unesc(k)
            if k in a_retirer:
                trouvees[k] = trouvees.get(k, 0) + 1
                continue
        sortie.append(l)
    for k in a_retirer:
        if trouvees.get(k, 0) != 1:
            raise SystemExit("%s : clé à retirer trouvée %d fois : %s" % (code, trouvees.get(k, 0), k))
    # déjà présentes ?
    existantes = {k for k, v, n in entrees_dico(texte)}
    for n in nouveaux:
        if n["t"] in existantes and n["t"] not in a_retirer:
            raise SystemExit("%s : la clé existe déjà : %s" % (code, n["t"]))
    # point d'insertion : juste avant « \t}, » qui précède « \tbots = {»
    idx = None
    for i, l in enumerate(sortie):
        if l == "\tbots = {":
            idx = i - 1
            break
    if idx is None or sortie[idx] != "\t},":
        raise SystemExit("%s : fin de la table textes introuvable" % code)
    sortie[idx:idx] = bloc_dico(code, nouveaux, ordre, titres)
    ecrire(os.path.join(LIVRAISON, code + ".lua"), "\n".join(sortie))

SRC_T = re.compile(r'^\t\{\s*t\s*=\s*' + STR)

def fabriquer_source(nouveaux, retirees, ordre, titres):
    texte = lire(SRC)
    lignes = texte.split("\n")
    a_retirer = {k for k, _ in retirees}
    trouvees = {}
    sortie = []
    for l in lignes:
        m = SRC_T.match(l)
        if m:
            k = unesc(m.group(1) if m.group(1) is not None else m.group(2))
            if k in a_retirer:
                trouvees[k] = trouvees.get(k, 0) + 1
                continue
        sortie.append(l)
    for k in a_retirer:
        if trouvees.get(k, 0) != 1:
            raise SystemExit("textes_source : clé à retirer trouvée %d fois : %s" % (trouvees.get(k, 0), k))
    # petites mises à jour des champs « ou » / « note » devenus faux (code supprimé) : voir MAJ_SOURCE
    for ancien, nouveau in MAJ_SOURCE:
        n = sum(1 for l in sortie if ancien in l)
        if n != 1:
            raise SystemExit("MAJ_SOURCE : « %s » trouvé %d fois" % (ancien[:60], n))
        sortie = [l.replace(ancien, nouveau) if ancien in l else l for l in sortie]
    # entête : une ligne de plus avant « ]] »
    for i, l in enumerate(sortie):
        if l == "]]":
            sortie.insert(i, "\t- (2026-12-12, LOBBY v4) section « LOBBY v4 » en bas : textes ajoutés (portail, ouverture, accroches, TEST TOOLS du panneau admin, vitrine) ; retirés : ancien texte admin jaune, couteaux assortis, caisse STARTER dans les listes de skins.")
            break
    # fin : le dernier « } » de la table
    idx = max(i for i, l in enumerate(sortie) if l == "}")
    bloc = ["\t---------------------------------------------------------------------------",
            "\t-- LOBBY v4 (2026-12-12) : portail PLAY fermé hors match, PREVIEW, ouverture des caisses, accroches du ménage, outils de test du panneau admin, vitrine des armes",
            "\t---------------------------------------------------------------------------"]
    for g in ordre:
        liste = [n for n in nouveaux if n["rubrique"] == g]
        if not liste: continue
        bloc.append("\t-- " + titres.get(g, g))
        for n in liste:
            champs = 't = "%s", ou = "%s", max = %d' % (esc(n["t"]), esc(n["ou"]), n["max"])
            if n.get("riche"): champs += ", riche = true"
            if n.get("note"): champs += ', note = "%s"' % esc(n["note"])
            bloc.append("\t{ %s }," % champs)
    sortie[idx:idx] = bloc
    ecrire(os.path.join(LIVRAISON, "textes_source.lua"), "\n".join(sortie))

# champs « ou » / « note » des entrées GARDÉES dont le code d'origine a disparu (ancien texte admin jaune d'ArenaJeu)
MAJ_SOURCE = [
    ('{ t = "PAUSED", ou = "ArenaMenu:1594 titre du menu pause ; ArenaJeu:66 état des bots dans le texte admin (« F5 BOTS {1} »)"',
     '{ t = "PAUSED", ou = "ArenaMenu:1594 titre du menu pause ; ClientLobby/Admin:598 état des bots du panneau admin"'),
    ('{ t = "ACTIVE", ou = "ArenaJeu:66 texte admin (bots actifs)"',
     '{ t = "ACTIVE", ou = "ClientLobby/Admin:598 état des bots du panneau admin (bots actifs)"'),
    ('{ t = "ON", ou = "ArenaJeu:67-68 texte admin"',
     '{ t = "ON", ou = "ClientLobby/Admin:436,544,548,564 valeurs du panneau admin ; sert aussi de {1} dans « BULLET DEBUG: {1} », « SLOW BULLETS: {1} » et « DEBUG {1}  -  SLOW {2} »"'),
    ('{ t = "OFF", ou = "ArenaJeu:67-68 texte admin"',
     '{ t = "OFF", ou = "ClientLobby/Admin:436,544,548,564 valeurs du panneau admin ; sert aussi de {1} dans « BULLET DEBUG: {1} », « SLOW BULLETS: {1} » et « DEBUG {1}  -  SLOW {2} »"'),
    ('note = "admin (mannequin F3)" }', 'note = "admin (bouton DUMMY du panneau admin, ancienne touche F3)" }'),
    ('note = "admin (mannequin Maj+F3)" }', 'note = "admin (bouton SHIELDED DUMMY du panneau admin, ancienne touche Maj+F3)" }'),
    ('{ t = "DUMMY", ou = "ArenaServer:5200 (nom du modèle) -> ArenaJeu:5485 nom du joueur regardé en spectateur"',
     '{ t = "DUMMY", ou = "ArenaServer:5200 (nom du modèle) -> ArenaJeu:5485 nom du joueur regardé en spectateur ; ClientLobby/Admin:995 bouton de TEST TOOLS"'),
]

if __name__ == "__main__":
    nouveaux, retirees, ordre, titres = charger()
    err = verifier_donnees(nouveaux)
    if err:
        print("\n".join(err)); raise SystemExit("données invalides")
    for code in LANGS:
        fabriquer_dico(code, nouveaux, retirees, ordre, titres)
    fabriquer_source(nouveaux, retirees, ordre, titres)
    print("OK : %d clés ajoutées, %d retirées -> %s" % (len(nouveaux), len(retirees), LIVRAISON))
