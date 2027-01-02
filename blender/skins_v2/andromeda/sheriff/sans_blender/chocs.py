import sys, os, time
sys.dont_write_bytecode = True
S = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(S)
sys.path[:0] = [os.path.join(S, "faux"), D]
import build_andromeda_sheriff as B, verifier_andromeda_sheriff as Ve
B.CACHE = os.path.join(S, "cache"); B.geometrie(False)
t = time.time(); L, n, Sc = Ve.collisions(B); print("\n".join(L)); print("TOTAL", n); print("\n".join(Ve.mire(B, Sc)[0])); print("%.0f s" % (time.time() - t))
if "fiche" in sys.argv: Ve.fiche(B); print("fiche écrite")
