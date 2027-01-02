"""SWITCHBACK, relevé de la vidéo : lire les images (ffmpeg -> numpy), écrire des planches. Les images extraites restent hors du dépôt."""
import os, subprocess, sys
import numpy as np
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
PRIVE = "C:/Users/User/Documents/SixShots_fichiers_prives/skins_v2"
REF = PRIVE + "/reference/"
FF = "C:/Users/User/AppData/Local/Medal/recorder-2651.4580.1/ffmpeg7.exe"
W, H = 1280, 720
def images(nom, debut=0, n=None, pas=1):
    """toutes les images d'un extrait : (k, 720, 1280, 3) uint8"""
    f = [FF, "-loglevel", "error", "-i", REF + nom + ".mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-vsync", "0", "-"]
    p = subprocess.Popen(f, stdout=subprocess.PIPE); out = []; i = 0; t = W * H * 3
    while True:
        b = p.stdout.read(t)
        if len(b) < t: break
        if i >= debut and (i - debut) % pas == 0: out.append(np.frombuffer(b, np.uint8).reshape(H, W, 3))
        i += 1
        if n and len(out) >= n: p.kill(); break
    return np.array(out)
def ecrire(chemin, a):
    import OpenImageIO as oiio
    a = np.ascontiguousarray(a.astype(np.uint8)); s = oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], "uint8"); s.attribute("CompressionQuality", 90)
    o = oiio.ImageOutput.create(chemin); o.open(chemin, s); o.write_image(a); o.close()
def lire(chemin):
    import OpenImageIO as oiio
    i = oiio.ImageInput.open(chemin); s = i.spec(); a = i.read_image("uint8"); i.close(); return a.reshape(s.height, s.width, -1)
CH = {"0": "757575 7", "1": "2622227", "2": "7174247", "3": "7171717"}
# petits chiffres 3x5 pour étiqueter
_G = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001010010010", "8": "111101111101111", "9": "111101111001111",
      ".": "000000000000010", "-": "000000111000000", " ": "0" * 15, "L": "100100100100111", "B": "110101110101110", "s": "011100010001110", "=": "000111000111000", "P": "110101110100100", "R": "110101110101101", "i": "010000010010010", "m": "000110111111101", "j": "001001001101111", "v": "000000101101010", "A": "010101111101101", "k": "100101110101101", "x": "000101010101000"}
def texte(a, x, y, s, k=3, c=(0, 0, 0)):
    for ch in str(s):
        g = _G.get(ch, "0" * 15)
        for j in range(15):
            if g[j] == "1":
                yy, xx = y + (j // 3) * k, x + (j % 3) * k; a[yy:yy + k, xx:xx + k] = c
        x += 4 * k
def planche(ims, col, etiq=None, marge=4):
    h, w = ims[0].shape[:2]; lig = -(-len(ims) // col); a = np.full((lig * (h + marge), col * (w + marge), 3), 255, np.uint8)
    for i, m in enumerate(ims):
        m = m.copy()
        if etiq is not None: m[:22, :12 * len(str(etiq[i])) + 6] = 255; texte(m, 4, 4, etiq[i])
        y, x = divmod(i, col); a[y * (h + marge):y * (h + marge) + h, x * (w + marge):x * (w + marge) + w] = m
    return a
