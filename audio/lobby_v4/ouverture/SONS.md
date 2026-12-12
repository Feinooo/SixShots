# Sons de l'OUVERTURE DES CAISSES (LOBBY v4) — synthèse : audio/lobby_v4/ouverture/ouverture_v4_sons.py

Mono 44,1 kHz 16 bits, faits maison (numpy, outils de audio/lobby_sons.py), aucun enregistrement.
Instants MESURÉS dans les .wav (même méthode que audio/lobby/SONS.md). M400 = sonie momentanée maximale.
Tous se jouent par S.son (Volume 0,6 x volume des effets) comme les autres LB_ ; le jeu dose ensuite le
volume selon la rareté (Ouverture.lua, table DOSAGE).

## LB_Caisse_Declic.wav
- durée 0.42 s ; crête -1.3 dBFS ; RMS -17.8 dBFS ; **M400 -16.0** (cible -16.0) ; sonie -16.2 ; richesse 16 ; centre 1969 Hz ; > 8 kHz 0.01 % ; < 150 Hz 3.8 %
- La serrure cède : cli à 0,000, CLAC à 0,045, inspiration qui monte (max ~0,27) et s'arrête net à ~0,30. À lancer 0,30 s AVANT le CLAC de LB_Caisse_Ouverture (RARE et plus).
  - cli : **0.000** (prévu 0.000, écart +0 ms) — crête locale -4.5 dBFS
  - CLAC : **0.045** (prévu 0.045, écart +0 ms) — crête locale -1.3 dBFS
  - inspiration : prévu 0.12 -> 0.30 s ; mesuré (bande 500-3000 Hz) : début 0.07, max 0.07, fin 0.29 s

## LB_Lot_Pieces.wav
- durée 1.00 s ; crête -4.1 dBFS ; RMS -17.9 dBFS ; **M400 -12.5** (cible -12.5) ; sonie -15.6 ; richesse 7 ; centre 2483 Hz ; > 8 kHz 0.01 % ; < 150 Hz 0.0 %
- Lot de pièces : tching doré à 0,000, cascade de 16 pièces 0,04 -> 0,70. Joué quand les pièces s'envolent vers le compteur.
  - tching : **0.000** (prévu 0.000, écart +0 ms) — crête locale -6.8 dBFS
  - cascade de pièces : prévu 0.04 -> 0.70 s ; mesuré (bande 1500-5000 Hz) : début 0.00, max 0.05, fin 0.72 s

## LB_Lot_XP.wav
- durée 1.00 s ; crête -2.8 dBFS ; RMS -18.1 dBFS ; **M400 -12.5** (cible -12.5) ; sonie -15.7 ; richesse 9 ; centre 2730 Hz ; > 8 kHz 0.01 % ; < 150 Hz 0.0 %
- Lot d'XP : arpège ré fa# la ré 0,00 -> 0,15, ACCORD scintillant à 0,200 (attaque mesurée ~0,215).
  - 1re note de l'arpège (ré) : **0.000** (prévu 0.000, écart +0 ms) — crête locale -12.4 dBFS
  - ACCORD : **0.216** (prévu 0.200, écart +16 ms) — crête locale -3.1 dBFS

## LB_Lot_Caisse.wav
- durée 0.90 s ; crête -2.7 dBFS ; RMS -16.5 dBFS ; **M400 -12.5** (cible -12.5) ; sonie -15.6 ; richesse 15 ; centre 1162 Hz ; > 8 kHz 0.00 % ; < 150 Hz 0.3 %
- Caisse gagnée : souffle 0,00 -> 0,11, toc de bois à 0,120, ta (la) 0,200, da (ré) 0,300.
  - toc de bois : **0.121** (prévu 0.120, écart +1 ms) — crête locale -3.4 dBFS
  - ta (la) : **0.200** (prévu 0.200, écart -0 ms) — crête locale -6.1 dBFS
  - da (ré) : **0.300** (prévu 0.300, écart -0 ms) — crête locale -2.7 dBFS

## LB_Recap_Carte.wav
- durée 0.24 s ; crête -3.2 dBFS ; RMS -19.1 dBFS ; **M400 -20.0** (cible -20.0) ; sonie -17.8 ; richesse 16 ; centre 1653 Hz ; > 8 kHz 0.02 % ; < 150 Hz 0.0 %
- Carte du récapitulatif : swish 0,00 -> 0,10, claquement doux à 0,080. PlaybackSpeed 0,95 -> 1,15.
  - swish : **0.097** (prévu 0.060)
  - pose : **0.081** (prévu 0.080, écart +1 ms) — crête locale -3.2 dBFS
