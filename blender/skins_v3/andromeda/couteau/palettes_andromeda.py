# -*- coding: utf-8 -*-
"""ANDROMEDA v3 : la palette d'origine et les 4 couleurs (RVB 0..255), lues par ciel_andromeda.py et peindre_andromeda.py. Une couleur = BASE + ce qui change.
ciel0/1 = le fond du ciel ; voile = la brume ; bras0/1/2 = les bras spiraux, du bord au plus clair ; neb0/1 = la nébuleuse ; noyau, noyau1 = le coeur et son halo ;
poussiere ; etoile, etoile_c = étoiles blanches et chaudes ; acier_* et fil = le tranchant (jamais teinté) ; manche* = le polymère ; vis = les vis ; point = le rivet."""
BASE = dict(
    ciel0=(13, 13, 46), ciel1=(36, 34, 116), voile=(92, 44, 158), bras0=(52, 88, 206), bras1=(92, 170, 232), bras2=(206, 228, 235), neb0=(190, 42, 142), neb1=(235, 112, 166),
    noyau=(235, 212, 164), noyau1=(232, 156, 96), poussiere=(12, 7, 24), etoile=(232, 235, 235), etoile_c=(235, 212, 168),
    acier_d=(184, 188, 195), acier_f=(214, 217, 222), acier_s=(84, 88, 98), fil=(228, 231, 235),
    manche=(33, 33, 37), manche_a=(74, 74, 82), manche_s=(13, 13, 16), vis=(206, 208, 212), vis_s=(70, 72, 78), point=(222, 52, 46))
COULEURS = {
    "RedGiant": dict(
        ciel0=(34, 8, 12), ciel1=(92, 20, 22), voile=(140, 34, 24), bras0=(196, 58, 20), bras1=(235, 132, 46), bras2=(235, 212, 160), neb0=(150, 18, 58), neb1=(235, 84, 84), noyau=(235, 226, 190), noyau1=(235, 176, 84),
        poussiere=(14, 4, 5), etoile_c=(235, 190, 130), manche=(37, 32, 32), manche_a=(84, 72, 70), vis=(198, 138, 112), vis_s=(78, 46, 36)),
    "Pulsar": dict(
        ciel0=(5, 9, 18), ciel1=(10, 30, 52), voile=(12, 62, 96), bras0=(16, 108, 150), bras1=(64, 200, 230), bras2=(214, 235, 235), neb0=(28, 74, 176), neb1=(112, 200, 235), noyau=(226, 235, 235), noyau1=(130, 216, 235),
        poussiere=(2, 4, 9), etoile_c=(190, 228, 235), manche=(30, 33, 37), manche_a=(68, 76, 84)),
    "Stardust": dict(
        ciel0=(62, 42, 104), ciel1=(112, 80, 164), voile=(160, 98, 178), bras0=(206, 116, 178), bras1=(235, 164, 196), bras2=(235, 222, 214), neb0=(222, 92, 150), neb1=(235, 176, 172), noyau=(235, 228, 204), noyau1=(235, 196, 168),
        poussiere=(38, 22, 66), etoile_c=(235, 222, 192), manche=(42, 38, 50), manche_a=(92, 84, 106), vis=(222, 198, 176), vis_s=(104, 82, 72)),
    "Wormhole": dict(
        ciel0=(5, 26, 24), ciel1=(10, 66, 60), voile=(64, 36, 132), bras0=(16, 142, 122), bras1=(62, 220, 180), bras2=(208, 235, 216), neb0=(112, 44, 190), neb1=(182, 116, 235), noyau=(226, 235, 204), noyau1=(140, 228, 170),
        poussiere=(3, 9, 14), etoile_c=(210, 235, 214), manche=(30, 36, 36), manche_a=(66, 82, 80), vis=(170, 190, 184), vis_s=(54, 70, 68)),
}


def palette(nom=None):
    p = dict(BASE)
    p.update(COULEURS.get(nom, {}))
    return p
