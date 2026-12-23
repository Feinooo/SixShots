#!/bin/bash
# Refait les 4 couleurs du Pirate de bout en bout (à relancer si l'atlas de blender/pirate/sheriff change). N'écrit que dans blender/couleurs/Pirate/.
# Copie locale de la chaîne blender/couleurs/*.py avec le Pirate ajouté (sources.py) et ses vues (rendre.py) ; les originaux ne sont pas touchés.
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
O="C:/Users/User/Documents/SixShots/blender/couleurs/Pirate/outils"
mkdir -p "$O/_cache/rendus"
if [ "$1" != "peinture" ]; then
  "$B" -b --factory-startup -P "$O/extraire.py" -- Pirate && "$B" -b --factory-startup -P "$O/masques.py" -- Pirate
fi
rm -f "$O"/_cache/rendus/*.png
"$PY" -I "$O/../palette_Pirate.py" && "$PY" -I "$O/liste.py" _cache/liste.json Pirate && "$B" -b --factory-startup -P "$O/rendre.py" -- "$O/_cache/liste.json" && "$PY" -I "$O/planche.py" Pirate
