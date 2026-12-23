# Journal : objets d'effets et textures MOSQUITO (pour reprendre)

- 2026-12-23 : début et fin. Lu : contrat, direction artistique, annexe du user, livraisons Reckoning et Dawnlotus.
- Scripts : `maille.py` (repris de Reckoning sans les veines ; laque à reflets d'huile, argent froid dessous), `build_effets.py` (géométrie, FBX, fiche),
  `pose_reine.json` (pose conseillée, lue par la fiche, les rendus et les contrôles), `verifier_effets.py`, `rendre_effets.py`,
  `../textures/build_textures.py` (numpy seul), `../textures/planche.py` (planche de contrôle).

## Repères
- Blender (x, y, z) -> Roblox (-x, z, y). Avant = -Y Blender. Gauche (G) = +X Blender. Une rotation de +a autour de X Blender = -a autour de X Roblox.

## Tours
- 1 : silhouette juste tout de suite ; défauts : antennes en arêtes de poisson, `Nervures_Corps` en étoile à 8 branches (une ARAIGNÉE), ailes vues par la tranche, ventre sans segments.
- 2 : antennes en plumes (diadème), yeux plus petits et inclinés, cerceaux sombres sous le ventre (4 ampoules), moustique affiné. Essai de nervures « qui poussent » : trop cassées, abandonné.
- 3 : nervures du corps dessinées à la main (6 départs inégaux, courbes, traverses), ailes plus larges et tournées (incidence), aiguille alignée sur la trompe, Reine de trois quarts.
- 4 : quadrillage d'argent du thorax retiré (il faisait panier) : il reste la lyre et deux liserés ; genoux plus fins ; test à 20 pixels sur fond clair et sombre : bon.
- 5 : laque trop violette -> vrai noir bleuté ; membranes plus fumées ; longueur ramenée à 1,0 ; trompe du moustique posé remontée au contact (elle entrait de 0,07).
- Textures : pattes en caoutchouc -> tronçons à coude net ; anneaux sur l'abdomen ; éclair aminci et courbé ; brume plus ample ; frisson moins en V.

## État final : 0 erreur, tout est livré. Relancer (chemins absolus, un Blender à la fois ou deux)
    "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <dossier>\build_effets.py        (~5 s)
    ... -P <dossier>\verifier_effets.py                                                                              (~5 s : verification.json)
    ... -P <dossier>\rendre_effets.py -- tout 128 .                                                                  (~3 min : rendus\)
    ... -P <dossier>\rendre_effets.py -- reine,moustique 24 travail 60                                               (essais rapides dans rendus\travail)
    "C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe" -I <textures>\build_textures.py        (~1 min), puis planche.py
Réglages : pose_reine.json (pose), TX / plaques (thorax), R_AB / COUPES (abdomen), AVANT_A / ARRIERE_A / CORDE (ailes), RAMPES dans maille.py (couleurs).
