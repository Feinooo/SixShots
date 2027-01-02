# -*- coding: utf-8 -*-
"""SIX SHOTS, sons v3 : lit les moments écrits par les scripts des gestes (docs/skins_v3/gestes/<skin>/<arme>/contacts.json) à la place des tables de secours."""
import json, os

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GESTES_V3 = os.path.join(RACINE, "docs", "skins_v3", "gestes")


def fin_de(liste):
    def der(v):
        return max(map(der, v)) if isinstance(v, (tuple, list)) else v
    ZONES = ("tour", "lent", "roule", "toile", "glisse")
    return max(der(e[1:3]) if e[0] in ZONES else der(e[1]) for e in liste)


def tuples(v):
    return tuple(map(tuples, v)) if isinstance(v, list) else v


def recopier(skin, arme, gestes, durees, connus, queue=.12, traduire=lambda e: e):
    """Remplace dans `gestes` et `durees` ce que contacts.json donne. Une durée trop courte pour laisser s'éteindre le dernier contact est allongée (queue).
    `traduire` : quand deux agents n'ont pas donné le même nom à la même chose."""
    f = os.path.join(GESTES_V3, skin, arme, "contacts.json")
    if not os.path.exists(f):
        return []
    J = json.load(open(f, encoding="utf-8"))
    pris = []
    for nom, liste in J.get("GESTES", {}).items():
        if nom not in gestes:
            continue
        L = [traduire(tuples(e)) for e in liste]
        for e in L:
            assert e[0] in connus, "%s : pièce inconnue %r dans %s" % (nom, e[0], f)
        gestes[nom] = L
        durees[nom] = round(max(J.get("DUREES", {}).get(nom, durees[nom]), fin_de(L) + queue), 3)
        pris.append(nom)
    return pris


def coups(skin):
    """Les coups dans l'air donnés par contacts.json : {fichier: [(geste, instant de lancement)]}, quel que soit l'ordre des clés."""
    f = os.path.join(GESTES_V3, skin, "couteau", "contacts.json")
    R = {}
    if os.path.exists(f):
        for geste, c in json.load(open(f, encoding="utf-8")).get("COUPS", {}).items():
            if "son" in c and "lance" in c:
                R.setdefault(c["son"], []).append((geste, c["lance"]))
            if "puis" in c and "lance_tour" in c:
                R.setdefault(c["puis"], []).append((geste, c["lance_tour"]))
    return R


def tableau(at, X, skin, secours):
    """Le tableau qui sert à brancher : rôle, durée, volume, instant de lancement. `secours` : lancement des sons qui ne sont pas dans contacts.json."""
    C = coups(skin)
    L = ["## Ce qu'il faut brancher", "", "| Fichier | Rôle | Durée | Volume (réglage 0,8 du jeu compté à part) | Lancement |", "|---|---|---|---|---|"]
    for n in X:
        v = at.volume(n, X[n])
        t = " ; ".join("%.3f s de `%s`" % (b, a) for a, b in C[n]) if n in C else secours.get(n, "0,000 s du geste")
        L.append("| `%s.wav` | %s | %.2f s | **%s** | %s |" % (n, at.dits.get(n, ""), at.durees[n], "-" if v is None else ("%.2f" % v), t))
    return L + [""]


def empreinte(m):
    """Ce qui a servi à fabriquer les sons d'un skin (moments, forces, durées) : pour savoir si un contacts.json a vraiment changé depuis."""
    return json.loads(json.dumps({"gestes": m.GESTES, "durees": m.DUREES, "instants": m.INSTANTS}))
