# -*- coding: utf-8 -*-
"""
SB_Eclat.png, 256 x 256, blanc sur fond transparent : le reflet d'une arête d'acier, quatre branches fines (le code le teinte). Le même pour les deux finishers.
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I -B textures.py
"""
import os
import struct
import zlib
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
N, S = 256, 3
g = (np.arange(N * S) + .5) / (N * S) * 2 - 1
X, Y = np.meshgrid(g, -g)


def branche(u, v, long, large):
    t = np.clip(1 - np.abs(u) / long, 0, 1)
    return t ** .8 * np.clip(1.25 * np.exp(-(v / (large * (.08 + t ** 1.6))) ** 2), 0, 1)


C, Z = np.cos(.785), np.sin(.785)
A = np.maximum(branche(X, Y, .97, .030), branche(Y, X, .80, .030))                       # la grande croix
A = np.maximum(A, .55 * np.maximum(branche(X * C + Y * Z, Y * C - X * Z, .34, .020), branche(Y * C - X * Z, X * C + Y * Z, .34, .020)))
r = np.hypot(X, Y)
A = np.clip(np.maximum(A, np.clip(1.5 * np.exp(-(r / .085) ** 2), 0, 1)) + .12 * np.exp(-(r / .22) ** 2), 0, 1)
A = A.reshape(N, S, N, S).mean((1, 3))
A[:2] = A[-2:] = 0
A[:, :2] = A[:, -2:] = 0
im = np.zeros((N, N, 4), np.uint8)
im[..., :3] = 255
im[..., 3] = np.round(A * 255)
bloc = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
with open(os.path.join(D, "SB_Eclat.png"), "wb") as f:
    f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 6, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(b"".join(b"\0" + im[y].tobytes() for y in range(N)), 9)) + bloc(b"IEND", b""))
