"""Cadence réelle des extraits : quelles images sont des copies, et le facteur de ralenti (par comparaison d'images)."""
from video import *
V = {n: images(n)[:, ::4, ::4].astype(np.int16) for n in ("papillon_sortie", "papillon_sortie_ralenti", "papillon_inspection", "papillon_inspection_ralenti", "papillon_coups")}
for n, a in V.items():
    d = np.abs(np.diff(a[:, 20:], axis=0)).mean((1, 2, 3)); print(n, len(a), "copies:", int((d < .15).sum())); print(" ".join("%.1f" % x for x in d))
np.savez_compressed("C:/Users/User/AppData/Local/Temp/claude/s/362246802065/scratchpad/v/petits.npz", **V)
