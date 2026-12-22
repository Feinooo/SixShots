# Journal : objets d'effets RECKONING (pour reprendre)

- 2026-12-22 : début. Lu : CONTRAT_EFFETS, DIRECTION_ARTISTIQUE, FinisherReckoning.lua, OutilsPremium.lua (gabarits / pose), travail Dawnlotus.
- Scripts : `maille.py` (maillage, normales, veines DÉCOUPÉES dans la surface, occlusion peinte, export), `build_effets.py` (géométrie + FBX + fiche),
  `poses.py` (formules de FinisherReckoning.lua recopiées en Python, repère Roblox -> Blender), `verifier_effets.py`, `rendre_effets.py`.

## Repères (à ne pas confondre)
- Blender (x, y, z) -> cadre du code (Roblox) : (-x, z, y). Avant = -Y Blender = -Z Roblox. Droite du Juge = -X Blender.
- Une rotation de +a autour de X Roblox = -a autour de X Blender.

## Constats en lisant le code (avant de modéliser)
- PAUPIÈRES : le code fait `CFrame.Angles(rad(-52), 0, 0)` pour la paupière du HAUT. Dans le repère du code, l'avant est -Z : un angle négatif
  fait DESCENDRE l'avant. Il faut donc H = +52 et B = -52 (à vérifier en rendu avec poses.py).
- Plateau : la victime est posée à 0,12 stud du BAS de la boîte du plateau, dans l'axe du crochet. Avec 0,42 de haut et K = 13 il n'y a que 5,46 studs :
  un personnage de 6 studs a le crochet dans la tête. Le code lit la hauteur réelle (`chute`) : fait à 0,51 puis 0,53 (paramètre PLAT_H ; à 0,51 la tête touchait le joug quand le plateau se balance).
- Le pied s'enfonce tout seul (`enfonce`) : le sol du jeu passe vers z = 0,18 du modèle (plateau de 0,53). Le socle doit être beau AU-DESSUS.
- Balance = colonne + fléau droit + pointe au-dessus = croix. Donc fléau en arc, gros oeil en amande au centre, rien qui dépasse au-dessus.
- Juge : capuchon blanc = jamais pointu ; pas moine, pas faucheuse. Corps de marbre NOIR (mains, vide du capuchon) sous une robe de marbre BLANC.
- Bras droit : manche du maillet parallèle à l'avant-bras, il dépasse de 0,2 x kM derrière la main : le pommeau doit passer SOUS le poignet.

## Tours
- Tour 1 (premier jet) : balance déjà juste ; Juge trop « pion d'échecs » (anneaux de cou, gros globe rond, tuyaux d'orgue).
- Tour 2 : Juge refait en deux couches (manteau ouvert à galons d'or sur une robe plissée), capuchon qui retombe sur les épaules, main gauche de
  marbre noir tendue vers le côté, manches doublées de cramoisi, oeil = amande VERTICALE de lumière seule dans le vide du capuchon.
- `Lueur_Juge_Oeil` : un grain de 1 mm caché dans le tissu recentre la boîte de la pièce sur l'axe des paupières (le code tourne autour du centre de la boîte).
- Tour 3 : prunelles (balance : iris d'or + pupille ; Juge : pupille flottante), main gauche x1,22, plis des manches plus creusés, éclipse en croissant (large d'un côté)
  au lieu d'un soleil à piquants, amande d'or sur la face du maillet vue par le tueur. Rendu `balance_oeil` : avec les signes du code l'oeil RESTE FERMÉ (4e image).
- `maille.py/nettoyer` : fusionne les faces coplanaires après la découpe des veines (robe : 660 -> 200 triangles de veines).
- Tour 4 : diadème = fléau de balance posé sur le capuchon, dalles noires brisées au pied, dos du capuchon, sceau allégé pour tenir les 400 triangles des éclats.
- Tour 5 (premier passage de `verifier_effets.py`, 18 alertes triées) : vrais défauts corrigés = cornes du berceau touchées par le fléau à 23 degrés, anneaux des
  plateaux qui mordaient la volute, iris et pupille qui mordaient les paupières fermées, cavité du capuchon trop petite pour les paupières ouvertes, tête du
  personnage contre le joug. Contacts VOULUS (listés avec leur raison dans verification.json) : épaules sous le capuchon, main sur le manche, manche du bras abattu
  contre la robe et l'étole, avant-bras dans le capuchon pendant 36 ms de la frappe (le code replie l'épaule vers le centre, on ne peut pas l'éviter côté modèle).
- Tour 6 : sabot élargi (le fléau reste assis quand il penche), veine du dos retirée, veine cassée du manteau refaite, grosses pierres noires soulevées aux
  deux coins du Juge (la silhouette n'est plus un simple cône), dos du capuchon adouci, grain de recentrage redevenu invisible (la cavité agrandie le montrait).

## État final : 0 erreur au contrôle, tout est livré
Relancer, dans cet ordre, un seul Blender à la fois (chemins absolus) :
    "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <dossier>\build_effets.py        (~10 s : FBX, fiche.json, temoins.json)
    ... -P <dossier>\verifier_effets.py                                                                              (~20 s : verification.json)
    ... -P <dossier>\rendre_effets.py -- tout 72 .                                                                   (~4 min : rendus\)
    ... -P <dossier>\rendre_effets.py -- juge,balance 24 travail                                                     (essais rapides dans rendus\travail)
Réglages en haut de build_effets.py : PLAT_H (hauteur du plateau), EP / CO / MA (bras droit), OJ_INC (regard), PRUNELLE_JUGE (False = amande de lumière sans pupille).

## À dire au pilote (code non modifié)
- Lignes 34-35 : signes des paupières à inverser (H = 52, B = -52), sinon les deux yeux restent fermés.
- Ligne 145 : 0.72 -> 0.92 (hauteur réelle du bout du fléau penché).
- Frappe du Juge : la tête du maillet arrive à 1,1 stud du sol et s'enfonce de ~1 stud ; viser plus haut réduit seulement (0.25 -> 0.42 : mesuré à 0,6 stud). C'est crédible (il écrase le sol), rien d'obligatoire.
