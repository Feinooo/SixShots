# Audit d'équité : les 4 nouveaux couteaux et les 4 camouflages

Écrit le 2026-12-31. **Lecture du code et calculs hors jeu seulement : rien n'a été lancé dans Studio pour cet audit.** Les numéros de ligne sont ceux
du dossier de travail ce jour-là (`AJ` = `ArenaJeu.client.lua`, `AS` = `ArenaServer.server.lua`, `FI` = `Finishers.client.lua`, `CO` = `Couteaux.lua`,
`OP` = `OutilsPremium.lua`). Aucune correction ci-dessous n'est appliquée ni testée.

La règle : à l'œil tout change, en combat rien ne change par rapport au couteau Classic.

## En bref

- **Dégâts, cadence, délai, retour au Sheriff, élan, sons entendus par les autres : pareils pour tous.** Aucun chiffre propre à un couteau n'y entre.
- **Le touché passe par la lame fantôme du Classic dans tous les cas normaux.** Un seul chemin de secours utilise la vraie lame (défaut 4).
- **Deux finishers posent un vrai problème d'équité** : REELED IN se voit au-dessus des murs, END OF THE LINE peut servir d'écran entre deux joueurs.
- **Le Hollyquill a changé** (lame 1,2 % plus courte), alors qu'il ne devait pas (défaut 5).

## 1. Question, verdict, preuve

| # | Question | Verdict | Preuve |
|---|---|---|---|
| 1 | Touché par la lame fantôme : coup 1, coup 2, clic gardé, pendant la sortie, l'inspection, en glissade, en l'air, FOV, téléphone, manette | **Oui** : un seul calcul, le même pour toutes les commandes. Il ne regarde que `vue.aLui` | AJ 5359-5372 (directions de la lame), 5435-5491 (boucle du touché), 8821-8912 (lame fantôme), 10328-10329 (appel à chaque image) |
| 1 | Après un changement d'arme | **Oui** : la vue d'avant est effacée d'un coup quand un couteau sort. Couteau rangé pendant le coup : dernier essai au viseur, sans lame, pour tous | AJ 4428, 5459-5467 |
| 1 | Un secours utilise-t-il la vraie lame ? | **Oui, un** : si la lame fantôme n'existe pas (défaut 4) | AJ 5363-5366 |
| 1 | Camouflages | **Même touché** : même géométrie que le Classic (même taille, mêmes repères, 41 pièces, 9 874 triangles), pas de profil, donc le chemin du Classic | AS 777 ; mesure des deux FBX |
| 2 | Délai sortie -> premier coup | **Identique** : `bloque` et `inspectApres` sont ceux du Classic, comptés depuis l'appui | CO `preparer` ; AJ 4769-4777 |
| 2 | Cadence, durée d'un coup, blocage | **Identiques** : `duree` d'un coup imposée ; `lacher`, `attrape`, `cale`, `camera` effacés ; `bloque = 0` hors sortie | CO `preparer` ; AJ 5495-5523 ; AS 5023 |
| 2 | Retour au Sheriff | **Identique** : aucune ligne propre à un couteau dans le changement d'arme | AJ 4742-4806 |
| 3 | Le serveur traite-t-il un nouveau couteau autrement ? | **Non** : il ne teste que le nom d'outil « Knife ». Poignée de 0,25 stud, pièces sans masse, collision, requête, contact ni ombre ; prise à la même distance de la pointe. Seul le nom du finisher diffère | AS 788-812, 5016-5104, 5211 |
| 3 | Élan après un kill | **Identique** : déclenché par la réponse du serveur, sans regarder le couteau | AJ 7310 et suivantes |
| 4 | Sons entendus par les autres | **Identiques** : un seul son commun par coup, même volume (0,7), même portée. Sortie, souffle, attentes, inspection et signature de kill sont joués sans position, donc chez le porteur seul | AS 4945 ; AJ 6847-6850, 866 et suivantes |
| 4 | Son des finishers | **Pas plus fort que le commun**, sauf END OF THE LINE : +2 dB d'énergie en tout, car il dure plus longtemps. Tableau 2.2 | calcul sur les fichiers WAV |
| 4 | Taille en main | **Un peu différente** : tableau 2.1. Rien n'est affiché dans le dos | mesure des FBX |
| 4 | Lueurs en main | **À confirmer** : deux couteaux ont une carte lumineuse, un a une pièce Neon ; le Classic n'en a pas (défaut 3) | fiches des modèles ; AS 818-832 |
| 5 | Kill instantané | **Oui** : la mort est faite avant l'effet ; chez le tueur, l'effet part dans la même image | AS 5248-5253 ; AJ 7267-7310 |
| 5 | Kill refusé : le corps revient | **Oui** pour les trois : l'effet joue sur une copie, tout est dans un dossier détruit d'un coup, le son aussi ; le corps reprend son état exact | FI 1691-1717, 1720-1750 ; OP `finisher` |
| 5 | Un objet d'effet arrête-t-il une balle ou un coup ? | **Non** : toutes les pièces passent par `inerte` ou `hote`. Le corps de la victime est figé et fantôme côté serveur, pour tous les finishers | OP `inerte` ; AS 5227-5239 |
| 5 | Effets à travers un mur | **Non à travers** (voile `Occluded`, lumière coupée au mur, longueurs mesurées par rayons). **Oui au-dessus** (défaut 1) | OP 507 et `lumiereFinisher` |
| 5 | Vue bouchée, joueur ralenti | Aucun ne touche à la caméra, à l'écran ni à un personnage. **Mais** le grand train est un écran translucide (défaut 2) | recherche dans les trois modules : aucun Humanoid, caméra modifiée ou élément d'écran |
| 5 | Nettoyage | **Complet** : dossier détruit à la fin, sur erreur et sur annulation. Aucune connexion, aucune tâche différée dans les trois modules | FI 1806-1822 |
| 6 | Performance du porteur | **Plutôt mieux** : 4 à 10 pièces à placer par image au lieu de 41 ; en plus, le calcul de la lame fantôme et des pièces mobiles. Aucune création à chaque image. À chiffrer en jeu | AJ boucle des pièces ; CO `offsets` |
| 6 | Performance des autres | **Équivalente** : 3 140 à 11 878 triangles contre 9 874. Au kill, LAST TRAIN lance 53 à 142 rayons : à chiffrer au téléphone | mesure des FBX ; `finishers/lasttrain/NOTES.md` |
| 7 | Classic | **Inchangé**, sauf le délai compté depuis l'appui (+ 0,01 s) pour tous les couteaux : sur un appareil lent, il peut frapper un peu plus tôt qu'avant | AJ 4769-4777 |
| 7 | Hollyquill | **Changé** (défaut 5) | AJ 4467 |
| 7 | Sheriffs | **Inchangés** : aucune branche du Sheriff modifiée dans les quatre fichiers | `git diff 116f9fd..HEAD -- src` |

## 2. Les chiffres calculés

### 2.1 Taille en main (studs, à l'échelle du jeu : prise -> repère de pointe = 2,3)

| Couteau | Aire de profil | Longueur | Dépasse sous le poing | Dépasse au-dessus | Pièces | Triangles |
|---|---|---|---|---|---|---|
| Classic et camouflages | 0,86 | 3,09 | 0,42 | 0,34 | 41 | 9 874 |
| Hollyquill | 0,78 (-9 %) | 3,19 | 0,39 | 0,39 | 9 | 9 866 |
| WINGBEAT | 1,13 (**+31 %**) | 2,78 | 0,39 | 0,39 | 8 | 10 448 |
| QUICKDRAW | 0,69 (-20 %) | 3,02 | 0,25 | 0,13 | 4 | 3 140 |
| BIG CATCH | 0,82 (-5 %) | 2,03 | **1,09** | 0,58 | 8 | 9 472 |
| LAST TRAIN | 1,28 (**+49 %**) | 3,15 | 0,50 | 0,50 | 10 | 11 878 |

« Dessous » et « dessus » : dans le repère de l'outil. L'écart le plus grand (0,42 stud²) est petit devant un corps entier. Je ne le compte pas comme un défaut,
mais il doit être regardé à 40 studs (mesure M5).

### 2.2 Son des finishers, au volume du jeu (réglage des effets à 1)

| Finisher | Énergie totale | Temps au-dessus de -30 dB |
|---|---|---|
| Commun | -12,5 dB | 1,45 s |
| BUTTERFLY EFFECT | -13,4 dB | 0,95 s |
| REELED IN | -12,6 dB | 0,90 s |
| ALL ABOARD | -12,8 dB | 0,90 s |
| END OF THE LINE | **-10,3 dB** | 1,55 s |

Comme le commun, ces sons ne sont pas placés dans l'espace : ils disent qu'il y a eu un kill, pas où.

## 3. Les défauts, du plus grave au plus petit

### Défaut 1 (moyen) : REELED IN montre à toute la map où est le tueur

**Où** : `FinisherBigCatch.lua` 35, 40, 663-669.
**Scénario** : un joueur tue au BIG CATCH derrière un mur plein de 8 studs. Une ligne claire de 44 studs descend du ciel sur la victime, de 0,30 à 1,12 s : 39 studs
dépassent du mur. Son épaisseur est réglée pour garder environ 2,4 pixels à toute distance. Le corps passe au-dessus du mur à 0,77 s. Tous ceux qui voient ce
bout de ciel, jusqu'à 400 studs, savent où est le tueur (à quelques studs de sa victime). Avec le Classic, le même mur cache tout.
Les notes du finisher disent que ce dépassement est voulu : c'est donc un choix à trancher, pas un oubli. Il contredit la règle « ni plus facile à repérer ».

**Correction minimale** : pour un écran qui ne voit pas la victime, tout reste sous la hauteur du mur. Remplacer

```lua
	local portee = CIEL + 6
```
par
```lua
	-- (équité) un mur entre cette caméra et elle : rien ne dépasse au-dessus, sinon la ligne montre où est le tueur
	local cachee = not O.libre(f, f.cam, f.centre)
	local ciel, hauteur = cachee and 4 or CIEL, cachee and 3 or HAUTEUR
	local portee = CIEL + 6
```
puis, juste dessous, `f.ouvert = ligne > CIEL` par `f.ouvert = ligne > ciel`, `math.min(ligne - 0.05, CIEL)` par `math.min(ligne - 0.05, ciel)`, et
`axe.Y + HAUTEUR` par `axe.Y + hauteur`. Le tueur et ceux qui voient la victime gardent l'effet entier. À repasser au banc d'essai du finisher.

### Défaut 2 (moyen, à mesurer) : END OF THE LINE fait un écran entre deux joueurs

**Où** : `FinisherLastTrain.lua` 48 et 68.
**Scénario** : à 5 kills et plus, un train de 6 studs de haut (4,5 si le tueur est tout près) passe 1,5 stud derrière la victime, de 1,20 à 1,65 s, sur 36 studs de
voie au plus. Un adversaire situé de l'autre côté ne voit plus le tueur qu'à travers des volumes à 35 à 45 % et des arêtes Neon à 70 et 100 %. Le tueur est gêné de la
même façon. La coupe commune ne met entre eux que le corps de la victime.
**Correction minimale**, si la mesure M7 confirme la gêne :

```lua
local OPACITE = { loco = 0.30, wagon = 0.22, vitre = 0.22, trait = 0.70, traitWagon = 0.45, phare = 1, rond = 0.30, traverse = 0.45, rail = 1 }
```

**Attention** : `REGARD_CRITIQUE.md` propose de remplir la locomotive pour la rendre plus belle. Ce serait pire pour l'équité.

### Défaut 3 (petit, à confirmer) : deux couteaux brillent dans la main, vus par les autres

**Où** : `AS` 1053-1058 et 818-832 ; fiches des modèles LAST TRAIN et WINGBEAT.
**Scénario** : dans un hangar sombre, le foyer du LAST TRAIN (prévu en Neon) et les zones lumineuses du WINGBEAT (force prévue 0,5, environ 15 % de l'atlas) restent
visibles quand le Classic est noir. Le porteur est plus facile à repérer. Les couleurs du WINGBEAT vont de 0,45 à 0,9.
**Correction minimale** : éteindre l'outil porté, pas la vue du porteur, qui est fabriquée depuis `ArenaModeles`. Dans `cloneArme`, avant `return o` :

```lua
	if type == "Knife" and LOBBY.Couteaux.FICHES[o:GetAttribute("Profil") or ""] then -- (équité) vu par les autres : pas plus lumineux que le Classic
		for _, d in ipairs(o:GetDescendants()) do
			if d.Name == "Corps_Foyer" then d.Material = Enum.Material.SmoothPlastic end
			if d:IsA("SurfaceAppearance") then pcall(function() d.EmissiveStrength = 0 end) end
		end
	end
```
À vérifier : que le serveur a le droit d'écrire `EmissiveStrength` (sinon le `pcall` ne fait rien) et que la vue du porteur brille toujours.

### Défaut 4 (petit) : sans lame fantôme, c'est la vraie lame qui touche

**Où** : `AJ` 5363-5366.
**Scénario** : le modèle du Classic manque, ou une erreur coupe la boucle d'affichage avant le calcul. Le touché prend alors la lame affichée, qui n'a ni la place ni la
longueur du Classic (karambit surtout). Rien de tel n'a été vu : c'est une sécurité qui part dans le mauvais sens.
**Correction minimale** : remplacer

```lua
		local fantome = S.vue and S.vue.aLui and S.vue.lameFantome
		if not (lame or fantome) then return nil end
```
par
```lua
		local aLui = S.vue and S.vue.aLui
		local fantome = aLui and S.vue.lameFantome
		if not fantome and (aLui or not lame) then return nil end -- (jamais la vraie lame d'un couteau à lui : le viseur seul)
```

### Défaut 5 (petit) : la lame du Hollyquill a changé

**Où** : `AJ` 4467.
**Scénario** : l'étirement de 1,2 % est maintenant réservé aux couteaux sans profil. Or le Hollyquill a un profil : sa lame, qui sert au touché, perd 0,011 stud à chaque
bout, et ses bandes d'acier ne se chevauchent plus (les petits points noirs corrigés autrefois peuvent revenir). L'effet en combat est négligeable, mais l'en-tête de
`Couteaux.lua` promet « leur code, inchangé ».
**Correction minimale** :

```lua
			if outil.Name == "Knife" and not S.couteaux.FICHES[outil:GetAttribute("Profil") or ""] then
```

### Défaut 6 (petit) : quand l'effet ne peut pas se jouer, le corps reste debout trop longtemps

**Où** : `FI` 1621.
**Scénario** : plus de 6 effets en même temps, ou victime à plus de 400 studs. Avec le commun, le corps disparaît à 0,50 s. Ici il reste debout et figé 0,85 s (ALL ABOARD),
1,00 s (BIG CATCH), 1,55 s (END OF THE LINE) ou 1,95 s (WINGBEAT) : un leurre sur lequel un autre joueur peut gaspiller une balle.
**Correction minimale** :

```lua
	task.delay(registre and COUTEAU.CACHE or PREMIUM.cache(nom, serie), function() cacherCorps(modele) end)
```

### Défaut 7 (petit) : deux finishers sortent de la place du kill

**Où** : `FinisherMonarch.lua` 559 et 574 ; `FinisherLastTrain.lua` 351 et 357.
**Scénario** : kill au fond d'une ruelle. La victime du WINGBEAT est emportée jusqu'à 9 studs (souffle : 11), le train file jusqu'à 10 ou 18 studs de chaque côté. Quelqu'un qui
ne voyait pas la victime peut voir passer l'effet au coin du mur. Avec le commun, tout reste à moins de 2 studs.
**Correction minimale** (même idée que le défaut 1). WINGBEAT : dans `f.trajet`, `TRAJET` devient `(O.libre(f, f.cam, f.centre) and TRAJET or 3)` ; dans `f.soufflePortee`, `11`
devient `(O.libre(f, f.cam, f.centre) and 11 or 4)`. LAST TRAIN : aux deux lignes, `f.C.PORTEE` devient `(O.libre(f, f.cam, f.centre) and f.C.PORTEE or CONFORT)`.

### Défaut 8 (très petit) : finisher inconnu juste après l'arrivée dans la partie

**Où** : `FI` 1626-1630.
**Scénario** : le registre n'est pas encore chargé chez un joueur qui arrive. Le nom du finisher n'est pas reconnu, la fonction sort sans cacher le corps : il reste debout,
traversable, jusqu'à la réapparition (10 s au plus).
**Correction minimale**, juste avant `nom, couleurEnCours = COULEURS.decoupe(nom)` :

```lua
	if not COUTEAUX and type(nom) == "string" and nom:sub(1, 7) == "Couteau" and nom:sub(1, 17) ~= "CouteauHollyquill" then nom = "Couteau" end
```

### Sans correction conseillée

- Deux attentes sont plus courtes que leur équivalent du Classic (1,0 et 1,1 s contre 1,2 s) : la lame fantôme revient au repos d'un coup, seulement après 8 à 12 s sans bouger.
- REELED IN place la coupe à la poitrine et non à la taille : si on refrappe pendant la coupe, la lame fantôme part d'un peu plus haut pendant 0,1 s. Le viseur couvre déjà ce moment.
- Petits sons en plus pour le porteur seul (retours de coup, signatures de kill, attentes) : ils peuvent couvrir un pas. C'est un désavantage pour lui, minuscule.
- BIG CATCH : la pointe visible n'est pas là où le coup touche. Pas d'écart de touché, mais le porteur peut se croire plus court ou plus long.

## 4. Ce que les mesures déjà faites ne couvrent pas, et ce qu'il faut mesurer

Déjà fait par le pilote : 0 d'écart lame / lame fantôme sur 3 414 images **avec le Classic**, et mêmes touches à 16 places fixes et sur 3 cibles mobiles. Ça ne prouve rien sur la lame
fantôme **quand un nouveau couteau joue ses propres gestes**, ni à basse cadence d'images, ni pendant une sortie ou une inspection.

| # | Mesure en jeu | Attendu |
|---|---|---|
| M1 | Lire `vue.lameFantome` par rapport à la caméra, à instants figés : `CoupFige` = 0,05 / 0,10 / 0,15 / 0,19 / 0,25 / 0,30 / 0,40 (coups 1 et 2), `GesteFige` = 0,2 / 0,5 / 0,8 (sortie). Classic, puis les 4 couteaux | la même place, à 0,001 stud près |
| M2 | Taux de touche à 5, 6, 7 et 7,5 studs, à 20, 30 et 60 images/s. Coup lancé 0,17, 0,30 et 0,50 s après la sortie, puis 0,3, 1,0, 1,9 et 2,1 s après le début d'une inspection, puis pendant la coupe du finisher | même nombre que le Classic, à une touche près sur 50 |
| M3 | 50 sorties par couteau, clic gardé : temps entre l'appui et le départ du coup. Pareil pour coup -> Sheriff -> tir | même médiane et même minimum, à une image près |
| M4 | MicroProfiler, téléphone d'entrée de gamme : durée de « ArenaJeu » par image avec chaque couteau ; image la plus longue au kill pour chaque finisher ; 4 kills en 2 s | jamais plus lent que le Classic de plus de 0,3 ms ; pas d'image perdue de plus que le commun |
| M5 | Lire dans Studio la matière de `Corps_Foyer` et `EmissiveStrength` des deux modèles. Puis captures à 40 studs, dans le coin le plus sombre de PORT CARGO et au soleil : même avatar, même pose, tous les couteaux | aucun couteau visible là où le Classic ne l'est pas |
| M6 | Second joueur à 60 studs, derrière un mur de 8 studs. REELED IN figé à 0,50 puis 0,90 s | aujourd'hui : visible ; après correction : rien |
| M7 | END OF THE LINE figé à 1,30, 1,45 et 1,60 s : capture d'un adversaire 5 et 10 studs derrière le train, vue par le tueur et de l'autre côté | silhouette lisible du premier coup d'œil |
| M8 | Latence simulée, kill refusé à 0,3, 0,7, 1,3 et 1,6 s, pour chaque finisher | corps entier et opaque, `ArenaFinishers` vide, son coupé |
| M9 | Second joueur à 10 studs, son activé : sortie, inspection et attentes de chaque couteau | aucun son, sauf celui des coups |
| M10 | M2 en réduit au FOV minimal et maximal, en écran de téléphone vertical et large, à la manette | comme le Classic |

## 5. Ce qui n'est pas tranché

L'éclat réel en main (M5), la gêne réelle du grand train (M7), le coût au téléphone (M4), et les couleurs des couteaux (4 déjà branchées pour le WINGBEAT, 8 à venir). Leur code passe par le même chemin que leur couteau de base (profil
gardé), mais leur rendu et leurs lueurs n'ont pas été mesurés.

## 6. Suite donnée par le pilote (2026-12-31)

| Défaut | Suite |
|---|---|
| 1, REELED IN au-dessus des murs | **corrigé** : un écran qui ne voit pas la victime n'a ni ligne au ciel ni remontée. Vu en jeu, caché puis en vue |
| 2, le grand train fait écran | **corrigé** : wagons à 0,22 (arêtes 0,45), seule la locomotive est pleine et passe en 0,12 s au plus ; translucide si elle est plus lente ou passe à moins de 4 studs des yeux |
| 3, lueurs dans la main | **corrigé** dans `cloneArme` : 0 pour les autres, inchangé pour le porteur (lu en jeu : 0,9 dans sa vue, 0 sur l'outil) |
| 4, secours avec la vraie lame | **corrigé** : sans lame fantôme, le viseur seul |
| 5, lame du Hollyquill | **corrigé** : son étirement est revenu |
| 6, corps debout trop longtemps | **corrigé** : 0,50 s, comme la coupe commune |
| 7, effets qui sortent de la place du kill | **corrigé** pour le WINGBEAT et le LAST TRAIN (vus en jeu) : 4 studs de voie au plus de chaque côté quand un mur cache la victime |
| 8, finisher inconnu à l'arrivée | **corrigé** : la coupe commune |

**M1, faite en jeu** : place de la lame qui touche, lue à chaque image dans la vue, pour le Classic et les 4 couteaux, sur la même série (sortie, inspection, premier
coup donné pendant l'inspection, puis clic gardé : 8 coups). Au repos : 0,0000 stud d'écart. Sortie et inspection : 0,009 stud au plus. Coups : médiane de 0,004 à
0,067 stud, le même ordre de grandeur que le Classic comparé à lui-même deux coups plus tard (0,015 à 0,033). Les plus grands écarts, au milieu du fouet, viennent du
calcul entre deux images, et le Classic a les mêmes avec lui-même.

**M2, faite en jeu** : clic gardé sur un mannequin, 8 cibles (face à 5 studs / face à 10,25 / droite 6 à 5 / gauche 6 à 5 / profil à 9 / face à 11,75, hors de portée /
cible qui traverse à 24 studs par seconde / cible qui recule et revient de 5 à 13), images par seconde bridées. À 60, mesure plus longue faite avant (19 cibles) : pareil.

| Couteau | 20 images/s | 30 images/s |
|---|---|---|
| Classic | 4 4 4 3 4 **0** 9 8 | 4 4 4 4 4 **0** 11 10 |
| WINGBEAT | 4 4 3 3 4 **0** (fin de la partie) | 4 4 3 4 4 **0** 11 9 |
| QUICKDRAW | 4 4 4 4 4 **0** 11 9 | 4 4 4 3 4 **0** 9 8 |
| BIG CATCH | 4 4 3 3 4 **0** 10 7 | 4 4 4 4 3 **0** 9 8 |
| LAST TRAIN | 4 3 4 3 4 **0** 10 7 | 4 4 4 4 4 **0** 11 9 |

Cibles fixes : une touche d'écart au plus par cible, et jamais une touche hors de portée. Cibles mobiles : la même fourchette pour tous (le coup part au hasard du trajet).

**M3, faite en jeu** : de l'appui sur la touche au premier coup, clic gardé, 5 sorties par couteau : Classic 180 à 187 ms, WINGBEAT 177 à 183, QUICKDRAW 178 à 184,
BIG CATCH 181 à 183, LAST TRAIN 174 à 184. Cadence ensuite : 483 ou 484 ms pour les cinq.

**M5** : lue sur l'arme que voient les autres joueurs : plus aucun Neon, `EmissiveStrength` à 0 sur toutes les pièces, ni lumière ni particule.
**M7, faite en jeu** : deux adversaires 5 et 10 studs derrière la voie, à 1,20, 1,40 et 1,66 s : silhouettes, visages et barres de vie lisibles à travers les wagons.
**M8, faite en jeu** : kill refusé par le serveur, corps rendu en 0,05 s, `ArenaFinishers` vide. **M9**, par le code : sortir, inspecter, attendre n'envoient rien au serveur.
