# JOURNAL : couteau BLACKTHORN (Bowie, EPIC ; « Blackthorn » / `K_Blackthorn`)

Dossier : `blender/skins_v3/blackthorn/couteau/`. Commande : `docs/skins_v3/DIRECTION_ARTISTIQUE.md` §0 et §2. Règles : `docs/skins_v2/CONSIGNES_AGENTS.md`.
Images avec la photo ou la vidéo du user : dossier privé `SixShots_fichiers_prives/skins_v3/blackthorn_couteau/` (jamais ici).

## OÙ J'EN SUIS : TOUT EST LIVRÉ (2027-01-02)
- [x] relevé au pixel (`relever.py`, `caler.py`) : contour posé sur la photo à 0,0013 stud en moyenne (un quart de pixel de la photo), 95 % sous 0,0035
- [x] **VOLUMES PRÊTS** : `Knife_Blackthorn.fbx` (5 436 triangles), `fiche.json`, `verification.txt`. Les axes ci-dessous sont définitifs.
- [x] peinture de la base (4 tours), masque de braise, rendus (`rendus/planche_blackthorn.png`)
- [x] `Blackthorn_Icone.png`
- [x] 4 couleurs (2 tours de retouches), leurs icônes, `couleurs/palettes.json`, `couleurs/planche_couleurs.png`
- [ ] jamais vu dans Roblox : à regarder au soleil, à l'ombre et sur GRIDLOCK, puis régler la force de la braise (EmissiveStrength)

## POUR L'AGENT DES GESTES : la tenue et les axes
**Au repos, le TRANCHANT est EN HAUT et les DENTS EN BAS, lame vers la gauche** : c'est ce que montre la vidéo du user (images à 1,5 s et 2,2 s), et c'est déjà la tenue du
SWITCHBACK. La pointe, la prise et les trois `Marqueur_` sont ceux du Classic. `Bascule` = 180 donne exactement l'autre tenue (celle de la photo, dents en haut) sans bouger la pointe ;
pour changer le repos lui-même : `TRANCHANT_EN_HAUT = False` dans `formes_blackthorn.py`, puis relancer `build_blackthorn.py` (2 minutes, les textures ne changent pas).

Repère : -y = la pointe, z+ = bas de l'écran, x- = vers l'oeil. Outil Roblox = (-x, z, y). Tout pivote à la prise (0, 0, 0), au milieu du manche entre les deux boulons.

| Articulation | Parent | Type | Direction Blender | Direction outil | Ce qu'elle fait |
|---|---|---|---|---|---|
| Avance | | glisse | (-1, 0, 0) | (1, 0, 0) | tout le couteau vient vers l'oeil ; 0,8 à 1,0 suffit pour un tour complet sans toucher le bras |
| Bascule | Avance | pivot | (0, -0,99998, -0,00686) | (0, -0,00686, -0,99998) | autour de la ligne prise -> pointe |
| Roulis | Bascule | pivot | (0, 0, -1) | (0, -1, 0) | autour de la verticale du poing |
| Pivot | Roulis | pivot | (-1, 0, 0) | (1, 0, 0) | dans le plan de la lame ; 180 = prise inversée ; porte toutes les pièces |
| Glisse (facultative) | Pivot | glisse | (0, -1, 0) | (0, 0, -1) | la main glisse le long du manche (-0,25 en prise inversée : le pommeau et le second boulon dépassent, comme pose B) |

## POUR L'AGENT DU SHERIFF : ce qui se réutilise
- `formes_blackthorn.py` : outils de courbes, silhouettes (lame, dents, garde, manche, pommeau), `marque()` et `marque_encre()` (le barillet à six trous), `creux_index`, `micarta_hauteur`.
- `matieres_blackthorn.py` : `acier_noirci`, `biseau_clair`, `noir_mat`, `micarta`, `bois`, `boulon`, `graver`, `trempe`, et la palette `BASE`. Tout est en studs, rien ne dépend du couteau.
- `palettes_blackthorn.py` : les 4 couleurs ; `{**BASE, **COULEURS[nom]["peinture"]}` donne la palette complète. Mêmes noms, mêmes teintes pour les deux armes.

## LA PEINTURE : ce qui a été décidé sur image
- Plat noirci (68, 70, 75), métal 0,45 : usure grise aux arêtes, halo clair le long du biseau comme sur la photo. Biseau 90 -> 190, métal 0,42 ; fil (226, 228, 230), métal 0,34 : peu de métal
  exprès, sinon il s'éteint à l'ombre. C'est plus clair que sur la photo, parce que la DA demande un large biseau clair qui se lit en jeu.
- Clartés mesurées dans la vue de jeu (0 à 255) : soleil plat 88 / biseau 176 / fil 234 ; ombre plat 39 / biseau 95 / fil 121 (fond 64) ; GRIDLOCK plat 114 / biseau 225.
- Micarta : toile en biais à fil de 0,0078 stud ; plus gros, on voyait des écailles de serpent ; les courbes de niveau fortes faisaient une carte de géographie.
- Marque : gravée (bord sombre côté jour, bord clair en face) ; blanche et plate, elle faisait autocollant.
- Braise : `_Emissif.png` (rouge sombre -> orange) et `_Emissif_Gris.png` (un canal) : biseau seul, éteint au talon et tout au bout.
- Le point vert de la garde de la photo n'est pas repris (petit défaut de l'image), ni le crâne.

## PIÈGES
- L'arête pointe-joint du biseau ne doit pas croiser l'anneau de chanfrein du contre-tranchant (assertion « sommets ajoutés ou confondus »).
- Une face gauche coupée en triangles montre ses diagonales : garde et pommeau ont une demi-épaisseur constante.
- Les couleurs gardent le relief et la rugosité de la base : sur Redwood, le bois a donc la rugosité mate du micarta (0,74) et un très léger relief de toile, invisible à la taille du jeu.
- `sans_blender.py` est un aperçu rapide : il réécrit `_cache/geo.npz` ; relancer `build_blackthorn.py` après, avant de peindre pour de bon.
- La cuisson (`cuire_blackthorn.py`, dans `build`) dépasse la minute.

## REFAIRE
`lancer_blender.sh build_blackthorn.py` -> `peindre_blackthorn.py` -> `peindre_blackthorn.py couleurs` -> `palettes_blackthorn.py` -> `lancer_blender.sh rendre_blackthorn.py -- jeu pres mouvement icone planche`
puis `... -- vues icones planche_couleurs`. Comparaison avec la photo (dossier privé) : `... -- photo`.
