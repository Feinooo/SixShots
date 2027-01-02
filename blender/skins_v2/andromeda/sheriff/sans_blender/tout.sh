#!/bin/bash
# Toute la chaîne SANS Blender : cartes 2048, rendus, icônes, couleurs, planches (20 à 30 minutes sur un PC chargé). bash sans_blender/tout.sh
# Avant, si la géométrie a changé : python essai.py atlas (maillages), chocs.py (collisions, ligne de mire), bras.py (garde au bras), cuire_np.py (cuisson)
S=$(dirname "$0"); W=$(cygpath -m "$S"); PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"; D=$(dirname "$W"); mkdir -p "$S/cache"; R=$D/rendus; C="cartes=$D/Andromeda"
v() { "$PY" -I -B $W/voir.py "$@" | grep -i "error"; }
"$PY" -I -B $D/peindre_andromeda_sheriff.py | tail -1; echo BASE
v jeu,clair,sombre,ads,adsc,adss $C suf=_r bras ss=2
cp $S/v_jeu_r.png $R/vue_jeu.png; cp $S/v_clair_r.png $R/vue_jeu_clair.png; cp $S/v_sombre_r.png $R/vue_jeu_sombre.png; cp $S/v_ads_r.png $R/vue_ads.png
"$PY" -I -B $W/planche.py $R/vue_ads_loupe.png 3 1 $W/v_adsc_r_loupe.png $W/v_ads_r_loupe.png $W/v_adss_r_loupe.png; "$PY" -I -B $W/planche.py $R/vue_jeu_loupe.png 3 1 $W/v_clair_r_loupe.png $W/v_jeu_r_loupe.png $W/v_sombre_r_loupe.png; echo JEU
v hero,profil,droite,dos,detail,crosse,culots $C suf=_r ss=2
for n in hero profil droite dos detail crosse culots; do cp $S/v_${n}_r.png $R/vitrine_$n.png; done; echo VITRINE
v profil $C suf=_m1 ch=0 det=26; cp $S/v_profil_m1.png $R/meca_tir.png; cp $S/v_profil_r.png $R/meca_repos.png
v profil $C suf=_m2 bar=30; cp $S/v_profil_m2.png $R/meca_barillet30.png
v hero,dos $C suf=_m3 ouv=80; "$PY" -I -B $W/planche.py $R/meca_ouvert.png 1 1 $W/v_hero_m3.png; cp $S/v_dos_m3.png $R/meca_ouvert_arriere.png
L=""; for i in 0 60 120 180 240 300; do v gyro $C suf=_g$i an1=$i an2=-$i pla=$i; L="$L $W/v_gyro_g$i.png"; done; "$PY" -I -B $W/planche.py $R/meca_gyroscope.png 3 2 $L
L=""; for i in 0 60 120; do v medaillon $C suf=_g$i gal=$i; L="$L $W/v_medaillon_g$i.png"; done; "$PY" -I -B $W/planche.py $R/meca_galaxie.png 3 2 $L; echo MECA
"$PY" -I -B $W/icone_np.py $D/Andromeda $D/Andromeda_Icone.png roulis=-10 | tail -1
"$PY" -I -B $W/paires.py paire $C | grep -i error; cp $S/v_paire.png $R/paire.png; echo PAIRE
"$PY" -I -B $W/paires.py comparaison $C | grep -i error; cp $S/v_comparaison.png $R/comparaison.png; "$PY" -I -B $W/paires.py noirs $C | grep -i error; cp $S/v_noirs.png $R/silhouettes.png; echo VOISINS
for c in RedGiant Pulsar Stardust Wormhole; do "$PY" -I -B $D/peindre_andromeda_sheriff.py $c | tail -1; cmp -s $D/couleurs/Andromeda_${c}_Metal.png $D/Andromeda_Metal.png && { rm $D/couleurs/Andromeda_${c}_Metal.png; echo "métal identique à la base : retiré"; }
 "$PY" -I -B $W/icone_np.py $D/couleurs/Andromeda_$c $D/couleurs/Andromeda_${c}_Icone.png roulis=-10 | tail -1; v hero,jeu cartes=$D/couleurs/Andromeda_$c suf=_$c bras; "$PY" -I -B $W/paires.py paire cartes=$D/couleurs/Andromeda_$c coul=$c | grep -i error; echo $c; done
"$PY" -I -B $W/planche.py $D/couleurs/planche_couleurs.png 3 1 $W/v_hero_r.png $W/v_hero_RedGiant.png $W/v_hero_Pulsar.png $W/v_hero_Stardust.png $W/v_hero_Wormhole.png
"$PY" -I -B $W/planche.py $D/couleurs/planche_jeu.png 5 2 $W/v_jeu_r_loupe.png $W/v_jeu_RedGiant_loupe.png $W/v_jeu_Pulsar_loupe.png $W/v_jeu_Stardust_loupe.png $W/v_jeu_Wormhole_loupe.png
"$PY" -I -B $W/planche.py $D/couleurs/planche_paires.png 1 2 $W/v_paireRedGiant.png $W/v_pairePulsar.png $W/v_paireStardust.png $W/v_paireWormhole.png
echo FINI
