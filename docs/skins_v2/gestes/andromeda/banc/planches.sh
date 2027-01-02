#!/bin/bash
# toutes les planches finales, sans Blender (6 minutes) :  bash planches.sh <python ou enveloppe> <dossier de sortie>
cd "$(dirname "$0")"; E() { bash "$PYTHON" apercu.py "$SORTIE" "$@"; }; PYTHON=$1; SORTIE=$2
(E sortie ech=2 col=6; E tir_hanche ech=2 col=6; E tir_visee ech=2 col=6; E attente_alignement ech=2 col=6) &
(E recharge ech=2 col=6; E attente_ronde ech=2 col=7; E mort ech=2 col=8 amb=ombre) &
(E inspection ech=2.4 col=6) &
(E kill_{1,2,3,4,5}:.033,.083,.15,.25,.38,.47,.6,.8 ech=1.6 col=8 cadre=880,440,1420,960 nom=kills) &
(E repos_{0,1,2,3,4,5} ech=1.5 col=6 cadre=900,480,1440,1000 nom=repos_jour; E repos_{0,1,2,3,4,5} ech=1.5 col=6 cadre=900,480,1440,1000 nom=repos_ombre amb=ombre) &
wait
