"""icône 1024 transparente, sans Blender : python icone_np.py <cartes> <sortie.png>"""
import sys, os, math
S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, S)
import numpy as np, voir as V, OpenImageIO as o
def icone(cartes, sortie, T=1024, roulis=0.0):
    V._C.clear(); V.CARTES = cartes; V.B.geometrie(True); cam = V.cam_vers(V.C0, (1.0, -0.40, 0.30)); t = math.radians(roulis); R = np.eye(4); R[:2, :2] = [[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]; cam = cam @ R
    P = V.assembler(dict(chien=24.0))[0].reshape(-1, 3); I = np.linalg.inv(cam); p = P @ I[:3, :3].T + I[:3, 3]; a, b = p[:, :2].min(0), p[:, :2].max(0); c = (a + b) / 2; cam = cam.copy(); cam[:3, 3] += cam[:3, 0] * c[0] + cam[:3, 1] * c[1]; L = (b - a).max() * 1.06
    k = 2; im, al = V.rendre(dict(chien=24.0), cam, T, T, ortho=L, ss=3, mode="studio", masque=True, fond=(0, 0, 0))
    lin = V.lin(im); al = np.clip(al, 0, 1); c = np.where(al > 1e-3, lin / np.maximum(al, 1e-3), 0); c = V.srgb(np.clip(c, 0, 1))
    c = np.clip(c, 0, 1) ** 0.84; c = np.clip(c + 1.2 * (c - 0.40) * c * (1 - c), 0, 1); g = c.mean(-1, keepdims=True); c = np.clip(g + (c - g) * 1.12, 0, 1)
    a = np.ascontiguousarray(np.dstack([c, al]).astype(np.float32)); s = o.ImageSpec(T, T, 4, o.UINT8); s.attribute("oiio:UnassociatedAlpha", 1); b = o.ImageBuf(s); b.set_pixels(o.ROI(), a); b.write(sortie); print("ICONE", sortie, flush=True)
if __name__ == "__main__": icone(sys.argv[1], sys.argv[2], roulis=float(V.opt("roulis", "0")))
