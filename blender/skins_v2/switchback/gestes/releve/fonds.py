"""Le ciel seul, pour chaque extrait : médiane d'images où la main est à des endroits différents (les nuages bougent d'un extrait à l'autre)."""
from video import *
S = "C:/Users/User/AppData/Local/Temp/claude/s/362246802065/scratchpad/v/"
CH = {"papillon_sortie_ralenti": list(range(40, 90, 10)), "papillon_inspection": [2, 28, 42, 58, 120, 183, 200, 206, 212, 216],
      "papillon_inspection_ralenti": [10, 150, 175, 250, 300, 380, 560, 680, 740, 800, 830, 860, 880, 900], "papillon_coups": [100, 120, 140, 160, 530, 540, 550]}
if __name__ == "__main__":
    for n, L in CH.items():
        I = images(n, 0, max(L) + 1)[L]; f = np.median(I, 0).astype(np.uint8); np.save(S + n + "_fond.npy", f); ecrire(S + n + "_fond.png", f[::2, ::2])
    a = [lire(S + n + "_fond.png") for n in CH]; ecrire(S + "fonds.png", planche(a, 2))
    c = np.load(S + "papillon_coups_fond.npy")
    for n in ("papillon_inspection", "papillon_inspection_ralenti"):
        f = np.load(S + n + "_fond.npy"); d = np.abs(f.astype(int) - c).max(-1); m = np.zeros(d.shape, bool); m[440:] = d[440:] > 14
        for _ in range(8): m[441:] |= m[440:-1]; m[440:-1] |= m[441:]; m[440:, 1:] |= m[440:, :-1]; m[440:, :-1] |= m[440:, 1:]
        f[m] = c[m]; np.save(S + n + "_fond.npy", f)
