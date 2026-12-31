# Mission COUTEAUX : règles communes à tous les agents (2026-12-31)

À lire en entier avant de commencer, avec la partie de `C:\Users\User\Documents\SixShots_fichiers_prives\prompt_agent_couteaux.md`
qui te concerne (la demande du user, ses décisions, les interdits). Le pilote de la mission est le seul à toucher aux scripts
de `src/`, à Roblox Studio, à git, aux envois en ligne et à la mémoire. **Toi, tu livres dans ton dossier, et nulle part ailleurs.**

## 1. Ce qui ne se négocie pas

- **Équité.** Les nouveaux couteaux sont purement cosmétiques : même portée, même zone, même cadence, mêmes délais que le Classic.
  Côté code, le touché se calcule sur une « lame fantôme » (la lame du Classic avec les gestes du Classic). Ta part : que la lame
  VISIBLE passe au même endroit de l'écran, aux mêmes instants, pour que le coup reste crédible.
- **Une seule main, la droite.** La main gauche ne touche jamais le couteau. **Rien qui pend** (ni charme, ni chaîne, ni cordon).
- **Note d'âge Mild** : pas de sang, pas de blessure, rien d'horrible, rien qui évoque les jeux d'argent, l'alcool ou le tabac.
- **Original** : aucun nom, forme, motif, son ou geste repris d'un autre jeu, d'une marque ou d'une licence.
- **De vraies lames en acier qui brille.** Le user a refusé une lame juste colorée. On doit dire « couteau » avant de dire le thème.
- **Le HOLLYQUILL reste le plus beau et le plus rare** : on ne lui reprend rien (piquants, givre, grelot, boîte à surprise,
  couteau lancé en l'air à la sortie).
- **Finisher « 5 kills et plus »** : seulement pour le LAST TRAIN (MYTHIC). Un seul finisher pour les autres.
- Dépôt PUBLIC : aucun média non libre, aucune donnée personnelle, aucune clé.
- Rien de payant : aucune génération d'image, de vidéo ou de modèle.

## 2. Ce qu'on voit vraiment en jeu

- Vue à la première personne, FOV vertical 80 au départ (réglable). Le couteau est tenu par un gros bras en bloc **sans doigts**,
  en bas à droite ; la lame pointe vers la gauche, son plat face à l'œil. On voit surtout **le plat de la lame, la garde et le
  début du manche** : l'effort va là. Le poing cache une partie du manche.
- Repère caméra (studs, X droite, Y haut, -Z devant) : `COUTEAU_MAIN` = (1.415, -1.492, -4.041) ;
  `COUTEAU_DIR` (de la prise vers la pointe) = (-0.9776, -0.2049, -0.0473). Ces valeurs font foi dans
  `src/StarterPlayerScripts/ArenaJeu.client.lua` ; le rendu `couteau_jeu` de `blender/couteau.py` reproduit cette vue.
- Un contour noir de dessin animé cerne l'arme et le bras (il ne cerne pas les pièces translucides).

## 3. Le modèle

- Référence obligatoire : `blender/couteau.py`, `blender/Knife.fbx` (le Classic), `docs/hollyquill/CONTRAT_COUTEAU.md` §1 et §2,
  `blender/hollyquill/couteau/build_hollyquill_couteau.py` (un exemple complet, export et cuisson compris).
- `Marqueur_Prise`, `Marqueur_Haut`, `Marqueur_Bout` aux mêmes positions que dans `Knife.fbx` (à 0,5 mm près) : le jeu ramène la
  distance prise -> `Marqueur_Bout` à 2,3 studs. La pointe visible du couteau OUVERT est à `Marqueur_Bout`, sauf le karambit.
- Une pièce `Teinte_Lame` (le plat de la lame). Les bandes polies s'appellent `Poli_*` ou `Clair_*` (elles brillent au soleil).
  Tout le reste : `Corps_*`. Noms interdits ailleurs (sous-chaînes) : Reflet, Eclat, Bras, Handle, Neon, Verre, Aile, Wing,
  Reservoir, Eau_, Bordeaux, Noir, Rouge, Fonce, Acier, Bordure, Crosse, Epines, Ampoule, Lave_, Yeux, Compteur, Shroud, Crystal.
- **Pièces mobiles** : une articulation = un groupe de pièces + un axe. Un repère `Marqueur_Axe<Nom>` donne le point de l'axe.
  Dans `fiche.json` : `"groupes": {"<Nom>": ["pièce", ...]}` et
  `"articulations": [{"nom": "<Nom>", "parent": null | "<AutreNom>", "type": "pivot" | "glisse", "axe": [x,y,z], "direction": [x,y,z],
  "min": ..., "max": ...}]` (repère Blender du modèle ; angle en degrés, glissement en unités du modèle). Un groupe enfant suit son
  parent. Rien ne doit se traverser sur toute la course : vérifie-le par script et écris le résultat.
- Budget : 5 000 à 12 000 triangles au total, aucune pièce au-dessus de 6 000. Une seule texture partagée (atlas) par couteau :
  2048 pour EPIC, LEGENDARY et MYTHIC, 1024 ou 2048 pour RARE. Cartes PBR : `<Id>_Couleur.png` (sRGB), `_Metal.png`,
  `_Rugosite.png`, `_Normale.png` (OpenGL, Y+), et `_Emissif.png` si une lueur est utile.
- Pièges Roblox vérifiés : métal sombre = noir pur (couleur de base du métal au moins 85/255, ou métal entre 0,6 et 0,85) ;
  rugosité sous 0,30 = ciel blanc (0,32 au moins sur la lame) ; une couleur lumineuse trop claire devient blanche (canal le plus
  fort 235 au plus, un canal à 140 au plus) ; saturer plutôt qu'éclaircir ; pas de fente fine entre deux pièces de la lame
  (points noirs du contour).

## 4. Outils sur ce PC

- Blender 5.3 : `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe -b --factory-startup -P script.py`.
  Python avec numpy : `C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe -I` (pas de PIL, pas de Python système).
  ffmpeg : `C:\Users\User\AppData\Local\Medal\recorder-*\ffmpeg7.exe`.
- Skill `blender-armes` (outil Skill) avant tout travail Blender.
- **Le Blender ouvert du user** (outils `mcp__blender__*`) : un seul agent à la fois, seulement si le pilote te l'a donné, dans ta
  propre collection, sans jamais vider ce qui n'est pas à toi, sans `read_factory_settings`, sans enregistrer son fichier.
  Sinon, tout en arrière-plan.
- Jamais de copie de fichiers vers un autre dossier pour contourner un refus. N'arrête aucun programme que tu n'as pas lancé.

## 5. Comment tu travailles

- Tiens ton journal `docs/couteaux/JOURNAL_<TonSujet>.md` : où tu en es, décisions, pièges, à jour après chaque étape. La session
  peut être coupée : on doit pouvoir te relancer avec ce seul fichier.
- Scripts relançables, gardés dans ton dossier. Pas de fichier final fait à la main.
- Au moins 3 tours d'autocritique sur image, à la taille du jeu (petit, en bas de l'écran), au soleil et à l'ombre, avant de rendre.
- Rends un compte rendu court et honnête : ce qui est fait, ce qui est vérifié et comment, ce qui ne l'est pas, tes doutes.
