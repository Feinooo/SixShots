"""Ajuste ce qui est commun à toutes les images : épaisseurs, longueur des manches, angle « ouvert », écart des pivots, champ de la caméra. Descente coordonnée par coordonnée, poses réajustées à chaque essai."""
from suivi import *
import suivi as Q, couteau_video as K, time
from multiprocessing import Pool
S = "C:/Users/User/AppData/Local/Temp/claude/s/362246802065/scratchpad/v/"
N = [305, 314, 326, 344, 362, 374, 386, 398, 410, 422, 434, 446]
B0 = dict(MA=K.MA.copy(), OA=K.OA.copy(), OB=K.OB.copy(), OB2=K.OB2.copy(), PA2=K.PA2.copy(), PB2=K.PB2.copy())
G0 = dict(ep_a=.060, ep_l=.022, lm=1.0, ouv_a=180.0, ouv_b=180.0, piv=1.0, foc=FOC, larg=1.0); PAS = dict(ep_a=.008, ep_l=.006, lm=.02, ouv_a=3.0, ouv_b=3.0, piv=.08, foc=60.0, larg=.05)
def poser(g):
    Q.EP_A, Q.EP_L, Q.OUV_A, Q.OUV_B, Q.FOC = g["ep_a"], g["ep_l"], g["ouv_a"], g["ouv_b"], g["foc"]; k = [g["lm"], g["larg"]]
    K.MA, K.OA, K.OB, K.OB2 = B0["MA"] * k, B0["OA"] * k, B0["OB"] * k, B0["OB2"] * k; K.MB = K.MA; K.PA2, K.PB2 = B0["PA2"] * g["piv"], B0["PB2"] * g["piv"]
def charger():
    global D
    f = np.load(S + "papillon_inspection_ralenti_fond.npy"); I = images("papillon_inspection_ralenti", min(N), max(N) - min(N) + 1); z = np.load(ICI + "/brut/i2.npz"); P = {n: p for n, p in zip(z["n"], z["p"])}
    D = [(masques(I[n - min(N)], f), P[n]) for n in N]
def un(a):
    g, i, p = a; poser(g); (c, w, m, o), _ = D[i]; q, e = affiner(p, c, w, o, flous=(1,), it=6); return q, e
if __name__ == "__main__":
    with Pool(10, charger) as pool:
        charger(); P = [d[1] for d in D]; g = dict(G0); pas = dict(PAS)
        def cout(g, P): r = pool.map(un, [(g, i, P[i]) for i in range(len(N))]); return sum(x[1] for x in r) / len(r), [x[0] for x in r]
        c, P = cout(g, P); c, P = cout(g, P); print("départ %.4f" % c)
        for tour in range(3):
            for k in g:
                for s in (1, -1):
                    g2 = dict(g); g2[k] += s * pas[k]; c2, P2 = cout(g2, P)
                    if c2 < c: 
                        while c2 < c: g, c, P = g2, c2, P2; g2 = dict(g); g2[k] += s * pas[k]; c2, P2 = cout(g2, P)
                        break
                print(tour, k, round(g[k], 4), "%.4f" % c, flush=True)
            pas = {k: v / 2 for k, v in pas.items()}
        print(g); import json; json.dump(g, open(ICI + "/calibrage.json", "w"), indent=1)
