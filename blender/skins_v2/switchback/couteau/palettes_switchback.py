# -*- coding: utf-8 -*-
"""
SWITCHBACK : les 4 couleurs à 10 Robux. « peinture » = ce que la palette change (le reste : BASE de peindre_switchback.py) ; le reste = la fiche du jeu
(mêmes champs que docs/couteaux/couleurs/palettes_couteaux.json).
  python.exe -I -B palettes_switchback.py     -> couleurs/palettes.json (après « peindre_switchback.py couleurs »)
"""
import json, os
ICI = os.path.dirname(os.path.abspath(__file__))
REL = "blender/skins_v2/switchback/couteau/couleurs/"
COULEURS = {
    "Rosewood": dict(
        metal=True, court="Rosewood", idee="Le couteau du collectionneur : deux manches en bois de rose huilé, vissés de laiton.",
        matiere="Bois de rose à longues veines sombres, chanfreins patinés, filets et vis de laiton ; lame d'acier brossé à reflet chaud", lueur="Aucune",
        pastille=(128, 54, 38), corps=(108, 46, 34), crosse=(198, 158, 92), detail=(206, 164, 96), accent=(226, 176, 108),
        effets=dict(principal=(214, 150, 96), clair=(235, 214, 184), sombre=(96, 42, 30), second=(198, 158, 92)),
        peinture=dict(matiere="bois", titane=(108, 46, 32), bois_clair=(158, 80, 52), bois_sombre=(52, 20, 16), arete=(168, 92, 62), creux=(46, 20, 16), sillon=(40, 20, 16), filet=(206, 166, 98),
                      titane_metal=0.0, titane_rug=0.46, vis=(206, 166, 96), vis_clair=(232, 200, 136), vis_creux=(62, 42, 26), laiton=(206, 166, 96), goujon=(206, 166, 96), goujon_arete=(232, 200, 136), goujon_metal=0.95,
                      plat=(156, 151, 146), plat_reflet=(194, 187, 178), biseau=(80, 75, 71), biseau_clair=(144, 137, 130), contre=(218, 212, 203))),
    "Ivory": dict(
        metal=True, court="Ivory", idee="Blanc os et or : la version de vitrine, celle qu'on n'ose pas poser sur une table.",
        matiere="Manches blanc os satinés, rainures bleu ardoise, vis, goujon et rondelles d'or ; lame d'acier clair au biseau bleu ardoise", lueur="Aucune",
        pastille=(224, 214, 194), corps=(222, 214, 196), crosse=(70, 88, 112), detail=(222, 178, 92), accent=(224, 184, 104),
        effets=dict(principal=(226, 200, 142), clair=(235, 228, 210), sombre=(64, 80, 104), second=(120, 144, 176)),
        peinture=dict(titane=(216, 207, 188), arete=(234, 228, 214), creux=(132, 122, 106), sillon=(58, 76, 100), filet=(190, 180, 160), titane_metal=0.0, titane_rug=0.50,
                      vis=(220, 176, 88), vis_clair=(242, 210, 140), vis_creux=(74, 54, 26), laiton=(220, 176, 88), goujon=(220, 176, 88), goujon_arete=(242, 210, 140), goujon_metal=0.95,
                      plat=(160, 163, 168), biseau=(70, 80, 96), biseau_clair=(136, 146, 160))),
    "Blackout": dict(
        metal=False, court="Blackout", idee="Tout est éteint sauf le fil : on ne voit que la ligne de coupe.",
        matiere="Manches noir satiné, lame d'acier noirci, fil et chanfreins polis, goujon rouge sombre", lueur="Aucune",
        pastille=(44, 46, 52), corps=(38, 40, 45), crosse=(150, 26, 32), detail=(198, 202, 208), accent=(196, 40, 44),
        effets=dict(principal=(176, 34, 40), clair=(214, 220, 228), sombre=(30, 32, 38), second=(128, 134, 144)),
        peinture=dict(titane=(37, 39, 44), arete=(92, 97, 105), creux=(20, 21, 25), sillon=(14, 15, 18), filet=(74, 78, 86), vis=(104, 108, 114), vis_clair=(160, 165, 172), vis_creux=(22, 23, 27), laiton=(150, 30, 34),
                      goujon=(146, 22, 28), goujon_arete=(206, 60, 58), plat=(70, 72, 78), plat_reflet=(96, 99, 106), biseau=(36, 37, 42), biseau_clair=(58, 60, 66), plongee=(28, 29, 33), contre=(118, 122, 130),
                      chanfrein=(178, 182, 190), tranche=(112, 116, 123), fil=(228, 231, 236), metal_plat=0.85, metal_biseau=0.80)),
    "Emerald": dict(
        metal=False, court="Emerald", idee="Un vert profond de vieille voiture anglaise, serti de laiton.",
        matiere="Manches anodisés vert émeraude satinés, filets et vis de laiton ; lame d'acier brossé", lueur="Aucune",
        pastille=(20, 112, 84), corps=(18, 92, 70), crosse=(200, 164, 100), detail=(206, 170, 104), accent=(64, 190, 142),
        effets=dict(principal=(44, 168, 124), clair=(190, 226, 204), sombre=(12, 62, 48), second=(200, 164, 100)),
        peinture=dict(titane=(16, 90, 68), arete=(66, 150, 120), creux=(8, 40, 32), sillon=(8, 38, 31), filet=(200, 164, 100), vis=(204, 168, 100), vis_clair=(232, 204, 142), vis_creux=(54, 44, 26), laiton=(204, 168, 100),
                      goujon=(204, 168, 100), goujon_arete=(232, 204, 142))),
}


def fiches():
    L = []
    for n, c in COULEURS.items():
        t = {"couleur": REL + "K_Switchback_%s_Couleur.png" % n}
        if c["metal"]:
            t["metal"] = REL + "K_Switchback_%s_Metal.png" % n
        e = {"id": "Switchback_" + n, "base": "Switchback", "nom": "Switchback " + c["court"], "court": c["court"], "idee": c["idee"], "matiere": c["matiere"], "lueur": c["lueur"]}
        e.update({k: list(c[k]) for k in ("pastille", "corps", "crosse", "detail", "accent")})
        e["effets"] = {k: list(v) for k, v in c["effets"].items()}
        e.update(textures=dict(t), unis={}, couteau={"textures": dict(t), "unis": {}})
        L.append(e)
    return L


if __name__ == "__main__":
    f = os.path.join(ICI, "couleurs", "palettes.json")
    open(f, "w", encoding="utf-8", newline="\n").write("[\n" + ",\n".join(json.dumps(e, ensure_ascii=False) for e in fiches()) + "\n]\n")
    print(f)
