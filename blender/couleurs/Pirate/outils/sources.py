# -*- coding: utf-8 -*-
"""Où sont les 17 skins (lecture seule) : modèle, cartes d'origine, script de fabrication, pièces unies."""
R = "C:/Users/User/Documents/SixShots/blender/"
EPICS = ["Astral", "Obsidian", "Seraph", "Specter", "Plasma", "Kitsune", "Kraken", "Titan", "Nova", "Frostwyrm"]


def _cartes(dossier, prefixe, noms=("Couleur", "Metal", "Rugosite", "Normale")):
    return {k: dossier + prefixe + "_" + n + ".png" for k, n in zip(("couleur", "metal", "rugosite", "normale"), noms)}


SOURCES = {}
for _e in EPICS:
    _d = R + "skins_epic_v2/%s/" % _e
    SOURCES[_e] = dict(fbx=_d + "Sheriff_%s.fbx" % _e, script=_d + "build_%s.py" % _e.lower(), **_cartes(_d, _e))
SOURCES["Gaia"] = dict(fbx=R + "gaia_v3/Sheriff_Gaia_v3_Jeu.fbx", script=None,
                       **_cartes(R + "gaia_v3/textures/", "GaiaV3", ("Color", "Metalness", "Roughness", "Normal")))
SOURCES["WaterGun"] = dict(fbx=R + "watergun/WaterGun_Jeu.fbx", script=None,
                           **_cartes(R + "watergun/textures/", "WG", ("Color", "Metalness", "Roughness", "Normal")))
for _e in ("Requiem", "Dawnlotus", "Reckoning", "Wyrmfire", "Hollyquill"):
    _d = R + "%s/sheriff/" % _e.lower()
    SOURCES[_e] = dict(fbx=_d + "Sheriff_%s.fbx" % _e, script=_d + "build_%s.py" % _e.lower(), **_cartes(_d, _e))
_d = R + "hollyquill/couteau/"
SOURCES["HollyquillCouteau"] = dict(fbx=_d + "Knife_Hollyquill.fbx", script=_d + "build_hollyquill_couteau.py",
                                    **_cartes(_d, "HollyquillKnife"))
_d = R + "moustique/sheriff/"
SOURCES["Mosquito"] = dict(fbx=_d + "Sheriff_Mosquito.fbx", script=_d + "build_mosquito.py", **_cartes(_d, "Mosquito"))
ORDRE = EPICS + ["Gaia", "WaterGun", "Requiem", "Dawnlotus", "Reckoning", "Wyrmfire", "Hollyquill", "Mosquito"]

# Pièces unies (hors atlas) : (préfixe ou nom, couleur en jeu, type). Le premier préfixe qui colle gagne.
UNIS = {
    "Astral": [("*_Lueur", (110, 232, 255), "neon")],
    "Obsidian": [("*_Lueur", (255, 96, 26), "neon")],
    "Seraph": [("*_Lueur", (255, 224, 118), "neon"), ("Corps_Plume_Lueur", (255, 224, 118), "neon")],
    "Specter": [("*_Lueur", (48, 255, 202), "neon")],
    "Plasma": [("*_Lueur", (196, 74, 255), "neon")],
    "Kitsune": [("*_Lueur", (255, 76, 148), "neon")],
    "Kraken": [("*_Lueur", (28, 238, 224), "neon"), ("Corps_Hublot_Vitre", (140, 236, 232), "verre")],
    "Titan": [("*_Lueur", (255, 174, 34), "neon")],
    "Nova": [("*_Lueur", (255, 76, 224), "neon")],
    "Frostwyrm": [("*_Lueur", (92, 208, 255), "neon")],
    "Gaia": [("Neon_", (255, 8, 24), "neon"), ("Barillet_Neon", (255, 8, 24), "neon"), ("Chien_Neon", (255, 8, 24), "neon")],
    "WaterGun": [("Flux_", (24, 196, 255), "neon"), ("Lueur_", (24, 196, 255), "neon"), ("Crete_Splash", (24, 132, 230), "plastique"),
                 ("Ressort", (200, 208, 220), "metal"), ("Reservoir_Verre", (214, 244, 255), "verre"),
                 ("Eclat_Verre", (255, 255, 255), "neon"), ("Eau_", None, "sommets")],
    "Requiem": [("Ame_", (116, 36, 255), "neon"), ("Barillet_Ame", (116, 36, 255), "neon")],
    "Dawnlotus": [("Coeur_", (255, 200, 84), "neon"), ("Goutte", (150, 220, 236), "verre")],
    "Reckoning": [("Iris_", (150, 112, 52), "neon"), ("Lueur_", (150, 112, 52), "neon"), ("Pupille_", (10, 8, 12), "plastique")],
    "Wyrmfire": [("Lave_", (150, 40, 12), "neon"), ("Barillet_Lave", (150, 40, 12), "neon"), ("Yeux", (255, 150, 40), "neon")],
    "Hollyquill": [("Ampoule_1", (255, 54, 54), "neon"), ("Ampoule_4", (255, 54, 54), "neon"), ("Ampoule_2", (60, 230, 110), "neon"),
                   ("Ampoule_5", (60, 230, 110), "neon"), ("Ampoule_3", (255, 196, 70), "neon"), ("Ampoule_6", (255, 196, 70), "neon")],
    "HollyquillCouteau": [],
    # Mosquito : lumières montrées allumées (en jeu : éteintes, allumées ou plein feu), ailes en couleurs de sommet
    "Mosquito": [("Lueur_Thorax", (255, 34, 58), "neon"), ("Lueur_Trompe", (255, 34, 58), "neon"), ("Barillet_Serum", (255, 34, 58), "neon"),
                 ("Facette_", (150, 16, 34), "oeil"), ("Membrane_", (128, 96, 140), "membrane"), ("Nervure_", (150, 74, 84), "nervure")],
}


def uni_de(base, piece):
    for motif, coul, typ in UNIS[base]:
        if (motif.startswith("*") and piece.endswith(motif[1:])) or (not motif.startswith("*") and piece.startswith(motif)):
            return motif, coul, typ
    return None


# ---- ajout local : Pirate
_d = R + "pirate/sheriff/"
SOURCES["Pirate"] = dict(fbx=_d + "Sheriff_Pirate.fbx", script=_d + "build_pirate.py", **_cartes(_d, "Pirate"))
ORDRE.append("Pirate")
_OR, _TU = (255, 176, 52), (38, 214, 190)
UNIS["Pirate"] = [("Lueur_Vitrail_", _OR, "neon"), ("Lueur_Sabord_", _OR, "neon"), ("Barillet_Halo_", _OR, "neon"), ("Lueur_Gravure_", _TU, "neon"), ("Chien_Silex", _TU, "neon")]
