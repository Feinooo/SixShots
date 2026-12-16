# Sons de l'OUVERTURE v5 — synthèse : docs/lobby_v5/ouverture/sons/ouverture_v5_sons.py

Mono 44,1 kHz 16 bits, faits maison (numpy + outils de audio/lobby_sons.py), aucun enregistrement.
M400 = sonie momentanée maximale (même mesure que audio/lobby/SONS.md : Revele_Standard -15 ... Revele_Limited
-7,4). Tous se jouent au volume de base 0,6 x volume des effets (comme les LB_), puis Ouverture dose selon la
rareté. Clés à remplir après envoi : table IDS en tête de src/StarterPlayerScripts/ClientLobby/OuvertureSons.lua
(clé = nom du fichier sans .wav). Tant qu'une clé est vide, un son déjà en ligne est joué à la place.

| fichier | durée | M400 | crête | rôle |
|---|---|---|---|---|
| OV5_Arrivee.wav | 1.10 s | -15.0 | -1.0 dBFS | Le projecteur s'allume (clonk 0,000), la caisse tombe et se pose (TOC 0,400), l'anneau LED s'éveille (0,420). Le jeu le lance 0,40 s avant que la caisse touche le socle. |
| OV5_Charge.wav | 2.00 s | -13.0 | -5.1 dBFS | Tension APRÈS le déclic (la vraie couleur est déjà montrée) : monte sans arrêt ; le jeu le coupe (fondu 60 ms) quand le couvercle saute. Volume dosé par rareté. |
| OV5_Eclat_1.wav | 0.90 s | -15.5 | -1.0 dBFS | Couvercle qui saute, léger (COMMON, RARE) : CLAC 0,000. Sous Revele_*. |
| OV5_Eclat_2.wav | 1.30 s | -13.0 | -1.0 dBFS | Couvercle qui saute, moyen (VERY RARE, EPIC) : CLAC 0,000 + whoum doux. Sous Revele_*. |
| OV5_Eclat_3.wav | 2.00 s | -11.0 | -1.0 dBFS | Couvercle qui explose (LEGENDARY, MYTHIC, LIMITED) : CLAC 0,000 + grand whoum + cristal. |
| OV5_Envol.wav | 0.70 s | -17.0 | -5.8 dBFS | L'arme jaillit en tournant : souffle + glissando, sommet ~0,35 (quand elle arrive en haut). |
| OV5_Scintille.wav | 2.60 s | -20.0 | -12.7 dBFS | Pluie d'étincelles / confettis, très doux (VERY RARE et plus). |
| OV5_Victoire.wav | 2.40 s | -11.5 | -2.6 dBFS | Ding-ding-ding-DING (DING à 0,330) quand le nom s'affiche, LEGENDARY et plus. |
| OV5_Jingle_Limited.wav | 4.00 s | -13.0 | -4.6 dBFS | Petite fête d'hiver (grelots + boîte à musique, mélodie maison) après la grosse cloche du LIMITED (le numéro #n / 100 est posé). |
| OV5_Pop.wav | 0.50 s | -16.0 | -2.6 dBFS | OPEN ALL : une caisse s'ouvre ; rejoué de plus en plus aigu (PlaybackSpeed 1,00 -> 1,26). |
| OV5_Recap.wav | 1.00 s | -13.0 | -2.4 dBFS | OPEN ALL : le récapitulatif se pose (accord à 0,200). |

## Instants mesurés dans les fichiers
- OV5_Arrivee
  - clonk du projecteur : **0.001** (prévu 0.000, écart +1 ms)
  - TOC sur le socle : **0.401** (prévu 0.400, écart +1 ms)
- OV5_Eclat_1
  - CLAC : **0.000** (prévu 0.000, écart +0 ms)
- OV5_Eclat_2
  - CLAC : **0.000** (prévu 0.000, écart +0 ms)
- OV5_Eclat_3
  - CLAC : **0.000** (prévu 0.000, écart +0 ms)
- OV5_Victoire
  - DING : **0.330** (prévu 0.330, écart -0 ms)
- OV5_Pop
  - clac : **0.004** (prévu 0.000, écart +4 ms)
- OV5_Recap
  - accord : **0.205** (prévu 0.200, écart +5 ms)
