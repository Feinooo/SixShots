#!/bin/bash
# Refait les planches et le film d'un finisher :  bash tout.sh <planted | roped_in> <dossier de travail, C:/...> [images | apercu | films | couleurs | blender]
# images : la planche 4 (cas difficiles) ; apercu : les planches 1 à 3 avec l'aperçu rapide (planches.py) ; couleurs : la planche 5 (les deux finishers) ; films : film.mp4 ; blender : les planches 1 à 3 refaites avec le vrai rendu (long quand le PC est chargé)
# (en deux lancements : un passage de Blender reste sous la minute ; les FBX doivent exister : objets.py ; voir ../JOURNAL.md)
Q=$1; T=$2; QUOI=${3:-tout}
PY="C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
FF=${FFMPEG:-$(ls /c/Users/*/AppData/Local/Medal/recorder-*/ffmpeg7.exe 2>/dev/null | head -1)}
R=C:/Users/User/Documents/SixShots
E=$R/docs/skins_v3/finishers/planted/etude
S=$R/docs/skins_v3/finishers/$Q/etude
mkdir -p "$T/r" "$S"
"$PY" -I -B $E/../mailles.py "$T" && "$PY" -I -B $E/banc.py $Q "$T" court || exit 1
if [ $Q = planted ]; then
  FIN=1.50; A=0.12,0.22,0.27,0.35,0.5,1.2; L=$A
  V1=0.2,0.28,0.4,0.65; V2=0.07,0.13,0.18,0.22,0.25,0.28,0.32,0.37,0.42,0.65,1.0,1.28; V3=0.22,0.3,0.42,0.68
else
  FIN=1.60; A=0.1,0.28,0.37,0.55,0.73,1.0; L=$A
  V1=0.2,0.37,0.58,0.95; V2=0.07,0.13,0.2,0.28,0.37,0.47,0.58,0.67,0.72,0.78,0.93,1.12; V3=0.28,0.37,0.72,0.93
fi
if [ $QUOI = tout ] || [ $QUOI = images ]; then
  C=""; for s in mur_droite:zoom mur_fond:cote couloir:zoom plafond:zoom en_l_air:tueur glissade:zoom deux_studs:tueur adversaire:zoom; do C="$C ${Q}_$s:$A"; done
  "$PY" -I -B $E/planches.py "$T" $S/4_cas_difficiles.jpg 6 440 $C
fi
if [ $QUOI = couleurs ]; then                    # 5_couleurs.jpg, pour les deux finishers à la fois (dans planted/etude)
  for c in Sandstorm Redwood Snowblind NightPatrol; do
    mkdir -p "$T/c_$c"; "$PY" -I -B $E/../mailles.py "$T/c_$c" > /dev/null
    for q in planted roped_in; do
      COULEUR=$c "$PY" -I -B $E/banc.py $q "$T/c_$c" court > /dev/null
      "$PY" -I -B $E/planches.py "$T/c_$c" "$T/c_$c/$q.jpg" 2 420 ${q}_plein_air:zoom:$([ $q = planted ] && echo 0.3,0.66 || echo 0.37,0.93)
    done
  done
  "$PY" -I -B $E/couleurs.py "$T" $R/docs/skins_v3/finishers/planted/etude/5_couleurs.jpg
fi
if [ $QUOI = tout ] || [ $QUOI = apercu ]; then  # (les planches 1 à 3 en aperçu rapide : remplacées ensuite par « blender »)
  "$PY" -I -B $E/planches.py "$T" $S/1_ecran_du_tueur.jpg 4 600 ${Q}_plein_air:tueur:$V1 ${Q}_plein_air:zoom:$V2 ${Q}_plein_air:zoom:$V3:nuit
  "$PY" -I -B $E/planches.py "$T" $S/2_a_40_studs.jpg 3 640 ${Q}_vu_de_loin:loin:$L
  "$PY" -I -B $E/planches.py "$T" $S/3_de_cote.jpg 3 640 ${Q}_vu_de_cote:cote:$L
fi
if [ $QUOI = blender ]; then
  bash $R/blender/bundles/lancer_blender.sh $E/etude.py -- "$T/r" 960 "$T/${Q}_plein_air.json:tueur:$V1" "$T/${Q}_plein_air.json:zoom:$V2"
  bash $R/blender/bundles/lancer_blender.sh $E/etude.py -- "$T/r" 960 "$T/${Q}_plein_air.json:zoom:$V3:nuit" "$T/${Q}_vu_de_loin.json:loin:$L" "$T/${Q}_vu_de_cote.json:cote:$L"
  "$PY" -I -B $E/montage.py "$T/r" $Q
fi
if [ $QUOI = tout ] || [ $QUOI = films ]; then # l'écran du tueur, puis cadré, puis cadré quatre fois plus lent
  for v in tueur zoom; do "$PY" -I -B $E/planches.py "$T" "$T/$Q.$v.raw" film 854 ${Q}_plein_air:$v:0,$FIN,60:clair; done
  I="-f rawvideo -pix_fmt rgb24 -s 854x480 -r 60"
  "$FF" -v error -y $I -i "$T/$Q.tueur.raw" $I -i "$T/$Q.zoom.raw" -filter_complex "[0:v]tpad=stop_mode=clone:stop_duration=0.3[a];[1:v]split[b][c];[b]tpad=stop_mode=clone:stop_duration=0.3[b1];[c]setpts=4*PTS,fps=60[c1];[a][b1][c1]concat=n=3:v=1:a=0,format=yuv420p[v]" -map "[v]" -c:v libx264 -crf 23 -preset slow -movflags +faststart $S/film.mp4
  rm -f "$T/$Q.tueur.raw" "$T/$Q.zoom.raw"
fi
ls -la $S
