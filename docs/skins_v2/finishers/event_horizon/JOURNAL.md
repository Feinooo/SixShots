# JOURNAL : EVENT HORIZON et MILKY WAY (finishers du couteau ANDROMEDA)

Pour reprendre : lire `NOTES.md` (ce qui est livré), puis ceci. Tout est dans ce dossier, tout se relance.

## Les outils

| Commande | Ce que ça fait |
|---|---|
| `python -I -B textures.py [galaxie] [disque] [petites] [couleurs]` | toutes les images |
| `bash .../blender/bundles/lancer_blender.sh .../decors.py` | `Andromeda_Effets.fbx` + `fiche.json` (les formes sont dans `formes.py`, en numpy) |
| `python -I -B etude/banc.py <dossier>` | joue le vrai module dans un faux moteur, toutes les situations ; `SEUL="plein air"` pour une seule |
| `python -I -B etude/apercu.py <scene.json> <sortie.jpg> <t1,t2,...>` | les images d'étude, sans Blender |

`python` = celui de Blender (`C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe`).

## Décisions

- **Une image dans l'espace = une plaque invisible + un SurfaceGui sans lumière du lieu** (`LightInfluence = 0`). Un Beam à plat n'a jamais été essayé
  dans le jeu et son orientation n'est pas documentée ; un Decal est éclairé par le lieu (terne à l'ombre). `PLAQUES = "decal"` est le repli.
- **Chaque écran voit la belle face de la galaxie** : vue de l'autre côté, on la retourne. Les bras vont donc toujours dans le même sens que l'image,
  et les vraies étoiles (`formes.py`) suivent les bras peints (`textures.angle_bras`).
- **Le spaghetti n'a pas de squelette** : les deux bouts de chaque membre suivent le même tourbillon, avec un retard donné par leur distance au ventre
  le long du corps (`CHAINE`). Un vêtement 3D (WrapLayer) ne peut pas s'étirer : il s'efface en 0,10 s.
- **La bille est un maillage** (elle s'écrase en avalant) en néon noir : ni lumière ni reflet.
- **La galaxie penche bord proche en haut** : on la voit d'en dessous, comme une vraie, et son bord le plus bas reste au-dessus des têtes.
- Moments de la direction artistique gardés tels quels.

## Autocritique

Aperçus numpy du vrai module, à la taille du jeu (640 de large) puis agrandis.

### EVENT HORIZON
1. La bille, le disque et l'arche se lisent d'un coup d'œil, mais la victime n'est que des cubes qui tournent. → un retard par membre (`CHAINE`), marée
   plus forte, membres qui s'amincissent, étoile de fin plus grosse.
2. Le spaghetti se lit (longues jambes, tête étirée). Les cheveux partent à côté de la tête ; trop de tours, on perd le fil ; l'arche se détache de la
   bille quand elle s'aplatit. → cheveux et chapeaux attachés à leur membre, 1,15 puis 0,92 puis 0,72 tour, lentille aplatie avec la bille.
3. Très bon de 0,23 à 0,50. L'onde laisse de larges traînées bleues au sol. → voile de l'onde divisé par deux. Étincelles plus chaudes.
4. L'équité, calculée (`equite.py`) : un adversaire dans l'axe restait caché 0,30 s après la dernière bouchée. → le disque devient transparent en
   0,14 s dès que la victime est avalée (`DIGERE`). Maintenant 0,10 s. C'est aussi plus lisible : la bille seule se referme.

### MILKY WAY
1. La galaxie est belle, mais on voit une tête seule en l'air, une victime brune « brûlée », des volutes maigres, un trait de lumière hors de l'écran.
   → tête et buste s'effacent ensemble, nuit bleue plus dense, volutes 104 et 74 étoiles, trait qui part du noyau.
2. Galaxie trop haute dans l'écran du tueur, un bras coupé. Victime encore brune, ciel trop clair entre les bras. → elle se lève en reculant d'un stud et demi, galaxie plus
   loin, moins penchée, nuit plus sombre entre les bras, étoiles qui s'allument sur son corps.
3. Le corps étoilé cerné d'or est une vraie image. Mais le buste repasse par sa couleur pâle en s'effaçant, et le battement dessine un cercle
   d'interface. → le corps s'efface avant son voile, rond supprimé (le noyau flambe et jette des étoiles), étoiles pleines plus petites.
4. Le départ du buste restait mou. → l'étoile du cœur flambe à 1,15 et le buste part dessous en 0,12 s ; la galaxie peinte est pleine dès 1,47
   (elle était pâle jusqu'à 1,75).

5. Les cas difficiles : mur derrière elle, la galaxie était au-dessus du tueur, hors de l'écran ; plafond bas, on n'en voyait que la tranche ; tueur à
   4 studs, la tête de la victime sortait de l'image. → galaxie « tableau » devant un mur, petite et de face sous un plafond bas, montée plus courte de près.
6. Le film : après 3,20 le tueur ne voyait plus rien, le trait était parti par le haut de son écran. → douze étoiles d'or retombent à la place du noyau jusqu'à 3,55.
   Red Giant : la victime passait au rouge sombre. → son voile est une nuit prune.

## Pièges
- `FinisherAndromeda.lua` et `Andromeda_Effets.fbx` vont ensemble ; si `formes.py` change, relancer `decors.py`.
- Aucune teinte au-dessus de 235 (le banc refuse), sauf le crème des étoiles, qui ne sert qu'aux images.
- Le PC est chargé la nuit : neuf images à 1440 ont pris 5 minutes. Juger à 640.

## État (2027-01-02, 4 h)
Livré : module, FBX et fiche à jour avec `formes.py`, 7 images + 12 pour les couleurs, 6 planches, film, NOTES. Dernier banc : 710 sur 710 (`"gui"`), 230 sur 230 (`"decal"`).
Les planches 3 et 5 datent d'avant les étoiles qui retombent à la fin ; la 4 les montre un peu trop grosses sous le plafond bas (réduites depuis).
Reste au pilote : poser, envoyer les images, mettre les ids, puis NOTES §7 dans l'ordre. Le point 1 (images sur SurfaceGui) décide de tout le reste.
