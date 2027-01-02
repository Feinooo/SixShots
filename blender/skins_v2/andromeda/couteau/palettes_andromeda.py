# -*- coding: utf-8 -*-
"""ANDROMEDA : la palette d'origine et les 4 couleurs (RVB 0..255), lues par peindre_andromeda.py. Une couleur = BASE + ce qui change.
ciel0/1 = le fond ; bras0/1/2 = les bras spiraux, du bord au plus clair ; neb0/1 = la nébuleuse ; noyau ; poussiere ; or, or_c (arêtes), or_s (creux) ;
acier_* = le tranchant ; manche, manche_a (arêtes), manche_g (gravure) ; feu = le sillon de l'anneau ; pla* = la planète."""
BASE = dict(
    ciel0=(10, 12, 34), ciel1=(24, 28, 78), bras0=(52, 84, 190), bras1=(96, 168, 226), bras2=(196, 224, 235), neb0=(190, 54, 134), neb1=(235, 124, 156),
    noyau=(235, 206, 158), noyau1=(232, 164, 96), poussiere=(20, 9, 22), etoile=(232, 235, 235), etoile_c=(235, 212, 168),
    oro=(212, 162, 74), or_c=(244, 206, 128), or_s=(104, 60, 24), or_m=1.0,
    acier_d=(168, 173, 183), acier_f=(212, 216, 223), acier_s=(92, 97, 110), fil=(232, 234, 235),
    manche=(26, 28, 48), manche_a=(70, 76, 116), manche_g=(50, 56, 98), manche_n=(48, 36, 84),
    feu=(255, 196, 104), feu_s=(196, 84, 24), pla0=(28, 78, 184), pla1=(84, 160, 226), pla2=(214, 230, 235), pla3=(226, 110, 150))
COULEURS = {
    "RedGiant": dict(
        ciel0=(28, 8, 10), ciel1=(70, 20, 20), bras0=(176, 46, 18), bras1=(232, 118, 40), bras2=(235, 200, 140), neb0=(150, 20, 46), neb1=(235, 84, 72), noyau=(235, 222, 176), noyau1=(235, 176, 84),
        poussiere=(16, 5, 6), etoile_c=(235, 190, 130), oro=(214, 138, 108), or_c=(246, 190, 160), or_s=(108, 48, 36),
        manche=(46, 22, 22), manche_a=(116, 66, 58), manche_g=(92, 42, 36), manche_n=(78, 26, 22), feu=(255, 150, 70), feu_s=(200, 48, 20), pla0=(150, 44, 20), pla1=(232, 130, 52), pla2=(235, 206, 150), pla3=(120, 24, 30)),
    "Pulsar": dict(
        ciel0=(5, 8, 16), ciel1=(10, 24, 42), bras0=(18, 96, 134), bras1=(70, 196, 226), bras2=(214, 235, 235), neb0=(24, 70, 150), neb1=(110, 214, 235), noyau=(226, 235, 235), noyau1=(150, 222, 235),
        poussiere=(3, 5, 10), etoile_c=(190, 228, 235), oro=(178, 186, 198), or_c=(226, 231, 235), or_s=(88, 94, 108),
        manche=(18, 22, 30), manche_a=(74, 88, 106), manche_g=(40, 62, 80), manche_n=(16, 44, 62), feu=(170, 235, 255), feu_s=(24, 120, 170), pla0=(22, 60, 92), pla1=(90, 186, 214), pla2=(226, 235, 235), pla3=(40, 110, 190)),
    "Stardust": dict(
        ciel0=(44, 30, 74), ciel1=(84, 60, 128), bras0=(168, 92, 158), bras1=(232, 152, 186), bras2=(235, 218, 212), neb0=(206, 84, 140), neb1=(235, 176, 168), noyau=(235, 226, 198), noyau1=(235, 190, 168),
        poussiere=(28, 16, 50), etoile_c=(235, 220, 190), oro=(222, 190, 132), or_c=(246, 226, 180), or_s=(124, 84, 60),
        manche=(66, 52, 98), manche_a=(136, 116, 172), manche_g=(104, 84, 144), manche_n=(100, 62, 122), feu=(255, 206, 190), feu_s=(206, 104, 140), pla0=(150, 92, 168), pla1=(226, 160, 196), pla2=(235, 224, 210), pla3=(120, 150, 220)),
    "Wormhole": dict(
        ciel0=(6, 24, 20), ciel1=(12, 54, 48), bras0=(16, 128, 112), bras1=(64, 214, 178), bras2=(206, 235, 214), neb0=(112, 48, 178), neb1=(178, 112, 232), noyau=(226, 235, 200), noyau1=(150, 226, 170),
        poussiere=(4, 10, 16), etoile_c=(210, 235, 214), oro=(176, 122, 74), or_c=(222, 172, 118), or_s=(86, 50, 30),
        manche=(20, 42, 38), manche_a=(66, 112, 100), manche_g=(40, 84, 74), manche_n=(50, 34, 84), feu=(150, 255, 210), feu_s=(20, 150, 120), pla0=(84, 42, 150), pla1=(150, 98, 226), pla2=(206, 235, 220), pla3=(40, 190, 160)),
}


def palette(nom=None):
    p = dict(BASE)
    p.update(COULEURS.get(nom, {}))
    return p
