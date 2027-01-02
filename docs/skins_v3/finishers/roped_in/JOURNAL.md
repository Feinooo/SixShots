# JOURNAL : « ROPED IN » (Sheriff BLACKTHORN, EPIC)

Les outils (formes, mailles, FBX, banc, planches) sont communs avec « PLANTED » : `../planted/`. Ici : le module, le FBX, la fiche, les notes, les planches.
Banc : `../planted/etude/banc.py roped_in <dossier de travail> [court]` ; tout d'un coup : `bash ../planted/etude/tout.sh roped_in <dossier de travail>`.

**INSTANTS FIGÉS** (2027-01-02) : `fiche.json`, partie « instants ». Tours 0,125 / 0,20 / 0,275 ; nœud 0,35 ; disparition (pop) 0,70 ; boucles au sol 0,92 / 0,98 / 1,04 / 1,10 ; fin 1,60.

## OÙ J'EN SUIS
- [x] corde (quart de tour, boucle, nœud, bout), 2 038 triangles ; FBX
- [x] module, passe le banc (472 situations)
- [x] planches, film, NOTES.md
- [ ] à voir dans Roblox (le pilote)

## Tours d'autocritique (sur images)
1. Corde trop fine, pop trop petit, traits de vitesse invisibles. -> corde 0,19 de rayon, nuage plus large, brins plus gros.
2. Les traits partaient du mauvais côté du nœud (erreur d'un demi-tour). -> ils suivent les deux bouts de corde.
3. Les brins traversaient les murs (jusqu'à 3 studs), les premiers tours aussi. -> portée mesurée sur 8 directions, rayon borné par la place.
4. Tout contre le tueur, le nœud et les boucles vides lui arrivaient dans la figure. -> elles reculent, deviennent translucides près de l'œil, petit nuage.
5. Le nœud se perdait dans les spires, son éclat le cachait. -> plus gros, plus clair, éclat plus bref et décalé.
6. La mesure « adversaire caché » prenait une boucle creuse pour un bloc plein et ne comptait pas les nuages. -> mesure refaite, nuages raccourcis. Reste 1 décor au hasard sur 472 à 0,28 s : le nœud suspendu, pile dans l'axe. Laissé (sinon il faut déplacer les instants).
