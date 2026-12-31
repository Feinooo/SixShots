# REELED IN : finisher du BIG CATCH (id interne BigCatch)

L'adversaire se fige. Une ligne de lumière tombe du ciel, sa boucle passe autour de lui, se serre sous ses bras, et il part vers le ciel en
frétillant comme un poisson. « Ploc » : un rond de lumière, comme s'il avait crevé la surface de l'eau. 1,60 s, skin EPIC : une seule version.

**État : écrit, exécuté hors de Roblox (voir « Ce qui est vérifié »). Jamais lancé dans Studio : c'est au pilote de le faire.**

## 1. Ce qu'il y a dans le dossier

| Fichier | Rôle |
|---|---|
| `FinisherBigCatch.lua` | le module, à poser dans ReplicatedStorage (ModuleScript « FinisherBigCatch ») |
| `etude/*.jpg`, `etude/film.mp4` | le déroulé en images, de près, à 40 studs, et les cas difficiles. Film : vitesse réelle, puis quatre fois plus lent |
| `etude/banc.py` + `.lua`, `etude/etude.py` | le banc d'essai et le script de rendu (outils, rien à mettre dans le jeu) |

## 2. À poser dans le jeu

1. **Module** : `ReplicatedStorage.FinisherBigCatch`.
2. **Registre**, dans `Couteaux.lua` (`M.FICHES`) : `BigCatch = { anims = "AnimsBigCatch", finisher = "FinisherBigCatch", cache = 1.00 },`
3. **Son** : l'id de `BC_Finisher` dans `SON.normal`, en tête du module. Tant qu'il vaut 0, deux bruits déjà dans le jeu le remplacent (un clac à
   0,50 s, un souffle à 0,62 s). Le volume du Monarch a dû être monté après écoute (1,05 → 1,35) : `VOLUME` (1,10) aura peut-être le même besoin.
4. **Modèle : aucun. Textures : aucune à envoyer.** Deux images blanches déjà en ligne servent (celles du Dawnlotus) : l'onde `80535389390886` (les
   ronds) et la lueur `113374688455200` (les gouttes). La ligne et la boucle sont des `Beam` sans texture, comme dans FinisherEau.
5. **Couleurs à 10 Robux** (si on en fait un jour) : le module passe déjà par `CouleursSkins.pour(script)`. Il reste à ajouter ses trois teintes
   (`LIGNE`, `OMBRE`, `EAU`) à `ANCRES`.

## 3. Calage sur le son (`BC_Finisher`, un seul fichier)

| Moment | Bruit | Image |
|---|---|---|
| 0,30 à 0,45 | le fil siffle | la ligne tombe, la boucle passe autour d'elle |
| **0,50** | **twang** | la boucle est serrée, la ligne vibre, elle sursaute, raide |
| 0,62 à 1,00 | le moulinet s'emballe | elle monte en frétillant |
| **1,00** | **ploc** | elle a disparu, le rond s'ouvre |
| 1,17 / 1,29 / 1,44 | trois gouttes | trois gouttes finissent en petits ronds, au-dessus du sol |

Le module peut démarrer le son avec un peu de retard (jusqu'à 0,28 s) : il se recale tout seul.

## 4. Réglages, en tête du module

| Réglage | Valeur | Effet |
|---|---|---|
| `C` | voir le module | tous les instants (secondes). `ECLAT` = 1,00 : le corps a disparu |
| `HAUTEUR`, `SURFACE` | 30 / 1 | où est la « surface de l'eau » : en plein air, et sous un plafond |
| `FOND`, `FONDU` | 2 / 0,06 à 0,20 | sur combien de studs, et de secondes, elle s'efface |
| `SAUT` | 0,4 | le sursaut |
| `BOUCLE`, `ROND` | 1,5 / 4 | rayon de la boucle ouverte, diamètre du rond (jusqu'à 1,4 fois plus vu de loin) |
| `EPAIS`, `LOINTAIN` | 0,06 / 0,0038 | épaisseur de la ligne de près, puis part de la distance. **Ligne trop fine de loin : monter `LOINTAIN`** |
| `BORD`, `LARGE` | 0,42 / 2,1 | bord vert foncé, pour que la ligne se lise sur un mur blanc. **S'il fait « corde » : baisser `BORD`** |
| `FRETILLE`, `ALLERS` | 20° / 3 | le frétillement |
| `GOUTTES`, `ECLATS` | 8 / 14 | gouttes qui tombent du corps, gouttelettes du ploc |
| `FIGEE`, `FERREE`, `PLIEE` | radians | pose figée, pose ferrée, pose sous un plafond bas |
| `LIGNE`, `EAU` | (150,220,150) / (120,205,165) | couleurs de la DA. Les gouttes et les ronds restent à 60 % d'opacité au plus |

## 5. Ce que ça coûte, par finisher

| | Seul | 4 kills en 2 s (le 4e) | Au plus chargé |
|---|---|---|---|
| Pièces | 1 (invisible, immobile) | 1 | 1 |
| Beam | 7 | 4 | 4 |
| Highlight `Occluded` | 1 | 0 | 0 |
| Particules émises en tout | 28 | 15 | 14 |
| Particules vivantes, au plus | 23 | 11 | 10 |

En plus : 5 émetteurs (sans débit continu, `Emit` seulement) et 9 Attachment. Ni lumière, ni modèle, ni traînée.
**Aucune connexion à lui** : la boucle commune de Finishers l'appelle. Un seul `BulkMoveTo` par image (les membres de la victime, 16 dans le banc),
rien pendant qu'elle est figée. 56 ou 57 rayons au départ, zéro ensuite.
La pièce est `Anchored`, sans collision, requête, contact ni ombre. Aucune force sur un joueur, la caméra n'est jamais touchée, pas de flash.

## 6. À essayer en jeu (pilote)

Attributs de test sur le joueur local : `TestFinisherVitesse` (0,1 = dix fois plus lent), `TestFinisherFige` (fige à un instant).

1. **Plein air**, victime de face, de dos, de profil, avec un vrai avatar. Figer à 0,43 (boucle ouverte à la taille), 0,50 (serrée **sur la poitrine,
   sous les bras**, la ligne à côté de la tête, devant l'épaule), 0,56 (raide, mains écartées), 0,70 (elle frétille).
   **Le point à surveiller : la boucle ne doit jamais avoir l'air de tenir le cou.** Essayer aussi un gros chapeau, un avatar très large, un très petit.
2. **La ligne et la boucle** : c'est le point le moins sûr (Beam courbés sans texture). La ligne fait un S souple en tombant, puis se tend d'un coup.
   La boucle est un rond fermé, sans trou ni pointe aux deux raccords. Pas de cassure visible à 6 studs au-dessus d'elle, là où deux Beam se rejoignent.
3. **Le rond du ploc**, vu d'en dessous : à plat, pas face à la caméra. Pareil pour les trois petits ronds près du sol, vus de dessus.
4. **Plafond bas** : 6, 7, 8, 10 et 14 studs. Sous 8 environ, elle remonte les genoux, monte d'un stud au plus et s'efface sur place ; sinon elle
   s'efface juste sous le plafond. Elle ne le touche pas, on ne voit jamais un corps sans tête. Regarder **depuis l'étage du dessus** : rien.
5. **Contre un mur**, dans un coin, dans un couloir de 4 studs : ses bras restent de son côté, elle frétille moins large. Regarder **de l'autre côté**.
   En plein air, la ligne et elle dépassent normalement **au-dessus** d'un mur : c'est voulu, on ne voit rien **à travers**.
6. **Sous le bord d'un toit ou d'un balcon** : elle s'arrête sous le bord.
7. **Victime en l'air** (saut, jump pad) et au-dessus du vide : même déroulé depuis sa place.
8. **Tuée en glissade ou accroupie** : la ligne la remet droite, ses pieds n'entrent pas dans le sol.
9. **4 kills en 2 s**, au téléphone d'entrée de gamme : fluidité, et rien qui reste après 1,60 s.
10. **Kill refusé** (latence simulée, mort prédite annulée) à 0,4, 0,7 et 0,9 s : l'effet disparaît d'un coup, le vrai corps revient entier et opaque.
11. **Interruption** : fin de manche ou téléportation pendant l'effet. `ArenaFinishers` doit être vide après.
12. **Vu de côté et à 40 studs**, puis la **vitrine** du lobby (elle a peut-être un plafond : le finisher s'y adapte).
13. **Sur un mur blanc en plein soleil** (GRIDLOCK, SNOWGLOBE) : la ligne se lit-elle ?
14. Le son, une fois en ligne : twang à 0,50 et ploc à 1,00, pile sur l'image.

## 7. Ce qui est vérifié, et comment

`etude/banc.py` fait tourner **le vrai module et le vrai OutilsPremium.lua** hors de Roblox, dans un faux moteur sévère (propriété inconnue, NaN,
vecteur nul, base non orthonormée : erreur). 460 situations : les cas ci-dessus et 400 tirages au hasard de murs, plafonds, poses, angles et cadences
de 15 à 60 images/s, avec et sans id de son. À chaque image, il contrôle :
- **plafond** : dès que la remontée commence (0,62 s), aucun coin d'un membre visible ne le touche. Avant, si le plafond est à moins de 0,2 stud de
  sa tête au moment du kill, un coin de cheveux ou de chapeau peut y entrer de 0,07 stud au plus (ou de 0,07 de plus qu'au kill) ;
- **murs** : aucun membre enfoncé de plus de 0,5 stud (un membre déjà dedans au moment du kill : 0,3 de plus), ligne 0,3, gouttes et ronds 0,12 ;
- **boucle** : dès 0,44 s, toujours au moins 0,35 stud sous le bas de la tête (mesuré : 0,83). En tombant, elle passe la tête en 2 images au plus,
  grande ouverte (rayon de 1 stud au moins) ;
- **jamais de corps sans tête** : tête et buste s'effacent ensemble ;
- gouttes éteintes avant le sol ; rien ne reste après la fin, une interruption ou une panne au démarrage.

Tout passe. Les images d'étude sont des rendus Blender du calcul du module : bonnes places et bons moments, couleurs approchées, victime en blocs.

**Pas vérifié** : l'aspect réel dans Roblox (Beam, particules à plat, étirement des gouttes, Highlight), le coût réel au téléphone, la mort prédite avec
un vrai avatar, le son dans le moteur.
Limite connue : les murs sont mesurés en 16 directions et à 2 hauteurs, au départ. Un poteau fin ou une caisse basse peut passer entre deux.

## 8. Écarts avec la direction artistique

- **Boucle à la poitrine** : elle tombe bien à la taille (DA), mais se serre plus haut, sous les bras (ta consigne). Tenu par la taille, un corps se
  plie en deux ; tenu sous les bras, il pend droit et on voit qu'on le soulève.
- **Bras le long du corps, mais un peu écartés, mains relevées** (un pingouin) : collés, ils cachaient la boucle.
- **Elle s'efface d'un bloc**, la tête à peine en avance. La DA dit « de haut en bas » sous un plafond bas : à l'image, ça faisait un corps sans tête.
- **Sous un plafond bas**, elle remonte les genoux et monte d'un stud **au plus** : sous 8 studs, un stud entier ne tient pas toujours.
- **Trois gouttes finissent en petits ronds** sur les trois gouttes du son.
- **La ligne a un bord vert foncé et s'épaissit avec la distance** : à 0,06 stud, elle disparaissait à 40 studs et sur un mur blanc.
