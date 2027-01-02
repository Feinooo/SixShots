"""Départs en plus pour chemin.py : la fin de l'inspection suivie à rebours depuis le repos (le même que celui du début), couteau ouvert et rigide. Écrit brut/graines_inspection.npz"""
from pister import *
from mesures_1 import piste                                # (la 1re version des pistes : point de départ, voir NOTES.md)
if __name__ == "__main__":
    ref = piste("inspection").P[0].copy(); ref[6:] = (-4, 8); ns = list(range(1042, 871, -3)); f = lambda n: G if n > 930 else None
    suivre("graines_inspection", IR, ns, ref, f, k=K0 * .4, verr=list(range(6)), flous=(4, 2, 1), it=8)
