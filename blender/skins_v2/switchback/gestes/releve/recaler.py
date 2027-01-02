from video import *
Z = np.load("C:/Users/User/AppData/Local/Temp/claude/s/362246802065/scratchpad/v/petits.npz")
for a, b, lim in (("papillon_sortie", "papillon_sortie_ralenti", (80, 468)), ("papillon_inspection", "papillon_inspection_ralenti", (0, 1050))):
    A, B = Z[a], Z[b]; r = []
    for i in range(len(A)):
        d = np.abs(B[lim[0]:lim[1]] - A[i]).mean((1, 2, 3)); j = d.argmin(); r.append((i, j + lim[0], d[j]))
    print(a); print(" ".join("%d:%d(%.1f)" % x for x in r))
