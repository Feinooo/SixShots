# JOURNAL : direction artistique des 4 nouveaux couteaux (agent DA)

Dossier : `docs/couteaux/`. Contrat : `CONTRAT_COMMUN.md`. Rien touché dans `src/`, Studio, git, ni dans le Blender ouvert du user.

## OÙ J'EN SUIS

- [x] Lectures obligatoires (contrat, prompt A, B, 1, palettes, finishers, DA Hollyquill, Reckoning, Pirate, couteau.py, gestes)
- [x] Mesures du Classic : `mesures_classic.py` (trajet de la lame à l'écran, ce que le bras cache)
- [x] Noms vérifiés (sources dans la DA)
- [x] Silhouettes : `silhouettes.py` -> `silhouettes.png`, 5 tours d'autocritique sur l'image
- [x] Chronologies des pièces mobiles vérifiées par script : `gestes_pieces.py` (MONARCH et BIG CATCH seulement)
- [x] `DIRECTION_ARTISTIQUE.md`
- [x] Résumé au pilote : c'est la dernière étape. S'il manque, relire les § 7, 9 et 10 de la direction artistique et le refaire.

## Décisions

- Au repos, le poing cache tout ce qui est à y > -0,45 : le thème vit entre -0,45 et -2,30. D'où pivots, foyer et roues AVANCÉS devant le poing.
- Figures du MONARCH et tours du BIG CATCH : couteau avancé de 0,85 vers l'oeil (articulation « Avance », glisse), sinon il traverse
  le poing (mesuré : 0 % à partir de 0,80 ; 51 et 79 % sans avancer).
- LAST TRAIN : tranchant vers le bas de l'écran, à l'inverse du Classic (la pointe relevée se lit) ; deux roues égales et leur
  bielle, car une seule roue sous la lame se lisait comme un canon.
- MONARCH : un jour de 0,08 entre les deux ailes, sinon les manches fondaient en une seule goutte.
- Changement d'état d'une pièce pendant un coup : seulement lame hors écran (coup 1 : 0,19 à 0,54 s ; coup 2 : 0,50 à 0,54 s,
  pas avant, car le coup suivant peut partir à 0,48 s).

## Pièges

- Le roulé du moteur (`roules`) tourne autour de la prise : avec « Avance » à 0,85 le couteau passerait derrière le poing. Pour le
  MONARCH, le roulé est donc une articulation (« Roulis »), enfant de « Avance ».
- Signe des angles : + = sens inverse des aiguilles d'une montre à l'écran (la lame, qui pointe à gauche, descend).
- fandom.com, progameguides, bo3.gg, steamanalyst refusent la lecture automatique.
