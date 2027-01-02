"""Inspection, images 187 à 241 : le couteau est fermé dans la main, derrière les doigts, et le suivi s'y perd. L'orientation du manche tenu va tout droit de celle de l'image 184 à celle de
l'image 244 (45 degrés de poignet) ; sa direction et sa place à l'écran viennent des points relevés à l'oeil (relier.I1). Vérifié : sa longueur calculée colle à la mesurée à 2 % près. Écrit brut/reprise.npz"""
from pister import *
from relier import I1
H = lambda p: expm(p[3:6]) @ Rz(p[6])
if __name__ == "__main__":
    z = np.load(ICI + "/brut/chemin_inspection_70.npz"); g = lambda n: z["p"][np.argmin(abs(z["n"] - n))]; a, b = g(184), g(244); Ha, Hb = H(a), H(b); N = sorted(I1); ns, Q = list(range(187, 242, 3)), []
    for n in ns:
        u = (n - 184) / 60; u = u * u * (3 - 2 * u); q = np.r_[a[:3] + (b[:3] - a[:3]) * u, logm(expm(u * logm(Hb @ Ha.T)) @ Ha @ Rz(-178.0)), 178.0, 172.0]; n0 = max(x for x in N if x <= n); n1 = min(x for x in N if x >= n); v = (n - n0) / max(1, n1 - n0)
        T = [{w[i]: np.array(w[i + 1:i + 3], float) for i in range(0, len(w), 3)} for w in (I1[n0].split(), I1[n1].split())]; T[1].setdefault("A", T[1]["P"] + T[0].get("A", np.zeros(2)) - T[0]["P"]); T[0].setdefault("A", T[0]["P"] + T[1]["A"] - T[1]["P"]); P, A = [T[0][k] + (T[1][k] - T[0][k]) * v for k in "PA"]
        for _ in range(6): rapide.PTS[:] = [("P", 0, 0, 1), ("A", 0, 0, 1)]; r = rapide.projeter_points(q); d, m = A - P, r[2:] - r[:2]; q[3:6] = logm(Rz(np.degrees(np.arctan2(-d[1], d[0]) - np.arctan2(-m[1], m[0]))) @ expm(q[3:6])); q[:2] += P - r[:2]
        Q.append(q)
    np.savez(ICI + "/brut/reprise.npz", n=np.array(ns), p=np.array(Q), e=np.full(len(ns), .15))
