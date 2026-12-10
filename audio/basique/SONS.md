# Sons « revolver classique » des 5 skins de base (synthèse : audio/basique_sons.py)

Mono 44,1 kHz 16 bits. Pistes complètes normalisées à -1 dBFS de crête, couches à -3 dBFS.
Instants en secondes depuis le début du fichier (= début de l'action en jeu pour les pistes complètes),
MESURÉS dans le .wav (attaque = passage à 30 % de la montée de l'enveloppe ; « crête locale » = crête des
15 ms qui suivent). Les souffles n'ont pas d'attaque : on donne leur début et leur maximum prévus.

## Pour caler et équilibrer
- **Tir** : lancer la détonation licenciée ET Basique_Tir_Meca au même instant (attaque du chien à 0,000).
  Tir_Meca ~7 dB sous la détonation (Volume ≈ 0,45 x celui de la détonation) : on entend la queue de carcasse
  et l'index à 0,075 dans la traîne du coup, sans que ça claque par-dessus.
- Toutes les pistes complètes ont la même crête (-1 dBFS) mais pas le même « poids » : points de départ
  Vide 0,5 ; Sortie 0,5 ; Recharge 0,6 (crête = le CLAC) ; Inspect 0,45 (crête = la paume, tics de -6 à -11 dBFS) ;
  Kill : RMS(150 ms) -11,3 dBFS contre -9,8 pour kill_couteau -> même Volume que le couteau, ou x1,2 pour l'égaler.
- Pistes calées sur des animations de 0,55 s (sortie), 2,00 s (recharge), 4,40 s (inspection) : si une
  animation est accélérée, régler PlaybackSpeed dans le même rapport (ou rebâtir avec les couches).
- Un PlaybackSpeed au hasard entre 0,97 et 1,03 sur Tir_Meca / Vide évite l'effet « copier-coller » (±2 ms sur l'index).
- **Rebâtir une piste avec les couches** (gains utilisés AVANT mastering, en dB par rapport au coup le plus fort) :
  Recharge : Fermeture 0 ; Ouverture -6,9 ; Ejection -7,5 ; Cartouche -9,4 / -9,9 / -10,5 / -11,1 (poser chaque
  fichier 30 ms AVANT l'instant : son choc est à 0,030) ; déverrouillage = Index à PlaybackSpeed 0,85, -11,1 ;
  DouillesSol -12,4 (1er tintement à 0,000 -> poser à 0,55) ; Cliquet -14 (x9, tous les 42,5 ms dès 1,420) ;
  Souffle -13 / -14. Inspect : Paume 0 ; tics (Cliquet) -4,2 puis -5,3 / -6,6 / -7,7 / -8,9 / -10,2 ; clic (Index)
  -6,9 ; Souffle ≈ -11,5. Sortie : ChienArme 0 (posé à 0,385 : clics à 0,385 et 0,410) ; Paume -6 ; Souffle -10,5.
  Tir_Meca : ChienAbattu 0 ; Index -6,9 à 0,075. Le mastering des pistes (saturation douce) resserre ces écarts
  d'environ 1/4 ; les couches n'ont pas de réverbération (les pistes ont une petite pièce, mix 0,10).

## Basique_Tir_Meca.wav
- durée 0.35 s ; crête -1.0 dBFS ; RMS -20.8 dBFS (RMS des 150 premières ms -17.1 dBFS)
- Couche mécanique SOUS la détonation : chien qui s'abat (clac sec + queue de carcasse ~0,15 s), frottement du barillet, index à 0,075. Aucune détonation.
  - chien abattu (poser la détonation ici) : **0.000** (prévu 0.000) — crête locale -1.0 dBFS
  - index du barillet : **0.075** (prévu 0.075) — crête locale -5.0 dBFS
  - rotation du barillet (très faible) : 0.015 -> 0.135 s

## Basique_Vide.wav
- durée 0.30 s ; crête -1.0 dBFS ; RMS -23.3 dBFS (RMS des 150 premières ms -20.2 dBFS)
- Tir à vide : clic sec et creux du chien sur une chambre vide + petit tic d'indexation.
  - chien sur chambre vide : **0.000** (prévu 0.000) — crête locale -1.0 dBFS
  - index du barillet : **0.075** (prévu 0.075) — crête locale -7.3 dBFS

## Basique_Sortie.wav
- durée 0.65 s ; crête -1.0 dBFS ; RMS -21.0 dBFS (RMS des 150 premières ms -20.7 dBFS)
- Sortie : frottement cuir/tissu + souffle du demi-tour, l'arme se cale dans la paume, armement « tch-tchk ».
  - frottement cuir/tissu : 0.00 -> 0.22 s
  - souffle (demi-tour) : 0.00 -> 0.30 s, maximum vers 0.14 s
  - paume (choc sourd) : **0.331** (prévu 0.330) — crête locale -5.3 dBFS
  - armement clic 1 : **0.386** (prévu 0.385) — crête locale -8.0 dBFS
  - armement clic 2 (le plus fort) : **0.410** (prévu 0.410) — crête locale -1.0 dBFS

## Basique_Recharge.wav
- durée 2.25 s ; crête -1.0 dBFS ; RMS -25.4 dBFS (RMS des 150 premières ms -24.9 dBFS)
- Recharge complète (2,00 s + traîne) : poignet, déverrouillage, ouverture, éjection, douilles au sol, 4 cartouches, CLAC de fermeture, 9 tics de cliquet, retour en joue.
  - coup de poignet : 0.00 -> 0.16 s, maximum vers 0.05 s
  - déverrouillage : **0.080** (prévu 0.080) — crête locale -9.4 dBFS
  - barillet ouvert (butée) : **0.220** (prévu 0.220) — crête locale -6.2 dBFS
  - éjection (début du shhk) : **0.360** (prévu 0.360) — crête locale -7.4 dBFS
  - 1er tintement de douille au sol : **0.551** (prévu 0.550) — crête locale -13.2 dBFS
  - cartouche 1 (choc, glissement 30 ms avant) : **0.800** (prévu 0.800) — crête locale -7.3 dBFS
  - cartouche 2 (choc, glissement 30 ms avant) : **0.920** (prévu 0.920) — crête locale -10.2 dBFS
  - cartouche 3 (choc, glissement 30 ms avant) : **1.040** (prévu 1.040) — crête locale -9.2 dBFS
  - cartouche 4 (choc, glissement 30 ms avant) : **1.160** (prévu 1.160) — crête locale -9.9 dBFS
  - FERMETURE (le plus fort) : **1.400** (prévu 1.400) — crête locale -1.0 dBFS
  - cliquet 1 : **1.419** (prévu 1.420) — crête locale -6.6 dBFS
  - cliquet 2 : **1.462** (prévu 1.462) — crête locale -12.5 dBFS
  - cliquet 3 : **1.505** (prévu 1.505) — crête locale -14.5 dBFS
  - cliquet 4 : **1.547** (prévu 1.547) — crête locale -15.3 dBFS
  - cliquet 5 : **1.590** (prévu 1.590) — crête locale -13.3 dBFS
  - cliquet 6 : **1.632** (prévu 1.632) — crête locale -13.8 dBFS
  - cliquet 7 : **1.675** (prévu 1.675) — crête locale -12.9 dBFS
  - cliquet 8 : **1.717** (prévu 1.718) — crête locale -12.6 dBFS
  - cliquet 9 : **1.760** (prévu 1.760) — crête locale -13.9 dBFS
  - retour en joue : 1.53 -> 1.83 s, maximum vers 1.65 s

## Basique_Inspect.wav
- durée 4.65 s ; crête -1.0 dBFS ; RMS -27.4 dBFS (RMS des 150 premières ms -29.5 dBFS)
- Inspection (4,40 s + traîne) : souffles des gestes, 6 tics du barillet qui ralentit, frottement de paume, recalage dans la paume + petit clic.
  - la main lève l'arme : 0.05 -> 0.45 s, maximum vers 0.19 s
  - tic 1 : **0.704** (prévu 0.704) — crête locale -5.8 dBFS
  - tic 2 : **0.796** (prévu 0.796) — crête locale -6.7 dBFS
  - tic 3 : **0.901** (prévu 0.901) — crête locale -8.0 dBFS
  - tic 4 : **1.026** (prévu 1.026) — crête locale -8.9 dBFS
  - tic 5 : **1.188** (prévu 1.188) — crête locale -9.8 dBFS
  - tic 6 : **1.580** (prévu 1.580) — crête locale -10.8 dBFS
  - bascule (+ frottement de paume à 1.90) : 1.87 -> 2.29 s, maximum vers 2.02 s
  - retour : 3.72 -> 4.08 s, maximum vers 3.85 s
  - paume (choc sourd) : **4.251** (prévu 4.250) — crête locale -1.0 dBFS
  - petit clic métallique : **4.270** (prévu 4.270) — crête locale -1.8 dBFS

## Basique_Kill.wav
- durée 0.65 s ; crête -1.0 dBFS ; RMS -17.4 dBFS (RMS des 150 premières ms -11.3 dBFS)
- Kill des 5 skins de base : « THOCK » grave et mat + douille de laiton claire et chaude (frémissement lent) + 2 petits rebonds.
  - thock (grave, mat) : **0.000** (prévu 0.000) — crête locale -1.0 dBFS
  - douille (laiton) : **0.010** (prévu 0.010) — crête locale -1.1 dBFS
  - rebond 1 : **0.135** (prévu 0.135) — crête locale -9.7 dBFS
  - rebond 2 : **0.202** (prévu 0.205) — crête locale -15.2 dBFS

## Couche_ChienArme.wav
- durée 0.28 s ; crête -3.0 dBFS ; RMS -23.7 dBFS (RMS des 150 premières ms -21.0 dBFS)
- Armement du chien : 2 clics à 25 ms, le 2e plus fort (le chien se bloque).
  - clic 1 : **0.001** (prévu 0.000) — crête locale -10.7 dBFS
  - clic 2 (le plus fort) : **0.025** (prévu 0.025) — crête locale -3.0 dBFS

## Couche_ChienAbattu.wav
- durée 0.30 s ; crête -3.0 dBFS ; RMS -23.1 dBFS (RMS des 150 premières ms -20.1 dBFS)
- Chien qui s'abat (tir) : clac sec + carcasse qui sonne ~0,15 s + petite masse grave.
  - chien abattu : **0.000** (prévu 0.000) — crête locale -3.0 dBFS

## Couche_Index.wav
- durée 0.12 s ; crête -3.0 dBFS ; RMS -24.4 dBFS (RMS des 150 premières ms -24.4 dBFS)
- Indexation du barillet : « tk » net. À PlaybackSpeed 0,85 = le déverrouillage de la recharge.
  - index : **0.000** (prévu 0.000) — crête locale -3.0 dBFS

## Couche_Ouverture.wav
- durée 0.30 s ; crête -3.0 dBFS ; RMS -21.3 dBFS (RMS des 150 premières ms -18.3 dBFS)
- Barillet qui bute en position ouverte : clac métallique moyen + petit rebond.
  - butée : **0.000** (prévu 0.000) — crête locale -3.0 dBFS
  - petit rebond (discret, dans la queue) : 0.018 s

## Couche_Fermeture.wav
- durée 0.45 s ; crête -3.0 dBFS ; RMS -26.8 dBFS (RMS des 150 premières ms -22.0 dBFS)
- Fermeture du barillet : CLAC métallique franc (le coup le plus fort de la recharge).
  - CLAC : **0.000** (prévu 0.000) — crête locale -3.0 dBFS

## Couche_Ejection.wav
- durée 0.25 s ; crête -3.0 dBFS ; RMS -21.9 dBFS (RMS des 150 premières ms -19.7 dBFS)
- Éjection : « shhk » des 6 douilles qui glissent hors des chambres + choc de fin de course.
  - début du shhk : **0.000** (prévu 0.000) — crête locale -3.0 dBFS
  - fin de course : **0.085** (prévu 0.085) — crête locale -9.1 dBFS

## Couche_DouillesSol.wav
- durée 0.65 s ; crête -3.0 dBFS ; RMS -18.2 dBFS (RMS des 150 premières ms -14.3 dBFS)
- 6 douilles de laiton qui tombent et tintent au sol, lointaines (rebonds irréguliers).
  - 1er tintement : **0.001** (prévu 0.000) — crête locale -4.4 dBFS
  - tous les tintements (s) : 0.000, 0.051, 0.071, 0.095, 0.151, 0.220, 0.221, 0.294, 0.351, 0.377

## Couche_Cartouche.wav
- durée 0.15 s ; crête -3.0 dBFS ; RMS -22.0 dBFS (RMS des 150 premières ms -22.0 dBFS)
- Une cartouche qui entre : glissement de 30 ms puis choc mat à 0,030 (poser 30 ms avant l'instant).
  - glissement : 0.000 -> 0.030 s
  - choc mat : **0.030** (prévu 0.030) — crête locale -3.0 dBFS

## Couche_Cliquet.wav
- durée 0.08 s ; crête -3.0 dBFS ; RMS -21.2 dBFS (RMS des 150 premières ms -21.2 dBFS)
- Un tic de cliquet du barillet qui tourne (petit, sec).
  - tic : **0.000** (prévu 0.000) — crête locale -3.0 dBFS

## Couche_Paume.wav
- durée 0.25 s ; crête -3.0 dBFS ; RMS -21.4 dBFS (RMS des 150 premières ms -19.2 dBFS)
- L'arme se cale dans la paume : choc sourd doux + cliquetis à 6 ms + petit clic à 20 ms.
  - choc sourd : **0.001** (prévu 0.000) — crête locale -3.0 dBFS
  - cliquetis : **0.006** (prévu 0.006) — crête locale -5.4 dBFS
  - petit clic : **0.020** (prévu 0.020) — crête locale -6.2 dBFS

## Couche_Souffle.wav
- durée 0.35 s ; crête -3.0 dBFS ; RMS -15.3 dBFS (RMS des 150 premières ms -14.5 dBFS)
- Souffle de geste (l'arme bouge dans l'air) : 0,35 s, maximum vers 0,14 s.
  - souffle : 0.00 -> 0.35 s, maximum vers 0.14 s
