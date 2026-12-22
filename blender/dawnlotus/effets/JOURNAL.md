# Journal : objets d'effets DAWNLOTUS (pour reprendre)

- 2026-12-22 : début. Méthode : les pétales géants sont dessinés DANS le bouton fermé (surface de révolution + décalage en
  spirale pour qu'ils se recouvrent comme de vrais pétales), puis ramenés dans leur repère (charnière à l'origine).
- Scripts : `build_effets.py` (géométrie + FBX + fiche), `outils_effets.py` (réimport + montage du lotus depuis fiche.json),
  `verifier_effets.py` (contrôles sur le FBX réimporté), `rendre_effets.py` (rendus depuis le FBX réimporté).
- Tour 1 (premier jet) : lotus déjà beau ; à corriger : coeur invisible à hauteur d'yeux, petits pétales dont les deux faces se
  croisaient (4 colonnes / 2 colonnes), bord des pétales facetté, taches de la koï en dents de scie.
- Tour 2 : rang intérieur plus court et plus ouvert, coeur relevé, base des pétales plus crème, lignes placées là où le bord
  tourne, voiles de koï plus longs, taches fusionnées, bagues d'or nettes sur la libellule.
- Tour 3 : pied évasé sous le coeur (plus de trou au centre), pointe du bouton fermée (0 trou au lancer de rayons), aucune tache
  de koï ne traverse une articulation, largeurs du contrat atteintes (0,55 / 0,45 / 0,34).
- Tour 4 : rendus finaux + contrôles (verification.json).
- Tour 5 : dômes de la koï remontés à fleur du voisin (une fine ligne se devine encore au pli, de très près : voir koi_or.png), demi-ouverture sans pétales qui se croisent, rendus finaux. ETAT : FINI, verification.json = 0 erreur.

## Choix notés
- Contrat « 8 ext + 8 mil + 6 int » respecté ; les pétales font tous 1,0 de haut, mais le lotus n'est beau que si le rang du milieu est
  réduit à 0,88 et le cœur à 0,53 (`echelle` dans fiche.json).
- Libellule : origine sous les pattes (elle se pose), pas au milieu du corps. Gauche (G) = +X (elle avance vers -Y).
- Pétale libre : longueur suivant Y. Eau : bord irrégulier, boîte de 2,0 x 2,0 pile.
- « Petale_Mil plus cambré » : sa cambrure est à peu près celle du grand (le grand doit déjà être très creusé pour enfermer le personnage).

## Relancer (dans l'ordre, chemins absolus)
    "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <dossier>\build_effets.py
    ... -P <dossier>\verifier_effets.py            (contrôles -> verification.json)
    ... -P <dossier>\rendre_effets.py -- tout 128  (ou : ferme,mi,ouvert,etang,koi... et le nombre d'échantillons)
