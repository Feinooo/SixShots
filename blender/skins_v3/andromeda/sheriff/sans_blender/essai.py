import sys, os, time
sys.dont_write_bytecode = True
S = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(S)
sys.path[:0] = [os.path.join(S, "faux"), D]
import numpy as np
import build_andromeda_sheriff as B, maille_andromeda as Ma, verifier_andromeda_sheriff as Ve
B.CACHE = os.path.join(S, "cache"); Ma.ESSAI = True
t = time.time(); B.geometrie("atlas" in sys.argv); L, e = Ve.maillages(B)
print("\n".join(L)); print("erreurs", e, "triangles", sum(len(B.GEO[n]["faces"]) for n in B.PIECES), "%.1f s" % (time.time() - t))
