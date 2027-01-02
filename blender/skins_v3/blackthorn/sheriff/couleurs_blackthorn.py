# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BLACKTHORN : LES 4 COULEURS (Sandstorm, Redwood, Snowblind, NightPatrol). Python seul :
  python.exe -I -B couleurs_blackthorn.py [noms...]      -> couleurs/Blackthorn_<Couleur>_Couleur.png (+ _Metal quand elle change ; rugosité, normales et émissif : ceux de la base) et couleurs/palettes.json
  python.exe -I -B couleurs_blackthorn.py fiche          -> palettes.json seul
Les teintes sont CELLES DU COUTEAU (../couteau/palettes_blackthorn.py, qui fait foi), lues telles quelles ; ici, seulement ce que le couteau n'a pas (cartouches) et nos phrases.
"""
import os, sys, json
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import palettes as Pa
K = Pa.lire("palettes_blackthorn.py", "palettes_couteau").COULEURS
NOMS = ("Sandstorm", "Redwood", "Snowblind", "NightPatrol")
PLUS = {                                                            # le laiton des cartouches et du grain de visée, accordé
    "Sandstorm": dict(laiton=(186, 148, 88), laiton_clair=(222, 192, 132)),
    "Redwood": dict(laiton=(200, 158, 86), laiton_clair=(236, 206, 142)),
    "Snowblind": dict(laiton=(190, 192, 196), laiton_clair=(222, 224, 228)),
    "NightPatrol": dict(laiton=(150, 128, 92), laiton_clair=(196, 176, 134)),
}
MATIERES = {
    "Sandstorm": "Plaquettes de micarta sable à grain de toile, canon et barillet gris grenaillés, biseau d'acier clair ; carcasse et pommeau brun noir",
    "Redwood": "Plaquettes de bois rouge sombre verni, boulons et cartouches de laiton ; canon et barillet d'acier satiné clair, carcasse noire",
    "Snowblind": "Plaquettes de micarta blanc os, canon et barillet polis, boulons d'acier bleui, cartouches nickelées ; carcasse noire",
    "NightPatrol": "Plaquettes de micarta bleu nuit ; canon noir trempé, reflets violets et bleus le long du biseau, carcasse bleu noir",
}
CHAMPS = ("idee", "lueur", "pastille", "corps", "crosse", "detail", "accent", "effets")


def peinture(nom):
    return {**K[nom]["peinture"], **PLUS[nom]}


def palettes_json():
    """la fiche du jeu : mêmes idées, pastilles et effets que le couteau, nos matières et nos fichiers"""
    L = []
    d = "blender/skins_v3/blackthorn/sheriff/couleurs/"
    for n in NOMS:
        t = {k: d + "Blackthorn_%s_%s.png" % (n, s) for k, s in (("couleur", "Couleur"), ("metal", "Metal")) if os.path.exists(os.path.join(ICI, "couleurs", "Blackthorn_%s_%s.png" % (n, s)))}
        e = {"id": "Blackthorn_" + n, "base": "Blackthorn", "nom": "Blackthorn " + K[n]["court"], "court": K[n]["court"]}
        for k in CHAMPS:
            v = K[n][k]
            e[k] = {x: list(y) for x, y in v.items()} if isinstance(v, dict) else list(v) if isinstance(v, (list, tuple)) else v
        e["idee"] = e["idee"].replace("Le couteau du grand-père", "Le revolver du grand-père")
        e.update(matiere=MATIERES[n], textures=t, unis={}, icone=d + "Blackthorn_%s_Icone.png" % n)
        L.append(e)
    json.dump(L, open(os.path.join(ICI, "couleurs", "palettes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    os.makedirs(os.path.join(ICI, "couleurs"), exist_ok=True)
    if "fiche" not in sys.argv:
        import peindre_blackthorn as Pe
        for n in (sys.argv[1:] or NOMS):
            Pe.peindre(Pa.palette(n), os.path.join(ICI, "couleurs"), "Blackthorn_" + n, ("Couleur", "Metal") if K[n]["metal"] else ("Couleur",))
    palettes_json()
