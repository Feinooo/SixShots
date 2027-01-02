# NOTES : gestes ANDROMEDA v3, à la vraie vitesse (pour le pilote)

## Brancher
1. `couteau/AnimsAndromeda.lua` et `sheriff/AnimsSheriffAndromeda.lua` remplacent les deux modules du même nom dans `src/ReplicatedStorage/`. Mêmes noms, même interface : rien à changer dans `Couteaux.FICHES`, `SkinsPremium`, `ArenaJeu`.
2. À poser **en même temps que les nouveaux modèles** : le Sheriff a besoin des attributs `AxeGriffe` et `AxeAnneau`, le couteau de `AxeAnneau` (`Marqueur_Axe*`, recopiés par le serveur comme d'habitude).
3. Sons recalés : mettre les identifiants dans `M.SONS` des deux modules (ids et volumes de la v2 en attendant). Au Sheriff, deux clés ont changé de nom : `attenteRonde` → `attenteTour` (SA_Attente_A), `attenteAlignement` → `attenteGriffe` (SA_Attente_B). `SA_Recharge`, `SA_Kill_1..5`, tir : mêmes fichiers, mêmes instants.
   Une fois les identifiants dans `src/`, relancer `gestes.py` ou `assembler.py` les reprend tout seuls.
4. Émissif : les modules écrivent `EmissiveStrength` sur `Teinte_Lame`, `Corps_Anneau`, `Corps_Manche` (couteau), `Griffe`, `Corps_Canon`, `Barillet`, `Corps_Anneau` (Sheriff). Les autres pièces gardent la valeur du modèle : la mettre à 0 (ou 0,05 au plus sur `Corps_Carcasse` et `Corps_Crosse`), sinon elles brilleraient plus que la série 0.
5. Pivots : ceux des exports du 2 janvier (couteau 9 h 04, Sheriff 9 h 34). Si le Sheriff est réexporté avec un pivot déplacé : relancer `sheriff/banc/fait.sh` (il relit la fiche) puis `banc.py`.

## Durées (s)
| geste | v2 | v3 |
|---|---|---|
| couteau : sortie | 0,85 | **0,60** (tour en 0,335) |
| couteau : inspection | 6,45 | **3,30** (pose tenue ≈ 1,2 au lieu de 2,4 ; la vidéo entière dure 4,4) |
| couteau : attentes | 2,3 et 3,0 | **1,30 et 1,50** |
| couteau : coups 1, 2, coupe (lame à l'écran) | 0,21 | **0,13 ; 0,11 ; 0,12** |
| Sheriff : sortie | 0,85 | **0,60** (tour en 0,32) |
| Sheriff : inspection | 4,80 | **3,00** |
| Sheriff : attentes | 2,4 et 2,0 | **1,30 et 1,20** |
| Sheriff : recharge | 2,00 | 2,00 (imposée par le jeu) |

## Ce qui ne bouge pas (équité)
- Couteau : durées des coups, cadence, touché, départ du souffle : ceux du jeu (`Couteaux.preparer` les impose ; passé sans avertissement).
- Sheriff : premier tir possible à 0,40 s (`bloque = 0.40`) comme tous les autres, alors que la sortie ne dure plus que 0,60 s ; recharge : le trajet de la main est, au nombre près, celui de SWITCHBACK.
- En visée : griffe repliée et immobile, aucune étoile, rien de mobile au-dessus de la mire.

## La série (force de la carte émissive, rien d'autre)
1 le noyau (lame du couteau ; griffe du Sheriff), 2 et 3 les bras (lame ; canon puis barillet), 4 les étoiles de l'anneau, 5 tout respire (1,5 s, 0,70 à 1,40). Au kill un éclat part de l'anneau ; au Sheriff la griffe s'ouvre d'un coup (38, 52, 66, 80, 96 degrés selon le rang) et claque (à 0,33 s au cinquième, sur sa dernière note). Réglages : `LUEURS`, `SOUFFLE`, `ECLAT_T`, `KILL` en tête des modules.

## Une décision à connaître
La sortie demandée (0,60 s) est un cinquième **plus vive** que la vidéo (0,735 s) : mêmes instants, resserrés à 0,81. Si elle paraît trop rapide en jeu : `choregraphie.py`, `SORTIE`, revenir à 0,735 (l'équité le permet, le coup part quand même).
L'inspection et les deux coups, eux, tombent sur la vidéo à 25 ms près.

## Moins réussi
- Les bras du jeu sont des blocs : à 0,47 s du tour d'attente du Sheriff, le barillet effleure l'avant-bras pendant une image ; au couteau, une image aussi dans l'inspection, le coup 2 et la coupe (moins de 1 % des points).
- Le repos du karambit reste celui du jeu (en bas à droite, lame vers le haut), pas celui de la vidéo : la fidélité d'angle est mesurée hors repos.
- Pendant le tour du Sheriff, l'arme pend sous la main et sort en partie par le bas de l'écran pendant 0,1 s environ (la bouche passe près de l'oeil) : c'est le prix d'un tour autour de l'anneau de crosse, trop bas pour tenir en entier dans l'image.
- V relancé en plein geste : rattrapage en 0,16 s, jusqu'à 568 px par image, autant que la sortie elle-même (591) ; le seuil de la v2 (420) datait des gestes lents.

## Pas vérifié (il faut Studio)
- Le rendu réel de l'émissif (les forces sont réglées sur notre rendu, pas sur Roblox) ; l'aperçu de la boutique ; le téléphone.
- Le son sur le geste : les instants sont exacts, les fichiers sont ceux de l'atelier des sons.
