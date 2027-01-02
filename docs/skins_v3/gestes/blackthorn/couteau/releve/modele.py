"""Le couteau de la référence, relevé sur la photo (contour au pixel) : repère (u, v, w), u vers la pointe, v vers le dos (les dents), w = u x v ; 1 unité = 300 px de la photo, origine au milieu de la garde.
Sur la photo et dans la prise inversée on voit la face -w ; au repos du jeu de la référence, tranchant en haut, la face +w."""
import numpy as np
K = 300.0
TB, TG, TM, TP = 4.0, 8.0, 10.5, 9.0                             # demi-épaisseurs : lame, garde, manche (boulons compris), pommeau
POINTS = {"T": (305.6, 17.6, 0), "C1": (212.6, 33.4, 0), "C1p": (212.6, 33.4, TB), "C1m": (212.6, 33.4, -TB), "C2": (190, 29.6, 0), "C2p": (192, 29.6, TB), "C2m": (192, 29.6, -TB), "C12": (201, 31.5, 0), "K1": (167.6, 28, 0), "H": (46, -21, 0), "Hp": (46, -21, TB), "Hm": (46, -21, -TB),
          "Qd": (10, 42.4, 0), "Qv": (-7, -53, 0), "Gp": (0, 16.8, TG), "Gm": (0, 16.8, -TG), "R1": (-71, 1, 0), "R2": (-151, -.6, 0), "R1p": (-71, 1, TM), "R1m": (-71, 1, -TM), "R2p": (-151, -.6, TM), "R2m": (-151, -.6, -TM), "D": (-217, 12, 0), "B": (-216, -42.5, 0), "P": (-226, -11.4, 0), "V": (200, -18, 0)}
POINTS = {k: np.array(v, float) / K for k, v in POINTS.items()}
# le contour (u, v), de la pointe au pommeau par le dos, retour par le tranchant
CONTOUR = np.array([(305.6, 17.6), (270, 18), (245, 22), (212.6, 33.4), (190, 29.6), (165, 30), (120, 29), (80, 27), (40, 24), (16, 24), (13, 42), (7, 42), (-6, 28), (-8, 24), (-25, 20.5), (-80, 20), (-135, 19), (-188, 12), (-189, 14), (-211, 13.5), (-217, 11), (-219.5, -5), (-226, -7), (-226, -15), (-220, -16), (-218, -41), (-210, -43.5), (-203, -40), (-198, -30), (-188, -22),
    (-170, -21.5), (-130, -26), (-95, -27), (-75, -24.5), (-55, -16), (-38, -13.5), (-20, -17), (-9, -29), (-11, -40), (-11, -53), (-3, -53), (10, -32), (10, -14), (30, -21.5), (46, -21), (47, -17), (80, -13), (120, -11.5), (160, -13.5), (200, -18), (230, -17), (265, -9), (290, 3)], float) / K
