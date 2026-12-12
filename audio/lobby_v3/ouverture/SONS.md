# Sons de l'OUVERTURE DES CAISSES (LOBBY v3) — synthèse : audio/lobby_v3/ouverture_sons.py

Mono 44,1 kHz 16 bits, faits maison (numpy, outils de audio/lobby_sons.py), aucun enregistrement.
Instants MESURÉS dans les .wav (même méthode que audio/lobby/SONS.md). M400 = sonie momentanée maximale.
Tous se jouent par S.son (Volume 0,6 x volume des effets) comme les autres LB_ ; le jeu fait varier
Volume et PlaybackSpeed de Choc et de Fente_Note pour la montée.

## LB_Caisse_Choc.wav
- durée 0.42 s ; crête -1.0 dBFS ; RMS -15.6 dBFS ; **M400 -15.2** (cible -15.0) ; sonie -15.4 ; richesse 15 ; centre 706 Hz ; > 8 kHz 0.01 % ; < 150 Hz 2.0 %
- Une secousse : coup de bois à 0,000, rebond et loquet dans les 80 ms, petit éclat de lumière. À jouer sur chaque secousse (Volume 0,6 x 0,55 -> 1,0 ; PlaybackSpeed 0,96 -> 1,10).
  - coup de la caisse : **0.000** (prévu 0.000, écart +0 ms) — crête locale -1.0 dBFS

## LB_Caisse_Tension.wav
- durée 2.80 s ; crête -8.3 dBFS ; RMS -24.9 dBFS ; **M400 -17.0** (cible -17.0) ; sonie -23.3 ; richesse 16 ; centre 1787 Hz ; > 8 kHz 0.01 % ; < 150 Hz 9.6 %
- Tension : souffle + grondement + roulement qui se resserre, tout monte du silence jusqu'à 2,8 s. Lancée à la 1re secousse, coupée (fondu 60 ms) au CLAC de l'ouverture.
  - montée : prévu 0.00 -> 2.80 s ; mesuré (bande 150-6000 Hz) : début 1.51, max 2.70, fin 2.76 s

## LB_Fente_Note.wav
- durée 0.90 s ; crête -5.6 dBFS ; RMS -21.1 dBFS ; **M400 -17.0** (cible -17.0) ; sonie -20.5 ; richesse 5 ; centre 972 Hz ; > 8 kHz 0.00 % ; < 150 Hz 0.0 %
- Ting de la lumière qui fuit (la, A5) à 0,000. PlaybackSpeed 1 ; 1,122 ; 1,260 ; 1,335 ; 1,498 ; 1,682 ; 2,0 = la, si, do#, ré, mi, fa#, la (ré majeur).
  - ting : **0.000** (prévu 0.000, écart +0 ms) — crête locale -6.2 dBFS

## LB_Caisse_Pop.wav
- durée 0.60 s ; crête -1.0 dBFS ; RMS -16.4 dBFS ; **M400 -13.5** (cible -13.5) ; sonie -15.2 ; richesse 16 ; centre 1430 Hz ; > 8 kHz 0.03 % ; < 150 Hz 0.5 %
- Une caisse du lot qui saute : CLAC à 0,000, notes ré-fa#-la de 0,020 à 0,110.
  - CLAC : **0.000** (prévu 0.000, écart +0 ms) — crête locale -1.0 dBFS
  - 1re note (ré) : **0.025** (prévu 0.020, écart +5 ms) — crête locale -2.7 dBFS

## LB_Texte_Pop.wav
- durée 0.20 s ; crête -5.5 dBFS ; RMS -18.9 dBFS ; **M400 -21.0** (cible -21.0) ; sonie -18.0 ; richesse 10 ; centre 1094 Hz ; > 8 kHz 0.00 % ; < 150 Hz 0.0 %
- Pop doux d'un texte / d'une carte qui tombe, attaque à 0,000.
  - pop : **0.000** (prévu 0.000, écart +0 ms) — crête locale -5.5 dBFS
