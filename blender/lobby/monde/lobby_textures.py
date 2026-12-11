# Textures du LOBBY = les textures de GRIDLOCK, TELLES QUELLES (même DA, mêmes images déjà en ligne).
# Ce script les recopie dans lobby/monde/textures (mêmes noms, mêmes octets) et vérifie qu'elles sont identiques :
# l'installeur utilise donc directement les IDs d'images de GRIDLOCK (aucun envoi d'image). Les couleurs de zone
# (violet, or, vert, rose, cyan, rouge, blanc, gris) sont des TEINTES de ces mêmes images (SurfaceAppearance.Color).
# usage : python -I lobby_textures.py
import hashlib, os, shutil

SRC = r"C:\Users\User\Documents\SixShots\blender\gridlock\textures"
DST = r"C:\Users\User\Documents\SixShots\blender\lobby\monde\textures"
NOMS = ["Gridlock_sol.png", "Gridlock_mur.png", "Gridlock_bleu.png", "Gridlock_orange.png",
        "Gridlock_caisse.png", "Gridlock_caisse_normal.png"]

os.makedirs(DST, exist_ok=True)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
for n in NOMS:
    a, b = os.path.join(SRC, n), os.path.join(DST, n)
    shutil.copyfile(a, b)
    assert sha(a) == sha(b)
    print("%-28s identique à GRIDLOCK  sha256 %s" % (n, sha(b)[:16]))
