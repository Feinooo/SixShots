# JOURNAL : sons du BIG CATCH (BC_*) et du LAST TRAIN (LT_*)

Livraison : `audio/couteaux/bigcatch/` et `audio/couteaux/lasttrain/`, nulle part ailleurs. Commande : `DIRECTION_ARTISTIQUE.md` §2.4 à §2.6,
§4.4 à §4.8. Boîte à outils : `audio/couteaux/monarch/outils_sons.py` (importée, jamais recopiée ; on n'y AJOUTE que des fonctions, et les .wav
du MONARCH et du QUICKDRAW doivent rester identiques à l'octet). Lancer : Python de Blender `-I audio/couteaux/bigcatch/bigcatch_sons.py`, pareil pour
`audio/couteaux/lasttrain/lasttrain_sons.py`. Méthode, références du Classic et pièges : `JOURNAL_SONS_MN_QD.md`.

## OÙ J'EN SUIS : TERMINÉ (personne n'a encore écouté)

- [x] Lectures (DA, prompt B2, B4, son de kill, clés de T dans `gestes_pieces.py`)
- [x] Outils communs : courbe d'angle -> clics, contrôle de contacts.json, mélange avec le kill
- [x] `bigcatch_sons.py` (8 fichiers) et `lasttrain_sons.py` (14 fichiers)
- [x] Tours 1, 2, 3 (mesures ET images regardées)
- [x] SONS.md, reproductibilité, formats
- [ ] À refaire quand les gestes seront animés : relancer les deux scripts et lire la ligne « contacts.json » de SONS.md

## Décisions

- **Moulinet** : une dent tous les 24 degrés de T, posée au milieu d'un creux au repos (les petits dépassements d'après l'arrêt ne cliquent pas).
  Les clés T de `blender/couteaux/bigcatch/gestes/contacts.json` passent devant celles du script dès que le fichier existe. Forme acceptée :
  `{"BC_Sortie": {"T": [[0, 450, "lin"], [0.40, 0]], "contacts": [[0.40, "arret"], [0.49, "choc"]]}}` (temps en s, angle en degrés, adoucissement de
  `Couteaux.lua`), ou une simple liste de contacts. Les contacts, eux, sont seulement COMPARÉS : on change la table `INSTANTS` à la main.
- **Sortie du BIG CATCH** : `BC_Sortie` (avec goutte) 1 fois sur 3, `BC_Sortie_b` 2 fois sur 3.
- **`LT_Inspect` dure 2,30 s** au lieu de 2,20 : le choc de 2,05 s était coupé.
- **Finishers** : volume calculé pour ne jamais dépasser le finisher commun (sonie 400 ms -9,9 au plus, contre -9,4), plafond 1,40.
- **`LT_Kill`** : bouffées à partir de 0,130 s, après le choc du kill commun : elles n'ajoutent rien à la crête.
- **Ajouts qui ne sont pas dans la DA** : le souffle de la lame (0,33 à 0,50 s) dans les trois finishers, et les traverses en bois d'`LT_EndOfLine`
  (0,34 à 0,79 s, table `traverses`), à caler sur l'animation ou à vider.

## Tours d'autocritique

1. BC : finisher trop pointu, clics trop boisés, trou avant le ploc rempli par la réverbération, arrêt mesuré 10 ms trop tôt. Corrigés.
2. LT : `LT_AllAboard` était un mur de bruit (cloche enterrée), le passage d'`LT_EndOfLine` n'avait pas de rythme, les bouffées de kill ajoutaient
   0,5 dB de crête, les coups dépassaient le Classic de 2,4 dB entre 200 Hz et 6 kHz. Corrigés.
3. LT : pointe métallique ajoutée au « ta-tac » (visible jusqu'à 8 kHz), sonie de `LT_Swish_1` ramenée à 1 dB, bouffée de 1,00 s déplacée à 1,03 (couverte
   par la portière), `LT_EndOfLine` moins poussé (1,22 au lieu de 1,39). Écoute « téléphone » (au-dessus de 400 Hz) : BC perd 1,6 dB au plus, LT 3,3 dB au plus
   (le Classic perd 1,2 à 1,8 dB).

## Contrôles de la version finale

- Deux lancements : fichiers identiques à l'octet. MN et QD : identiques à l'octet après l'extension de la boîte à outils.
- 22 .wav mono 44,1 kHz 16 bits, durées justes, ni écrêtage, ni clic au bord, ni continu. 22 images regardées.
- Lecture de contacts.json essayée avec un faux fichier (clés T reprises, choc déplacé de 30 ms signalé). Le vrai n'existe pas encore.
- `blender/couteaux/monarch/gestes/contacts.json` a été réécrit à 03:35 : relu après, 30 contacts sur 30 à 5 ms près.

## Limites connues

- Quatre traverses d'`LT_EndOfLine` et la bouffée d'`LT_Sortie` (0,38 s) sont couvertes par un autre son : pas mesurables à part (dit dans SONS.md).
- Les clés T de la DA tournent à vitesse constante : pour entendre le moulinet accélérer ou ralentir, il faut des clés adoucies.
- Fichiers mono : « de gauche à droite » (`LT_AllAboard`) n'est que suggéré par le niveau et la hauteur.
