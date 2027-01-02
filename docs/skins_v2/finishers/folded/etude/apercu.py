# -*- coding: utf-8 -*-
"""
Un petit moteur de rendu (numpy) pour juger les finishers sans attendre Blender : z-buffer, soleil, ciel reflété dans le métal, transparences,
rubans et particules texturés. Il dessine ce que le VRAI module a calculé (banc.py -> *.json). Ce n'est pas Roblox : bonnes places, bons moments,
matières approchées. Utilisé par planches.py ; les images finales viennent de Blender (etude.py).
"""
import math
import numpy as np
import OpenImageIO as oiio

LIEUX = {  # sol, murs, ciel (haut, horizon), ambiance, soleil
    "clair": ((.80, .86, .97), (.52, .65, .89), (.10, .62, .90), (.72, .90, .98), .62, 1.0),
    "bleu": ((.62, .66, .74), (.16, .40, .74), (.10, .62, .90), (.72, .90, .98), .55, 1.0),
    "nuit": ((.20, .21, .26), (.15, .16, .22), (.02, .03, .07), (.06, .08, .14), .30, .18),
}
SOLEIL = np.array([.42, .80, .43]) / np.linalg.norm([.42, .80, .43])
# matières : (métal, rugosité)
MATIERES = {"Metal": (.75, .36), "SmoothPlastic": (0., .45), "Corps": (0., .8), "Neon": None}


def lin(c):
    c = np.asarray(c, float)
    return np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4)


def srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)


def lire(f):
    return np.asarray(oiio.ImageBuf(f).get_pixels(oiio.FLOAT), np.float32)


def ecrire(a, f, q=90):
    a = np.ascontiguousarray(np.clip(np.asarray(a, np.float32), 0, 1))
    s = oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], "uint8")
    s.attribute("CompressionQuality", q)
    o = oiio.ImageOutput.create(f)
    o.open(f, s)
    o.write_image(a)
    o.close()


POLICE = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001010010010",
          "8": "111101111101111", "9": "111101111001111", ",": "000000000010100", "s": "000011110011110", " ": "0" * 15}


def ecrire_heure(a, texte):
    k = max(2, a.shape[0] // 130)
    a[:k * 7, :k * (4 * len(texte) + 1)] *= .35
    for n, t in enumerate(texte):
        for j, b in enumerate(POLICE.get(t, "0" * 15)):
            if b == "1":
                y, x = k * (1 + j // 3), k * (1 + 4 * n + j % 3)
                a[y:y + k, x:x + k] = 1


class Vue:
    def __init__(s, oeil, vise, fov, W, H, lieu="clair"):
        s.o, s.W, s.H = np.array(oeil, float), W, H
        a = np.array(vise, float) - s.o
        a /= np.linalg.norm(a)
        r = np.cross(a, [0, 1, 0])
        r /= np.linalg.norm(r)
        s.R = np.stack([r, np.cross(r, a), a])            # droite, haut, avant
        s.f = H / 2 / math.tan(math.radians(fov) / 2)
        s.lieu = LIEUX[lieu]
        X, Y = np.meshgrid(np.arange(W) + .5 - W / 2, H / 2 - np.arange(H) - .5)
        s.D = (np.stack([X / s.f, Y / s.f, np.ones_like(X)], -1)) @ s.R      # rayons (profondeur 1 le long de l'axe)
        s.z = np.full((H, W), 1e9)
        d = s.D / np.linalg.norm(s.D, axis=-1, keepdims=True)
        s.im = s.ciel(d)

    def ciel(s, d):
        h = np.clip(d[..., 1:2], 0, 1) ** .55
        return lin(s.lieu[3]) * (1 - h) + lin(s.lieu[2]) * h

    def env(s, r, rug):
        """ce que le métal reflète : un ciel clair en haut, un horizon pâle, un sol gris ; d'autant plus flou que c'est rugueux"""
        y = r[..., 1:2]
        l = .9 + 2 * rug
        t = 1 / (1 + np.exp(-y * 9 / l))
        haut = lin((.80, .88, .97)) * (1 - .45 * np.clip(y, 0, 1))
        bas = lin(s.lieu[0]) * .30
        k = s.lieu[4] / .62
        e = (bas * (1 - t) + haut * t) * k
        # de grandes masses sombres et claires autour (des murs, des nuages) : c'est ce qui fait bouger les reflets
        e = e * (1 + .30 * np.sin(3.1 * r[..., 0:1] + 1.3 * r[..., 2:3]) * np.exp(-2 * y * y))
        sp = np.clip(r @ SOLEIL, 0, 1)[..., None]
        p = 2 / max(rug, .05) ** 3
        return e + 1.6 * s.lieu[5] * sp ** p

    def ombrer(s, alb, n, p, mat):
        met, rug = mat
        v = s.o - p
        v /= np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
        nv = (n * v).sum(-1, keepdims=True)
        r = 2 * nv * n - v
        sol = np.clip(n @ SOLEIL, 0, 1)[..., None] * s.lieu[5]
        amb = s.lieu[4] * (.72 + .28 * n[..., 1:2])
        dif = alb * (amb + 1.05 * sol) * (1 - met)
        fr = (1 - np.clip(nv, 0, 1)) ** 5
        f0 = .04 * (1 - met) + alb * met
        return dif + s.env(r, rug) * (f0 + (1 - f0) * fr * (1 - rug) * .5) * (1.05 if met else .5)

    def boites(s, L):
        for mi, ma, nom, al in L:
            mi, ma = np.array(mi, float), np.array(ma, float)
            with np.errstate(divide="ignore", invalid="ignore"):
                a, b = (mi - s.o) / s.D, (ma - s.o) / s.D
            t0, t1 = np.minimum(a, b), np.maximum(a, b)
            k = t0.argmax(-1)
            e, x = t0.max(-1), t1.min(-1)
            ok = (e < x) & (e > .05) & (e < s.z)
            p = s.o + s.D * e[..., None]
            n = np.zeros_like(p)
            np.put_along_axis(n, k[..., None], 1.0, -1)
            n = n * np.where((s.D * n).sum(-1, keepdims=True) > 0, -1, 1)
            c = lin(s.lieu[0] if nom == "sol" else s.lieu[1])
            q = np.where(k[..., None] == 1, np.stack([p[..., 0], p[..., 2]], -1)[..., :], np.where(k[..., None] == 0, np.stack([p[..., 2], p[..., 1]], -1), np.stack([p[..., 0], p[..., 1]], -1)))
            ligne = (np.abs((q + .02) % 4 - .02) < .035).any(-1, keepdims=True)
            alb = np.where(ligne, c * .62, c)
            col = s.ombrer(np.broadcast_to(alb, p.shape), n, p, (0, .8))
            a_ = np.where(ok, al, 0)[..., None]
            s.im = s.im * (1 - a_) + col * a_
            if al > .9:
                s.z = np.where(ok, e, s.z)

    def triangles(s, V, N, C, mat, alpha=None, UV=None, tex=None, emis=0.0, deux_faces=False, ajout=0.0, biais=0.0):
        """V (n,3,3) monde, N pareil, C (n,3,3) albédo linéaire, mat (métal, rugosité) ou None (lumineux). alpha (n,3) ou None (opaque)"""
        if not len(V):
            return
        P = (V - s.o) @ s.R.T
        ok = (P[..., 2] > .12).all(1)
        if not deux_faces:
            n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0])
            ok &= ((s.o - V[:, 0]) * n).sum(1) > 0
        I = np.flatnonzero(ok)
        if alpha is not None:
            I = I[np.argsort(-P[I, :, 2].mean(1))]
        w = 1 / np.maximum(P[..., 2], 1e-6)
        X, Y = P[..., 0] * w * s.f + s.W / 2, s.H / 2 - P[..., 1] * w * s.f
        if alpha is None:
            buf = np.full((s.H, s.W), -1, np.int32)
            B = np.zeros((s.H, s.W, 3), np.float64)
        for i in I:
            x, y = X[i], Y[i]
            x0, x1 = max(int(x.min()), 0), min(int(x.max()) + 1, s.W)
            y0, y1 = max(int(y.min()), 0), min(int(y.max()) + 1, s.H)
            if x1 <= x0 or y1 <= y0:
                continue
            d = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
            if abs(d) < 1e-9:
                continue
            gx, gy = np.arange(x0, x1) + .5, (np.arange(y0, y1) + .5)[:, None]
            b1 = ((gx - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (gy - y[0])) / d
            b2 = ((x[1] - x[0]) * (gy - y[0]) - (gx - x[0]) * (y[1] - y[0])) / d
            b0 = 1 - b1 - b2
            m = (b0 >= -1e-6) & (b1 >= -1e-6) & (b2 >= -1e-6)
            if not m.any():
                continue
            iz = b0 * w[i, 0] + b1 * w[i, 1] + b2 * w[i, 2]
            z = 1 / np.maximum(iz, 1e-9) - biais
            Z = s.z[y0:y1, x0:x1]
            m &= z < Z
            if not m.any():
                continue
            b = np.stack([b0 * w[i, 0], b1 * w[i, 1], b2 * w[i, 2]], -1) / iz[..., None]
            if alpha is None:
                Z[m] = z[m]
                buf[y0:y1, x0:x1][m] = i
                B[y0:y1, x0:x1][m] = b[m]
            else:
                q = b[m]
                col, a = q @ C[i], q @ alpha[i]
                if tex is not None:
                    uv = q @ UV[i]
                    h, l = tex.shape[:2]
                    t = tex[np.clip(((1 - uv[:, 1]) * h).astype(int), 0, h - 1), np.clip((uv[:, 0] * l).astype(int), 0, l - 1)]
                    col, a = col * t[:, :3], a * t[:, 3]
                if mat is not None:
                    n = q @ N[i]
                    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
                    col = s.ombrer(col, n, q @ V[i], mat)
                T = s.im[y0:y1, x0:x1]
                a = a[:, None]
                T[m] = T[m] * (1 - a * (1 - ajout)) + col * a
        if alpha is None:
            m = buf >= 0
            j, b = buf[m], B[m][:, :, None]
            alb, n, p = (b * C[j]).sum(1), (b * N[j]).sum(1), (b * V[j]).sum(1)
            n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
            s.im[m] = alb if mat is None else s.ombrer(alb, n, p, mat) + alb * emis

    def ruban(s, pts, larg, coul, alpha, tex, ajout=.5, biais=0.0):
        """une bande tournée vers l'oeil (un Beam FaceCamera) : pts (n,3), larg (n), alpha (n)"""
        pts, larg, alpha = np.asarray(pts, float), np.asarray(larg, float), np.asarray(alpha, float)
        n = len(pts)
        t = np.gradient(pts, axis=0, edge_order=2)
        c = np.cross(t, s.o - pts)
        c /= np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-9)
        A, B = pts - c * larg[:, None] / 2, pts + c * larg[:, None] / 2
        V, U, a = [], [], []
        for i in range(n - 1):
            u0, u1 = i / (n - 1), (i + 1) / (n - 1)
            V += [(A[i], A[i + 1], B[i + 1]), (A[i], B[i + 1], B[i])]
            U += [((u0, 0), (u1, 0), (u1, 1)), ((u0, 0), (u1, 1), (u0, 1))]
            a += [(alpha[i], alpha[i + 1], alpha[i + 1]), (alpha[i], alpha[i + 1], alpha[i])]
        s.triangles(np.array(V), None, np.broadcast_to(lin(coul), (len(V), 3, 3)), None, np.array(a), np.array(U, float), tex, deux_faces=True, ajout=ajout, biais=biais)

    def etiquette(s, p, t, coul, alpha, tex, rot=0.0, ajout=.5, biais=0.0):
        """une particule : un carré face à l'oeil"""
        z = s.o - p
        z /= np.linalg.norm(z)
        x = np.cross([0, 1, 0], z)
        x /= np.linalg.norm(x)
        y = np.cross(z, x)
        a = math.radians(rot)
        x, y = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
        h = t / 2
        Q = [p - x * h - y * h, p + x * h - y * h, p + x * h + y * h, p - x * h + y * h]
        V = np.array([(Q[0], Q[1], Q[2]), (Q[0], Q[2], Q[3])])
        U = np.array([((0, 0), (1, 0), (1, 1)), ((0, 0), (1, 1), (0, 1))], float)
        s.triangles(V, None, np.broadcast_to(lin(coul), (2, 3, 3)), None, np.full((2, 3), alpha), U, tex, deux_faces=True, ajout=ajout, biais=biais)

    def image(s, heure=None):
        a = s.im
        fort = np.clip(a - 1, 0, 2)
        if fort.max() > 0:
            a = a + .25 * flou(fort, .006 * s.W)
        a = srgb(a)
        if heure is not None:
            ecrire_heure(a, heure)
        return a


def flou(im, s):
    h, w = im.shape[:2]
    p = int(3 * s) + 1
    q = np.pad(im, ((p, p), (p, p), (0, 0)))
    fy, fx = np.fft.fftfreq(q.shape[0])[:, None], np.fft.rfftfreq(q.shape[1])[None]
    g = np.exp(-2 * (math.pi * s) ** 2 * (fx ** 2 + fy ** 2))[..., None]
    return np.fft.irfft2(np.fft.rfft2(q, axes=(0, 1)) * g, s=q.shape[:2], axes=(0, 1))[p:p + h, p:p + w]


def planche(L, col, fond=.10, g=6):
    h, w = max(q.shape[0] for q in L), max(q.shape[1] for q in L)
    n = (len(L) + col - 1) // col
    S = np.full((n * h + (n + 1) * g, col * w + (col + 1) * g, 3), fond)
    for k, q in enumerate(L):
        y, x = g + (k // col) * (h + g), g + (k % col) * (w + g)
        S[y:y + q.shape[0], x:x + q.shape[1]] = q[..., :3]
    return S
