# Journal : finisher METAMORPHOSIS (Sheriff WINGBEAT)

- 20:42 départ. Lu : DA, contrat, livraisons monarch et lasttrain, OutilsPremium, Pirate, Mosquito, Dawnlotus, Finishers.client, formes et peinture du couteau, palettes.
- Choix : tout en couleurs de sommet (gris teinté par le code) ; un seul tiers de chrysalide, cloné trois fois ; ailes = cadre + vitraux, charnière au dos ;
  la victime est reposée à neuf pendant qu'on ne la voit pas (dans la chrysalide), face au tueur.

## 20 h 59 - 21 h 25 : objets, module, banc
- Objets, 2e version : la chrysalide était un vase (pied large, bouton d'or) ; elle est devenue une goutte, pointe en bas, dôme à trois segments,
  tige noire. Les cellules traversaient l'émail : les côtés sont coupés là où le profil fait un pli. 5 810 triangles (budget 6 000).
- Textures : `SW_Eclat.png` seulement. Les écailles de la fin sont celles du couteau jumeau (`MN_Ecaille`, déjà en ligne).
- Module écrit d'une traite, passe au banc du premier coup ; puis les murs : chaque aile cherche à chaque image l'angle où elle tient
  (elle se replie, et ne rapetisse qu'en dernier recours) ; la coquille rétrécit, les morceaux s'arrêtent avant le mur.
- Images, tour 1 (0,10 à 1,30 s) : la blague se lit. Défauts : les coques naissaient minuscules devant lui (une mini-chrysalide), ses yeux
  perçaient le dôme à 0,55. Corrigé : les coques arrivent de côté, presque à leur taille ; il est droit, et caché à 0,54 pile.
- Images, tour 2 (1,38 à 2,12 s) : poses et battements bien, mais les vitraux à 0,28 de transparence sont ROSES devant un mur bleu. Or rien ne doit
  cacher un adversaire plus d'un quart de seconde. Corrigé : chaque aile se remplit de couleur quand elle claque, quand il la regarde et quand elle
  bat, et redevient transparente entre-temps. À mesurer (`etude/couverture.py`).
- Le dossier temporaire est partagé entre agents : j'ai effacé par erreur des rendus provisoires du voisin « gulp » (prévenu) ; je travaille
  depuis dans un sous-dossier à moi.

## 21 h 25 - 22 h 35 : finitions
- Images, tour 3 (écran du tueur à 14 studs, Blender) : blague très lisible. Ailes un peu petites : envergure 8. L'éclat sortait de l'écran : montée
  limitée à 31 degrés au-dessus de son regard. Toc plus visible (9 degrés).
- Blender : neuf travaux pour trois places, mes rendus ont attendu plus de 35 minutes sans passer. J'ai écrit `croquis.py`, qui dessine le déroulé
  sans Blender, et fini avec lui.
- Images, tour 4 (2,07 à 2,78) : la lueur de l'éclat restait au sol ; en montant, les ailes pendaient comme une cape. Nouvelles clés : elles se
  rouvrent en grand pile à l'éclat, en silhouette de papillon.
- Équité mesurée pour la première fois : ailes presque opaques en permanence = un adversaire caché 0,87 s. Trop. Vitraux translucides sauf quand
  l'aile joue (`FEUX`), morceaux qui s'effacent plus tôt : 0,17 s pour les ailes, 0,23 à 0,32 s à l'ouverture. La chrysalide reste à 0,83 s (voulue).
- Images, tour 5 : les ailes au repos redevenaient roses ; teinte plus dorée quand on voit au travers (`VITRAIL`). Vitraux de la chrysalide kaki
  pendant l'allumage : le vert s'éteint avant. Mains qui traversaient les portes à 1,07 : il reste tassé le temps qu'elles s'écartent. Crochet pâle
  au départ des traînées : elles partent plus tard.
- Banc : 464 situations, tout est bon ; puis 64 après la toute dernière retouche (une couleur bornée à 1). Marge des pièces relevée de 0,14 à 0,17 stud.
- 22 h 43 : mes rendus Blender de la version finale toujours en file (22 minutes de plus), retirés. Les planches livrées sont celles de `croquis.py`.
