# JOURNAL : sons du MONARCH (WINGBEAT) et du QUICKDRAW

Livraison : `audio/couteaux/monarch/` et `audio/couteaux/quickdraw/`, nulle part ailleurs. Commande : `DIRECTION_ARTISTIQUE.md` §0.3, §0.4,
§1.4 à §1.6, §3.4, §3.5. Lancer : Python de Blender `-I audio/couteaux/monarch/monarch_sons.py [noms...]`, pareil pour `quickdraw_sons.py`.

## OÙ J'EN SUIS

- [x] Lectures (contrat, DA, prompt B1, B3, son de kill, scripts couteau_baril / hollyquill, table SONS d'ArenaJeu)
- [x] Mesure des références du Classic (chiffres plus bas)
- [x] `monarch/outils_sons.py` (synthèse, mesures, images, partagé par les deux) + `monarch_sons.py`
- [x] `quickdraw_sons.py`
- [x] Tour 1 : trop pointu et trop maigre -> `tasser` ; fermeture trop grave ; tics trop graves ; graine fixe par pièce
- [x] Tour 2 : swishs rapprochés du Classic, contacts doubles du papillon, petites ailes du finisher remontées
- [x] Tour 3 : les 24 .png regardés un par un ; swishs à moins de 1 dB du Classic (sonie ET 200 Hz-6 kHz) ; acuité comparée
- [x] contacts.json (version de 03:13, plus marquée provisoire) : 30 contacts sur 30 à 5 ms près
- [x] `SONS.md` des deux dossiers (écrits par les scripts), deux passes identiques à l'octet, formats et bords vérifiés
- [ ] Personne n'a écouté. Si contacts.json change encore : changer INSTANTS en tête de `monarch_sons.py`, relancer, lire la dernière ligne

## CONSTATS

- `audio/couteau_baril/` ne contient PAS les swishs ni la sortie du Classic : ce sont des sons du Creator Store (coupSwish 9119749145,
  sortieShing 9119743543, sortieShingQueue 9113450910, sortieClic 9114770858, sortieClac 9125933744, sortieTup 9113532802). Je les ai lus
  dans le dossier temporaire de la session, pour les MESURER seulement. Rien d'eux n'entre dans nos fichiers ni dans le dépôt.
- Le son commun de kill (`kill_couteau.wav`) est joué à Volume 1,5 x réglage des effets 0,8 : sa crête dépasse déjà 0 dBFS seul (+0,6).
- `coupFinisher` n'a aucun son : la coupe est dans le son du finisher. `MN_Finisher` doit donc porter aussi le souffle de la lame.
- Le swish du Classic culmine à 0,070 s de son départ (pas 0,04) ; la DA demande 0,04 pour les nôtres : gardé.
- Classic en jeu (volumes de la table SONS, réglage des effets à 1) : swish sonie 100 ms -18,7, bande 200 Hz-6 kHz -18,8 ; sortie complète -17,6 ;
  kill commun -5,7 (400 ms : -10,1) ; finisher commun -6,5 (400 ms : -9,4). HQK_Sortie -15,1, HQK_Inspect -12,9.
- `choregraphie.py` (agent des gestes) : lame et manche B ne claquent pas ensemble (0,555 puis 0,570, etc.) -> clés `avant_*` ; à la fin du
  2e frémissement les ailes se retouchent à 0,80. contacts.json du 02:53 est PROVISOIRE (copie de la DA) : le relire à la fin.

## DÉCISIONS

- Une graine par PIÈCE de métal, pas par fichier : la rugosité du choc est un tirage au sort qui changeait le timbre d'un son à l'autre.
- MN_InspectA 2,10 s et MN_InspectB 2,38 s (la DA disait 1,95 et 2,25 : le choc mat y tombait sur la dernière image du fichier, donc coupé).
- MN_Kill : notes à partir de 0,11 s (le choc du kill commun est à 0,05), entre 587 et 988 Hz, là où le kill commun n'a rien.
- MN_Finisher : un souffle de lame de 0,33 à 0,52 s ajouté (la coupe n'a pas de son à elle) ; de 1,00 à 1,50 s, des zéros.
- `pose` à 1,22 s dans MN_InspectA : contact ajouté par l'agent des gestes (« pose en main, très doux »), 10 dB sous le choc mat de la paume.
- Acuité (calcul simplifié d'après DIN 45692, 50 ms les plus forts) : swish du Classic 2,36, les nôtres 2,24 à 2,47 ; sortie du Classic 3,69,
  MN_Sortie 1,68, QD_Sort 1,55 à 1,58. Rien n'est plus perçant que ce que les joueurs entendent déjà.
- FinisherMonarch.lua joue MN_Finisher à 1,05 : c'est 2,2 dB sous le volume conseillé (1,35). À trancher par le pilote.
