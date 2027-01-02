# -*- coding: utf-8 -*-
"""
Les films courts (pour juger le rythme) : ce que voit le tueur, à 30 images par seconde, puis une deuxième fois au ralenti (x 0,5).
    python -I -B film.py <dossier de travail (les JSON de banc.py)> <dossier de sortie> [largeur]
"""
import json
import os
import subprocess
import sys
import tempfile
import shutil
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import rendu as R

FFMPEG = r"C:\Users\User\AppData\Local\Medal\recorder-2651.4580.1\ffmpeg7.exe"
if __name__ == "__main__":
    base, sortie, w = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 854
    for sc, nom, cadre in (("c_plein_air", "film_constellation", (0, .07, .60)), ("p_plein_air", "film_new_planet", (0, .17, .78))):
        ch = os.path.join(base, sc + ".json")
        T = [i["t"] for i in json.load(open(ch, encoding="utf-8"))["images"]]
        L = R.serie([(ch, t, "suivi", w // 2 * 2, "clair", cadre) for t in T], 8)
        d = tempfile.mkdtemp(dir=base)
        k = 0
        for fois in (1, 1, 2):                                      # deux fois à la vraie vitesse, une fois au ralenti
            for c in [L[0]] * 6 + L + [L[-1]] * 8:
                for _ in range(fois):
                    R.ecrire(os.path.join(d, "%04d.png" % k), c[: c.shape[0] // 2 * 2])
                    k += 1
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-framerate", "30", "-i", os.path.join(d, "%04d.png"), "-c:v", "libx264", "-crf", "23", "-pix_fmt", "yuv420p", os.path.join(sortie, nom + ".mp4")], check=True)
        shutil.rmtree(d)
        print(nom, k, "images")
