# Journal : finishers ALL ABOARD et END OF THE LINE (couteau LAST TRAIN, id interne LastTrain)

Dossier de livraison : `docs/couteaux/finishers/lasttrain/`. Rien d'autre n'est touché (ni `src/`, ni Studio, ni git, ni mémoire, ni le Blender ouvert).

## Où j'en suis
- [x] Lu : contrat, leçons, DA §0.4 et §4, AJOUTER_UN_COUTEAU §5, Couteaux, Finishers.client, OutilsPremium, FinisherMonarch et son banc, en-têtes des autres, sons LT.
- [x] `train.py` -> `LastTrain_Effets.fbx` (19 maillages, 3 repères ; 3 996 triangles affichés pour ALL ABOARD, 8 144 pour END OF THE LINE) ; `etude/maquette.py` le montre seul.
- [x] `textures.py` -> `LT_Bouffee.png`, `LT_Rond.png` (256 x 256, gris, éclairés du dessus).
- [x] `FinisherLastTrain.lua`, écrit et relu ligne par ligne.
- [x] Banc d'essai (`etude/banc.py`, parti de celui du Monarch, avec un Blockcast qui ignore ce qu'il touche au départ, comme le vrai) : 888 bonnes sur 890 ; reste
  une main à 0,58 stud dans un mur au tirage 329 (0,45 toléré), dans les deux versions.
- [x] Images d'étude (`etude/etude.py`) : 9 planches et 2 films, regardées ; trois séries de retouches faites d'après elles.
- [x] `NOTES.md`
- [ ] Essai dans Studio par le pilote (liste : `NOTES.md` §6), puis retouches.

## Décisions
- **Le train est un dessin de lumière** : volumes bleu nuit translucides (35 à 42 %) + arêtes orange fines, pleines sur la locomotive, à 70 % sur les wagons.
  Écart avec « 45 % au plus » : ça ne vaut que pour les surfaces.
- **Une seule locomotive** (9 x 6 x 3,8), réduite pour ALL ABOARD (4,5 de haut). Tueur à moins de 5 studs : x 0,75 pour le grand train, x 0,90 pour ALL ABOARD
  (à 0,75 la victime assise cachait la cheminée, et la locomotive ne se lisait plus). Pleine taille à partir de 8 studs.
- **Rien hors des deux ronds** : Roblox n'a pas de plan de coupe. Chaque tronçon qui traverse un rond est raccourci dans sa longueur (Size), pile au plan du rond.
  Locomotive en 3 tronçons, wagon en 2 moitiés identiques (même maillage retourné). Roues et bielle se montrent d'un coup, une fois tout entières passées.
- **Aucun choc, par le calcul** : ALL ABOARD, la victime est soulevée et part AVANT que la locomotive la rejoigne ; le siège arrive sous elle à vitesse relative nulle.
  END OF THE LINE : elle saute dans une bouffée (0,99) et a disparu à 1,10, locomotive encore à 5 studs ; on la retrouve à la fenêtre du dernier wagon.
- **Vitesse d'END OF THE LINE** = longueur du train / 0,45 s : les jonctions passent pile sur les « ta-tac » du son (1,20 / 1,335 / 1,44 / 1,545 / 1,65).
  Le rond de droite est avancé pour que la queue y soit rentrée à 1,87, juste avant que les rails s'effacent.
- Traverses posées pile sur les 10 coups de bois du son ; les rails avancent avec elles.
- La place libre se mesure par `workspace:Blockcast` (toute la section du train), lancé d'un demi-stud en arrière, plus des rayons.
- **Voie** : droit devant dès que chaque côté a 1,5 stud ; elle pivote vers le fond si on y gagne vraiment ; vers le tueur seulement s'il n'y a rien d'autre
  (à -60 degrés, la victime lui fonçait dans les yeux).

## Trouvé et corrigé grâce au banc et aux images
Pièces utilisées avant d'être fabriquées ; roues et bielle pas à l'échelle ; bras levés dans le mur de derrière ; caisse à moitié dans la zone de départ du tir ;
fumée de cheminée dans un plafond bas ; bouffée trop petite pour cacher le corps ; saut trop tardif (la locomotive arrivait sur elle) ; anneaux de fin trop pâles.

## Retouche du 2026-12-31 (captures en jeu du pilote + audit d'équité, défauts 2 et 7) : terminée hors Studio
Demandé : une locomotive pleine et non en fil de fer, de la vraie vapeur au lieu de rochers de verre, des wagons à 0,22 / 0,45, la locomotive qui ne cache
un point que 0,12 s au plus, et une voie courte pour qui ne voit pas la victime.
- [x] `train.py` refait (couleurs de sommets lissées, laiton à part, plus de `Rond`), `textures.py` refait (vapeur plus blanche, sans plis).
- [x] Module : `PASSAGE`, `lente` / `traitLent`, `COURONNE`, `f.portee`, ronds en image + bouffées, `VAPEUR` à 246,249,255. ALL ABOARD jusqu'à 50 studs/s.
- [x] `etude/couverture.py` : 0,120 s au pire. Tableau dans `NOTES.md` §0.
- [x] Banc : 899 bonnes sur 904, dont deux situations nouvelles vues par un autre joueur (de côté, à 40 studs) : mes vues de côté utilisaient jusque-là les
  transparences calculées pour l'écran du tueur. Les murs de chaque tirage ont maintenant leur propre graine : avant, changer le nombre de bouffées changeait les murs, et
  deux passages ne se comparaient pas. Reste une main dans un mur (tirages 149, 277, 286 ; l'ancien module l'a aussi sur 149 et 277).
- [x] Planche `etude/0_avant_apres.jpg`, planches 1 à 9 et les deux films refaits ; `NOTES.md` à jour.
- [ ] Pilote : renvoyer le FBX et les deux PNG, poser le module EN MÊME TEMPS que le FBX, puis `NOTES.md` §6, point 0.

Trouvé en regardant les images : roues ouvertes à l'arrière (vues de dessous, victime en l'air), rond vu par la tranche réduit à un trait, vapeur grise en
« chou-fleur ». Point encore faible : de côté, le rond de droite n'est que quelques bouffées séparées.
