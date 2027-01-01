#!/bin/bash
# Lance Blender en arrière-plan SANS étouffer le PC : 3 au plus en même temps (16 Go de mémoire, une seule carte graphique), priorité basse.
#   bash /c/Users/User/Documents/SixShots/blender/bundles/lancer_blender.sh C:/chemin/script.py [-- arguments]
# Attend son tour s'il le faut (à lancer en tâche de fond), rend sa place en sortant, même en cas d'erreur.
D=/c/Users/User/Documents/SixShots/blender/bundles/.jetons
mkdir -p "$D"
while true; do
  for i in 1 2 3; do
    if mkdir "$D/$i" 2>/dev/null; then
      echo $$ > "$D/$i/pid"
      trap 'rm -rf "$D/$i"' EXIT
      trap 'exit 130' INT TERM
      nice -n 8 "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P "$@"
      exit $?
    fi
    p=$(cat "$D/$i/pid" 2>/dev/null)
    if [ -n "$p" ] && ! kill -0 "$p" 2>/dev/null; then rm -rf "$D/$i"; fi   # un jeton laissé par un lancement mort
  done
  sleep 3
done
