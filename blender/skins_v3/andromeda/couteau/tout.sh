#!/bin/bash
# ANDROMEDA v3 : tout refaire. bash tout.sh [modele] : le modèle et la cuisson (sinon seulement les cartes, les masques, les icônes, les rendus et la planche).
D="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; PY="C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"; L=/c/Users/User/Documents/SixShots/blender/bundles/lancer_blender.sh
set -e
[ "$1" = modele ] && bash $L "$D/build_andromeda.py" > "$D/_cache/construire.txt" 2>&1
"$PY" -I -B "$D/peindre_andromeda.py"
"$PY" -I -B "$D/peindre_andromeda.py" couleurs
"$PY" -I -B "$D/masques_gris.py"
"$PY" -I -B "$D/couleurs/assembler.py"
bash $L "$D/passe_andromeda.py" -- icone taille_soleil taille_ombre taille_gridlock gros_soleil gros_ombre serie5_ombre profil_recto profil_verso hero detail_galaxie detail_garde detail_manche detail_anneau tranche photo > "$D/_cache/rendre.txt" 2>&1
mv -f "$D/rendus/photo.png" "$D/_cache/photo.png"
bash $L "$D/planches_andromeda.py" -- icones > "$D/_cache/planches.txt" 2>&1
"$PY" -I -B "$D/planche_couleurs.py"
"$PY" -I -B "$D/comparer.py"
grep -h "^IMAGE\|Error:\|Traceback" "$D"/_cache/*.txt
