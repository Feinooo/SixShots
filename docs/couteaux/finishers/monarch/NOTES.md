# BUTTERFLY EFFECT : finisher du WINGBEAT (id interne Monarch)

Un minuscule monarque se pose sur l'adversaire figé. Silence. Un seul battement d'ailes, et une énorme bourrasque l'emporte en écailles
de lumière orange. Lui, reculé par son propre vent, se secoue et s'en va. 2,60 s, skin LEGENDARY : une seule version.

**État : écrit, exécuté hors de Roblox (voir « Ce qui est vérifié »). Jamais lancé dans Studio : c'est au pilote de le faire.**

## 1. Ce qu'il y a dans le dossier

| Fichier | Rôle |
|---|---|
| `FinisherMonarch.lua` | le module, à poser dans ReplicatedStorage (ModuleScript « FinisherMonarch ») |
| `Monarch_Effets.fbx` | le papillon : 5 maillages, 630 triangles, + 3 repères. Fait par `papillon.py` (relançable), mesures dans `fiche.json` |
| `MN_Ecaille.png` | 512 x 512, planche 4 x 4 : une écaille d'aile qui tourne sur elle-même. Faite par `textures.py` |
| `MN_Souffle.png` | 256 x 256 : l'air d'un croissant. Faite par `textures.py` |
| `etude/*.jpg`, `etude/film.mp4` | le déroulé en images, de près, à 40 studs, de côté, et les cas difficiles |
| `etude/banc.py` + `.lua`, `etude/etude.py` | le banc d'essai et le script de rendu (outils, rien à mettre dans le jeu) |

## 2. À poser dans le jeu

1. **Module** : `ReplicatedStorage.FinisherMonarch`.
2. **Modèle** : importer `Monarch_Effets.fbx`, le nommer `MonarchEffets`, dans ReplicatedStorage. Garder les noms des pièces et les trois
   `Marqueur_*` (ils donnent l'échelle et l'orientation). Les couleurs sont dans les sommets : `Color` blanc, pas de texture.
   Sans ce modèle, `demarrer` rend nil : le corps disparaît simplement au bon moment, sans erreur.
3. **Registre**, dans `Couteaux.lua` (`M.FICHES`) :
   `Monarch = { anims = "AnimsMonarch", finisher = "FinisherMonarch", cache = 1.95 },`
4. **Textures** : envoyer les deux PNG en type Image, mettre les ids dans `IMAGES`, en tête du module. Tant qu'ils valent 0, deux images déjà
   en ligne les remplacent (le pétale gris du Dawnlotus, la lueur commune) : ça marche, mais les croissants sont bien plus flous.
5. **Son** : l'id de `MN_Finisher` dans `SON.normal`. Tant qu'il vaut 0, un souffle déjà dans le jeu est joué à 1,50 s.
6. **À ajouter dans `Finishers.client.lua`** (je n'y ai pas touché) : les finishers de couteaux ne sont pas chargés d'avance, contrairement à ceux
   des revolvers. Sinon, le premier kill charge le module et ses images en plein effet. À la fin du `task.defer` de COUTEAUX :
   `for profil, f in pairs(COUTEAUX and COUTEAUX.FICHES or {}) do if f.finisher then COUTEAUX.finisher("Couteau" .. profil) end end`
7. **Couleurs à 10 Robux** (si on en fait un jour) : le module passe déjà par `CouleursSkins.pour(script)` et teinte tout par le code. Il reste à
   ajouter ses teintes repères à `ANCRES` dans `CouleursSkins.lua` (la liste des modules, elle, est lue dans la fiche du couteau).

## 3. Le son attendu (`MN_Finisher`, un seul fichier, 2,60 s)

| Moment | Bruit |
|---|---|
| 0,00 à 0,50 | rien (le module peut démarrer le son avec un peu de retard, jusqu'à 0,45 s) |
| 0,50 | clochette de bois : le papillon quitte la pointe |
| 0,55 / 0,70 / 0,85 | trois battements minuscules |
| 0,95 | il se pose, à peine un souffle, puis **vrai silence** jusqu'à 1,50 |
| 1,50 | LE battement : un seul coup d'aile, et l'énorme bourrasque |
| 1,70 à 2,40 | écailles qui tintent, en s'éloignant |

## 4. Réglages, en tête du module

| Réglage | Valeur | Effet |
|---|---|---|
| `C` | voir le module | tous les instants (secondes). `ECLAT` = 1,95 : le corps a disparu |
| `TRAJET`, `MARGE`, `MINIMUM` | 9 / 1,5 / 3 | longueur du vol, arrêt avant le mur, place en dessous de laquelle le vent tourne |
| `MONTEE`, `TOURS` | 2,5 / 1,5 | la victime emportée |
| `ENVERGURE` | 1,1 | taille du papillon (studs) |
| `DRESSE` | 0,95 rad | posé, à quel point il fait face au tueur |
| `CROISSANTS` | 3 | largeur, roulis, sens de la bosse ; `part` : les deux derniers restent derrière elle et la poussent |
| `OPACITE_AIR` | 0,45 | plafond de la DA. **Ne pas monter.** |
| `ECAILLES` | 26 + 36 | pendant l'envol, puis à l'éclat |
| `FIGEE`, `FEUILLE` | radians | pose figée, pose emportée |

## 5. Ce que ça coûte, par finisher

| | Seul | 4 kills en 2 s (le 4e) | Au plus chargé |
|---|---|---|---|
| Pièces | 8 (5 maillages, 3 hôtes invisibles) | 8 | 8 |
| Triangles | 630 | 630 | 630 |
| Croissants (Beam) | 3 | 2 | 2 |
| Particules vivantes, au plus | 62 | 34 | 25 |

En plus : 1 traînée, 3 émetteurs (sans débit continu, `Emit` seulement), 1 PointLight sans ombre, 1 Highlight `Occluded`.
Aucune connexion à lui : la boucle commune de Finishers l'appelle. Tous les déplacements d'une image partent en un seul `BulkMoveTo` (23 pièces
au plus, membres de la victime compris). 62 à 98 rayons au départ, zéro ensuite. Pendant le silence, le corps n'est pas recalculé.
Toutes les pièces : `Anchored`, sans collision, requête, contact ni ombre.

## 6. À essayer en jeu (pilote)

Attributs de test sur le joueur local : `TestFinisherVitesse` (0,1 = dix fois plus lent), `TestFinisherFige` (fige à un instant).

1. **Plein air**, victime de face, de dos, de profil. À 1,15 s, on voit le plat des ailes repliées ; à 1,45 s, tout son dos ouvert, au-dessus des cheveux.
   À regarder avec un avatar à gros chapeau et un avatar sans tête.
2. **Les croissants d'air** : c'est le point le moins sûr (Beam courbés). Trois grands arcs qui s'éloignent du tueur, bosse en haut, en bas, en haut.
   S'ils ont l'air tordus ou vides, me rappeler : `PLI` et `CROISSANTS`.
3. **La lame** passe devant la taille vers 0,50 s sans rien couper, et le papillon part de sa pointe (attribut `CoupeCouteau`).
4. **Mur dans le sens du vent**, à 7, 3 puis 1,5 studs : elle s'arrête avant ; sous 4,5 studs, le vent tourne à 60 ou 90 degrés.
   Regarder aussi **depuis l'autre côté du mur** : rien ne doit dépasser.
5. **Trois côtés bouchés** : elle tourne debout sur place et s'effrite.
6. **Plafond bas** (6 studs) : le papillon se pose sur l'épaule, elle tourne debout. Puis un plafond à 7,5.
7. **Victime en l'air** (saut, jump pad), et au-dessus du vide : tout se passe autour du corps, rien au sol.
8. **4 kills en 2 s**, au téléphone d'entrée de gamme : fluidité, et rien qui reste après 2,60 s.
9. **Kill refusé** (latence simulée, mort prédite annulée) à 0,3, 1,2 et 1,6 s : l'effet disparaît d'un coup, le vrai corps revient entier et opaque.
10. **Interruption** : fin de manche ou téléportation pendant l'effet. `ArenaFinishers` doit être vide après.
11. **Spectateur** à 40 studs et de côté, puis la **vitrine** du lobby.
12. Le son, une fois en ligne : le battement tombe-t-il pile sur 1,50 s ? Le silence d'avant est la moitié du gag.

## 7. Ce qui est vérifié, et comment

`etude/banc.py` fait tourner **le vrai module et le vrai OutilsPremium.lua** hors de Roblox, dans un faux moteur sévère (propriété inconnue, NaN,
vecteur nul, base non orthonormée : erreur). 337 situations : les cas ci-dessus et 300 tirages au hasard de murs, plafonds, angles et cadences
de 15 à 60 images/s. À chaque image, il contrôle que ni membre, ni papillon, ni croissant, ni écaille n'est enfoncé dans un mur (tolérances : 0,45 stud
pour les pièces, 0,15 pour l'air, 0,25 pour les écailles). Il contrôle aussi que rien ne reste après la fin,
une interruption, ou une panne au démarrage. Tout passe.

**Pas vérifié** : l'aspect réel dans Roblox (Beam, néon, Highlight, planche animée), le coût réel au téléphone, la mort prédite avec un vrai avatar.
Les images d'étude sont des rendus Blender : bonnes places et bons moments, couleurs approchées, victime en blocs.
Limite connue : la place sur les côtés est mesurée en 6 points du trajet, à hauteur de poitrine. Un poteau fin entre deux points, ou une caisse basse,
peut être traversé un instant.

## 8. Écarts avec la direction artistique

- **La tête reste presque droite** quand la victime se fige (la coupe commune la jette en arrière) : sinon le papillon n'a pas où se poser.
- **Papillon en maillages**, pas en blocs simples : 5 pièces au lieu d'une vingtaine, et un vrai monarque.
- **Croissants en arc** : environ 2,5 studs de haut par leur courbure, pas une bande pleine de 2,5, qui se lisait comme une tache. Les deux derniers
  restent derrière la victime, sinon son corps les cache au tueur. Ils finissent à 1,77 s au lieu de 1,75.
- **Écailles** : des particules (62 au lieu de 50, dont 26 pendant le vol), de 0,21 à 0,35 stud à la naissance. En dessous, on ne les voyait plus à 14 studs.
- **Une lueur douce** en plus au battement et à l'éclat (opacité 0,45 au plus, un quart de seconde).
- **Montée de moins d'un stud, ou trois côtés bouchés** : elle tourne debout au lieu de culbuter, sinon sa tête passe dans le sol ou le plafond.
- **Trop près d'un mur**, un bras qui le toucherait s'efface avant les autres.
