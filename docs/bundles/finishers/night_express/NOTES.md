# NIGHT EXPRESS : le finisher du Sheriff LAST TRAIN à 5 kills d'affilée et plus (MYTHIC), 3,90 s

Une voie de lumière monte en hélice autour de la victime. Un rond de vapeur s'ouvre, le dernier train en sort et gravit la voie. Elle saute pour attraper le
dernier wagon, se montre à sa fenêtre et fait signe. Le train quitte l'hélice, traverse le ciel, entre dans un coin de nuit ; il se referme, et une étoile
s'allume. Le train l'EMMÈNE : il tourne autour d'elle, c'est elle qui saute à bord, par le côté.

**Les moments du §3.7 sont tous respectés : `SL_Finisher_Special` peut être fait tel qu'il est écrit.** Une seule chose change à l'image :
**l'hélice fait 1 tour 1/3 au lieu de 2.** Avec deux tours, l'embarquement se passerait au-dessus de l'écran (plus de 40° au-dessus du viseur à 14 studs) et
le train devrait rouler à 90 studs/s. La première moitié du « deuxième tour » se fait dans le ciel.

**État : écrit et essayé hors du jeu. Jamais vu dans Roblox.**

## 0. Ce que l'autre module doit savoir

- `demarrer(...)` rend **nil** quand il n'y a pas la place (ou si un modèle manque) : rien n'a été touché, ni le corps ni le son. **L'appelant joue alors ONE WAY
  TICKET.** `FinisherSheriffLastTrain.lua` le fait déjà.
- `eclat()` rend 2,00. Quand c'est le billet qui joue à 5 kills et plus, le bon moment est celui du billet (0,62).
- Couleurs à 10 R$ : l'appelant doit prendre ce module par `CouleursSkins.choisir(mod, "FinisherSheriffLastTrainNuit", script:GetAttribute("Variante"))` ; c'est
  déjà ce qu'il fait.

## 1. Ce qu'il y a dans le dossier

| Fichier | Rôle |
|---|---|
| `FinisherSheriffLastTrainNuit.lua` | le module |
| `SheriffLastTrainNuit_Effets.fbx` | un sixième de tour de voie en hélice (rails, traverses, devers), dans les deux sens, 120 triangles chacun, et trois repères. Indispensable : en tronçons droits il faudrait 50 pièces, et ce serait un polygone. Fait par `voie.py`, mesures dans `fiche.json` |
| `NE_Nuit.png`, `NE_Semis.png`, `NE_Etoile.png`, `NE_Faisceau.png` | 256 x 256, blancs, teintés par le code : la tache de nuit, ses étoiles, l'étoile, le faisceau du fanal. Faits par `textures.py` |
| `etude/` | planches (pas de film : la file des rendus était pleine ; `film.py` est prêt), banc d'essai (`banc.py`, `moteur.lua`, `scenes.lua`, `situations.lua`), calcul du temps caché (`couverture.py`, et `couverture_rapide.py` sans Blender), rendu (`etude.py`, `rendu.py`, `serie.py`, `planche.ps1`, `film.py`), aperçu rapide sans Blender (`apercu.py`) |

Le train est celui du couteau (`LastTrainEffets`), **réutilisé sans le modifier**, comme sa vapeur (`LT_Bouffee`, `LT_Rond`, déjà en ligne).

## 2. À poser dans le jeu

1. **Module** : `ReplicatedStorage.FinisherSheriffLastTrainNuit`.
2. **Modèle** : importer `SheriffLastTrainNuit_Effets.fbx`, le nommer `SheriffLastTrainNuitEffets`, dans ReplicatedStorage. Garder les noms et les trois
   `Marqueur_*`, sans texture, sans fusionner les pièces (mêmes réglages d'import que `LastTrain_Effets.fbx` ; un modèle importé tourné est accepté).
3. **Images** : envoyer les quatre PNG en type Image, puis mettre les ids en tête du module :

   | Fichier | Où | À 0 |
   |---|---|---|
   | `NE_Nuit.png` | `IMAGES.nuit` | pas de nuit (ni au sol, ni au ciel) |
   | `NE_Semis.png` | `IMAGES.semis` | pas de semis d'étoiles |
   | `NE_Etoile.png` | `IMAGES.etoile` | l'étincelle de Roblox la remplace |
   | `NE_Faisceau.png` | `IMAGES.faisceau` | pas de faisceau |

4. **Son** : `SON.special` = l'id de `SL_Finisher_Special`. À 0, un souffle déjà dans le jeu joue quand le train sort.
5. **Couleurs à 10 R$** : à ajouter dans `ANCRES` de `CouleursSkins.lua`, dans la ligne `LastTrain` (le Sheriff ; `K_LastTrain` est le couteau), sauf celles que
   les gestes ou ONE WAY TICKET y ont déjà mises (`vapeur` et `200, 118, 44`) :

   ```lua
   { 200, 90, 20, "allume|principal" }, { 200, 54, 15, "allume|second" }, { 200, 118, 44, "plein_feu|clair" }, { 70, 84, 110, "volume" }, { 246, 249, 255, "vapeur" },
   ```

   Ce sont exactement celles de `K_LastTrain` (même train). `CIEL` n'y va pas : la nuit est la même pour toutes les couleurs. Et dans `EFFETS`, ajouter
   `"FinisherSheriffLastTrainNuit"` après les deux modules de `LastTrain` : sans ça, celui qui porte une couleur aura une petite saccade au premier 5e kill.
6. **`LastTrainEffets`** (le train du couteau) est déjà dans ReplicatedStorage : ne rien y toucher. Les deux modèles doivent y être, sinon `nil` (donc ONE WAY TICKET).
7. Rien à changer dans `OutilsPremium.lua` ni dans `Finishers.client.lua`.

## 3. Le déroulé

| | |
|---|---|
| 0 à 0,30 | elle se fige ; une flaque de nuit étoilée s'ouvre sous elle |
| 0,25 à 0,95 | la voie monte : chaque tronçon glisse hors du précédent, sa pointe crache des escarbilles |
| 0,84 à 1,06 | sifflet : rond de vapeur à gauche, un fanal y grandit, elle tourne la tête |
| 1,06 à 1,74 | la locomotive sort face au tueur, passe devant elle, derrière, puis devant, plus haut ; elle ne quitte pas le train des yeux |
| 1,56 / 1,74 / 1,97 | elle se ramasse / elle saute / elle est dans le dernier wagon |
| **2,00** | `ECLAT`, « ding ding » : elle jaillit de la fenêtre, les lanternes clignent deux fois |
| 2,00 à 3,10 | le train quitte la voie, continue de tourner, traverse le ciel de profil et rapetisse. Quand il montre son autre flanc, elle passe à l'autre fenêtre (toujours celle du côté de celui qui regarde) |
| 2,20 à 3,15 | un coin de nuit s'ouvre dans le ciel, le train y entre, il se referme |
| **3,15** | l'étoile s'allume, palpite, s'éteint |
| 3,90 | fin |

**Trois versions, choisies selon la place** (le rayon de l'hélice vaut 10 fois l'échelle) :

- **le ciel est libre** : la version ci-dessus ;
- **plafond, ou pas de ciel à moins de 30 studs** : l'hélice finit dans un second rond de vapeur, un stud sous le plafond ; le train y entre, l'étoile s'allume là ;
- **pas la place** (un mur à moins de 2,7 studs environ, un couloir de moins de 9 studs, un plafond sous 6,5) : `nil`, donc ONE WAY TICKET.

Contre un mur, l'hélice rapetisse (rayon de 3,2 studs au moins), se décale, et le tir pousse la victime vers son milieu (1,5 stud au plus).

## 4. Réglages (en tête du module)

| Nom | Valeur | Effet |
|---|---|---|
| `TAILLE` | 0,375 / 0,50 / 0,58 | échelle quand le tueur est à moins de 6 studs, à 14, à 36 et plus |
| `K_MIN` | 0,32 | la plus petite hélice. Plus bas, le train lui toucherait les épaules |
| `OPACITE.wagon`, `vitre`, `traitWagon` | 0,36 / 0,50 / 0,55 | **équité : ne pas monter.** `ciel` (0,92) ne sert qu'une fois le train au-dessus des têtes |
| `OPACITE.voie` | 0,85 | si le néon bave en jeu : baisser d'abord celle-ci |
| `OPACITE.nuit`, `nuitCiel` | 0,80 / 0,94 | la flaque au sol, le coin de nuit dans le ciel |
| `LOIN`, `SITES`, `AZIMUTS`, `ELANS` | | où part le train : distance, hauteurs, côtés et virages essayés, dans cet ordre |
| `ALLURE`, `ATTRAPE` | | vitesse du train et place du dernier wagon à 2,00 s |
| `RAMASSEE`, `SAUTE`, `FAIT_SIGNE`, `FIGEE` | radians | ses poses |

## 5. Ce que ça coûte (mesuré par le banc)

| | ciel libre | sous un plafond | un autre effet déjà en cours |
|---|---|---|---|
| Pièces (hôtes invisibles compris) | 40 | 37 | 32 |
| Triangles affichés, au plus | 5 949 | 5 949 | 5 193 |
| Particules vivantes, au plus | 30 | 39 | 34 |
| Pièces déplacées par image (corps compris) | 44 | 40 | 36 |
| Lumière / traînées / faisceau | 1 / 2 / 1 | 1 / 0 / 1 | 0 / 2 / 0 |

Une seule fonction par image, un seul `BulkMoveTo`, aucune connexion. Au départ : environ 120 rayons et 30 tirs de forme à découvert ; **environ 1 000 au pire** (place très
encombrée, toutes les sorties essayées) : à regarder au MicroProfiler. Les pièces sont fabriquées peu à peu pendant la première seconde, pas au clic. Environ
1 300 changements de `Size` sur toute la durée (le train qui sort du rond, puis qui rapetisse) : l'autre chose à surveiller.

Version allégée : un seul wagon, ni vitres, ni bielle, ni faisceau, ni lumière.

**Équité.** Un adversaire debout (2 x 5 studs) derrière l'effet n'est jamais caché à plus de 70 % pendant plus d'un **quart de seconde** : 0,23 s à 14 studs, 0,25 s à 9 studs (`couverture_rapide.py`, à 60 images par seconde, vapeur comprise).
C'est la locomotive, seule pièce pleine, qui le cache quand elle passe. Les wagons laissent passer la moitié de la lumière ou plus. Derrière un rail (0,07 stud de
large), un point reste caché tant que la voie est là, mais pas un adversaire.

## 6. Teintes (aucune autre)

`NUIT` 70,84,110 (fonte) ; `ORANGE` 200,90,20 (voie, lignes, foyer) ; `BRAISE` 200,54,15 (roues, lanternes) ; `AMBRE` 200,118,44 (fanal, fenêtres, laiton, lueur) ;
`VAPEUR` 246,249,255 (vapeur, étoiles) ; `CIEL` 20,28,84 (la nuit, hors palette).

## 7. À essayer en jeu

`TestFinisherVitesse` (0,1 = dix fois plus lent) et `TestFinisherFige` sur le joueur local.

1. Dehors à 14 studs : l'hélice nette, le train bien posé dessus, roues et bielle qui tournent, elle à la fenêtre, l'étoile.
2. Le coin de nuit dans un ciel de plein jour, puis sur une map de nuit : lisible, sans carré autour ?
3. L'étoile et la nuit sont des images collées (`Decal`) : elles prennent la lumière de la map. Trop sombres de nuit ? monter `OPACITE.nuitCiel` n'y fera rien, il
   faudra une particule de plus.
4. Sous un plafond de 9, puis de 14 studs ; au pied d'un mur ; dans un couloir (le billet doit prendre le relais).
5. Quatre kills en deux secondes ; un kill refusé par le serveur pendant le saut (il se joue sur une copie figée, donc le vrai corps n'est jamais rapetissé : à vérifier).
6. La traîne des rails derrière le train (`Trail`) et le faisceau du fanal (`Beam`) : bonne largeur, bonne orientation.

**Si, en jeu, quelque chose cloche :** la voie trop pâle ou qui bave -> `OPACITE.voie` ; le train trop petit ou trop gros -> `TAILLE.normal` (le coût ne change pas ;
recompter l'équité avec `couverture_rapide.py`) ; le départ trop rapide ou trop loin -> `ALLURE.ciel`, `LOIN` ; la nuit ressemble à une tache ->
`OPACITE.nuitCiel` ; elle, trop petite à la fenêtre -> `TAILLE_BORD`. Ne pas toucher `C` (les moments), le son est calé dessus.

## 8. Vérifié, pas vérifié

**Vérifié hors du jeu** : le vrai module tourne dans un faux Roblox (LuaJIT), sur 80 situations écrites et 600 places tirées au hasard (murs, plafonds, caisses,
tueur de 2 à 40 studs, glissade, saut, victime très grande ou très petite, sur le côté). Contrôlé à chaque image : rien dans un mur, le sol, le plafond ou une
caisse ; le train ne la touche pas (à 0,1 stud près, dans les places les plus serrées) ; les voitures ne se coupent pas ; rien ne reste à la fin ; un kill refusé à 13 instants différents s'arrête proprement ;
12 et 240 images par seconde ; modèle absent, incomplet ou tourné à l'import. Sur ces 680 essais : 389 partent au ciel, 169 finissent dans le second rond,
122 rendent `nil` (le tirage est bien plus encombré que les maps). Restent deux défauts sur 600 : une main qui effleure la locomotive pendant une image à la
taille la plus petite (0,25 stud), et un pied d'une victime en glissade qui mord un mur de 0,5 stud.

**Pas vérifié** : tout ce qui demande Roblox. Le coût réel d'une image, l'aspect du néon, des `Decal` (éclairés par la map) et des particules, le calage sur le
vrai son, l'enchaînement avec `FinisherSheriffLastTrain` en match. Les planches viennent de Blender : mêmes places, mêmes tailles, mêmes transparences, mais ce
n'est pas l'image de Roblox.
