# Compte rendu : sons de SWITCHBACK

- **Livré** : 30 sons (16 pour le couteau, 14 pour le Sheriff), chacun avec son image, tous refaits par `switchback_sons.py` ; `SONS.md` (niveaux, instants, branchement), `contacts.json`, `JOURNAL.md`.
- **Le tir** : détonation sèche, lame-canon qui vibre (2 100, 3 350, 4 900 Hz), clac à 0,045 s, clac à 0,095 s. Il passe les dix règles de `audio/tirs/mesures.py`. Son plus proche voisin parmi les 45 autres
  tirs est le Zenith, à 6,3 (les autres tirs ont leur voisin à 5,7 en médiane : plus c'est grand, plus c'est différent).
- **Un seul atelier** : pour les kills, le son le plus proche du couteau est celui de son Sheriff (rangs 1, 3 et 5, sur 28 sons du même rang).
- **Calé** sur les NOTES.md de FOLDED et de FANNED OUT. Mêlés aux sons de kill, les coups forts des finishers ressortent ; le petit reflet de FOLDED (0,17 s) est couvert par le kill.
- **Cinq passages d'autocritique** : basses trop fortes, clac de 0,045 s noyé, note seule qui sonnait « casserole », arcs plus forts que les clacs, fin de tir coupée net. Tous corrigés, mesures à l'appui.
- **Gestes du couteau** : `KS_Sortie` et `KS_Inspect` sont calés sur le `contacts.json` mesuré sur la vidéo (CLAC à 0,352 s ; quatre arcs, CLAC à 3,285 s). `KS_Attente_A` et `KS_Attente_B` suivent le même fichier, qui les dit
  encore **provisoires**. S'il change : recopier la liste `GESTES`, relancer le son. Inspection et attentes du Sheriff : ma proposition, les gestes n'existent pas encore.
- **Moins réussi** : sous une vraie détonation à -5 dB, le premier clac ne ressort que 4 fois sur 6 (essai avec une détonation fabriquée) : je propose -6 dB. `SS_Kill_2` est 0,4 dB sous la valeur visée.
- **Pas vérifié** : personne n'a écouté. Rien n'a été essayé dans le jeu ni sur un téléphone. Kill et finisher ensemble, aux volumes conseillés, dépassent 0 dB (jusqu'à +3,5 dB au couteau SWITCHBACK, +4 au couteau ANDROMEDA) : écouter si ça sature.
