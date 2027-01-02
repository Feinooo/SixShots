#!/bin/bash
# Lance Blender en arrière-plan SANS étouffer le PC : UN SEUL à la fois (2027-01-01, 23 h : deux longs rendus de vidéos tournent à côté,
# il restait 150 Mo de mémoire), priorité basse ; et on attend (5 minutes au plus) qu'il reste 1,2 Go : le PC porte aussi Studio et le
# Blender du user. (2027-01-02, la nuit, PC libre : deux.) PLACES=1 devant la commande pour revenir à un.
#   bash /c/Users/User/Documents/SixShots/blender/bundles/lancer_blender.sh C:/chemin/script.py [-- arguments]
# Attend son tour s'il le faut (à lancer en tâche de fond), rend sa place en sortant, même en cas d'erreur.
D=/c/Users/User/Documents/SixShots/blender/bundles/.jetons
mkdir -p "$D"
T0=$SECONDS
libre() { awk '/^MemFree/ { print int($2 / 1024) }' /proc/meminfo; }
de_la_place() { if [ "$1" -gt 1 ]; then [ "$(libre)" -gt 2600 ]; else [ $((SECONDS - T0)) -gt 300 ] || [ "$(libre)" -gt 1200 ]; fi; }
while true; do
  for i in $(seq 1 "${PLACES:-2}"); do
    if de_la_place $i && mkdir "$D/$i" 2>/dev/null; then
      echo $$ > "$D/$i/pid"
      trap 'rm -rf "$D/$i"' EXIT
      trap 'exit 130' INT TERM
      nice -n 8 "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P "$@"
      exit $?
    fi
    p=$(cat "$D/$i/pid" 2>/dev/null)
    if [ -n "$p" ] && ! kill -0 "$p" 2>/dev/null; then rm -rf "$D/$i"; fi   # un jeton laissé par un lancement mort
  done
  sleep 4
done
