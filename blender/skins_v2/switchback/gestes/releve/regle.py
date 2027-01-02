"""Planche avec règle graduée (pixels de l'image 1280x720), pour pointer à l'œil. regle.py <clip> <sortie> x0 y0 x1 y1 colonnes n1 n2 ..."""
from video import *
import sys
def regle(clip, sortie, cadre, col, ns, pts=None):
    x0, y0, x1, y1 = cadre; A = []
    I = images(clip, min(ns), max(ns) - min(ns) + 1)
    for n in ns:
        a = I[n - min(ns)].copy()
        for x in range(0, 1280, 50): a[:, x] = (a[:, x] * (.55 if x % 100 == 0 else .8)).astype(np.uint8)
        for y in range(0, 720, 50): a[y] = (a[y] * (.55 if y % 100 == 0 else .8)).astype(np.uint8)
        a = a[y0:y1, x0:x1]
        for x in range((x0 + 99) // 100 * 100, x1 - 30, 100): t = texte(a, str(x), x - x0 + 2, 2) if False else None
        A.append(a)
    ecrire(sortie, planche(A, col, [str(n) for n in ns]))
if __name__ == "__main__": a = sys.argv; regle(a[1], a[2], [int(x) for x in a[3:7]], int(a[7]), [int(x) for x in a[8:]])
