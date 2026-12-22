# -*- coding: utf-8 -*-
"""Mesures (lecture seule) : niveaux des sons de référence et des nôtres. python -I analyse.py ref|rk"""
import importlib.util, os, sys, glob
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); AUDIO = os.path.dirname(ICI)
sp = importlib.util.spec_from_file_location("wyrmfire_sons", os.path.join(AUDIO, "wyrmfire", "wyrmfire_sons.py"))
wf = importlib.util.module_from_spec(sp); sp.loader.exec_module(wf)
bs, ws = wf.bs, wf.ws

def ligne(p):
    x = bs.lire_wav(p)
    c, r, r150 = ws.stats(x)
    h8, h10, ce, bas = wf.diagnostic(x)
    k=wf.N(0.4); pt=max(wf.sonie(x[i:i+k]) for i in range(0,max(len(x)-k,0)+1,wf.N(0.05)))
    print("%-26s pointe %5.1f %.2fs crete %5.1f rms %5.1f r150 %5.1f sonie %5.1f s400 %5.1f rich %2d centre %4d <200 %2.0f%% >8k %.2f >10k %.3f" % (
        os.path.basename(p)[:-4], pt, len(x)/ws.SR, c, r, r150, wf.sonie(x), wf.sonie(x[:wf.N(0.4)]), wf.richesse(x), ce, bas, h8, h10))

if __name__ == "__main__":
    if sys.argv[1:2] == ["rk"]:
        for p in sorted(glob.glob(os.path.join(ICI, "RK_*.wav"))): ligne(p)
    else:
        for role in ("Tir_Couche", "Tir_Meca", "Vide", "Sortie", "Recharge", "Inspect", "Attente*", "Kill_1", "Kill_2", "Kill_3", "Kill_4", "Kill_5", "Finisher", "Finisher_Special"):
            for dos in ("wyrmfire", "watergun", "requiem", "hollyquill"):
                for p in sorted(glob.glob(os.path.join(AUDIO, dos, "??_" + role + ".wav"))): ligne(p)
            print()
