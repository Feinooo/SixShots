# Journal (pour reprendre)

**État : TERMINÉ le 2027-01-01.** Reste : une écoute humaine, puis l'envoi et le branchement par le pilote.

- Relancer : `python -I -B lasttrain_sheriff_sons.py [SL_Kill_5 ...]` ; `--couches` (énergie de chaque couche), `--md` (SONS.md et contacts.json seuls), `--verif` (force de chaque instant, petite enceinte, raies, attaques non voulues, silence, notes).
- Déplacer un moment : table `INSTANTS`. Niveaux : table `NIVEAUX` (mesure, cible, crête, arrondi maximal des pointes). Volumes relatifs : 3e argument de chaque `p.poser`.
- Le script importe `audio/couteaux/lasttrain/lasttrain_sons.py` et `audio/couteaux/monarch/outils_sons.py` : ne pas les déplacer. Une graine par élément : un son refait seul ne change pas les autres.
- Passe 1 : tout sort. Sifflet du Kill_5 trop long (l'écho le gonflait), Kill_1 mat, NIGHT EXPRESS plat avec un bourdon grave à la fin, pschit perçant.
- Passe 2 : écho réglé face au son direct, tir éclairci (640 Hz), bielles accordées dans les kills, vrai silence avant l'étoile.
- Passe 3 : chaque bouffée, pelletée et « tac » égalisés à l'oreille (`egal`) : la montée ne dépend plus du hasard. Tampon et coup de fonte : plus de médium pour les petites enceintes. Accords de NIGHT EXPRESS.
- Passe 4 : le coup du Kill_5 tassé en un bloc, avec l'écho de la vallée ; l'élan des quatre bouffées passe dessous.
- Passe 5 : première bouffée des kills 2 et 3 remontée, tampon plus fort que la pince, tours du train moins creusés.
- Passe 6 : coupures enlevées (`doux` : la cloche de la gare s'arrêtait net à 1,95 s), dernière bouffée des kills plus longue, bielle plus discrète.
- Passe 7 : notes hautes des bielles raccourcies, queue du tir, « ding ding » au-dessus de la bouffée de 2,04 s, cibles des kills.
- Notes : tout est en ré majeur / si mineur, autour du sifflet (ré 587, fa dièse 740). Pelletées : ré mi fa dièse la si ré. Bielles des kills : ré, fa dièse, la, ré.
- Si le user trouve... trop de « ding » : `bielle accordée` ; pas assez lourd : `gros_choc` (force) ; trop de vapeur : 4e argument de `bouffee` ; sifflet trop long : 3e argument de `lt.sifflet` dans `kill`.
