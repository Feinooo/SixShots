"""LE COUTEAU DE LA VIDÉO, en 3D : contours relevés à la main sur la pose immobile de l'inspection (image 110, presque de face), épaisseurs ajustées ensuite.
Repère « à plat » : unité = longueur pivots -> pointe ; u = le long de la lame (vers la pointe), v = vers le TRANCHANT (côté du manche B), w = vers l'œil quand on voit la face de la pose immobile.
Chaque pièce est dans SON repère : lame (origine au milieu des pivots), manche (origine à son pivot, u vers le bout opposé, angle 0 = couteau ouvert)."""
import numpy as np
h1 = lambda P: np.array([(540 + x / 3.5, 100 + y / 3.5) for x, y in P])
h2 = lambda P: np.array([(540 + x / 3.5, 380 + y / 3.5) for x, y in P])
PA_px, PB_px = h1([(1160, 855)])[0], h1([(1105, 757)])[0]; TIP_px = h1([(1765, 50)])[0]; MIL = (PA_px + PB_px) / 2
LAME_px = h1([(1168, 742), (1170, 715), (1190, 695), (1186, 670), (1205, 640), (1215, 632), (1232, 640), (1250, 610), (1290, 530), (1330, 450), (1375, 370), (1420, 300), (1455, 240), (1490, 190), (1530, 150), (1580, 110), (1630, 85), (1680, 70), (1765, 50), (1720, 120), (1680, 170), (1650, 220), (1615, 280), (1602, 330), (1598, 375), (1540, 430), (1490, 490), (1450, 540), (1410, 600), (1380, 660), (1350, 720), (1330, 760), (1305, 800), (1270, 815), (1240, 850), (1215, 880), (1185, 915), (1110, 965), (1075, 975), (1050, 930), (1030, 890), (1070, 850), (1085, 800), (1045, 785), (1010, 790), (965, 797), (965, 775), (1000, 762), (1050, 768), (1100, 755)])
B_px = np.vstack([h1([(1160, 735), (1140, 715), (1110, 700), (1075, 715), (1050, 745), (1000, 795), (915, 855), (800, 910), (700, 965)]), h2([(620, 60), (500, 108), (400, 145), (300, 172), (180, 178), (122, 262), (160, 288), (250, 285), (350, 262), (500, 215), (650, 165), (800, 100)]), h1([(950, 945), (1000, 885), (1060, 840), (1110, 812), (1145, 795), (1165, 765)])])
A_px = np.vstack([h1([(1105, 875), (1105, 840), (1125, 812), (1160, 800), (1200, 812), (1218, 850), (1215, 885), (1190, 930), (1155, 985), (1137, 1035)]), h2([(1120, 150), (1080, 280), (1000, 450), (900, 610), (800, 740), (700, 840), (620, 915), (560, 940), (535, 935), (505, 805), (590, 760), (680, 680), (780, 560), (880, 420), (960, 280), (1020, 160), (1060, 70)]), h1([(1085, 970)])])
ORA_px = h2([(665, 720), (700, 690), (790, 590), (890, 450), (970, 300), (1005, 280), (1030, 300), (1020, 340), (940, 490), (840, 630), (750, 745), (700, 762), (670, 750)])
ORB_px = h2([(338, 190), (350, 170), (420, 165), (560, 125), (700, 70), (780, 15), (805, 0), (800, 30), (720, 90), (600, 145), (450, 195), (370, 215), (345, 210)])
ORB2_px = h1([(915, 880), (930, 860), (980, 830), (1050, 785), (1080, 790), (1075, 805), (1010, 840), (950, 885), (925, 893)])
# --- mise à plat : l'image a y vers le bas ; on prend la face vue telle quelle
def plat(P, o, ang):
    """image -> repère de la pièce (origine o, axe u à l'angle ang de l'écran, mesuré y vers le haut), unité = pixels ; v = 90 degrés à gauche de u"""
    d = (np.atleast_2d(P) - o) * [1, -1]; c, s = np.cos(ang), np.sin(ang); return np.c_[d[:, 0] * c + d[:, 1] * s, -d[:, 0] * s + d[:, 1] * c]
dirn = lambda a, b: np.arctan2(-(b - a)[1], (b - a)[0])
LONG = np.linalg.norm(TIP_px - MIL); ANG = dirn(MIL, TIP_px)
LAME = plat(LAME_px, MIL, ANG) / LONG; PA2, PB2 = plat(PA_px, MIL, ANG)[0] / LONG, plat(PB_px, MIL, ANG)[0] / LONG
# manche : axe u = pivot -> bout ; quand le couteau est ouvert cet axe est à 180 degrés de la lame + un petit angle ajusté (OUV)
boutA, boutB = h2([(545, 870)])[0], h2([(145, 225)])[0]
MA, MB = plat(A_px, PA_px, dirn(PA_px, boutA)) / LONG, plat(B_px, PB_px, dirn(PB_px, boutB)) / LONG
OA, OB, OB2 = plat(ORA_px, PA_px, dirn(PA_px, boutA)) / LONG, plat(ORB_px, PB_px, dirn(PB_px, boutB)) / LONG, plat(ORB2_px, PB_px, dirn(PB_px, boutB)) / LONG
ANG_A, ANG_B = dirn(PA_px, boutA), dirn(PB_px, boutB)
# les deux manches ont la même forme (celle du manche A) ; leur longueur vraie est ajustée sur plusieurs images (calibrer.py)
LM = 1.198
_kA = LM / MA[:, 0].max(); MA, OA = MA * [_kA, 1], OA * [_kA, 1]; MB = MA.copy(); _kB = LM / 1.1118; OB, OB2 = OB * [_kB, 1], OB2 * [_kB, 1]
if __name__ == "__main__":
    print("longueur", LONG, "pivots", PA2, PB2); print("bouts A", MA[:, 0].max(), "B", MB[:, 0].max()); print("angles lame %.1f A %.1f B %.1f" % tuple(np.degrees([ANG, ANG_A, ANG_B])))
    for n, c in (("lame", LAME), ("A", MA), ("B", MB)): print(n, c.min(0).round(3), c.max(0).round(3))
