# -*- coding: utf-8 -*-
"""Essayer des poses de la main sans rien animer :  python -I -B poses.py <sortie.png> "x,y,z,tangage,lacet,roulis" ...   (écarts depuis la hanche)"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np
from maths import HANCHE, pose
from rendu import modele, image, mosaique, ecrire
def bras(W):
    o = (W @ np.array([0, -.12, .14, 1]))[:3]; z = (HANCHE @ np.array([0, -.12, .14, 1]))[:3] + np.array([.9, -1.05, 1.5]) / 2.04 * 3.5 - o; z /= np.linalg.norm(z); x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); return np.c_[x, np.cross(z, x), z, o].ravel()
m = modele(); L = []
for q in sys.argv[2:]:
    W = HANCHE @ pose([float(x) for x in q.split(",")])
    L.append(image(dict(fov=80, pieces={n: W[:3].ravel() for n in m.noms}, sa={n: (1, 1, 1, 1, 0) for n in m.noms}, bras=bras(W), part=[]), (480, 300, 1560, 1080), 2))
ecrire(mosaique(L, 3), sys.argv[1])
