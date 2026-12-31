# Journal : finisher REELED IN (couteau BIG CATCH, id interne BigCatch)

Dossier de livraison : `docs/couteaux/finishers/bigcatch/`. Rien d'autre n'est touché (ni `src/`, ni Studio, ni git, ni mémoire, ni le Blender ouvert).

## Où j'en suis
- [x] Lu : contrat, leçons, DA §0.4 et §2.6, AJOUTER_UN_COUTEAU §5, Couteaux, Finishers.client, OutilsPremium, FinisherMonarch et son banc, FinisherCouteau, en-têtes des autres, sons BC.
- [x] `FinisherBigCatch.lua`
- [x] Banc d'essai (`etude/`, copie de celui du Monarch)
- [x] Images d'étude
- [x] `NOTES.md`

## Décisions
- Aucun modèle ni texture à envoyer : ligne et boucle en Beam unis, ronds et gouttes avec deux images déjà en ligne (onde et lueur du Dawnlotus).
- La boucle passe autour de la POITRINE, sous les bras ; la ligne part d'un nœud décalé (coin avant de la poitrine, côté tueur) : elle passe À CÔTÉ de la tête
  de presque partout, jamais derrière le cou. Rien ne peut se lire comme une pendaison. Et la victime frétille : elle est vivante, vexée.
- Frétillement = onde de poisson : poitrine, bassin puis jambes serrées (la queue), toujours dans le plan de l'écran du tueur.
- « Surface de l'eau » : un plan invisible 1 stud sous le plafond (ou 30 studs plus haut). Ce qui l'atteint a disparu. Ça règle tous les plafonds d'un coup.
- Trois gouttes finissent en petit rond aux instants des trois gouttes du son (1,17 / 1,29 / 1,44).

## Point d'étape (module écrit, banc vert)
- `FinisherBigCatch.lua` écrit en entier ; `etude/banc.py` (moteur, scenes, situations copiés du Monarch puis adaptés) : 460 situations, toutes bonnes, avec et sans id de son.
- Relancer le banc : python de Blender, `-I etude/banc.py <dossier de travail> [--avec-ids]` (écrit les .json du déroulé dans ce dossier).
- Trouvé par le banc et corrigé : pieds dans le sol quand elle meurt en glissade ; tête au plafond quand il est à moins de 0,4 stud d'elle (elle replie les
  genoux) ; gouttelettes dans le haut d'un mur ; bras déjà tendu vers un mur au moment du kill.
- (la suite est faite, voir plus bas)

## Images et retouches (3 tours de critique)
1. Bord foncé de la ligne coupé net à 6 studs, gouttes et ploc trop pâles, voile trop turquoise, dernier petit rond coupé par la fin : corrigés.
2. Sous un plafond bas, la tête disparaissait avant le buste : maintenant le corps s'efface d'un bloc et finit pile à 1,00 s. Genoux remontés et montée
   mesurée sur le vrai frétillement. Le haut de la tête (et non plus les pieds) arrive à la surface.
3. L'éclat au nœud (0,50 s) avait l'air d'un point sur le ventre : supprimé (5 émetteurs).
- Banc final : 460 situations sur 460, avec et sans id de son. NOTES.md écrit. Neuf planches et `film.mp4` dans `etude/`.
- **Livré.** Reste au pilote : poser le module, la ligne du registre, l'id du son, puis la liste d'essais de NOTES.md §6. Rien n'a été lancé dans Studio.
- Doutes à lever en jeu : raccords des Beam courbés, ronds à plat, ploc un peu pâle sur un ciel clair à 40 studs, volume du son.
