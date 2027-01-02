"""python planche.py sortie.png colonnes reduction im1 im2 ..."""
import sys, numpy as np, OpenImageIO as o
out, nc, k = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = []
for f in sys.argv[4:]:
    b = o.ImageBuf(f); a = b.get_pixels(o.FLOAT)[..., :3]; h, w = a.shape[0] // k * k, a.shape[1] // k * k; L.append(a[:h, :w].reshape(h // k, k, w // k, k, 3).mean((1, 3)))
while len(L) % nc: L.append(np.zeros_like(L[0]))
a = np.ascontiguousarray(np.concatenate([np.concatenate(L[i:i + nc], 1) for i in range(0, len(L), nc)], 0)); b = o.ImageBuf(o.ImageSpec(a.shape[1], a.shape[0], 3, o.UINT8)); b.set_pixels(o.ROI(), a); b.write(out)
