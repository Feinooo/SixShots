# JOURNAL : couteau SWITCHBACK (modèle, cartes, icône, couleurs)

Dossier : `blender/skins_v2/switchback/couteau/`. Commande : `docs/skins_v2/DIRECTION_ARTISTIQUE.md` §0 et §1.

## OÙ J'EN SUIS
- [x] relevé au pixel (`relever.py`, `caler.py`, planches `calage*.png` dans le dossier privé `skins_v2/switchback_couteau/`) : lame à 0,0008 en moyenne (moins d'un pixel de la photo)
- [x] `formes_switchback.py` (contours), `build_switchback.py` écrit 
- [x] **VOLUMES PRÊTS** (03:50, exporté par le pilote ; 03:54 : réexporté et revérifié à 04:17, les 32 arêtes ouvertes de la lame sont soudées, rien d'autre ne change). `Knife_Switchback.fbx`, `fiche.json`, `verification.txt`. Les axes ci-dessous sont définitifs.
- [x] **CARTES PRÊTES** (04:45) : `Switchback_Couleur / _Metal / _Rugosite / _Normale.png` 2048, jugées sur rendus Blender à côté de la photo (gris-vert du manche mesuré : photo 92, 103, 106)
- [x] icône de base et icônes des couleurs (04:48), 4 couleurs (04:45 à 04:47), `couleurs/palettes.json`, `couleurs/planche_couleurs.png`
- FIGÉ sur ordre du pilote (04:46) : on ne touche plus au FBX (04:16) ni aux 4 cartes de base (04:45)
- Pas fait, sur ordre : la série finale de rendus. `rendus/` et `cote_a_cote.png` (privé) datent d'avant la dernière retouche de teinte (manche un peu plus clair, lame un peu moins métal). Pour les refaire :
  `rendre_switchback.py -- taille_soleil taille_ombre taille_gridlock classic_soleil gros_soleil gros_ombre gros_gridlock hero detail_talon detail_lame detail_bout profil_recto profil_verso ferme mi_ouvert jeu_ouvre jeu_ferme jeu_manche photo planche`
- Piège : trois Blender à la fois remplissent la carte graphique (plantage à 04:09) ; PLACES=2 au plus

## POUR L'AGENT DES GESTES : axes et pivots DÉFINITIFS (repère du modèle exporté, TRANCHANT EN HAUT)
Décision du pilote (02:15) : le couteau fait un demi-tour autour de l'axe prise -> pointe. Les trois `Marqueur_` ne bougent pas. Repère : -y = la pointe, z+ = bas de l'écran,
x- = vers l'oeil. Outil Roblox = (-x, z, y).

| Articulation | Parent | Type | Axe (x, y, z) Blender | Direction Blender | Direction outil | Course | Pièces |
|---|---|---|---|---|---|---|---|
| Dos | | glisse | | (-1, 0, 0) | `Vector3.xAxis` | 0 à 0,85 | aucune |
| Paume | Dos | pivot | (0, 0, 0) la prise | (-1, 0, 0) | `Vector3.xAxis` | libre | aucune |
| Avance | Paume | glisse | | (0, -1, 0) | `-Vector3.zAxis` | 0 à 0,85 | aucune |
| Roulis | Avance | pivot | (0, -0,9792, 0) | (0, 1, 0) | `Vector3.zAxis` | libre | `Corps_MancheB`, `Corps_VisB` (dans le poing, côté dos, EN BAS) |
| Lame | Roulis | pivot | (0, -0,92802, 0,07497) | (-1, 0, 0) | `Vector3.xAxis` | 0 ouvert, 180 fermé | `Teinte_Lame`, `Corps_Goujon` |
| MancheA | Lame | pivot | (0, -1,0302, -0,10185) | (-1, 0, 0) | `Vector3.xAxis` | 0 ouvert, 180 fermé | `Corps_MancheA`, `Corps_VisA` (libre, côté éperon, EN HAUT) |

+ = sens inverse des aiguilles d'une montre à l'écran. Lame + : la lame descend par le bas et entre dans B par le dos ; MancheA + : il passe par le haut et se referme sur le tranchant.
Attributs de l'outil : `AxeRoulis`, `AxeLame`, `AxeMancheA`, `AxeAvance` (repères `Marqueur_Axe...` du FBX). Même structure que `AnimsMonarch`, sauf le nom du dernier (`MancheA` au lieu de `MancheB`).

## Décisions
- `formes_switchback.py`, l'atlas et la peinture restent dans le repère de la photo (tranchant en bas) ; seul l'export tourne (`finale()`).
- La rainure « pilule » commence à 0,44 du pivot (photo : 0,51) pour dépasser du poing. Tout le reste est à la place de la photo.
- Les deux manches ont la même épaisseur (flasques |x| 0,036 à 0,078) : ils ne se recouvrent jamais dans le plan. Lame |x| <= 0,029.
- Chaque manche tient par son pivot et un bloc au bout (la lame refermée passe entre les deux ; au milieu, le pic du dos et le tranchant ne laissent pas la place d'une entretoise).
- `apercu.py` : rendu d'essai en numpy, sans Blender (la file d'attente est longue). Les rendus finals : `rendre_switchback.py`.
- Vérifié avant l'export par calcul (sans Blender, 03:07) : 0 arête ouverte, 0 contact de 0 à 180 (tous les 6 degrés ; manche contre manche tous les 20). Le contrôle complet se fait à l'export.

## Pièges rencontrés
- Le chanfrein des trous touchait celui du bord du manche (chair de 0,013 autour du trou du bout) : chanfreins 0,0090 (bord) et 0,0034 (trous). Ne pas les élargir.
- Une entretoise tout du long de B traverse le pic du dos de la lame refermée : blocs au bout seulement.
- La file d'attente Blender peut durer plus d'une heure : régler la peinture avec `sans_blender.py` puis `apercu.py`, et garder Blender pour l'export et les rendus finals.
