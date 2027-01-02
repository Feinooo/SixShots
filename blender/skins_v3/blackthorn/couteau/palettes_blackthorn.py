# -*- coding: utf-8 -*-
"""
BLACKTHORN : les 4 couleurs à 10 Robux, pour le couteau ET le Sheriff assorti. « peinture » = ce que la palette change (le reste : BASE de
matieres_blackthorn.py) ; le reste = la fiche du jeu (mêmes champs que blender/skins_v2/switchback/couteau/couleurs/palettes.json).
  python.exe -I -B palettes_blackthorn.py     -> couleurs/palettes.json (après « peindre_blackthorn.py couleurs »)
L'acier reste de l'acier : aucune lame colorée, sauf la trempe violette et bleue de Night Patrol, qui est une vraie couleur de revenu.
"""
import json, os
ICI = os.path.dirname(os.path.abspath(__file__))
REL = "blender/skins_v3/blackthorn/couteau/couleurs/"
COULEURS = {
    "Sandstorm": dict(
        metal=False, court="Sandstorm", idee="Celui qui a traversé le désert : sable, poussière et acier poncé par le vent.",
        matiere="Micarta sable à grain de toile, lame grise grenaillée, biseau d'acier clair ; garde et pommeau brun noir", lueur="Aucune",
        pastille=(196, 164, 118), corps=(118, 117, 113), crosse=(196, 164, 118), detail=(168, 168, 166), accent=(222, 190, 140),
        effets=dict(principal=(214, 180, 128), clair=(238, 222, 190), sombre=(104, 84, 58), second=(150, 150, 146)),
        peinture=dict(micarta=(188, 157, 113), micarta_creux=(118, 92, 62), micarta_arete=(224, 198, 154), micarta_fil=(208, 180, 136),
                      lame="grenaillee", brosse=0.15, plat=(101, 98, 91), plat_clair=(122, 118, 110), plat_sombre=(80, 77, 71), eclat=(178, 177, 172), marque=(164, 160, 150),
                      dent=(140, 139, 134), dent_pic=(190, 188, 182), gorge_sombre=(62, 60, 56), tranche=(122, 120, 115),
                      noir=(66, 60, 54), noir_arete=(146, 136, 122), noir_creux=(32, 28, 24), soie=(104, 101, 95), soie_arete=(160, 155, 146), boulon=(74, 68, 62), boulon_arete=(164, 154, 138))),
    "Redwood": dict(
        metal=False, court="Redwood", idee="Le couteau du grand-père : bois rouge verni, boulons de laiton, lame satinée.",
        matiere="Bois rouge sombre verni à longues veines, boulons de laiton ; lame d'acier satiné clair", lueur="Aucune",
        pastille=(128, 48, 32), corps=(146, 146, 148), crosse=(112, 44, 30), detail=(206, 166, 96), accent=(216, 116, 74),
        effets=dict(principal=(206, 104, 62), clair=(236, 206, 170), sombre=(84, 30, 20), second=(206, 166, 96)),
        peinture=dict(manche="bois", micarta=(104, 41, 29), bois_clair=(142, 64, 43), bois_sombre=(56, 21, 17), micarta_creux=(48, 18, 14), micarta_arete=(166, 86, 60),
                      brosse=0.75, plat=(146, 143, 139), plat_clair=(168, 165, 160), plat_sombre=(122, 119, 115), eclat=(206, 206, 210), marque=(78, 77, 80),
                      biseau_haut=(108, 107, 110), dent=(158, 158, 161), dent_pic=(206, 206, 209), gorge_sombre=(82, 81, 84), tranche=(140, 140, 143), contre=(204, 205, 208),
                      boulon=(200, 158, 86), boulon_arete=(236, 206, 142), boulon_creux=(66, 44, 22), noir_arete=(134, 130, 128))),
    "Snowblind": dict(
        metal=True, court="Snowblind", idee="Blanc sur blanc : on ne le voit pas venir, on voit juste l'éclair du fil.",
        matiere="Micarta blanc os à grain de toile, lame polie, boulons d'acier bleui ; garde et pommeau noirs", lueur="Aucune",
        pastille=(222, 218, 206), corps=(150, 154, 162), crosse=(222, 218, 206), detail=(78, 112, 164), accent=(132, 172, 224),
        effets=dict(principal=(168, 198, 232), clair=(236, 240, 244), sombre=(66, 78, 98), second=(92, 130, 186)),
        peinture=dict(micarta=(208, 204, 192), micarta_creux=(132, 130, 124), micarta_arete=(236, 233, 224), micarta_fil=(222, 219, 209),
                      brosse=0.25, plat=(160, 166, 177), plat_clair=(182, 188, 198), plat_sombre=(136, 142, 153), eclat=(214, 218, 224), metal_plat=0.66, marque=(70, 78, 94),
                      biseau_haut=(116, 124, 138), biseau=(184, 190, 201), biseau_bas=(198, 203, 211), metal_biseau=0.60, dent=(164, 169, 178), dent_pic=(212, 216, 222), gorge_sombre=(84, 90, 102),
                      tranche=(146, 150, 158), contre=(208, 212, 220), plongee=(168, 173, 182), noir=(52, 56, 64), noir_arete=(132, 140, 154), soie=(110, 114, 122), soie_arete=(170, 175, 184),
                      boulon=(70, 102, 154), boulon_arete=(150, 182, 224), boulon_creux=(22, 30, 46), metal_boulon=0.75)),
    "NightPatrol": dict(
        metal=False, court="Night Patrol", idee="L'acier sorti de la trempe : violet, bleu, puis plus rien.",
        matiere="Micarta bleu nuit à grain de toile ; lame noire trempée, reflets violets et bleus le long du biseau", lueur="Aucune",
        pastille=(44, 60, 104), corps=(70, 62, 104), crosse=(34, 48, 82), detail=(122, 84, 170), accent=(112, 132, 224),
        effets=dict(principal=(112, 108, 214), clair=(196, 204, 240), sombre=(28, 34, 64), second=(142, 84, 184)),
        peinture=dict(micarta=(38, 50, 80), micarta_creux=(18, 25, 43), micarta_arete=(96, 112, 150), micarta_fil=(54, 68, 102),
                      lame="trempe", plat=(70, 70, 78), teintes=((150, 104, 160), (116, 76, 142), (86, 68, 146), (62, 76, 150), (58, 84, 138), (66, 72, 90)),
                      noir=(46, 49, 60), noir_arete=(112, 120, 146), noir_creux=(22, 23, 30), soie=(74, 78, 94), soie_arete=(134, 142, 166), boulon=(70, 76, 96), boulon_arete=(146, 156, 188), marque=(150, 148, 178))),
}


def fiches():
    L = []
    for n, c in COULEURS.items():
        t = {"couleur": REL + "K_Blackthorn_%s_Couleur.png" % n}
        if c["metal"]:
            t["metal"] = REL + "K_Blackthorn_%s_Metal.png" % n
        e = {"id": "Blackthorn_" + n, "base": "Blackthorn", "nom": "Blackthorn " + c["court"], "court": c["court"], "idee": c["idee"], "matiere": c["matiere"], "lueur": c["lueur"]}
        e.update({k: list(c[k]) for k in ("pastille", "corps", "crosse", "detail", "accent")})
        e["effets"] = {k: list(v) for k, v in c["effets"].items()}
        e.update(textures=dict(t), unis={}, couteau={"textures": dict(t), "unis": {}})
        L.append(e)
    return L


if __name__ == "__main__":
    f = os.path.join(ICI, "couleurs", "palettes.json")
    open(f, "w", encoding="utf-8", newline="\n").write("[\n" + ",\n".join(json.dumps(e, ensure_ascii=False) for e in fiches()) + "\n]\n")
    print(f)
