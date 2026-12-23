#!/bin/bash
# bash faire.sh <Base>... : cartes (4 en parallèle au plus) + rendus (1 Blender) + planche
cd "$(dirname "$0")"
PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
E=_cache/echec_$$; rm -f $E
n=0; for b in "$@"; do { "$PY" -I $b/palette_$b.py || echo $b >> $E; } & n=$((n+1)); [ $((n%4)) = 0 ] && wait; done; wait
if [ -f $E ]; then echo "ÉCHEC des palettes : $(cat $E | tr "\n" " ") -> rien n'est rendu"; rm -f $E; exit 1; fi
L=_cache/liste_$1_$$.json
"$PY" -I liste.py $L "$@" && "$BL" -b --factory-startup -P rendre.py -- $L 2>&1 | grep -E "Error|Trace|line " ; rm -f $L
"$PY" -I planche.py "$@"
