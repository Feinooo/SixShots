# -*- coding: utf-8 -*-
"""
Le film : EVENT HORIZON puis MILKY WAY, vus par le tueur, à vitesse réelle, puis trois fois plus lents.
    python.exe -I -B film.py <dossier des scènes> <dossier de travail> [largeur=640]
"""
import os
import subprocess
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
FFMPEG = "C:/Users/User/AppData/Local/Medal/recorder-2651.4580.1/ffmpeg7.exe"

if __name__ == "__main__":
    W, T = sys.argv[1], os.path.abspath(sys.argv[2])
    L = sys.argv[3] if len(sys.argv) > 3 else "640"
    suite = {}
    for n in ("eh", "mw"):
        d = os.path.join(T, n)
        if not os.path.isdir(d):
            subprocess.run([sys.executable, "-I", "-B", os.path.join(ICI, "apercu.py"), os.path.join(W, n + "_plein_air.json"), d, "tout", L], check=True)
        suite[n] = [os.path.join(d, f).replace("\\", "/") for f in sorted(os.listdir(d))]
    liste = os.path.join(T, "liste.txt")
    with open(liste, "w", encoding="utf-8") as f:
        for pas in (1 / 30, 1 / 10):
            for n in ("eh", "mw"):
                for i in suite[n]:
                    f.write("file '%s'\nduration %.5f\n" % (i, pas))
                f.write("file '%s'\nduration 0.35\n" % suite[n][-1])
    sortie = os.path.join(ICI, "film.mp4")
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", liste, "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "21", "-movflags", "+faststart", sortie], check=True)
    print("FINI", sortie, os.path.getsize(sortie) // 1024, "Ko")
