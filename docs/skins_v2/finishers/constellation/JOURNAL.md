# Journal : CONSTELLATION et NEW PLANET (Sheriff ANDROMEDA)

Pour reprendre : lire `NOTES.md` (ce qui est livré), puis ceci. Tout est dans ce dossier, tout se relance. `python` = celui de Blender
(`C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe`), `<T>` = un dossier de travail hors du dépôt.

| Commande | Ce que ça fait |
|---|---|
| `python -I -B formes.py` | compte les triangles de chaque volume |
| `python -I -B textures.py` | les 7 PNG |
| `bash .../blender/bundles/lancer_blender.sh .../objets.py` | `SheriffAndromeda_Effets.fbx` + `fiche.json`, puis relecture du FBX |
| `python -I -B etude/banc.py <T> [court]` | joue le vrai module, toutes les situations (10 min ; `court` : celles des planches, 1 min) |
| `python -I -B etude/rendu.py <T>/c_plein_air.json <sortie.png> pres 0.3,0.6,0.9` | des images, sans Blender |
| `python -I -B etude/planches.py <T>` | les quatre planches |
| `python -I -B etude/film.py <T> etude` | les deux films |

## Conception (avant la première ligne)
- Un seul module, `FinisherSheriffAndromeda.lua` : CONSTELLATION (1 à 4), NEW PLANET (5 et plus), et CONSTELLATION encore quand NEW PLANET n'a pas la place.
- **CONSTELLATION.** Les étoiles sont posées sur les vraies articulations (repères R15 « ...RigAttachment »), avancées vers l'oeil tant que le corps est là.
  Des maps en plein soleil : un trait clair sur un mur clair ne se voit pas. Donc le corps devient un morceau de nuit, et en s'effaçant il laisse une
  ombre de nuit douce le long de chaque trait (Beam) : les traits d'or et les étoiles se détachent partout.
- **NEW PLANET.** Aucune texture sur la planète : une image posée pour la première fois sort grise 1 à 3 s dans Roblox. Tout est en volumes peints
  (couleurs de sommet), et chaque changement est un changement de RAYON : l'océan monte et noie les creux, l'herbe sort des hauteurs, les nuages percent.
  Quatorze plaques de roche se referment sur elle une à une (la lave luit dans les joints), puis se soudent.
- La touche tendre : elle ressort, minuscule, debout au pôle de sa planète, et fait signe en partant.
- La planète monte au-dessus des têtes (le bas à 5,4 studs) : elle ne cache personne au sol.

## Autocritique : CONSTELLATION
1. **Ça se lit déjà, mais c'est pâle au sol et le corps se défait mal.** En rétrécissant, les membres font un pantin en morceaux ; les jambes se perdent sur un sol clair ;
   l'étoile finale est un point. -> Le corps se fond dans son ombre de nuit au lieu de rétrécir, l'ombre est plus large et plus dense (0,50 -> 0,78), l'étoile filante a une queue
   (`CO_Trainee`), l'étoile finale double de taille.
2. **Un bonhomme qui salue, c'est bien ; il manque le sourire.** -> Son étoile de tête devient deux yeux et un sourire (`Visage`) le temps du salut. C'est ce qui fait sourire.
   Le trait du cou passait sur le visage : il s'arrête au rond de la tête. La main passait derrière la tête : elle salue plus au large.
3. **Cas difficiles** (glissade, trapu, très grand, R6, de côté, 40 studs) : tous lisibles. L'ombre de la tête faisait des cheveux -> la même ombre douce que les membres. Une étoile
   ne s'enterre plus, ni n'entre dans un mur tout proche.
4. **De nuit, à l'ombre, et le film** : elle se lit partout. Le salut fait deux allers-retours nets, elle plie les genoux, s'étire, file. Chez un tueur tout près, les étoiles s'effacent avant de toucher l'oeil.

## Autocritique : NEW PLANET
1. **Tout y est, mais petit et sale.** La victime dépasse de la boule ; la nuit derrière fait une tache de suie ; la croûte fait une boule brune ; l'anneau est vu par la tranche.
   -> La boule est mesurée (milieu et rayon de la pose) ; la nuit est un trou net dans le jour, avec une vraie spirale de galaxie ; la planète naît à 3 studs et grandit à chaque
   étape jusqu'à 4 ; l'axe penche deux fois plus vers le tueur.
2. **Belle, mais** : les plaques vues de dos étaient des fils de fer (fermées dessous) ; la croûte restait nue un tiers de seconde (fissures qui rougeoient plus tard, roche plus claire, océan plus tôt) ;
   elle sautait hors de l'écran ; l'arbre était devant elle.
3. **La fin** : la planète disparaissait bien avant l'étoile. Elle rapetisse deux fois moins (l'éloignement le fait déjà) : on la voit faire signe jusqu'au bout. La galaxie la suit.
4. **Cas difficiles** : à 2 studs, la planète était au-dessus de l'écran -> elle s'éloigne du tueur ; contre un mur, la nuit ne s'ouvrait pas -> elle est plus près de la planète ;
   un adversaire derrière : une seule coque translucide à la fois, ni vapeur ni nuit.
5. **Le film** : le rythme tient (un événement tous les quarts de seconde environ) ; la fin était faible, une petite étoile sur une tache sombre -> l'étoile est moitié plus grande, la nuit se referme en un
   dixième de seconde.

## Le banc complet (après les images)
Il a trouvé ce que les planches ne montraient pas ; tout est corrigé dans le module :
- une planète plus lente à devenir translucide que l'adversaire à passer derrière le bord de la nuit (0,39 s caché) -> la nuit est surveillée jusqu'à son bord : 0,142 s au pire ;
- une étoile dans un mur de biais -> chaque mur proche a son plan, l'étoile s'en écarte ; l'anneau sous le sol sous un plafond bas ; ses jambes dans le mur quand elle roule -> elle s'en écarte d'abord ;
- la lune ou une plaque dans une caisse -> leur chemin est essayé d'avance (pas de lune, ou la plaque part de plus près).
Essais de panne : la constellation ne lance que 5 rayons au départ, la panne voulue est donc au 5e (`situations.lua`).
Tolérances relevées pendant le réglage, à savoir si on y revient : planète 0,08 -> 0,20, bord de la nuit 0,10 -> 0,25, plaque en vol 0,25 -> 0,40, pointe d'étoile 0,60 -> 0,66, étincelle 0,50 -> 0,70.
Dernier passage, avec le module livré : 783 situations, tout est bon. FBX exporté et relu le 2027-01-02 à 3 h 54.

## Couleurs
`COULEUR=RedGiant python -I -B etude/banc.py <T>/RedGiant court` (ou Pulsar, Stardust, Wormhole) joue le module avec les teintes de NOTES.md §5 ; puis `planches.py <T> 5`.

## Reste à faire (par le pilote)
Import du FBX, envoi des 7 PNG, sons, lignes `ANCRES`, essai dans le jeu (NOTES.md §2 et §8).
