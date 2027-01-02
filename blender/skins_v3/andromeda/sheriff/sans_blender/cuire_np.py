import sys, os, time
sys.dont_write_bytecode = True
S = os.path.dirname(os.path.abspath(__file__)); D_ = os.path.dirname(S)
sys.path[:0] = [os.path.join(S, "faux"), D_, S]
import numpy as np, voir as Vo
import build_andromeda_sheriff as B, peindre_andromeda_sheriff as Pe
B.CACHE = os.path.join(S, "cache"); OUT = os.path.join(D_, "_cache"); os.makedirs(OUT, exist_ok=True)
t0 = time.time(); B.geometrie(True); G = B.GEO; RES = 2048
D = {k: [] for k in ("uv", "pos", "nor", "mat", "piece", "dens", "pl")}; ou = []
noms = sorted({p for n in B.PIECES for p in G[n]["pl"]}); num = {p: i for i, p in enumerate(noms)}
AR = []
for i, n in enumerate(B.PIECES):
    g = G[n]; k = ~g["copie"]; f, p, nf = g["faces"], g["pos"], g["nf"]
    # arêtes vives et saillantes
    bord = {}
    for q, t in enumerate(f):
        for a in range(3): bord[(t[a], t[(a + 1) % 3])] = (q, t[(a + 2) % 3])
    viv = np.zeros((len(f), 3), np.float32)
    for (a, b), (q, _) in bord.items():
        r = bord.get((b, a))
        if r is None: continue
        c = nf[q] @ nf[r[0]]; sail = (p[r[1]] - p[a]) @ nf[q]
        if sail < -1e-4 and c < 0.90:
            s = list(f[q]); viv[q, s.index(a)] = min(1.0, (0.90 - c) / 0.25)
    if k.any():
        D["uv"].append(g["uv"][k]); D["pos"].append(p[f[k]]); D["nor"].append(g["nor"][k]); D["mat"].append(g["mat"][k]); D["piece"].append(np.full(k.sum(), i)); AR.append(viv[k])
        D["dens"].append(np.array([B.PLACE[x][2] for x, c in zip(g["pl"], g["copie"]) if not c])); D["pl"].append(np.array([num[x] for x, c in zip(g["pl"], g["copie"]) if not c]))
D = {k: np.concatenate(v) for k, v in D.items()}; AR = np.concatenate(AR)
np.savez(os.path.join(OUT, "geo.npz"), garde=np.array(B.contour_garde(), float), pieces=np.array(B.PIECES), planches=np.array(noms), **D)
print("  géo %.0f s" % (time.time() - t0), flush=True)
P, N, M, Q, K, T = Pe.rasteriser(dict(D)); np.savez(os.path.join(OUT, "raster.npz"), P=P, N=N, M=M, Q=Q, K=K, T=T)
print("  raster %.0f s, rempli %.0f %%" % (time.time() - t0, 100 * (M >= 0).mean()), flush=True)
# arêtes
A = np.zeros((RES, RES), np.float32)
for uv, p3, v in zip(D["uv"] * RES, D["pos"], AR):
    if not v.any(): continue
    x0, y0 = np.maximum(np.floor(uv.min(0) - 1).astype(int), 0); x1, y1 = np.minimum(np.ceil(uv.max(0) + 1).astype(int) + 1, RES)
    X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); a, b, c = uv
    det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
    if abs(det) < 1e-6: continue
    w1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / det; w2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / det; W = np.stack([1 - w1 - w2, w1, w2])
    ar = np.linalg.norm(np.cross(p3[1] - p3[0], p3[2] - p3[0])); dans = (W > -0.08).all(0); q = (slice(y0, y1), slice(x0, x1))
    for e in range(3):
        if v[e] > 0:
            h = np.abs(W[(e + 2) % 3]) * ar / np.linalg.norm(p3[(e + 1) % 3] - p3[e]); A[q] = np.maximum(A[q], v[e] * dans * (1 - Vo.doux(h, 0.10, 0.62)))
np.save(os.path.join(OUT, "arete.npy"), (A * 255 + .5).astype(np.uint8)); print("  arêtes %.0f s" % (time.time() - t0), flush=True)
# ombre, à demi-finesse ; les pièces fixes ensemble, les mobiles seules
H = np.ones((RES // 2, RES // 2), np.float32); m2 = M[::2, ::2] >= 0; q2 = Q[::2, ::2]; ok = np.zeros_like(m2)
idx = {n: i for i, n in enumerate(B.PIECES)}
for gr in [B.FIXES] + [[n] for n in B.PIECES if n not in B.FIXES]:
    k = m2 & np.isin(q2, [idx[n] for n in gr])
    if not k.any(): continue
    tri = np.concatenate([G[n]["pos"][G[n]["faces"]] for n in gr]) / 1000
    H[k] = Vo.ao_local(tri, P[::2, ::2][k] / 1000, N[::2, ::2][k]); ok |= k
Pe.Pc.etaler([H], ok.copy(), 4); F = np.repeat(np.repeat(H, 2, 0), 2, 1); F = (F + np.roll(F, 1, 0) + np.roll(F, 1, 1) + np.roll(F, (1, 1), (0, 1))) / 4
np.save(os.path.join(OUT, "ombre.npy"), np.clip(F * 255 + .5, 0, 255).astype(np.uint8)); print("  ombre %.0f s" % (time.time() - t0), flush=True)
